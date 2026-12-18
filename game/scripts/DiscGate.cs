namespace Machines.Game;

/// <summary>
/// The packaged game starts only with the Machines CD: CD 1 in a drive, or a disc image of it mounted as one (Windows
/// opens an <c>.iso</c> as a drive with a double click, Linux desktops mount it with their disc image mounter). A copy of
/// the game installed on a hard disk does not count. Nothing is imported from the CD: everything the game reads comes
/// from the sealed asset pack, which the game downloads itself (<see cref="AssetDownload"/>); the CD is the key that
/// opens what is downloaded, and the check at every start. A build without <c>variant.txt</c> (a checkout, the editor)
/// has no gate. MACHINES_NO_CD_CHECK=1 skips the gate for automated runs and tests. The page the player sees is
/// <see cref="DiscGatePage"/>; what is decided here needs no Godot, so the tests run it.
/// </summary>
public static class DiscGate
{
    /// <summary>What the start does.</summary>
    public enum Verdict
    {
        /// <summary>No gate: the build is no packaged one, or the gate is skipped.</summary>
        Open,

        /// <summary>No CD 1 found: the player is asked to put it in.</summary>
        Insert,

        /// <summary>The CD is there and the assets are not all there as the server lists them: they are downloaded.</summary>
        Update,

        /// <summary>The CD is there and the assets are current: the game goes on to its menus.</summary>
        Play,
    }

    /// <summary>The start's verdict from what is there.</summary>
    public static Verdict Decide(bool packaged, bool skipped, bool discFound, bool current) =>
        !packaged || skipped ? Verdict.Open
        : !discFound ? Verdict.Insert
        : current ? Verdict.Play
        : Verdict.Update;

    /// <summary>MACHINES_NO_CD_CHECK=1: no gate, for automated runs and tests.</summary>
    public static bool Skipped => Environment.GetEnvironmentVariable("MACHINES_NO_CD_CHECK") == "1";

    /// <summary>The gate has been passed in this run of the game (it is asked once per start).</summary>
    public static bool Passed { get; set; }

    /// <summary>The build in <paramref name="root"/> is a packaged one: it names its variant (<see cref="AssetDownload.Variant"/>).</summary>
    public static bool Packaged(string root) => AssetDownload.Variant(root) is not null;

    /// <summary>Where a part of the pack opens to: <c>classic/</c> and <c>game-copy/</c> beside the game.</summary>
    public static string Target(string root, string part) =>
        Path.Combine(root, part == AssetPack.OriginalPart ? CopyFolder : "classic");

    /// <summary>The folder the original's files open into, beside the game.</summary>
    public const string CopyFolder = "game-copy";

    /// <summary>The first of the places that is CD 1 and opens the pack, with its key; or why none did.</summary>
    public sealed record Found(string? Place, byte[]? Key, bool OtherDisc);

    /// <summary>
    /// Looks for CD 1 in <paramref name="places"/> (drives' roots, folders or disc images; see <see cref="GameDisc.Drives"/>)
    /// whose key gives <paramref name="check"/> (<see cref="AssetPack.Check"/>; any CD 1 where it is not known yet, before
    /// the first list came). <see cref="Found.OtherDisc"/> tells that a Machines CD 1 was there but its files did not
    /// give the key (another edition, a broken disc).
    /// </summary>
    public static Found Find(IEnumerable<string> places, string? check)
    {
        var other = false;
        foreach (var place in places)
        {
            try
            {
                using var disc = GameDisc.Open(place);
                if (disc is null || GameDisc.Which(disc) != GameDisc.Kind.One)
                    continue;
                var key = AssetPack.Key(disc);
                if (check is null || AssetPack.Check(key) == check)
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

    /// <summary>The key's check of the assets downloaded before (their kept list), or null before the first download.</summary>
    public static string? KnownCheck(string root) =>
        AssetDownload.Variant(root) is { } variant ? AssetDownload.Kept(root, variant)?.Remote.Check : null;

    /// <summary>
    /// Downloads and opens the assets with CD 1 at <paramref name="source"/> (a drive, a folder of what is on it or a
    /// disc image), as MACHINES_IMPORT asks for; an installed copy does not open them. Throws
    /// <see cref="InvalidDataException"/> where <paramref name="source"/> is not CD 1 or does not open them, and
    /// <see cref="AssetDownload.DownloadException"/> where the download fails.
    /// </summary>
    public static void UpdateFrom(string root, string source, Action<string> say)
    {
        var variant = AssetDownload.Variant(root) ?? throw new InvalidDataException("This build names no variant (variant.txt).");
        var found = Find([source], KnownCheck(root));
        if (found.Key is null)
            throw new InvalidDataException(found.OtherDisc
                ? "That CD's files are not those of the Machines CD this version was made with."
                : "That is not the first Machines CD, nor a disc image of it.");
        AssetDownload.UpdateWith(root, variant, found.Key, AssetDownload.Source(AssetDownload.Address), say);
    }
}
