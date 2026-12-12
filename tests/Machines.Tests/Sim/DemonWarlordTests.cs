using System.Numerics;
using System.Text.Json.Nodes;
using Machines.Import.Model;
using Machines.Net;
using Machines.Sim;
using Machines.Sim.Combat;
using Machines.Sim.World;

namespace Machines.Tests.Sim;

/// <summary>The Demon Warlord in ordinary matches (MatchOptions.DemonWarlord): researched, built, and used by the computers.</summary>
public class DemonWarlordTests
{
    private static readonly Lazy<GameData> DataLoader = new(() => GameData.Load(RepoPaths.OriginalDataFolder()));

    private static GameData Data => DataLoader.Value;

    private static readonly ResearchKey Judas = new("ADMINISTRATOR", "COMMANDER", 4, "L_MULTI_LAUNCHER5_R_TREACHERY");
    private static readonly ResearchKey Before = new("ADMINISTRATOR", "COMMANDER", 5, "LR_PULSE_CANNON_X2");

    private static readonly Vector2 Field = new(800, 800);

    private static GameWorld NewMatch(MatchOptions? options = null, string scenario = "m_desert", Controller blue = Controller.Player, string? planet = null) =>
        MatchSetup.Create(Data, scenario, planet ?? scenario, new Dictionary<Race, Controller> { [Race.Red] = Controller.Player, [Race.Blue] = blue }, seed: 7, options);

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
    public void He_costs_what_a_judas_costs_and_only_the_third_military_factory_builds_him()
    {
        var tree = Data.ResearchTree;
        var demon = tree.Get(VirusRules.Demon);

        Assert.Equal(ResearchTree.FactoryPrice(tree.Get(Judas), Data.Parm), ResearchTree.FactoryPrice(demon, Data.Parm));
        Assert.Equal((Before, 3, LabType.Military), (demon.Parent, demon.TechLevel, demon.Lab));
        Assert.Equal(["MILITARY 3"], Data.FactoryLists.Where(l => l.Machines.Contains(VirusRules.Demon)).Select(l => $"{l.FactoryType} {l.HardwareLevel}"));
    }

    [Theory]
    [InlineData(TechLevel.Default)]
    [InlineData(TechLevel.Low)]
    [InlineData(TechLevel.Medium)]
    [InlineData(TechLevel.High)]
    public void Every_tech_level_of_a_skirmish_lets_him_be_researched(TechLevel level)
    {
        var world = NewMatch(new MatchOptions { TechLevel = level });

        Assert.All(world.Races.Values, s =>
        {
            Assert.Contains(VirusRules.Demon, s.Available);
            Assert.DoesNotContain(VirusRules.Demon, s.Researched);
        });
    }

    [Fact]
    public void A_map_with_everything_researched_has_him_researched()
    {
        var state = NewMatch(scenario: "deswar", planet: "m_desert").Races[Race.Red];

        Assert.Contains(Judas, state.Researched);
        Assert.Contains(VirusRules.Demon, state.Researched);
    }

    [Fact]
    public void A_campaign_mission_and_a_match_from_before_have_none()
    {
        foreach (var options in new[] { new MatchOptions { Victory = VictoryCondition.Scripted }, new MatchOptions { DemonWarlord = false } })
            Assert.All(NewMatch(options).Races.Values, s => Assert.DoesNotContain(VirusRules.Demon, s.Available));
    }

    [Fact]
    public void A_player_researches_him_after_the_commander_with_a_brainbox_and_builds_him()
    {
        var world = NewMatch();
        var state = world.Races[Race.Red];
        var lab = world.AddConstruction(Race.Red, Field, "HARDWARE_LAB", "MILITARY", 3, 0, complete: true);
        var factory = world.AddConstruction(Race.Red, Field + new Vector2(150, 0), "FACTORY", "MILITARY", 3, 0, complete: true);
        world.AddConstruction(Race.Red, Field - new Vector2(150, 0), "SMELTER", null, 1, 0, complete: true);

        Assert.Equal($"needs {Before} first", world.WhyCannotResearch(Race.Red, VirusRules.Demon, lab));
        state.Researched.Add(Before);
        Assert.Equal("needs a Brainbox", world.WhyCannotResearch(Race.Red, VirusRules.Demon, lab));
        var brain = world.AddMachine(Race.Red, lab.EntranceOutside ?? lab.Position + new Vector2(40, 0), "TECHNICIAN", "BRAIN_BOX", 5, null);
        Assert.Null(world.WhyCannotResearch(Race.Red, VirusRules.Demon, lab));

        world.Issue(new EnterLabCommand(Race.Red, [brain.Id], lab.Id));
        Run(world, 60, () => lab.Technicians.Count > 0);
        world.Issue(new ResearchCommand(Race.Red, lab.Id, VirusRules.Demon));
        Run(world, 1200, () => { state.Bmu = 500; return state.Researched.Contains(VirusRules.Demon); });
        Assert.Contains(VirusRules.Demon, state.Researched);

        world.Issue(new BuildMachineCommand(Race.Red, factory.Id, VirusRules.Demon));
        var paid = 0f;
        Run(world, 900, () =>
        {
            state.Bmu = 500;
            paid = Math.Max(paid, factory.ProductionSpent);
            return world.Machines.Any(m => m.Race == Race.Red && m.WeaponCombo == VirusRules.Demon.WeaponCombo);
        });
        var demon = Assert.Single(world.Machines, m => m.Race == Race.Red && m.WeaponCombo == VirusRules.Demon.WeaponCombo);
        Assert.Contains(demon.Weapons, w => w.Spec.TypeName == VirusRules.Weapon);
        Assert.InRange(paid, 370, 380);
    }

    /// <summary>The first six commanders built, and those on order then, in a match whose blue computer has everything researched, three factories and a full bank.</summary>
    private static (int Demons, int Others) Built(AiLevel level, bool demon)
    {
        var world = NewMatch(new MatchOptions { AiLevel = level, DemonWarlord = demon }, "m_dales", Controller.Ai);
        var state = world.Races[Race.Blue];
        state.Researched.UnionWith(state.Available);
        var pod = world.Constructions.First(c => c.Race == Race.Blue && c.IsType("POD"));
        for (var i = 0; i < 3; i++)
            world.AddConstruction(Race.Blue, pod.Position + new Vector2(90 + 60 * i, 60), "FACTORY", "MILITARY", 3, 0, complete: true);
        var (demons, others) = (0, 0);
        Run(world, 1500, () =>
        {
            state.Bmu = world.BmuCapacity(Race.Blue);
            foreach (var e in world.Events.Where(e => e.Kind == GameEventKind.MachineBuilt))
            {
                if (world.Find<Machine>(e.Actor) is { Race: Race.Blue, Spec.SubType: "COMMANDER" } commander)
                {
                    if (commander.WeaponCombo == VirusRules.Demon.WeaponCombo)
                        demons++;
                    else
                        others++;
                }
            }
            return demons + others >= 6;
        });
        var ordered = world.Constructions.Where(c => c.Race == Race.Blue).SelectMany(c => c.ProductionQueue).Where(k => k.SubType == "COMMANDER").ToList();
        demons += ordered.Count(k => k == VirusRules.Demon);
        others += ordered.Count(k => k != VirusRules.Demon);
        return (demons, others);
    }

    [Theory]
    [InlineData(AiLevel.Normal)]
    [InlineData(AiLevel.Hard)]
    public void A_computer_builds_him_among_its_commanders(AiLevel level)
    {
        var (demons, others) = Built(level, demon: true);

        Assert.True(demons > 0, $"no demon among {others} commanders");
        // One in three, the first of them first.
        Assert.True((demons - 1) * 3 <= demons + others, $"{demons} demons and {others} others");
    }

    [Fact]
    public void An_easy_computer_and_one_without_him_build_the_others_only()
    {
        Assert.Equal(0, Built(AiLevel.Easy, demon: true).Demons);
        var (demons, others) = Built(AiLevel.Hard, demon: false);
        Assert.Equal(0, demons);
        Assert.True(others > 0);
    }

    [Theory]
    [InlineData(Controller.Ai)]
    [InlineData(Controller.Player)]
    public void A_computers_virus_goes_for_the_crowd_and_a_players_for_the_target(Controller controller)
    {
        var world = NewMatch(new MatchOptions { AiLevel = AiLevel.Normal }, blue: controller);
        Machine Victim(Vector2 at) => world.AddMachine(Race.Red, at, "AGGRESSOR", "KNIGHT", 4, null);
        var alone = Victim(Field);
        var crowd = Enumerable.Range(0, 4).Select(i => Victim(Field + new Vector2(22 + i % 2 * 10, 9 + i / 2 * 10))).ToList();
        var demon = world.AddMachine(Race.Blue, Field - new Vector2(50, 0), "ADMINISTRATOR", "COMMANDER", 5, "L_PULSE_CANNON_R_VIRUS");
        demon.Weapons.RemoveAll(w => w.Spec.TypeName != VirusRules.Weapon);
        var stands = world.Machines.Where(m => m.Race == Race.Red).ToDictionary(m => m, m => m.Position);

        int? first = null;
        Run(world, 25, () =>
        {
            foreach (var (machine, at) in stands)
            {
                (machine.Order, machine.Position) = (Order.Idle, at);
                machine.Path.Clear();
            }
            if (demon.Order is not AttackOrder { Target: var target } || target != alone.Id)
                demon.Order = new AttackOrder(alone.Id);
            first ??= world.Events.FirstOrDefault(e => e.Kind == GameEventKind.VirusCaught)?.Actor;
            return first is not null;
        });

        Assert.NotNull(first);
        Assert.Equal(controller == Controller.Player, first == alone.Id);
        if (controller == Controller.Ai)
            Assert.Contains(first!.Value, crowd.Select(m => m.Id));
    }

    [Fact]
    public void A_recording_from_before_him_plays_back_without_him()
    {
        var golden = GoldenCase.SkirmishWarFourWay;
        var match = new GoldenMatch(golden, Data);
        match.PlayTo(10);
        var path = Path.Combine(Path.GetTempPath(), $"demon-{Guid.NewGuid():N}{Replay.Extension}");
        try
        {
            match.Recording.Save(path);
            var json = JsonNode.Parse(File.ReadAllText(path))!.AsObject();
            Assert.True(json["Match"]!["Options"]!.AsObject().Remove(nameof(MatchOptions.DemonWarlord)));
            File.WriteAllText(path, json.ToJsonString());

            var old = Replay.Load(path);

            Assert.False(old.Match.Options.DemonWarlord);
            Assert.True(old.Match.Options.SkirmishWar);
        }
        finally
        {
            File.Delete(path);
        }
    }
}
