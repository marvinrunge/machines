using System.Security.Cryptography;
using Machines.Game;

namespace Machines.Tests.Import;

/// <summary>The game's own updates (<see cref="GameUpdate"/>, <see cref="GameSwap"/>), on a made-up game in a folder and a server that is another folder.</summary>
public sealed class GameUpdateTests : IDisposable
{
    private static readonly TimeSpan Short = TimeSpan.FromMilliseconds(300);

    private readonly string _folder = Path.Combine(Path.GetTempPath(), "machines-update-" + Guid.NewGuid().ToString("N"));
    private readonly ECDsa _key = ECDsa.Create(ECCurve.NamedCurves.nistP256);

    private string Game => Path.Combine(_folder, "game");

    private string Server => Path.Combine(_folder, "server");

    private string PublicKey => Convert.ToBase64String(_key.ExportSubjectPublicKeyInfo());

    public void Dispose()
    {
        _key.Dispose();
        if (Directory.Exists(_folder))
            Directory.Delete(_folder, recursive: true);
    }

    private static byte[] Noise(int seed, int length)
    {
        var bytes = new byte[length];
        new Random(seed).NextBytes(bytes);
        return bytes;
    }

    private static byte[] Old { get; } = Noise(1, 12_000_000);

    /// <summary>The old big file with a piece put in, so everything after it lies elsewhere.</summary>
    private static byte[] New { get; } = [.. Old[..5_000_000], .. Noise(2, 70_001), .. Old[5_000_000..]];

    private static Dictionary<string, byte[]> First => new() { ["Machines.exe"] = Noise(3, 5000), ["Machines.pck"] = Old, ["data/gone.xml"] = [1, 2, 3], ["data/kept.xml"] = [4, 5] };

    private static Dictionary<string, byte[]> Second => new() { ["Machines.exe"] = Noise(4, 6000), ["Machines.pck"] = New, ["data/kept.xml"] = [4, 5], ["data/more/new.xml"] = [7] };

    private static GameUpdate.Release Make(Dictionary<string, byte[]> files, string version) => new(GameUpdate.Format, "standard", "windows", version, "abc", "news", "Machines.exe",
        files.Select(file =>
        {
            var (chunks, sha, size) = GameUpdate.Chunks(new MemoryStream(file.Value));
            return new GameUpdate.GameFile(file.Key, size, sha, file.Key == "Machines.exe", chunks);
        }).ToList());

    private void Install()
    {
        foreach (var (path, bytes) in First)
            Put(Path.Combine(Game, path), bytes);
        Put(Path.Combine(Game, GameUpdate.ListName), GameUpdate.Serialize(Make(First, "0.9.10")));
        Put(Path.Combine(Game, "classic", "mine.txt"), [9]);
    }

    private void Publish(Dictionary<string, byte[]> files, string version, ECDsa? key = null)
    {
        var release = Make(files, version);
        Put(Path.Combine(Server, GameUpdate.SignedKey("standard", "windows")), GameUpdate.Sign(GameUpdate.Serialize(release), key ?? _key));
        foreach (var file in release.Files)
        {
            var at = 0;
            foreach (var chunk in file.Chunks)
            {
                Put(Path.Combine(Server, GameUpdate.ChunkKey(chunk.Sha256)), GameUpdate.Pack(files[file.Path][at..(at + chunk.Size)]));
                at += chunk.Size;
            }
        }
    }

    private static void Put(string path, byte[] bytes)
    {
        Directory.CreateDirectory(Path.GetDirectoryName(path)!);
        File.WriteAllBytes(path, bytes);
    }

    /// <summary>The folder as a server, counting what is asked for; it can stop answering.</summary>
    private sealed class Counted(string folder, int stopAfter = int.MaxValue) : AssetDownload.ISource
    {
        private readonly AssetDownload.FolderSource _inner = new(folder);
        private int _chunks;

        public int Chunks => _chunks;

        public Task<(byte[]? Body, string? ETag)> List(string variant, string? etag, CancellationToken cancel) => _inner.List(variant, etag, cancel);

        public Task<(Stream Body, long From)> Object(string key, long offset, CancellationToken cancel)
        {
            if (key.StartsWith("chunks/") && Interlocked.Increment(ref _chunks) > stopAfter)
                throw new AssetDownload.DownloadException(AssetDownload.Failure.Changed, "stopped");
            return _inner.Object(key, offset, cancel);
        }
    }

    private async Task<GameUpdate.Offer> Offered() => (await GameUpdate.Look(Game, new Counted(Server), PublicKey))!;

    private void IsSecond()
    {
        foreach (var (path, bytes) in Second)
            Assert.Equal(bytes, File.ReadAllBytes(Path.Combine(Game, path)));
        Assert.False(File.Exists(Path.Combine(Game, "data", "gone.xml")));
        Assert.Equal("0.9.11", GameUpdate.Installed(Game)!.Version);
        Assert.True(File.Exists(Path.Combine(Game, "classic", "mine.txt")));
    }

    private void IsFirst()
    {
        foreach (var (path, bytes) in First)
            Assert.Equal(bytes, File.ReadAllBytes(Path.Combine(Game, path)));
        Assert.False(File.Exists(Path.Combine(Game, "data", "more", "new.xml")));
        Assert.Equal("0.9.10", GameUpdate.Installed(Game)!.Version);
    }

    [Fact]
    public void Chunks_make_up_the_file_and_a_piece_put_in_changes_only_those_around_it()
    {
        var (before, _, _) = GameUpdate.Chunks(new MemoryStream(Old));
        var (after, sha, size) = GameUpdate.Chunks(new MemoryStream(New));
        Assert.Equal(New.Length, size);
        Assert.Equal(New.Length, after.Sum(chunk => chunk.Size));
        Assert.Equal(Convert.ToHexString(SHA256.HashData(New)), sha);
        Assert.True(before.Count >= 5);
        Assert.InRange(after.Count(chunk => before.All(old => old.Sha256 != chunk.Sha256)), 1, 3);
    }

    [Fact]
    public async Task An_update_downloads_only_what_changed_and_is_put_in_place()
    {
        Install();
        Publish(Second, "0.9.11");
        var offer = await Offered();
        Assert.Equal("news", offer.Release.Notes);
        var source = new Counted(Server);
        await GameUpdate.Prepare(Game, offer, source, _ => { });
        // Until the swap the game is as it was.
        IsFirst();
        Assert.InRange(source.Chunks, 1, 6);
        Assert.True(offer.Bytes < 6_000_000);
        var plan = GameSwap.Read(Game)!;
        Assert.Equal(["data/gone.xml"], plan.Delete);
        Assert.DoesNotContain("data/kept.xml", plan.Replace);
        Assert.Null(GameSwap.Run(Game, plan, Short));
        IsSecond();
        Assert.Null(await GameUpdate.Look(Game, source, PublicKey));
    }

    [Fact]
    public async Task A_damaged_file_is_mended_with_the_update()
    {
        Install();
        Publish(Second, "0.9.11");
        var damaged = First["Machines.pck"].ToArray();
        damaged[100]++;
        File.WriteAllBytes(Path.Combine(Game, "Machines.pck"), damaged);
        await GameUpdate.Prepare(Game, await Offered(), new Counted(Server), _ => { });
        Assert.Null(GameSwap.Run(Game, GameSwap.Read(Game)!, Short));
        IsSecond();
    }

    [Fact]
    public async Task Stopped_half_way_it_goes_on_where_it_was()
    {
        Install();
        Publish(new() { ["Machines.exe"] = Noise(4, 6000), ["Machines.pck"] = Noise(8, 12_000_000) }, "0.9.11");
        var offer = await Offered();
        var all = offer.Release.Files.Sum(file => file.Chunks.Count);
        await Assert.ThrowsAsync<AssetDownload.DownloadException>(() => GameUpdate.Prepare(Game, offer, new Counted(Server, stopAfter: 6), _ => { }));
        Assert.Null(GameSwap.Read(Game));
        var again = new Counted(Server);
        await GameUpdate.Prepare(Game, offer, again, _ => { });
        Assert.InRange(again.Chunks, 1, all - 1);
        Assert.NotNull(GameSwap.Read(Game));
    }

    [Fact]
    public async Task Only_a_newer_list_signed_with_the_key_is_an_update()
    {
        Install();
        Assert.Null(await GameUpdate.Look(Game, new Counted(Server), PublicKey));
        Publish(Second, "0.9.9");
        Assert.Null(await GameUpdate.Look(Game, new Counted(Server), PublicKey));
        Publish(Second, "0.9.11");
        Assert.NotNull(await GameUpdate.Look(Game, new Counted(Server), PublicKey));
        var file = Path.Combine(Server, GameUpdate.SignedKey("standard", "windows"));
        var signed = File.ReadAllBytes(file);
        signed[^20]++;
        File.WriteAllBytes(file, signed);
        Assert.Null(await GameUpdate.Look(Game, new Counted(Server), PublicKey));
        using var other = ECDsa.Create(ECCurve.NamedCurves.nistP256);
        Publish(Second, "0.9.11", other);
        Assert.Null(await GameUpdate.Look(Game, new Counted(Server), PublicKey));
    }

    [Fact]
    public async Task A_broken_chunk_is_not_taken()
    {
        Install();
        Publish(Second, "0.9.11");
        var offer = await Offered();
        var exe = offer.Release.Files.First(file => file.Path == "Machines.exe").Chunks[0];
        Put(Path.Combine(Server, GameUpdate.ChunkKey(exe.Sha256)), GameUpdate.Pack(Noise(99, exe.Size)));
        var failure = await Assert.ThrowsAsync<AssetDownload.DownloadException>(() => GameUpdate.Prepare(Game, offer, new Counted(Server), _ => { }));
        Assert.Equal(AssetDownload.Failure.Broken, failure.Kind);
        Assert.Null(GameSwap.Read(Game));
    }

    [Fact]
    public async Task Where_a_file_cannot_be_replaced_the_old_version_comes_back()
    {
        Install();
        Publish(Second, "0.9.11");
        await GameUpdate.Prepare(Game, await Offered(), new Counted(Server), _ => { });
        var plan = GameSwap.Read(Game)!;
        // The last of them is not there: all done before it is undone.
        File.Delete(Path.Combine(Game, GameSwap.WorkFolder, GameSwap.NewFolder, plan.Replace[^1]));
        Assert.NotNull(GameSwap.Run(Game, plan, Short));
        IsFirst();
        // And it can be tried again.
        await GameUpdate.Prepare(Game, await Offered(), new Counted(Server), _ => { });
        Assert.Null(GameSwap.Run(Game, GameSwap.Read(Game)!, Short));
        IsSecond();
    }

    [Theory]
    [InlineData(1)]
    [InlineData(2)]
    [InlineData(3)]
    public async Task Cut_off_in_the_middle_of_the_swap_it_is_finished_by_the_next_run(int done)
    {
        Install();
        Publish(Second, "0.9.11");
        await GameUpdate.Prepare(Game, await Offered(), new Counted(Server), _ => { });
        var plan = GameSwap.Read(Game)!;
        Assert.Null(GameSwap.Run(Game, plan with { Replace = plan.Replace.Take(done).ToList(), Delete = [] }, Short));
        // And one whose old file is away, but the new one not there yet.
        if (File.Exists(Path.Combine(Game, plan.Replace[done])))
        {
            var aside = Path.Combine(Game, GameSwap.WorkFolder, GameSwap.OldFolder, plan.Replace[done]);
            Directory.CreateDirectory(Path.GetDirectoryName(aside)!);
            File.Move(Path.Combine(Game, plan.Replace[done]), aside);
        }
        Assert.Null(GameSwap.Run(Game, plan, Short));
        IsSecond();
    }

    [Fact]
    public void A_list_with_a_path_outside_the_game_is_refused()
    {
        foreach (var path in new[] { "../a", "/a", "C:/a", "a/../../b", "a\\b", "", "a//b", "a\nD b" })
            Assert.False(GameSwap.Inside(path), path);
        Assert.Null(GameUpdate.Parse(GameUpdate.Serialize(Make(new() { ["../a.exe"] = [1] }, "1.0"))));
        Assert.NotNull(GameUpdate.Parse(GameUpdate.Serialize(Make(new() { ["a.exe"] = [1], ["empty.txt"] = [] }, "1.0"))));
    }

    [Fact]
    public void The_key_in_the_game_is_a_key()
    {
        using var key = ECDsa.Create();
        key.ImportSubjectPublicKeyInfo(Convert.FromBase64String(GameUpdate.PublicKey), out _);
        Assert.Equal(256, key.KeySize);
    }
}
