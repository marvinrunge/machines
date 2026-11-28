using System.Numerics;
using Machines.Import.Model;
using Machines.Sim;
using Machines.Sim.Story;
using Machines.Sim.World;

namespace Machines.Tests.Story;

/// <summary>
/// Act 1's first two scenes (Machines.Sim.Story.Act1) on the crash planet, with no deck: the trio starts in the dark pod in
/// the night's storm with Bob broken; put together, out of the pod's door, the three cells taken from the debris while the
/// Schlepper crawls by ear, and put in at the pod's back its power comes back. The Schlepper grabs a Grunt (downed) or the
/// Locator (lost).
/// </summary>
public class Act1Tests
{
    private static readonly Lazy<GameData> DataLoader = new(() => GameData.Load(RepoPaths.OriginalDataFolder()));

    private static GameData Data => DataLoader.Value;

    private static GameWorld Act(int checkpoint = 0, int seed = 5) =>
        MatchSetup.Create(Data, StoryOptions.Act1, StoryOptions.PlanetOf(StoryOptions.Act1),
            new Dictionary<Race, Controller> { [Race.Red] = Controller.Player, [Race.Blue] = Controller.Ai }, seed,
            new MatchOptions { Story = new StoryOptions { Chapter = StoryOptions.Act1, Checkpoint = checkpoint }, FogOfWar = false });

    private static void Run(GameWorld world, float seconds)
    {
        for (var i = 0; i < seconds * GameWorld.TicksPerSecond; i++)
            world.Step();
    }

    private static Machine Hero(GameWorld world, int seat) => world.HeroOf(world.Story!.Seats[seat])!;

    /// <summary>Sets a hero down at a place (as a player would drive it there).</summary>
    private static void Put(GameWorld world, int seat, Vector2 at)
    {
        var hero = Hero(world, seat);
        hero.Position = at;
        hero.Path.Clear();
    }

    /// <summary>The Locator holds Use on a target until it is done (or the seconds run out).</summary>
    private static void Hold(GameWorld world, string target, float seconds)
    {
        world.Issue(new StoryUseCommand(Race.Red, target));
        Run(world, seconds);
        world.Issue(new StoryUseCommand(Race.Red, target, Held: false));
        Run(world, 0.2f);
    }

    [Fact]
    public void The_act_starts_on_open_ground_in_the_dark_pod_at_night_with_Bob_broken()
    {
        var world = Act();
        Run(world, 1);
        var run = world.Story!;

        Assert.Null(world.Deck);
        Assert.Equal("wrackoede", world.Planet.Name);
        for (var seat = 0; seat < 3; seat++)
            Assert.True(Vector2.Distance(Hero(world, seat).Position, Act1.Spawns[seat].At) < 3 && Act1.InPod(Hero(world, seat).Position), $"seat {seat} not at its spawn in the pod");
        Assert.Equal(Act1.Midnight, world.HeldHour);
        Assert.True(world.Darkness > 0.9f, $"the night is {world.Darkness} dark");
        Assert.Contains(StoryMarks.Stealth, run.Flags);
        Assert.Contains(Act1.Storm, run.Flags);
        Assert.Contains(StoryMarks.Down(run.Seats[2]), run.Flags);
        Assert.Equal("Put Bob back together", StoryMarks.Objective(run)?.Text);
        // Nothing ends the act while the trio waits.
        Run(world, 30);
        Assert.Null(run.Ending);
        Assert.Null(world.Winner);
        Assert.NotNull(world.HeroOf(run.Locator));
    }

    /// <summary>The director's cues over some seconds.</summary>
    private static List<string> Cues(GameWorld world, float seconds)
    {
        var cues = new List<string>();
        for (var i = 0; i < seconds * GameWorld.TicksPerSecond; i++)
        {
            world.Step();
            cues.AddRange(world.Events.Where(e => e.Kind == GameEventKind.StoryCue).Select(e => e.Detail!));
        }
        return cues;
    }

    [Fact]
    public void The_pods_landing_opens_the_act_and_a_checkpoint_goes_without_it()
    {
        Assert.Single(Cues(Act(), 2), c => c == "landing");
        Assert.DoesNotContain("landing", Cues(Act(checkpoint: 1), 2));
    }

    [Fact]
    public void Bob_put_together_and_the_trio_out_of_the_pod_reach_the_first_checkpoint()
    {
        var world = Act();
        Run(world, 1);
        var run = world.Story!;
        Put(world, 0, Hero(world, 2).Position + new Vector2(-2, 0));
        Hold(world, GameWorld.SeatTarget + run.Seats[2].Value, 5);
        Assert.DoesNotContain(StoryMarks.Down(run.Seats[2]), run.Flags);
        Assert.Equal("Get out of the pod", StoryMarks.Objective(run)?.Text);
        Assert.Equal(0, run.Checkpoint);

        // Out of the door and on: the night begins.
        Put(world, 0, Act1.DoorOutside + new Vector2(0, -6));
        Run(world, 1);
        Assert.Contains(Act1.Out, run.Flags);
        Assert.Equal(1, run.Checkpoint);
        Assert.Single(run.Director.Of(world, Act1.SchlepperRole));
        Assert.Equal(3, Act1.Cells.Count(c => run.Field.Spots.ContainsKey(c.Name)));
        Assert.StartsWith("Find the power cells in the debris (0/3)", StoryMarks.Objective(run)?.Text);
    }

    [Fact]
    public void The_cells_put_into_the_pod_bring_its_power_back_and_end_the_night()
    {
        var world = Act(checkpoint: 1);
        Run(world, 1);
        var run = world.Story!;
        // The Schlepper kept far off for this test.
        foreach (var schlepper in run.Director.Of(world, Act1.SchlepperRole))
            schlepper.Position = new Vector2(1500, 1500);
        Assert.DoesNotContain(Act1.PowerSpot, run.Field.Spots.Keys);
        foreach (var (name, at) in Act1.Cells)
        {
            Put(world, 0, at + new Vector2(1.5f, 0));
            Hold(world, StoryField.Target + name, 4);
            Assert.Contains(StoryMarks.Done(name), run.Flags);
        }
        Assert.Equal("Put the cells into the pod", StoryMarks.Objective(run)?.Text);
        Put(world, 0, Act1.PowerBay + new Vector2(0, -1.5f));
        Hold(world, StoryField.Target + Act1.PowerSpot, 4);
        Assert.Contains(Act1.PodPower, run.Flags);
        // The pod's power is watched coming back before the part ends.
        Assert.Null(run.Ending);
        Run(world, Act1.PowerSeconds + 0.5f);
        Assert.Equal(StoryEnding.Escaped, run.Ending);
    }

    [Fact]
    public void The_Schlepper_is_a_blind_unkillable_seeker_that_grabs_Grunts_and_the_Locator()
    {
        var world = Act(checkpoint: 1);
        Run(world, 1);
        var run = world.Story!;
        var schlepper = Assert.Single(run.Director.Of(world, Act1.SchlepperRole));
        Assert.Equal("CONSTRUCTOR BEHEMOTH", schlepper.Spec.TypeName);
        var eyes = world.StoryWatch(schlepper);
        Assert.True(eyes.Searchlight);
        Assert.True(eyes.Unkillable);
        Assert.False(world.StoryLampOn(schlepper.Id));
        Assert.True(world.StoryStalks(schlepper));

        // He grabs Ike: Ike lies downed.
        Put(world, 1, schlepper.Position + new Vector2(4, 0));
        Run(world, 0.5f);
        Assert.Contains(StoryMarks.Down(run.Seats[1]), run.Flags);
        Assert.Null(run.Ending);

        // He grabs the Locator: the night starts again from its checkpoint.
        Put(world, 0, schlepper.Position + new Vector2(0, 4));
        Run(world, 0.5f);
        Assert.Equal(StoryEnding.LocatorLost, run.Ending);
    }

    [Fact]
    public void Every_place_of_the_act_is_free_ground_reached_from_the_pod_through_its_door()
    {
        var world = Act();
        var nav = world.Nav;
        var start = nav.Cell(Act1.Spawns[0].At);
        var home = nav.Region(start.X, start.Y, false);
        Assert.NotEqual(0, home);
        var places = Act1.Spawns.Select(s => ("spawn", s.At)).Concat(Act1.Cells.Select(c => (c.Name, c.At)))
            .Append(("power bay", Act1.PowerBay)).Append(("door", Act1.Door)).Append(("before the door", Act1.DoorOutside))
            .Concat(Act1.RoundPlaces.Select(p => ("round " + p, new Vector2(float.Parse(p.Split(',')[0]), float.Parse(p.Split(',')[1])))));
        Assert.All(places, place =>
        {
            var cell = nav.Cell(place.Item2);
            Assert.True(nav.IsFree(cell.X, cell.Y, false), $"{place.Item1} is blocked");
            Assert.True(nav.Region(cell.X, cell.Y, false) == home, $"{place.Item1} is cut off");
        });
        Assert.All(Act1.Spawns, s => Assert.True(Act1.InPod(s.At)));
        // The pod's walls hold all round but at its door.
        foreach (var wall in new[] { new Vector2(14, 0), new Vector2(-14, 0), new Vector2(0, 14), new Vector2(10, -14), new Vector2(-10, -14) })
        {
            var cell = nav.Cell(Act1.Pod + wall);
            Assert.False(nav.IsFree(cell.X, cell.Y, false), $"the pod's wall at {wall} is open");
        }
    }
}
