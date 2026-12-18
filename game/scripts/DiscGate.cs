namespace Machines.Game;

/// <summary>
/// The packaged game starts only with the Machines CD: CD 1 in a drive, or a disc image of it mounted as one (Windows
/// opens an <c>.iso</c> as a drive with a double click, Linux desktops mount it with their disc image mounter). A copy of
/// the game installed on a hard disk does not count. Nothing is imported from the CD: everything the game reads comes
/// from the asset pack beside it (<see cref="AssetPack"/>); the CD is the key that opens the pack the first time, and
/// the check at every start after. A download without the pack (a checkout, the plain release) has no gate.
/// MACHINES_NO_CD_CHECK=1 skips the gate for automated runs and tests. The page the player sees is
/// <see cref="DiscGatePage"/>; what is decided here needs no Godot, so the tests run it.
/// </summary>
public static class DiscGate
{
    /// <summary>What the start does.</summary>
    public enum Verdict
    {
        /// <summary>No gate: the download has no pack, or the gate is skipped.</summary>
        Open,

        /// <summary>No CD 1 found: the player is asked to put it in.</summary>
        Insert,

        /// <summary>The CD is there and the pack not yet opened (a first start, or an update that brought a new pack).</summary>
        Unlock,

        /// <summary>The CD is there and the pack opened: the game goes on to its menus.</summary>
        Play,
    }

    /// <summary>The start's verdict from what is there.</summary>
    public static Verdict Decide(bool packed, bool skipped, bool discFound, bool unpacked) =>
        !packed || skipped ? Verdict.Open
        : !discFound ? Verdict.Insert
        : unpacked ? Verdict.Play
        : Verdict.Unlock;

    /// <summary>MACHINES_NO_CD_CHECK=1: no gate, for automated runs and tests.</summary>
    public static bool Skipped => Environment.GetEnvironmentVariable("MACHINES_NO_CD_CHECK") == "1";

    /// <summary>The gate has been passed in this run of the game (it is asked once per start).</summary>
    public static bool Passed { get; set; }

    /// <summary>The folder of a part of the pack beside the game in <paramref name="root"/>.</summary>
    public static string PartFolder(string root, string part) => Path.Combine(root, AssetPack.FolderName, part);

    /// <summary>Where a part of the pack opens to: <c>classic/</c> and <c>game-copy/</c> beside the game.</summary>
    public static string Target(string root, string part) =>
        Path.Combine(root, part == AssetPack.OriginalPart ? CopyFolder : "classic");

    /// <summary>The folder the original's files open into, beside the game.</summary>
    public const string CopyFolder = "game-copy";

    private static readonly string[] Parts = [AssetPack.ClassicPart, AssetPack.OriginalPart];

    /// <summary>The download in <paramref name="root"/> carries the pack (at least its part of the remake's assets).</summary>
    public static bool Packed(string root) => File.Exists(Path.Combine(PartFolder(root, AssetPack.ClassicPart), AssetPack.ManifestName));

    /// <summary>Every part of the pack there is has been opened, as it is now (an update brings a new one to open).</summary>
    public static bool Unpacked(string root) =>
        Parts.All(part => AssetPack.Read(PartFolder(root, part)) is not { } manifest || AssetPack.Opened(Target(root, part)) == manifest.Id);

    /// <summary>The first of <paramref name="places"/> that is CD 1 and opens the pack, with its key; or why none did.</summary>
    public sealed record Found(string? Place, byte[]? Key, bool OtherDisc);

    /// <summary>
    /// Looks for CD 1 in <paramref name="places"/> (drives' roots, folders or disc images; see <see cref="GameDisc.Drives"/>)
    /// whose files open the pack in <paramref name="root"/>. <see cref="Found.OtherDisc"/> tells that a Machines CD 1 was
    /// there but its files did not open it (another edition, a broken disc).
    /// </summary>
    public static Found Find(string root, IEnumerable<string> places)
    {
        var manifest = AssetPack.Read(PartFolder(root, AssetPack.ClassicPart));
        var other = false;
        foreach (var place in places)
        {
            try
            {
                using var disc = GameDisc.Open(place);
                if (disc is null || GameDisc.Which(disc) != GameDisc.Kind.One)
                    continue;
                var key = AssetPack.Key(disc);
                if (manifest is not null && AssetPack.Opens(manifest, key))
                    return new Found(place, key, false);
                other = true;
            }
            catch (Exception exception) when (exception is IOException or UnauthorizedAccessException or InvalidDataException or EndOfStreamException)
            {
                other = true;
            }
        }
        return new Found(null, null, other);
    }

    /// <summary>
    /// Opens every part of the pack in <paramref name="root"/> with <paramref name="key"/> into its folder, telling how
    /// many files of all are done. Throws <see cref="InvalidDataException"/> where the key does not open it or a file is
    /// not as its manifest says, and the errors of a full or locked disk.
    /// </summary>
    public static void Unlock(string root, byte[] key, Action<int, int> progress)
    {
        var parts = Parts.Select(part => (Part: part, Manifest: AssetPack.Read(PartFolder(root, part)))).Where(each => each.Manifest is not null).ToList();
        var total = parts.Sum(each => each.Manifest!.Files.Count);
        var before = 0;
        foreach (var (part, manifest) in parts)
        {
            var target = Target(root, part);
            Directory.CreateDirectory(target);
            var offset = before;
            AssetPack.Install(PartFolder(root, part), target, key, (done, _) => progress(offset + done, total));
            before += manifest!.Files.Count;
        }
        CaseFiles.Forget();
    }

    /// <summary>
    /// Opens the pack with CD 1 at <paramref name="source"/> (a drive, a folder of what is on it or a disc image), as
    /// MACHINES_IMPORT asks for; an installed copy does not open it. Throws <see cref="InvalidDataException"/> where
    /// <paramref name="source"/> is not CD 1 or does not open the pack.
    /// </summary>
    public static void UnlockFrom(string root, string source, Action<int, int> progress)
    {
        var found = Find(root, [source]);
        if (found.Key is null)
            throw new InvalidDataException(found.OtherDisc
                ? "That CD's files are not those of the Machines CD this version was made with."
                : "That is not the first Machines CD, nor a disc image of it.");
        Unlock(root, found.Key, progress);
    }
}
