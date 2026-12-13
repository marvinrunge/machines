using System.Numerics;
using Machines.Import.Model;
using Machines.Sim;
using Machines.Sim.Story;
using Machines.Sim.World;

namespace Machines.Tests.Story;

/// <summary>
/// Using by looking (play test 2026-12-12, G-02: "one often only has to stand somewhere roughly to use or hack something"):
/// a thing in reach is offered to a player only when the line it looks along passes over it, or when its hero stands upon
/// it (<see cref="UseLook"/>, asked by the client with its own look through <see cref="GameWorld.StoryUseAimed"/>). The
/// world's own rule is untouched: a Use that names its target is checked for reach alone, as the computer's Grunts and
/// the scripted runs send it.
/// </summary>
public class UseLookTests
{
    private static readonly Lazy<GameData> DataLoader = new(() => GameData.Load(RepoPaths.OriginalDataFolder()));

    private const float East = 0, North = MathF.PI / 2, West = MathF.PI, South = -MathF.PI / 2;

    [Theory]
    // A thing 4 m to the east of a hero with a body of 1.5 m.
    [InlineData(East, 4, 0, true)]
    [InlineData(West, 4, 0, false)]
    [InlineData(North, 4, 0, false)]
    [InlineData(South, 4, 0, false)]
    // The look may pass up to 2 m beside its middle: 25 degrees off at 4 m is 1.7 m beside, 35 degrees is 2.3 m.
    [InlineData(25 * MathF.PI / 180, 4, 0, true)]
    [InlineData(-25 * MathF.PI / 180, 4, 0, true)]
    [InlineData(35 * MathF.PI / 180, 4, 0, false)]
    // Nearer, the same slack is a wider angle: at 2.5 m, 50 degrees off is 1.9 m beside.
    [InlineData(50 * MathF.PI / 180, 2.5f, 0, true)]
    // Behind the hero it is never looked at, however near the line passes.
    [InlineData(East, -3, 1, false)]
    public void A_thing_is_looked_at_when_the_line_of_the_look_passes_over_it(float look, float x, float y, bool looked) =>
        Assert.Equal(looked, UseLook.Looks(new Vector2(100, 100), look, new Vector2(100 + x, 100 + y), 0, 1.5f));

    [Fact]
    public void Standing_upon_a_thing_it_is_looked_at_whatever_the_look()
    {
        foreach (var look in new[] { East, North, West, South })
        {
            // Its middle under the hero's body (1.5 m, and half a metre of slack), and a machine it touches.
            Assert.True(UseLook.Looks(new Vector2(100, 100), look, new Vector2(101.9f, 100), 0, 1.5f));
            Assert.True(UseLook.Looks(new Vector2(100, 100), look, new Vector2(104.4f, 100), 2.5f, 1.5f));
        }
        Assert.False(UseLook.Looks(new Vector2(100, 100), West, new Vector2(102.1f, 100), 0, 1.5f));
    }

    [Fact]
    public void A_machine_is_looked_at_across_its_whole_body()
    {
        // 8 m east, a body of 3 m: the look may pass 5 m beside its middle.
        Assert.True(UseLook.Looks(new Vector2(0, 0), 30 * MathF.PI / 180, new Vector2(8, 0), 3, 1.5f));
        Assert.False(UseLook.Looks(new Vector2(0, 0), 30 * MathF.PI / 180, new Vector2(8, 0), 0, 1.5f));
    }

    [Fact]
    public void Without_a_look_everything_in_reach_is_looked_at() =>
        Assert.True(UseLook.Looks(new Vector2(0, 0), float.NaN, new Vector2(-4, 0), 0, 1.5f));

    [Fact]
    public void The_pods_console_is_offered_only_to_a_Locator_that_looks_at_it()
    {
        var world = MatchSetup.Create(DataLoader.Value, StoryOptions.ScenarioOf(StoryOptions.Act1), StoryOptions.PlanetOf(StoryOptions.Act1),
            new Dictionary<Race, Controller> { [Race.Red] = Controller.Player, [Race.Blue] = Controller.Ai }, 5,
            new MatchOptions { Story = new StoryOptions { Chapter = StoryOptions.Act1, Checkpoint = 2 }, FogOfWar = false });
        for (var i = 0; i < GameWorld.TicksPerSecond; i++)
            world.Step();
        var run = world.Story!;
        var locator = world.HeroOf(run.Locator)!;
        var target = StoryField.Target + Act1.HangarSpot;
        var console = run.Field.Spots[Act1.HangarSpot].At;
        // The Grunts out of the way, so that only the console is in reach.
        foreach (var seat in run.Seats.Skip(1))
            world.HeroOf(seat)!.Position = console + new Vector2(40, 40);
        locator.Position = console + new Vector2(4, 0);
        Assert.Equal(target, world.StoryUseTarget(run.Locator));
        Assert.Equal(target, world.StoryUseAimed(run.Locator, West)?.Target);
        Assert.Equal(console, world.StoryUseAimed(run.Locator, West)?.At);
        Assert.NotEqual(target, world.StoryUseAimed(run.Locator, East)?.Target);
        Assert.NotEqual(target, world.StoryUseAimed(run.Locator, North)?.Target);
        // A view without a free look takes the nearest, as before.
        Assert.Equal(target, world.StoryUseAimed(run.Locator, float.NaN)?.Target);
        // Upon it, any look will do.
        locator.Position = console + new Vector2(1, 0);
        Assert.Equal(target, world.StoryUseAimed(run.Locator, East)?.Target);
        // And a Use that names it is taken from where the Locator stands, whatever a look would say: the world asks for reach alone.
        locator.Position = console + new Vector2(4, 0);
        world.Issue(new StoryUseCommand(Race.Red, target));
        world.Step();
        Assert.NotNull(world.StoryFieldProgress(run.Locator));
    }
}
