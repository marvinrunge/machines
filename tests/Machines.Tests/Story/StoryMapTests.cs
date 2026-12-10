using System.Globalization;
using System.Numerics;
using Machines.Import.Model;
using Machines.Sim;
using Machines.Sim.Story;
using Machines.Sim.World;

namespace Machines.Tests.Story;

/// <summary>
/// The story's maps outdoors (data/maps/story.txt, built from tools/maps/plans by tools/maps/build.mjs): each is a scenario
/// on a planet of the original with its own script. They read without a fault, everything stands where the plan put it,
/// the places their scripts name are reached from the landing place, and their scripts decide them as their plans say.
/// </summary>
public class StoryMapTests
{
    private static readonly Lazy<GameData> DataLoader = new(() => GameData.Load(RepoPaths.OriginalDataFolder()));

    private static readonly string[] Act4 = ["glut", "spiegel", "hain", "wacht", "schmiede", "feste"];

    public static IEnumerable<object[]> Maps => Act4.Select(m => new object[] { m });

    private static (GameWorld World, Scenario Scenario) Mission(string name)
    {
        var data = DataLoader.Value;
        var map = StoryMaps.Of(data, name) ?? throw new ArgumentException($"story.txt has no map {name}");
        var scenario = data.LoadScenario(name);
        return (MatchSetup.Create(data, name, map.Planet, MissionScript.CampaignPlayers(scenario), seed: 3,
            new MatchOptions { Victory = VictoryCondition.Scripted }), scenario);
    }

    /// <summary>The places of a map: its REACHED_LOCATION conditions, by name.</summary>
    private static Dictionary<string, (Vector2 Point, float Range)> Places(Scenario scenario) => scenario.Conditions
        .Where(c => c.Type == "REACHED_LOCATION")
        .ToDictionary(c => c.Name, c =>
        {
            var args = c.Args.ToList();
            float Number(string keyword, int offset) => float.Parse(args[args.IndexOf(keyword) + offset], CultureInfo.InvariantCulture);
            return (new Vector2(Number("AT", 1), Number("AT", 2)), Number("RANGE", 1));
        });

    private static Machine Locator(GameWorld world) => world.Machines.First(m => m.Race == Race.Red && m.Spec.Type == "ADMINISTRATOR");

    private static bool Reaches(GameWorld world, Vector2 from, (Vector2 Point, float Range) place)
    {
        var path = world.Nav.FindPath(from, place.Point, crossesWater: false, maxExpanded: 400_000);
        return path.Count > 0 && Vector2.Distance(path[^1], place.Point) <= place.Range;
    }

    [Fact]
    public void The_list_names_the_six_maps_of_act_4_and_each_has_its_files()
    {
        var data = DataLoader.Value;
        var maps = StoryMaps.Load(data);

        Assert.Equal(Act4, maps.Select(m => m.Scenario));
        Assert.All(maps, map =>
        {
            Assert.True(File.Exists(Path.Combine(data.MapsFolder, map.Scenario + ".scn")), $"{map.Scenario}.scn");
            Assert.True(Directory.Exists(Path.Combine(data.Folder, "models", "planet", map.Planet)), $"planet {map.Planet}");
            Assert.True(File.Exists(Path.Combine(data.Folder, "..", "..", "tools", "maps", "plans", map.Scenario + ".plan")), $"{map.Scenario}.plan");
            Assert.NotEqual(map.Scenario, map.Title);
        });
        // None of them is a map of the skirmish menu.
        var menu = File.ReadAllLines(Path.Combine(data.MapsFolder, "maps.txt"));
        Assert.All(maps, map => Assert.DoesNotContain(menu, line => line.StartsWith(map.Scenario + " ", StringComparison.Ordinal)));
    }

    [Theory]
    [MemberData(nameof(Maps))]
    public void A_map_reads_without_a_fault_and_its_squads_are_in_its_scripts(string name)
    {
        var data = DataLoader.Value;
        var scenario = data.LoadScenario(name);

        Assert.Empty(scenario.Warnings);
        Assert.Equal(DefaultController.Player, scenario.DefaultPlayers[Race.Red]);
        Assert.NotNull(scenario.Research);
        Assert.All(scenario.Races, setup =>
        {
            if (setup.AiScript is null)
            {
                Assert.All(setup.Machines, m => Assert.Null(m.Squad));
                return;
            }
            var script = data.LoadAiScript(setup.AiScript);
            Assert.Empty(script.Warnings);
            Assert.All(setup.Machines.Where(m => m.Squad is not null), m => Assert.InRange(m.Squad!.Value, 0, script.Squads.Count - 1));
        });
        // The script wins and loses the map for the player, and every action hangs on a condition there is.
        var conditions = scenario.Conditions.Select(c => c.Name).ToHashSet();
        Assert.Contains(scenario.Actions, a => a.Type == "WON");
        Assert.Contains(scenario.Actions, a => a.Type == "LOST");
        Assert.All(scenario.Actions, a => Assert.Contains(a.Condition, conditions));
    }

    [Theory]
    [MemberData(nameof(Maps))]
    public void Everything_stands_where_the_plan_put_it_on_free_ground(string name)
    {
        var (world, scenario) = Mission(name);

        Assert.All(scenario.Races, setup =>
        {
            Assert.Equal(setup.Constructions.Count, world.Constructions.Count(c => c.Race == setup.Race));
            Assert.Equal(setup.Machines.Count, world.Machines.Count(m => m.Race == setup.Race));
        });
        // A machine set down in rock would first have to walk out of it: its path to where it stands begins there.
        Assert.All(world.Machines, m =>
        {
            var path = world.Nav.FindPath(m.Position, m.Position + new Vector2(0.5f, 0), crossesWater: false);
            Assert.True(path.Count <= 1 && (path.Count == 0 || Vector2.Distance(path[0], m.Position) < 6), $"{m.Race} {m.Spec.Type} at {m.Position} stands in something");
        });
        Assert.NotNull(world.Script);
        Assert.Empty(world.Script!.Won);
        Assert.Empty(world.Script.Lost);
    }

    [Theory]
    [MemberData(nameof(Maps))]
    public void Its_places_are_reached_from_where_the_Locator_stands(string name)
    {
        var (world, scenario) = Mission(name);
        var places = Places(scenario);
        var locator = Locator(world);

        Assert.Contains("landeplatz", places.Keys);
        Assert.True(Vector2.Distance(locator.Position, places["landeplatz"].Point) <= places["landeplatz"].Range, "the Locator starts at the landing place");
        // Hain's ruin lies behind the thorns, which have to be burned away first (The_thorns_of_Hain_close_the_ruin).
        Assert.All(places.Where(p => (name, p.Key) != ("hain", "ruine")), place =>
            Assert.True(Reaches(world, locator.Position, place.Value), $"{name}: no way to {place.Key}"));
    }

    [Theory]
    [MemberData(nameof(Maps))]
    public void A_map_plays_two_minutes_untouched_and_is_not_decided(string name)
    {
        var (world, _) = Mission(name);

        for (var i = 0; i < 120 * GameWorld.TicksPerSecond; i++)
            world.Step();

        Assert.Null(world.Winner);
        Assert.Empty(world.Script!.Won);
        Assert.Empty(world.Script.Lost);
        Assert.Contains(world.Machines, m => m.Race == Race.Red && m.Spec.Type == "ADMINISTRATOR");
    }

    private static void Settle(GameWorld world, float seconds = 12)
    {
        for (var i = 0; i < seconds * GameWorld.TicksPerSecond; i++)
            world.Step();
    }

    [Theory]
    [InlineData("glut", "frachter")]
    [InlineData("spiegel", "wrack")]
    [InlineData("hain", "ruine")]
    [InlineData("wacht", "station")]
    public void The_Locator_at_the_goal_wins_the_map(string name, string goal)
    {
        var (world, scenario) = Mission(name);
        // Nobody shoots him on the way: the other sides are taken off the map.
        foreach (var actor in world.Actors.Where(a => a.Race != Race.Red).ToList())
            actor.HitPoints = 0;

        Locator(world).Position = Places(scenario)[goal].Point;
        Settle(world);

        Assert.Contains(Race.Red, world.Script!.Won);
        Assert.Equal(Race.Red, world.Winner);
    }

    [Theory]
    [MemberData(nameof(Maps))]
    public void The_Locator_lost_loses_the_map(string name)
    {
        var (world, _) = Mission(name);

        Locator(world).HitPoints = 0;
        Settle(world);

        Assert.Contains(Race.Red, world.Script!.Lost);
    }

    [Fact]
    public void The_thorns_of_Hain_close_the_ruin_until_they_are_burned_away()
    {
        var (world, scenario) = Mission("hain");
        var ruin = Places(scenario)["ruine"];
        var locator = Locator(world);

        Assert.False(Reaches(world, locator.Position, ruin), "the thorns stand, and there is a way in");

        // One knot of the ring gone is the way in.
        var knot = world.Artefacts.Where(a => Vector2.Distance(a.Position, ruin.Point) < 130).OrderBy(a => Vector2.Distance(a.Position, new Vector2(1070, 1350))).First();
        Assert.True(world.RemoveArtefact(knot.Id));

        Assert.True(Reaches(world, locator.Position, ruin), "a knot of the thorns is gone, and there is still no way in");
    }

    [Fact]
    public void Schmiede_is_won_at_the_factory_only_once_the_colony_is_out()
    {
        var (world, scenario) = Mission("schmiede");
        var factory = Places(scenario)["fabrik"].Point;
        // The colony's guards and guns are taken off the map; its smelters and its pod stand.
        foreach (var actor in world.Actors.Where(a => a.Race == Race.Blue && a is not Construction { Spec.Type: "SMELTER" or "POD" }).ToList())
            actor.HitPoints = 0;

        Locator(world).Position = factory;
        Settle(world);
        Assert.Empty(world.Script!.Won);

        foreach (var building in world.Constructions.Where(c => c.Race == Race.Blue).ToList())
            building.HitPoints = 0;
        Settle(world);

        Assert.Contains(Race.Red, world.Script.Won);
    }

    [Fact]
    public void Feste_is_won_by_the_Goliath_at_the_silo_and_lost_with_him()
    {
        var (world, scenario) = Mission("feste");
        var silo = Places(scenario)["silo"].Point;
        foreach (var actor in world.Actors.Where(a => a.Race == Race.Blue).ToList())
            actor.HitPoints = 0;

        // The Locator alone at the silo is not the reactor core.
        Locator(world).Position = silo + new Vector2(10, 0);
        Settle(world);
        Assert.Empty(world.Script!.Won);

        world.Machines.First(m => m.Race == Race.Red && m.Spec.SubType == "NINJA").Position = silo;
        Settle(world);
        Assert.Contains(Race.Red, world.Script.Won);

        var (again, _) = Mission("feste");
        again.Machines.First(m => m.Race == Race.Red && m.Spec.SubType == "NINJA").HitPoints = 0;
        Settle(again);
        Assert.Contains(Race.Red, again.Script!.Lost);
    }
}
