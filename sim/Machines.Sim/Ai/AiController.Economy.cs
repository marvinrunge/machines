using System.Numerics;
using Machines.Import.Model;
using Machines.Sim.Combat;
using Machines.Sim.World;

namespace Machines.Sim.Ai;

/// <summary>
/// How a computer sees to its money since 0.8.2 (<see cref="MatchOptions.SkirmishEconomy"/>): its carriers go where the
/// ore is and there are as many as its mines need, it puts up smelters, its first two mines come before everything else,
/// its locators stay near home, its saving for a mine lets go, and its labs research what it wants first.
/// </summary>
public sealed partial class AiController
{
    /// <summary>Whether it plays by <see cref="MatchOptions.SkirmishEconomy"/>; set each think.</summary>
    private bool _economy;

    // ---- carriers -------------------------------------------------------------------------------

    /// <summary>How much longer than the straight line a carrier's way is, round buildings and hills.</summary>
    private const float Detour = 1.3f;

    /// <summary>Seconds a carrier loses at each end of its round besides loading: slowing, turning onto the pad, setting off.</summary>
    private const float PadTime = 2;

    /// <summary>At most this many carriers a mine that digs, and two more, and never more than <see cref="MaxCarriers"/>.</summary>
    private const int CarriersPerMine = 4, MaxCarriers = 30;

    /// <summary>Once in so many seconds a carrier its mine can spare moves to a mine that lacks one (<see cref="Haul"/>).</summary>
    private const float ShiftInterval = 15;

    private float _nextShift;

    /// <summary>Whether a mine still digs: its site has ore left.</summary>
    private static bool Yields(GameWorld world, Construction mine) => mine.MineralSite is { } site && world.Sites[site].Ore > 0;

    private List<Construction> OwnMines(GameWorld world) =>
        world.Constructions.Where(c => c.Race == Race && c.Complete && c.IsType("MINE")).ToList();

    private List<Construction> Stores(GameWorld world) =>
        world.Constructions.Where(c => c.Race == Race && c.Complete && c.Spec.Type is "SMELTER" or "POD").ToList();

    /// <summary>The ore a second a mine digs (EXTRACTION_RATE a minute).</summary>
    private static float Rate(Construction mine) => (mine.Stats.ExtractionRate ?? 0) / 60f;

    /// <summary>How far a mine's ore goes: to the nearest of the race's stores, as its carriers choose (GameWorld.BestSmelter).</summary>
    private static float Haulage(Construction mine, List<Construction> stores) => stores.Min(s => Vector2.Distance(s.Position, mine.Position));

    /// <summary>The ore a second a carrier brings from a mine that lies <paramref name="way"/> from its store: a load a round.</summary>
    private static float Brings(float capacity, float speed, float way) =>
        capacity / (2 * way * Detour / MathF.Max(1, speed) + 2 * (GameWorld.LoadingTime + PadTime));

    private static float Brings(Machine carrier, float way) => Brings(carrier.Stats.Capacity ?? 0, carrier.Stats.Speed, way);

    private static float Brings(GameWorld world, ResearchKey carrier, float way)
    {
        var stats = world.Data.Parm.Machine(carrier.TypeName).Level(carrier.HardwareLevel);
        return Brings(stats.Capacity ?? 0, stats.Speed, way);
    }

    /// <summary>
    /// What each mine that digs still lacks, in ore a second: what it digs less what the carriers serving it bring; and
    /// the carriers free to go, those idle and those empty on their way to a mine that has nothing left.
    /// </summary>
    private Dictionary<int, float> Lacks(GameWorld world, List<Machine> carriers, List<Construction> mines, List<Construction> stores, List<Machine> free)
    {
        var lack = mines.Where(m => Yields(world, m)).ToDictionary(m => m.Id, Rate);
        foreach (var carrier in carriers)
        {
            if (carrier.Order is TransportOrder transport && world.Find<Construction>(transport.Mine) is { } mine && GameWorld.WorthVisiting(mine))
            {
                if (lack.ContainsKey(mine.Id))
                    lack[mine.Id] -= Brings(carrier, Haulage(mine, stores));
            }
            else if (carrier.Order is IdleOrder || carrier.Order is TransportOrder && carrier.Ore == 0)
            {
                free.Add(carrier);
            }
        }
        return lack;
    }

    /// <summary>
    /// The carriers by need (<see cref="MatchOptions.SkirmishEconomy"/>): one idle, or empty on its way to a mine that has
    /// run dry, goes to the mine that lacks most; it no longer stands at a dry one for the rest of the game, as the
    /// scenarios' writers saw theirs do ("transporters don't move on to next mine"). Once in <see cref="ShiftInterval"/> one
    /// whose mine can spare it moves to the mine that lacks most. Each brings its ore to the store nearest it.
    /// </summary>
    private void Haul(GameWorld world, List<Machine> carriers)
    {
        var mines = OwnMines(world);
        var stores = Stores(world);
        if (stores.Count == 0)
            return;
        var free = new List<Machine>();
        var lack = Lacks(world, carriers, mines, stores, free);
        if (lack.Count == 0)
            return;
        var digging = mines.Where(m => lack.ContainsKey(m.Id)).ToList();
        foreach (var carrier in free)
        {
            var mine = digging.MaxBy(m => lack[m.Id])!;
            lack[mine.Id] -= Brings(carrier, Haulage(mine, stores));
            world.Issue(new TransportCommand(Race, [carrier.Id], mine.Id, 0));
        }

        if (world.Time < _nextShift || digging.Count < 2)
            return;
        _nextShift = world.Time + ShiftInterval;
        var needy = digging.MaxBy(m => lack[m.Id])!;
        if (lack[needy.Id] <= 0)
            return;
        Machine? spare = null;
        var gain = 0f;
        foreach (var carrier in carriers)
        {
            // Only an empty one on its way to load, at a mine that still has all it digs taken away without it.
            if (carrier.Order is not TransportOrder { Delivering: false } transport || carrier.Ore > 0 || transport.Mine == needy.Id
                || !lack.TryGetValue(transport.Mine, out var over) || over + Brings(carrier, Haulage(world.Find<Construction>(transport.Mine)!, stores)) > 0)
                continue;
            var brings = MathF.Min(lack[needy.Id], Brings(carrier, Haulage(needy, stores)));
            if (brings > gain)
            {
                gain = brings;
                spare = carrier;
            }
        }
        if (spare is not null)
            world.Issue(new TransportCommand(Race, [spare.Id], needy.Id, 0));
    }

    /// <summary>A bank this full, unbroken for <see cref="FullFor"/>, gets a smelter more (<see cref="PlanSmelter"/>).</summary>
    private const float FullBank = 0.9f;

    /// <summary>
    /// A carrier more (<see cref="MatchOptions.SkirmishEconomy"/>) when the mines that dig lack more ore a second than the
    /// carriers free and on order bring, up to <see cref="CarriersPerMine"/> a mine: of the level its factories build that
    /// carries most for its price (a level-1 carrier brings 40 for 30 BMUs, a level 5 1000 for 350). The scripts ask for two or
    /// three, enough only for a mine by the pod. A full bank does not stop it: a race that starts with more than its bank
    /// holds spends it down while the carriers come, and one that stopped them left a mine without any for nine minutes.
    /// </summary>
    private ResearchKey? CarrierWanted(GameWorld world, RaceState state, List<Machine> machines, List<ResearchKey> queued, List<Construction> factories)
    {
        var stores = Stores(world);
        if (stores.Count == 0)
            return null;
        var carriers = machines.Where(m => m.Spec.Type == "RESOURCE_CARRIER" && !m.IsScavenger).ToList();
        var onOrder = queued.Where(k => k.Type == "RESOURCE_CARRIER").ToList();
        var free = new List<Machine>();
        var lack = Lacks(world, carriers, OwnMines(world), stores, free);
        if (lack.Count == 0 || carriers.Count + onOrder.Count >= Math.Min(MaxCarriers, CarriersPerMine * lack.Count + 2))
            return null;
        var way = lack.Keys.Average(id => Haulage(world.Find<Construction>(id)!, stores));
        var lacking = lack.Values.Sum() - free.Sum(c => Brings(c, way)) - onOrder.Sum(k => Brings(world, k, way));
        if (lacking <= 0)
            return null;
        return world.Data.ResearchTree.Items
            .Where(i => i.Key.Type == "RESOURCE_CARRIER" && state.Researched.Contains(i.Key)
                && factories.Any(f => world.Data.FactoryOffer(f.Spec.SubType!, f.Stats.HardwareLevel).Contains(i.Key)))
            .OrderByDescending(i => Brings(world, i.Key, way) / MathF.Max(1, ResearchTree.FactoryPrice(i, world.Data.Parm)))
            .Select(i => i.Key)
            .FirstOrDefault();
    }

    // ---- smelters -------------------------------------------------------------------------------

    /// <summary>A mine further than this from every store gets a smelter of its own, this far from it towards the pod.</summary>
    private const float FarFromStore = 250, SmelterFromMine = 100;

    /// <summary>A bank nearly full this long, unbroken, gets a smelter more, up to <see cref="MaxSmelters"/>.</summary>
    private const float FullFor = 60;

    private const int MaxSmelters = 3;

    /// <summary>When the bank last came to be nearly full and has stayed so since; -1 while it is not.</summary>
    private float _fullSince = -1;

    /// <summary>The smelter it last planned, until it is placed.</summary>
    private Planned? _smelter;

    /// <summary>Whether it wants a smelter its constructors cannot build: it then gets one that can (<see cref="SmelterBuilder"/>).</summary>
    private bool _smelterWanted;

    /// <summary>
    /// A smelter more (<see cref="MatchOptions.SkirmishEconomy"/>): beside a mine that digs further than
    /// <see cref="FarFromStore"/> from every store, between it and the pod; or by the pod when the bank has been nearly full
    /// for <see cref="FullFor"/>, so the ore that comes in has room. The scenarios plan smelters for some races only, and the
    /// AI built nothing but the scenario's plans and mines: its income stopped at the pod's 500. One at a time, of the best
    /// level its constructors build, and only with the BMUs for it in the bank. A race whose constructors cannot build one
    /// (m_moon's yellow and green have dozers only) gets a constructor that can (<see cref="SmelterBuilder"/>).
    /// </summary>
    private void PlanSmelter(GameWorld world, List<Planned> plans, IReadOnlyList<ConstructionOrderEntry> buildable)
    {
        _smelterWanted = false;
        if (_smelter is not null && plans.Contains(_smelter)
            || world.Constructions.Any(c => c.Race == Race && !c.Complete && c.Spec.Type == "SMELTER"))
            return;
        var stores = Stores(world);
        if (stores.Count == 0 || Pod(world) is not { } pod)
            return;
        var far = OwnMines(world).Where(m => Yields(world, m) && Haulage(m, stores) > FarFromStore).MaxBy(m => Haulage(m, stores));
        Vector2 near;
        if (far is not null)
            near = far.Position + Vector2.Normalize(pod.Position - far.Position) * SmelterFromMine;
        else if (_fullSince >= 0 && world.Time - _fullSince >= FullFor && stores.Count(s => s.Spec.Type == "SMELTER") < SmeltersAllowed(world))
            near = pod.Position;
        else
            return;
        var level = buildable.Any(e => e.Type == "SMELTER" && e.HardwareLevel == 3) ? 3 : buildable.Any(e => e.Type == "SMELTER" && e.HardwareLevel == 1) ? 1 : 0;
        _smelterWanted = level == 0;
        if (level == 0 || world.Races[Race].Bmu < world.Data.Parm.Construction("SMELTER").Level(level).Cost)
            return;
        if (Spot(world, "SMELTER", null, level, near) is not { } spot)
            return;
        _smelter = new Planned("SMELTER", null, level, [(spot, 0)], MinePriority, false);
        plans.Add(_smelter);
    }

    /// <summary>
    /// The cheapest constructor that builds a smelter, for a race that wants one and has none that can (<see cref="PlanSmelter"/>);
    /// none where the scenario keeps smelters from the race.
    /// </summary>
    private ResearchKey? SmelterBuilder(GameWorld world)
    {
        var order = world.Data.ConstructionOrder;
        var smelter = order.Entries.ToList().FindIndex(e => e.Type == "SMELTER");
        var state = world.Races[Race];
        if (smelter < 0 || world.Options.RestrictConstruction && state.Locked.Any(e => e.Type == "SMELTER" && e.HardwareLevel == 1))
            return null;
        return world.Data.ResearchTree.Items
            .Where(i => i.Key.Type == "CONSTRUCTOR" && state.Available.Contains(i.Key)
                && world.Data.Parm.Machine(i.Key.TypeName).Level(i.Key.HardwareLevel).MostAdvancedConstruction is { } reach && order.IndexOf(reach) >= smelter)
            .MinBy(i => ResearchTree.FactoryPrice(i, world.Data.Parm))?.Key;
    }

    /// <summary>
    /// The first place round <paramref name="near"/>, ring by ring out to 160 m, where the building may go; off the sites of
    /// <paramref name="clearOf"/>, when given: m_dales's blue put its first factory by the pod where the scenario's lab was to
    /// stand, and had no lab all game.
    /// </summary>
    private Vector2? Spot(GameWorld world, string type, string? subType, int level, Vector2 near, IReadOnlyList<Planned>? clearOf = null)
    {
        var width = world.Planet.Surface.Width;
        var depth = world.Planet.Surface.Depth;
        var stats = world.Data.Parm.Construction(subType is null ? type : $"{type} {subType}").Level(level);
        var (min, max) = Construction.LocalFootprint(stats, 0);
        List<(Vector2 Min, Vector2 Max)>? taken = null;
        for (var radius = 0f; radius <= 160; radius += 20)
        {
            for (var i = 0; i < (radius == 0 ? 1 : 12); i++)
            {
                var angle = i * MathF.PI / 6;
                var place = near + new Vector2(DetMath.Cos(angle), DetMath.Sin(angle)) * radius;
                if (place.X < 20 || place.Y < 20 || place.X > width - 20 || place.Y > depth - 20)
                    continue;
                if (world.WhyCannotPlace(Race, type, subType, level, place, 0) is not null)
                    continue;
                if (clearOf is not null)
                {
                    taken ??= clearOf.SelectMany(p => p.Sites.Select(s =>
                    {
                        var (lo, hi) = Construction.LocalFootprint(world.Data.Parm.Construction(p.SubType is null ? p.Type : $"{p.Type} {p.SubType}").Level(p.Level), s.Orientation);
                        return (lo + s.Position - new Vector2(PlanMargin), hi + s.Position + new Vector2(PlanMargin));
                    })).ToList();
                    if (taken.Any(t => place.X + max.X > t.Min.X && place.X + min.X < t.Max.X && place.Y + max.Y > t.Min.Y && place.Y + min.Y < t.Max.Y))
                        continue;
                }
                return place;
            }
        }
        return null;
    }

    /// <summary>The room <see cref="Spot"/> leaves round a planned building's footprint, for the way to its door.</summary>
    private const float PlanMargin = 4;

    // ---- mines and their sites ------------------------------------------------------------------

    /// <summary>
    /// Whether a place belongs to another race (<see cref="MatchOptions.SkirmishEconomy"/>): it lies nearer another race's pod
    /// than this one's, or within reach of another race's missile emplacement. Its locators leave its deposits alone and
    /// it plans no mine there: on m_contrl blue's locator wandered off to red's deposit and red built a mine on blue's,
    /// beside blue's pod, where blue's turrets shot it.
    /// </summary>
    private bool Foreign(GameWorld world, Vector2 place)
    {
        if (Pod(world) is not { } pod)
            return false;
        var home = Vector2.DistanceSquared(place, pod.Position);
        return world.Constructions.Any(c => c.Race != Race
            && (c.IsType("POD") && Vector2.DistanceSquared(place, c.Position) < home
                || c.IsType("MISSILE_EMPLACEMENT") && Vector2.DistanceSquared(place, c.Position) < TowerReach * TowerReach));
    }

    private const float TowerReach = 150;

    /// <summary>Whether a mine it plans can be placed now, money aside, on a place of its own (<see cref="Foreign"/>).</summary>
    private bool CanPlaceMine(GameWorld world, Planned plan) =>
        plan.Sites.Any(s => !Foreign(world, s.Position) && world.WhyCannotPlace(Race, "MINE", null, plan.Level, s.Position, s.Orientation, bank: false) is null);

    /// <summary>Whether a factory, standing or being built, builds level-1 carriers.</summary>
    private static bool BuildsCarriers(GameWorld world, Construction factory) =>
        world.Data.FactoryOffer(factory.Spec.SubType!, factory.Stats.HardwareLevel).Any(k => k.Type == "RESOURCE_CARRIER");

    /// <summary>What a race without a mine that digs keeps in hand when it starts a building other than a mine (<see cref="Construct"/>).</summary>
    private const float OpeningReserve = 100;

    /// <summary>Mines it has that dig or are being built (<see cref="Construct"/>: the first two come before the scenario's plans).</summary>
    private int MinesUnderWay(GameWorld world) =>
        world.Constructions.Count(c => c.Race == Race && c.IsType("MINE") && (!c.Complete || Yields(world, c)));

    // ---- saving for a mine ----------------------------------------------------------------------

    /// <summary>Saving lets go after this many seconds, for <see cref="HoldBreak"/>, before it may hold again.</summary>
    private const float HoldLimit = 90, HoldBreak = 60;

    /// <summary>When the race began to save, unbroken since, or its mines under construction last went on; -1 while it does not.</summary>
    private float _holdSince = -1;

    /// <summary>What its mines under construction had been built at the last think.</summary>
    private float _minesBuilt;

    /// <summary>The BMUs its mines under construction still want.</summary>
    private float MinesToPay(GameWorld world) =>
        world.Constructions.Where(c => c.Race == Race && !c.Complete && c.IsType("MINE")).Sum(c => c.Stats.Cost - c.Built);

    /// <summary>
    /// Whether it saves now (<see cref="MatchOptions.SkirmishEconomy"/>), given whether it would: at most
    /// <see cref="HoldLimit"/> at a stretch while no mine of its goes on being built, then not for <see cref="HoldBreak"/>,
    /// so that a mine it cannot finish no longer holds its factories for the rest of the game.
    /// </summary>
    private bool Saves(GameWorld world, bool would)
    {
        var built = world.Constructions.Where(c => c.Race == Race && !c.Complete && c.IsType("MINE")).Sum(c => c.Built);
        var going = built > _minesBuilt;
        _minesBuilt = built;
        if (!would)
        {
            _holdSince = -1;
            return false;
        }
        if (_holdSince < 0 || going && world.Time - _holdSince < HoldLimit || world.Time - _holdSince >= HoldLimit + HoldBreak)
            _holdSince = world.Time;
        return world.Time - _holdSince < HoldLimit;
    }

    // ---- research -------------------------------------------------------------------------------

    /// <summary>How many items a lab is given at a time (<see cref="MatchOptions.SkirmishEconomy"/>), so what is wanted comes next.</summary>
    private const int LabQueue = 2;

    /// <summary>
    /// Research by need (<see cref="MatchOptions.SkirmishEconomy"/>): each lab with a technician in it has at most
    /// <see cref="LabQueue"/> items before it, the first of <see cref="ResearchOrder"/> it can take. All that was open went
    /// into the labs at once, in the tree's order, and what the squads waited for came last.
    /// </summary>
    private void ResearchByNeed(GameWorld world)
    {
        var state = world.Races[Race];
        var labs = world.Constructions.Where(c => c.Race == Race && c.Complete && c.IsType("HARDWARE_LAB") && c.Technicians.Count > 0).ToList();
        var load = labs.ToDictionary(l => l.Id, l => l.ResearchQueue.Count);
        var queued = labs.SelectMany(l => l.ResearchQueue).ToHashSet();
        foreach (var key in ResearchOrder(world, state))
        {
            if (labs.All(l => load[l.Id] >= LabQueue))
                return;
            if (queued.Contains(key) || !state.Available.Contains(key) || state.Researched.Contains(key))
                continue;
            var lab = labs.Where(l => load[l.Id] < LabQueue && world.WhyCannotResearch(Race, key, l) is null).MinBy(l => load[l.Id]);
            if (lab is null)
                continue;
            world.Issue(new ResearchCommand(Race, lab.Id, key));
            load[lab.Id]++;
            queued.Add(key);
        }
    }

    /// <summary>
    /// What the race researches in turn: the next step towards each machine its squads want, squad by squad; then the
    /// constructor for a smelter or a factory it wants (<see cref="PlanSmelter"/>, <see cref="PlanFactory"/>) and the
    /// technician its squads' research wants (<see cref="TechnicianWanted"/>), and the ion cannon where it is to fire one
    /// (<see cref="IonCannonWanted"/>); then the machines that bring money in and the
    /// technicians; then the next level of its squads' fighters (<see cref="UpgradeTargets"/>); then the rest in the tree's
    /// order.
    /// </summary>
    private IEnumerable<ResearchKey> ResearchOrder(GameWorld world, RaceState state)
    {
        var tree = world.Data.ResearchTree;
        foreach (var squad in _squads.Values.Where(s => !s.Abandoned).OrderBy(s => s.Squad.Number))
        {
            foreach (var place in squad.Squad.Members.OrderBy(o => o.Priority))
            {
                if (NextStep(tree, state, place.Machine) is { } step)
                    yield return step;
            }
        }
        if (_smelterWanted && SmelterBuilder(world) is { } builder && NextStep(tree, state, builder) is { } toBuilder)
            yield return toBuilder;
        if (_lateGame && _factoryReach >= 0 && BuilderFor(world, _factoryReach) is { } factoryBuilder && NextStep(tree, state, factoryBuilder) is { } toFactoryBuilder)
            yield return toFactoryBuilder;
        if (_lateGame && TechnicianWanted(world) is { } technician && NextStep(tree, state, technician) is { } toTechnician)
            yield return toTechnician;
        if (_lateGame && IonCannonWanted(world) is { } ion && NextStep(tree, state, ion) is { } toIon)
            yield return toIon;
        foreach (var item in tree.Items.Where(i => Earns(i.Key) || i.Key.Type == "TECHNICIAN"))
            yield return item.Key;
        if (_lateGame)
        {
            foreach (var better in UpgradeTargets(world))
            {
                if (NextStep(tree, state, better) is { } toBetter)
                    yield return toBetter;
            }
        }
        foreach (var item in tree.Items)
            yield return item.Key;
    }

    /// <summary>The first thing still to research on the way to a machine: the machine, or the eldest of its forebears not yet researched.</summary>
    private static ResearchKey? NextStep(ResearchTree tree, RaceState state, ResearchKey key)
    {
        // A script that asks for the Demon Warlord where the match has none (MatchOptions.HasDemon) asks in vain, as it did in the original.
        if (key == VirusRules.Demon && !state.Available.Contains(key))
            return null;
        ResearchKey? step = null;
        for (var item = tree.Find(key); item is not null && !state.Researched.Contains(item.Key); item = item.Parent is { } parent ? tree.Find(parent) : null)
            step = item.Key;
        return step;
    }
}
