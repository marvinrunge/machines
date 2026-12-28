using System.Security.Cryptography;
using System.Text;
using System.Text.Json;

namespace Machines.Game;

/// <summary>
/// Everything the packaged game shows and plays, downloaded by it locked (<see cref="AssetDownload"/>), so that every installation has it
/// byte for byte as it was made, and none of it is of use without the game's CD. The pack has two parts, each a folder
/// of its own with its manifest: <see cref="ClassicPart"/>, the remake's assets of every look made from the original's
/// (the exported models and terrain, the overhauled models and, in the experimental download, the HD models, the HD
/// textures with their compressed caches, the Wired machines, the HD films and the minimaps: <c>classic/</c>), opened
/// into <c>classic/</c>; and <see cref="OriginalPart"/>, the original's own files the running game reads (its textures,
/// interface pictures, sounds, films and campaign texts: <see cref="OriginalNeeded"/>), opened into <c>game-copy/</c>.
/// Each file is sealed with AES-256-GCM under a key that only the game's own files give (<see cref="Key(IDiscFiles)"/>:
/// <c>models.bin</c> and two planets' terrain, as CD 1 packs them in its cabinet and its setup installs them), with its
/// path bound in; the key's files are not in the pack. The packaged game opens it with CD 1 in a drive
/// (<see cref="DiscGate"/>), without exporting or upscaling anything. <see cref="Scan"/> and <see cref="Compare"/> are
/// the release check: they list every asset file with its length, time and SHA-256, and tell what an installation lacks
/// or has otherwise than the one it was made from. Nothing here needs Godot, so the tests and <c>tools/asset-pack</c>
/// run it.
/// </summary>
public static class AssetPack
{
    /// <summary>The name of a pack's folder (a part is a folder in it with its list of files).</summary>
    public const string FolderName = "pack";

    /// <summary>The part of the pack that opens into <c>classic/</c>: the remake's assets of every look.</summary>
    public const string ClassicPart = "classic";

    /// <summary>The part of the pack that opens into <c>game-copy/</c>: the original's files the game reads.</summary>
    public const string OriginalPart = "original";

    public const string ManifestName = "manifest.json";

    /// <summary>The file in <c>classic/</c> that names the pack it was opened from (<see cref="Manifest.Id"/>).</summary>
    public const string OpenedName = "pack.txt";

    private static readonly byte[] Magic = "MPK1"u8.ToArray();
    private const int NonceSize = 12, TagSize = 16;

    /// <summary>One file of the assets: its path from <c>classic/</c> with forward slashes, length, SHA-256 and time.</summary>
    public sealed record Entry(string Path, long Size, string Sha256, long Time);

    /// <summary>A sealed file as it lies in the pack: its length and the SHA-256 of its sealed bytes, its name on R2.</summary>
    public sealed record SealedFile(long Size, string Sha256);

    /// <summary>
    /// The pack's list: its files, <see cref="Check"/> (a MAC of the key, so a wrong key is told at once),
    /// <see cref="Id"/>, which changes with any file, and <see cref="Sealed"/>, each file as it is sealed, by its path
    /// (since version 2, whose nonces are derived: see <see cref="Seal"/>).
    /// </summary>
    public sealed record Manifest(int Version, string Check, string Id, IReadOnlyList<Entry> Files, IReadOnlyDictionary<string, SealedFile>? Sealed = null);

    /// <summary>The manifest's version: 2 seals deterministically and lists the sealed files.</summary>
    public const int Version = 2;

    /// <summary>What one set of assets lacks, has otherwise, or has more of than another (<see cref="Compare"/>).</summary>
    public sealed record Differences(IReadOnlyList<string> Missing, IReadOnlyList<string> Differing, IReadOnlyList<string> Extra)
    {
        /// <summary>Nothing is missing or different (more files may be there: caches the game made).</summary>
        public bool Same => Missing.Count == 0 && Differing.Count == 0;
    }

    /// <summary>
    /// The key, from the game's own files in <paramref name="copy"/> (a copy installed from CD 1, or a folder of what is
    /// on CD 1): see <see cref="Key(IDiscFiles)"/>.
    /// </summary>
    public static byte[] Key(string copy)
    {
        using var disc = new FolderDisc(copy);
        return Key(disc);
    }

    /// <summary>
    /// The key, from the game's own files (<see cref="GameDisc.Known"/>: <c>models.bin</c>, <c>pdata\m_green.psb</c> and
    /// <c>pdata\roller.psb</c>): SHA-256 over a label and each file's length and bytes. On CD 1 (a drive, a disc image or
    /// a folder of what is on it) they are unpacked from its cabinet as they are read; from a copy installed from it they
    /// are read as they lie. Both give the same key. It is not their published fingerprints, so it cannot be made without
    /// the files.
    /// </summary>
    public static byte[] Key(IDiscFiles disc)
    {
        using var hash = IncrementalHash.CreateHash(HashAlgorithmName.SHA256);
        hash.AppendData("Machines Remake asset pack 1\0"u8);
        InstallShieldCabinet? cabinet = null;
        Stream? data = null;
        try
        {
            if (GameDisc.Which(disc) == GameDisc.Kind.One)
            {
                using (var header = disc.Open("data1.hdr"))
                    cabinet = InstallShieldCabinet.Read(header);
                data = disc.Open("data1.cab");
            }
            foreach (var print in GameDisc.Known)
            {
                var packed = cabinet?.Files.FirstOrDefault(entry => entry.Packed && entry.Path.Equals(print.Path, StringComparison.OrdinalIgnoreCase));
                if (packed is not null)
                {
                    hash.AppendData(BitConverter.GetBytes(packed.Size));
                    using var sink = new HashSink(hash);
                    cabinet!.Extract(packed, data!, sink);
                    continue;
                }
                using var file = disc.Open(print.Path);
                hash.AppendData(BitConverter.GetBytes(file.Length));
                var buffer = new byte[1 << 16];
                int read;
                while ((read = file.Read(buffer)) > 0)
                    hash.AppendData(buffer, 0, read);
            }
        }
        finally
        {
            data?.Dispose();
        }
        return hash.GetHashAndReset();
    }

    /// <summary>
    /// The original's files the running game reads, by their path in a copy of the game: its textures, interface
    /// pictures, sounds, films, data and campaign texts; not its programs and libraries, its help and installer files,
    /// its saved games, nor the files the remake's assets were exported from (<c>models.bin</c> and the planets'
    /// <c>.psb</c>, the key's files among them).
    /// </summary>
    public static bool OriginalNeeded(string path)
    {
        var parts = path.Replace('\\', '/').Split('/', StringSplitOptions.RemoveEmptyEntries);
        if (parts.Length == 0 || parts[0].Equals("savegame", StringComparison.OrdinalIgnoreCase) || parts[0].Equals("Directx6", StringComparison.OrdinalIgnoreCase))
            return false;
        var name = parts[^1];
        if (name.Equals("models.bin", StringComparison.OrdinalIgnoreCase) || name.Equals("profiler.dat", StringComparison.OrdinalIgnoreCase))
            return false;
        return System.IO.Path.GetExtension(name).ToLowerInvariant()
            is not (".exe" or ".dll" or ".isu" or ".hlp" or ".rtf" or ".met" or ".cap" or ".psb" or ".avi" or ".inf" or ".ini");
    }

    /// <summary>The files of the assets: none of the logs, work folders and half-written files the making leaves, nor the copy's path.</summary>
    public static bool Belongs(string path)
    {
        var name = System.IO.Path.GetFileName(path);
        return !(name.EndsWith(".log", StringComparison.OrdinalIgnoreCase)
            || name.EndsWith(".tmp", StringComparison.OrdinalIgnoreCase)
            || name.Equals("game_path.txt", StringComparison.OrdinalIgnoreCase)
            || name.Equals(OpenedName, StringComparison.OrdinalIgnoreCase)
            || (path.Split('/') is var parts && parts.Contains("hd-work", StringComparer.OrdinalIgnoreCase))
            // GameDisc writes a texture's compressed cache as <file>.dds.<thread> first and then moves it.
            || (System.IO.Path.GetExtension(name) is { Length: > 1 } number && number[1..].All(char.IsDigit) && name.Contains(".dds.", StringComparison.OrdinalIgnoreCase)));
    }

    /// <summary>Every file in <paramref name="root"/> that <see cref="Belongs"/>, with its length, SHA-256 and time.</summary>
    public static IReadOnlyList<Entry> Scan(string root, Func<string, bool>? include = null)
    {
        if (!Directory.Exists(root))
            return [];
        var paths = Directory.GetFiles(root, "*", SearchOption.AllDirectories)
            .Select(file => System.IO.Path.GetRelativePath(root, file).Replace('\\', '/'))
            .Where(path => Belongs(path) && (include?.Invoke(path) ?? true))
            .Order(StringComparer.Ordinal)
            .ToList();
        var entries = new Entry[paths.Count];
        Parallel.For(0, paths.Count, new ParallelOptions { MaxDegreeOfParallelism = 4 }, i =>
        {
            var file = System.IO.Path.Combine(root, paths[i]);
            using var stream = File.OpenRead(file);
            entries[i] = new Entry(paths[i], stream.Length, Convert.ToHexString(SHA256.HashData(stream)), Time(file));
        });
        return entries;
    }

    /// <summary>
    /// What <paramref name="have"/> lacks of <paramref name="want"/>, has with other bytes, and has besides; times are
    /// not compared (an installation keeps the pack's, a checkout its own).
    /// </summary>
    public static Differences Compare(IReadOnlyList<Entry> want, IReadOnlyList<Entry> have)
    {
        var there = have.ToDictionary(entry => entry.Path, StringComparer.OrdinalIgnoreCase);
        var wanted = want.Select(entry => entry.Path).ToHashSet(StringComparer.OrdinalIgnoreCase);
        return new Differences(
            want.Where(entry => !there.ContainsKey(entry.Path)).Select(entry => entry.Path).ToList(),
            want.Where(entry => there.TryGetValue(entry.Path, out var other) && (other.Size != entry.Size || !other.Sha256.Equals(entry.Sha256, StringComparison.OrdinalIgnoreCase)))
                .Select(entry => entry.Path).ToList(),
            have.Where(entry => !wanted.Contains(entry.Path)).Select(entry => entry.Path).ToList());
    }

    /// <summary>
    /// Seals the assets in <paramref name="source"/> (a <c>classic/</c> folder) into <paramref name="pack"/> under
    /// <paramref name="key"/>, one file each at its own path, with the manifest beside them. A file sealed before with
    /// the same bytes and key is kept as it is, so a pack is brought up to date in the time its changes take (a pack of
    /// an older <see cref="Version"/>, whose nonces were drawn, is sealed anew); files no longer in the assets are
    /// removed. The files of <paramref name="more"/> go in too, before those of the same path in the source (the HD
    /// models as the download carries them, tools/release/hd-set.py).
    /// </summary>
    public static Manifest Build(string source, string pack, byte[] key, Action<int, int> progress, Func<string, bool>? include = null, string? more = null)
    {
        var added = more is null ? [] : Scan(more);
        var from = added.ToDictionary(entry => entry.Path, _ => more!, StringComparer.OrdinalIgnoreCase);
        var entries = Scan(source, path => !from.ContainsKey(path) && (include?.Invoke(path) ?? true)).Concat(added)
            .OrderBy(entry => entry.Path, StringComparer.Ordinal).ToList();
        var previous = Read(pack) is { } old && old.Check == Check(key) && old.Version >= Version ? old : null;
        var before = previous?.Files.ToDictionary(entry => entry.Path) ?? [];
        var sealedFiles = new System.Collections.Concurrent.ConcurrentDictionary<string, SealedFile>(StringComparer.Ordinal);
        var done = 0;
        Each(entries, new ParallelOptions { MaxDegreeOfParallelism = 4 }, entry =>
        {
            var sealedFile = System.IO.Path.Combine(pack, entry.Path);
            if (before.TryGetValue(entry.Path, out var old) && old.Sha256 == entry.Sha256 && File.Exists(sealedFile))
            {
                sealedFiles[entry.Path] = previous!.Sealed?.GetValueOrDefault(entry.Path) is { } known && known.Size == new FileInfo(sealedFile).Length
                    ? known
                    : Fingerprint(File.ReadAllBytes(sealedFile));
            }
            else
            {
                Directory.CreateDirectory(System.IO.Path.GetDirectoryName(sealedFile)!);
                var bytes = Seal(File.ReadAllBytes(System.IO.Path.Combine(from.GetValueOrDefault(entry.Path, source), entry.Path)), entry.Path, key);
                Write(sealedFile, bytes);
                sealedFiles[entry.Path] = Fingerprint(bytes);
            }
            var count = Interlocked.Increment(ref done);
            if (count % 100 == 0 || count == entries.Count)
                progress(count, entries.Count);
        });
        var kept = entries.Select(entry => entry.Path).ToHashSet(StringComparer.OrdinalIgnoreCase);
        foreach (var path in Directory.Exists(pack) ? Directory.GetFiles(pack, "*", SearchOption.AllDirectories) : [])
        {
            var relative = System.IO.Path.GetRelativePath(pack, path).Replace('\\', '/');
            if (relative != ManifestName && !kept.Contains(relative))
                File.Delete(path);
        }
        var manifest = new Manifest(Version, Check(key), Id(entries), entries,
            entries.ToDictionary(entry => entry.Path, entry => sealedFiles[entry.Path], StringComparer.Ordinal));
        Directory.CreateDirectory(pack);
        File.WriteAllText(System.IO.Path.Combine(pack, ManifestName), JsonSerializer.Serialize(manifest, Json));
        return manifest;
    }

    /// <summary>The pack's manifest in <paramref name="pack"/>, or null where there is none.</summary>
    public static Manifest? Read(string pack)
    {
        var file = System.IO.Path.Combine(pack, ManifestName);
        try
        {
            return File.Exists(file) ? JsonSerializer.Deserialize<Manifest>(File.ReadAllText(file), Json) : null;
        }
        catch (JsonException)
        {
            return null;
        }
    }

    /// <summary>The key opens the pack: its <see cref="Manifest.Check"/> is the key's.</summary>
    public static bool Opens(Manifest manifest, byte[] key) => manifest.Check == Check(key);

    /// <summary>
    /// Opens the pack in <paramref name="pack"/> into <paramref name="target"/> (<c>classic/</c>): every file unsealed,
    /// checked against its SHA-256 and given the time it was made with (the compressed texture caches are only read
    /// while not older than their pictures). A file already there as the pack has it is left; files of the assets the
    /// pack does not have are removed, so that what is there is the pack, byte for byte. Throws
    /// <see cref="InvalidDataException"/> where the key does not open it or a file is not what the manifest says.
    /// </summary>
    public static void Install(string pack, string target, byte[] key, Action<int, int> progress)
    {
        var manifest = Read(pack) ?? throw new InvalidDataException("The pack has no manifest.");
        if (!Opens(manifest, key))
            throw new InvalidDataException("This game copy does not open the pack.");
        var done = 0;
        Each(manifest.Files, new ParallelOptions { MaxDegreeOfParallelism = 4 }, entry =>
        {
            var file = System.IO.Path.Combine(target, entry.Path);
            if (!(File.Exists(file) && new FileInfo(file).Length == entry.Size && Time(file) == entry.Time))
            {
                var bytes = Open(File.ReadAllBytes(System.IO.Path.Combine(pack, entry.Path)), entry.Path, key);
                if (bytes.Length != entry.Size || !Convert.ToHexString(SHA256.HashData(bytes)).Equals(entry.Sha256, StringComparison.OrdinalIgnoreCase))
                    throw new InvalidDataException($"{entry.Path} is not as the pack's list has it.");
                Directory.CreateDirectory(System.IO.Path.GetDirectoryName(file)!);
                Write(file, bytes);
                File.SetLastWriteTimeUtc(file, DateTime.UnixEpoch.AddMilliseconds(entry.Time));
            }
            var count = Interlocked.Increment(ref done);
            if (count % 100 == 0 || count == manifest.Files.Count)
                progress(count, manifest.Files.Count);
        });
        var wanted = manifest.Files.Select(entry => entry.Path).ToHashSet(StringComparer.OrdinalIgnoreCase);
        foreach (var path in Directory.GetFiles(target, "*", SearchOption.AllDirectories))
        {
            var relative = System.IO.Path.GetRelativePath(target, path).Replace('\\', '/');
            if (Belongs(relative) && !wanted.Contains(relative))
                File.Delete(path);
        }
        File.WriteAllText(System.IO.Path.Combine(target, OpenedName), manifest.Id);
    }

    /// <summary>The pack <paramref name="target"/> was opened from, by its <see cref="Manifest.Id"/>.</summary>
    public static string? Opened(string target)
    {
        var file = System.IO.Path.Combine(target, OpenedName);
        return File.Exists(file) ? File.ReadAllText(file).Trim() : null;
    }

    /// <summary>
    /// Seals <paramref name="plain"/>: the mark, the nonce, the tag, then the sealed bytes; the path is bound in. The
    /// nonce is not drawn but derived (<see cref="Nonce"/>) from the path and the plain bytes' SHA-256, so the same file
    /// at the same path always seals to the same bytes: the standard and the experimental pack share it on R2, and a
    /// pack sealed again uploads nothing it already has. Two different files never share a nonce (their hashes
    /// differ), which is all AES-GCM asks. <see cref="Open"/> reads the nonce from the file, so files sealed with drawn
    /// nonces still open.
    /// </summary>
    public static byte[] Seal(byte[] plain, string path, byte[] key)
    {
        var result = new byte[Magic.Length + NonceSize + TagSize + plain.Length];
        Magic.CopyTo(result, 0);
        var nonce = result.AsSpan(Magic.Length, NonceSize);
        Nonce(key, path, Convert.ToHexString(SHA256.HashData(plain))).CopyTo(nonce);
        using var aes = new AesGcm(key, TagSize);
        aes.Encrypt(nonce, plain, result.AsSpan(Magic.Length + NonceSize + TagSize), result.AsSpan(Magic.Length + NonceSize, TagSize), Encoding.UTF8.GetBytes(path));
        return result;
    }

    /// <summary>
    /// The nonce of a file: the first 12 bytes of HMAC-SHA256 over its path and plain SHA-256 (upper-case hex), keyed
    /// with a key of its own made from the pack's key.
    /// </summary>
    public static byte[] Nonce(byte[] key, string path, string plainSha256)
    {
        var nonceKey = HMACSHA256.HashData(key, "Machines Remake asset pack nonce"u8);
        return HMACSHA256.HashData(nonceKey, Encoding.UTF8.GetBytes($"{path}\n{plainSha256.ToUpperInvariant()}"))[..NonceSize];
    }

    /// <summary>A sealed file's length and the SHA-256 of its bytes (lower-case hex, as R2 names it).</summary>
    public static SealedFile Fingerprint(byte[] sealedBytes) => new(sealedBytes.Length, Convert.ToHexStringLower(SHA256.HashData(sealedBytes)));

    /// <summary>Opens what <see cref="Seal"/> made; throws <see cref="InvalidDataException"/> where key, path or bytes are not its.</summary>
    public static byte[] Open(byte[] sealedBytes, string path, byte[] key)
    {
        var head = Magic.Length + NonceSize + TagSize;
        if (sealedBytes.Length < head || !sealedBytes.AsSpan(0, Magic.Length).SequenceEqual(Magic))
            throw new InvalidDataException($"{path} is not sealed by the pack.");
        var plain = new byte[sealedBytes.Length - head];
        try
        {
            using var aes = new AesGcm(key, TagSize);
            aes.Decrypt(sealedBytes.AsSpan(Magic.Length, NonceSize), sealedBytes.AsSpan(head), sealedBytes.AsSpan(Magic.Length + NonceSize, TagSize), plain, Encoding.UTF8.GetBytes(path));
        }
        catch (AuthenticationTagMismatchException)
        {
            throw new InvalidDataException($"{path} does not open with this key.");
        }
        return plain;
    }

    /// <summary>A stream that adds what is written to it to a hash, and keeps only how much.</summary>
    private sealed class HashSink(IncrementalHash hash) : Stream
    {
        private long _length;

        public override bool CanRead => false;
        public override bool CanSeek => false;
        public override bool CanWrite => true;
        public override long Length => _length;

        public override long Position
        {
            get => _length;
            set => throw new NotSupportedException();
        }

        public override void Write(byte[] buffer, int offset, int count)
        {
            hash.AppendData(buffer, offset, count);
            _length += count;
        }

        public override void Flush()
        {
        }

        public override int Read(byte[] buffer, int offset, int count) => throw new NotSupportedException();

        public override long Seek(long offset, SeekOrigin origin) => throw new NotSupportedException();

        public override void SetLength(long value) => throw new NotSupportedException();
    }

    /// <summary>
    /// Runs <paramref name="body"/> for every item on four threads, and throws the first failure as itself (not wrapped),
    /// so the import's handling of a broken pack or a full disk catches it.
    /// </summary>
    private static void Each<T>(IEnumerable<T> items, ParallelOptions options, Action<T> body)
    {
        try
        {
            Parallel.ForEach(items, options, body);
        }
        catch (AggregateException failure) when (failure.InnerExceptions.Count > 0)
        {
            System.Runtime.ExceptionServices.ExceptionDispatchInfo.Capture(failure.InnerExceptions[0]).Throw();
        }
    }

    private static readonly JsonSerializerOptions Json = new() { WriteIndented = false };

    /// <summary>The MAC of the key that a manifest carries, so a wrong key is told before anything is opened.</summary>
    public static string Check(byte[] key) => Convert.ToHexString(HMACSHA256.HashData(key, "Machines Remake asset pack check"u8));

    private static string Id(IEnumerable<Entry> entries) =>
        Convert.ToHexString(SHA256.HashData(Encoding.UTF8.GetBytes(string.Join("\n", entries.Select(entry => $"{entry.Path}\t{entry.Sha256}")))))[..16];

    /// <summary>A file's time in milliseconds since 1970, UTC, as kept in the manifest.</summary>
    public static long Time(string file) => (long)(File.GetLastWriteTimeUtc(file) - DateTime.UnixEpoch).TotalMilliseconds;

    /// <summary>Written whole or not at all: an import stopped half way must not leave a broken file behind.</summary>
    public static void Write(string file, byte[] bytes)
    {
        var writing = $"{file}.{Environment.CurrentManagedThreadId}.tmp";
        File.WriteAllBytes(writing, bytes);
        File.Move(writing, file, overwrite: true);
    }
}
