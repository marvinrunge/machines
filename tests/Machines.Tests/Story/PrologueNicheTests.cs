using System.Numerics;
using Machines.Import.Model;
using Machines.Sim;
using Machines.Sim.Story;
using Machines.Sim.World;
using Xunit;
using Xunit.Abstractions;
using static Machines.Tests.Story.EscapeWorlds;

namespace Machines.Tests.Story;

/// <summary>
/// The first niche has crates to hide behind (play test 2026-12-12, P-05: "In der ersten Nische fehlen Kisten zum Verstecken.
/// Jetzt streift der Blick des Threshers über einen, und man wird trotzdem nicht gesehen (Licht aus, still): Das wirkt wie ein
/// Fehler, nicht wie Verstecken."): a block of crate towers stands across the niche from its west wall, the hiding places lie
/// behind it, and through his whole pass it is those crates that stand between his eye and the trio.
/// </summary>
public sealed class PrologueNicheTests(ITestOutputHelper output)
{
    private static readonly string[] Hides = ["niche_l7", "niche_ike", "niche_bob"];

    /// <summary>The north face of the niche's block of crates (prolog.deck: 'h' cells in rows 85 to 87), metres.</summary>
    private const float BlockNorth = 88;

    /// <summary>What a straight line over the deck crosses besides floor, sampled every quarter metre.</summary>
    private static HashSet<(DeckCell Kind, int X, int Y)> Between(Deck deck, Vector2 from, Vector2 to)
    {
        var crossed = new HashSet<(DeckCell, int, int)>();
        var steps = (int)MathF.Ceiling(Vector2.Distance(from, to) / 0.25f);
        for (var i = 1; i < steps; i++)
        {
            var at = Vector2.Lerp(from, to, i / (float)steps);
            var (x, y) = ((int)MathF.Floor(at.X), (int)MathF.Floor(at.Y));
            if (deck.Cell(x, y) is var kind and not DeckCell.Floor)
                crossed.Add((kind, x, y));
        }
        return crossed;
    }

    /// <summary>
    /// The play test's probe: the trio stands still at the niche's hiding places with its lamps off while he walks his pass
    /// (in through D, before the Leitstand, before the niche, to the corridor's west end, before the niche again). At no tick
    /// has his eye a line to any of the three; for seconds on end no wall lies between him and each of them, and what covers
    /// them then is a crate tower of the niche. The pass plays to its end and he finds nobody.
    /// </summary>
    [Fact]
    public void Through_his_whole_pass_the_niches_crates_stand_between_his_eye_and_the_trio()
    {
        var world = Chapter(1);
        var run = world.Story!;
        var deck = world.Deck!;
        var niche = deck.Zone("A2")!;
        var places = Hides.Select(p => StoryMarks.Locate(deck, p)!.Value).ToArray();
        var (suspicion, west, watched) = (0f, float.MaxValue, 0);
        var behindCrates = new int[places.Length];
        for (var i = 0; i < 300 * GameWorld.TicksPerSecond && !run.Director.Has("window_off"); i++)
        {
            for (var seat = 0; seat < run.Seats.Count; seat++)
            {
                var hero = world.HeroOf(run.Seats[seat])!;
                hero.Position = places[seat];
                hero.Path.Clear();
                if (world.StoryLampOn(hero.Id))
                    world.Issue(new StoryLampCommand(Race.Red, false) { Issuer = run.Seats[seat] });
            }
            world.Step();
            suspicion = MathF.Max(suspicion, run.Sight.Seekers.Values.Where(e => e.Searchlight).Select(e => e.Suspicion).DefaultIfEmpty().Max());
            if (run.Director.Of(world, Prologue.ThresherRole).FirstOrDefault() is not { } thresher || thresher.Position.Y is <= 68 or >= 80)
                continue;
            watched++;
            west = MathF.Min(west, thresher.Position.X);
            for (var seat = 0; seat < run.Seats.Count; seat++)
            {
                var hero = world.HeroOf(run.Seats[seat])!;
                Assert.False(world.StoryEyeClear(thresher, hero), $"at {world.Time:0.0} s his eye at {thresher.Position} has a line to {Hides[seat]}");
                var crossed = Between(deck, thresher.Position, hero.Position);
                if (crossed.Any(c => c.Kind == DeckCell.Wall))
                    continue;
                // No wall between: a crate tower of the niche is.
                Assert.Contains(crossed, c => c.Kind == DeckCell.High && niche.Contains(new Vector2(c.X + 0.5f, c.Y + 0.5f)));
                behindCrates[seat]++;
            }
        }
        output.WriteLine($"in the corridor {watched / (float)GameWorld.TicksPerSecond:0.0} s, to x {west:0}; only the crates between him and "
            + string.Join(", ", Hides.Select((h, s) => $"{h} {behindCrates[s] / (float)GameWorld.TicksPerSecond:0.0} s")) + $"; suspicion {suspicion:0.00}");
        Assert.True(run.Director.Has("window_off"), "the pass never ended");
        Assert.True(west < 50, $"he turned at x {west:0} before the corridor's west end");
        Assert.Equal(0, suspicion);
        Assert.False(run.Over);
        // Each of the three would stand open to him for ten seconds or more of the pass, were the crates not there.
        Assert.All(behindCrates, ticks => Assert.True(ticks >= 10 * GameWorld.TicksPerSecond, $"only {ticks} ticks"));
    }

    /// <summary>
    /// The crates leave the way in: 5 m between the block and the niche's east wall. Each of the trio has room at its place
    /// and a way to it from the corridor. The computer's Grunts, sent there when Bob calls the niche, go behind the crates
    /// by themselves: when he stands before the niche they are in it, north of the block and within 5 m of their places (a
    /// Grunt counts as there within 3 m of a goal, and it freezes as he comes near), and from then to the end of his pass his
    /// eye has no line to them either; he finds nobody.
    /// </summary>
    [Fact]
    public void The_way_behind_the_crates_is_free_and_the_grunts_take_it_by_themselves()
    {
        var world = Chapter(1);
        var run = world.Story!;
        var deck = world.Deck!;
        var niche = deck.Zone("A2")!;
        var places = Hides.Select(p => StoryMarks.Locate(deck, p)!.Value).ToArray();
        for (var seat = 0; seat < run.Seats.Count; seat++)
        {
            var mobility = GameWorld.MobilityOf(world.HeroOf(run.Seats[seat])!);
            Assert.True(world.Nav.IsFree(places[seat], mobility), $"no room at {Hides[seat]}");
            var path = world.Nav.FindPath(new Vector2(94, 74), places[seat], mobility);
            Assert.True(path.Count > 0 && Vector2.Distance(path[^1], places[seat]) < 1, $"no way to {Hides[seat]}");
        }
        var locator = world.HeroOf(run.Locator)!;
        var (suspicion, looked) = (0f, 0);
        var stood = new Vector2[3];
        for (var i = 0; i < 300 * GameWorld.TicksPerSecond && !run.Director.Has("window_off"); i++)
        {
            locator.Position = places[0];
            locator.Path.Clear();
            if (world.StoryLampOn(locator.Id))
                world.Issue(new StoryLampCommand(Race.Red, false));
            world.Step();
            suspicion = MathF.Max(suspicion, run.Sight.Seekers.Values.Where(e => e.Searchlight).Select(e => e.Suspicion).DefaultIfEmpty().Max());
            if (!run.Director.Has("window") || run.Director.Of(world, Prologue.ThresherRole).FirstOrDefault() is not { } thresher)
                continue;
            if (looked++ == 0)
            {
                for (var seat = 0; seat < 3; seat++)
                    stood[seat] = world.HeroOf(run.Seats[seat])!.Position;
                output.WriteLine($"he stands before the niche at {world.Time:0.0} s: Ike at {stood[1]}, Bob at {stood[2]}");
            }
            for (var seat = 0; seat < run.Seats.Count; seat++)
                Assert.False(world.StoryEyeClear(thresher, world.HeroOf(run.Seats[seat])!), $"at {world.Time:0.0} s his eye at {thresher.Position} has a line to seat {seat} at {world.HeroOf(run.Seats[seat])!.Position}");
        }
        output.WriteLine($"suspicion {suspicion:0.00}, watched {looked / (float)GameWorld.TicksPerSecond:0.0} s");
        Assert.True(run.Director.Has("window_off"), "the pass never ended");
        Assert.True(suspicion < 1, $"he found the trio: suspicion {suspicion:0.00}");
        Assert.False(run.Over);
        for (var seat = 1; seat < 3; seat++)
            Assert.True(niche.Contains(stood[seat]) && stood[seat].Y > BlockNorth && Vector2.Distance(stood[seat], places[seat]) <= 5,
                $"seat {seat} stood at {stood[seat]}, not behind the crates by {Hides[seat]}");
    }
}
