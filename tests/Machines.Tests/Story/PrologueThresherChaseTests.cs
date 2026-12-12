using System.Numerics;
using Machines.Game;
using Machines.Import.Model;
using Machines.Sim;
using Machines.Sim.Story;
using Machines.Sim.World;
using Xunit.Abstractions;

namespace Machines.Tests.Story;

// The Thresher's chase (play test 2026-12-12, P-10, package 0.4). The tester was spotted on the maintenance deck, stepped
// aside into a gap of the clamp row, put his lamp out and stood behind a gantry: the Thresher never came, swept back and
// forth at the gap's mouth and went back to his round. "Maybe a few lanes are too narrow for him by the program, but not at
// all to the eye": hunting, and in the search after a hunt, he follows wherever he visibly fits. Held here for every hiding
// place of deck B and deck A: spotted within 20 m, lamp off, off to the place; within 45 s he has hit the Locator there or
// stands within touch of it, he never stands 8 s in a hunt or search without firing, and afterwards he is back on his round
// at his own size. What is visibly too narrow for him (a 3-m duct, the 6-m Gasse, the 8-m E-Nische) stays out of his body's
// reach. At gate H he keeps his guard, and once H is open he keeps his own size and stays before it.
public class PrologueThresherChaseTests(ITestOutputHelper output)
{
    private static readonly Lazy<GameData> DataLoader = new(() => GameData.Load(RepoPaths.OriginalDataFolder()));

    private static GameWorld Chapter(int checkpoint) =>
        MatchSetup.Create(DataLoader.Value, StoryOptions.Prologue, StoryOptions.Prologue,
            new Dictionary<Race, Controller> { [Race.Red] = Controller.Player, [Race.Blue] = Controller.Ai }, 3,
            new MatchOptions { Story = new StoryOptions { Checkpoint = checkpoint, Entry = checkpoint == 1 ? Prologue.PastThePass : "" }, FogOfWar = false });

    private static Machine Thresher(GameWorld world) => world.Story!.Director.Of(world, Prologue.ThresherRole).Single();

    /// <summary>Within so many metres he is spotted, and within so many seconds of that he must have caught the Locator at its place.</summary>
    private const float SpottedWithin = 20, CaughtWithin = 45;

    /// <summary>He never stands so many seconds in a hunt or search without firing (no <see cref="Step"/> metres of way).</summary>
    private const float StandsAtMost = 8, Step = 2;

    /// <summary>His touch on a still, dark Locator (StorySight.Touch × TouchScale), to which the Locator's radius is added.</summary>
    private const float Touch = StorySight.Touch * StorySight.TouchScale;

    /// <summary>
    /// The hiding places: the deck, a name, where the Locator stands in the lane when he spots it, where it hides, and whether
    /// the place is visibly too narrow for him (then his body stays out of it; everywhere else he catches the Locator).
    /// </summary>
    public static IEnumerable<object[]> Places()
    {
        // Deck B (checkpoint 4, his round "b"): the lane north of the island at y 168 to 183, row B's gantries north of it with
        // 10-m gaps (B2, B3, B7 and B8 hold a machine in their clamp), the 12-m Nordgang behind the row.
        foreach (var g in new[] { 160, 174, 188, 202, 216, 230 })
            yield return ["B", $"the Nordgang behind the gantry at {g}", g + 2f, 181f, g + 2f, 199f, false];
        foreach (var (g0, gap) in new[] { (164, "B3, beside its TechBoy"), (178, "B4"), (192, "B5"), (206, "B6") })
        {
            yield return ["B", $"the west side of gap {gap}", g0 + 5f, 181f, g0 + 1.3f, 192f, false];
            yield return ["B", $"the east side of gap {gap}", g0 + 5f, 181f, g0 + 8.7f, 192f, false];
        }
        // Past a Grunt in its clamp the Locator does not get: the gap's mouth beside it is as far as it goes.
        foreach (var (g0, gap) in new[] { (150, "B2"), (220, "B7"), (234, "B8") })
        {
            yield return ["B", $"the west side of gap {gap}'s mouth, before its Grunt", g0 + 5f, 181f, g0 + 1.3f, 186f, false];
            yield return ["B", $"the east side of gap {gap}'s mouth, before its Grunt", g0 + 5f, 181f, g0 + 8.7f, 186f, false];
        }
        // The Grunts' wait places, by the nearest open gap and along the Nordgang.
        yield return ["B", "the Grunts' wait place wait_w", 183f, 181f, 158f, 202f, false];
        yield return ["B", "the Grunts' wait place wait_c", 197f, 181f, 207f, 199f, false];
        yield return ["B", "the Grunts' wait place wait_o", 211f, 181f, 232f, 202f, false];
        yield return ["B", "the island's 6-m Gasse", 185f, 172f, 185f, 163f, true];
        yield return ["B", "the island's 3-m crawl duct", 216f, 172f, 216f, 162f, true];

        // Deck A (checkpoint 1 past the pass, his round "a"): the lane at y 44 to 59, the north row's 10-m bays (n2, n4, n6 and
        // n7 empty, the scare Grunt in n5), the 8-m Graben behind it (a stack stands in it behind the gantry at 216), the south
        // row's bays (a machine in each: he does not get into the row, and the 8-m strip behind it is out of his body's reach).
        foreach (var (b0, bay) in new[] { (150, "n2"), (178, "n4"), (206, "n6"), (220, "n7"), (192, "n5, beside its Grunt") })
            yield return ["A", $"the west side of bay {bay}", b0 + 5f, 58f, b0 + 1.3f, 66f, false];
        foreach (var g in new[] { 146, 188, 202, 230, 244 })
            yield return ["A", $"the Graben behind the gantry at {g}", g + (g == 146 ? 9f : -5f), 58f, g + 2f, 76f, false];
        yield return ["A", "the E-Nische's hiding place hide_e", 211f, 58f, 219f, 88f, true];
        yield return ["A", "the west side of bay s6, beside its Grunt", 211f, 45f, 207.3f, 38f, false];
        foreach (var g in new[] { 160, 188, 216, 244 })
            yield return ["A", $"the south strip behind the gantry at {g}", g - 5f, 45f, g + 2f, 27f, true];
    }

    [Theory]
    [MemberData(nameof(Places))]
    public void Spotted_close_by_he_follows_the_Locator_to_where_it_hides(string deck, string place, float sx, float sy, float hx, float hy, bool narrow)
    {
        var world = Chapter(deck == "A" ? 1 : 4);
        var run = world.Story!;
        var thresher = Thresher(world);
        var locator = world.HeroOf(run.Locator)!;
        var hide = new Vector2(hx, hy);
        // The Grunts wait where they are, out of his sight for the whole of it (deck B's off his lane).
        for (var seat = 1; seat < run.Seats.Count; seat++)
        {
            run.Crew.Of(run.Seats[seat]).Order = CompanionOrder.Wait;
            if (deck == "B")
                Put(world.HeroOf(run.Seats[seat])!, new Vector2(236, 100 + 6 * seat));
        }
        Put(locator, new Vector2(sx, sy));
        world.Issue(new DriveCommand(Race.Red, locator.Id, Driving: true));
        // He comes along his lane on his round, 17 m off, the Locator's lamp lit ahead of him.
        var lane = deck == "A" ? 52f : 176f;
        Put(thresher, new Vector2(sx - 17, lane));
        world.StoryRound(thresher, deck == "A" ? "a" : "b", thresher.Position.X < (deck == "A" ? 198 : 190) ? 1 : 2);

        var watch = new Stand(world, thresher);
        var spottedAt = -1f;
        for (var i = 0; i < 40 * GameWorld.TicksPerSecond && spottedAt < 0; i++)
        {
            Unseen(run, from: 1);
            world.Step();
            watch.Tick();
            if (thresher.Order is AttackOrder attack && attack.Target == locator.Id)
                spottedAt = world.Time;
        }
        Assert.True(spottedAt >= 0, $"he never spotted the Locator (he at {thresher.Position}, {thresher.Order.GetType().Name})");
        var spottedFrom = Vector2.Distance(thresher.Position, locator.Position);
        Assert.True(spottedFrom <= SpottedWithin, $"spotted from {spottedFrom:0.0} m");

        // Lamp off, and off to the hiding place.
        world.Issue(new StoryLampCommand(Race.Red, false));
        var path = world.Nav.FindPath(locator.Position, hide, GameWorld.MobilityOf(locator));
        var (next, arrivedAt, hitAt, touchAt, nearest) = (0, -1f, -1f, -1f, float.MaxValue);
        while (world.Time < spottedAt + CaughtWithin && !run.Over && !locator.IsDead && (hitAt < 0 || narrow))
        {
            Unseen(run, from: 1);
            if (arrivedAt < 0)
            {
                while (next < path.Count - 1 && Vector2.Distance(locator.Position, path[next]) < 1.2f)
                    next++;
                if (Vector2.Distance(locator.Position, hide) < 1.2f || next >= path.Count)
                {
                    arrivedAt = world.Time;
                    world.Issue(new DriveCommand(Race.Red, locator.Id, Driving: true));
                }
                else
                    Steer(world, locator, path[next]);
            }
            var before = locator.HitPoints;
            world.Step();
            watch.Tick();
            var distance = Vector2.Distance(thresher.Position, locator.Position);
            if (arrivedAt >= 0)
            {
                nearest = MathF.Min(nearest, distance);
                if (hitAt < 0 && (locator.HitPoints < before || locator.IsDead))
                    hitAt = world.Time;
                if (touchAt < 0 && distance <= Touch + locator.Radius && world.StorySeekerOf(thresher.Id)!.Sees.Contains(locator.Id))
                    touchAt = world.Time;
            }
            // The test's Locator takes every hit and goes on, so that the chase is seen to its end.
            if (!locator.IsDead)
                locator.HitPoints = locator.MaxHitPoints;
        }
        Assert.True(arrivedAt >= 0, $"the Locator never got to {place} (it is at {locator.Position})");

        // The Locator is gone (off the deck, out of his sight for good): he searches, calms down, and takes up his round at
        // his own size.
        Put(locator, new Vector2(30, 74));
        world.Issue(new DriveCommand(Race.Red, locator.Id, Driving: true));
        var goneAt = world.Time;
        var backAt = -1f;
        for (var i = 0; i < 150 * GameWorld.TicksPerSecond && backAt < 0 && !run.Over; i++)
        {
            Unseen(run, from: 0);
            world.Step();
            watch.Tick();
            if (thresher.Order is PatrolOrder && thresher.Squeeze is null && world.StoryChaseOf(thresher) is null)
                backAt = world.Time;
        }

        string After(float at) => at < 0 ? "never" : $"{at - spottedAt:0.0} s";
        output.WriteLine($"{deck}: {place}: spotted from {spottedFrom:0.0} m; the Locator there after {After(arrivedAt)}; hit after {After(hitAt)}, in touch after {After(touchAt)}; "
            + $"nearest {nearest:0.0} m; longest stand {watch.Longest:0.0} s; back on his round {(backAt < 0 ? "never" : $"{backAt - goneAt:0.0} s after it was gone")}");

        if (narrow)
            // His body stays out: never nearer than his own and the Locator's radius and a metre between them.
            Assert.True(nearest > thresher.Radius + locator.Radius + 1, $"he got within {nearest:0.0} m of the Locator in {place}");
        else
            Assert.True(hitAt >= 0 || touchAt >= 0, $"within {CaughtWithin} s he neither hit the Locator in {place} nor stood within touch of it (nearest {nearest:0.0} m, he at {thresher.Position})");
        Assert.True(watch.Longest <= StandsAtMost, $"he stood {watch.Longest:0.0} s at {watch.LongestAt} in a hunt or search without firing");
        Assert.True(backAt >= 0, $"he did not take up his round at his own size again (he at {thresher.Position}, {thresher.Order.GetType().Name}, squeeze {thresher.Squeeze})");
        // His own size stands where he is.
        Assert.True(world.Nav.IsFree(thresher.Position, GameWorld.MobilityOf(thresher)), $"back on his round he stands at {thresher.Position}, where his size does not fit");
    }

    [Fact]
    public void At_gate_H_he_chases_from_his_guard_and_comes_back_to_it_and_with_H_open_he_keeps_his_own_size()
    {
        var world = Chapter(5);
        var run = world.Story!;
        var thresher = Thresher(world);
        var locator = world.HeroOf(run.Locator)!;
        // Bob bangs his valve on his own a minute after his offer, which draws him off his post: not here.
        run.Director.Fired["auto_bang"] = 0;
        var post = StoryMarks.Locate(world.Deck, "guard_h")!.Value;
        for (var seat = 1; seat < run.Seats.Count; seat++)
            run.Crew.Of(run.Seats[seat]).Order = CompanionOrder.Wait;
        var hits = 0;
        void Run(float seconds, int unseenFrom, Func<bool>? until = null)
        {
            for (var i = 0; i < seconds * GameWorld.TicksPerSecond && until?.Invoke() != true && !run.Over; i++)
            {
                Unseen(run, unseenFrom);
                var before = locator.HitPoints;
                world.Step();
                if (locator.HitPoints < before)
                    hits++;
                if (!locator.IsDead)
                    locator.HitPoints = locator.MaxHitPoints;
                // Wherever the chase takes him, never through H into the antechamber (H's sill lies at y 208).
                Assert.True(thresher.Position.Y < 206, $"he is at {thresher.Position}, in gate H");
            }
        }

        // Unspotted he holds his post, at his own size.
        Run(60, 0, () => Vector2.Distance(thresher.Position, post) < 1.5f && thresher.Order is not MoveOrder);
        Run(20, 0);
        Assert.True(Vector2.Distance(thresher.Position, post) < 2, $"unspotted he left his post for {thresher.Position}");
        Assert.Null(thresher.Squeeze);

        // The Locator in the Nordgang before gap B5 with its lamp lit: he sees it from his post and hunts it.
        Put(locator, new Vector2(197, 200));
        world.Issue(new DriveCommand(Race.Red, locator.Id, Driving: true));
        world.Issue(new StoryLampCommand(Race.Red, true));
        Run(20, 1, () => thresher.Order is AttackOrder);
        Assert.IsType<AttackOrder>(thresher.Order);
        // Lamp off and behind the gantry west of the gap, out of his line: he comes into the gap after it, and hits it there
        // or stands within touch of it.
        Put(locator, new Vector2(189.5f, 201));
        world.Issue(new StoryLampCommand(Race.Red, false));
        var spottedAt = world.Time;
        var (north, touched) = (0f, false);
        hits = 0;
        Run(CaughtWithin, 1, () =>
        {
            north = MathF.Max(north, thresher.Position.Y);
            touched = Vector2.Distance(thresher.Position, locator.Position) <= Touch + locator.Radius && world.StorySeekerOf(thresher.Id)!.Sees.Contains(locator.Id);
            return touched || hits > 0;
        });
        output.WriteLine($"from his post he got to y {north:0.0} and {(touched ? "within touch" : hits > 0 ? "hit it" : "lost it")} after {world.Time - spottedAt:0.0} s ({thresher.Order.GetType().Name}, squeeze {thresher.Squeeze})");
        Assert.True(touched || hits > 0, $"he did not get the Locator behind the gantry (he at {thresher.Position}, furthest north y {north:0.0})");
        Assert.True(north > 184, $"he did not come into gap B5 after the Locator (furthest north y {north:0.0})");

        // It is gone: he calms down and stands his post again, at his own size.
        Put(locator, new Vector2(30, 74));
        Run(120, 0, () => thresher.Squeeze is null && world.StoryChaseOf(thresher) is null && thresher.Order is IdleOrder && Vector2.Distance(thresher.Position, post) < 2);
        Assert.Null(thresher.Squeeze);
        Assert.True(Vector2.Distance(thresher.Position, post) < 2, $"after the chase he stands at {thresher.Position} ({thresher.Order.GetType().Name}), not at his post");

        // The blast door opens (the beat blast_door sets StoryMarks.OwnSize): from now on he hunts at his own size, and the
        // row is shut to him as it always was.
        Assert.Contains(Prologue.Script.Single(beat => beat.Name == "blast_door").Then, action => action is Then.Flag { Name: StoryMarks.OwnSize, On: true });
        run.Flags.Add(StoryMarks.OwnSize);
        Put(locator, new Vector2(197, 200));
        world.Issue(new StoryLampCommand(Race.Red, true));
        var hunted = false;
        Run(30, 1, () =>
        {
            hunted |= thresher.Order is AttackOrder;
            Assert.Null(thresher.Squeeze);
            Assert.True(thresher.Position.Y < 186, $"with H open he went into the row, to {thresher.Position}");
            return false;
        });
        Assert.True(hunted, "with H open he did not hunt the Locator he sees in the Nordgang");
    }

    [Fact]
    public void A_Locator_he_sees_where_he_can_neither_get_nor_fire_does_not_hold_him_in_one_place()
    {
        // The Leitstand (A1) lies behind a grate and a row of consoles: his 9-m eye looks over both, his guns do not reach
        // behind the consoles, and the room is no place of his. A Locator lit in there he hunted to the nearest place of his
        // lane and stood there for as long as it stayed. Now his watchdog moves him on, from place to place.
        var world = Chapter(1);
        var run = world.Story!;
        var thresher = Thresher(world);
        var locator = world.HeroOf(run.Locator)!;
        for (var seat = 1; seat < run.Seats.Count; seat++)
            run.Crew.Of(run.Seats[seat]).Order = CompanionOrder.Wait;
        Put(locator, new Vector2(108, 52));
        world.Issue(new DriveCommand(Race.Red, locator.Id, Driving: true));
        world.Issue(new StoryLampCommand(Race.Red, true));
        Put(thresher, new Vector2(160, 52));
        world.StoryRound(thresher, "a", 0);
        var watch = new Stand(world, thresher);
        var (hunted, places, nearest) = (0f, new List<Vector2>(), float.MaxValue);
        for (var i = 0; i < 90 * GameWorld.TicksPerSecond && !run.Over; i++)
        {
            Unseen(run, from: 1);
            world.Step();
            watch.Tick();
            locator.HitPoints = locator.MaxHitPoints;
            if (thresher.Order is not (AttackOrder or SearchOrder { Chase: true }))
                continue;
            hunted += GameWorld.Dt;
            nearest = MathF.Min(nearest, Vector2.Distance(thresher.Position, locator.Position));
            if (places.TrueForAll(place => Vector2.Distance(place, thresher.Position) > StorySight.LookApart / 2))
                places.Add(thresher.Position);
        }
        output.WriteLine($"hunting or searching {hunted:0.0} s of 90, longest stand {watch.Longest:0.0} s at {watch.LongestAt}, nearest {nearest:0.0} m, about {places.Count} places");
        Assert.True(hunted > 30, $"he hunted or searched only {hunted:0.0} s for the Locator lit in the Leitstand");
        Assert.True(watch.Longest <= StandsAtMost, $"he stood {watch.Longest:0.0} s at {watch.LongestAt} in a hunt or search without firing");
        Assert.True(places.Count >= 3, $"he looked from {places.Count} places only");
        // The Leitstand stays out of his body's reach.
        Assert.True(nearest > thresher.Radius + locator.Radius + 1, $"he got within {nearest:0.0} m of the Locator in the Leitstand");
    }

    /// <summary>Sets a machine down somewhere, with no way left to go.</summary>
    private static void Put(Machine machine, Vector2 at)
    {
        machine.Position = at;
        machine.Path.Clear();
        machine.PathIndex = 0;
    }

    /// <summary>Keeps the seats from <paramref name="from"/> on out of his sight this tick (the director's offscreen grace).</summary>
    private static void Unseen(StoryRun run, int from)
    {
        run.Stealth.Unseen.Clear();
        for (var seat = from; seat < run.Seats.Count; seat++)
            run.Stealth.Unseen.Add(run.Seats[seat].Value);
    }

    /// <summary>Drives the Locator towards a point as a player would.</summary>
    private static void Steer(GameWorld world, Machine hero, Vector2 to)
    {
        var way = to - hero.Position;
        var off = MathF.Atan2(way.Y, way.X) - hero.Facing;
        off = MathF.Atan2(MathF.Sin(off), MathF.Cos(off));
        world.Issue(new DriveCommand(Race.Red, hero.Id, Driving: true, Forward: MathF.Abs(off) < 0.6f ? 1 : 0.2f, Turn: Math.Clamp(off * 2, -1, 1)));
    }

    /// <summary>How long he stands at most in a hunt of the trio or the search after it without firing.</summary>
    private sealed class Stand(GameWorld world, Machine thresher)
    {
        private Vector2 _at = thresher.Position;
        private float _since = world.Time;

        public float Longest { get; private set; }
        public Vector2 LongestAt { get; private set; }

        public void Tick()
        {
            var chasing = thresher.Order is AttackOrder or SearchOrder { Chase: true };
            var fired = world.Events.Any(e => e.Kind == GameEventKind.Fired && e.Actor == thresher.Id);
            if (!chasing || fired || Vector2.Distance(thresher.Position, _at) > Step)
                (_at, _since) = (thresher.Position, world.Time);
            else if (world.Time - _since > Longest)
                (Longest, LongestAt) = (world.Time - _since, thresher.Position);
        }
    }
}
