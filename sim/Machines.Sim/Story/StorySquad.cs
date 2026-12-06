using System.Numerics;
using Machines.Sim.Survival;

namespace Machines.Sim.Story;

/// <summary>
/// The squad of act 2 (docs/STORY.md, Akt 2 im Detail: "Rekruten" and "Trupp"): machines that hung in their clamps and never
/// got the update, hacked free by the Locator. Each freed one is a recruit: an ordinary machine of the trio's race that the
/// computer drives (no seat, no person), which follows the Locator and takes its simple orders (follow, hold where it is,
/// attack what the sight rests on), given with the Grunts' own keys (<see cref="StoryOrderCommand"/>). The squad keeps which
/// clamps still hold their machine (switched off: nothing fires at it, nothing hurts it), the recruits by their machines' ids,
/// and the clamps the survivors updated before the Locator came (lost as recruits, now the ship's). A recruit is a find the
/// story keeps (<c>recruit:&lt;kind&gt;@&lt;clamp&gt;</c>), so it comes again at a checkpoint and in the next chapter; one
/// destroyed stays so (<c>lost:&lt;clamp&gt;</c> kept instead). All of it changes on ticks and goes into the checksum.
/// </summary>
public sealed class StorySquad
{
    /// <summary>A recruit as the story keeps it, and a recruit lost for good: <c>recruit:grunt1@hull_clamp_a</c>, <c>lost:hull_clamp_a</c>.</summary>
    public const string RecruitKind = "recruit:", LostKind = "lost:";

    /// <summary>The clamps that still hold their machine, by name: its actor id.</summary>
    public SortedDictionary<string, int> Hanging { get; } = new(StringComparer.Ordinal);

    /// <summary>The recruits, by their machines' ids.</summary>
    public SortedDictionary<int, Recruit> Recruits { get; } = [];

    /// <summary>The clamps the survivors updated in this run (their machines turned the ship's).</summary>
    public SortedSet<string> Updated { get; } = new(StringComparer.Ordinal);

    /// <summary>Whether a machine hangs switched off in a clamp of the squad's.</summary>
    public bool Hangs(int id) => Hanging.ContainsValue(id);

    public bool Any => Hanging.Count > 0 || Recruits.Count > 0 || Updated.Count > 0;

    public long Fingerprint()
    {
        var hash = new WiredHash();
        foreach (var (clamp, id) in Hanging)
        {
            hash.Mix(clamp);
            hash.Mix(id);
        }
        foreach (var (id, recruit) in Recruits)
        {
            hash.Mix(id);
            recruit.MixInto(hash);
        }
        foreach (var clamp in Updated)
            hash.Mix(clamp);
        return hash.Value;
    }
}

/// <summary>
/// A recruit of the squad: what the story keeps of it (<see cref="Kept"/>), its kind (<c>grunt1</c>, <c>grunt2</c>,
/// <c>reaper2</c>) and the clamp it hung in, and the Locator's last order to it: follow, hold at <see cref="Point"/>, or attack
/// <see cref="Target"/> (then follow again once that has fallen).
/// </summary>
public sealed class Recruit(string kept)
{
    public string Kept { get; } = kept;

    /// <summary>Its kind, from what is kept: <c>recruit:grunt1@hull_clamp_a</c> is a <c>grunt1</c>.</summary>
    public string Kind => StoryParts.Plain(Kept)[StorySquad.RecruitKind.Length..];

    /// <summary>The clamp it hung in.</summary>
    public string Clamp => Kept[(Kept.IndexOf('@') + 1)..];

    public CompanionOrder Order { get; set; } = CompanionOrder.Follow;

    /// <summary>Where it holds, told to.</summary>
    public Vector2 Point { get; set; }

    /// <summary>What it attacks, told to (an actor id; 0 for none).</summary>
    public int Target { get; set; }

    /// <summary>Following, it has fallen behind the one before it and sprints until it is close again (GameWorld.ThinkSquad).</summary>
    public bool CatchingUp { get; set; }

    /// <summary>
    /// The share of its top speed it goes at (GameWorld.StoryPace): 1 as any machine, more while it catches up, so that it
    /// closes up with a Locator that sprints faster than its chassis goes.
    /// </summary>
    public float KeepUp { get; set; } = 1;

    /// <summary>
    /// The share of its hit points it mends by itself each second while nobody has hurt it for
    /// <see cref="World.GameWorld.SquadMendAfter"/> seconds; 0 for a recruit that does not (act 1's old Grunts do).
    /// </summary>
    public float SelfMend { get; set; }

    /// <summary>Its hit points and armour as the squad last looked, and when they last fell (GameWorld.ThinkSquad).</summary>
    public int Whole { get; set; }

    public float HurtAt { get; set; } = float.NegativeInfinity;

    /// <summary>
    /// Badly hurt, it gives way behind the trio's Grunts and only shoots what comes to it, until it has mended enough
    /// (GameWorld.ThinkSquad; only one that mends itself does).
    /// </summary>
    public bool FallingBack { get; set; }

    internal void MixInto(WiredHash hash)
    {
        hash.Mix(Kept);
        hash.Mix((int)Order);
        hash.Mix(BitConverter.SingleToInt32Bits(Point.X));
        hash.Mix(BitConverter.SingleToInt32Bits(Point.Y));
        hash.Mix(Target);
        hash.Mix(CatchingUp ? 1 : 0);
        hash.Mix(BitConverter.SingleToInt32Bits(KeepUp));
        hash.Mix(BitConverter.SingleToInt32Bits(SelfMend));
        hash.Mix(Whole);
        hash.Mix(BitConverter.SingleToInt32Bits(HurtAt));
        hash.Mix(FallingBack ? 1 : 0);
    }
}
