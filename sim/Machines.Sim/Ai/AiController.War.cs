using System.Numerics;
using Machines.Import.Model;
using Machines.Sim.World;

namespace Machines.Sim.Ai;

/// <summary>
/// How a hard computer of a skirmish makes war (<see cref="MatchOptions.SkirmishWar"/>): its fighters are one army rather
/// than the script's squads of three. It sets out only with a band strong enough for what it goes for, goes for what is
/// badly guarded first, breaks off a fight it is losing, and calls everyone home when its base is attacked; and it builds
/// as many military factories as its mines pay for and keeps them busy. In the user's play test of 2026-12-10 (one
/// against one on multidog, hard) the computer sat on a full bank with a single military factory until the twentieth
/// minute, sent 37 fighters in threes and fours into eight turrets, and had six left when twelve Reapers came.
/// </summary>
public sealed partial class AiController
{
    /// <summary>Whether it makes war by <see cref="MatchOptions.SkirmishWar"/>; set each think.</summary>
    private bool _war;

    /// <summary>Plays without <see cref="MatchOptions.SkirmishWar"/> whatever the options say: for measuring the one against the other in one match.</summary>
    internal bool WithoutWar { get; set; }

    // ---- what it builds -------------------------------------------------------------------------

    /// <summary>From when its squads want more than their scripts ask for, and the seconds until they want as many again (<see cref="Places"/>).</summary>
    private const float ArmyGrowsFrom = 5 * 60, ArmyDoubles = 7 * 60;

    /// <summary>At most so many times the script's fighters.</summary>
    private const float LargestArmy = 4;

    /// <summary>
    /// How many machines of a kind a squad wants: what its script says, and of a hard computer's fighters more with the time
    /// played. The scripts' squads together want some twenty fighters in the first half hour, and once they stood there the
    /// factories were idle.
    /// </summary>
    private int Places(GameWorld world, SquadState state, ResearchKey place, int count)
    {
        if (!_war || !Fighter(place) || !state.Squad.Operations.Any(o => o is AttackOperation))
            return count;
        return (int)(count * Math.Clamp(1 + (world.Time - ArmyGrowsFrom) / ArmyDoubles, 1, LargestArmy));
    }

    /// <summary>
    /// The military factories a hard computer wants: one for each mine that digs and one more, from its second mine on, and
    /// another while its bank is full, up to <see cref="MaxFactories"/>. A mine brings some 150 BMU a minute, a factory of
    /// level 1 builds 75.
    /// </summary>
    private int FactoriesWanted(GameWorld world)
    {
        var mines = OwnMines(world).Count(m => Yields(world, m));
        return mines < 2 ? 1 : Math.Min(MaxFactories, mines + (world.Races[Race].Bmu >= world.BmuCapacity(Race) * FullBank ? 2 : 1));
    }

    /// <summary>The share of a full bank from which it puts up another military factory (<see cref="PlanWarFactory"/>).</summary>
    private const float FactoryBank = 0.4f;

    /// <summary>
    /// Plans the military factory a hard computer puts up next because its mines pay for more than its factories build
    /// (<see cref="FactoriesWanted"/>), before the scenario's turrets and the next mine, once it has a military lab: the best its
    /// constructors build whose price is at most half of what its bank holds. Whether it planned one, or has one planned.
    /// </summary>
    private bool PlanWarFactory(GameWorld world, List<Planned> plans, List<Construction> factories, IReadOnlyList<ConstructionOrderEntry> buildable, Construction pod)
    {
        if (!_war)
            return false;
        if (_factory is { Priority: WarPriority } planned && plans.Contains(planned))
            return true;
        if (factories.Count(f => f.Spec.SubType == "MILITARY") >= FactoriesWanted(world) || factories.Any(f => !f.Complete)
            || world.Races[Race].Bmu < world.BmuCapacity(Race) * FactoryBank
            || !world.Constructions.Any(c => c.Race == Race && c.Complete && c.IsType("HARDWARE_LAB", "MILITARY")))
            return false;
        var best = buildable.Where(e => e.Type == "FACTORY" && e.SubType == "MILITARY"
                && world.Data.Parm.Construction("FACTORY MILITARY").Level(e.HardwareLevel).Cost * 2 <= world.BmuCapacity(Race))
            .MaxBy(e => e.HardwareLevel);
        if (best is null || Spot(world, "FACTORY", "MILITARY", best.HardwareLevel, pod.Position, plans) is not { } spot)
            return false;
        _factory = new Planned("FACTORY", "MILITARY", best.HardwareLevel, [(spot, 0)], WarPriority, false);
        plans.Add(_factory);
        return true;
    }

    /// <summary>Before its mines and the scenario's plans (<see cref="MinePriority"/>).</summary>
    private const int WarPriority = 2;

    /// <summary>
    /// The constructors a hard computer wants at once where its bank has the money for them: three from the start, five with two mines digging. In the play test
    /// its two level-1 ones were still at the scenario's fourth turret in the eighth minute, with a full bank.
    /// </summary>
    private IEnumerable<ResearchKey> BuildersWanted(GameWorld world, List<Machine> machines, List<ResearchKey> queued)
    {
        var count = machines.Count(m => m.Spec.Type == "CONSTRUCTOR") + queued.Count(k => k.Type == "CONSTRUCTOR");
        if (world.Races[Race].Bmu >= world.BmuCapacity(Race) * FactoryBank && count < (OwnMines(world).Count(m => Yields(world, m)) < 2 ? 3 : 5))
            yield return new ResearchKey("CONSTRUCTOR", "DOZER", 1, null);
    }

    /// <summary>The share of a full bank from which a military factory its squads leave idle builds on (<see cref="KeepBusy"/>).</summary>
    private const float IdleBank = 0.3f;

    /// <summary>
    /// A hard computer's military factories are never idle while there is money: one with nothing to build builds a fighter for
    /// the army beyond what the scripts' squads want, of the highest level it can, the kind it has fewest of.
    /// </summary>
    private void KeepBusy(GameWorld world, List<Machine> machines, List<Construction> factories, List<ResearchKey> queued)
    {
        var state = world.Races[Race];
        if (state.Hold || state.Bmu < world.BmuCapacity(Race) * IdleBank || machines.Count(m => Fighter(KeyOf(m))) >= LargestForce)
            return;
        foreach (var factory in factories.Where(f => f.Spec.SubType == "MILITARY" && f.ProductionQueue.Count == 0))
        {
            var offer = world.Data.FactoryOffer(factory.Spec.SubType!, factory.Stats.HardwareLevel)
                .Where(k => k is { Type: "AGGRESSOR", SubType: "GRUNT" or "ASSASSIN" or "KNIGHT" } && state.Researched.Contains(k)).ToList();
            if (offer.Count == 0)
                continue;
            var level = offer.Max(k => k.HardwareLevel);
            var kind = offer.Where(k => k.HardwareLevel == level)
                .OrderBy(k => machines.Count(m => KeyOf(m) == k) + queued.Count(q => q == k)).ThenBy(k => k.ToString(), StringComparer.Ordinal).First();
            world.Issue(new BuildMachineCommand(Race, factory.Id, kind));
            queued.Add(kind);
        }
    }

    /// <summary>With so many fighters it builds no more than its squads want.</summary>
    private const int LargestForce = 60;

    // ---- the army -------------------------------------------------------------------------------

    /// <summary>Fighters that set out together, and what they go for.</summary>
    private sealed class Band
    {
        public HashSet<int> Members { get; } = [];
        public int Target { get; set; }

        /// <summary>Since when its first wait for its last (<see cref="Lead"/>); -1 while they do not.</summary>
        public float WaitingSince { get; set; } = -1;
    }

    private readonly List<Band> _bands = [];
    private float _nextWar, _waitedSince;

    /// <summary>Before this its army only guards its base: whoever plays against it has their first factory and turrets up by then.</summary>
    public const float WarFrom = 9 * 60;

    /// <summary>How often the army is looked at, in seconds.</summary>
    private const float WarInterval = 4;

    /// <summary>How near an enemy fighter must come to one of its buildings to call the army home, and how far round a place counts as one fight.</summary>
    private const float Alarm = 110, Fight = 110;

    /// <summary>
    /// How much stronger than its target's guard a band is when it sets out, and below which share of what it meets it
    /// breaks off.
    /// </summary>
    private const float Superiority = 1.5f, Losing = 0.45f;

    /// <summary>The fighters it sets out with at least: five, one more each five minutes, up to twelve.</summary>
    private static int BandSize(float time) => Math.Min(12, 5 + (int)((time - WarFrom) / 300));

    /// <summary>With this many fighters at home it goes for the weakest spot there is, guarded as it may be; or, with a band's worth, after waiting so long (seconds).</summary>
    private const int FullArmy = 26;
    private const float Patience = 5 * 60;

    /// <summary>Whether a squad's fighters belong to the army: those of every attack but one on an artefact.</summary>
    private static bool OfArmy(SquadState state) => state.Squad.Operations.Any(o => o is AttackOperation { ObjectType: not ("ARTIFACT" or "ARTEFACT") });

    /// <summary>One look at the whole army: its base is defended, its bands led, and a new one set out when it can win.</summary>
    private void MakeWar(GameWorld world, List<Machine> machines)
    {
        // The scripts' ion cannon and nukes fire as before (UpdateAttack), whatever the army does.
        foreach (var state in _squads.Values.Where(s => world.Time >= s.NextUpdate))
            foreach (var attack in state.Squad.Operations.OfType<AttackOperation>().Where(a => a.UseIonCannon || a.UseNuke))
            {
                state.NextUpdate = world.Time + 30;
                if (world.Time >= attack.DelayMinutes * 60 * MatchOptions.AiDelay(world.Options.AiLevel))
                    Strike(world, attack);
            }
        if (world.Time < _nextWar)
            return;
        _nextWar = world.Time + WarInterval;

        var squads = _squads.Values.Where(OfArmy).Select(s => s.Squad.Number).ToHashSet();
        var army = machines.Where(m => Fighter(KeyOf(m)) && m.CanFight && m.Inside is null && m.Order is not EnterGarrisonOrder
            && (m.Squad is null || squads.Contains(m.Squad.Value) || !_squads.ContainsKey(m.Squad.Value))).OrderBy(m => m.Id).ToList();
        foreach (var band in _bands)
            band.Members.RemoveWhere(id => !army.Any(m => m.Id == id));
        _bands.RemoveAll(b => b.Members.Count == 0);

        // What fights for each enemy, its turrets too.
        var foes = world.Actors.Where(a => world.AreEnemies(Race, a.Race) && !a.IsDead && a is not Machine { Inside: not null } and not Machine { Camouflaged: true }
            && world.MilitaryStrength(a) > 0 && a is not Construction { Spec.Type: "POD" or "GARRISON" }).ToList();
        var home = army.Where(m => !_bands.Any(b => b.Members.Contains(m.Id))).ToList();
        var rally = Rally(world);

        if (Intruders(world, foes) is { Count: > 0 } intruders)
            DefendBase(world, army, home, intruders, foes);
        else if (rally is { } point)
        {
            Head(world, home.Where(m => m.Order is IdleOrder), point, 40, fighting: true);
            SetOut(world, home, foes, point);
        }
        foreach (var band in _bands.ToList())
            Lead(world, band, army.Where(m => band.Members.Contains(m.Id)).ToList(), foes, rally);
    }

    /// <summary>Where its army gathers: the assembly point nearest its pod, or before the pod's door.</summary>
    private Vector2? Rally(GameWorld world)
    {
        var pod = Pod(world);
        if (setup.AggressorAssemblyPoints.Count == 0)
            return pod?.EntranceOutside ?? pod?.Position;
        var from = pod?.Position ?? setup.AggressorAssemblyPoints[0];
        return setup.AggressorAssemblyPoints.MinBy(p => Vector2.DistanceSquared(p, from));
    }

    private static float Strength(GameWorld world, IEnumerable<Actor> actors) => actors.Sum(world.MilitaryStrength);

    /// <summary>
    /// What guards a place: the foes' fighters and turrets round it, a turret counting <see cref="TowerWorth"/> times its
    /// price, for it costs no machine and hits whoever comes first.
    /// </summary>
    private static float Guard(GameWorld world, List<Actor> foes, Vector2 at) =>
        foes.Sum(f => Vector2.DistanceSquared(f.Position, at) >= (f is Construction ? Cover * Cover : Relief * Relief) ? 0
            : world.MilitaryStrength(f) * (f is Construction ? TowerWorth : 1));

    /// <summary>How far round a place a turret guards it, and from how far fighters come to its relief.</summary>
    private const float Cover = 150, Relief = 260;
    private const float TowerWorth = 2;

    /// <summary>The enemy fighters near any of its buildings.</summary>
    private List<Actor> Intruders(GameWorld world, List<Actor> foes)
    {
        var buildings = world.Constructions.Where(c => c.Race == Race && !c.IsDead).ToList();
        return foes.Where(f => f is Machine && buildings.Any(b => Vector2.DistanceSquared(b.Position, f.Position) < Alarm * Alarm)).ToList();
    }

    /// <summary>
    /// Enemy fighters stand in its base: those at home meet them together, and where they are not enough for it every band
    /// comes back that is not itself about to win where it is. Against a force far too strong they fall back on the turrets
    /// and the pod first, and fight it there with what the factories add.
    /// </summary>
    private void DefendBase(GameWorld world, List<Machine> army, List<Machine> home, List<Actor> intruders, List<Actor> foes)
    {
        var heart = Pod(world)?.Position ?? home.FirstOrDefault()?.Position ?? intruders[0].Position;
        var first = intruders.MinBy(f => Vector2.DistanceSquared(f.Position, heart))!;
        var theirs = Strength(world, foes.Where(f => f is Machine && Vector2.DistanceSquared(f.Position, first.Position) < Fight * Fight * 2));
        if (Strength(world, home) < theirs * Superiority)
        {
            foreach (var band in _bands.ToList())
            {
                var members = army.Where(m => band.Members.Contains(m.Id)).ToList();
                if (world.Find(band.Target) is { IsDead: false } target && members.Any(m => Vector2.DistanceSquared(m.Position, target.Position) < Fight * Fight)
                    && Strength(world, members) > Guard(world, foes, target.Position) * Superiority)
                    continue;
                _bands.Remove(band);
                home.AddRange(members);
            }
        }
        var ready = home.Where(m => m.Order is not EvadeOrder).ToList();
        var near = ready.Where(m => Vector2.DistanceSquared(m.Position, first.Position) < Fight * Fight * 2).ToList();
        var lost = Strength(world, ready) + Strength(world, Towers(world, first.Position)) < theirs * Losing;
        if (lost && Vector2.DistanceSquared(first.Position, heart) > Fight * Fight)
        {
            Head(world, ready.Where(m => m.Order is not AttackOrder), heart, 30, fighting: true);
            return;
        }
        Charge(world, near, first, foes);
        Head(world, ready.Except(near), first.Position, 25, fighting: true);
    }

    private IEnumerable<Actor> Towers(GameWorld world, Vector2 at) =>
        world.Constructions.Where(c => c.Race == Race && c.Complete && c.IsType("MISSILE_EMPLACEMENT") && Vector2.DistanceSquared(c.Position, at) < Fight * Fight);

    /// <summary>
    /// A band of all at home that stand ready sets out when there is something it can take: the best of the enemy's buildings
    /// and carriers for their worth, their guard and the way there. Where everything is guarded too well it waits for more,
    /// until its army is full or <see cref="Patience"/> is over; then it goes for the weakest spot.
    /// </summary>
    private void SetOut(GameWorld world, List<Machine> home, List<Actor> foes, Vector2 rally)
    {
        var ready = home.Where(m => Vector2.DistanceSquared(m.Position, rally) < 150 * 150 && m.HitPoints * 2 > m.MaxHitPoints && m.Order is IdleOrder or StandGroundOrder or AttackMoveOrder or MoveOrder).ToList();
        if (world.Time < WarFrom || ready.Count < BandSize(world.Time))
        {
            _waitedSince = world.Time;
            return;
        }
        var strength = Strength(world, ready);
        var must = ready.Count >= FullArmy || world.Time - _waitedSince > Patience;
        if (Prey(world, foes, rally, must ? float.MaxValue : strength / Superiority, weakest: must) is not { } target)
            return;
        var band = new Band { Target = target.Id };
        band.Members.UnionWith(ready.Select(m => m.Id));
        _bands.Add(band);
        _waitedSince = world.Time;
    }

    /// <summary>
    /// What to go for: of the rival's buildings and carriers (of every enemy's without one, <see cref="RivalOf"/>) with at
    /// most so strong a guard, the one worth most: what earns before what builds before the rest, near before far, badly
    /// guarded before well; with <paramref name="weakest"/> the worst guarded first.
    /// </summary>
    private Actor? Prey(GameWorld world, List<Actor> foes, Vector2 from, float strongest, bool weakest = false)
    {
        Actor? best = null;
        var most = float.MinValue;
        var theirs = world.Actors.Where(a => !a.IsDead && world.AreEnemies(Race, a.Race) && (_rival is null || a.Race == _rival)).ToList();
        // An enemy without a building left is beaten only with its last machine.
        var last = !theirs.Any(a => a is Construction);
        foreach (var target in theirs.Where(a => a is Construction || a is Machine { Inside: null } m && (last || m.Spec.Type == "RESOURCE_CARRIER")))
        {
            var guard = Guard(world, foes, target.Position);
            if (guard > strongest)
                continue;
            var worth = target switch
            {
                Machine => 80,
                Construction c when c.IsType("MINE") || c.IsType("SMELTER") => 220,
                Construction c when c.IsType("FACTORY") => 200,
                Construction c when c.IsType("POD") || c.IsType("HARDWARE_LAB") => 150,
                Construction c when c.IsType("MISSILE_EMPLACEMENT") => 60,
                _ => 40,
            };
            var value = weakest ? -guard : worth / (1 + Vector2.Distance(from, target.Position) / 600) / (1 + guard / 300);
            if (value > most)
                (best, most) = (target, value);
        }
        return best;
    }

    /// <summary>
    /// A band on its way: it goes on to its target or, that gone, to the next it can take round where it stands; it keeps
    /// together, the first waiting for the last before they are in the enemy's reach; it breaks off and goes home when what
    /// it meets is far stronger than what is left of it.
    /// </summary>
    private void Lead(GameWorld world, Band band, List<Machine> members, List<Actor> foes, Vector2? rally)
    {
        if (members.Count == 0)
            return;
        var strength = Strength(world, members);
        var middle = members.Aggregate(Vector2.Zero, (sum, m) => sum + m.Position) / members.Count;
        var front = members.MinBy(m => Vector2.DistanceSquared(m.Position, middle))!;
        if (world.Find(band.Target) is not { IsDead: false } target || !world.AreEnemies(Race, target.Race))
        {
            if (Prey(world, foes, front.Position, strength / Superiority) is not { } next)
            {
                GoHome(world, band, members, rally);
                return;
            }
            target = next;
            band.Target = next.Id;
        }
        var first = members.MinBy(m => Vector2.DistanceSquared(m.Position, target.Position))!;
        var met = foes.Where(f => members.Any(m => Vector2.DistanceSquared(m.Position, f.Position) < 70 * 70)).ToList();
        if (met.Count > 0 && strength < Strength(world, met) * Losing)
        {
            GoHome(world, band, members, rally);
            return;
        }

        // Together into the enemy's reach: the first wait for the last, but not for ever.
        var ahead = members.Where(m => Vector2.DistanceSquared(m.Position, first.Position) < 60 * 60).ToList();
        var waits = met.Count == 0 && Vector2.DistanceSquared(first.Position, target.Position) < 240 * 240 && Strength(world, ahead) < strength * 0.75f;
        if (!waits)
            band.WaitingSince = -1;
        else if (band.WaitingSince < 0)
            band.WaitingSince = world.Time;
        if (waits && world.Time - band.WaitingSince < 45)
        {
            var stop = ahead.Where(m => m.Order is AttackMoveOrder or MoveOrder).Select(m => m.Id).ToList();
            if (stop.Count > 0)
                world.Issue(new StopCommand(Race, stop));
            Head(world, members.Except(ahead), first.Position, 30, fighting: true);
            return;
        }

        var there = members.Where(m => m.Order is not EvadeOrder
            && (Vector2.DistanceSquared(m.Position, target.Position) < 80 * 80 || met.Any(f => Vector2.DistanceSquared(m.Position, f.Position) < 70 * 70))).ToList();
        Charge(world, there, target, met);
        Head(world, members.Except(there), target.Position, 25, fighting: true);
    }

    /// <summary>The fight is lost, or there is nothing left to take: the band turns home and is part of the army there again.</summary>
    private void GoHome(GameWorld world, Band band, List<Machine> members, Vector2? rally)
    {
        _bands.Remove(band);
        if (rally is { } point)
            Head(world, members, point, 40, fighting: false);
    }

    /// <summary>
    /// They fight where they are: together at the armed enemy nearest their middle, and only with none about at what they came
    /// for. One already firing at something armed goes on with that.
    /// </summary>
    private void Charge(GameWorld world, List<Machine> machines, Actor target, List<Actor> foes)
    {
        if (machines.Count == 0)
            return;
        var armed = foes.Select(f => f.Id).ToHashSet();
        var middle = machines.Aggregate(Vector2.Zero, (sum, m) => sum + m.Position) / machines.Count;
        var nearest = foes.Where(f => Vector2.DistanceSquared(f.Position, middle) < 90 * 90).OrderBy(f => Vector2.DistanceSquared(f.Position, middle)).ToList();
        foreach (var group in machines.Where(m => m.Order is not (AttackOrder or EvadeOrder) || m.Order is AttackOrder { Target: var at } && nearest.Count > 0 && !armed.Contains(at))
            .GroupBy(m => (nearest.FirstOrDefault(f => world.CanFireAt(m, f)) ?? target).Id).OrderBy(g => g.Key))
        {
            var free = group.Where(m => m.Order is not AttackOrder { Target: var at } || at != group.Key).Where(m => world.Find(group.Key) is { } prey && world.CanFireAt(m, prey)).Select(m => m.Id).ToList();
            if (free.Count > 0)
                world.Issue(new AttackCommand(Race, free, group.Key));
        }
    }

    /// <summary>Sends those that are not there and not on their way there already.</summary>
    private void Head(GameWorld world, IEnumerable<Machine> machines, Vector2 to, float near, bool fighting)
    {
        var sent = machines.Where(m => m.Order is not EvadeOrder && Vector2.DistanceSquared(m.Position, to) > near * near
            && !(m.Order is AttackMoveOrder { Target: var a } && fighting && Vector2.DistanceSquared(a, to) < 40 * 40)
            && !(m.Order is MoveOrder { Target: var b } && !fighting && Vector2.DistanceSquared(b, to) < 40 * 40)
            && !(fighting && m.Order is AttackOrder { Then: not null })).Select(m => m.Id).ToList();
        if (sent.Count > 0)
            world.Issue(fighting ? new AttackMoveCommand(Race, sent, to) : new MoveCommand(Race, sent, to));
    }
}
