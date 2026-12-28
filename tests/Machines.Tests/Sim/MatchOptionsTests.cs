using Machines.Import.Model;
using Machines.Sim;
using Machines.Sim.World;

namespace Machines.Tests.Sim;

/// <summary>The skirmish menu settings, applied as the original applied them to m_desert.</summary>
public class MatchOptionsTests
{
    private static readonly Lazy<GameData> DataLoader = new(() => GameData.Load(RepoPaths.OriginalDataFolder()));

    private static GameWorld NewMatch(MatchOptions options, Controller red = Controller.Player) =>
        MatchSetup.Create(DataLoader.Value, "m_desert", "m_desert",
            new Dictionary<Race, Controller> { [Race.Red] = red, [Race.Blue] = Controller.Ai }, seed: 7, options);

    [Theory]
    [InlineData(StartingBmu.Default, 750)]
    [InlineData(StartingBmu.Low, 0)]
    [InlineData(StartingBmu.High, 500)]
    [InlineData(StartingBmu.SuperHigh, 10000)]
    public void Starting_bmus_replace_the_scenario_value(StartingBmu level, int expected)
    {
        Assert.Equal(expected, NewMatch(new MatchOptions { StartingBmu = level }).Races[Race.Red].Bmu);
    }

    [Theory]
    [InlineData(ResourceLevel.Low, 15)]
    [InlineData(ResourceLevel.Medium, 15 + 21)]
    [InlineData(ResourceLevel.High, 15 + 42)]
    public void Resource_level_adds_its_marked_mineral_sites(ResourceLevel level, int sites)
    {
        Assert.Equal(sites, NewMatch(new MatchOptions { Resources = level }).Sites.Count);
    }

    [Fact]
    public void Tech_level_picks_its_research_file()
    {
        var normal = NewMatch(new MatchOptions()).Races[Race.Red].Researched;
        var high = NewMatch(new MatchOptions { TechLevel = TechLevel.High }).Races[Race.Red].Researched;

        Assert.True(high.Count > normal.Count, $"hightech.rsi gives {high.Count} items, default.rsi {normal.Count}");
    }

    [Fact]
    public void Losing_the_pod_loses_a_pod_game()
    {
        var world = NewMatch(new MatchOptions { Victory = VictoryCondition.Pod });
        foreach (var pod in world.Constructions.Where(c => c.Race == Race.Blue && c.IsType("POD")))
            world.Damage(pod, 100000, Race.Red);

        world.Step();

        Assert.True(world.Races[Race.Blue].Defeated);
        Assert.Equal(Race.Red, world.Winner);
        Assert.Contains(world.Actors, a => a.Race == Race.Blue);
    }

    [Fact]
    public void Destroying_enemies_scores_their_cost_and_costs_the_loser_half()
    {
        var world = NewMatch(new MatchOptions());
        var grunt = world.Machines.First(m => m.Race == Race.Blue && m.IsType("AGGRESSOR"));

        world.Damage(grunt, 100000, Race.Red);
        world.Step();

        Assert.Equal(grunt.Cost, world.Races[Race.Red].Score.Destruction);
        Assert.Equal(-grunt.Cost / 2, world.Races[Race.Blue].Score.Destruction);
    }

    [Fact]
    public void Fixed_starts_give_the_player_the_position_of_their_colour()
    {
        var starts = StartPositions.Assign([Race.Red, Race.Blue, Race.Green, Race.Yellow], players: 3, Race.Green, random: false, new Random(1));

        Assert.Equal(Race.Green, starts.PlayerSlot);
        Assert.Equal([Race.Red, Race.Blue, Race.Green], starts.Players.Keys.Order());
        Assert.All(starts.Colours, kv => Assert.Equal(kv.Key, kv.Value));
    }

    [Fact]
    public void Random_starts_keep_the_player_colour_and_give_every_race_its_own()
    {
        for (var seed = 0; seed < 20; seed++)
        {
            var starts = StartPositions.Assign([Race.Red, Race.Blue], players: 2, Race.Yellow, random: true, new Random(seed));

            Assert.Equal(Race.Yellow, starts.Colours[starts.PlayerSlot]);
            Assert.Equal(2, starts.Colours.Values.Distinct().Count());
            Assert.Equal(Controller.Player, starts.Players[starts.PlayerSlot]);
        }
    }

    [Fact]
    public void Random_starts_drawn_again_move_the_player_and_keep_their_colour_and_the_number_of_races()
    {
        var slots = new[] { Race.Red, Race.Blue, Race.Green, Race.Yellow };
        var starts = StartPositions.Assign(slots, players: 3, Race.Yellow, random: true, new Random(1));
        var places = new HashSet<Race>();
        var rng = new Random(2);
        for (var again = 0; again < 40; again++)
        {
            starts = starts.Redrawn(slots, rng);
            places.Add(starts.PlayerSlot);
            Assert.Equal(3, starts.Players.Count);
            Assert.Equal(Race.Yellow, starts.Colours[starts.PlayerSlot]);
            Assert.Equal(Controller.Player, starts.Players[starts.PlayerSlot]);
            Assert.Equal(2, starts.Players.Values.Count(c => c == Controller.Ai));
        }
        Assert.Equal(4, places.Count);
    }

    [Fact]
    public void A_timed_game_goes_to_the_highest_score()
    {
        var world = NewMatch(new MatchOptions { Victory = VictoryCondition.Timer, TimeLimit = 5 });
        var grunt = world.Machines.First(m => m.Race == Race.Red && m.IsType("AGGRESSOR"));
        world.Damage(grunt, 100000, Race.Blue);

        for (var i = 0; i < 6 * GameWorld.TicksPerSecond && world.Winner is null; i++)
            world.Step();

        Assert.Equal(0, world.TimeLeft);
        Assert.Equal(Race.Blue, world.Winner);
    }

    [Theory]
    [InlineData(AiLevel.Easy, 2 / 3f)]
    [InlineData(AiLevel.Normal, 1f)]
    [InlineData(AiLevel.Hard, 1.5f)]
    public void The_ai_level_scales_what_an_ai_earns_and_leaves_the_player_alone(AiLevel level, float worth)
    {
        var world = NewMatch(new MatchOptions { AiLevel = level });
        Assert.Equal(worth, world.OreWorth(Race.Blue));
        Assert.Equal(1f, world.OreWorth(Race.Red));
    }

    [Fact]
    public void A_hard_ai_mines_half_as_much_again_as_a_normal_one()
    {
        float Mined(AiLevel level, Race race)
        {
            var world = NewMatch(new MatchOptions { AiLevel = level });
            // Full stores take nothing in: both banks start empty.
            foreach (var state in world.Races.Values)
                state.Bmu = 0;
            for (var i = 0; i < 120 * GameWorld.TicksPerSecond; i++)
                world.Step();
            return world.Races[race].Score.BmusMined;
        }

        var normal = Mined(AiLevel.Normal, Race.Blue);
        Assert.True(normal > 0);
        Assert.Equal(1.5f * normal, Mined(AiLevel.Hard, Race.Blue), 1.5f * normal * 0.05f);
        Assert.Equal(Mined(AiLevel.Normal, Race.Red), Mined(AiLevel.Hard, Race.Red));
    }

    [Theory]
    [InlineData(true)]
    [InlineData(false)]
    public void Without_superweapons_no_race_can_research_or_build_the_ion_cannon_or_the_nuclear_silo(bool superweapons)
    {
        // fortmult plans a silo for every race and arms its pods with the ion cannon's research; on high tech the labs offer both.
        var races = new Dictionary<Race, Controller> { [Race.Red] = Controller.Player, [Race.Yellow] = Controller.Ai, [Race.Blue] = Controller.Ai, [Race.Green] = Controller.Ai };
        var world = MatchSetup.Create(DataLoader.Value, "fortmult", "fortmult", races, seed: 3,
            new MatchOptions { TechLevel = TechLevel.High, Superweapons = superweapons });
        var silo = world.Data.ConstructionOrder.Entries.ToList().FindIndex(e => GameWorld.IsSilo(e.Type, e.SubType));
        Assert.True(silo >= 0);

        Assert.Equal(superweapons, world.Races.Values.Any(s => s.Available.Any(GameWorld.IsSuperweapon)));
        Assert.Equal(superweapons, world.BuildingPlans.Values.Any(plans => plans.Any(p => GameWorld.IsSilo(p.Type, p.SubType))));
        Assert.DoesNotContain(world.Constructions, c => !superweapons && GameWorld.IsSilo(c.Spec.Type, c.Spec.SubType));
        // A race whose constructors reach the silo can place it only with superweapons; no lab takes the research without.
        var red = world.Races[Race.Red];
        red.ConstructionsReached = silo;
        Assert.Equal(superweapons, world.Buildable(Race.Red).Any(e => GameWorld.IsSilo(e.Type, e.SubType)));
        var lab = world.AddConstruction(Race.Red, world.Constructions.First(c => c.Race == Race.Red && c.IsType("POD")).Position + new System.Numerics.Vector2(60, 0),
            "HARDWARE_LAB", "MILITARY", 1, 0, complete: true);
        Assert.Equal(superweapons, world.WhyCannotResearch(Race.Red, GameWorld.IonCannonResearch, lab) != "not available in this scenario");

        // Researched however it came, the ion cannon still arms no pod without superweapons.
        red.Researched.Add(GameWorld.IonCannonResearch);
        world.Step();
        Assert.Equal(superweapons, world.Constructions.Any(c => c.Race == Race.Red && c.IsType("POD") && c.Weapons.Count > 0));
    }

    [Fact]
    public void A_match_that_does_not_name_the_superweapons_has_them()
    {
        var json = System.Text.Json.JsonSerializer.Serialize(new MatchOptions { Superweapons = false });
        Assert.Contains("\"Superweapons\":false", json, StringComparison.Ordinal);
        var old = System.Text.Json.JsonSerializer.Deserialize<MatchOptions>(json.Replace(",\"Superweapons\":false", "", StringComparison.Ordinal).Replace("\"Superweapons\":false,", "", StringComparison.Ordinal))!;
        Assert.True(old.Superweapons);
    }
}
