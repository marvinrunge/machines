using System.Numerics;
using Machines.Import.Model;
using Machines.Sim;
using Machines.Sim.Story;
using Machines.Sim.World;

namespace Machines.Tests.Story;

/// <summary>
/// The wreckage that comes down on act 1's plain by day (StorySkyfall, GameWorld.StorySkyfall): announced five seconds
/// ahead, aimed at where a travelling Locator will be or falling as a stray clear of the trio, never at night and never
/// near the pod; who gets away in time is not struck.
/// </summary>
public sealed class SkyfallTests
{
    private static readonly Lazy<GameData> DataLoader = new(() => GameData.Load(RepoPaths.OriginalDataFolder()));

    private static GameWorld Act(int checkpoint, int seed = 5) =>
        MatchSetup.Create(DataLoader.Value, StoryOptions.ScenarioOf(StoryOptions.Act1), StoryOptions.PlanetOf(StoryOptions.Act1),
            new Dictionary<Race, Controller> { [Race.Red] = Controller.Player, [Race.Blue] = Controller.Ai }, seed,
            new MatchOptions { Story = new StoryOptions { Chapter = StoryOptions.Act1, Checkpoint = checkpoint }, FogOfWar = false });

    private static Machine Hero(GameWorld world, int seat) => world.HeroOf(world.Story!.Seats[seat])!;

    /// <summary>A piece as its cues tell of it: announced at a tick and a place, aimed or not, struck at a tick and a place.</summary>
    private sealed record Told(int Number, long Announced, Vector2 At, int Ticks, float Reach, bool Aimed)
    {
        public long? Struck { get; set; }
        public Vector2 StruckAt { get; set; }
    }

    /// <summary>Steps the world once and notes the tick's cues of the wreckage.</summary>
    private static void Step(GameWorld world, List<Told> told)
    {
        world.Step();
        foreach (var e in world.Events.Where(e => e.Kind == GameEventKind.StoryCue))
        {
            var words = StoryEvents.CueOf(e);
            if (words is ["skyfall", var number, var ticks, var reach, var kind])
                told.Add(new Told(int.Parse(number), world.Tick, e.Position, int.Parse(ticks),
                    float.Parse(reach, System.Globalization.CultureInfo.InvariantCulture), kind == "aimed"));
            else if (words is ["skystrike", var struck] && told.Single(t => t.Number == int.Parse(struck)) is { } piece)
                (piece.Struck, piece.StruckAt) = (world.Tick, e.Position);
        }
    }

    /// <summary>Where the travelling Locator starts, on the open plain north-east of the pod, and how it goes: west, six metres a second.</summary>
    private static readonly Vector2 Start = new(1500, 2760), Way = new(-6, 0);

    /// <summary>
    /// The Locator travels (set down a step further each tick, as a player drives it), Ike beside it, until a piece is aimed
    /// at its way; the world, what was told, and the tick's Locator.
    /// </summary>
    private static (GameWorld World, List<Told> Told, Told Aimed) TravelUntilAimed(int seed = 5)
    {
        var world = Act(checkpoint: 3, seed);
        var told = new List<Told>();
        var at = Start;
        for (var tick = 0; tick < 190 * GameWorld.TicksPerSecond && !told.Any(t => t.Aimed); tick++)
        {
            at += Way * GameWorld.Dt;
            Set(world, at);
            Step(world, told);
        }
        return (world, told, Assert.Single(told, t => t.Aimed));
    }

    /// <summary>The Locator at a place and Ike two metres beside it, standing.</summary>
    private static void Set(GameWorld world, Vector2 at)
    {
        foreach (var (seat, off) in new[] { (0, Vector2.Zero), (1, new Vector2(0, 2)) })
        {
            var hero = Hero(world, seat);
            hero.Position = at + off;
            hero.Path.Clear();
        }
    }

    [Fact]
    public void A_strike_takes_most_at_its_middle_and_nothing_beyond_its_reach()
    {
        Assert.Equal(StorySkyfall.CoreShare, StorySkyfall.Share(0));
        Assert.Equal(StorySkyfall.CoreShare, StorySkyfall.Share(StorySkyfall.Core));
        Assert.Equal(0, StorySkyfall.Share(StorySkyfall.Reach));
        Assert.Equal(0, StorySkyfall.Share(StorySkyfall.Reach + 40));
        for (var d = StorySkyfall.Core; d < StorySkyfall.Reach - 1; d += 1)
            Assert.True(StorySkyfall.Share(d) > StorySkyfall.Share(d + 0.9f), $"the share does not fall from {d} m on");
        Assert.InRange(StorySkyfall.Share(StorySkyfall.Reach - 0.01f), StorySkyfall.EdgeShare, StorySkyfall.EdgeShare + 0.01f);
    }

    [Fact]
    public void Nothing_comes_down_in_the_night_the_act_begins_with()
    {
        var world = Act(checkpoint: 0);
        var told = new List<Told>();
        for (var tick = 0; tick < 150 * GameWorld.TicksPerSecond; tick++)
            Step(world, told);
        Assert.Empty(told);
        Assert.False(world.Story!.Skyfall.Any);
    }

    [Fact]
    public void By_day_pieces_fall_as_strays_round_a_trio_at_rest_each_announced_five_seconds_before_it_strikes_where_it_was_announced()
    {
        var world = Act(checkpoint: 3);
        var told = new List<Told>();
        var began = world.Tick;
        for (var tick = 0; tick < 330 * GameWorld.TicksPerSecond; tick++)
        {
            Step(world, told);
            // At each announcement: clear of the trio as it stands then.
            foreach (var piece in told.Where(t => t.Announced == world.Tick))
                for (var seat = 0; seat < 3; seat++)
                    Assert.True(Vector2.Distance(Hero(world, seat).Position, piece.At) >= StorySkyfall.TrioClear, $"piece {piece.Number} falls on seat {seat}");
        }
        Assert.InRange(told.Count, 4, 8);
        Assert.Equal(Enumerable.Range(1, told.Count), told.Select(t => t.Number));
        Assert.InRange((told[0].Announced - began) / (float)GameWorld.TicksPerSecond, StorySkyfall.FirstAfter - 1, StorySkyfall.FirstAfter + 2);
        foreach (var (earlier, later) in told.Zip(told.Skip(1)))
            Assert.InRange((later.Announced - earlier.Announced) / (float)GameWorld.TicksPerSecond, StorySkyfall.GapLeast - 0.1f, StorySkyfall.GapMost + 0.1f);
        foreach (var piece in told)
        {
            // The trio stands before the pod's door: none is aimed, and none falls near the pod.
            Assert.False(piece.Aimed, $"piece {piece.Number} is aimed at a Locator at rest");
            Assert.True(Vector2.Distance(piece.At, Act1.Pod) >= StorySkyfall.PodClear, $"piece {piece.Number} falls {Vector2.Distance(piece.At, Act1.Pod)} m from the pod");
            Assert.Equal(StorySkyfall.Warning, piece.Ticks);
            Assert.Equal(StorySkyfall.Reach, piece.Reach);
            if (piece.Announced + StorySkyfall.Warning > world.Tick)
                continue;
            Assert.Equal(piece.Announced + StorySkyfall.Warning, piece.Struck);
            Assert.Equal(piece.At, piece.StruckAt);
        }
        // Nobody of the trio was touched.
        for (var seat = 0; seat < 3; seat++)
            Assert.Equal(Hero(world, seat).MaxHitPoints, Hero(world, seat).HitPoints);
    }

    [Fact]
    public void A_piece_is_aimed_at_where_a_travelling_Locator_will_be_and_strikes_it_and_the_computers_Grunt_less_if_they_keep_going()
    {
        var (world, told, aimed) = TravelUntilAimed();
        var (locator, ike) = (Hero(world, 0), Hero(world, 1));
        var ahead = locator.Position + Way * (StorySkyfall.Warning / (float)GameWorld.TicksPerSecond);
        Assert.True(Vector2.Distance(aimed.At, ahead) <= StorySkyfall.Scatter + 0.5f, $"aimed {Vector2.Distance(aimed.At, ahead)} m off the Locator's way");
        var (before, ikeBefore) = (locator.HitPoints, ike.HitPoints);
        var at = locator.Position;
        while (aimed.Struck is null)
        {
            at += Way * GameWorld.Dt;
            Set(world, at);
            Step(world, told);
        }
        var share = StorySkyfall.Share(Vector2.Distance(locator.Position, aimed.At));
        Assert.True(share >= StorySkyfall.CoreShare * 0.7f, $"the Locator that kept going is {Vector2.Distance(locator.Position, aimed.At)} m from the strike");
        Assert.Equal((int)MathF.Ceiling(share * locator.MaxHitPoints), before - locator.HitPoints);
        // Ike, whom the computer plays, is let off lightly.
        var ikeShare = StorySkyfall.Share(Vector2.Distance(ike.Position, aimed.At)) * StorySkyfall.FollowerEase;
        Assert.True(ikeShare > 0);
        Assert.Equal((int)MathF.Ceiling(ikeShare * ike.MaxHitPoints), ikeBefore - ike.HitPoints);
        Assert.Null(world.Story!.Ending);
    }

    [Fact]
    public void Who_turns_off_its_way_when_a_piece_is_announced_is_not_struck()
    {
        var (world, told, aimed) = TravelUntilAimed();
        var locator = Hero(world, 0);
        var before = locator.HitPoints;
        var at = locator.Position;
        // Off to the side at the same pace: thirty metres in the five seconds.
        var aside = new Vector2(0, -6);
        while (aimed.Struck is null)
        {
            at += aside * GameWorld.Dt;
            Set(world, at);
            Step(world, told);
        }
        Assert.True(Vector2.Distance(locator.Position, aimed.At) > StorySkyfall.Reach);
        Assert.Equal(before, locator.HitPoints);
        Assert.Equal(Hero(world, 1).MaxHitPoints, Hero(world, 1).HitPoints);
    }

    [Fact]
    public void The_same_run_has_the_same_pieces_and_the_same_checksum()
    {
        var (first, firstTold, _) = TravelUntilAimed();
        var (second, secondTold, _) = TravelUntilAimed();
        Assert.Equal(firstTold.Select(t => (t.Number, t.Announced, t.At, t.Aimed)), secondTold.Select(t => (t.Number, t.Announced, t.At, t.Aimed)));
        Assert.Equal(first.Tick, second.Tick);
        Assert.Equal(first.Checksum(), second.Checksum());
        Assert.True(first.Story!.Skyfall.Any);
    }
}
