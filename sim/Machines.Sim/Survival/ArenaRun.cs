using System.Numerics;
using Machines.Sim.World;

namespace Machines.Sim.Survival;

/// <summary>A building of the arena while the match lasts and after it fell.</summary>
/// <param name="Lane">The lane it stands at, or -1 in a base.</param>
/// <param name="Place">Its place among the towers of its lane, the one furthest out 0.</param>
public sealed class ArenaBuilding(Construction building, ArenaKind kind, int team, int lane, int place, ArenaWorks works)
{
    public Construction Building { get; } = building;
    public ArenaKind Kind { get; } = kind;
    public int Team { get; } = team;
    public int Lane { get; } = lane;
    public int Place { get; } = place;
    public ArenaWorks Works { get; } = works;

    public int Id => Building.Id;

    public bool Down { get; internal set; }

    /// <summary>Hit points and armour left, as a share of the whole; 0 once it is down.</summary>
    public float Left => Down ? 0 : MathF.Max(0, Building.HitPoints / (float)Building.MaxHitPoints);

    /// <summary>The hero a tower is firing at, and how often in a row it hit it.</summary>
    public int HeatTarget { get; internal set; }

    public int Heat { get; internal set; }

    /// <summary>When it was last hit, and when its team was last told.</summary>
    public float LastHitAt { get; internal set; } = float.NegativeInfinity;

    internal float ToldAt { get; set; } = float.NegativeInfinity;
}

/// <summary>A point in the middle ground.</summary>
public sealed class ArenaPointState(ArenaCapture place)
{
    public ArenaCapture Place { get; } = place;

    /// <summary>How far it is taken: -1 wholly team A's, 1 wholly team B's, 0 nobody's.</summary>
    public float Held { get; internal set; }

    /// <summary>The team it belongs to, or -1.</summary>
    public int Owner { get; internal set; } = -1;

    /// <summary>The team taking it at the moment, or -1; both teams' heroes in the circle hold it up.</summary>
    public int Taking { get; internal set; } = -1;

    public bool Contested { get; internal set; }
}

/// <summary>A troop on its way down a lane.</summary>
public sealed class ArenaTroop(Machine machine, ArenaTroopKind kind, int team, int lane, float side, float damage)
{
    public Machine Machine { get; } = machine;
    public ArenaTroopKind Kind { get; } = kind;
    public int Team { get; } = team;
    public int Lane { get; } = lane;

    /// <summary>How far beside the lane's way it goes, so that a wave does not go in single file.</summary>
    public float Side { get; } = side;

    /// <summary>What its hits are multiplied by.</summary>
    public float Damage { get; } = damage;

    /// <summary>The point of the lane it goes for, counted along its team's way.</summary>
    public int Step { get; internal set; } = 1;

    /// <summary>Where it was at the last look, and since when it has neither moved, nor fired, nor been hit.</summary>
    internal Vector2 Place { get; set; } = machine.Position;

    internal float StirredAt { get; set; }

    internal int Durability { get; set; }
}

/// <summary>What a hero of an arena has earned and done in this match, beside its <see cref="WiredState"/>.</summary>
public sealed class ArenaHero(ArenaMachine machine)
{
    public ArenaMachine Machine { get; } = machine;
    public int Level { get; internal set; } = 1;

    /// <summary>XP since the last level.</summary>
    public float Xp { get; internal set; }

    /// <summary>XP to the next level, or 0 at the top.</summary>
    public int XpNeeded => Level >= ArenaBalance.MostLevel ? 0 : ArenaBalance.XpFor(Level);

    /// <summary>All credits earned, spent or not.</summary>
    public float Earned { get; internal set; }

    public int Assists { get; internal set; }
    public int Troops { get; internal set; }
    public int Buildings { get; internal set; }
    public int BuildingDamage { get; internal set; }
    public int Points { get; internal set; }

    /// <summary>When each enemy hero last hit it, for kills and assists.</summary>
    internal SortedDictionary<PlayerId, float> HitBy { get; } = [];

    /// <summary>When it last hit an enemy hero, and whom, for the towers.</summary>
    internal float AngeredAt { get; set; } = float.NegativeInfinity;

    internal Vector2 AngeredWhere { get; set; }

    /// <summary>When the way home is through, while it is being called back; and when it may be called again.</summary>
    public float? RecallAt { get; internal set; }

    internal Vector2 RecallFrom { get; set; }

    public float RecallReadyAt { get; internal set; }

    /// <summary>The form its machine takes at its level, for <see cref="HeroBuild"/>.</summary>
    public ArenaForm Form { get; internal set; } = new(machine, 1);
}

/// <summary>
/// An arena under way: its buildings, troops, points and boss, and what each hero has grown to. The teams, the clock, the bots
/// and the end are the <see cref="BattleRun"/>'s, the heroes themselves <see cref="WiredState"/>s, as in any battle.
/// </summary>
public sealed class ArenaRun(ArenaMap map, ArenaOptions options)
{
    /// <summary>
    /// Whose a troop is: nobody's. No player has this number (<see cref="PlayerId.MostPlayers"/>), so nobody orders troops and
    /// no player is credited with what they do.
    /// </summary>
    public static readonly PlayerId Nobody = new(PlayerId.Most - 1);

    public ArenaMap Map { get; } = map;

    public ArenaOptions Options { get; } = options;

    public List<ArenaBuilding> Buildings { get; } = [];

    public List<ArenaPointState> Points { get; } = [.. map.Points.Select(p => new ArenaPointState(p))];

    /// <summary>The troops on the ground, in the order they came.</summary>
    public List<ArenaTroop> Troops { get; } = [];

    public PlayerMap<ArenaHero> Heroes { get; } = [];

    /// <summary>Waves sent so far, and when the next one comes (world time).</summary>
    public int Wave { get; internal set; }

    public float NextWave { get; internal set; }

    /// <summary>The boss, while it stands; when it comes next otherwise; and how often it has come.</summary>
    public int? Boss { get; internal set; }

    public float BossAt { get; internal set; }

    public int BossCame { get; internal set; }

    internal Machine? BossMachine { get; set; }

    internal float BossHitAt { get; set; } = float.NegativeInfinity;

    /// <summary>Until when each team is stronger for having beaten it.</summary>
    public float[] BoostUntil { get; } = [float.NegativeInfinity, float.NegativeInfinity];

    /// <summary>The ways of the lanes, team A's direction; <see cref="WayOf"/> turns them round for team B.</summary>
    private readonly IReadOnlyList<Vector2>[] _ways = [.. map.Lanes.Select(l => (IReadOnlyList<Vector2>)l.Way.Select(p => p.Position).ToList())];

    /// <summary>A lane's way as a team's troops go it.</summary>
    public Vector2 WayOf(int lane, int team, int step) => team == 0 ? _ways[lane][step] : _ways[lane][_ways[lane].Count - 1 - step];

    public int Steps(int lane) => _ways[lane].Count;

    /// <summary>How long a lane is.</summary>
    public float Length(int lane)
    {
        var length = 0f;
        for (var i = 0; i + 1 < _ways[lane].Count; i++)
            length += Vector2.Distance(_ways[lane][i], _ways[lane][i + 1]);
        return length;
    }

    /// <summary>How far down a lane a place lies for a team, measured along the lane's way from the team's own end.</summary>
    public float Along(int lane, int team, Vector2 place) => OnWay(lane, team, place).Along;

    /// <summary>How far beside a lane's way a place lies.</summary>
    public float Beside(int lane, int team, Vector2 place) => OnWay(lane, team, place).Off;

    private (float Along, float Off) OnWay(int lane, int team, Vector2 place)
    {
        var (best, gone) = ((Along: 0f, Off: float.MaxValue), 0f);
        for (var i = 0; i + 1 < _ways[lane].Count; i++)
        {
            var (from, to) = (WayOf(lane, team, i), WayOf(lane, team, i + 1));
            var step = to - from;
            var length = step.Length();
            var t = Math.Clamp(Vector2.Dot(place - from, step) / MathF.Max(1, length * length), 0, 1);
            var off = Vector2.Distance(place, from + step * t);
            if (off < best.Off)
                best = (gone + length * t, off);
            gone += length;
        }
        return best;
    }

    /// <summary>The place so far down a lane for a team.</summary>
    public Vector2 At(int lane, int team, float along)
    {
        for (var i = 0; i + 1 < _ways[lane].Count; i++)
        {
            var (from, to) = (WayOf(lane, team, i), WayOf(lane, team, i + 1));
            var length = Vector2.Distance(from, to);
            if (along <= length)
                return Vector2.Lerp(from, to, MathF.Max(0, along) / MathF.Max(1, length));
            along -= length;
        }
        return WayOf(lane, team, _ways[lane].Count - 1);
    }

    public ArenaBuilding? Find(int id) => Buildings.Find(b => b.Id == id);

    public ArenaBuilding Core(int team) => Buildings.Find(b => b.Team == team && b.Kind == ArenaKind.Core)!;

    public ArenaBuilding Gate(int team, int lane) => Buildings.Find(b => b.Team == team && b.Lane == lane && b.Kind == ArenaKind.Gate)!;

    /// <summary>
    /// Whether a building can be hurt: in a lane only the one furthest out that still stands, and what stands in the base only
    /// once one of its team's gates has fallen.
    /// </summary>
    public bool Open(ArenaBuilding building)
    {
        if (building.Down)
            return false;
        return building.Kind switch
        {
            ArenaKind.Tower => !Buildings.Exists(b => b.Team == building.Team && b.Lane == building.Lane && b.Kind == ArenaKind.Tower && b.Place < building.Place && !b.Down),
            ArenaKind.Gate => !Buildings.Exists(b => b.Team == building.Team && b.Lane == building.Lane && b.Kind == ArenaKind.Tower && !b.Down),
            _ => Buildings.Exists(b => b.Team == building.Team && b.Kind == ArenaKind.Gate && b.Down),
        };
    }

    /// <summary>What a team attacks next in a lane: the building of the enemy's that is open there, else one in the enemy's base, or null.</summary>
    public ArenaBuilding? Front(int team, int lane) =>
        Buildings.Find(b => b.Team != team && b.Lane == lane && Open(b))
        ?? Buildings.Find(b => b.Team != team && b.Kind == ArenaKind.BaseTower && Open(b))
        ?? Buildings.Find(b => b.Team != team && b.Kind == ArenaKind.Core && Open(b));

    public int PointsOf(int team) => Points.Count(p => p.Owner == team);

    public bool Boosted(int team, float now) => now < BoostUntil[team];

    /// <summary>What a team's heroes deal more, with its points and the boss' fall.</summary>
    public float DamageOf(int team, float now) =>
        1 + ArenaBalance.PointDamage * PointsOf(team) + (Boosted(team, now) ? ArenaBalance.BossDamage : 0);

    public void MixInto(Action<long> mix)
    {
        void MixFloat(float value) => mix(BitConverter.SingleToInt32Bits(value));
        mix(Wave);
        MixFloat(NextWave);
        mix(Boss ?? -1);
        MixFloat(BossAt);
        mix(BossCame);
        MixFloat(BossHitAt);
        MixFloat(BoostUntil[0]);
        MixFloat(BoostUntil[1]);
        foreach (var building in Buildings)
        {
            mix(building.Id);
            mix(building.Down ? 1 : 0);
            mix(building.HeatTarget);
            mix(building.Heat);
            MixFloat(building.LastHitAt);
        }
        foreach (var point in Points)
        {
            MixFloat(point.Held);
            mix(point.Owner);
        }
        foreach (var troop in Troops)
        {
            mix(troop.Machine.Id);
            mix(troop.Step);
            MixFloat(troop.StirredAt);
        }
        foreach (var (player, hero) in Heroes)
        {
            mix(player.Value);
            mix(hero.Level);
            MixFloat(hero.Xp);
            MixFloat(hero.Earned);
            mix(hero.Assists);
            mix(hero.Troops);
            mix(hero.Buildings);
            mix(hero.BuildingDamage);
            mix(hero.Points);
            MixFloat(hero.AngeredAt);
            MixFloat(hero.RecallAt ?? -1);
            MixFloat(hero.RecallReadyAt);
            foreach (var (by, at) in hero.HitBy)
            {
                mix(by.Value);
                MixFloat(at);
            }
        }
    }
}
