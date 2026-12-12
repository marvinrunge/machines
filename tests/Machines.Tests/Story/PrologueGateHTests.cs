using System.Numerics;
using Machines.Import.Model;
using Machines.Sim;
using Machines.Sim.Story;
using Machines.Sim.World;
using Xunit.Abstractions;

namespace Machines.Tests.Story;

// Door H at the guard post (play test 2026-12-12, P-11, package 2.5: "wer zu spät ist, soll noch durchkommen, denn die Grunts
// brauchen manchmal ewig"): once the Locator is in the antechamber the computer's Grunts walk straight in, one still outside
// after Prologue.LateForH seconds is set down inside, and H shuts behind the whole trio; a person's Grunt and one lying down
// it waits for. Before, a Grunt following the sneaking way froze in the Thresher's beam or parked in H's frame, and H stood
// open for good.
public class PrologueGateHTests(ITestOutputHelper output)
{
    private static readonly Lazy<GameData> DataLoader = new(() => GameData.Load(RepoPaths.OriginalDataFolder()));

    private static readonly PlayerId Locator = new(0), Ike = new(4), Bob = new(5);

    /// <summary>Checkpoint 5 (Wache): the Thresher on his way to guard H, the Grunts at their wait places; Ike a person's or the computer's.</summary>
    private static GameWorld Chapter(PlayerKind ike = PlayerKind.Bot) =>
        MatchSetup.Create(DataLoader.Value, StoryOptions.Prologue, StoryOptions.Prologue, new PlayerTable([
            new PlayerSeat(Locator, Race.Red, PlayerKind.Human, "Host"),
            new PlayerSeat(Ike, Race.Red, ike, "Ike"),
            new PlayerSeat(Bob, Race.Red, PlayerKind.Bot, "Bob"),
            new PlayerSeat(PlayerId.Of(Race.Blue), Race.Blue, PlayerKind.Ai, "Ship")]), 3,
            new MatchOptions { Story = new StoryOptions { Checkpoint = 5 }, FogOfWar = false });

    private static void Place(Machine hero, Vector2 at)
    {
        hero.Position = at;
        hero.Path.Clear();
        hero.PathIndex = 0;
    }

    private static bool Past(GameWorld world, Machine hero) =>
        Prologue.PastH.Split(',').Any(zone => world.Deck!.Zone(zone)!.Contains(hero.Position));

    /// <summary>
    /// He comes to his post (the trio out of his sight meanwhile), H's panel is free and hacked, H opens; then the Grunts are
    /// set where the test wants them and the Locator into the antechamber. Returns the game time the Locator came in.
    /// </summary>
    private static float OpenH(GameWorld world, Vector2 ike, Vector2 bob)
    {
        var run = world.Story!;
        for (var i = 0; i < 90 * GameWorld.TicksPerSecond && run.Hacks.Locked.Contains("hack_h"); i++)
        {
            foreach (var seat in run.Seats)
                run.Stealth.Unseen.Add(seat.Value);
            world.Step();
        }
        Assert.DoesNotContain("hack_h", run.Hacks.Locked);
        foreach (var seat in run.Seats)
            run.Stealth.Unseen.Remove(seat.Value);
        Place(world.HeroOf(Ike)!, ike);
        Place(world.HeroOf(Bob)!, bob);
        run.Hacks.Done.Add("hack_h");
        world.Step();
        Assert.True(run.Director.Has("blast_door"));
        Assert.False(world.DoorClosed('H'));
        Place(world.HeroOf(Locator)!, new Vector2(190, 222));
        world.Step();
        Assert.True(run.Director.Has("antechamber"));
        return world.Time;
    }

    // The Grunts' wait places in the Nordgang, the north lane's west end, deck B's south lane, and deck A, a deck away.
    [Theory]
    [InlineData(158, 202, 232, 202, false)]
    [InlineData(130, 176, 136, 176, false)]
    [InlineData(130, 150, 250, 150, true)]
    [InlineData(140, 52, 250, 52, true)]
    public void The_computers_grunts_close_up_and_h_shuts_behind_all_three(float ikeX, float ikeY, float bobX, float bobY, bool late)
    {
        var world = Chapter();
        var run = world.Story!;
        var (ike, bob) = (world.HeroOf(Ike)!, world.HeroOf(Bob)!);
        var came = OpenH(world, new Vector2(ikeX, ikeY), new Vector2(bobX, bobY));
        var farthest = 0f;
        for (var i = 0; i < 60 * GameWorld.TicksPerSecond && !world.DoorClosed('H'); i++)
        {
            var (ikeWas, bobWas) = (ike.Position, bob.Position);
            world.Step();
            farthest = MathF.Max(farthest, MathF.Max(Vector2.Distance(ikeWas, ike.Position), Vector2.Distance(bobWas, bob.Position)));
        }
        var shut = world.Time - came;
        output.WriteLine($"H shut {shut:0.0} s after the Locator came in; Ike {ike.Position}, Bob {bob.Position}; the longest step {farthest:0.00} m");
        Assert.True(world.DoorClosed('H'), $"H still open after 60 s (Ike {ike.Position}, Bob {bob.Position})");
        // Nobody is locked out, and nobody was hurt on the way.
        Assert.All(run.Seats, seat => Assert.True(Past(world, world.HeroOf(seat)!), $"seat {seat.Value} is shut out at {world.HeroOf(seat)!.Position}"));
        Assert.All(run.Seats.Skip(1), seat => Assert.False(world.CompanionDown(seat)));
        if (late)
        {
            // Too far to walk in time: set down inside at the deadline, and H shuts as soon as its frame is free.
            Assert.InRange(shut, Prologue.LateForH, Prologue.LateForH + 3);
            Assert.True(farthest > 10, "no Grunt was brought in");
        }
        else
        {
            // Near enough: they walk all the way, and H does not wait for the deadline.
            Assert.True(shut < Prologue.LateForH, $"H shut only after {shut:0.0} s");
            Assert.True(farthest < 1, $"a Grunt jumped {farthest:0.0} m");
        }
        // The stealth is over with the slam, and the Grunts follow again.
        world.Step();
        Assert.True(run.Director.Has("h_shut"));
        Assert.DoesNotContain(StoryMarks.Stealth, run.Flags);
        Assert.All(run.Seats.Skip(1), seat => Assert.Equal((CompanionTask.None, CompanionOrder.Follow), (run.Crew.Of(seat).Task, run.Crew.Of(seat).Order)));
    }

    [Fact]
    public void A_grunt_left_waiting_by_a_valve_comes_in_too()
    {
        // The Locator's distraction at a valve leaves the Grunt on Wait where it banged: it did not follow through H before.
        var world = Chapter();
        var run = world.Story!;
        run.Crew.Of(Bob).Order = CompanionOrder.Wait;
        var came = OpenH(world, new Vector2(158, 202), new Vector2(221, 203));
        for (var i = 0; i < 60 * GameWorld.TicksPerSecond && !world.DoorClosed('H'); i++)
            world.Step();
        output.WriteLine($"H shut {world.Time - came:0.0} s after the Locator came in");
        Assert.True(world.DoorClosed('H'));
        Assert.True(world.Time - came < Prologue.LateForH);
        Assert.True(Past(world, world.HeroOf(Bob)!));
    }

    [Fact]
    public void H_waits_for_a_person_who_dawdles_and_does_not_move_their_grunt()
    {
        var world = Chapter(PlayerKind.Human);
        var run = world.Story!;
        var ike = world.HeroOf(Ike)!;
        Assert.False(world.StoryBotPlays(Ike));
        var came = OpenH(world, new Vector2(158, 202), new Vector2(232, 202));
        var stood = ike.Position;
        for (var i = 0; i < 3 * Prologue.LateForH * GameWorld.TicksPerSecond; i++)
            world.Step();
        // Bob is in, the deadline long past: H stands open for the person, who stands where they stood.
        Assert.True(Past(world, world.HeroOf(Bob)!));
        Assert.False(world.DoorClosed('H'));
        Assert.Equal(stood, ike.Position);
        Assert.Contains(StoryMarks.Stealth, run.Flags);
        // In at last: H shuts.
        Place(ike, new Vector2(186, 220));
        for (var i = 0; i < 2 * GameWorld.TicksPerSecond && !world.DoorClosed('H'); i++)
            world.Step();
        output.WriteLine($"H shut {world.Time - came:0.0} s after the Locator came in");
        Assert.True(world.DoorClosed('H'));
    }

    [Fact]
    public void H_waits_for_a_grunt_lying_down_outside_and_it_walks_in_once_put_together()
    {
        var world = Chapter();
        var (locator, bob) = (world.HeroOf(Locator)!, world.HeroOf(Bob)!);
        var came = OpenH(world, new Vector2(158, 202), new Vector2(215, 202));
        world.Damage(bob, 100000, Race.Blue, null, "BOLTER");
        world.Step();
        Assert.True(world.CompanionDown(Bob));
        var lies = bob.Position;
        for (var i = 0; i < 2 * Prologue.LateForH * GameWorld.TicksPerSecond; i++)
            world.Step();
        // Past the deadline it lies where it fell, and H stands open: nobody is left behind.
        Assert.False(world.DoorClosed('H'));
        Assert.True(Vector2.Distance(lies, bob.Position) < 0.5f, $"the downed Grunt was moved to {bob.Position}");
        // The Locator goes out, puts it together and goes back in: the Grunt walks in by itself and H shuts.
        Place(locator, bob.Position + new Vector2(-(bob.Radius + locator.Radius + 1), 0));
        world.Issue(new StoryUseCommand(Race.Red, GameWorld.SeatTarget + Bob.Value));
        for (var i = 0; i < (GameWorld.ReviveSeconds + 1) * GameWorld.TicksPerSecond && world.CompanionDown(Bob); i++)
            world.Step();
        world.Issue(new StoryUseCommand(Race.Red, GameWorld.SeatTarget + Bob.Value, Held: false));
        Assert.False(world.CompanionDown(Bob));
        Place(locator, new Vector2(190, 222));
        var up = world.Time;
        for (var i = 0; i < 30 * GameWorld.TicksPerSecond && !world.DoorClosed('H'); i++)
            world.Step();
        output.WriteLine($"H shut {world.Time - up:0.0} s after Bob was up, {world.Time - came:0.0} s after the Locator first came in");
        Assert.True(world.DoorClosed('H'));
        Assert.True(Past(world, bob));
    }
}
