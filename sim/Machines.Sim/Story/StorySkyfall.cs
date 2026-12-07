using System.Numerics;
using Machines.Sim.Survival;

namespace Machines.Sim.Story;

/// <summary>
/// The wreckage that comes down (act 1, by day): the mothership broke up over the crash planet, and what is left of it in
/// orbit keeps falling. Most of it burns up (the view's sky shows that by itself, AlienSky.MeteorAt); a piece now and
/// then is big enough to reach the ground. Each is announced <see cref="Warning"/> ticks before it strikes (the cue
/// <c>skyfall</c> with its number, the ticks and the reach, at the place), so that whoever stands there can get away, and
/// strikes with the cue <c>skystrike</c>: every machine within <see cref="Reach"/> loses a share of its hit points, armour
/// ignored (GameWorld.StorySkyfall). A piece is either aimed, at where the Locator will be if it keeps going as it goes
/// (only while it travels over open ground, away from the pod, and nobody of the ship hunts the trio), or a stray,
/// somewhere in sight of it and clear of the trio. Everything changes on ticks and is the same on every peer; it goes into
/// the run's checksum once the first piece is on the clock.
/// </summary>
public sealed class StorySkyfall
{
    /// <summary>A piece on its way down: its number (from 1), where it strikes, the tick it does, and whether it was aimed at the Locator's way.</summary>
    public readonly record struct Piece(int Number, Vector2 Target, long LandsAt, bool Aimed);

    /// <summary>How long before its strike a piece is announced, ticks (5 s).</summary>
    public const int Warning = 100;

    /// <summary>The first piece is announced this long after the morning came, and each further one so long after the last (the least and the most), seconds.</summary>
    public const float FirstAfter = 45, GapLeast = 35, GapMost = 75;

    /// <summary>Within the core a strike takes <see cref="CoreShare"/> of a machine's hit points; from there the share falls to <see cref="EdgeShare"/> at the reach, metres.</summary>
    public const float Core = 6, Reach = 15;

    public const float CoreShare = 0.3f, EdgeShare = 0.06f;

    /// <summary>
    /// What a strike's share is multiplied by for the trio's Grunts the computer plays and for the squad's recruits: they
    /// follow where they are led and cannot look up (the user's word for the prologue's escape: bots may cheat where it
    /// makes things simpler).
    /// </summary>
    public const float FollowerEase = 0.35f;

    /// <summary>How fast the Locator has to go to count as travelling, metres a second; how likely a piece is aimed while it does; how far off its way an aimed piece may fall, metres.</summary>
    public const float TravelSpeed = 2.5f, AimedChance = 0.6f, Scatter = 8;

    /// <summary>A stray falls this far from the Locator (the least and the most), and no nearer than <see cref="TrioClear"/> to any of the trio, metres.</summary>
    public const float StrayNear = 70, StrayFar = 260, TrioClear = 45;

    /// <summary>No piece falls this near the pod (the camp, the console, whoever mends there), nor this near a spot the story has to use, metres.</summary>
    public const float PodClear = 150, SpotClear = 30;

    /// <summary>How many pieces have been announced.</summary>
    public int Count { get; set; }

    /// <summary>The tick the next piece is announced; 0 until the morning has come.</summary>
    public long NextAt { get; set; }

    /// <summary>The tick the clock was wound (the morning): what makes one run's pieces another's.</summary>
    public long Wound { get; set; }

    /// <summary>Where the Locator stood at the last full second and at the one before: how it travels.</summary>
    public Vector2 Is { get; set; }

    public Vector2 Was { get; set; }

    /// <summary>The pieces on their way down, the oldest first.</summary>
    public List<Piece> Falling { get; } = [];

    /// <summary>Whether it keeps anything (the run's checksum mixes it in only then, so a run without it keeps its sums).</summary>
    public bool Any => NextAt != 0;

    /// <summary>The share of its hit points a strike takes from a machine so far from it.</summary>
    public static float Share(float distance) =>
        distance <= Core ? CoreShare
        : distance >= Reach ? 0
        : CoreShare + (EdgeShare - CoreShare) * (distance - Core) / (Reach - Core);

    /// <summary>A number from 0 to 1 that is always the same for a piece of a run and a purpose.</summary>
    public float Chance(int piece, uint purpose)
    {
        var h = (uint)piece * 0x9E3779B1u + purpose * 0x85EBCA6Bu + (uint)Wound * 0xC2B2AE35u + 0x27D4EB2Fu;
        h ^= h >> 15;
        h *= 0x2C1B3C6Du;
        h ^= h >> 12;
        h *= 0x297A2D39u;
        h ^= h >> 15;
        return (h & 0xFFFFFF) / (float)0x1000000;
    }

    /// <summary>A fingerprint of what it keeps, for the run's checksum.</summary>
    public long Fingerprint()
    {
        var hash = new WiredHash();
        hash.Mix(Count);
        hash.Mix(NextAt);
        hash.Mix(Wound);
        foreach (var at in (Vector2[])[Is, Was])
        {
            hash.Mix(BitConverter.SingleToInt32Bits(at.X));
            hash.Mix(BitConverter.SingleToInt32Bits(at.Y));
        }
        foreach (var piece in Falling)
        {
            hash.Mix(piece.Number);
            hash.Mix(BitConverter.SingleToInt32Bits(piece.Target.X));
            hash.Mix(BitConverter.SingleToInt32Bits(piece.Target.Y));
            hash.Mix(piece.LandsAt);
            hash.Mix(piece.Aimed ? 1 : 0);
        }
        return hash.Value;
    }
}
