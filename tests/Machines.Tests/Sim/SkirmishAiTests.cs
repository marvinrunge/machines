using System.Numerics;
using System.Text.Json.Nodes;
using Machines.Import.Model;
using Machines.Net;
using Machines.Sim;
using Machines.Sim.Ai;
using Machines.Sim.World;

namespace Machines.Tests.Sim;

/// <summary>
/// The computers' skirmish rules (<see cref="MatchOptions.SkirmishAi"/>): a machine joins the squad that lacks its kind,
/// a geo locator drives to the nearest deposit not yet found, a computer without a mine saves for one, and a hard one
/// builds the best of a machine it has researched; and their economy (<see cref="MatchOptions.SkirmishEconomy"/>): carriers
/// by need, smelters, mines first, locators round the pod, a hold that lets go, research by need; and their late game
/// (<see cref="MatchOptions.SkirmishLateGame"/>): squads built again, waves, better fighters on every level, the factories
/// the squads need; and the hard ones' war (<see cref="MatchOptions.SkirmishWar"/>): one army, more factories, a base
/// defended. Campaign missions and recordings from before keep the AI as it was.
/// </summary>
public class SkirmishAiTests
{
    private static readonly Lazy<GameData> DataLoader = new(() => GameData.Load(RepoPaths.OriginalDataFolder()));

    private static GameData Data => DataLoader.Value;

    private static GameWorld NewMatch(string scenario, bool tuned, AiLevel level = AiLevel.Normal, bool original = false, bool economy = true, bool lateGame = true, bool war = false, bool renewal = true) =>
        MatchSetup.Create(Data, scenario, scenario,
            new Dictionary<Race, Controller> { [Race.Red] = Controller.Player, [Race.Blue] = Controller.Ai }, seed: 7,
            new MatchOptions { SkirmishAi = tuned, AiLevel = level, OriginalAi = original, SkirmishEconomy = economy, SkirmishLateGame = lateGame, SkirmishWar = war, SkirmishRenewal = renewal });

    private static bool IsFighter(Machine machine) => machine.Spec.Type is "AGGRESSOR" or "ADMINISTRATOR";

    /// <summary>Blue's fighters built from now on, by the level each was built at, as <paramref name="run"/> plays.</summary>
    private static List<ResearchKey> BlueBuilt(GameWorld world, Action<Action> run)
    {
        var built = new List<ResearchKey>();
        run(() =>
        {
            foreach (var e in world.Events.Where(e => e.Kind == GameEventKind.MachineBuilt))
            {
                if (world.Find<Machine>(e.Actor) is { Race: Race.Blue } machine && IsFighter(machine))
                    built.Add(new ResearchKey(machine.Spec.Type, machine.Spec.SubType, machine.Stats.HardwareLevel, machine.WeaponCombo));
            }
        });
        return built;
    }

    /// <summary>Runs on with the race's bank held at <paramref name="bmu"/> each tick.</summary>
    private static void RunWith(GameWorld world, Race race, float bmu, float seconds, Action? each = null)
    {
        for (var i = 0; i < seconds * GameWorld.TicksPerSecond; i++)
        {
            world.Races[race].Bmu = bmu;
            world.Step();
            each?.Invoke();
        }
    }

    /// <summary>A finished level-1 mine of the race beside a deposit of m_desert, digging it.</summary>
    private static Construction MineOn(GameWorld world, Race race, int site)
    {
        var mine = world.AddConstruction(race, world.Sites[site].Position + new Vector2(12, 0), "MINE", null, 1, 0, complete: true);
        Assert.Equal(site, mine.MineralSite);
        return mine;
    }

    private static Construction PodOf(GameWorld world, Race race) => world.Constructions.First(c => c.Race == race && c.IsType("POD"));

    private static void Run(GameWorld world, float seconds, Func<bool>? until = null)
    {
        for (var i = 0; i < seconds * GameWorld.TicksPerSecond; i++)
        {
            world.Step();
            if (until?.Invoke() == true)
                return;
        }
    }

    [Fact]
    public void A_new_skirmish_plays_the_skirmish_rules_and_a_campaign_mission_does_not()
    {
        Assert.True(new MatchOptions().TunedAi);
        Assert.False(new MatchOptions { Victory = VictoryCondition.Scripted }.TunedAi);
        Assert.False(new MatchOptions { SkirmishAi = false }.TunedAi);
        Assert.True(new MatchOptions().LateGameAi);
        Assert.False(new MatchOptions { Victory = VictoryCondition.Scripted }.LateGameAi);
        Assert.False(new MatchOptions { SkirmishEconomy = false }.LateGameAi);
        Assert.False(new MatchOptions { SkirmishLateGame = false }.LateGameAi);
    }

    [Theory]
    [InlineData(true)]
    [InlineData(false)]
    public void Machines_join_the_squads_that_ordered_them(bool tuned)
    {
        // m_desert's blue script has squads of several kinds (1 Grunt 1, 2 Grunt 2 and an Assassin 2, say): before, the
        // other members filled a machine's place, so it never joined and its squad ordered it again and again.
        var world = NewMatch("m_desert", tuned);
        world.Races[Race.Blue].Bmu = 5000;
        Run(world, 1200);

        var idle = world.Machines.Count(m => m.Race == Race.Blue && !m.IsDead && m.Squad is null && m.Spec.Type is "AGGRESSOR");
        if (tuned)
            Assert.True(idle <= 2, $"{idle} of Blue's fighters in no squad");
        else
            Assert.True(idle > 5, $"only {idle} of Blue's fighters in no squad: the old rule no longer shows");
    }

    [Fact]
    public void A_geo_locator_drives_to_the_nearest_deposit_it_has_not_found()
    {
        var world = NewMatch("m_moon", tuned: true);
        Machine? locator = null;
        Run(world, 120, () => (locator = world.Machines.FirstOrDefault(m => m.Race == Race.Blue && m.Spec.Type == "GEO_LOCATOR" && m.Order is LocateOrder)) is not null);
        Assert.NotNull(locator);

        var target = ((LocateOrder)locator.Order).Target;
        var nearest = world.Sites.Where(s => !s.DiscoveredBy.Contains(Race.Blue) && s.Ore > 0)
            .MinBy(s => Vector2.DistanceSquared(s.Position, locator.Position))!;
        Assert.Equal(nearest.Position, target);

        // And it finds it: the race has a deposit within the first minutes, as the original's AI did.
        Run(world, 300, () => world.Sites.Any(s => s.DiscoveredBy.Contains(Race.Blue)));
        Assert.Contains(world.Sites, s => s.DiscoveredBy.Contains(Race.Blue));
    }

    [Fact]
    public void A_computer_without_a_mine_builds_no_fighters_until_it_has_saved_for_one()
    {
        var world = NewMatch("m_desert", tuned: true);
        Run(world, 1);
        world.Races[Race.Blue].Bmu = 50;
        Run(world, 3);

        Assert.True(world.Races[Race.Blue].Hold);
        var queued = world.Constructions.Where(c => c.Race == Race.Blue && c.IsType("FACTORY")).SelectMany(f => f.ProductionQueue.Skip(1)).ToList();
        Assert.All(queued, k => Assert.Contains(k.Type, (string[])["GEO_LOCATOR", "CONSTRUCTOR", "RESOURCE_CARRIER"]));

        // A player's race never holds, whatever its bank.
        world.Races[Race.Red].Bmu = 0;
        Run(world, 2);
        Assert.False(world.Races[Race.Red].Hold);
    }

    [Fact]
    public void A_computer_building_its_mine_builds_no_constructor_while_it_has_one()
    {
        // m_contrl's blue, seed 6 on hard, once stood six minutes at an empty bank with its mine half built while its
        // factory built a constructor with the trickle the mine waited for.
        var world = NewMatch("m_desert", tuned: true);
        Run(world, 1);
        var blue = world.Races[Race.Blue];
        var pod = world.Constructions.First(c => c.Race == Race.Blue && c.IsType("POD"));
        world.AddConstruction(Race.Blue, pod.Position + new Vector2(40, 40), "MINE", null, 1, 0, complete: false);
        Assert.Contains(world.Machines, m => m.Race == Race.Blue && m.Spec.Type == "CONSTRUCTOR");
        var factory = world.Constructions.First(c => c.Race == Race.Blue && c.Complete && c.IsType("FACTORY") && c.Spec.SubType == "CIVILIAN");
        var constructor = Data.FactoryOffer("CIVILIAN", factory.Stats.HardwareLevel).First(k => k.Type == "CONSTRUCTOR");
        blue.Researched.Add(constructor);
        blue.Bmu = 50;
        Run(world, 2);
        Assert.True(blue.Hold && blue.HoldEarners);

        var spent = factory.ProductionSpent;
        var had = factory.ProductionQueue.Count(k => k.Type == "CONSTRUCTOR");
        world.Issue(new BuildMachineCommand(Race.Blue, factory.Id, constructor));
        Run(world, 3);
        Assert.Equal(spent, factory.ProductionSpent);
        Assert.Equal(had, factory.ProductionQueue.Count(k => k.Type == "CONSTRUCTOR"));
    }

    /// <summary>The dearest fighter a level-1 military factory builds, so that none is finished within a test.</summary>
    private static ResearchKey DearFighter() => Data.FactoryOffer("MILITARY", 1).Where(k => k.Type == "AGGRESSOR")
        .MaxBy(k => ResearchTree.FactoryPrice(Data.ResearchTree.Get(k), Data.Parm))!;

    /// <summary>A new level-1 military factory of the race beside its pod, building <paramref name="key"/>.</summary>
    private static Construction FactoryBuilding(GameWorld world, Race race, ResearchKey key)
    {
        var pod = world.Constructions.First(c => c.Race == race && c.IsType("POD"));
        var factory = world.AddConstruction(race, pod.Position + new Vector2(60, 60), "FACTORY", "MILITARY", 1, 0, complete: true);
        world.Races[race].Researched.Add(key);
        world.Issue(new BuildMachineCommand(race, factory.Id, key));
        return factory;
    }

    [Theory]
    [InlineData(true)]
    [InlineData(false)]
    public void An_original_ai_factory_builds_on_an_empty_bank_and_a_remake_ais_or_a_players_does_not(bool original)
    {
        // Without the skirmish rules nobody saves for a mine: the factory's rule alone (MachLogFactory::update).
        var world = NewMatch("m_desert", tuned: false, original: original);
        var fighter = DearFighter();
        var blue = FactoryBuilding(world, Race.Blue, fighter);
        var red = FactoryBuilding(world, Race.Red, fighter);
        world.Step();
        var (blueBefore, redBefore) = (blue.ProductionSpent, red.ProductionSpent);

        // 30 s with both banks empty: only the pod's trickle (6 BMUs a minute, 3 in the time) comes in.
        for (var i = 0; i < 30 * GameWorld.TicksPerSecond; i++)
        {
            world.Races[Race.Blue].Bmu = world.Races[Race.Red].Bmu = 0;
            world.Step();
        }

        Assert.Equal(fighter, blue.ProductionQueue[0]);
        var blueBuilt = blue.ProductionSpent - blueBefore;
        if (original)
            Assert.InRange(blueBuilt, 30 * MatchOptions.FreeBuildRate - 0.5f, 30 * MatchOptions.FreeBuildRate + 0.5f);
        else
            Assert.InRange(blueBuilt, 0, 3.5f);
        Assert.InRange(red.ProductionSpent - redBefore, 0, 3.5f);
    }

    [Theory]
    [InlineData(true)]
    [InlineData(false)]
    public void An_original_ai_saving_for_a_mine_leaves_its_bank_alone_and_builds_its_fighters_on_for_nothing(bool original)
    {
        var world = NewMatch("m_desert", tuned: true, original: original);
        Run(world, 1);
        var state = world.Races[Race.Blue];
        state.Bmu = 150;
        Run(world, 2);
        Assert.True(state.Hold);

        var fighter = DearFighter();
        var factory = FactoryBuilding(world, Race.Blue, fighter);
        for (var i = 0; i < 30 * GameWorld.TicksPerSecond; i++)
        {
            state.Bmu = 150;
            world.Step();
        }

        if (original)
        {
            // It keeps the fighter and builds it at the free rate, not at its 75 BMUs a minute from the bank.
            Assert.Equal(fighter, factory.ProductionQueue[0]);
            Assert.InRange(factory.ProductionSpent, 30 * MatchOptions.FreeBuildRate - 1, 30 * MatchOptions.FreeBuildRate + 1);
        }
        else
        {
            // The remake's takes it off and builds nothing while it saves.
            Assert.DoesNotContain(fighter, factory.ProductionQueue);
            Assert.Equal(0, factory.ProductionSpent);
        }
    }

    [Fact]
    public void A_stand_in_for_a_player_who_left_leaves_their_queues_as_they_were()
    {
        var world = NewMatch("m_desert", tuned: true);
        Run(world, 1);
        var red = world.Races[Race.Red];
        var factory = world.Constructions.First(c => c.Race == Race.Red && c.Complete && c.IsType("FACTORY"));
        var grunt = Data.FactoryOffer(factory.Spec.SubType!, factory.Stats.HardwareLevel).First(k => !Machines.Sim.Ai.AiController.Earns(k));
        red.Researched.Add(grunt);
        world.Issue(new BuildMachineCommand(Race.Red, factory.Id, grunt));
        world.Issue(new BuildMachineCommand(Race.Red, factory.Id, grunt));
        Run(world, 1);
        red.Bmu = 0;

        world.HandOverToAi(Race.Red);
        Run(world, 5);

        Assert.Contains(world.AiControllers, ai => ai.Race == Race.Red && ai.StandsIn);
        Assert.False(red.Hold);
        Assert.Equal(2, factory.ProductionQueue.Count(k => k == grunt));
    }

    [Fact]
    public void Computers_take_different_rivals_and_a_campaign_keeps_the_nearest()
    {
        var everyone = new Dictionary<Race, Controller> { [Race.Red] = Controller.Ai, [Race.Blue] = Controller.Ai, [Race.Green] = Controller.Ai, [Race.Yellow] = Controller.Ai };
        var world = MatchSetup.Create(Data, "m_desert", "m_desert", everyone, seed: 7, new MatchOptions { AiLevel = AiLevel.Hard });
        Run(world, 2);
        var rivals = world.AiControllers.Select(ai => ai.Rival).ToList();
        Assert.All(rivals, r => Assert.NotNull(r));
        Assert.Equal(rivals.Count, rivals.Distinct().Count());
        Assert.All(world.AiControllers, ai => Assert.NotEqual(ai.Race, ai.Rival));

        var old = MatchSetup.Create(Data, "m_desert", "m_desert", everyone, seed: 7, new MatchOptions { AiLevel = AiLevel.Hard, SkirmishAi = false });
        Run(old, 2);
        Assert.All(old.AiControllers, ai => Assert.Null(ai.Rival));
    }

    [Theory]
    [InlineData(AiLevel.Hard, true, 3)]
    [InlineData(AiLevel.Normal, true, 2)]
    [InlineData(AiLevel.Easy, true, 1)]
    [InlineData(AiLevel.Hard, false, 3)]
    [InlineData(AiLevel.Normal, false, 1)]
    public void A_computer_builds_better_fighters_than_its_script_asks_for_by_its_level(AiLevel level, bool lateGame, int least)
    {
        // Blue knows every Grunt its level-1 military factory builds (up to level 3); its script's first squads ask for
        // Grunt 1s. A hard computer builds the best; with the late game a normal one a level short of it and an easy one
        // two, where before only a hard one built better than its script.
        var world = NewMatch("m_desert", tuned: true, level, lateGame: lateGame);
        var blue = world.Races[Race.Blue];
        foreach (var key in Data.FactoryOffer("MILITARY", 1).Where(k => k.SubType == "GRUNT"))
            blue.Researched.Add(key);
        blue.Bmu = 5000;
        var grunts = BlueBuilt(world, each => Run(world, 400, () => { each(); return false; })).Where(k => k.SubType == "GRUNT").ToList();

        Assert.NotEmpty(grunts);
        Assert.Equal(least, grunts.Min(k => k.HardwareLevel));
    }

    /// <summary>
    /// Plays m_desert with blue's bank held at 3000 for <paramref name="minutes"/>, its fighters falling as soon as they set
    /// out, and tells each second which of them set out then.
    /// </summary>
    private static GameWorld PlayLosing(AiLevel level, bool lateGame, int minutes, Action<GameWorld, List<Machine>>? setOut = null)
    {
        var world = NewMatch("m_desert", tuned: true, level, lateGame: lateGame);
        for (var second = 0; second < minutes * 60; second++)
        {
            RunWith(world, Race.Blue, 3000, 1);
            var attacking = world.Machines.Where(m => m.Race == Race.Blue && !m.IsDead && IsFighter(m) && m.Order is AttackMoveOrder or AttackOrder).ToList();
            setOut?.Invoke(world, attacking);
            foreach (var fighter in attacking)
                world.Damage(fighter, 1_000_000, Race.Red);
        }
        return world;
    }

    [Theory]
    [InlineData(true)]
    [InlineData(false)]
    public void A_squad_whose_do_is_spent_is_built_again_after_a_pause(bool lateGame)
    {
        // m_desert's blue has five squads with DO 1 that set out within ten minutes. The DO was spent at the squad's first
        // look once it had gathered, so it was never built again, whatever it lost.
        var squads = new HashSet<int>();
        var joined = new HashSet<int>();
        var world = PlayLosing(AiLevel.Hard, lateGame, 30, (world, _) =>
        {
            if (squads.Count == 0)
            {
                foreach (var squad in world.AiControllers.First(a => a.Race == Race.Blue).Script.Squads)
                {
                    if (squad.Operations.OfType<AttackOperation>().FirstOrDefault() is { DoCount: 1, DelayMinutes: <= 10 })
                        squads.Add(squad.Number);
                }
            }
            foreach (var machine in world.Machines.Where(m => m.Race == Race.Blue && m.Squad is { } number && squads.Contains(number)))
                joined.Add(machine.Id);
        });
        var places = world.AiControllers.First(a => a.Race == Race.Blue).Script.Squads.Where(s => squads.Contains(s.Number)).Sum(s => s.Members.Sum(o => o.Count));

        Assert.NotEmpty(squads);
        if (lateGame)
            Assert.True(joined.Count >= 2 * places, $"{joined.Count} machines served {squads.Count} squads of {places} places");
        else
            Assert.True(joined.Count <= places + 2, $"{joined.Count} machines served {squads.Count} squads of {places} places: the old rule no longer shows");
    }

    [Theory]
    [InlineData(true)]
    [InlineData(false)]
    public void Squads_that_are_ready_set_out_together(bool lateGame)
    {
        // Each of the scripts' squads set out alone once gathered, three or four machines at a time. With the late game
        // the ready ones wait for each other, two minutes at most.
        var waves = new List<(float At, int Size)>();
        var seen = new HashSet<int>();
        PlayLosing(AiLevel.Normal, lateGame, 25, (world, attacking) =>
        {
            foreach (var fighter in attacking.Where(f => seen.Add(f.Id)))
            {
                if (waves.Count > 0 && world.Time - waves[^1].At < 10)
                    waves[^1] = (waves[^1].At, waves[^1].Size + 1);
                else
                    waves.Add((world.Time, 1));
            }
        });
        var sizes = waves.Where(w => w.At >= 10 * 60).Select(w => w.Size).Order().ToList();

        Assert.NotEmpty(sizes);
        var median = sizes[sizes.Count / 2];
        if (lateGame)
            Assert.True(median >= AiController.WaveSize(AiLevel.Normal, 0), $"waves of {string.Join(", ", sizes)}");
        else
            Assert.True(median <= 5, $"waves of {string.Join(", ", sizes)}: the old rule no longer shows");
    }

    [Theory]
    [InlineData(true)]
    [InlineData(false)]
    public void A_computer_puts_up_the_factory_its_squads_machines_need(bool lateGame)
    {
        // m_desert's blue wants level-3 and level-4 knights, which only a level-3 military factory builds; here its
        // scenario plans none, as m_moon's green and yellow have none.
        var world = NewMatch("m_desert", tuned: true, lateGame: lateGame);
        world.BuildingPlans[Race.Blue].RemoveAll(p => p.Type == "FACTORY" && p.SubType == "MILITARY" && p.HardwareLevel >= 3);
        var blue = world.Races[Race.Blue];
        for (var item = Data.ResearchTree.Find(new ResearchKey("AGGRESSOR", "KNIGHT", 3, "LR_PLASMA_CANNON1_X2")); item is not null; item = item.Parent is { } parent ? Data.ResearchTree.Find(parent) : null)
            blue.Researched.Add(item.Key);
        world.AddMachine(Race.Blue, PodOf(world, Race.Blue).Position + new Vector2(0, 60), "CONSTRUCTOR", "BUILDER", 3, null);
        RunWith(world, Race.Blue, 2000, 600);

        var factory = world.Constructions.Any(c => c.Race == Race.Blue && c.IsType("FACTORY", "MILITARY") && c.Stats.HardwareLevel == 3);
        Assert.Equal(lateGame, factory);
    }

    [Theory]
    [InlineData(true)]
    [InlineData(false)]
    public void A_computer_starting_with_its_pod_alone_puts_its_first_factory_where_its_scenario_planned_it(bool lateGame)
    {
        // m_dales's blue starts with its pod; the late game put the civilian factory its carriers wanted by the pod, where
        // the scenario's lab was to stand, and blue had no lab all game.
        var world = NewMatch("m_dales", tuned: true, lateGame: lateGame);
        var plans = world.BuildingPlans[Race.Blue];
        var factory = plans.First(p => p.Type == "FACTORY" && p.SubType == "CIVILIAN");
        var lab = plans.First(p => p.Type == "HARDWARE_LAB" && p.SubType == "CIVILIAN");
        Run(world, 240);

        Assert.Contains(world.Constructions, c => c.Race == Race.Blue && c.IsType("FACTORY", "CIVILIAN")
            && Vector2.Distance(c.Position, new Vector2(factory.Position.X, factory.Position.Y)) < 1);
        Assert.Contains(world.Constructions, c => c.Race == Race.Blue && c.IsType("HARDWARE_LAB", "CIVILIAN")
            && Vector2.Distance(c.Position, new Vector2(lab.Position.X, lab.Position.Y)) < 1);
    }

    [Theory]
    [InlineData(true)]
    [InlineData(false)]
    public void A_computer_whose_money_lies_idle_puts_up_a_better_lab_and_fills_its_stations(bool lateGame)
    {
        // m_desert's blue plans its labs of level 3, four stations each, after a dozen turrets; its script asks for a
        // technician or two. Two mines dig and its bank stays full.
        var world = NewMatch("m_desert", tuned: true, lateGame: lateGame);
        Run(world, 1);
        MineOn(world, Race.Blue, 7);
        MineOn(world, Race.Blue, 12);
        world.AddMachine(Race.Blue, PodOf(world, Race.Blue).Position + new Vector2(0, 60), "CONSTRUCTOR", "BUILDER", 3, null);
        for (var i = 0; i < 600 * GameWorld.TicksPerSecond; i++)
        {
            world.Races[Race.Blue].Bmu = world.BmuCapacity(Race.Blue);
            world.Step();
        }

        var labs = world.Constructions.Where(c => c.Race == Race.Blue && c.Complete && c.IsType("HARDWARE_LAB") && c.Stats.HardwareLevel == 3).ToList();
        var staffed = labs.Sum(l => l.Technicians.Count);
        if (lateGame)
        {
            Assert.NotEmpty(labs);
            Assert.True(staffed > labs.Count, $"{staffed} technicians in {labs.Count} labs of level 3");
        }
        else
            Assert.True(staffed <= labs.Count, $"{staffed} technicians in {labs.Count} labs of level 3");
    }

    [Theory]
    [InlineData(true)]
    [InlineData(false)]
    public void A_squad_told_to_use_nukes_has_a_silo_before_it_sets_out(bool lateGame)
    {
        // m_desert's blue has a squad told to use the ion cannon and nukes, setting out at 36 minutes on hard; its silos
        // come last in its plans. Here it has the constructor for one and money enough.
        var world = NewMatch("m_desert", tuned: true, AiLevel.Hard, lateGame: lateGame);
        world.AddMachine(Race.Blue, PodOf(world, Race.Blue).Position + new Vector2(0, 60), "CONSTRUCTOR", "BEHEMOTH", 5, null);
        var from = 60 * 60 * MatchOptions.AiDelay(AiLevel.Hard) - AiController.StrikeLead;
        RunWith(world, Race.Blue, 3000, from - 30);
        Assert.DoesNotContain(world.Constructions, c => c.Race == Race.Blue && c.IsType("MISSILE_EMPLACEMENT", "ICBM"));
        RunWith(world, Race.Blue, 3000, 300);

        Assert.Equal(lateGame, world.Constructions.Any(c => c.Race == Race.Blue && c.IsType("MISSILE_EMPLACEMENT", "ICBM")));
    }

    [Theory]
    [InlineData(true)]
    [InlineData(false)]
    public void A_carrier_whose_mine_ran_dry_goes_to_one_that_digs_where_it_stood_for_good_before(bool economy)
    {
        // m_desert's deposits 8 and 7 lie by blue's pod; m_contrl's red stood fifty minutes by its dry mine.
        var world = NewMatch("m_desert", tuned: true, economy: economy);
        Run(world, 1);
        var dry = MineOn(world, Race.Blue, 8);
        var digging = MineOn(world, Race.Blue, 7);
        world.Sites[8].Ore = 0;
        var carrier = world.AddMachine(Race.Blue, PodOf(world, Race.Blue).Position + new Vector2(0, 60), "RESOURCE_CARRIER", null, 1, null);
        world.Issue(new TransportCommand(Race.Blue, [carrier.Id], dry.Id, 0));
        Run(world, 20);

        var order = Assert.IsType<TransportOrder>(carrier.Order);
        Assert.Equal(economy ? digging.Id : dry.Id, order.Mine);
    }

    [Theory]
    [InlineData(true)]
    [InlineData(false)]
    public void A_computer_builds_as_many_carriers_as_its_mines_need_not_just_the_scripts_few(bool economy)
    {
        // A mine by the pod (deposit 7, 150 m) and one far off (deposit 12, nearly 500 m): a level-1 carrier brings a third
        // of what the far one digs. Blue's script asks for four level-1 carriers; the levels after them it has not researched.
        var world = NewMatch("m_desert", tuned: true, economy: economy);
        Run(world, 1);
        MineOn(world, Race.Blue, 7);
        MineOn(world, Race.Blue, 12);
        var pod = PodOf(world, Race.Blue);
        world.AddConstruction(Race.Blue, pod.Position + new Vector2(-80, 80), "FACTORY", "CIVILIAN", 1, 0, complete: true);
        RunWith(world, Race.Blue, 400, 300);

        var carriers = world.Machines.Count(m => m.Race == Race.Blue && !m.IsDead && m.Spec.Type == "RESOURCE_CARRIER")
            + world.Constructions.Where(c => c.Race == Race.Blue && c.IsType("FACTORY")).Sum(f => f.ProductionQueue.Count(k => k.Type == "RESOURCE_CARRIER"));
        if (economy)
            Assert.True(carriers >= 6, $"only {carriers} carriers for a mine near and one far");
        else
            Assert.True(carriers <= 4, $"{carriers} carriers: the script's four no longer bound the old AI");
    }

    [Theory]
    [InlineData(true)]
    [InlineData(false)]
    public void A_mine_far_from_every_store_gets_a_smelter_beside_it(bool economy)
    {
        // Deposit 12 lies nearly 500 m from blue's pod; the scenario plans blue's smelters by the base, the nearer 236 m from
        // the mine. A builder can put one up.
        var world = NewMatch("m_desert", tuned: true, economy: economy);
        Run(world, 1);
        var far = MineOn(world, Race.Blue, 12);
        world.AddMachine(Race.Blue, PodOf(world, Race.Blue).Position + new Vector2(0, 60), "CONSTRUCTOR", "BUILDER", 3, null);
        RunWith(world, Race.Blue, 400, 240);

        var planned = world.BuildingPlans[Race.Blue].Where(p => p.Type == "SMELTER").Select(p => new Vector2(p.Position.X, p.Position.Y)).ToList();
        var beside = world.Constructions.Any(c => c.Race == Race.Blue && c.Spec.Type == "SMELTER" && Vector2.Distance(c.Position, far.Position) < 200
            && planned.All(p => Vector2.Distance(p, c.Position) > 1));
        Assert.Equal(economy, beside);
    }

    [Theory]
    [InlineData(true)]
    [InlineData(false)]
    public void A_locator_searches_round_its_pod_and_leaves_deposits_nearer_another_pod_alone(bool economy)
    {
        // m_contrl: red's deposits lie between the pods; blue's locator once went for them and red built on blue's.
        var world = NewMatch("m_contrl", tuned: true, economy: economy);
        var pods = world.Constructions.Where(c => c.IsType("POD")).ToList();
        var home = pods.First(p => p.Race == Race.Blue).Position;
        var targets = new HashSet<Vector2>();
        Run(world, 600, () =>
        {
            foreach (var locator in world.Machines.Where(m => m.Race == Race.Blue && m.Order is LocateOrder))
                targets.Add(((LocateOrder)locator.Order).Target);
            return false;
        });

        Assert.NotEmpty(targets);
        var foreign = targets.Where(t => pods.Any(p => p.Race != Race.Blue && Vector2.DistanceSquared(t, p.Position) < Vector2.DistanceSquared(t, home))).ToList();
        if (economy)
            Assert.Empty(foreign);
        else
            Assert.NotEmpty(foreign);
    }

    [Theory]
    [InlineData(true)]
    [InlineData(false)]
    public void Saving_for_a_mine_that_goes_no_further_lets_go_after_a_minute_and_a_half(bool economy)
    {
        // A mine begun and never paid for held blue's factories for the rest of the game.
        var world = NewMatch("m_desert", tuned: true, economy: economy);
        Run(world, 1);
        world.AddConstruction(Race.Blue, PodOf(world, Race.Blue).Position + new Vector2(40, 40), "MINE", null, 1, 0, complete: false);
        var blue = world.Races[Race.Blue];
        RunWith(world, Race.Blue, 0, 10);
        Assert.True(blue.Hold);

        RunWith(world, Race.Blue, 0, 90);
        Assert.Equal(!economy, blue.Hold);
    }

    [Theory]
    [InlineData(true)]
    [InlineData(false)]
    public void A_lab_is_given_two_items_at_a_time_where_it_was_given_all_at_once(bool economy)
    {
        // Blue knows every machine its level-1 military factory builds, so much is open to research after them.
        var world = NewMatch("m_desert", tuned: true, economy: economy);
        Run(world, 1);
        foreach (var key in Data.FactoryOffer("MILITARY", 1))
            world.Races[Race.Blue].Researched.Add(key);
        var pod = PodOf(world, Race.Blue);
        var lab = world.AddConstruction(Race.Blue, pod.Position + new Vector2(-80, -60), "HARDWARE_LAB", "MILITARY", 1, 0, complete: true);
        world.AddMachine(Race.Blue, pod.Position + new Vector2(0, 60), "TECHNICIAN", "LAB_TECH", 2, null);
        var most = 0;
        RunWith(world, Race.Blue, 1000, 60, () => most = Math.Max(most, lab.ResearchQueue.Count));

        Assert.True(most > 0, "the lab was given nothing");
        if (economy)
            Assert.True(most <= 2, $"the lab had {most} items before it");
        else
            Assert.True(most > 2, $"the lab had only {most} items before it: the old rule no longer shows");
    }

    [Theory]
    [InlineData(true)]
    [InlineData(false)]
    public void A_computer_starting_richer_than_its_bank_builds_a_mine_before_the_scenarios_factories(bool economy)
    {
        // m_contrl's blue starts with 800 BMUs in a bank of 500: it built four factories and was broke before its first mine.
        var world = NewMatch("m_contrl", tuned: true, economy: economy);
        Run(world, 330);

        var mine = world.Constructions.Any(c => c.Race == Race.Blue && c.Complete && c.IsType("MINE"));
        Assert.Equal(economy, mine);
    }

    [Fact]
    public void A_recording_from_before_the_economy_plays_back_with_the_ai_as_it_was()
    {
        // G13, played with the computers' skirmish rules but not their economy; its file as one from before reads, without the field.
        var golden = GoldenCase.SkirmishAiFourWay;
        var match = new GoldenMatch(golden, Data);
        var sum = match.PlayTo(golden.Ticks[1])[^1];
        var path = Path.Combine(Path.GetTempPath(), $"skirmish-economy-{Guid.NewGuid():N}{Replay.Extension}");
        try
        {
            match.Recording.Save(path);
            var json = JsonNode.Parse(File.ReadAllText(path))!.AsObject();
            Assert.True(json["Match"]!["Options"]!.AsObject().Remove(nameof(MatchOptions.SkirmishEconomy)));
            File.WriteAllText(path, json.ToJsonString());
            var old = Replay.Load(path);
            Assert.False(old.Match.Options.SkirmishEconomy);
            Assert.True(old.Match.Options.SkirmishAi);

            var playback = old.Playback(Replay.BuildWorld(Data, old.Match));
            while (playback.World.Tick < golden.Ticks[1])
                Assert.True(playback.TryStep(), $"the playback stuck at tick {playback.World.Tick}");
            Assert.Equal(sum, playback.World.Checksum());
        }
        finally
        {
            File.Delete(path);
        }
    }

    [Fact]
    public void A_recording_from_before_the_late_game_plays_back_with_the_ai_as_it_was()
    {
        // G14, played with the computers' economy but not their late game; its file as one from before reads, without the field.
        var golden = GoldenCase.SkirmishEconomyFourWay;
        var match = new GoldenMatch(golden, Data);
        var sum = match.PlayTo(golden.Ticks[1])[^1];
        var path = Path.Combine(Path.GetTempPath(), $"skirmish-late-game-{Guid.NewGuid():N}{Replay.Extension}");
        try
        {
            match.Recording.Save(path);
            var json = JsonNode.Parse(File.ReadAllText(path))!.AsObject();
            Assert.True(json["Match"]!["Options"]!.AsObject().Remove(nameof(MatchOptions.SkirmishLateGame)));
            File.WriteAllText(path, json.ToJsonString());
            var old = Replay.Load(path);
            Assert.False(old.Match.Options.SkirmishLateGame);
            Assert.True(old.Match.Options.SkirmishEconomy);

            var playback = old.Playback(Replay.BuildWorld(Data, old.Match));
            while (playback.World.Tick < golden.Ticks[1])
                Assert.True(playback.TryStep(), $"the playback stuck at tick {playback.World.Tick}");
            Assert.Equal(sum, playback.World.Checksum());
        }
        finally
        {
            File.Delete(path);
        }
    }

    [Fact]
    public void A_recording_from_before_the_skirmish_rules_plays_back_with_the_ai_as_it_was()
    {
        // G2, played with the computers as they were; its file as one from before reads, without the field.
        var golden = GoldenCase.FourWay;
        var match = new GoldenMatch(golden, Data);
        var sum = match.PlayTo(golden.Ticks[^1])[0];
        var path = Path.Combine(Path.GetTempPath(), $"skirmish-ai-{Guid.NewGuid():N}{Replay.Extension}");
        try
        {
            match.Recording.Save(path);
            var json = JsonNode.Parse(File.ReadAllText(path))!.AsObject();
            Assert.True(json["Match"]!["Options"]!.AsObject().Remove(nameof(MatchOptions.SkirmishAi)));
            File.WriteAllText(path, json.ToJsonString());
            var old = Replay.Load(path);
            Assert.False(old.Match.Options.SkirmishAi);

            var playback = old.Playback(Replay.BuildWorld(Data, old.Match));
            while (playback.World.Tick < golden.Ticks[^1])
                Assert.True(playback.TryStep(), $"the playback stuck at tick {playback.World.Tick}");
            Assert.Equal(sum, playback.World.Checksum());
        }
        finally
        {
            File.Delete(path);
        }
    }

    // ---- the hard computers' war (MatchOptions.SkirmishWar) -------------------------------------

    [Fact]
    public void Only_a_hard_computer_of_a_skirmish_makes_war()
    {
        Assert.True(new MatchOptions { AiLevel = AiLevel.Hard }.WarAi);
        Assert.False(new MatchOptions { AiLevel = AiLevel.Normal }.WarAi);
        Assert.False(new MatchOptions { AiLevel = AiLevel.Easy }.WarAi);
        Assert.False(new MatchOptions { AiLevel = AiLevel.Hard, SkirmishWar = false }.WarAi);
        Assert.False(new MatchOptions { AiLevel = AiLevel.Hard, SkirmishLateGame = false }.WarAi);
        Assert.False(new MatchOptions { AiLevel = AiLevel.Hard, Victory = VictoryCondition.Scripted }.WarAi);
    }

    [Fact]
    public void A_hard_computer_with_money_has_three_times_the_factories_and_twice_the_fighters_by_the_twelfth_minute()
    {
        // The user's play test: multidog's computer sat on a full bank with one military factory until the twentieth minute.
        (int Factories, int Fighters) Play(bool war)
        {
            var world = MatchSetup.Create(Data, "multidog", "multidog",
                new Dictionary<Race, Controller> { [Race.Blue] = Controller.Player, [Race.Green] = Controller.Ai }, seed: 5,
                new MatchOptions { AiLevel = AiLevel.Hard, OriginalAi = true, Resources = ResourceLevel.High, SkirmishWar = war });
            var built = new HashSet<int>();
            Run(world, 12 * 60, () =>
            {
                built.UnionWith(world.Machines.Where(m => m.Race == Race.Green && IsFighter(m)).Select(m => m.Id));
                return false;
            });
            return (world.Constructions.Count(c => c.Race == Race.Green && c.Complete && c.IsType("FACTORY", "MILITARY")), built.Count);
        }
        var (before, after) = (Play(war: false), Play(war: true));

        Assert.True(after.Factories >= 3, $"{after.Factories} military factories");
        Assert.True(after.Factories > before.Factories && after.Fighters >= before.Fighters * 3 / 2, $"before {before}, now {after}");
    }

    [Fact]
    public void A_hard_computers_army_comes_home_together_when_its_base_is_attacked()
    {
        var world = NewMatch("m_desert", tuned: true, AiLevel.Hard, war: true);
        Run(world, 1);
        var pod = PodOf(world, Race.Blue);
        // Six fighters some way off, and an enemy beside the pod that none of them sees.
        var army = Enumerable.Range(0, 6).Select(i => world.AddMachine(Race.Blue, pod.Position + new Vector2(-190 - 12 * (i % 3), 30 + 14 * (i / 3)), "AGGRESSOR", "GRUNT", 2, "L_BOLTER")).ToList();
        var enemy = world.AddMachine(Race.Red, pod.Position + new Vector2(45, 45), "AGGRESSOR", "GRUNT", 1, "R_BOLTER");
        var start = army.ToDictionary(m => m.Id, m => Vector2.Distance(m.Position, enemy.Position));

        Run(world, 60, () => enemy.IsDead);

        Assert.True(enemy.IsDead || army.Count(m => Vector2.Distance(m.Position, enemy.Position) < start[m.Id] - 60) >= 5, "the army did not come");
    }

    [Theory]
    [InlineData(0, true)]
    [InlineData(8, false)]
    public void A_hard_computers_band_sets_out_only_for_what_it_can_take(int turrets, bool goes)
    {
        var world = NewMatch("m_desert", tuned: true, AiLevel.Hard, war: true);
        Run(world, AiController.WarFrom - 20);
        var (home, target) = (PodOf(world, Race.Blue), PodOf(world, Race.Red));
        // Red has its pod only, with turrets all round it or none.
        foreach (var machine in world.Machines.Where(m => IsFighter(m)).ToList())
            machine.HitPoints = 0;
        for (var i = 0; i < turrets; i++)
        {
            var (sin, cos) = MathF.SinCos(i * MathF.Tau / turrets);
            world.AddConstruction(Race.Red, target.Position + new Vector2(cos, sin) * 70, "MISSILE_EMPLACEMENT", "TURRET", 2, 0, complete: true, weaponCombo: "LR_AUTO_CANNON_X2");
        }
        var army = Enumerable.Range(0, 7).Select(i => world.AddMachine(Race.Blue, home.Position + new Vector2(-40 - 12 * (i % 4), 45 + 14 * (i / 4)), "AGGRESSOR", "GRUNT", 2, "L_BOLTER")).ToList();
        Run(world, 100);

        var away = army.Count(m => !m.IsDead && Vector2.Distance(m.Position, target.Position) < Vector2.Distance(home.Position, target.Position) - 220);
        Assert.Equal(goes, away >= 4);
    }

    // ---- the computers renew what they have (MatchOptions.SkirmishRenewal) ----------------------

    [Theory]
    [InlineData(true)]
    [InlineData(false)]
    public void A_computer_puts_a_second_mine_beside_its_first_where_the_deposit_has_the_ore(bool renewal)
    {
        // Every deposit but the two it digs is dry, so nothing is left to it but a second mine.
        var world = NewMatch("m_desert", tuned: true, renewal: renewal);
        Run(world, 1);
        var first = new[] { MineOn(world, Race.Blue, 7), MineOn(world, Race.Blue, 12) };
        world.AddMachine(Race.Blue, PodOf(world, Race.Blue).Position + new Vector2(0, 60), "CONSTRUCTOR", "DOZER", 1, null);
        foreach (var site in world.Sites.Where(s => s.Id is not (7 or 12)))
            site.Ore = 0;
        List<Construction> Seconds() => world.Constructions.Where(c => c.Race == Race.Blue && c.IsType("MINE") && !first.Contains(c)).ToList();
        for (var second = 0; second < 16 * 60 && !Seconds().Any(c => c.Complete); second++)
        {
            foreach (var site in new[] { 7, 12 })
                world.Sites[site].Ore = 5000;
            foreach (var mine in first)
                mine.HitPoints = mine.MaxHitPoints;
            RunWith(world, Race.Blue, 250, 1);
            Assert.True(world.Time >= 8 * 60 || Seconds().Count == 0, "a second mine in the opening");
        }

        Assert.Equal(renewal, Seconds().Any(c => c.Complete && c.MineralSite is 7 or 12));
        Assert.All(first, mine => Assert.False(mine.IsDead));
    }

    [Theory]
    [InlineData(AiLevel.Normal, true, true)]
    [InlineData(AiLevel.Hard, true, true)]
    [InlineData(AiLevel.Easy, true, false)]
    [InlineData(AiLevel.Normal, false, false)]
    public void A_computer_recycles_a_fighter_far_behind_what_it_builds(AiLevel level, bool renewal, bool recycles)
    {
        // Blue knows every Grunt and has a dozen of level 1 at home, more than a wave, and factories with nothing to do.
        var world = NewMatch("m_desert", tuned: true, level, renewal: renewal);
        Run(world, 1);
        var blue = world.Races[Race.Blue];
        var pod = PodOf(world, Race.Blue);
        foreach (var at in new[] { new Vector2(-80, 80), new Vector2(-80, 0), new Vector2(-80, -80), new Vector2(0, -90) })
            world.AddConstruction(Race.Blue, pod.Position + at, "FACTORY", "MILITARY", 1, 0, complete: true);
        foreach (var key in Data.FactoryOffer("MILITARY", 1).Where(k => k.SubType == "GRUNT"))
            blue.Researched.Add(key);
        var old = Enumerable.Range(0, 12).Select(i => world.AddMachine(Race.Blue, FormationTests.FreePointNear(world, pod.Position + new Vector2(60 + i % 4 * 10, 60 + i / 4 * 10)), "AGGRESSOR", "GRUNT", 1, "R_BOLTER")).ToList();
        foreach (var grunt in old)
            grunt.Squad = 8;
        var recycled = new HashSet<int>();
        RunWith(world, Race.Blue, 400, 240, () => recycled.UnionWith(world.Events.Where(e => e.Kind == GameEventKind.Recycled).Select(e => e.Actor)));

        Assert.Equal(recycles, recycled.Count > 0);
        Assert.True(recycled.Count <= 8, $"{recycled.Count} recycled in four minutes, at most one in thirty seconds");
        Assert.Subset(old.Select(m => m.Id).ToHashSet(), recycled);
    }

    [Fact]
    public void A_recording_from_before_the_war_plays_back_with_the_ai_as_it_was()
    {
        // G15, played with the computers' late game but not the hard ones' war; its file as one from before reads, without the field.
        var golden = GoldenCase.SkirmishLateGameFourWay;
        var match = new GoldenMatch(golden, Data);
        var sum = match.PlayTo(golden.Ticks[1])[^1];
        var path = Path.Combine(Path.GetTempPath(), $"skirmish-war-{Guid.NewGuid():N}{Replay.Extension}");
        try
        {
            match.Recording.Save(path);
            var json = JsonNode.Parse(File.ReadAllText(path))!.AsObject();
            Assert.True(json["Match"]!["Options"]!.AsObject().Remove(nameof(MatchOptions.SkirmishWar)));
            File.WriteAllText(path, json.ToJsonString());
            var old = Replay.Load(path);
            Assert.False(old.Match.Options.SkirmishWar);
            Assert.True(old.Match.Options.SkirmishLateGame);

            var playback = old.Playback(Replay.BuildWorld(Data, old.Match));
            while (playback.World.Tick < golden.Ticks[1])
                Assert.True(playback.TryStep(), $"the playback stuck at tick {playback.World.Tick}");
            Assert.Equal(sum, playback.World.Checksum());
        }
        finally
        {
            File.Delete(path);
        }
    }
}
