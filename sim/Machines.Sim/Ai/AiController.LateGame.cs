using System.Numerics;
using Machines.Import.Model;
using Machines.Sim.Combat;
using Machines.Sim.World;

namespace Machines.Sim.Ai;

/// <summary>
/// The late game of a skirmish computer (<see cref="MatchOptions.SkirmishLateGame"/>): its squads are built again once
/// their DO is spent, ready ones set out together, it builds better fighters than its script asks for on every level, and
/// it puts up the factories its squads need. The scripts were written for the 1999 AI, whose factories built on at an
/// empty bank; the remake's ran out of squads, or of the factories for them, halfway through the game.
/// </summary>
public sealed partial class AiController
{
    /// <summary>Whether it plays by <see cref="MatchOptions.SkirmishLateGame"/>; set each think.</summary>
    private bool _lateGame;

    // ---- squads built again ---------------------------------------------------------------------

    /// <summary>
    /// The seconds after its DO is spent that a squad is built again (<see cref="Reinforce"/>): an easy computer waits five
    /// minutes, a normal one three, a hard one a minute and a half.
    /// </summary>
    public static float Pause(AiLevel level) => level switch
    {
        AiLevel.Easy => 300,
        AiLevel.Hard => 90,
        _ => 180,
    };

    /// <summary>
    /// A squad whose DO is spent wants machines again once <see cref="Pause"/> has gone by, and counts its DO afresh: the
    /// scripts' squads have DO 1 to 4, so after half an hour the 1999 AI's army, which its free factories had kept up, was
    /// all but spent in the remake. What it has left fights on meanwhile, as before.
    /// </summary>
    private void Reinforce(GameWorld world)
    {
        var pause = Pause(world.Options.AiLevel);
        foreach (var state in _squads.Values.Where(s => s.Abandoned && world.Time - s.AbandonedAt >= pause))
        {
            state.Abandoned = false;
            state.DoLeft = state.Squad.Operations.OfType<AttackOperation>().FirstOrDefault()?.DoCount ?? -1;
        }
    }

    // ---- waves ----------------------------------------------------------------------------------

    /// <summary>
    /// The fighters a wave sets out with at least (<see cref="Gather"/>): a normal computer's six, one more each five
    /// minutes, up to 18; a hard one's eight, one more each four minutes, up to 24. An easy computer's squads set out
    /// alone, as the scripts' did.
    /// </summary>
    public static int WaveSize(AiLevel level, float time) => level switch
    {
        AiLevel.Easy => 0,
        AiLevel.Hard => Math.Min(24, 8 + (int)(time / 240)),
        _ => Math.Min(18, 6 + (int)(time / 300)),
    };

    /// <summary>A squad ready this long sets out with whoever else is ready, wave or not (<see cref="Gather"/>).</summary>
    public const float WaveWait = 120;

    /// <summary>
    /// A squad gathered at its assembly point waits for the others (<see cref="MatchOptions.SkirmishLateGame"/>): once the
    /// fighters of all the squads that are ready make a wave (<see cref="WaveSize"/>), or the first of them has waited
    /// <see cref="WaveWait"/>, they all set out together. Each squad of the scripts set out alone, three or four
    /// machines at a time, and was beaten as it came.
    /// </summary>
    private void Gather(GameWorld world, SquadState state)
    {
        if (state.ReadySince < 0)
            state.ReadySince = world.Time;
        var ready = _squads.Values.Where(s => s.ReadySince >= 0 && !s.Rampaging).ToList();
        var strength = ready.Sum(s => world.Machines.Count(m => m.Race == Race && !m.IsDead && m.Squad == s.Squad.Number && m.CanFight && m.Inside is null));
        if (strength < WaveSize(world.Options.AiLevel, world.Time) && world.Time - ready.Min(s => s.ReadySince) < WaveWait)
            return;
        foreach (var squad in ready)
        {
            SetLoose(squad, world.Machines.Where(m => m.Race == Race && !m.IsDead && m.Squad == squad.Squad.Number && m.Inside is null && m.Order is not EnterGarrisonOrder).ToList());
            squad.ReadySince = -1;
            squad.NextUpdate = world.Time;
        }
    }

    // ---- better fighters ------------------------------------------------------------------------

    /// <summary>
    /// How many levels short of the best it has researched a computer builds a fighter's place (<see cref="Upgrade"/>):
    /// a hard one none, a normal one one, an easy one two. Without <see cref="MatchOptions.SkirmishLateGame"/> only a hard
    /// one built better than its script.
    /// </summary>
    public static int UpgradeLag(AiLevel level) => level switch
    {
        AiLevel.Easy => 2,
        AiLevel.Hard => 0,
        _ => 1,
    };

    /// <summary>
    /// The next level of each kind of fighter its squads want (<see cref="MatchOptions.SkirmishLateGame"/>): of the place's
    /// type and kind, the lowest level above the best the race has researched of it that a factory of global.cst builds; the
    /// place's weapons first, then the cheapest to research. The scripts ask mostly for fighters of level 3, and the race
    /// researched no better one before the tree's order came to it, if ever.
    /// </summary>
    private IEnumerable<ResearchKey> UpgradeTargets(GameWorld world)
    {
        var tree = world.Data.ResearchTree;
        var state = world.Races[Race];
        var seen = new HashSet<(string, string?)>();
        foreach (var squad in _squads.Values.Where(s => !s.Abandoned).OrderBy(s => s.Squad.Number))
        {
            foreach (var place in squad.Squad.Members.OrderBy(o => o.Priority).Select(o => o.Machine))
            {
                if (!Fighter(place) || !seen.Add((place.Type, place.SubType)))
                    continue;
                var kind = tree.Items.Where(i => i.Key.Type == place.Type && i.Key.SubType == place.SubType).ToList();
                var top = kind.Where(i => state.Researched.Contains(i.Key)).Select(i => i.Key.HardwareLevel).Append(place.HardwareLevel).Max();
                var next = kind.Where(i => i.Key.HardwareLevel > top && state.Available.Contains(i.Key) && FactoryFor(world, i.Key) is not null)
                    .OrderBy(i => i.Key.HardwareLevel).ThenBy(i => i.Key.WeaponCombo == place.WeaponCombo ? 0 : 1).ThenBy(i => i.ResearchCost)
                    .FirstOrDefault();
                if (next is not null)
                    yield return next.Key;
            }
        }
        // Once there is nothing better of them, the Demon Warlord, where its squads want commanders (OrDemon).
        if (seen.Contains((VirusRules.Demon.Type, VirusRules.Demon.SubType)) && TakesDemons(world) && state.Available.Contains(VirusRules.Demon)
            && !state.Researched.Contains(VirusRules.Demon) && FactoryFor(world, VirusRules.Demon) is not null)
            yield return VirusRules.Demon;
    }

    /// <summary>Whether the computer builds the Demon Warlord of itself: in the late game of a skirmish, unless it is an easy one.</summary>
    private bool TakesDemons(GameWorld world) => _lateGame && world.Options.AiLevel != AiLevel.Easy;

    /// <summary>
    /// What is built for a commander's place: the Demon Warlord, whom hardly a script asks for, in one of every three, once
    /// he is researched and a factory of its builds him, one wanted at a time (a think builds no more than one of a kind); the
    /// first commander it builds then is one. Any other fighter stays.
    /// </summary>
    private ResearchKey OrDemon(GameWorld world, RaceState state, List<Machine> machines, List<Construction> factories, List<ResearchKey> queued,
        List<ResearchKey> wants, ResearchKey key)
    {
        var demon = VirusRules.Demon;
        if (key.Type != demon.Type || key.SubType != demon.SubType || key == demon || wants.Contains(demon) || !TakesDemons(world) || state.Hold || !state.Researched.Contains(demon)
            || !factories.Any(f => world.Data.FactoryOffer(f.Spec.SubType!, f.Stats.HardwareLevel).Contains(demon)))
            return key;
        var commanders = machines.Select(KeyOf).Concat(queued).Where(k => k.Type == demon.Type && k.SubType == demon.SubType).ToList();
        return commanders.Count(k => k == demon) * 3 <= commanders.Count ? demon : key;
    }

    /// <summary>
    /// The best fighter of each kind its squads want that it has researched and may build for their places
    /// (<see cref="UpgradeLag"/>), where no factory of its builds it: a factory for it is put up (<see cref="PlanFactory"/>).
    /// </summary>
    private IEnumerable<ResearchKey> UpgradesUnbuilt(GameWorld world, List<Construction> factories)
    {
        var state = world.Races[Race];
        var lag = UpgradeLag(world.Options.AiLevel);
        var seen = new HashSet<(string, string?)>();
        foreach (var place in _squads.Values.Where(s => !s.Abandoned).OrderBy(s => s.Squad.Number).SelectMany(s => s.Squad.Members.OrderBy(o => o.Priority)).Select(o => o.Machine))
        {
            if (!Fighter(place) || !seen.Add((place.Type, place.SubType)))
                continue;
            var kind = state.Researched.Where(k => k.Type == place.Type && k.SubType == place.SubType && k.HardwareLevel > place.HardwareLevel).ToList();
            if (kind.Count == 0)
                continue;
            var allowed = kind.Max(k => k.HardwareLevel) - lag;
            var best = kind.Where(k => k.HardwareLevel <= allowed).OrderByDescending(k => k.HardwareLevel).ThenBy(k => k.ToString(), StringComparer.Ordinal).ToList();
            if (best.Count > 0 && !best.Any(k => factories.Any(f => world.Data.FactoryOffer(f.Spec.SubType!, f.Stats.HardwareLevel).Contains(k))))
                yield return best[0];
        }
    }

    // ---- technicians ----------------------------------------------------------------------------

    /// <summary>The technician of each level, by the TECH_LEVEL a research item needs: 1 Technician, 2 Engineer, 3 Brainbox.</summary>
    private static readonly ResearchKey[] Technicians =
        [new("TECHNICIAN", "LAB_TECH", 2, null), new("TECHNICIAN", "TECH_BOY", 3, null), new("TECHNICIAN", "BRAIN_BOX", 5, null)];

    /// <summary>
    /// The technician the next step towards its squads' machines needs and the race has none of
    /// (<see cref="MatchOptions.SkirmishLateGame"/>), or null: every fighter of level 4 and 5 needs an Engineer to research,
    /// a ninja and the pod's ion cannon a Brainbox, and the computer built only Technicians for its labs. A script that
    /// asked for no better one held its computer at level 3 for good.
    /// </summary>
    private ResearchKey? TechnicianWanted(GameWorld world)
    {
        var tree = world.Data.ResearchTree;
        var state = world.Races[Race];
        var has = world.HighestTechLevel(Race);
        var needs = 0;
        var wanted = _squads.Values.Where(s => !s.Abandoned).SelectMany(s => s.Squad.Members).Select(o => o.Machine).Concat(UpgradeTargets(world));
        if (IonCannonWanted(world) is { } ion)
            wanted = wanted.Append(ion);
        foreach (var machine in wanted)
        {
            if (NextStep(tree, state, machine) is { } step && tree.Find(step) is { } item && item.TechLevel > has)
                needs = Math.Max(needs, item.TechLevel);
        }
        return needs is > 0 and <= 3 ? Technicians[needs - 1] : null;
    }

    // ---- factories ------------------------------------------------------------------------------

    /// <summary>The fighters it wanted last think that no factory of its took (<see cref="Produce"/>): none builds them, or all that do are full.</summary>
    private readonly List<ResearchKey> _unplaced = [];

    /// <summary>The factory it last planned, until it is placed.</summary>
    private Planned? _factory;

    /// <summary>The place in global.cst of a factory or silo it wants and its constructors cannot build; a constructor that can is got (<see cref="Produce"/>).</summary>
    private int _factoryReach = -1;

    /// <summary>At most so many military factories it puts up of its own (<see cref="PlanFactory"/>), besides the scenario's.</summary>
    private const int MaxFactories = 6;

    /// <summary>
    /// A factory more (<see cref="MatchOptions.SkirmishLateGame"/>): one that builds a machine it wants and no factory of its
    /// builds, a better fighter for its squads' places (<see cref="UpgradesUnbuilt"/>) too (a level-4 knight wants a military
    /// factory of level 3, an Engineer a civilian one of level 3, which several scenarios plan last or not at all), before
    /// the scenario's plans; or, with two mines digging and its bank nearly full for <see cref="FullFor"/>,
    /// while its factories cannot take what is wanted, another of the kind most wanted, after them, up to
    /// <see cref="MaxFactories"/>. The scenario's plan for one that builds the fighter comes first where there is one; else
    /// one of its own, one at a time, by the pod, off the sites of the scenario's plans (<see cref="Spot"/>), once a quarter
    /// of its price is in the bank. A race whose constructors cannot build it gets one that can.
    /// </summary>
    private void PlanFactory(GameWorld world, List<Planned> plans, IReadOnlyList<ConstructionOrderEntry> buildable)
    {
        _factoryReach = -1;
        if (Pod(world) is not { } pod)
            return;
        var factories = world.Constructions.Where(c => c.Race == Race && c.IsType("FACTORY")).ToList();
        if (PlanWarFactory(world, plans, factories, buildable, pod))
            return;
        ConstructionOrderEntry? wanted = null;
        var priority = MinePriority;
        var entries = world.Data.ConstructionOrder.Entries.ToList();
        foreach (var key in _unplaced.Concat(UpgradesUnbuilt(world, factories)))
        {
            if (factories.Any(f => world.Data.FactoryOffer(f.Spec.SubType!, f.Stats.HardwareLevel).Contains(key)))
                continue;
            // The scenario's own plan for one comes first, where it can stand: a race starts with its pod only, and
            // its first factory, put up by the pod, took the place of its lab.
            var plan = plans.FirstOrDefault(p => p.Type == "FACTORY" && p.SubType is { } sub && world.Data.FactoryOffer(sub, p.Level).Contains(key)
                && (!buildable.Any(e => e.Type == p.Type && e.SubType == p.SubType && e.HardwareLevel == p.Level)
                    || p.Sites.Any(s => world.WhyCannotPlace(Race, p.Type, p.SubType, p.Level, s.Position, s.Orientation, bank: false) is null)));
            if (plan is not null)
            {
                var entry = entries.FindIndex(e => e.Type == plan.Type && e.SubType == plan.SubType && e.HardwareLevel == plan.Level);
                if (!buildable.Any(e => e.Type == plan.Type && e.SubType == plan.SubType && e.HardwareLevel == plan.Level))
                {
                    if (entry >= 0 && !(world.Options.RestrictConstruction && world.Races[Race].Locked.Contains(entries[entry])))
                        _factoryReach = entry;
                }
                else if (plan.Priority < MinePriority)
                    plans[plans.IndexOf(plan)] = plan with { Priority = MinePriority };
                return;
            }
            if (FactoryFor(world, key) is { } own)
            {
                wanted = own;
                break;
            }
        }
        // One of its own at a time. One it planned for a full bank waits behind the scenario's plans, and gives way to one
        // its squads need: m_desert's blue waited half an hour for its Engineer's factory behind thirteen turrets.
        if (_factory is not null && plans.Contains(_factory))
        {
            if (wanted is null || _factory.Priority >= MinePriority)
                return;
            plans.Remove(_factory);
            _factory = null;
        }
        if (world.Constructions.Any(c => c.Race == Race && !c.Complete && c.IsType("FACTORY")))
            return;
        // A start with more than the bank holds is not wealth: its factories came before its labs and mines.
        if (wanted is null && Rich(world) && factories.Count(f => f.Spec.SubType == "MILITARY") < MaxFactories)
        {
            wanted = _unplaced.Where(Fighter).Select(k => FactoryFor(world, k)).OfType<ConstructionOrderEntry>()
                .GroupBy(e => e).OrderByDescending(g => g.Count()).ThenBy(g => g.Key.HardwareLevel).Select(g => g.Key).FirstOrDefault();
            priority = 0;
        }
        if (wanted is null)
            return;
        if (!buildable.Contains(wanted))
        {
            if (!(world.Options.RestrictConstruction && world.Races[Race].Locked.Contains(wanted)))
                _factoryReach = entries.IndexOf(wanted);
            return;
        }
        var cost = world.Data.Parm.Construction($"FACTORY {wanted.SubType}").Level(wanted.HardwareLevel).Cost;
        if (world.Races[Race].Bmu < cost / 4f || Spot(world, "FACTORY", wanted.SubType, wanted.HardwareLevel, pod.Position, plans) is not { } spot)
            return;
        _factory = new Planned("FACTORY", wanted.SubType, wanted.HardwareLevel, [(spot, 0)], priority, false);
        plans.Add(_factory);
    }

    // ---- ion cannon and nukes -------------------------------------------------------------------

    /// <summary>How long before its first squad that fires them sets out a race readies its ion cannon or silo (<see cref="Strike"/>).</summary>
    public const float StrikeLead = 20 * 60;

    /// <summary>
    /// When a race readies its ion cannon or its nukes (<see cref="MatchOptions.SkirmishLateGame"/>), or never: <see cref="StrikeLead"/>
    /// before the first of its squads told to fire them (the scripts' USE ION_ORBITAL_CANNON, USE NUKE) sets out.
    /// </summary>
    private float StrikeFrom(GameWorld world, bool nuke) =>
        _squads.Values.Select(s => s.Squad.Operations.OfType<AttackOperation>().FirstOrDefault())
            .Where(a => a is not null && (nuke ? a.UseNuke : a.UseIonCannon))
            .Select(a => a!.DelayMinutes * 60 * MatchOptions.AiDelay(world.Options.AiLevel) - StrikeLead)
            .DefaultIfEmpty(float.MaxValue).Min();

    /// <summary>The research for the ion cannon where a squad is to fire it and its time has come (<see cref="StrikeFrom"/>), or null.</summary>
    private ResearchKey? IonCannonWanted(GameWorld world) =>
        world.Time >= StrikeFrom(world, nuke: false) && !world.Races[Race].Researched.Contains(GameWorld.IonCannonResearch)
        && world.Races[Race].Available.Contains(GameWorld.IonCannonResearch) ? GameWorld.IonCannonResearch : null;

    /// <summary>The silo it last planned, until it is placed.</summary>
    private Planned? _silo;

    /// <summary>
    /// A nuclear silo where a squad is to fire nukes and its time has come (<see cref="StrikeFrom"/>): the scenario's plan for
    /// one before the rest of its plans, else one of its own by the pod; a race whose constructors cannot build one gets one
    /// that can. The scenarios plan their silo last, and the squads told to use nukes had none to use.
    /// </summary>
    private void PlanSilo(GameWorld world, List<Planned> plans, IReadOnlyList<ConstructionOrderEntry> buildable)
    {
        // A match without superweapons has no silo to build (MatchOptions.Superweapons).
        if (!world.Options.Superweapons || world.Time < StrikeFrom(world, nuke: true) || _silo is not null && plans.Contains(_silo)
            || world.Constructions.Any(c => c.Race == Race && c.IsType("MISSILE_EMPLACEMENT", "ICBM"))
            || Pod(world) is not { } pod)
            return;
        var entries = world.Data.ConstructionOrder.Entries.ToList();
        var index = entries.FindIndex(e => e.Type == "MISSILE_EMPLACEMENT" && e.SubType == "ICBM");
        if (index < 0 || world.Options.RestrictConstruction && world.Races[Race].Locked.Contains(entries[index]))
            return;
        var silo = entries[index];
        if (!buildable.Contains(silo))
        {
            // A factory it wants comes first: the constructor for the silo comes from a civilian factory of level 5.
            if (_factoryReach < 0)
                _factoryReach = index;
            return;
        }
        var planned = plans.FirstOrDefault(p => p.Type == silo.Type && p.SubType == silo.SubType && p.Level == silo.HardwareLevel
            && p.Sites.Any(s => world.WhyCannotPlace(Race, p.Type, p.SubType, p.Level, s.Position, s.Orientation, bank: false) is null));
        if (planned is not null)
        {
            if (planned.Priority < MinePriority)
                plans[plans.IndexOf(planned)] = planned with { Priority = MinePriority };
            return;
        }
        var cost = world.Data.Parm.Construction($"{silo.Type} {silo.SubType}").Level(silo.HardwareLevel).Cost;
        if (world.Races[Race].Bmu < cost / 4f || Spot(world, silo.Type, silo.SubType, silo.HardwareLevel, pod.Position, plans) is not { } spot)
            return;
        _silo = new Planned(silo.Type, silo.SubType, silo.HardwareLevel, [(spot, 0)], MinePriority, false);
        plans.Add(_silo);
    }

    // ---- labs where the money lies idle -----------------------------------------------------------

    /// <summary>Whether its money lies idle (<see cref="MatchOptions.SkirmishLateGame"/>): two mines dig and the bank has been nearly full for <see cref="FullFor"/>.</summary>
    private bool Rich(GameWorld world) => _fullSince >= 0 && world.Time - _fullSince >= FullFor && OwnMines(world).Count(m => Yields(world, m)) >= 2;

    /// <summary>The labs a race has at most before it puts up one of its own (<see cref="PlanLab"/>).</summary>
    private const int MaxLabs = 4;

    /// <summary>The lab it last planned, until it is placed.</summary>
    private Planned? _lab;

    /// <summary>
    /// A lab more where its money lies idle (<see cref="Rich"/>): the scenario's plan for one, of the best level its
    /// constructors build, before the rest of its plans; with none left, a lab of level 3 of its own by the pod, of the kind
    /// with fewer research stations, while it has fewer than <see cref="MaxLabs"/>. The scenarios plan their labs of level
    /// 3, with four stations against level 1's one, after their turrets, and a race researched at one technician's pace
    /// with thousands in the bank.
    /// </summary>
    private void PlanLab(GameWorld world, List<Planned> plans, IReadOnlyList<ConstructionOrderEntry> buildable)
    {
        if (!Rich(world) || _lab is not null && plans.Contains(_lab)
            || world.Constructions.Any(c => c.Race == Race && !c.Complete && c.IsType("HARDWARE_LAB"))
            || Pod(world) is not { } pod)
            return;
        bool Buildable(string? sub, int level) => buildable.Any(e => e.Type == "HARDWARE_LAB" && e.SubType == sub && e.HardwareLevel == level);
        var planned = plans.Where(p => p.Type == "HARDWARE_LAB" && Buildable(p.SubType, p.Level)
                && p.Sites.Any(s => world.WhyCannotPlace(Race, p.Type, p.SubType, p.Level, s.Position, s.Orientation, bank: false) is null))
            .OrderByDescending(p => p.Level).FirstOrDefault();
        if (planned is not null)
        {
            if (planned.Priority < MinePriority)
                plans[plans.IndexOf(planned)] = planned with { Priority = MinePriority };
            return;
        }
        var labs = world.Constructions.Where(c => c.Race == Race && c.IsType("HARDWARE_LAB")).ToList();
        if (labs.Count >= MaxLabs)
            return;
        int Stations(string sub) => labs.Where(l => l.Spec.SubType == sub).Sum(GameWorld.ResearchStations);
        var kind = Stations("MILITARY") <= Stations("CIVILIAN") ? "MILITARY" : "CIVILIAN";
        if (!Buildable(kind, 3))
            return;
        var cost = world.Data.Parm.Construction($"HARDWARE_LAB {kind}").Level(3).Cost;
        if (world.Races[Race].Bmu < cost / 4f || Spot(world, "HARDWARE_LAB", kind, 3, pod.Position, plans) is not { } spot)
            return;
        _lab = new Planned("HARDWARE_LAB", kind, 3, [(spot, 0)], MinePriority, false);
        plans.Add(_lab);
    }

    /// <summary>
    /// The best technician its factories build, for a free research station where its money lies idle (<see cref="Rich"/>),
    /// or null: the scripts ask for a technician or two, and the stations of a lab of level 3 stood empty.
    /// </summary>
    private ResearchKey? StationWanted(GameWorld world, List<Machine> machines, List<Construction> labs, List<Construction> factories)
    {
        if (!Rich(world))
            return null;
        var free = labs.Sum(l => Math.Max(0, GameWorld.ResearchStations(l) - l.Technicians.Count)) - machines.Count(m => m.Spec.Type == "TECHNICIAN" && m.Inside is null);
        if (free <= 0)
            return null;
        var state = world.Races[Race];
        return Enumerable.Reverse(Technicians).FirstOrDefault(t => state.Researched.Contains(t) && factories.Any(f => world.Data.FactoryOffer(f.Spec.SubType!, f.Stats.HardwareLevel).Contains(t)));
    }

    /// <summary>The first factory in global.cst that builds a machine: the one its constructors reach soonest.</summary>
    private static ConstructionOrderEntry? FactoryFor(GameWorld world, ResearchKey key) =>
        world.Data.ConstructionOrder.Entries.FirstOrDefault(e => e.Type == "FACTORY" && e.SubType is { } sub && world.Data.FactoryOffer(sub, e.HardwareLevel).Contains(key));

    /// <summary>The cheapest constructor of the scenario's that reaches the entry of global.cst at <paramref name="reach"/>.</summary>
    private ResearchKey? BuilderFor(GameWorld world, int reach)
    {
        var order = world.Data.ConstructionOrder;
        var state = world.Races[Race];
        return world.Data.ResearchTree.Items
            .Where(i => i.Key.Type == "CONSTRUCTOR" && state.Available.Contains(i.Key)
                && world.Data.Parm.Machine(i.Key.TypeName).Level(i.Key.HardwareLevel).MostAdvancedConstruction is { } most && order.IndexOf(most) >= reach)
            .MinBy(i => ResearchTree.FactoryPrice(i, world.Data.Parm))?.Key;
    }
}
