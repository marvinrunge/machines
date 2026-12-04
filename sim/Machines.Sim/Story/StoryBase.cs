using System.Numerics;
using Machines.Sim.Survival;

namespace Machines.Sim.Story;

/// <summary>
/// The trio's base at the pod as a run holds it (act 2's section 2, "Brückenkopf", <see cref="Act2"/>): the Dozer the pod's
/// fabricator built, what the fabricator is making now, the sites the Locator told the Dozer to build and the one it is at,
/// the searchlights that stand, and the night's raid. What is built for good the story keeps as finds (<c>base:…</c>,
/// <see cref="Kind"/>), so that it stands again from every checkpoint; this is the run's own state beside it.
/// </summary>
public sealed class StoryBase
{
    /// <summary>A thing of the base as the story keeps it: <c>base:dozer</c>, <c>base:wall_n</c>, <c>base:light_e</c>.</summary>
    public const string Kind = "base:";

    /// <summary>The Dozer's machine, or 0 while there is none (never built, or destroyed).</summary>
    public int Dozer { get; set; }

    /// <summary>What the fabricator is making (<c>dozer</c>, <c>grunt</c>), or null; and the game time it is done.</summary>
    public string? Making { get; set; }

    public float MakingDue { get; set; }

    /// <summary>The sites the Locator ordered, in order; the first is the one the Dozer is driving to or building.</summary>
    public List<string> Queue { get; } = [];

    /// <summary>The game time the Dozer began to build the first site of the queue, or null while it is still on its way.</summary>
    public float? BuildingSince { get; set; }

    /// <summary>The searchlights that stand: the middle of each one's pool of light on the ground, and its radius.</summary>
    public List<(Vector2 Pool, float Radius)> Lights { get; } = [];

    /// <summary>The game time the night was called (the watch kept), or null by day.</summary>
    public float? NightAt { get; set; }

    /// <summary>How many of the raid's waves have been sent, the game time the last one was, and how strong the squad was at nightfall.</summary>
    public int Waves { get; set; }

    public float WaveAt { get; set; }

    public int Strength { get; set; }

    /// <summary>The game time the raid was beaten off, or null.</summary>
    public float? HeldAt { get; set; }

    /// <summary>Whether a point lies in a searchlight's pool.</summary>
    public bool Lit(Vector2 at)
    {
        foreach (var (pool, radius) in Lights)
        {
            if (Vector2.DistanceSquared(pool, at) <= radius * radius)
                return true;
        }
        return false;
    }

    public bool Any => Dozer != 0 || Making is not null || Queue.Count > 0 || Lights.Count > 0 || NightAt is not null;

    public long Fingerprint()
    {
        var hash = new WiredHash();
        hash.Mix(Dozer);
        hash.Mix(Making ?? "");
        hash.Mix(BitConverter.SingleToInt32Bits(MakingDue));
        foreach (var site in Queue)
            hash.Mix(site);
        hash.Mix(BitConverter.SingleToInt32Bits(BuildingSince ?? -1));
        foreach (var (pool, radius) in Lights)
        {
            hash.Mix(BitConverter.SingleToInt32Bits(pool.X));
            hash.Mix(BitConverter.SingleToInt32Bits(pool.Y));
            hash.Mix(BitConverter.SingleToInt32Bits(radius));
        }
        hash.Mix(BitConverter.SingleToInt32Bits(NightAt ?? -1));
        hash.Mix(Waves);
        hash.Mix(BitConverter.SingleToInt32Bits(WaveAt));
        hash.Mix(Strength);
        hash.Mix(BitConverter.SingleToInt32Bits(HeldAt ?? -1));
        return hash.Value;
    }
}
