using System.Numerics;
using Machines.Sim.World;

namespace Machines.Sim.Survival;

/// <summary>
/// A boss of a growing arena (docs/KAMPF-PLAN.md, section 6; the user 2026-12-27: "In der Arena soll es mehrere Boss-Varianten
/// geben"): the machine it is, and what its fall brings the team beside the experience and the credits.
/// </summary>
/// <param name="Damage">The share a team's heroes hit harder after it.</param>
/// <param name="Speed">The share they drive faster.</param>
public sealed record ArenaBossKind(string Id, string Name, ArenaTroopKind Machine, float Damage, float Speed);

/// <summary>The two bosses, who take turns, and the measures of their attacks. Damage is always a share of the victim's whole life.</summary>
public static class ArenaBosses
{
    public const string Bumblebee = "bumblebee", Gorilla = "gorilla";

    public static readonly IReadOnlyList<ArenaBossKind> All =
    [
        new(Bumblebee, "Bumblebee", new("ADMINISTRATOR", "BOSS", 4, "LR_PLASMA_CANNON1_X2_T_BEE_BOMB", 7.2f, 0, 220, 160), 0, 0.15f),
        new(Gorilla, "Gorilla", ArenaCatalogue.Boss, 0.2f, 0),
    ];

    public static ArenaBossKind Of(string id) => All.First(b => b.Id == id);

    /// <summary>Seconds it is announced before it comes.</summary>
    public const float Announced = 30;

    /// <summary>
    /// How far from home it is out of patience, the seconds that lasts and the seconds it takes to come back; what it takes of a
    /// hit on its way home, and the share of its life it mends then a second.
    /// </summary>
    public const float Far = 40, PatienceTime = 8, PatienceBack = 5, HomeShare = 0.1f, HomeMend = 0.1f;

    /// <summary>Seconds without a hit or anyone near after which nobody fights it any more.</summary>
    public const float Forgets = 6;

    /// <summary>The share of its life below which it fights harder.</summary>
    public const float Low = 0.4f;

    // ---- the Gorilla -------------------------------------------------------------------------------

    public const float PunchWarns = 1.2f, PunchReach = 18, PunchHalf = 38, PunchDamage = 0.15f, PunchLift = 1;
    public const float RocketWarns = 1.5f, RocketRadius = 6, RocketDamage = 0.12f, RocketApart = 0.06f;
    public const int Rockets = 5;
    public const float SweepWarns = 1, SweepRadius = 15, SweepDamage = 0.08f, SweepPush = 10, SweepAfter = 6;

    /// <summary>What it takes of a hit from the front and from behind, each a third of the way round; and the degrees a second it turns.</summary>
    public const float FrontShare = 0.5f, BackShare = 1.5f, Turn = 45;

    /// <summary>How long the core glows, the share of its life that bursts it from behind in that time, what the burst takes and how long it lies still.</summary>
    public const float CoreTime = 4, CoreTimeLow = 5, CoreLoad = 0.025f, CoreBurst = 0.08f, CoreSlump = 2;

    // ---- the Bumblebee -----------------------------------------------------------------------------

    /// <summary>The ball charges so long before its ground is marked, and falls so long after; two at once lie so far apart.</summary>
    public const float BallCharges = 1, BallWarns = 1.6f, BallRadius = 12, BallDamage = 0.18f, BallApart = 32;

    /// <summary>The share of its life that bursts the ball while it charges, and what that takes.</summary>
    public const float BallLoad = 0.04f, BallBurst = 0.06f;

    /// <summary>The blue field a ball leaves.</summary>
    public const float FieldTime = 4, FieldSlow = 0.35f;

    public const float FlightWarns = 1.5f, FlightLength = 40, FlightWidth = 6, FlightEvery = 0.5f, FlightDamage = 0.12f;
    public const int FlightBombs = 4;

    /// <summary>How long it sits and cools after a flight, and what it takes of a hit meanwhile.</summary>
    public const float LandedTime = 5, LandedShare = 1.25f;

    public const float StingWarns = 0.6f, StingWidth = 2.5f, StingEvery = 0.1f, StingDamage = 0.02f;
    public const int Stings = 6;
}

/// <summary>How a fight against a boss of a growing arena stands; the marks of its attacks lie among the arena's zones, as team -1's.</summary>
public sealed class ArenaBossFight(ArenaBossKind kind, int id)
{
    public ArenaBossKind Kind { get; } = kind;

    /// <summary>The machine's.</summary>
    public int Id { get; } = id;

    /// <summary>Whether someone has woken it, how much patience it has left (0 to 1), and whether it is on its way home without any.</summary>
    public bool Awake { get; internal set; }

    public float Patience { get; internal set; } = 1;

    public bool GoesHome { get; internal set; }

    /// <summary>The attack it makes, by its mark's kind, and from when until when; empty between two.</summary>
    public string Attack { get; internal set; } = "";

    public float AttackFrom { get; internal set; }

    public float AttackUntil { get; internal set; }

    /// <summary>When the next attack may begin, and how many it has made.</summary>
    internal float NextAt { get; set; }

    internal int Count { get; set; }

    /// <summary>When somebody last fought it, and since when someone has stood close behind it.</summary>
    internal float FoughtAt { get; set; } = float.NegativeInfinity;

    internal float BehindSince { get; set; } = float.PositiveInfinity;

    /// <summary>While the Gorilla's core glows, and how much of what bursts it has gone in (0 to 1).</summary>
    public float CoreFrom { get; internal set; } = float.PositiveInfinity;

    public float CoreUntil { get; internal set; } = float.NegativeInfinity;

    public float CoreLoad { get; internal set; }

    /// <summary>Until when it lies still after a burst.</summary>
    public float SlumpUntil { get; internal set; } = float.NegativeInfinity;

    /// <summary>While the Bumblebee's blue ball charges, and how much of what bursts it has gone in (0 to 1).</summary>
    public float BallFrom { get; internal set; } = float.PositiveInfinity;

    public float BallUntil { get; internal set; } = float.NegativeInfinity;

    public float BallLoad { get; internal set; }

    /// <summary>Whether it has left the Bumblebee and falls.</summary>
    public bool BallLaid { get; internal set; }

    /// <summary>While it sits on the ground after a flight.</summary>
    public float LandedFrom { get; internal set; } = float.PositiveInfinity;

    public float LandedUntil { get; internal set; } = float.NegativeInfinity;

    /// <summary>The way of a flight under way: from where it sets out, and where its strip begins and ends.</summary>
    internal Vector2 FlightAt { get; set; }

    internal Vector2 FlightStart { get; set; }

    internal Vector2 FlightEnd { get; set; }

    /// <summary>Who burst the core or the ball; dealt with at the next tick.</summary>
    internal PlayerId? BurstBy { get; set; }

    /// <summary>What each player has lately done to it, by their number: it turns to whoever hurt it most.</summary>
    internal SortedDictionary<int, float> Hurt { get; } = [];

    /// <summary>When its shield last held off a hit from outside its circle.</summary>
    public float ShieldedAt { get; internal set; } = float.NegativeInfinity;

    public bool CoreGlows(float now) => now >= CoreFrom && now < CoreUntil;

    public bool BallCharges(float now) => now >= BallFrom && now < BallUntil;

    public bool Landed(float now) => now >= LandedFrom && now < LandedUntil;

    public bool Slumped(float now) => now < SlumpUntil;

    internal void MixInto(Action<long> mix)
    {
        foreach (var value in (ReadOnlySpan<float>)[Patience, AttackFrom, AttackUntil, NextAt, FoughtAt, BehindSince, CoreFrom, CoreUntil, CoreLoad, SlumpUntil,
            BallFrom, BallUntil, BallLoad, LandedFrom, LandedUntil, FlightStart.X, FlightStart.Y, FlightEnd.X, FlightEnd.Y])
            mix(BitConverter.SingleToInt32Bits(value));
        mix((Awake ? 1 : 0) + (GoesHome ? 2 : 0) + (BallLaid ? 4 : 0));
        mix(Count);
        mix(BurstBy?.Value ?? -1);
        foreach (var (player, hurt) in Hurt)
        {
            mix(player);
            mix(BitConverter.SingleToInt32Bits(hurt));
        }
    }
}
