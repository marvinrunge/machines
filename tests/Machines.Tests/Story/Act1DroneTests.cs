using System.Numerics;
using Machines.Game;
using Machines.Import.Model;
using Machines.Sim;
using Machines.Sim.Story;
using Machines.Sim.World;

namespace Machines.Tests.Story;

/// <summary>
/// The camera drone (Act1.Drone.cs; play test 2026-12-12, A1-38, decision E3): it lies in the debris before the pod from
/// act 1's first morning and not at night; the Locator takes it with Use, and from then on the story lets its heroes be
/// seen from behind on the crash planet's open ground (StoryMarks.ThirdPerson), but not within the pod. Taken, it is one of
/// the story's finds, so a checkpoint started again and act 2 have it, and the tomb carries it through in first person.
/// </summary>
public class Act1DroneTests
{
    private static readonly Lazy<GameData> DataLoader = new(() => GameData.Load(RepoPaths.OriginalDataFolder()));

    private static GameWorld Act(int checkpoint, IReadOnlyList<string>? salvage = null, string chapter = StoryOptions.Act1) =>
        MatchSetup.Create(DataLoader.Value, StoryOptions.ScenarioOf(chapter), StoryOptions.PlanetOf(chapter),
            new Dictionary<Race, Controller> { [Race.Red] = Controller.Player, [Race.Blue] = Controller.Ai }, 5,
            new MatchOptions { Story = new StoryOptions { Chapter = chapter, Checkpoint = checkpoint, Salvage = salvage ?? [] }, FogOfWar = false });

    private static List<GameEvent> Run(GameWorld world, float seconds)
    {
        var events = new List<GameEvent>();
        for (var i = 0; i < seconds * GameWorld.TicksPerSecond; i++)
        {
            world.Step();
            events.AddRange(world.Events);
        }
        return events;
    }

    /// <summary>The Locator set down by the drone, holding Use on it until it is taken; the world's events meanwhile.</summary>
    private static List<GameEvent> Take(GameWorld world)
    {
        var locator = world.HeroOf(world.Story!.Locator)!;
        locator.Position = Act1.Drone + new Vector2(0, 3);
        locator.Path.Clear();
        world.Issue(new StoryUseCommand(Race.Red, StoryField.Target + Act1.DroneSpot));
        var events = Run(world, Act1.DroneSeconds + 0.5f);
        world.Issue(new StoryUseCommand(Race.Red, StoryField.Target + Act1.DroneSpot, Held: false));
        events.AddRange(Run(world, 0.5f));
        return events;
    }

    [Fact]
    public void The_drone_lies_in_the_debris_from_the_morning_and_not_at_night()
    {
        foreach (var night in new[] { 0, 1, 2 })
        {
            var dark = Act(night);
            Run(dark, 3);
            Assert.False(dark.Story!.Field.Spots.ContainsKey(Act1.DroneSpot), $"checkpoint {night}");
            Assert.False(StoryMarks.ThirdPersonUnlocked(dark.Story), $"checkpoint {night}");
        }
        foreach (var day in new[] { 3, 4 })
        {
            var world = Act(day);
            Run(world, 2);
            var spot = Assert.Contains(Act1.DroneSpot, (IDictionary<string, StorySpot>)world.Story!.Field.Spots);
            Assert.Equal(Act1.Drone, spot.At);
            // Not yet: lying there it lets nothing.
            Assert.False(StoryMarks.ThirdPersonUnlocked(world.Story));
        }
    }

    [Fact]
    public void The_drone_lies_near_the_pod_on_free_ground_and_before_the_trio_in_the_morning()
    {
        var world = Act(3);
        var nav = world.Nav;
        var cell = nav.Cell(Act1.Drone);
        var home = nav.Cell(Act1.MorningSpawns[0].At);
        Assert.True(nav.IsFree(cell.X, cell.Y, false));
        Assert.Equal(nav.Region(home.X, home.Y, false), nav.Region(cell.X, cell.Y, false));
        Assert.False(Act1.InPod(Act1.Drone));
        var (from, angle) = Act1.MorningSpawns[0];
        var to = Act1.Drone - from;
        Assert.InRange(to.Length(), 30, 90);
        // Within the picture as the trio looks in the morning (a view of 70 degrees: 35 to either side).
        var off = MathF.Abs(MathF.Atan2(to.Y, to.X) * 180 / MathF.PI - angle);
        Assert.True(off < 30, $"{off:0} degrees off the morning's look");
        // Apart from every other spot of the ground round the pod, so the look takes one of them.
        Assert.All(Act1.Cells, c => Assert.True(Vector2.Distance(c.At, Act1.Drone) > 20));
        Assert.All(Act2.Sites, s => Assert.True(Vector2.Distance(s.At, Act1.Drone) > 20, s.Name));
    }

    [Fact]
    public void Taking_the_drone_keeps_it_lets_the_view_from_behind_and_says_so()
    {
        var world = Act(3);
        Run(world, 2);
        var run = world.Story!;
        var before = run.Fingerprint();

        var events = Take(world);

        Assert.Contains(Act1.DroneKept, run.Salvage);
        Assert.True(Act1.HasDrone(run));
        Assert.True(StoryMarks.ThirdPersonUnlocked(run));
        Assert.True(ChaseCamera.Allowed(run));
        Assert.False(run.Field.Spots.ContainsKey(Act1.DroneSpot));
        Assert.Contains(events, e => e.Kind == GameEventKind.StoryCue && e.Detail == "kept " + Act1.DroneKept);
        Assert.Contains(events, e => e.Kind == GameEventKind.StoryCue && e.Detail == "hint drone");
        Assert.Single(events, e => e.Kind == GameEventKind.StoryLine && e.Detail == Act1.DroneLine);
        Assert.NotEqual(before, run.Fingerprint());
        // It does not come back, and is not taken twice.
        var later = Run(world, 5);
        Assert.False(run.Field.Spots.ContainsKey(Act1.DroneSpot));
        Assert.DoesNotContain(later, e => e.Kind == GameEventKind.StoryLine && e.Detail == Act1.DroneLine);
        // The quest log's side goal.
        var goal = StoryLog.Of(run).Single(g => g.Title == "Camera drone");
        Assert.True(goal.Done && goal.Side);
    }

    [Fact]
    public void The_fingerprint_tells_a_run_with_the_drone_from_one_without()
    {
        var without = Act(3);
        var with = Act(3, [Act1.DroneKept]);
        Assert.NotEqual(without.Story!.Fingerprint(), with.Story!.Fingerprint());
        Run(without, 2);
        Run(with, 2);
        Assert.NotEqual(without.Story.Fingerprint(), with.Story.Fingerprint());
        // The same run twice is the same.
        var again = Act(3, [Act1.DroneKept]);
        Run(again, 2);
        Assert.Equal(with.Story.Fingerprint(), again.Story!.Fingerprint());
    }

    [Fact]
    public void A_checkpoint_started_again_with_the_drone_kept_has_it_and_no_second_one_lies_there()
    {
        // The host's save keeps the find at once (the view's "kept"), and the next start's options carry it.
        foreach (var checkpoint in new[] { 3, 4 })
        {
            var world = Act(checkpoint, [Act1.DroneKept]);
            var events = Run(world, 3);
            var run = world.Story!;
            Assert.True(StoryMarks.ThirdPersonUnlocked(run), $"checkpoint {checkpoint}");
            Assert.False(run.Field.Spots.ContainsKey(Act1.DroneSpot), $"checkpoint {checkpoint}");
            Assert.DoesNotContain(events, e => e.Kind == GameEventKind.StoryLine && e.Detail == Act1.DroneLine);
            Assert.DoesNotContain(events, e => e.Kind == GameEventKind.StoryCue && e.Detail == "hint drone");
        }
    }

    [Fact]
    public void Act_2_has_the_drone_kept_and_offers_it_where_act_1_left_it_lying()
    {
        var kept = Act(0, [Act1.DroneKept], StoryOptions.Act2);
        Run(kept, 2);
        Assert.True(StoryMarks.ThirdPersonUnlocked(kept.Story!));
        Assert.False(kept.Story!.Field.Spots.ContainsKey(Act1.DroneSpot));

        foreach (var checkpoint in new[] { 0, 2 })
        {
            var left = Act(checkpoint, chapter: StoryOptions.Act2);
            Run(left, 2);
            Assert.False(StoryMarks.ThirdPersonUnlocked(left.Story!), $"checkpoint {checkpoint}");
            Assert.True(left.Story!.Field.Spots.ContainsKey(Act1.DroneSpot), $"checkpoint {checkpoint}");
            Take(left);
            Assert.True(StoryMarks.ThirdPersonUnlocked(left.Story), $"checkpoint {checkpoint}");
            Assert.Contains(Act1.DroneKept, left.Story.Salvage);
        }
    }

    [Fact]
    public void The_tomb_carries_the_drone_through_in_first_person()
    {
        var world = MatchSetup.Create(DataLoader.Value, StoryOptions.Tomb, StoryOptions.Tomb,
            new Dictionary<Race, Controller> { [Race.Red] = Controller.Player, [Race.Blue] = Controller.Ai }, 5,
            new MatchOptions { Story = new StoryOptions { Chapter = StoryOptions.Tomb, Salvage = [Act1.DroneKept] }, FogOfWar = false });
        Run(world, 1);
        Assert.True(Act1.HasDrone(world.Story!));
        Assert.False(StoryMarks.ThirdPersonUnlocked(world.Story!));
        Assert.False(ChaseCamera.Allowed(world.Story));
    }

    [Fact]
    public void The_drone_flies_behind_a_hero_on_open_ground_and_waits_outside_the_pod()
    {
        var world = Act(3, [Act1.DroneKept]);
        var run = world.Story!;
        Assert.True(Act1.DroneFlies(run, Act1.DoorOutside));
        Assert.True(ChaseCamera.Allowed(run, Act1.MorningSpawns[0].At));
        Assert.False(Act1.DroneFlies(run, Act1.Pod));
        Assert.False(ChaseCamera.Allowed(run, Act1.Spawns[0].At));
        // Without the drone nowhere; and a match that is no story is not asked.
        var without = Act(3).Story!;
        Assert.False(Act1.DroneFlies(without, Act1.DoorOutside));
        Assert.False(ChaseCamera.Allowed(without, Act1.DoorOutside));
        Assert.True(ChaseCamera.Allowed(null, Act1.Pod));
    }
}
