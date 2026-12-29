using System.Numerics;
using Machines.Sim;
using Machines.Sim.Story;
using Machines.Sim.World;
using Xunit.Abstractions;

namespace Machines.Tests.Story;

// The armoury's shooters and the scrap in the room (play test 2026-12-12, P-13, package 2.6: "die Gegner sind zu dumm zum
// Treffen, sobald etwas Schrott vor ihnen liegt"). A wave unit that hunts one of the trio and has no line of fire (a cover
// block, a crate or one of its own in the way) goes to the nearest place it has one from, instead of closing in on a ring
// round its mark whatever stands between; and its line starts at its gun, which Old Iron carries above the room's scrap.
public class PrologueLineOfFireTests(ITestOutputHelper output)
{
    /// <summary>East of the cover block in the middle of the armoury (x 452 to 458, y 240 to 244), close behind it: as near as the Locator's body stands free.</summary>
    private static readonly Vector2 Behind = new(460.75f, 242);

    private static void Put(Machine machine, Vector2 at, float? facing = null)
    {
        machine.Position = at;
        machine.Path.Clear();
        machine.PathIndex = 0;
        if (facing is { } angle)
            machine.Facing = angle;
    }

    /// <summary>
    /// The Locator held at a place as one who stays behind the scrap and fires at what comes into its line: nobody drives it
    /// here, and left to itself it would go for what it sees.
    /// </summary>
    private static void Hold(Machine locator, Vector2 at)
    {
        Put(locator, at);
        locator.Order = new StandGroundOrder();
    }

    /// <summary>The armoury sealed and its first batch on its way in, the modelled player doing nothing.</summary>
    private static ArmouryPlay Fight(int checkpoint = 8, int wave = 1)
    {
        var play = new ArmouryPlay(checkpoint) { Fire = wave > 1 ? 30 : 0, Works = wave > 1 };
        if (checkpoint == 8)
            play.Seal();
        Assert.True(play.Until(() => play.Waves.Wave == wave && play.Waves.Fighting, 900, play: wave > 1));
        (play.Fire, play.Works) = (0, false);
        return play;
    }

    /// <summary>The batch's Bolters that hunt the Locator now, the Locator standing in the open before door R until <paramref name="count"/> do.</summary>
    private static List<Machine> Hunters(ArmouryPlay play, int count)
    {
        var world = play.World;
        var locator = play.Hero(0);
        List<Machine> Hunting() => [.. play.Waves.Foes.Where(f => f.Value.Kind == StoryWaveKind.Bolter).Select(f => world.Find<Machine>(f.Key))
            .Where(m => m is { IsDead: false, Order: AttackOrder attack } && attack.Target == locator.Id).Select(m => m!)];
        for (var i = 0; i < 60 * GameWorld.TicksPerSecond && Hunting().Count < count; i++)
        {
            Put(locator, new Vector2(446, 246.5f));
            Hide(play);
            locator.HitPoints = locator.MaxHitPoints;
            world.Step();
        }
        var hunters = Hunting();
        Assert.True(hunters.Count >= count, $"only {hunters.Count} Bolters hunt the Locator");
        return hunters;
    }

    /// <summary>The Grunts out of the fight, behind the block in the room's far corner, and whole.</summary>
    private static void Hide(ArmouryPlay play)
    {
        Put(play.Hero(1), new Vector2(474.5f, 253));
        Put(play.Hero(2), new Vector2(474.5f, 256));
        play.Hero(1).HitPoints = play.Hero(1).MaxHitPoints;
        play.Hero(2).HitPoints = play.Hero(2).MaxHitPoints;
    }

    /// <summary>
    /// Steps with the Locator held where it stands: when each shooter first had a clear line, when the Locator was first hit,
    /// and the longest a shooter stood without a line, neither driving nor turning, all in seconds (-1: never).
    /// </summary>
    private (float Line, float Hit, float Stood) Watch(ArmouryPlay play, IReadOnlyList<Machine> shooters, float seconds)
    {
        var world = play.World;
        var locator = play.Hero(0);
        var at = locator.Position;
        var start = world.Time;
        var (line, hit, stood) = (-1f, -1f, 0f);
        var had = new HashSet<int>();
        var still = new Dictionary<int, float>();
        for (var i = 0; i < seconds * GameWorld.TicksPerSecond; i++)
        {
            var was = shooters.ToDictionary(s => s.Id, s => (s.Position, s.Facing));
            Hold(locator, at);
            Hide(play);
            var hp = locator.HitPoints = locator.MaxHitPoints;
            world.Step();
            Assert.True(Vector2.Distance(locator.Position, at) < 0.05f, $"the Locator does not stand free at {at}");
            if (locator.HitPoints < hp && hit < 0)
                hit = world.Time - start;
            foreach (var shooter in shooters.Where(s => !s.IsDead))
            {
                var clear = world.ClearShot(shooter, locator);
                if (clear && had.Add(shooter.Id) && had.Count == shooters.Count)
                    line = world.Time - start;
                still[shooter.Id] = clear || Vector2.Distance(was[shooter.Id].Position, shooter.Position) > 0.01f || was[shooter.Id].Facing != shooter.Facing ? 0 : still.GetValueOrDefault(shooter.Id) + 1f / GameWorld.TicksPerSecond;
                stood = MathF.Max(stood, still[shooter.Id]);
            }
        }
        output.WriteLine($"every shooter had a line after {line:0.0} s, the first hit after {hit:0.0} s, the longest stand without a line {stood:0.0} s; "
            + string.Join(", ", shooters.Select(s => $"{s.Position:0.0} {s.Order.GetType().Name}")));
        return (line, hit, stood);
    }

    [Fact]
    public void A_hunter_goes_round_the_scrap_its_quarry_stepped_behind()
    {
        var play = Fight();
        var locator = play.Hero(0);
        var hunter = Hunters(play, 1)[0];
        // The Locator steps behind the block; the hunter stands 14 m off on the other side of it.
        Put(hunter, new Vector2(447, 242), 0);
        Put(locator, Behind);
        Assert.False(play.World.ClearShot(hunter, locator));
        // (Before: a line after 5.3 s, on the ring round its mark, and no hit in ten seconds.)
        var (line, hit, stood) = Watch(play, [hunter], 10);
        Assert.InRange(line, 0, 4);
        Assert.InRange(hit, 0, 9);
        Assert.True(stood < 1.5f, $"it stood {stood:0.0} s without a line");
    }

    [Fact]
    public void A_hunter_behind_one_of_its_own_steps_out_of_its_line()
    {
        var play = Fight();
        var locator = play.Hero(0);
        var hunters = Hunters(play, 2);
        // Two in a row before the Locator, the rear one's line through the front one.
        Put(hunters[0], new Vector2(447, 247), 0);
        Put(hunters[1], new Vector2(441, 247), 0);
        Put(locator, new Vector2(461, 247));
        // (The machines are filed where they stand once a tick.)
        play.World.Step();
        Assert.True(play.World.ClearShot(hunters[0], locator));
        Assert.False(play.World.ClearShot(hunters[1], locator));
        var (line, hit, stood) = Watch(play, [hunters[0], hunters[1]], 8);
        Assert.InRange(line, 0, 4);
        Assert.InRange(hit, 0, 4);
        Assert.True(stood < 1.5f, $"one stood {stood:0.0} s behind the other without a line");
    }

    [Fact]
    public void Old_iron_fires_over_the_scrap_at_one_who_does_not_keep_close_behind_it()
    {
        var play = Fight(10, 5);
        var world = play.World;
        var locator = play.Hero(0);
        var boss = world.Find<Machine>(play.Waves.Boss)!;
        var bolter = play.Waves.Foes.Where(f => f.Value.Kind == StoryWaveKind.Bolter).Select(f => world.Find<Machine>(f.Key)).FirstOrDefault(m => m is { IsDead: false });
        // The boss 6 m before the block, its guns well above it (GunHeights): one 10 m behind the block
        // it hits over it, one close behind it not.
        Put(boss, new Vector2(446, 242), 0);
        Put(locator, new Vector2(468, 242));
        Assert.True(world.ClearShot(boss, locator));
        Put(locator, Behind);
        Assert.False(world.ClearShot(boss, locator));
        // A Grunt's Bolter is no higher than the block: it is covered from both.
        if (bolter is not null)
        {
            Put(boss, new Vector2(440, 284));
            Put(bolter, new Vector2(446, 242), 0);
            Assert.False(world.ClearShot(bolter, locator));
            Put(locator, new Vector2(468, 242));
            Assert.False(world.ClearShot(bolter, locator));
        }
        // And nobody of the trio looks over it at the boss by this: the Locator's Bolter stands 1.76 m up, below the block.
        Assert.False(world.ClearShot(locator, boss) && !world.ClearShot(boss, locator));
    }

    // The play test's probe: the Locator stands behind the scrap and fires at what comes into its line, the Grunts fight as the
    // computer plays them.
    [Theory]
    [InlineData(1, 460.75f, 242f, 5)]
    [InlineData(1, 470.5f, 244f, 10)]
    [InlineData(2, 460.75f, 242f, 10)]
    [InlineData(2, 474.75f, 254f, 10)]
    public void One_who_stands_behind_the_scrap_is_come_round_and_hit(int wave, float x, float y, int least)
    {
        var play = Fight(8, wave);
        var world = play.World;
        var locator = play.Hero(0);
        var at = new Vector2(x, y);
        var start = world.Time;
        var (hits, first) = (0, -1f);
        for (var i = 0; i < 90 * GameWorld.TicksPerSecond && play.Waves.Wave == wave && !play.Run.Over; i++)
        {
            Hold(locator, at);
            var hp = locator.HitPoints = locator.MaxHitPoints;
            world.Step();
            Assert.True(Vector2.Distance(locator.Position, at) < 0.05f, $"the Locator does not stand free at {at}: {locator.Position}");
            if (locator.HitPoints >= hp)
                continue;
            hits++;
            if (first < 0)
                first = world.Time - start;
        }
        output.WriteLine($"batch {wave} at {at}: {hits} hits in {world.Time - start:0} s, the first after {first:0.0} s");
        // (Before, in the order of the rows: 12, 0, 3 and 13 hits; now 25, 40, 116 and 11.
        // The first place hangs on chance: over ten seeds 4 to 77 hits, 160 in all; from the measured guns, 2026-12-29, 3 to
        // 71 and 148 in all, 7 with this seed.)
        Assert.InRange(first, 0, 60);
        Assert.True(hits >= least, $"only {hits} hits");
    }
}
