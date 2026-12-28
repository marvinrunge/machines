using System.Net;
using System.Net.Http.Headers;
using System.Security.Cryptography;
using System.Text;
using Machines.Game;

namespace Machines.Tests.Import;

/// <summary>
/// The packaged game's download of its sealed assets (<see cref="AssetDownload"/>): the first start downloads and
/// opens everything byte for byte with its times, a later start only asks whether the list changed, an update fetches
/// only what changed and deletes only what the downloads put there, files are recognised by the length and time
/// recorded without hashing them, a cut download resumes with a range, a broken one is refused, and without the
/// server a complete set still plays. The server is a made-up one in memory (<see cref="FakeBucket"/>); the game
/// copies are made up as in <see cref="AssetPackTests"/>.
/// </summary>
public class AssetDownloadTests : IDisposable
{
    private readonly string _root = Path.Combine(Path.GetTempPath(), $"asset-download-{Guid.NewGuid():N}");

    public void Dispose()
    {
        if (Directory.Exists(_root))
            Directory.Delete(_root, recursive: true);
    }

    private string Folder(string name)
    {
        var folder = Path.Combine(_root, name);
        Directory.CreateDirectory(folder);
        return folder;
    }

    private static readonly DateTime Then = new(2026, 12, 1, 9, 30, 0, DateTimeKind.Utc);

    private static void Write(string folder, string path, string text, DateTime? time = null)
    {
        var file = Path.Combine(folder, path);
        Directory.CreateDirectory(Path.GetDirectoryName(file)!);
        File.WriteAllText(file, text);
        File.SetLastWriteTimeUtc(file, time ?? Then);
    }

    /// <summary>A made-up game copy: the key's files, and two of the original's files the game reads.</summary>
    private string Copy()
    {
        var copy = Folder("copy");
        foreach (var print in GameDisc.Known)
            Write(copy, print.Path.Replace('\\', Path.DirectorySeparatorChar), print.Path);
        Write(copy, "flics/Dogbar.smk", new string('s', 4000));
        Write(copy, "models/texture4/FPAD_B.BMP", new string('b', 2500));
        return copy;
    }

    private string Classic()
    {
        var classic = Folder("classic-made");
        Write(classic, "models/red/GRUNT_1.json", "{\"parts\":[]}");
        Write(classic, "hd/models/grunt.png", new string('p', 50_000));
        Write(classic, "hd/models/grunt.png.dds", new string('d', 30_000), Then.AddDays(1));
        Write(classic, "built/models/red/GRUNT_3.json", "{\"hd\":true}");
        Write(classic, "format.txt", "10");
        return classic;
    }

    /// <summary>Seals the variant's parts (standard leaves <c>built/</c> out) and puts them on <paramref name="bucket"/> as publish-pack.sh does.</summary>
    private AssetDownload.Remote Publish(FakeBucket bucket, string variant, string classic, string copy)
    {
        var key = AssetPack.Key(copy);
        var packs = Path.Combine(_root, "packs");
        Func<string, bool>? only = variant == "standard" ? path => !path.StartsWith("built/", StringComparison.Ordinal) : null;
        var parts = new Dictionary<string, AssetPack.Manifest>
        {
            [AssetPack.ClassicPart] = AssetPack.Build(classic, Path.Combine(packs, variant, "classic"), key, (_, _) => { }, only),
            [AssetPack.OriginalPart] = AssetPack.Build(copy, Path.Combine(packs, "original"), key, (_, _) => { }, AssetPack.OriginalNeeded),
        };
        var remote = AssetDownload.Make(variant, Then, parts);
        foreach (var file in remote.Files)
        {
            var folder = file.Part == AssetPack.ClassicPart ? Path.Combine(packs, variant, "classic") : Path.Combine(packs, "original");
            bucket.Files[AssetDownload.ObjectKey(file.Object)] = File.ReadAllBytes(Path.Combine(folder, file.Path));
        }
        bucket.Files[$"packs/{variant}.json"] = AssetDownload.Serialize(remote);
        return remote;
    }

    private static AssetDownload.Plan Run(string game, string variant, byte[] key, FakeBucket bucket) =>
        AssetDownload.UpdateWith(game, variant, key, new AssetDownload.HttpSource("https://bucket.test", bucket), _ => { });

    private static void SameFiles(string made, string opened, IEnumerable<string> paths)
    {
        foreach (var path in paths)
        {
            Assert.Equal(File.ReadAllBytes(Path.Combine(made, path)), File.ReadAllBytes(Path.Combine(opened, path)));
            Assert.Equal(File.GetLastWriteTimeUtc(Path.Combine(made, path)), File.GetLastWriteTimeUtc(Path.Combine(opened, path)));
        }
    }

    [Fact]
    public async Task The_first_start_downloads_and_opens_everything_and_the_next_only_asks()
    {
        var (classic, copy, bucket) = (Classic(), Copy(), new FakeBucket());
        var remote = Publish(bucket, "standard", classic, copy);
        var game = Folder("game");
        var key = AssetPack.Key(copy);

        var plan = Run(game, "standard", key, bucket);
        Assert.Equal(6, plan.Fetch.Count);
        SameFiles(classic, Path.Combine(game, "classic"), ["models/red/GRUNT_1.json", "hd/models/grunt.png", "hd/models/grunt.png.dds", "format.txt"]);
        SameFiles(copy, Path.Combine(game, "game-copy"), ["flics/Dogbar.smk", "models/texture4/FPAD_B.BMP"]);
        // The standard download leaves the HD models out, and the key's own files are never in it.
        Assert.False(File.Exists(Path.Combine(game, "classic", "built", "models", "red", "GRUNT_3.json")));
        Assert.False(File.Exists(Path.Combine(game, "game-copy", "models.bin")));
        Assert.False(Directory.Exists(Path.Combine(game, AssetDownload.WorkFolder)));
        Assert.True(AssetDownload.Playable(game, "standard"));
        Assert.Equal(remote.Id, AssetDownload.State.Load(game).Complete);

        // The next start: the list is only asked for with its ETag (304), nothing hashed, nothing downloaded.
        bucket.Requests.Clear();
        var status = await AssetDownload.Check(game, "standard", new AssetDownload.HttpSource("https://bucket.test", bucket));
        Assert.True(status.Current);
        Assert.Equal(0, status.Plan.Hashed);
        Assert.Equal(["304 packs/standard.json"], bucket.Requests);
    }

    [Fact]
    public void An_update_fetches_only_what_changed_and_deletes_only_what_the_downloads_put_there()
    {
        var (classic, copy, bucket) = (Classic(), Copy(), new FakeBucket());
        Publish(bucket, "standard", classic, copy);
        var game = Folder("game");
        var key = AssetPack.Key(copy);
        Run(game, "standard", key, bucket);
        // What the game and the player put there: a cache the game made, and a file of their own.
        Write(Path.Combine(game, "classic"), "hd/models/tank.png.dds", "a cache the game made");
        Write(Path.Combine(game, "classic"), "remake/notes.txt", "mine");

        Write(classic, "models/red/GRUNT_1.json", "{\"parts\":[1]}");
        File.Delete(Path.Combine(classic, "format.txt"));
        Write(classic, "minimaps/m_desert.png", new string('m', 900));
        var remote = Publish(bucket, "standard", classic, copy);
        bucket.Requests.Clear();

        var plan = Run(game, "standard", key, bucket);
        Assert.Equal(["classic/minimaps/m_desert.png", "classic/models/red/GRUNT_1.json"], plan.Fetch.Select(file => file.Key).Order(StringComparer.Ordinal));
        Assert.Equal(["classic/format.txt"], plan.Delete);
        Assert.Equal(0, plan.Hashed);
        Assert.Equal(3, bucket.Requests.Count);
        Assert.Equal("{\"parts\":[1]}", File.ReadAllText(Path.Combine(game, "classic", "models", "red", "GRUNT_1.json")));
        Assert.False(File.Exists(Path.Combine(game, "classic", "format.txt")));
        Assert.True(File.Exists(Path.Combine(game, "classic", "hd", "models", "tank.png.dds")));
        Assert.True(File.Exists(Path.Combine(game, "classic", "remake", "notes.txt")));
        Assert.Equal(remote.Id, AssetDownload.State.Load(game).Complete);
    }

    /// <summary>The list with the looks that need each file, as tools/release/looks.py writes them into it.</summary>
    private AssetDownload.Remote PublishLooks(FakeBucket bucket, string classic, string copy)
    {
        var remote = Publish(bucket, "experimental", classic, copy);
        remote = remote with
        {
            Files = remote.Files.Select(file => file with
            {
                Looks = file.Path switch
                {
                    "hd/models/grunt.png" => 0,
                    "hd/models/grunt.png.dds" => AssetDownload.OverhauledLook | AssetDownload.HdLook,
                    "built/models/red/GRUNT_3.json" => AssetDownload.HdLook,
                    _ => AssetDownload.EveryLook,
                },
            }).ToList(),
        };
        bucket.Files["packs/experimental.json"] = AssetDownload.Serialize(remote);
        return remote;
    }

    [Fact]
    public async Task The_player_is_asked_for_a_look_and_only_its_files_are_downloaded()
    {
        var (classic, copy, bucket) = (Classic(), Copy(), new FakeBucket());
        PublishLooks(bucket, classic, copy);
        var (game, key) = (Folder("game"), AssetPack.Key(copy));
        var source = new AssetDownload.HttpSource("https://bucket.test", bucket);
        bool There(string path) => File.Exists(Path.Combine(game, "classic", path));

        Assert.True((await AssetDownload.Check(game, "experimental", source)).Asks);
        AssetDownload.Choose(game, AssetDownload.OriginalLook);
        var status = await AssetDownload.Check(game, "experimental", source);
        Assert.False(status.Asks);
        await AssetDownload.Update(game, status, key, source, _ => { });
        Assert.True(There("models/red/GRUNT_1.json"));
        Assert.False(There("hd/models/grunt.png.dds") || There("hd/models/grunt.png") || There("built/models/red/GRUNT_3.json"));
        Assert.True(AssetDownload.Playable(game, "experimental"));
        Assert.True((await AssetDownload.Check(game, "experimental", source)).Current);

        // HD beside it: what it takes is told, only that is fetched, and until it is there the game still plays without it.
        var both = AssetDownload.OriginalLook | AssetDownload.HdLook;
        Assert.True(AssetDownload.Change(game, "experimental", both)!.Value.Download > 0);
        AssetDownload.Choose(game, both);
        Assert.True(AssetDownload.Playable(game, "experimental"));
        status = await AssetDownload.Check(game, "experimental", source);
        Assert.False(status.Current);
        Assert.Equal(["classic/built/models/red/GRUNT_3.json", "classic/hd/models/grunt.png.dds"], status.Plan.Fetch.Select(file => file.Key).Order(StringComparer.Ordinal));
        await AssetDownload.Update(game, status, key, source, _ => { });
        Assert.True(There("hd/models/grunt.png.dds") && There("built/models/red/GRUNT_3.json"));
        // An enlarged picture whose compressed copy is there is needed by none.
        Assert.False(There("hd/models/grunt.png"));
        Assert.Equal(both, AssetDownload.State.Load(game).Looks);

        // Back to the original alone: the others' files go.
        AssetDownload.Choose(game, AssetDownload.OriginalLook);
        await AssetDownload.Update(game, await AssetDownload.Check(game, "experimental", source), key, source, _ => { });
        Assert.False(There("hd/models/grunt.png.dds") || There("built/models/red/GRUNT_3.json"));
        Assert.True((await AssetDownload.Check(game, "experimental", source)).Current);
    }

    [Fact]
    public async Task A_player_with_every_file_from_before_is_asked_only_when_something_changes()
    {
        var (classic, copy, bucket) = (Classic(), Copy(), new FakeBucket());
        Publish(bucket, "experimental", classic, copy);
        var (game, key) = (Folder("game"), AssetPack.Key(copy));
        var source = new AssetDownload.HttpSource("https://bucket.test", bucket);
        Run(game, "experimental", key, bucket);
        PublishLooks(bucket, classic, copy);
        Assert.False((await AssetDownload.Check(game, "experimental", source)).Asks);

        Write(classic, "models/red/GRUNT_1.json", "{\"parts\":[2]}");
        PublishLooks(bucket, classic, copy);
        var status = await AssetDownload.Check(game, "experimental", source);
        Assert.True(status.Asks);
        // Without a choice (an automated import) everything is brought, as before.
        await AssetDownload.Update(game, status, key, source, _ => { });
        Assert.True(File.Exists(Path.Combine(game, "classic", "built", "models", "red", "GRUNT_3.json")));
    }

    [Fact]
    public void The_standard_and_the_experimental_list_share_the_files_they_have_alike()
    {
        var (classic, copy, bucket) = (Classic(), Copy(), new FakeBucket());
        var standard = Publish(bucket, "standard", classic, copy);
        var experimental = Publish(bucket, "experimental", classic, copy);
        Assert.Equal(standard.Files.Count + 1, experimental.Files.Count);
        foreach (var file in standard.Files)
            Assert.Equal(file.Object, experimental.Files.Single(other => other.Key == file.Key).Object);
        Assert.Equal(experimental.Files.Count, bucket.Files.Keys.Count(key => key.StartsWith("objects/", StringComparison.Ordinal)));
    }

    /// <summary>The list for <see cref="AssetDownload.Diff"/>: three files of known length, hash and time.</summary>
    private static AssetDownload.Remote List(params AssetDownload.RemoteFile[] files) =>
        new(AssetDownload.Format, "standard", "2026-12-18T00:00:00Z", "check", "id", new Dictionary<string, string>(), files);

    private static AssetDownload.RemoteFile File1(string path, long size, string sha, long time) => new("classic", path, size, sha, time, sha.ToLowerInvariant(), size + 32);

    [Fact]
    public void Files_there_are_told_by_their_recorded_length_and_time_and_hashed_only_when_those_differ()
    {
        var list = List(File1("a", 10, "AA", 100), File1("b", 20, "BB", 200), File1("c", 30, "CC", 300), File1("d", 40, "DD", 400), File1("e", 50, "EE", 500));
        var state = new AssetDownload.State();
        state.Files["classic/a"] = new AssetDownload.Held(10, 100, "AA");
        state.Files["classic/b"] = new AssetDownload.Held(20, 200, "B0");
        state.Files["classic/old"] = new AssetDownload.Held(5, 5, "00");
        var there = new Dictionary<string, (long, long)>
        {
            ["a"] = (10, 100),   // as recorded: kept, not hashed
            ["b"] = (20, 200),   // as recorded, but the list has other bytes: fetched, not hashed
            ["c"] = (30, 999),   // not recorded, right length: hashed, the same bytes: only its time is set
            ["d"] = (41, 400),   // the wrong length: fetched, not hashed
        };                       // e is missing: fetched
        var hashed = new List<string>();
        var plan = AssetDownload.Diff(list, state, file => there.TryGetValue(file.Path, out var stat) ? stat : null, file =>
        {
            hashed.Add(file.Path);
            return file.Sha256;
        });
        Assert.Equal(["c"], hashed);
        Assert.Equal(["b", "d", "e"], plan.Fetch.Select(file => file.Path));
        Assert.Equal(["c"], plan.Retime.Select(file => file.Path));
        Assert.Equal(1, plan.Kept);
        Assert.Equal(1, plan.Hashed);
        // Only files the downloads put there are deleted.
        Assert.Equal(["classic/old"], plan.Delete);
        Assert.Equal(new AssetDownload.Held(30, 999, "CC"), state.Files["classic/c"]);
    }

    [Fact]
    public void A_cut_download_resumes_with_a_range()
    {
        var (classic, copy, bucket) = (Classic(), Copy(), new FakeBucket());
        var remote = Publish(bucket, "standard", classic, copy);
        var big = remote.Files.Single(file => file.Path == "hd/models/grunt.png");
        bucket.CutAfter[AssetDownload.ObjectKey(big.Object)] = 20_000;
        var game = Folder("game");

        Run(game, "standard", AssetPack.Key(copy), bucket);
        Assert.Contains($"206 {AssetDownload.ObjectKey(big.Object)} from 20000", bucket.Requests);
        SameFiles(classic, Path.Combine(game, "classic"), ["hd/models/grunt.png"]);
        Assert.Equal(big.SealedSize, bucket.Sent[AssetDownload.ObjectKey(big.Object)]);
    }

    [Fact]
    public void A_file_that_comes_broken_is_fetched_again_and_then_refused()
    {
        var (classic, copy, bucket) = (Classic(), Copy(), new FakeBucket());
        var remote = Publish(bucket, "standard", classic, copy);
        var file = remote.Files.Single(each => each.Path == "format.txt");
        bucket.Files[AssetDownload.ObjectKey(file.Object)][^1] ^= 1;
        var game = Folder("game");

        var failure = Assert.Throws<AssetDownload.DownloadException>(() => Run(game, "standard", AssetPack.Key(copy), bucket));
        Assert.Equal(AssetDownload.Failure.Broken, failure.Kind);
        Assert.Equal(2, bucket.Requests.Count(request => request.Contains(file.Object, StringComparison.Ordinal)));
        Assert.Null(AssetDownload.State.Load(game).Complete);
        Assert.False(AssetDownload.Playable(game, "standard"));
    }

    [Fact]
    public void Another_cd_does_not_open_the_download()
    {
        var (classic, copy, bucket) = (Classic(), Copy(), new FakeBucket());
        Publish(bucket, "standard", classic, copy);
        var failure = Assert.Throws<AssetDownload.DownloadException>(() => Run(Folder("game"), "standard", new byte[32], bucket));
        Assert.Equal(AssetDownload.Failure.WrongDisc, failure.Kind);
    }

    [Fact]
    public async Task Without_the_server_a_complete_set_plays_and_none_is_told()
    {
        var (classic, copy, bucket) = (Classic(), Copy(), new FakeBucket());
        var remote = Publish(bucket, "standard", classic, copy);
        var game = Folder("game");
        Run(game, "standard", AssetPack.Key(copy), bucket);

        bucket.Offline = true;
        var status = await AssetDownload.Check(game, "standard", new AssetDownload.HttpSource("https://bucket.test", bucket));
        Assert.False(status.Online);
        Assert.True(status.Current);
        Assert.Equal(remote.Id, status.Remote.Id);

        // A file gone while offline: the set is no longer complete.
        File.Delete(Path.Combine(game, "classic", "format.txt"));
        Assert.False(AssetDownload.Playable(game, "standard"));

        var fresh = Folder("fresh");
        var failure = await Assert.ThrowsAsync<AssetDownload.DownloadException>(() =>
            AssetDownload.Check(fresh, "standard", new AssetDownload.HttpSource("https://bucket.test", bucket)));
        Assert.Equal(AssetDownload.Failure.Offline, failure.Kind);
    }

    [Fact]
    public async Task A_server_error_and_a_missing_list_are_told_apart()
    {
        var bucket = new FakeBucket { Error = HttpStatusCode.ServiceUnavailable };
        var source = new AssetDownload.HttpSource("https://bucket.test", bucket);
        Assert.Equal(AssetDownload.Failure.Server, (await Assert.ThrowsAsync<AssetDownload.DownloadException>(() => AssetDownload.Check(Folder("a"), "standard", source))).Kind);
        bucket.Error = null;
        Assert.Equal(AssetDownload.Failure.Changed, (await Assert.ThrowsAsync<AssetDownload.DownloadException>(() => AssetDownload.Check(Folder("b"), "standard", source))).Kind);
    }

    [Fact]
    public void A_folder_laid_out_as_the_bucket_serves_as_well()
    {
        var (classic, copy, bucket) = (Classic(), Copy(), new FakeBucket());
        Publish(bucket, "experimental", classic, copy);
        var mirror = Folder("mirror");
        foreach (var (key, bytes) in bucket.Files)
        {
            var file = Path.Combine(mirror, key);
            Directory.CreateDirectory(Path.GetDirectoryName(file)!);
            File.WriteAllBytes(file, bytes);
        }
        var game = Folder("game");
        AssetDownload.UpdateWith(game, "experimental", AssetPack.Key(copy), AssetDownload.Source(mirror), _ => { });
        SameFiles(classic, Path.Combine(game, "classic"), ["built/models/red/GRUNT_3.json", "hd/models/grunt.png"]);
    }

    [Fact]
    public void The_variant_is_read_from_beside_the_program()
    {
        var game = Folder("game");
        Assert.Null(AssetDownload.Variant(game));
        Assert.False(DiscGate.Packaged(game));
        File.WriteAllText(Path.Combine(game, AssetDownload.VariantName), "experimental\r\n");
        Assert.Equal("experimental", AssetDownload.Variant(game));
        Assert.True(DiscGate.Packaged(game));
    }

    /// <summary>
    /// A bucket in memory behind <see cref="HttpMessageHandler"/>: GET with If-None-Match (304) and ranges (206), a
    /// connection cut after so many bytes the first time, an error for everything, or no network at all. It records
    /// each request as "status key [from offset]" and how many bytes of each it sent.
    /// </summary>
    private sealed class FakeBucket : HttpMessageHandler
    {
        public Dictionary<string, byte[]> Files { get; } = [];
        public Dictionary<string, long> CutAfter { get; } = [];
        public Dictionary<string, long> Sent { get; } = [];
        public List<string> Requests { get; } = [];
        public bool Offline { get; set; }
        public HttpStatusCode? Error { get; set; }

        protected override Task<HttpResponseMessage> SendAsync(HttpRequestMessage request, CancellationToken cancel)
        {
            if (Offline)
                throw new HttpRequestException("No such host is known.");
            var key = request.RequestUri!.AbsolutePath.TrimStart('/');
            lock (Requests)
            {
                if (Error is { } error)
                    return Answer(error, key);
                if (!Files.TryGetValue(key, out var bytes))
                    return Answer(HttpStatusCode.NotFound, key);
                var etag = $"\"{Convert.ToHexStringLower(MD5.HashData(bytes))}\"";
                if (request.Headers.IfNoneMatch.Any(tag => tag.Tag == etag))
                    return Answer(HttpStatusCode.NotModified, key);
                var from = request.Headers.Range?.Ranges.First().From ?? 0;
                var body = bytes[(int)from..];
                if (CutAfter.Remove(key, out var cut))
                    body = body[..(int)Math.Min(cut, body.Length)];
                Sent[key] = Sent.GetValueOrDefault(key) + body.Length;
                var answer = new HttpResponseMessage(from > 0 ? HttpStatusCode.PartialContent : HttpStatusCode.OK)
                {
                    Content = new ByteArrayContent(body),
                };
                answer.Headers.ETag = new EntityTagHeaderValue(etag);
                if (from > 0)
                    answer.Content.Headers.ContentRange = new ContentRangeHeaderValue(from, bytes.Length - 1, bytes.Length);
                Requests.Add(from > 0 ? $"206 {key} from {from}" : $"200 {key}");
                return Task.FromResult(answer);
            }
        }

        private Task<HttpResponseMessage> Answer(HttpStatusCode status, string key)
        {
            Requests.Add($"{(int)status} {key}");
            return Task.FromResult(new HttpResponseMessage(status));
        }
    }
}
