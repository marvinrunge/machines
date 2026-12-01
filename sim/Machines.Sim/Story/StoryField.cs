using System.Numerics;
using Machines.Sim.Survival;

namespace Machines.Sim.Story;

/// <summary>
/// What there is to do with Use on open ground, where no deck marks it (act 1): spots the director names
/// (<see cref="Then.Spot"/>), each a place, what doing it takes and how long Use must be held there. The Locator holds Use
/// within <see cref="Reach"/> and stands still; done, the spot is gone and its <see cref="StoryMarks.Done"/> flag set. A
/// spot that needs a Grunt (<see cref="NeedsGrunt"/>, a stuck hatch to lever open) is done only with a Grunt standing by.
/// </summary>
public sealed class StoryField
{
    /// <summary>The Use target of a spot: <c>spot:&lt;name&gt;</c>.</summary>
    public const string Target = "spot:";

    /// <summary>How near the Locator must stand to a spot, metres from its middle.</summary>
    public const float Reach = 4.5f;

    /// <summary>How near a Grunt must stand for a spot that needs one, metres from the spot.</summary>
    public const float GruntReach = 9;

    /// <summary>The spots there are, by name.</summary>
    public SortedDictionary<string, StorySpot> Spots { get; } = new(StringComparer.Ordinal);

    /// <summary>How long each holder (by player id) has held Use on its spot, in ticks.</summary>
    public SortedDictionary<int, int> Held { get; } = [];

    public bool Any => Spots.Count > 0 || Held.Count > 0;

    public long Fingerprint()
    {
        var hash = new WiredHash();
        foreach (var (name, spot) in Spots)
        {
            hash.Mix(name);
            hash.Mix(BitConverter.SingleToInt32Bits(spot.At.X));
            hash.Mix(BitConverter.SingleToInt32Bits(spot.At.Y));
            hash.Mix(BitConverter.SingleToInt32Bits(spot.Seconds));
            hash.Mix(spot.NeedsGrunt ? 1 : 0);
            hash.Mix(spot.Loud ? 1 : 0);
            hash.Mix(BitConverter.SingleToInt32Bits(spot.Bmu));
            hash.Mix(spot.Uses ?? "");
        }
        foreach (var (player, ticks) in Held)
        {
            hash.Mix(player);
            hash.Mix(ticks);
        }
        return hash.Value;
    }
}

/// <summary>
/// A spot to use on open ground: where it is, how long Use is held to do it, whether a Grunt must stand by, and whether
/// doing it is loud (the clatter carries: <see cref="StoryField"/> lures the hunters to it), and how many BMU of the trio's
/// stock it costs (<see cref="StoryRun.Scrap"/>, act 1's workshop: paid when it is done, not begun without them), and which kind
/// of kept find it uses up (<see cref="Uses"/>: act 1's old Grunts' cores, <c>core:grunt_proto</c>), not begun without one.
/// </summary>
public sealed record StorySpot(Vector2 At, float Seconds, bool NeedsGrunt = false, bool Loud = false, float Bmu = 0, string? Uses = null);

/// <summary>The finds a spot uses up (<see cref="StorySpot.Uses"/>): which are kept and not used yet, and one used (kept as <c>used:&lt;find&gt;</c>).</summary>
public static class StoryUses
{
    public const string UsedKind = "used:";

    /// <summary>The kept finds of a kind (by their part, <see cref="StoryParts.Plain"/>) not used yet, in order.</summary>
    public static IEnumerable<string> Unused(StoryRun run, string kind) =>
        run.Salvage.Where(f => StoryParts.Plain(f) == kind && !run.Salvage.Contains(UsedKind + f)).Order(StringComparer.Ordinal);

    /// <summary>A find used up: kept as used from now on; the view hears <c>kept used:&lt;find&gt;</c> (the host's save keeps it).</summary>
    public static string Use(StoryRun run, string find)
    {
        var used = UsedKind + find;
        run.Salvage.Add(used);
        return used;
    }
}
