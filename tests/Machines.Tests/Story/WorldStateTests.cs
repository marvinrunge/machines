using Machines.Import.Model;
using Machines.Sim;
using Machines.Sim.Story;
using Machines.Sim.World;

namespace Machines.Tests.Story;

/// <summary>
/// The story's saved games (WorldState): a world saved in the middle of a chapter and put back into one built the same way
/// is the same world, and goes on exactly as the saved one does.
/// </summary>
public class WorldStateTests(Xunit.Abstractions.ITestOutputHelper output)
{
    private static readonly Lazy<GameData> DataLoader = new(() => GameData.Load(RepoPaths.OriginalDataFolder()));

    private static GameWorld Chapter(string chapter, int checkpoint) =>
        MatchSetup.Create(DataLoader.Value, StoryOptions.ScenarioOf(chapter), StoryOptions.PlanetOf(chapter),
            new Dictionary<Race, Controller> { [Race.Red] = Controller.Player, [Race.Blue] = Controller.Ai }, 5,
            new MatchOptions { Story = new StoryOptions { Chapter = chapter, Checkpoint = checkpoint, Scrap = 80 }, FogOfWar = false });

    /// <summary>The Locator driven about, its trigger held now and then, so that there is something to keep.</summary>
    private static void Run(GameWorld world, int ticks)
    {
        for (var i = 0; i < ticks; i++)
        {
            if (world.Story is { } run && world.HeroOf(run.Locator) is { } hero)
                world.Issue(new DriveCommand(Race.Red, hero.Id, Driving: true, Forward: world.Tick / 60 % 3 == 0 ? 1 : 0,
                    Turn: world.Tick / 25 % 4 == 0 ? 1 : 0, Aim: world.Tick / 40 % 3 == 1 ? hero.Position + new System.Numerics.Vector2(20, 5) : null));
            world.Step();
        }
    }

    [Theory]
    [InlineData(StoryOptions.Prologue, 0, 900)]
    [InlineData(StoryOptions.Prologue, 4, 1500)]
    [InlineData(StoryOptions.Prologue, 8, 1500)]
    [InlineData(StoryOptions.Prologue, 11, 1500)]
    [InlineData(StoryOptions.Prologue, 13, 1500)]
    [InlineData(StoryOptions.Act1, 0, 1200)]
    [InlineData(StoryOptions.Act1, 1, 2400)]
    [InlineData(StoryOptions.Act1, 3, 2400)]
    [InlineData(StoryOptions.Act1, 4, 1200)]
    [InlineData(StoryOptions.Act2, 0, 1200)]
    [InlineData(StoryOptions.Act2, 2, 1200)]
    [InlineData(StoryOptions.Act2, 3, 2400)]
    [InlineData(StoryOptions.Tomb, 0, 900)]
    [InlineData(StoryOptions.Bunker, 0, 900)]
    public void A_world_put_back_is_the_saved_one_and_goes_on_as_it_does(string chapter, int checkpoint, int ticks)
    {
        var world = Chapter(chapter, checkpoint);
        Run(world, ticks);
        var clock = System.Diagnostics.Stopwatch.StartNew();
        WorldState.Prepare(world);
        var prepared = clock.ElapsedMilliseconds;
        var state = WorldState.Save(world);
        var saved = clock.ElapsedMilliseconds;
        var back = Chapter(chapter, checkpoint);
        WorldState.Prepare(back);
        clock.Restart();
        WorldState.Load(back, state);
        output.WriteLine($"SIZE {chapter} {checkpoint}: names {prepared} ms, save {saved - prepared} ms, {state.Length / 1024} KB, load {clock.ElapsedMilliseconds} ms");
        Assert.Equal(world.Tick, back.Tick);
        Assert.Equal(world.Checksum(), back.Checksum());
        for (var i = 0; i < 60; i++)
        {
            Run(world, 10);
            Run(back, 10);
            Assert.True(world.Checksum() == back.Checksum(), $"apart after {(i + 1) * 10} ticks");
        }
        // Saved again after it was put back, it is whole still.
        var again = Chapter(chapter, checkpoint);
        WorldState.Load(again, WorldState.Save(back));
        Assert.Equal(back.Checksum(), again.Checksum());
    }

    [Fact]
    public void A_state_cut_short_or_spoilt_is_refused_and_leaves_the_world_as_it_was()
    {
        var world = Chapter(StoryOptions.Bunker, 0);
        Run(world, 200);
        var state = WorldState.Save(world);
        var back = Chapter(StoryOptions.Bunker, 0);
        var was = back.Checksum();
        foreach (var length in new[] { 0, 10, state.Length / 3, state.Length - 5 })
        {
            Assert.Throws<StateMismatchException>(() => WorldState.Load(back, state[..length]));
            Assert.Equal((was, 0), (back.Checksum(), back.Tick));
        }
        // Not a state of another chapter's either.
        Assert.Throws<StateMismatchException>(() => WorldState.Load(Chapter(StoryOptions.Act1, 3), state));
    }

    [Fact]
    public void A_saved_game_keeps_the_state_in_its_file_and_goes_on_at_another_difficulty()
    {
        var world = Chapter(StoryOptions.Act1, 3);
        Run(world, 400);
        var story = new StoryOptions { Chapter = StoryOptions.Act1, Checkpoint = 3, Scrap = 80 };
        var match = new Machines.Net.MatchInfo(StoryOptions.ScenarioOf(StoryOptions.Act1), StoryOptions.PlanetOf(StoryOptions.Act1),
            new MatchOptions { Story = story, FogOfWar = false }, 5, 1, []);
        var file = Path.Combine(Path.GetTempPath(), $"machines-{Guid.NewGuid():N}.msave");
        try
        {
            new Machines.Net.Replay(match, [], world.Tick, State: Machines.Net.Replay.Pack(WorldState.Save(world)), Story: "{}").Save(file);
            var saved = Machines.Net.Replay.Load(file);
            Assert.Equal(("{}", (long)world.Tick), (saved.Story, saved.Ticks));
            var back = MatchSetup.Create(DataLoader.Value, match.Scenario, match.Planet,
                new Dictionary<Race, Controller> { [Race.Red] = Controller.Player, [Race.Blue] = Controller.Ai }, 5,
                match.Options with { Story = story with { Difficulty = StoryDifficulty.Hard } });
            WorldState.Load(back, saved.UnpackedState());
            Assert.Equal(world.Checksum(), back.Checksum());
            Assert.Equal(StoryDifficulty.Hard, back.Story!.Options.Difficulty);
            Run(back, 200);
        }
        finally
        {
            File.Delete(file);
        }
    }

    /// <summary>What the trio wears goes with it from act 1 down into the bunker and the tomb and back (user 2026-12-16).</summary>
    [Fact]
    public void The_trio_keeps_what_it_wears_from_one_level_to_the_next()
    {
        var first = Chapter(StoryOptions.Act1, 3);
        var plain = StoryParts.Outfits(first, first.Story!);
        // Ike on the stern's Grunt 3 with an auto cannon, the night vision and Supercharge, Bob on his Grunt 2 without any
        // weapon (chassis|left|right|top|modules|abilities, each list a slot to a comma).
        string[] worn = [plain[0], "grunt3|AUTO_CANNON|||nightvision,|supercharge,", "grunt2|||||,"];
        Assert.NotEqual(worn, plain);
        foreach (var (chapter, checkpoint) in new[] { (StoryOptions.Act1, 3), (StoryOptions.Bunker, 0), (StoryOptions.Act1, 3), (StoryOptions.Tomb, 0), (StoryOptions.Act1, 4), (StoryOptions.Act2, 0) })
        {
            var world = MatchSetup.Create(DataLoader.Value, StoryOptions.ScenarioOf(chapter), StoryOptions.PlanetOf(chapter),
                new Dictionary<Race, Controller> { [Race.Red] = Controller.Player, [Race.Blue] = Controller.Ai }, 5,
                new MatchOptions { Story = new StoryOptions { Chapter = chapter, Checkpoint = checkpoint, Outfits = worn }, FogOfWar = false });
            Run(world, 5);
            Assert.Equal(worn, StoryParts.Outfits(world, world.Story!));
        }
    }
}
