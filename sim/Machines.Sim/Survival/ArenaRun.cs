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
    public int Team { get; internal set; } = team;
    public int Lane { get; } = lane;

    /// <summary>When a troop taken over falls; null for one that marches for its own. One whose time was up is worth nothing to anyone.</summary>
    public float? FallsAt { get; internal set; }

    internal bool Spent { get; set; }

    /// <summary>Whether a puppeteer took it over: it hits harder and takes less.</summary>
    public bool Puppet { get; internal set; }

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
public sealed class ArenaHero(ArenaMachine machine, ArenaLine? line = null, ArenaVariant? variant = null)
{
    public ArenaMachine Machine { get; internal set; } = machine;

    /// <summary>The line it grows along and what it is armed with, in an arena with growth; null in one without.</summary>
    public ArenaLine? Line { get; } = line;

    public ArenaVariant? Variant { get; } = variant;

    /// <summary>The stage of its line it is at, from 0.</summary>
    public int Stage { get; internal set; }

    /// <summary>When the change to its next stage is through, while it changes.</summary>
    public float? ChangeUntil { get; internal set; }

    /// <summary>The Mk of all its weapons.</summary>
    public int WeaponMk { get; internal set; } = 1;

    /// <summary>What it chose at its second and third stage: 0 or 1, or -1 while it has not.</summary>
    public int[] Choices { get; } = [-1, -1];

    /// <summary>When each of its three abilities can be used again.</summary>
    public float[] ReadyAt { get; } = [0, 0, 0];

    /// <summary>How many mines it has in store, and when the next one comes.</summary>
    public int MineStock { get; internal set; } = ArenaPower.MineStock;

    /// <summary>The most mines it has in store, and the most of its on the ground.</summary>
    public int MineStore => Is("minelayer") ? ArenaCores.MinelayerStock : ArenaPower.MineStock;

    public int MostMines => Is("minelayer") ? ArenaCores.MinelayerMost : ArenaPower.MostMines;

    public float NextMineAt { get; internal set; }

    /// <summary>How far its grenade's blast reaches: more with each stage, and with the upgrade.</summary>
    public float GrenadeRadius => Gear.Wide((Line!.Skills[0].Width + Stage * ArenaPower.GrenadeGrows) * (Has("grenade2") ? ArenaPower.GrenadeWider : 1));

    /// <summary>The core it has bought (<see cref="ArenaCores"/>), or null.</summary>
    public string? Core { get; internal set; }

    public bool Is(string core) => Core == core;

    private HeroGear _gear;
    private readonly ArenaSkill?[] _tuned = new ArenaSkill?[3];

    /// <summary>What its modules make of its abilities, as it wears them now.</summary>
    public HeroGear Gear
    {
        get => _gear;
        internal set
        {
            _gear = value;
            Array.Clear(_tuned);
        }
    }

    /// <summary>What its abilities do to itself now.</summary>
    public ArenaPowers Powers { get; } = new();

    /// <summary>The stage, 1 or 2, it still has to choose for; 0 for none.</summary>
    public int ChoiceDue => Stage >= 1 && Choices[0] < 0 ? 1 : Stage >= 2 && Choices[1] < 0 ? 2 : 0;

    /// <summary>Whether it has chosen an upgrade.</summary>
    public bool Has(string upgrade)
    {
        for (var stage = 0; stage < Choices.Length; stage++)
        {
            if (Line is not null && Choices[stage] >= 0 && Line.Upgrades[stage][Choices[stage]].Id == upgrade)
                return true;
        }
        return false;
    }

    /// <summary>The ability of its line in a slot, as its variant has it, with what its modules and its core make of its wait and its reach.</summary>
    public ArenaSkill Skill(int slot)
    {
        if (_gear == default && Core is null)
            return Line!.Skill(slot, Variant!);
        return _tuned[slot] ??= Tuned(Line!.Skill(slot, Variant!));
    }

    private ArenaSkill Tuned(ArenaSkill skill) => skill with
    {
        Wait = _gear.Soon(skill.Wait) * (skill.Id == "ion" && Is("orbital") ? ArenaCores.OrbitalWait : skill.Id == "charge" && Is("storm") ? ArenaCores.StormWait : 1),
        Reach = skill.Cone ? _gear.Wide(skill.Reach) : skill.Reach,
        // What a turret, a mine, an assault and a step have for a width is no area they cover.
        Width = skill.Cone || skill.Id is "turret" or "mines" or "charge" or "step" ? skill.Width
            : _gear.Wide(skill.Width) * (skill.Id == "burn" && Is("burner") ? ArenaCores.BurnerMore : skill.Id == "carpet" && Is("artillery") ? ArenaCores.ArtilleryCarpet : 1),
    };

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

/// <summary>How an ability carries its hero along.</summary>
public enum ArenaMotion
{
    None,
    Charge,
    Step,
    Leap,
    Recoil,
    Burn,
}

/// <summary>What a hero's abilities do to itself, each until a time of the world's.</summary>
public sealed class ArenaPowers
{
    public float PlateUntil { get; internal set; }
    public float MantleUntil { get; internal set; }

    /// <summary>The damage the mantle still takes up, of so much in all.</summary>
    public float MantleLeft { get; internal set; }

    public float MantleWhole { get; internal set; }

    /// <summary>Until when its weapons hit harder after a step, and until when a second step is open.</summary>
    public float BoostUntil { get; internal set; }

    public float StepAgainUntil { get; internal set; }

    /// <summary>Until when it is overloaded, and until when its weapons cool down after.</summary>
    public float OverUntil { get; internal set; }

    public float CoolUntil { get; internal set; }

    /// <summary>Until when its beam burns, and which way it goes.</summary>
    public float BeamUntil { get; internal set; }

    public float BeamFacing { get; internal set; }

    /// <summary>When its beam began.</summary>
    public float BeamFrom { get; internal set; }

    /// <summary>
    /// The ability made ready that the hero's next shot sets off, -1 for none: since when, until when, and whether the trigger
    /// was up since.
    /// </summary>
    public int Armed { get; internal set; } = -1;

    public float ArmedAt { get; internal set; }
    public float ArmedUntil { get; internal set; }
    internal bool TriggerUp { get; set; }

    /// <summary>The fire its jets are laying as they carry it back; 0 for none.</summary>
    internal int Trail { get; set; }

    /// <summary>The turret it is building; 0 for none.</summary>
    public int Site { get; internal set; }

    public ArenaMotion Motion { get; internal set; }

    public Vector2 MotionFrom { get; internal set; }
    public Vector2 MotionWay { get; internal set; }
    public float MotionAt { get; internal set; }
    public float MotionEnds { get; internal set; }

    /// <summary>The machine its healing gun mends now; 0 for none.</summary>
    public int Mending { get; internal set; }

    /// <summary>Its weapons' hits since a sharpshooter's last critical one.</summary>
    internal int Shots { get; set; }

    /// <summary>Until when it is hard to hit after a leap, with a shade core.</summary>
    public float ShadeUntil { get; internal set; }

    /// <summary>What a reactor core has gathered for the great ability, 0 to 1, and what the one under way began with.</summary>
    public float Charge { get; internal set; }

    public float Surge { get; internal set; }

    /// <summary>How long a barrage core has stood, and where.</summary>
    public float Stood { get; internal set; }

    internal Vector2 StoodAt { get; set; }

    /// <summary>When its plate or mantle last held something off, for the view.</summary>
    public float GuardedAt { get; internal set; } = float.NegativeInfinity;

    /// <summary>The machines the assault under way has met already.</summary>
    internal List<int> Struck { get; } = [];

    public bool Moving(float now) => Motion != ArenaMotion.None;

    /// <summary>Whether something of it is under way that a change would cut off.</summary>
    public bool Busy(float now) => Motion != ArenaMotion.None || BeamUntil > now || OverUntil > now || Site != 0;

    /// <summary>A hero that fell comes back with nothing of it.</summary>
    internal void End()
    {
        (PlateUntil, MantleUntil, MantleLeft, BoostUntil, StepAgainUntil) = (0, 0, 0, 0, 0);
        (OverUntil, CoolUntil, BeamUntil, Motion, Mending) = (0, 0, 0, ArenaMotion.None, 0);
        (Armed, Trail, Site) = (-1, 0, 0);
        (Shots, ShadeUntil, Charge, Surge, Stood) = (0, 0, 0, 0, 0);
        Struck.Clear();
    }

    internal void MixInto(Action<long> mix)
    {
        foreach (var value in (ReadOnlySpan<float>)[PlateUntil, MantleUntil, MantleLeft, BoostUntil, StepAgainUntil, OverUntil, CoolUntil, BeamUntil, BeamFacing,
            MotionFrom.X, MotionFrom.Y, MotionWay.X, MotionWay.Y, MotionEnds, BeamFrom, ArmedAt, ArmedUntil])
            mix(BitConverter.SingleToInt32Bits(value));
        mix((int)Motion);
        mix(Mending);
        mix(Armed);
        mix(TriggerUp ? 1 : 0);
        mix(Trail);
        mix(Site);
        foreach (var struck in Struck)
            mix(struck);
    }
}

/// <summary>A turret a hero of the builder's line has set up.</summary>
/// <param name="Built">When it is built.</param>
public sealed record ArenaTurret(Construction Building, PlayerId Owner, int Team, float From, float Built, float Until);

/// <summary>What an ability has done to a machine, hero, troop or not, each until a time of the world's.</summary>
public sealed class ArenaStatus
{
    /// <summary>The share of its speed it lacks.</summary>
    public float Slow { get; internal set; }

    public float SlowUntil { get; internal set; }
    public float StunUntil { get; internal set; }

    /// <summary>Until when it cannot be stunned again.</summary>
    public float StunGuard { get; internal set; }

    /// <summary>While a blow has it in the air: straight up and down again.</summary>
    public float LiftFrom { get; internal set; }

    public float LiftUntil { get; internal set; }

    public float SilentUntil { get; internal set; }
    public float HotUntil { get; internal set; }
}

/// <summary>
/// What an ability has put on the ground: a circle, or with a <paramref name="length"/> a strip along <paramref name="way"/>, both
/// with <see cref="At"/> in the middle. It strikes from <paramref name="strikeAt"/> on and is gone at <paramref name="until"/>.
/// </summary>
public sealed class ArenaZone(int id, string kind, PlayerId owner, int team, Vector2 way, float length, float radius, float from, float strikeAt, float until, float share)
{
    public int Id { get; } = id;

    /// <summary>The ability's id.</summary>
    public string Kind { get; } = kind;

    public PlayerId Owner { get; } = owner;
    public int Team { get; } = team;
    public Vector2 At { get; internal set; }
    public Vector2 Way { get; } = way;
    public float Length { get; internal set; } = length;

    /// <summary>A circle's radius, or half a strip's width.</summary>
    public float Radius { get; } = radius;

    public float From { get; } = from;
    public float StrikeAt { get; } = strikeAt;
    public float Until { get; internal set; } = until;

    /// <summary>What a wall still stands, of how much; 0 for what cannot be shot down.</summary>
    public float Left { get; internal set; }

    public float Whole { get; internal set; }

    /// <summary>The ground a wall closes, freed again as it goes.</summary>
    internal List<Vector2> Closed { get; } = [];

    /// <summary>Half the angle of a cone in degrees, with <see cref="At"/> its tip; 0 for a circle or a strip.</summary>
    public float Half { get; init; }

    /// <summary>What its damage is multiplied by.</summary>
    public float Share { get; } = share;

    /// <summary>The parts of a strip struck so far, and whom.</summary>
    internal int Done { get; set; }

    internal List<int> Struck { get; } = [];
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

    /// <summary>What the proving ground keeps; null in a match.</summary>
    public ArenaProving? Proving { get; } = options.Proving ? new ArenaProving() : null;

    public List<ArenaBuilding> Buildings { get; } = [];

    public List<ArenaPointState> Points { get; } = [.. map.Points.Select(p => new ArenaPointState(p))];

    /// <summary>The troops on the ground, in the order they came.</summary>
    public List<ArenaTroop> Troops { get; } = [];

    public PlayerMap<ArenaHero> Heroes { get; } = [];

    /// <summary>What abilities have put on the ground, in the order it came, and what they have done to machines, by their ids. Only with growth.</summary>
    public List<ArenaZone> Zones { get; } = [];

    public SortedDictionary<int, ArenaStatus> Statuses { get; } = [];

    /// <summary>The turrets heroes have set up, in the order they came. Only with growth.</summary>
    public List<ArenaTurret> Turrets { get; } = [];

    internal int NextZone { get; set; } = 1;

    /// <summary>Waves sent so far, and when the next one comes (world time).</summary>
    public int Wave { get; internal set; }

    public float NextWave { get; internal set; }

    /// <summary>The boss, while it stands; when it comes next otherwise; and how often it has come.</summary>
    public int? Boss { get; internal set; }

    public float BossAt { get; internal set; }

    public int BossCame { get; internal set; }

    internal Machine? BossMachine { get; set; }

    internal float BossHitAt { get; set; } = float.NegativeInfinity;

    /// <summary>How the fight against the boss of a growing arena stands, while it is there.</summary>
    public ArenaBossFight? Fight { get; internal set; }

    /// <summary>Whether the next boss has been announced.</summary>
    internal bool BossTold { get; set; }

    /// <summary>The boss of a growing arena that comes next: they take turns, the Bumblebee first.</summary>
    public ArenaBossKind NextBoss => Proving?.Called ?? ArenaBosses.All[(BossCame + (Options.Boss == ArenaBosses.Gorilla ? 1 : 0)) % ArenaBosses.All.Count];

    /// <summary>Which boss of a growing arena made each team stronger last.</summary>
    public ArenaBossKind?[] BoostOf { get; } = [null, null];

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
        1 + ArenaBalance.PointDamage * PointsOf(team) + (Boosted(team, now) ? Options.Growth ? BoostOf[team]?.Damage ?? 0 : ArenaBalance.BossDamage : 0);

    /// <summary>What a team's heroes drive faster after a boss' fall, as a share.</summary>
    public float SpeedOf(int team, float now) => team >= 0 && Boosted(team, now) ? BoostOf[team]?.Speed ?? 0 : 0;

    public void MixInto(Action<long> mix)
    {
        void MixFloat(float value) => mix(BitConverter.SingleToInt32Bits(value));
        Proving?.MixInto(mix);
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
            if (!Options.Growth)
                continue;
            mix(hero.Stage);
            mix(hero.WeaponMk);
            MixFloat(hero.ChangeUntil ?? -1);
            mix(hero.Choices[0] * 4 + hero.Choices[1]);
            mix(hero.MineStock);
            MixFloat(hero.NextMineAt);
            foreach (var ready in hero.ReadyAt)
                MixFloat(ready);
            hero.Powers.MixInto(mix);
            // Mixed only for a hero that has one, so that an arena without cores sums up as it did.
            if (hero.Core is { } core)
            {
                mix(ArenaCores.All.TakeWhile(c => c.Id != core).Count() + 1);
                mix(hero.Powers.Shots);
                MixFloat(hero.Powers.ShadeUntil);
                MixFloat(hero.Powers.Charge);
                MixFloat(hero.Powers.Surge);
                MixFloat(hero.Powers.Stood);
            }
        }
        if (!Options.Growth)
            return;
        Fight?.MixInto(mix);
        foreach (var boost in BoostOf)
            MixFloat(boost?.Speed ?? -1);
        foreach (var zone in Zones)
        {
            mix(zone.Id);
            MixFloat(zone.At.X);
            MixFloat(zone.At.Y);
            mix(zone.Done);
        }
        foreach (var turret in Turrets)
        {
            mix(turret.Building.Id);
            MixFloat(turret.Until);
        }
        foreach (var (id, status) in Statuses)
        {
            mix(id);
            foreach (var value in (ReadOnlySpan<float>)[status.Slow, status.SlowUntil, status.StunUntil, status.StunGuard, status.LiftUntil, status.SilentUntil, status.HotUntil])
                MixFloat(value);
        }
        foreach (var troop in Troops)
        {
            mix(troop.Team);
            MixFloat(troop.FallsAt ?? -1);
        }
    }
}
