using Machines.Import.Model;
using Machines.Sim;
using Machines.Sim.Story;
using Machines.Sim.World;

namespace Machines.Tests.Story;

/// <summary>
/// How tough the trio's Grunts are on the crash planet goes by the difficulty (play test 2026-12-12, A1-40; user 2026-12-13:
/// on Hard as strong as the foes' Grunts, on Easy up to twice): a hit on Ike or Bob counts one and a half times on Easy,
/// twice on Normal and three times on Hard (<see cref="StoryHarm.GruntHarm"/>), which against a hero's threefold hull makes
/// them twice, one and a half times and once a foe's Grunt 2. The Locator takes its hits as it did.
/// </summary>
public class GruntToughnessTests
{
    private static readonly Lazy<GameData> DataLoader = new(() => GameData.Load(RepoPaths.OriginalDataFolder()));

    private static (int Grunt, int Locator) Lost(StoryDifficulty difficulty)
    {
        var world = MatchSetup.Create(DataLoader.Value, StoryOptions.ScenarioOf(StoryOptions.Act1), StoryOptions.PlanetOf(StoryOptions.Act1),
            new Dictionary<Race, Controller> { [Race.Red] = Controller.Player, [Race.Blue] = Controller.Ai }, 5,
            new MatchOptions { Story = new StoryOptions { Chapter = StoryOptions.Act1, Checkpoint = 3, Difficulty = difficulty }, FogOfWar = false });
        for (var i = 0; i < GameWorld.TicksPerSecond; i++)
            world.Step();
        var run = world.Story!;
        var (locator, ike) = (world.HeroOf(run.Seats[0])!, world.HeroOf(run.Seats[1])!);
        int Whole(Machine m) => m.HitPoints + m.Armour;
        var before = (Whole(ike), Whole(locator));
        world.Damage(ike, 10, Race.Blue);
        world.Damage(locator, 10, Race.Blue);
        return (before.Item1 - Whole(ike), before.Item2 - Whole(locator));
    }

    [Fact]
    public void A_hit_on_a_Grunt_counts_by_the_difficulty_and_one_on_the_Locator_does_not()
    {
        var (easy, normal, hard) = (Lost(StoryDifficulty.Easy), Lost(StoryDifficulty.Normal), Lost(StoryDifficulty.Hard));
        Assert.Equal((15, 20, 30), (easy.Grunt, normal.Grunt, hard.Grunt));
        Assert.Equal(easy.Locator, normal.Locator);
        Assert.Equal(easy.Locator, hard.Locator);
    }

    [Fact]
    public void On_Hard_a_Grunt_of_the_trio_stands_as_much_as_a_foes_Grunt_2()
    {
        // A hero's hull is three times its machine's; threefold hits make it the machine's own.
        Assert.Equal(Machines.Sim.Survival.WiredBalance.HeroHitPoints, StoryHarm.GruntHarm(StoryDifficulty.Hard));
        Assert.True(StoryHarm.GruntHarm(StoryDifficulty.Easy) < StoryHarm.GruntHarm(StoryDifficulty.Normal));
        Assert.True(StoryHarm.GruntHarm(StoryDifficulty.Normal) < StoryHarm.GruntHarm(StoryDifficulty.Hard));
    }
}
