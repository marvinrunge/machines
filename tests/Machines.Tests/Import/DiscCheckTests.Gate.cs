using Machines.Game;

namespace Machines.Tests.Import;

/// <summary>
/// The CD gate of the packaged game (<see cref="DiscGate"/>): the key comes from CD 1's cabinet as it comes from a copy
/// installed from it, only CD 1 (never an installed copy) passes the gate and opens both parts of the downloaded pack,
/// and the original's files are found on Linux whatever the case of their names. The CDs are
/// made up, as in the rest of these tests.
/// </summary>
public partial class DiscCheckTests
{
    private string InstalledCopy(string name, IEnumerable<(string Path, byte[] Bytes)> files)
    {
        var copy = Place(name);
        foreach (var (path, bytes) in files)
            Write(copy, path, bytes);
        return copy;
    }

    [Fact]
    public void The_key_from_cd_one_is_the_key_of_the_copy_installed_from_it()
    {
        var copy = InstalledCopy("installed", GameFiles);
        var key = AssetPack.Key(copy);
        using (var disc = GameDisc.Open(CdOne("cd1"))!)
            Assert.Equal(key, AssetPack.Key(disc));
        // A file the cabinet leaves on the disc is read from there, and a folder of the CD's files is the CD.
        Assert.Equal(key, AssetPack.Key(CdOne("loose", GameFiles.Select((file, i) => (file.Path, file.Bytes, i != 1)))));
        var other = GameFiles.Select(file => (file.Path, file.Path == "models.bin" ? Bytes(70_000, 5) : file.Bytes, true));
        using (var forged = GameDisc.Open(CdOne("forged", other))!)
            Assert.NotEqual(key, AssetPack.Key(forged));
    }

    /// <summary>
    /// A bucket in a folder, laid out as R2's (<see cref="AssetDownload.FolderSource"/>): the remake's assets and the
    /// original's files sealed with the copy's key, and the standard list of them.
    /// </summary>
    private string Bucket(string copy)
    {
        var classic = Place("made/classic");
        Write(classic, @"models\red\GRUNT_1.json", Bytes(300, 11));
        Write(classic, @"films\Dogbar.ogv", Bytes(900, 12));
        Write(copy, @"flics\Dogbar.smk", Bytes(800, 13));
        Write(copy, @"models\texture4\FPAD_B.BMP", Bytes(500, 14));
        Write(copy, "machines.exe", Bytes(100, 15));
        var key = AssetPack.Key(copy);
        var packs = Place("packs");
        var parts = new Dictionary<string, AssetPack.Manifest>
        {
            [AssetPack.ClassicPart] = AssetPack.Build(classic, Path.Combine(packs, "classic"), key, (_, _) => { }),
            [AssetPack.OriginalPart] = AssetPack.Build(copy, Path.Combine(packs, "original"), key, (_, _) => { }, AssetPack.OriginalNeeded),
        };
        var remote = AssetDownload.Make("standard", DateTime.UtcNow, parts);
        var bucket = Place("bucket");
        Write(bucket, @"packs\standard.json", AssetDownload.Serialize(remote));
        foreach (var file in remote.Files)
            Write(bucket, AssetDownload.ObjectKey(file.Object), File.ReadAllBytes(Path.Combine(packs, file.Part, file.Path)));
        return bucket;
    }

    [Fact]
    public void Cd_one_passes_the_gate_and_opens_both_parts_of_the_download()
    {
        var bucket = Bucket(InstalledCopy("installed", GameFiles));
        var root = Place("game");
        File.WriteAllText(Path.Combine(root, AssetDownload.VariantName), "standard");
        Assert.True(DiscGate.Packaged(root));
        Assert.Null(DiscGate.KnownCheck(root));

        var cdTwo = Place("cd2");
        Write(cdTwo, @"flics\podland.smk", Bytes(1_000, 8));
        var cdOne = CdOne("cd1");
        // Before the first list any CD 1 is taken; the list then tells whether it opens it.
        var found = DiscGate.Find([Path.Combine(_root, "missing"), cdTwo, cdOne], DiscGate.KnownCheck(root));
        Assert.Equal(cdOne, found.Place);
        Assert.NotNull(found.Key);

        AssetDownload.UpdateWith(root, "standard", found.Key!, AssetDownload.Source(bucket), _ => { });
        Assert.True(AssetDownload.Playable(root, "standard"));
        Assert.NotNull(DiscGate.KnownCheck(root));
        Assert.True(File.Exists(Path.Combine(root, "classic", "models", "red", "GRUNT_1.json")));
        Assert.True(File.Exists(Path.Combine(root, "classic", "films", "Dogbar.ogv")));
        Assert.True(File.Exists(Path.Combine(root, DiscGate.CopyFolder, "flics", "Dogbar.smk")));
        Assert.True(File.Exists(Path.Combine(root, DiscGate.CopyFolder, "models", "texture4", "FPAD_B.BMP")));
        // The original's programs and the key's own files are not in the pack.
        Assert.False(File.Exists(Path.Combine(root, DiscGate.CopyFolder, "machines.exe")));
        Assert.False(File.Exists(Path.Combine(root, DiscGate.CopyFolder, "models.bin")));
        Assert.False(Directory.Exists(Path.Combine(root, DiscGate.CopyFolder, "pdata")));
        // Once the list is kept, CD 1 is found by its check.
        Assert.Equal(cdOne, DiscGate.Find([cdOne], DiscGate.KnownCheck(root)).Place);
    }

    [Fact]
    public void An_installed_copy_does_not_pass_the_gate_and_another_cd_is_told()
    {
        var copy = InstalledCopy("installed", GameFiles);
        var check = AssetPack.Check(AssetPack.Key(copy));
        var found = DiscGate.Find([copy], check);
        Assert.Null(found.Key);
        Assert.False(found.OtherDisc);

        var other = GameFiles.Select(file => (file.Path, file.Path == "models.bin" ? Bytes(70_000, 5) : file.Bytes, true));
        found = DiscGate.Find([CdOne("forged", other)], check);
        Assert.Null(found.Key);
        Assert.True(found.OtherDisc);
    }

    [Fact]
    public void Without_a_variant_there_is_no_gate()
    {
        var root = Place("plain");
        Assert.False(DiscGate.Packaged(root));
        Assert.Throws<InvalidDataException>(() => DiscGate.UpdateFrom(root, CdOne("cd1"), _ => { }));
        Assert.Equal(DiscGate.Verdict.Open, DiscGate.Decide(packaged: false, skipped: false, discFound: false, current: false));
    }

    [Theory]
    [InlineData(true, false, false, false, DiscGate.Verdict.Insert)]
    [InlineData(true, false, false, true, DiscGate.Verdict.Insert)]
    [InlineData(true, false, true, false, DiscGate.Verdict.Update)]
    [InlineData(true, false, true, true, DiscGate.Verdict.Play)]
    [InlineData(true, true, false, false, DiscGate.Verdict.Open)]
    [InlineData(false, false, true, true, DiscGate.Verdict.Open)]
    public void The_gate_asks_for_the_cd_until_it_is_there(bool packaged, bool skipped, bool disc, bool current, DiscGate.Verdict verdict)
    {
        Assert.Equal(verdict, DiscGate.Decide(packaged, skipped, disc, current));
    }

    [Fact]
    public void Linux_discs_are_found_by_their_file_system_wherever_they_are_mounted()
    {
        const string table = """
            /dev/nvme0n1p2 / ext4 rw,relatime 0 0
            /dev/sr0 /run/media/player/MACHINES iso9660 ro,nosuid,nodev,relatime 0 0
            /dev/loop3 /media/player/Machines\040CD\0401 udf ro,relatime 0 0
            /dev/loop4 /mnt/cd iso9660 ro 0 0
            fuseiso /home/player/iso fuse.fuseiso rw 0 0
            /dev/sdb1 /mnt/games ntfs3 rw 0 0
            """;
        Assert.Equal(["/run/media/player/MACHINES", "/media/player/Machines CD 1", "/mnt/cd", "/home/player/iso"], GameDisc.DiscMounts(table));
    }

    [Theory]
    [InlineData("models/texture4/FPAD_B.BMP", true)]
    [InlineData(@"flics\gui\v&d\vicR.bmp", true)]
    [InlineData("sounds/Bolter.wav", true)]
    [InlineData("pdata/tut1.bin", true)]
    [InlineData("data/chatmsgs.txt", true)]
    [InlineData("grenade.wav", true)]
    [InlineData("models.bin", false)]
    [InlineData("pdata/m_green.psb", false)]
    [InlineData("machines.exe", false)]
    [InlineData("SMACKW32.DLL", false)]
    [InlineData("savegame/slot1.sav", false)]
    [InlineData("Uninst.isu", false)]
    public void The_pack_carries_what_the_game_reads_of_the_original(string path, bool carried)
    {
        Assert.Equal(carried, AssetPack.OriginalNeeded(path));
    }

    [Fact]
    public void A_file_is_found_whatever_the_case_of_its_name_where_names_have_case()
    {
        var copy = Place("cased");
        Write(copy, @"Flics\Dogbar.smk", Bytes(10, 1));
        Write(copy, @"models\texture4\FPAD_B.BMP", Bytes(10, 2));
        Assert.Equal(Path.Combine(copy, "Flics", "Dogbar.smk"), CaseFiles.Resolve(Path.Combine(copy, "flics", "dogbar.smk"), caseSensitive: true), ignoreCase: OperatingSystem.IsWindows());
        Assert.Equal(Path.Combine(copy, "models", "texture4", "FPAD_B.BMP"), CaseFiles.Resolve(Path.Combine(copy, "models", "texture4", "fpad_b.bmp"), caseSensitive: true), ignoreCase: OperatingSystem.IsWindows());
        var missing = Path.Combine(copy, "flics", "outro.smk");
        Assert.Equal(missing, CaseFiles.Resolve(missing, caseSensitive: true), ignoreCase: OperatingSystem.IsWindows());
        // (Windows finds them as asked: its names ignore case.) Where names ignore case, nothing is looked up.
        Assert.Equal(Path.Combine(copy, "flics", "x.smk"), CaseFiles.Resolve(Path.Combine(copy, "flics", "x.smk"), caseSensitive: false));
    }

    /// <summary>
    /// The real CD, opt-in: MACHINES_DISC_ISO=&lt;CD 1's image&gt; and MACHINES_DISC_COPY=&lt;a copy installed by the
    /// original's setup&gt; give the same key, so a pack sealed with the copy opens with the CD.
    /// </summary>
    [Fact]
    public void The_real_cd_gives_the_key_of_the_installed_copy()
    {
        var images = Environment.GetEnvironmentVariable("MACHINES_DISC_ISO")?.Split(';');
        var installed = Environment.GetEnvironmentVariable("MACHINES_DISC_COPY");
        if (images is null || installed is null)
            return;
        using var disc = GameDisc.Open(images[0]);
        Assert.NotNull(disc);
        Assert.Equal(AssetPack.Key(installed), AssetPack.Key(disc));
    }
}
