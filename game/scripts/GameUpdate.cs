using System.Net.Http;
using System.IO.Compression;
using System.Security.Cryptography;
using System.Text;
using System.Text.Json;
using System.Text.Json.Serialization;

namespace Machines.Game;

/// <summary>
/// Updates of the packaged game itself (user 2026-12-31: "Wie kann ich Auto Updates aus dem Client heraus möglich
/// machen?"; its assets are <see cref="AssetDownload"/>'s). Every release carries <see cref="ListName"/>, the list of its
/// files; the same list lies signed on the server (<c>updates/&lt;variant&gt;-&lt;system&gt;.signed</c>). A newer one is an
/// update: the files that differ are put together in <c>update/new</c>, from the chunks of the files already there and,
/// where those lack one, from <c>chunks/&lt;ab&gt;/&lt;sha256&gt;</c> on the server (gzip). Then the game ends and
/// <see cref="GameSwap"/> exchanges the files and starts it again.
/// <para>
/// The files are cut where their content says so (<see cref="Cut"/>), not at fixed places, so a file grown in the middle
/// still shares all other chunks: Machines.pck, 1.7 GB, changes only in parts from one version to the next.
/// </para>
/// <para>
/// The list is signed (ECDSA P-256; the private key stays on the author's computer, tools/release/sign-update.sh): the
/// server alone cannot give players another program. Everything downloaded is checked against the list.
/// MACHINES_ASSETS_URL names another server or a folder, MACHINES_UPDATES=0 asks nobody.
/// </para>
/// Nothing here needs Godot: the page is <see cref="UpdatePage"/>, and tools/update-list and the tests run all of it.
/// </summary>
public static class GameUpdate
{
    /// <summary>The list beside the program. A build without it (a checkout, the first releases) has no updates.</summary>
    public const string ListName = "game-files.json";

    public const int Format = 1;

    /// <summary>The public key the lists on the server are signed for (SubjectPublicKeyInfo, base64).</summary>
    public const string PublicKey = "MFkwEwYHKoZIzj0CAQYIKoZIzj0DAQcDQgAEkX9srO02XhQeiSS3Qf+yzEv99ZtFs8STvO4SMItsKbaN/AH/WXfBBPl/Gl6446bHjIIqC8qka5hfU7KiUeDrwg==";

    /// <summary>A piece of a file: its SHA-256, its length, and about how long it is compressed.</summary>
    public sealed record Chunk(string Sha256, int Size, int Packed);

    /// <summary>A file of the game: its path with '/', length and SHA-256, whether it is a program, and its chunks in order.</summary>
    public sealed record GameFile(string Path, long Size, string Sha256, bool Program, IReadOnlyList<Chunk> Chunks);

    /// <summary>A version of the game: variant, system (windows or linux), what is new in it, its program and its files.</summary>
    public sealed record Release(int Format, string Variant, string System, string Version, string Commit, string Notes, string Start, IReadOnlyList<GameFile> Files);

    private static readonly JsonSerializerOptions Json = new()
    {
        PropertyNamingPolicy = JsonNamingPolicy.CamelCase,
        DefaultIgnoreCondition = JsonIgnoreCondition.WhenWritingDefault,
    };

    public static byte[] Serialize(Release release) => JsonSerializer.SerializeToUtf8Bytes(release, Json);

    public static Release? Parse(ReadOnlySpan<byte> body)
    {
        try
        {
            return JsonSerializer.Deserialize<Release>(body, Json) is { Files: not null, Version: not null, Start: not null } release
                && release.Files.All(file => file is { Chunks: not null, Sha256: not null } && GameSwap.Inside(file.Path)
                    && file.Chunks.All(chunk => chunk is { Sha256.Length: 64, Size: > 0 and <= Largest }) && file.Chunks.Sum(chunk => (long)chunk.Size) == file.Size)
                ? release
                : null;
        }
        catch (JsonException)
        {
            return null;
        }
    }

    /// <summary>The version that is installed, or null where the build has no list.</summary>
    public static Release? Installed(string root) =>
        Path.Combine(root, ListName) is var file && File.Exists(file) ? Parse(File.ReadAllBytes(file)) : null;

    public static string SignedKey(string variant, string system) => $"updates/{variant}-{system}.signed";

    public static string ChunkKey(string sha256) => $"chunks/{sha256[..2]}/{sha256}";

    // ---- cutting -----------------------------------------------------------------------------------------------------

    private const int Smallest = 256 << 10, Largest = 4 << 20;

    // One cut in a million bytes on average: the top 20 bits of the rolling sum are zero.
    private const ulong Mask = 0xFFFFF00000000000;

    private static readonly ulong[] Gear = Gears();

    private static ulong[] Gears()
    {
        // SplitMix64 from a fixed seed: the same cuts on every computer, for ever.
        var gears = new ulong[256];
        ulong state = 0x4D414348494E4553;
        for (var i = 0; i < gears.Length; i++)
        {
            state += 0x9E3779B97F4A7C15;
            var z = state;
            z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9;
            z = (z ^ (z >> 27)) * 0x94D049BB133111EB;
            gears[i] = z ^ (z >> 31);
        }
        return gears;
    }

    /// <summary>The length of the next chunk at the start of <paramref name="data"/>, which holds at least the largest chunk unless the file ends.</summary>
    public static int Cut(ReadOnlySpan<byte> data)
    {
        var end = Math.Min(data.Length, Largest);
        ulong sum = 0;
        // The sum only knows the last 64 bytes, so it needs no more before the first place it may cut.
        for (var i = Math.Max(0, Smallest - 64); i < end; i++)
        {
            sum = (sum << 1) + Gear[data[i]];
            if (i >= Smallest && (sum & Mask) == 0)
                return i + 1;
        }
        return end;
    }

    /// <summary>The chunks of a file and the hash of all of it.</summary>
    public static (IReadOnlyList<Chunk> Chunks, string Sha256, long Size) Chunks(Stream file)
    {
        List<(string Sha256, int Size, Task<int> Packed)> found = [];
        using var whole = IncrementalHash.CreateHash(HashAlgorithmName.SHA256);
        using var slots = new SemaphoreSlim(Environment.ProcessorCount);
        var buffer = new byte[Largest * 4];
        var (from, to, size, ended) = (0, 0, 0L, false);
        while (true)
        {
            if (!ended && to - from < Largest)
            {
                buffer.AsSpan(from, to - from).CopyTo(buffer);
                (from, to) = (0, to - from);
                while (to < buffer.Length && !ended)
                {
                    var read = file.Read(buffer, to, buffer.Length - to);
                    to += read;
                    ended = read == 0;
                }
            }
            if (from == to)
                break;
            var chunk = buffer.AsSpan(from, Cut(buffer.AsSpan(from, to - from))).ToArray();
            whole.AppendData(chunk);
            slots.Wait();
            found.Add((Hash(chunk), chunk.Length, Task.Run(() =>
            {
                try
                {
                    return Pack(chunk).Length;
                }
                finally
                {
                    slots.Release();
                }
            })));
            from += chunk.Length;
            size += chunk.Length;
        }
        Task.WaitAll([.. found.Select(chunk => (Task)chunk.Packed)]);
        return (found.Select(chunk => new Chunk(chunk.Sha256, chunk.Size, chunk.Packed.Result)).ToList(), Convert.ToHexString(whole.GetHashAndReset()), size);
    }

    /// <summary>A chunk as it lies on the server.</summary>
    public static byte[] Pack(byte[] chunk)
    {
        using var packed = new MemoryStream();
        using (var gzip = new GZipStream(packed, CompressionLevel.Optimal))
            gzip.Write(chunk);
        return packed.ToArray();
    }

    private static string Hash(ReadOnlySpan<byte> bytes) => Convert.ToHexString(SHA256.HashData(bytes));

    // ---- signing -----------------------------------------------------------------------------------------------------

    /// <summary>A list as it lies on the server: the signature on the first line, then the list's bytes.</summary>
    public static byte[] Sign(byte[] list, ECDsa key) =>
        [.. Encoding.ASCII.GetBytes(Convert.ToBase64String(key.SignData(list, HashAlgorithmName.SHA256)) + "\n"), .. list];

    /// <summary>The list in a signed one, or null where the signature is not <paramref name="publicKey"/>'s.</summary>
    public static byte[]? Verified(byte[] signed, string publicKey)
    {
        var line = Array.IndexOf(signed, (byte)'\n');
        if (line is < 0 or > 200)
            return null;
        try
        {
            using var key = ECDsa.Create();
            key.ImportSubjectPublicKeyInfo(Convert.FromBase64String(publicKey), out _);
            var list = signed[(line + 1)..];
            return key.VerifyData(list, Convert.FromBase64String(Encoding.ASCII.GetString(signed, 0, line)), HashAlgorithmName.SHA256) ? list : null;
        }
        catch (Exception exception) when (exception is FormatException or CryptographicException)
        {
            return null;
        }
    }

    // ---- looking -----------------------------------------------------------------------------------------------------

    /// <summary>A newer version: the one installed, the new one, its list as signed for, and about what it downloads.</summary>
    public sealed record Offer(Release Installed, Release Release, byte[] List, long Bytes);

    /// <summary>
    /// Asks <paramref name="source"/> whether there is a newer version for the game in <paramref name="root"/>; null
    /// where there is none, or where the server's list is not signed for this game. Throws <see cref="AssetDownload.DownloadException"/>
    /// where the server is not reached.
    /// </summary>
    public static async Task<Offer?> Look(string root, AssetDownload.ISource source, string publicKey = PublicKey, CancellationToken cancel = default)
    {
        if (Installed(root) is not { } installed || !Version.TryParse(installed.Version, out var mine))
            return null;
        byte[] signed;
        try
        {
            signed = await Bytes(source, SignedKey(installed.Variant, installed.System), 32 << 20, cancel);
        }
        catch (AssetDownload.DownloadException exception) when (exception.Kind == AssetDownload.Failure.Changed)
        {
            // No list yet for this variant and system.
            return null;
        }
        if (Verified(signed, publicKey) is not { } list || Parse(list) is not { } release || release.Format > Format
            || release.Variant != installed.Variant || release.System != installed.System
            || !Version.TryParse(release.Version, out var theirs) || theirs <= mine)
            return null;
        var there = installed.Files.SelectMany(file => file.Chunks).Select(chunk => chunk.Sha256).ToHashSet();
        return new Offer(installed, release, list, release.Files.SelectMany(file => file.Chunks).DistinctBy(chunk => chunk.Sha256)
            .Where(chunk => !there.Contains(chunk.Sha256)).Sum(chunk => (long)chunk.Packed));
    }

    private static async Task<byte[]> Bytes(AssetDownload.ISource source, string key, int most, CancellationToken cancel)
    {
        using var idle = CancellationTokenSource.CreateLinkedTokenSource(cancel);
        idle.CancelAfter(TimeSpan.FromSeconds(30));
        try
        {
            var (body, _) = await source.Object(key, 0, idle.Token);
            await using (body)
            {
                using var bytes = new MemoryStream();
                var buffer = new byte[1 << 16];
                while (await body.ReadAsync(buffer, idle.Token) is > 0 and var read)
                {
                    bytes.Write(buffer, 0, read);
                    if (bytes.Length > most)
                        throw new AssetDownload.DownloadException(AssetDownload.Failure.Broken, $"{key} is too long.");
                    idle.CancelAfter(TimeSpan.FromSeconds(30));
                }
                return bytes.ToArray();
            }
        }
        catch (Exception exception) when (exception is IOException or HttpRequestException || (exception is OperationCanceledException && !cancel.IsCancellationRequested))
        {
            throw new AssetDownload.DownloadException(AssetDownload.Failure.Offline, "The server is not reached.", exception);
        }
    }

    // ---- fetching ----------------------------------------------------------------------------------------------------

    /// <summary>How far an update is; <paramref name="Total"/> is 0 while the files already there are looked through.</summary>
    public sealed record Progress(long Done, long Total, double Speed);

    /// <summary>
    /// Puts the new version's files together in <c>update/new</c> and writes the plan for <see cref="GameSwap"/>. The
    /// game may go on meanwhile: nothing of it is touched. Stopped half way, the next call finds what is done already by
    /// looking at it, not by a record of it. Throws <see cref="AssetDownload.DownloadException"/>.
    /// </summary>
    public static async Task Prepare(string root, Offer offer, AssetDownload.ISource source, Action<Progress> report, CancellationToken cancel = default)
    {
        var fresh = Path.Combine(root, GameSwap.WorkFolder, GameSwap.NewFolder);
        try
        {
            report(new Progress(0, 0, 0));
            Directory.CreateDirectory(fresh);
            File.Delete(Path.Combine(root, GameSwap.WorkFolder, GameSwap.PlanName));
            // Files that are not as the new list has them, by their content: damaged ones are mended too.
            List<GameFile> stage = [];
            foreach (var file in offer.Release.Files)
            {
                cancel.ThrowIfCancellationRequested();
                if (!Same(Local(root, file.Path), file))
                    stage.Add(file);
            }
            // What an earlier try staged and this version does not want.
            var wanted = stage.Select(file => Local(fresh, file.Path)).ToHashSet(StringComparer.OrdinalIgnoreCase);
            foreach (var old in Directory.EnumerateFiles(fresh, "*", SearchOption.AllDirectories).ToList())
                if (!wanted.Contains(old))
                    File.Delete(old);

            var staged = stage.Sum(file => new FileInfo(Local(fresh, file.Path)) is { Exists: true } there ? there.Length : 0);
            var needed = stage.Sum(file => file.Size) - staged + (64L << 20);
            if (AssetDownload.Free(root) is { } room && room < needed)
                throw new AssetDownload.DownloadException(AssetDownload.Failure.Disk, "There is not enough room on the disk.") { Room = (needed, room) };

            // Where the installed files hold a chunk.
            Dictionary<string, (string File, long At)> have = [];
            foreach (var file in offer.Installed.Files)
            {
                var at = 0L;
                foreach (var chunk in file.Chunks)
                {
                    have.TryAdd(chunk.Sha256, (Local(root, file.Path), at));
                    at += chunk.Size;
                }
            }

            Dictionary<string, (Chunk Chunk, List<(string File, long At)> Places)> missing = [];
            foreach (var file in stage)
            {
                var path = Local(fresh, file.Path);
                Directory.CreateDirectory(Path.GetDirectoryName(path)!);
                using var output = File.OpenHandle(path, FileMode.OpenOrCreate, FileAccess.ReadWrite, FileShare.Read);
                var before = RandomAccess.GetLength(output);
                RandomAccess.SetLength(output, file.Size);
                var at = 0L;
                foreach (var chunk in file.Chunks)
                {
                    cancel.ThrowIfCancellationRequested();
                    if (at >= before || Read(output, at, chunk) is null)
                    {
                        if (have.TryGetValue(chunk.Sha256, out var place) && ReadFile(place.File, place.At, chunk) is { } bytes)
                            RandomAccess.Write(output, bytes, at);
                        else if (missing.TryGetValue(chunk.Sha256, out var known))
                            known.Places.Add((path, at));
                        else
                            missing[chunk.Sha256] = (chunk, [(path, at)]);
                    }
                    at += chunk.Size;
                }
            }

            var (done, total) = (0L, missing.Values.Sum(chunk => (long)chunk.Chunk.Packed));
            var clock = System.Diagnostics.Stopwatch.StartNew();
            var gate = new object();
            using var stop = CancellationTokenSource.CreateLinkedTokenSource(cancel);
            if (total > 0)
                report(new Progress(0, total, 0));
            try
            {
                await Parallel.ForEachAsync(missing.Values, new ParallelOptions { MaxDegreeOfParallelism = AssetDownload.Parallel, CancellationToken = stop.Token }, async (item, token) =>
                {
                    var bytes = await Fetch(source, item.Chunk, token);
                    foreach (var (file, at) in item.Places)
                    {
                        using var output = File.OpenHandle(file, FileMode.Open, FileAccess.Write, FileShare.ReadWrite);
                        RandomAccess.Write(output, bytes, at);
                    }
                    lock (gate)
                    {
                        done += item.Chunk.Packed;
                        report(new Progress(done, total, done / Math.Max(clock.Elapsed.TotalSeconds, 0.1)));
                    }
                });
            }
            catch (AggregateException several)
            {
                throw several.Flatten().InnerExceptions.FirstOrDefault(one => one is not OperationCanceledException) ?? several;
            }

            report(new Progress(total, total, 0));
            foreach (var file in stage)
            {
                cancel.ThrowIfCancellationRequested();
                var path = Local(fresh, file.Path);
                if (!Same(path, file))
                    throw new AssetDownload.DownloadException(AssetDownload.Failure.Broken, $"{file.Path} is not as the list has it.");
                if (file.Program && !OperatingSystem.IsWindows())
                    File.SetUnixFileMode(path, (UnixFileMode)0b111_101_101);
            }
            await File.WriteAllBytesAsync(Path.Combine(fresh, ListName), offer.List, cancel);
            var kept = offer.Release.Files.Select(file => file.Path).ToHashSet(StringComparer.OrdinalIgnoreCase);
            var gone = offer.Installed.Files.Select(file => file.Path).Where(path => !kept.Contains(path)).ToList();
            GameSwap.Write(root, new GameSwap.Plan([.. stage.Select(file => file.Path), ListName], gone, offer.Release.Start, offer.Release.Version));
        }
        catch (Exception exception) when (exception is IOException && AssetDownload.Full(exception.HResult))
        {
            throw new AssetDownload.DownloadException(AssetDownload.Failure.Disk, "The disk is full.", exception);
        }
    }

    private static async Task<byte[]> Fetch(AssetDownload.ISource source, Chunk chunk, CancellationToken cancel)
    {
        for (var attempt = 0; ; attempt++)
        {
            try
            {
                var packed = await Bytes(source, ChunkKey(chunk.Sha256), Largest + (1 << 20), cancel);
                var bytes = new byte[chunk.Size];
                using var gzip = new GZipStream(new MemoryStream(packed), CompressionMode.Decompress);
                await gzip.ReadExactlyAsync(bytes, cancel);
                if (gzip.ReadByte() < 0 && Hash(bytes) == chunk.Sha256)
                    return bytes;
                throw new InvalidDataException("not as the list has it");
            }
            catch (Exception exception) when (exception is InvalidDataException or EndOfStreamException)
            {
                if (attempt >= 2)
                    throw new AssetDownload.DownloadException(AssetDownload.Failure.Broken, $"The chunk {chunk.Sha256} came broken.", exception);
            }
            catch (AssetDownload.DownloadException exception) when (exception.Kind is AssetDownload.Failure.Offline or AssetDownload.Failure.Server && attempt < 3)
            {
                await Task.Delay(TimeSpan.FromSeconds(1 << attempt), cancel);
            }
        }
    }

    private static string Local(string root, string path) => Path.Combine(root, path.Replace('/', Path.DirectorySeparatorChar));

    private static bool Same(string path, GameFile file)
    {
        if (new FileInfo(path) is not { Exists: true } there || there.Length != file.Size)
            return false;
        using var stream = new FileStream(path, FileMode.Open, FileAccess.Read, FileShare.ReadWrite | FileShare.Delete, 1 << 20);
        return Convert.ToHexString(SHA256.HashData(stream)) == file.Sha256;
    }

    private static byte[]? ReadFile(string path, long at, Chunk chunk)
    {
        if (!File.Exists(path))
            return null;
        using var file = File.OpenHandle(path, FileMode.Open, FileAccess.Read, FileShare.ReadWrite | FileShare.Delete);
        return Read(file, at, chunk);
    }

    private static byte[]? Read(Microsoft.Win32.SafeHandles.SafeFileHandle file, long at, Chunk chunk)
    {
        var bytes = new byte[chunk.Size];
        for (var read = 0; read < bytes.Length;)
        {
            var more = RandomAccess.Read(file, bytes.AsSpan(read), at + read);
            if (more == 0)
                return null;
            read += more;
        }
        return Hash(bytes) == chunk.Sha256 ? bytes : null;
    }

    /// <summary>
    /// Starts the updater, from a copy in the work folder, for the plan that waits; the caller then ends the game.
    /// Throws where it does not start.
    /// </summary>
    public static void Swap(string root)
    {
        var copy = Path.Combine(root, GameSwap.WorkFolder, GameSwap.Program);
        File.Copy(Path.Combine(root, GameSwap.Program), copy, overwrite: true);
        if (!OperatingSystem.IsWindows())
            File.SetUnixFileMode(copy, (UnixFileMode)0b111_101_101);
        var start = new System.Diagnostics.ProcessStartInfo(copy) { WorkingDirectory = root, UseShellExecute = false };
        start.ArgumentList.Add(root);
        start.ArgumentList.Add(Environment.ProcessId.ToString());
        using var updater = System.Diagnostics.Process.Start(start);
    }

    /// <summary>Whether the game may write into its own folder (not where it lies under Program Files, say).</summary>
    public static bool Writable(string root)
    {
        try
        {
            var probe = Path.Combine(root, ".write-test");
            File.WriteAllText(probe, "");
            File.Delete(probe);
            return true;
        }
        catch (Exception exception) when (exception is IOException or UnauthorizedAccessException)
        {
            return false;
        }
    }
}
