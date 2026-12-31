using System.Net;
using System.Net.Http;
using System.Security.Cryptography;
using System.Text;
using System.Text.Json;
using System.Text.Json.Serialization;

namespace Machines.Game;

/// <summary>
/// The packaged game downloads its sealed assets itself (since 0.9.3): the download players get is only the game, and
/// at the first start, and whenever a new version brought other assets, the game fetches its variant's list from
/// Cloudflare R2 (<c>packs/&lt;variant&gt;.json</c>, <see cref="Remote"/>), downloads every sealed file it does not have
/// as the list has it (<c>objects/&lt;ab&gt;/&lt;sha256 of the sealed bytes&gt;</c>), checks it, and opens it with the key
/// of CD 1 (<see cref="AssetPack"/>) straight into <c>classic/</c> or <c>game-copy/</c>, with its time. Files no longer
/// in the list are deleted, but only those the downloads put there (<see cref="State"/> records them): never saves,
/// settings or caches the game made itself.
/// <para>
/// Which variant a build is (standard or experimental) is told by <c>variant.txt</c> beside the program, which the
/// release scripts write; a build without it (a checkout, the editor) has no download and no CD gate. Every start
/// asks the server whether the list changed (a conditional request, a few hundred bytes when not); a start without
/// internet plays with what is there when that is complete. A file already there is recognised by its length and time
/// as <see cref="State"/> recorded them when it was opened, and hashed again only when they differ, so a start does
/// not read gigabytes. Downloads run five at a time into <c>assets-download/</c> and resume after an interruption
/// (HTTP ranges).
/// </para>
/// <para>
/// MACHINES_ASSETS_URL=&lt;url or folder&gt; takes the files from another server, or from a folder laid out as the
/// bucket is (offline or private use). Nothing here needs Godot: the page is <see cref="DiscGatePage"/>, the publishing
/// <c>tools/release/publish-pack.sh</c>, and the tests and <c>tools/asset-pack</c> run all of it.
/// </para>
/// </summary>
public static class AssetDownload
{
    /// <summary>The bucket's public address (Cloudflare R2), where the lists and the sealed files are read.</summary>
    public const string PublicUrl = "https://pub-2f3f79ee7a8b4cfd9f70c379510edfb6.r2.dev";

    /// <summary>Where the assets come from: MACHINES_ASSETS_URL (a server or a folder laid out as the bucket), else R2.</summary>
    public static string Address => Environment.GetEnvironmentVariable("MACHINES_ASSETS_URL") is { Length: > 0 } other ? other : PublicUrl;

    /// <summary>The file beside the program that names the build's variant: standard or experimental.</summary>
    public const string VariantName = "variant.txt";

    /// <summary>What the downloads put where (<see cref="State"/>), beside the program.</summary>
    public const string StateName = "assets.json";

    /// <summary>The list of the assets that are there, as the server sent it, beside the program.</summary>
    public const string ListName = "assets-list.json";

    /// <summary>Where the sealed files are downloaded to, beside the program, until they are opened.</summary>
    public const string WorkFolder = "assets-download";

    /// <summary>The list's format.</summary>
    public const int Format = 1;

    /// <summary>How many files are downloaded at the same time.</summary>
    public const int Parallel = 5;

    /// <summary>The build's variant (<see cref="VariantName"/>), or null where it has none: a checkout, the editor.</summary>
    public static string? Variant(string root)
    {
        var file = Path.Combine(root, VariantName);
        return File.Exists(file) && File.ReadAllText(file).Trim() is { Length: > 0 } variant ? variant : null;
    }

    /// <summary>One file of a variant's list: its part, path, plain length, SHA-256 and time, and its sealed object.</summary>
    public sealed record RemoteFile(string Part, string Path, long Size, string Sha256, long Time, string Object, long SealedSize,
        [property: JsonIgnore(Condition = JsonIgnoreCondition.WhenWritingNull)] int? Looks = null)
    {
        /// <summary>The file's name in <see cref="State"/>: part and path.</summary>
        [JsonIgnore]
        public string Key => $"{Part}/{Path}";
    }

    /// <summary>
    /// A variant's list on the server (<c>packs/&lt;variant&gt;.json</c>): its format, when it was made, the pack's
    /// <see cref="AssetPack.Check"/> (a MAC of the key, so a wrong CD is told at once), its <see cref="Id"/> (changes
    /// with any file), the ids of its parts' manifests, and its files.
    /// </summary>
    public sealed record Remote(int Format, string Variant, string Created, string Check, string Id, IReadOnlyDictionary<string, string> Parts, IReadOnlyList<RemoteFile> Files)
    {
        /// <summary>What the files take to download: their sealed lengths, each object once.</summary>
        [JsonIgnore]
        public long SealedSize => Files.DistinctBy(file => file.Object).Sum(file => file.SealedSize);

        /// <summary>The list tells which look needs which file, so the player may choose what to download.</summary>
        [JsonIgnore]
        public bool HasLooks => Files.Any(file => file.Looks is not null);

        /// <summary>
        /// The list with only the files <paramref name="looks"/> need (<see cref="OriginalLook"/>, <see cref="OverhauledLook"/>
        /// and <see cref="HdLook"/> added up); null is every file. A file that names no look is needed by all.
        /// </summary>
        public Remote For(int? looks) => looks is not { } chosen ? this : this with { Files = Files.Where(file => file.Looks is null || (file.Looks & chosen) != 0).ToList() };
    }

    /// <summary>
    /// The looks a file is needed by (<see cref="RemoteFile.Looks"/>, written into the list by tools/release/looks.py) and a
    /// player downloads (<see cref="State.Looks"/>), added up. User 2026-12-26: "Lass den Spieler entscheiden ob original,
    /// overhauled oder HD und lade entsprechend nur was benötigt ist".
    /// </summary>
    public const int OriginalLook = 1, OverhauledLook = 2, HdLook = 4, EveryLook = 7;

    /// <summary>The name of a sealed file on the server: <c>objects/&lt;first two&gt;/&lt;sha256&gt;</c>.</summary>
    public static string ObjectKey(string sha256) => $"objects/{sha256[..2]}/{sha256}";

    private static readonly JsonSerializerOptions Json = new() { PropertyNamingPolicy = JsonNamingPolicy.CamelCase, WriteIndented = false };

    /// <summary>
    /// The list of <paramref name="variant"/> from the manifests of its sealed parts (<see cref="AssetPack.Build"/>,
    /// version 2 or later, which name each file's sealed bytes).
    /// </summary>
    public static Remote Make(string variant, DateTime created, IReadOnlyDictionary<string, AssetPack.Manifest> parts)
    {
        var checks = parts.Values.Select(manifest => manifest.Check).Distinct().ToList();
        if (checks.Count != 1)
            throw new InvalidDataException("The parts are sealed with different keys.");
        var files = new List<RemoteFile>();
        foreach (var (part, manifest) in parts.OrderBy(each => each.Key, StringComparer.Ordinal))
        {
            if (manifest.Sealed is null)
                throw new InvalidDataException($"The {part} part is sealed by an older version: seal it again.");
            files.AddRange(manifest.Files.Select(entry => manifest.Sealed.TryGetValue(entry.Path, out var sealedFile)
                ? new RemoteFile(part, entry.Path, entry.Size, entry.Sha256, entry.Time, sealedFile.Sha256, sealedFile.Size)
                : throw new InvalidDataException($"{part}/{entry.Path} has no sealed file.")));
        }
        var id = Convert.ToHexString(SHA256.HashData(Encoding.UTF8.GetBytes(string.Join("\n", files.Select(file => $"{file.Key}\t{file.Sha256}\t{file.Time}")))))[..16];
        return new Remote(Format, variant, created.ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ssZ"), checks[0], id,
            parts.ToDictionary(each => each.Key, each => each.Value.Id), files);
    }

    public static byte[] Serialize(Remote remote) => JsonSerializer.SerializeToUtf8Bytes(remote, Json);

    /// <summary>A list as the server sent it; throws <see cref="DownloadException"/> (<see cref="Failure.Server"/>) where it is no list.</summary>
    public static Remote Parse(byte[] body)
    {
        try
        {
            var remote = JsonSerializer.Deserialize<Remote>(body, Json);
            if (remote is null || remote.Files is null || remote.Check is null)
                throw new JsonException("empty");
            if (remote.Format > Format)
                throw new DownloadException(Failure.Outdated, "The assets on the server are for a newer version of the game.");
            return remote;
        }
        catch (JsonException exception)
        {
            throw new DownloadException(Failure.Server, "The server's list of the assets is broken.", exception);
        }
    }

    /// <summary>Where a part's files are opened to: <c>classic/</c> and <c>game-copy/</c> beside the program.</summary>
    public static string Target(string root, string part) => DiscGate.Target(root, part);

    /// <summary>A file as it was opened: its length, time and SHA-256.</summary>
    public sealed record Held(long Size, long Time, string Sha256);

    /// <summary>
    /// What the downloads have put beside the program (<see cref="StateName"/>): every file by part and path with its
    /// length, time and SHA-256 when it was opened, the list whose files are all there (<see cref="Complete"/>, cleared
    /// while an update replaces them) and that list's ETag, so that a start asks the server only whether it changed.
    /// </summary>
    public sealed class State
    {
        public string? Variant { get; set; }
        public string? Complete { get; set; }
        public string? ETag { get; set; }

        /// <summary>The looks whose files are there; null is every one (a download from before they could be chosen).</summary>
        public int? Looks { get; set; }

        /// <summary>The looks the player asked for, while the files there are not theirs yet: the next update brings them.</summary>
        public int? Wanted { get; set; }

        public Dictionary<string, Held> Files { get; set; } = new(StringComparer.Ordinal);

        public static State Load(string root)
        {
            var file = Path.Combine(root, StateName);
            try
            {
                return File.Exists(file) ? JsonSerializer.Deserialize<State>(File.ReadAllBytes(file), Json) ?? new State() : new State();
            }
            catch (JsonException)
            {
                // A broken record only costs hashing the files once.
                return new State();
            }
        }

        public void Save(string root) => AssetPack.Write(Path.Combine(root, StateName), JsonSerializer.SerializeToUtf8Bytes(this, Json));
    }

    /// <summary>The list whose files are there (<see cref="ListName"/>), or null.</summary>
    public static (Remote Remote, byte[] Body)? Kept(string root, string variant)
    {
        var file = Path.Combine(root, ListName);
        if (!File.Exists(file))
            return null;
        try
        {
            var body = File.ReadAllBytes(file);
            return Parse(body) is { } remote && remote.Variant == variant ? (remote, body) : null;
        }
        catch (DownloadException)
        {
            return null;
        }
    }

    /// <summary>
    /// What an update does: the files to download (<see cref="Fetch"/>), those that are there but need their time set
    /// (<see cref="Retime"/>), the files the downloads put there that the list no longer has (<see cref="Delete"/>, by
    /// part and path), how many are there as the list has them, and how many of the files there were hashed to tell.
    /// </summary>
    public sealed record Plan(IReadOnlyList<RemoteFile> Fetch, IReadOnlyList<RemoteFile> Retime, IReadOnlyList<string> Delete, int Kept, int Hashed = 0)
    {
        /// <summary>Nothing to do: every file is there as the list has it.</summary>
        public bool Nothing => Fetch.Count == 0 && Retime.Count == 0 && Delete.Count == 0;

        /// <summary>What the files to download take, each object once.</summary>
        public long Bytes => Fetch.DistinctBy(file => file.Object).Sum(file => file.SealedSize);

        /// <summary>What the opened files take.</summary>
        public long OpenedBytes => Fetch.Sum(file => file.Size);
    }

    /// <summary>
    /// Compares <paramref name="remote"/> with what is there: <paramref name="stat"/> gives a file's length and time
    /// (null where it is missing), <paramref name="hash"/> its SHA-256. A file whose length and time are those
    /// <paramref name="state"/> recorded keeps the recorded hash; otherwise, where its length is right, it is hashed and
    /// the hash recorded in <paramref name="state"/>. Only the files <paramref name="state"/> names are ever deleted.
    /// </summary>
    public static Plan Diff(Remote remote, State state, Func<RemoteFile, (long Size, long Time)?> stat, Func<RemoteFile, string> hash)
    {
        List<RemoteFile> fetch = [], retime = [];
        var (kept, hashed) = (0, 0);
        foreach (var file in remote.Files)
        {
            if (stat(file) is not { } there)
            {
                fetch.Add(file);
                continue;
            }
            string sha;
            if (state.Files.TryGetValue(file.Key, out var held) && held.Size == there.Size && held.Time == there.Time)
                sha = held.Sha256;
            else if (there.Size != file.Size)
            {
                fetch.Add(file);
                continue;
            }
            else
            {
                sha = hash(file);
                hashed++;
                state.Files[file.Key] = new Held(there.Size, there.Time, sha);
            }
            if (!sha.Equals(file.Sha256, StringComparison.OrdinalIgnoreCase) || there.Size != file.Size)
                fetch.Add(file);
            else if (there.Time != file.Time)
                retime.Add(file);
            else
                kept++;
        }
        var wanted = remote.Files.Select(file => file.Key).ToHashSet(StringComparer.Ordinal);
        var delete = state.Files.Keys.Where(key => !wanted.Contains(key)).Order(StringComparer.Ordinal).ToList();
        return new Plan(fetch, retime, delete, kept, hashed);
    }

    /// <summary>The file of a part and path (<see cref="RemoteFile.Key"/>) beside the program.</summary>
    public static string LocalFile(string root, string key)
    {
        var slash = key.IndexOf('/');
        return Path.Combine(Target(root, key[..slash]), key[(slash + 1)..].Replace('/', Path.DirectorySeparatorChar));
    }

    /// <summary><see cref="Diff"/> against the files beside the program in <paramref name="root"/>.</summary>
    public static Plan Look(string root, Remote remote, State state) =>
        Diff(remote, state,
            file => LocalFile(root, file.Key) is var local && new FileInfo(local) is { Exists: true } info ? (info.Length, AssetPack.Time(local)) : null,
            file =>
            {
                using var stream = File.OpenRead(LocalFile(root, file.Key));
                return Convert.ToHexString(SHA256.HashData(stream));
            });

    /// <summary>Why a download stopped, for the page to say.</summary>
    public enum Failure
    {
        /// <summary>The server is not reached: no internet, or it took too long.</summary>
        Offline,

        /// <summary>The server answered with an error, or a broken list.</summary>
        Server,

        /// <summary>A file of the list is no longer on the server: the assets changed while downloading (asking again helps).</summary>
        Changed,

        /// <summary>Not enough room on the disk.</summary>
        Disk,

        /// <summary>A file did not come as the list has it, twice, or did not open as it should.</summary>
        Broken,

        /// <summary>The CD's key does not open this list (another edition of CD 1).</summary>
        WrongDisc,

        /// <summary>The list is of a newer format than this game reads: the game must be updated.</summary>
        Outdated,
    }

    public sealed class DownloadException(Failure kind, string message, Exception? inner = null) : Exception(message, inner)
    {
        public Failure Kind => kind;

        /// <summary>For <see cref="Failure.Disk"/>: what is needed and what is free, in bytes.</summary>
        public (long Needed, long Free) Room { get; init; }
    }

    /// <summary>Where the lists and the sealed files are read from.</summary>
    public interface ISource
    {
        /// <summary>The variant's list and its ETag; a null body where it is still the one <paramref name="etag"/> names.</summary>
        Task<(byte[]? Body, string? ETag)> List(string variant, string? etag, CancellationToken cancel);

        /// <summary>A sealed file from <paramref name="offset"/> on: the stream and where it starts (0 where the server sends it whole).</summary>
        Task<(Stream Body, long From)> Object(string key, long offset, CancellationToken cancel);
    }

    /// <summary>The source for <see cref="Address"/>: a server over HTTP(S), or a folder.</summary>
    public static ISource Source(string address) =>
        address.StartsWith("http://", StringComparison.OrdinalIgnoreCase) || address.StartsWith("https://", StringComparison.OrdinalIgnoreCase)
            ? new HttpSource(address)
            : new FolderSource(address);

    /// <summary>The bucket over HTTP(S): the list asked for with If-None-Match, the files with ranges.</summary>
    public sealed class HttpSource(string address, HttpMessageHandler? handler = null) : ISource
    {
        private static readonly Lazy<HttpClient> Shared = new(() => Client(new SocketsHttpHandler
        {
            ConnectTimeout = TimeSpan.FromSeconds(15),
            AutomaticDecompression = DecompressionMethods.All,
            PooledConnectionLifetime = TimeSpan.FromMinutes(5),
            MaxConnectionsPerServer = Parallel + 1,
        }));

        private readonly HttpClient _client = handler is null ? Shared.Value : Client(handler);
        private readonly string _address = address.TrimEnd('/');

        private static HttpClient Client(HttpMessageHandler handler)
        {
            var client = new HttpClient(handler) { Timeout = Timeout.InfiniteTimeSpan };
            client.DefaultRequestHeaders.UserAgent.ParseAdd("MachinesRemake/1");
            return client;
        }

        public async Task<(byte[]? Body, string? ETag)> List(string variant, string? etag, CancellationToken cancel)
        {
            using var timeout = CancellationTokenSource.CreateLinkedTokenSource(cancel);
            timeout.CancelAfter(TimeSpan.FromSeconds(30));
            using var request = new HttpRequestMessage(HttpMethod.Get, $"{_address}/packs/{variant}.json");
            if (etag is not null && EntityTagHeaderValue(etag) is { } tag)
                request.Headers.IfNoneMatch.Add(tag);
            try
            {
                using var answer = await _client.SendAsync(request, timeout.Token);
                if (answer.StatusCode == HttpStatusCode.NotModified)
                    return (null, etag);
                Fail(answer, "the list");
                return (await answer.Content.ReadAsByteArrayAsync(timeout.Token), answer.Headers.ETag?.ToString());
            }
            catch (Exception exception) when (Offline(exception, cancel))
            {
                throw new DownloadException(Failure.Offline, "The server is not reached.", exception);
            }
        }

        public async Task<(Stream Body, long From)> Object(string key, long offset, CancellationToken cancel)
        {
            using var timeout = CancellationTokenSource.CreateLinkedTokenSource(cancel);
            timeout.CancelAfter(TimeSpan.FromSeconds(30));
            var request = new HttpRequestMessage(HttpMethod.Get, $"{_address}/{key}");
            if (offset > 0)
                request.Headers.Range = new System.Net.Http.Headers.RangeHeaderValue(offset, null);
            HttpResponseMessage? answer = null;
            try
            {
                answer = await _client.SendAsync(request, HttpCompletionOption.ResponseHeadersRead, timeout.Token);
                Fail(answer, key);
                var from = answer.StatusCode == HttpStatusCode.PartialContent ? answer.Content.Headers.ContentRange?.From ?? offset : 0;
                return (new Owned(await answer.Content.ReadAsStreamAsync(cancel), answer, request), from);
            }
            catch (Exception exception) when (Offline(exception, cancel))
            {
                answer?.Dispose();
                request.Dispose();
                throw new DownloadException(Failure.Offline, "The server is not reached.", exception);
            }
            catch
            {
                answer?.Dispose();
                request.Dispose();
                throw;
            }
        }

        private static System.Net.Http.Headers.EntityTagHeaderValue? EntityTagHeaderValue(string etag) =>
            System.Net.Http.Headers.EntityTagHeaderValue.TryParse(etag, out var tag) ? tag : null;

        private static void Fail(HttpResponseMessage answer, string what)
        {
            if (answer.IsSuccessStatusCode)
                return;
            throw answer.StatusCode == HttpStatusCode.NotFound
                ? new DownloadException(Failure.Changed, $"The server has no {what} (404).")
                : new DownloadException(Failure.Server, $"The server answered {(int)answer.StatusCode} for {what}.");
        }

        private static bool Offline(Exception exception, CancellationToken cancel) =>
            exception is HttpRequestException or IOException || (exception is OperationCanceledException && !cancel.IsCancellationRequested);
    }

    /// <summary>A response's body that disposes the response with it.</summary>
    private sealed class Owned(Stream inner, IDisposable answer, IDisposable request) : Stream
    {
        public override bool CanRead => true;
        public override bool CanSeek => false;
        public override bool CanWrite => false;
        public override long Length => throw new NotSupportedException();

        public override long Position
        {
            get => throw new NotSupportedException();
            set => throw new NotSupportedException();
        }

        public override int Read(byte[] buffer, int offset, int count) => inner.Read(buffer, offset, count);

        public override ValueTask<int> ReadAsync(Memory<byte> buffer, CancellationToken cancel = default) => inner.ReadAsync(buffer, cancel);

        public override void Flush()
        {
        }

        public override long Seek(long offset, SeekOrigin origin) => throw new NotSupportedException();

        public override void SetLength(long value) => throw new NotSupportedException();

        public override void Write(byte[] buffer, int offset, int count) => throw new NotSupportedException();

        protected override void Dispose(bool disposing)
        {
            if (disposing)
            {
                inner.Dispose();
                answer.Dispose();
                request.Dispose();
            }
            base.Dispose(disposing);
        }
    }

    /// <summary>A folder laid out as the bucket is (<c>packs/</c>, <c>objects/</c>): offline or private use, and the tests.</summary>
    public sealed class FolderSource(string folder) : ISource
    {
        public Task<(byte[]? Body, string? ETag)> List(string variant, string? etag, CancellationToken cancel)
        {
            var file = Path.Combine(folder, "packs", $"{variant}.json");
            if (!File.Exists(file))
                throw new DownloadException(Failure.Changed, $"{file} is missing.");
            return Task.FromResult<(byte[]?, string?)>((File.ReadAllBytes(file), null));
        }

        public Task<(Stream Body, long From)> Object(string key, long offset, CancellationToken cancel)
        {
            var file = Path.Combine(folder, key.Replace('/', Path.DirectorySeparatorChar));
            if (!File.Exists(file))
                throw new DownloadException(Failure.Changed, $"{file} is missing.");
            var stream = File.OpenRead(file);
            stream.Position = Math.Min(offset, stream.Length);
            return Task.FromResult<(Stream, long)>((stream, stream.Position));
        }
    }

    /// <summary>
    /// What a start found: the list to have (<see cref="Remote"/>, as the server sent it), what is to do for it, and
    /// whether the server was reached (<see cref="Online"/>; without, it is the list kept from the last time).
    /// </summary>
    public sealed record Status(Remote Remote, byte[] Body, string? ETag, Plan Plan, State State, bool Online)
    {
        /// <summary>The looks the plan is for: those asked for, else those that are there.</summary>
        public int? Looks { get; } = State.Wanted ?? State.Looks;

        /// <summary>
        /// The player has to say first which look to download: never asked yet, the list tells them apart, and there is
        /// something to download. Who has every file already is not asked before the next update.
        /// </summary>
        public bool Asks => Looks is null && Remote.HasLooks && !Plan.Nothing;

        /// <summary>What a look (<see cref="OriginalLook"/> ...) would still have to download, and what all of it is.</summary>
        public (long Left, long All) Size(string root, int look) => (AssetDownload.Look(root, Remote.For(look), State).Bytes, Remote.For(look).SealedSize);

        /// <summary>Everything is there as the list has it and as recorded: the game goes straight on, writing nothing.</summary>
        public bool Current => Plan.Nothing && Plan.Hashed == 0 && State.Complete == Remote.Id && State.Variant == Remote.Variant && State.Looks == Looks && State.Wanted is null && (ETag == State.ETag || !Online);
    }

    /// <summary>
    /// Asks <paramref name="source"/> for <paramref name="variant"/>'s list (only whether it changed, where one is kept)
    /// and compares it with what is there. Without the server the kept list is used; throws
    /// <see cref="DownloadException"/> where there is none.
    /// </summary>
    public static async Task<Status> Check(string root, string variant, ISource source, CancellationToken cancel = default)
    {
        var state = State.Load(root);
        var kept = state.Variant == variant ? Kept(root, variant) : null;
        try
        {
            var (body, etag) = await source.List(variant, kept is not null ? state.ETag : null, cancel);
            if (body is null && kept is { } same)
                return new Status(same.Remote, same.Body, etag, Look(root, same.Remote.For(state.Wanted ?? state.Looks), state), state, true);
            if (body is null)
                (body, etag) = await source.List(variant, null, cancel);
            var remote = Parse(body!);
            return new Status(remote, body!, etag, Look(root, remote.For(state.Wanted ?? state.Looks), state), state, true);
        }
        catch (DownloadException exception) when (exception.Kind is Failure.Offline or Failure.Server && kept is { } fallback)
        {
            return new Status(fallback.Remote, fallback.Body, state.ETag, Look(root, fallback.Remote.For(state.Wanted ?? state.Looks), state), state, false);
        }
    }

    /// <summary>The assets that are there are complete as their kept list has them, so the game can start without the server.</summary>
    public static bool Playable(string root, string variant)
    {
        var state = State.Load(root);
        return state.Variant == variant && Kept(root, variant) is { } kept && state.Complete == kept.Remote.Id
            && Diff(kept.Remote.For(state.Looks), state, file => LocalFile(root, file.Key) is var local && new FileInfo(local) is { Exists: true } info ? (info.Length, AssetPack.Time(local)) : null,
                _ => "").Fetch.Count == 0;
    }

    /// <summary>
    /// The player's choice of looks (<see cref="OriginalLook"/> ... added up): the next update downloads what they need and
    /// deletes what the downloads put there and none of them does. The choice that is there already changes nothing.
    /// </summary>
    public static void Choose(string root, int looks)
    {
        var state = State.Load(root);
        state.Wanted = looks == state.Looks ? null : looks;
        state.Save(root);
    }

    /// <summary>What <see cref="Choose"/> would download and free, by the list that is kept; null before the first download.</summary>
    public static (long Download, long Freed)? Change(string root, string variant, int looks)
    {
        if (Kept(root, variant) is not { } kept || !kept.Remote.HasLooks)
            return null;
        var state = State.Load(root);
        var wanted = kept.Remote.For(looks).Files;
        var keys = wanted.Select(file => file.Key).ToHashSet(StringComparer.Ordinal);
        return (wanted.Where(file => !state.Files.ContainsKey(file.Key)).DistinctBy(file => file.Object).Sum(file => file.SealedSize),
            state.Files.Where(file => !keys.Contains(file.Key)).Sum(file => file.Value.Size));
    }

    /// <summary>How far a download is: bytes of the sealed files done and in all, files left, bytes a second.</summary>
    public sealed record Progress(long Done, long Total, int FilesLeft, double Speed);

    /// <summary>
    /// Brings the assets in <paramref name="root"/> to <paramref name="status"/>'s list: checks the room first, then
    /// sets the times, deletes what the list no longer has, downloads the rest (<see cref="Parallel"/> at a time, each
    /// resumed where an earlier run stopped, checked against its sealed SHA-256), and opens each with
    /// <paramref name="key"/> into place, checked against its plain SHA-256. Every file opened is recorded at once, so
    /// a run stopped half way goes on where it was. Throws <see cref="DownloadException"/>.
    /// </summary>
    public static async Task Update(string root, Status status, byte[] key, ISource source, Action<Progress> report, CancellationToken cancel = default)
    {
        var (remote, plan, state) = (status.Remote, status.Plan, status.State);
        if (AssetPack.Check(key) != remote.Check)
            throw new DownloadException(Failure.WrongDisc, "This CD does not open the assets.");
        var work = Path.Combine(root, WorkFolder);
        var groups = plan.Fetch.GroupBy(file => file.Object).ToList();
        if (groups.Count > 0)
        {
            // Room for every file opened, and the sealed files being downloaded beside them.
            var partial = groups.Sum(group => PartLength(work, group.Key));
            var needed = plan.OpenedBytes + groups.Select(group => group.First().SealedSize).OrderDescending().Take(Parallel).Sum() - partial + (64L << 20);
            var free = Free(root);
            if (free is { } room && room < needed)
                throw new DownloadException(Failure.Disk, "There is not enough room on the disk.") { Room = (needed, room) };
        }

        var gate = new object();
        var saved = DateTime.UtcNow;
        void Record(string fileKey, Held? held)
        {
            lock (gate)
            {
                if (held is null)
                    state.Files.Remove(fileKey);
                else
                    state.Files[fileKey] = held;
                if ((DateTime.UtcNow - saved).TotalSeconds >= 2)
                {
                    state.Save(root);
                    saved = DateTime.UtcNow;
                }
            }
        }

        if (!plan.Nothing)
        {
            // Another look beside the ones there replaces nothing: those still play if the download stops half way.
            if (state.Variant != remote.Variant || state.Complete != remote.Id || plan.Delete.Count > 0 || plan.Fetch.Any(file => state.Files.ContainsKey(file.Key)))
                state.Complete = null;
            state.Variant = remote.Variant;
            state.Save(root);
        }
        foreach (var file in plan.Retime)
        {
            var local = LocalFile(root, file.Key);
            File.SetLastWriteTimeUtc(local, DateTime.UnixEpoch.AddMilliseconds(file.Time));
            Record(file.Key, new Held(file.Size, AssetPack.Time(local), file.Sha256));
        }
        foreach (var fileKey in plan.Delete)
        {
            var local = LocalFile(root, fileKey);
            if (File.Exists(local))
                File.Delete(local);
            Record(fileKey, null);
        }

        if (groups.Count > 0)
        {
            Directory.CreateDirectory(work);
            var total = plan.Bytes;
            long done = groups.Sum(group => Math.Min(PartLength(work, group.Key), group.First().SealedSize));
            var left = plan.Fetch.Count;
            var clock = System.Diagnostics.Stopwatch.StartNew();
            var (lastTime, lastDone, speed, told) = (0.0, done, 0.0, 0.0);
            void Tell(long bytes, int files)
            {
                lock (gate)
                {
                    done += bytes;
                    left -= files;
                    var now = clock.Elapsed.TotalSeconds;
                    if (now - told < 0.25 && files == 0)
                        return;
                    told = now;
                    if (now - lastTime >= 1)
                    {
                        var current = (done - lastDone) / (now - lastTime);
                        speed = speed == 0 ? current : speed * 0.6 + current * 0.4;
                        (lastTime, lastDone) = (now, done);
                    }
                    report(new Progress(done, total, left, speed));
                }
            }
            report(new Progress(done, total, left, 0));

            using var slots = new SemaphoreSlim(Parallel);
            using var stop = CancellationTokenSource.CreateLinkedTokenSource(cancel);
            var tasks = groups.Select(async group =>
            {
                await slots.WaitAsync(stop.Token);
                try
                {
                    var first = group.First();
                    var part = Path.Combine(work, first.Object);
                    await Fetch(source, first, part, bytes => Tell(bytes, 0), stop.Token);
                    var sealedBytes = await File.ReadAllBytesAsync(part, stop.Token);
                    foreach (var file in group)
                    {
                        byte[] plain;
                        try
                        {
                            plain = AssetPack.Open(sealedBytes, file.Path, key);
                        }
                        catch (InvalidDataException exception)
                        {
                            throw new DownloadException(Failure.Broken, $"{file.Path} does not open.", exception);
                        }
                        if (plain.Length != file.Size || !Convert.ToHexString(SHA256.HashData(plain)).Equals(file.Sha256, StringComparison.OrdinalIgnoreCase))
                            throw new DownloadException(Failure.Broken, $"{file.Path} is not as the list has it.");
                        var local = LocalFile(root, file.Key);
                        Directory.CreateDirectory(Path.GetDirectoryName(local)!);
                        AssetPack.Write(local, plain);
                        File.SetLastWriteTimeUtc(local, DateTime.UnixEpoch.AddMilliseconds(file.Time));
                        Record(file.Key, new Held(file.Size, AssetPack.Time(local), file.Sha256));
                        Tell(0, 1);
                    }
                    File.Delete(part);
                }
                catch (Exception exception)
                {
                    stop.Cancel();
                    if (exception is IOException { HResult: var code } && Full(code))
                        throw new DownloadException(Failure.Disk, "The disk is full.", exception);
                    throw;
                }
                finally
                {
                    slots.Release();
                }
            }).ToList();
            try
            {
                await Task.WhenAll(tasks);
            }
            catch
            {
                // The first real failure, not the cancellations it caused.
                lock (gate)
                    state.Save(root);
                var failure = tasks.Where(task => task.IsFaulted).Select(task => task.Exception!.InnerException!).FirstOrDefault(exception => exception is not OperationCanceledException);
                if (failure is not null)
                    System.Runtime.ExceptionServices.ExceptionDispatchInfo.Capture(failure).Throw();
                throw;
            }
        }

        state.Variant = remote.Variant;
        state.Complete = remote.Id;
        state.ETag = status.ETag;
        (state.Looks, state.Wanted) = (status.Looks, null);
        state.Save(root);
        AssetPack.Write(Path.Combine(root, ListName), status.Body);
        if (Directory.Exists(work))
            Directory.Delete(work, recursive: true);
        CaseFiles.Forget();
    }

    /// <summary>Downloads one sealed file into <paramref name="part"/>, resuming what is there, until it is as the list has it.</summary>
    private static async Task Fetch(ISource source, RemoteFile file, string part, Action<long> told, CancellationToken cancel)
    {
        for (var attempt = 0; ; attempt++)
        {
            try
            {
                var have = File.Exists(part) ? new FileInfo(part).Length : 0;
                if (have > file.SealedSize)
                {
                    File.Delete(part);
                    told(-file.SealedSize);
                    have = 0;
                }
                if (have < file.SealedSize)
                {
                    var (body, from) = await source.Object(ObjectKey(file.Object), have, cancel);
                    await using (body)
                    {
                        await using var output = new FileStream(part, FileMode.OpenOrCreate, FileAccess.Write, FileShare.None, 1 << 16, useAsync: true);
                        if (from < have)
                        {
                            told(from - have);
                            output.SetLength(from);
                        }
                        output.Position = from;
                        var buffer = new byte[1 << 16];
                        using var idle = CancellationTokenSource.CreateLinkedTokenSource(cancel);
                        while (true)
                        {
                            idle.CancelAfter(TimeSpan.FromSeconds(30));
                            int read;
                            try
                            {
                                read = await body.ReadAsync(buffer, idle.Token);
                            }
                            catch (Exception exception) when ((exception is OperationCanceledException && !cancel.IsCancellationRequested) || exception is IOException or HttpRequestException)
                            {
                                throw new DownloadException(Failure.Offline, "The download stalled.", exception);
                            }
                            if (read == 0)
                                break;
                            await output.WriteAsync(buffer.AsMemory(0, read), cancel);
                            told(read);
                        }
                        // Ended before its end: the connection was cut; the next attempt goes on from here.
                        if (output.Length < file.SealedSize)
                            throw new DownloadException(Failure.Offline, "The download was cut off.");
                    }
                }
                var length = new FileInfo(part).Length;
                string sha;
                await using (var check = File.OpenRead(part))
                    sha = Convert.ToHexStringLower(await SHA256.HashDataAsync(check, cancel));
                if (length == file.SealedSize && sha == file.Object)
                    return;
                // Not as listed: start it again from nothing, once.
                File.Delete(part);
                told(-length);
                if (attempt >= 1)
                    throw new DownloadException(Failure.Broken, $"{file.Path} came broken twice.");
            }
            catch (DownloadException exception) when (exception.Kind is Failure.Offline or Failure.Server && attempt < 4)
            {
                await Task.Delay(TimeSpan.FromSeconds(1 << attempt), cancel);
            }
        }
    }

    private static long PartLength(string work, string sealedSha) =>
        Path.Combine(work, sealedSha) is var part && File.Exists(part) ? new FileInfo(part).Length : 0;

    /// <summary>The free room on the disk of <paramref name="root"/>, where it can be told.</summary>
    public static long? Free(string root)
    {
        try
        {
            return new DriveInfo(Path.GetPathRoot(Path.GetFullPath(root)) is { Length: > 0 } drive && OperatingSystem.IsWindows() ? drive : Path.GetFullPath(root)).AvailableFreeSpace;
        }
        catch (Exception exception) when (exception is IOException or ArgumentException or UnauthorizedAccessException)
        {
            return null;
        }
    }

    /// <summary>The disk is full (Windows' ERROR_DISK_FULL and ERROR_HANDLE_DISK_FULL, Linux' ENOSPC).</summary>
    internal static bool Full(int code) => (code & 0xFFFF) is 112 or 39 || code == 28;

    /// <summary>
    /// The whole update with CD 1's <paramref name="key"/>, as MACHINES_IMPORT asks for and <c>tools/asset-pack
    /// download</c> does: the list, what is to do, the download. <paramref name="say"/> gets a line now and then.
    /// </summary>
    public static Plan UpdateWith(string root, string variant, byte[] key, ISource source, Action<string> say) =>
        // On the thread pool: blocking on the awaits from Godot's main thread (its synchronisation context) would hang.
        Task.Run(() => UpdateBlocking(root, variant, key, source, say)).GetAwaiter().GetResult();

    private static Plan UpdateBlocking(string root, string variant, byte[] key, ISource source, Action<string> say)
    {
        var status = Check(root, variant, source).GetAwaiter().GetResult();
        var plan = status.Plan;
        say($"{variant}: {status.Remote.Files.Count} files; {plan.Kept} there ({plan.Hashed} hashed), {plan.Fetch.Count} to download ({plan.Bytes / 1048576.0:F1} MiB), {plan.Retime.Count} to retime, {plan.Delete.Count} to delete{(status.Online ? "" : " (offline: the kept list)")}");
        if (status.Current)
            return plan;
        var last = DateTime.MinValue;
        Update(root, status, key, source, progress =>
        {
            if ((DateTime.UtcNow - last).TotalSeconds < 5 && progress.FilesLeft > 0)
                return;
            last = DateTime.UtcNow;
            say($"  {progress.Done / 1048576.0:F1} of {progress.Total / 1048576.0:F1} MiB, {progress.FilesLeft} files left, {progress.Speed / 1048576.0:F1} MiB/s");
        }).GetAwaiter().GetResult();
        return plan;
    }
}
