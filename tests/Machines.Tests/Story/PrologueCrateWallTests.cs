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
/// The escape's crate walls can be shot through (play test 2026-12-12, P-15: "Bei der Flucht kann man sich nicht durch die
/// Kisten schießen"; P-16: "muss man genau auf eine Stelle zielen ... und selbst dann trifft man schlecht"): a wall is struck
/// on its crates, anywhere on them and nowhere else, and the Grunts told to shoot it do, from where they stand.
/// </summary>
public sealed class PrologueCrateWallTests(ITestOutputHelper output)
{
    /// <summary>How far up its lane the trio stands before wall 1, metres: in a Bolter's reach of 35 (the game's set piece MACHINES_STORY_ESCAPE_TEST=crates stands there too).</summary>
    private const float InReach = 30;

    /// <summary>Where the Grunts are kept when the Locator is to fire alone: round the corner in the lane before, out of every line to the wall.</summary>
    private static readonly Vector2 Aside = new(540, 300);

    /// <summary>
    /// The escape from its checkpoint with the Locator held <paramref name="off"/> metres before wall 1, facing it, for
    /// <paramref name="seconds"/> or until the wall is gone. It fires at <paramref name="aim"/> (a place relative to the wall's
    /// middle, and a height), or not at all; the Grunts stand beside it and do as their job says, or are kept aside. How long
    /// the wall stood, when it was first hit (-1: never), and how near a Grunt came to it.
    /// </summary>
    private (float Stood, float FirstHit, float GruntNearest, Artefact Wall) Shoot(float off, (Vector2 At, float Height)? aim, bool grunts, float seconds)
    {
        var world = Chapter(12);
        var wall = world.Artefacts.Single(a => a.Tag == GameWorld.Barricade1Tag);
        var locator = Hero(world, 0);
        var at = wall.Position + new Vector2(0, off);
        for (var seat = 1; seat <= 2; seat++)
            Hero(world, seat).Position = at + new Vector2(seat == 1 ? -4 : 4, 2);
        var (start, first, nearest) = (world.Time, -1f, float.MaxValue);
        var cues = new List<GameEvent>();
        while (!wall.IsDead && world.Time - start < seconds)
        {
            (locator.Position, locator.Facing) = (at, -MathF.PI / 2);
            for (var seat = 1; seat <= 2 && !grunts; seat++)
                Hero(world, seat).Position = Aside + new Vector2(0, 4 * seat);
            world.Issue(new DriveCommand(Race.Red, locator.Id, Driving: true, Aim: aim is { } a ? wall.Position + a.At : null, AimHeight: aim?.Height));
            world.Step();
            cues.AddRange(world.Events);
            if (first < 0 && wall.HitPoints < wall.MaxHitPoints)
                first = world.Time - start;
            nearest = MathF.Min(nearest, Enumerable.Range(1, 2).Min(seat => Vector2.Distance(Hero(world, seat).Position, wall.Position)));
        }
        // It is the trio's fire that is measured: the pack bursts a wall it comes up to (GameWorld.UpdateBarricades).
        Assert.DoesNotContain("barricade burst", Cues(cues));
        output.WriteLine($"{off} m off, aim {aim}, grunts {grunts}: the wall {(wall.IsDead ? "fell" : $"stood with {wall.HitPoints} hp")} after {world.Time - start:0.0} s, first hit {first:0.0} s, a Grunt as near as {nearest:0} m");
        return (world.Time - start, first, nearest, wall);
    }

    /// <summary>
    /// A hit anywhere on the crates counts: the Locator alone, firing at the wall's middle or low and high near either end,
    /// shoots it through (40 hit points, a Bolter's round 4, one a second; near the ends some rounds stray past it).
    /// </summary>
    [Theory]
    [InlineData(0f, 2.2f, 10)]
    [InlineData(6f, 0.6f, 18)]
    [InlineData(-6f, 3.8f, 18)]
    public void The_Locator_shoots_the_wall_through_wherever_on_it_it_aims(float along, float height, float within)
    {
        var (stood, _, _, wall) = Shoot(InReach, (new Vector2(along, 1), height), grunts: false, seconds: 30);
        Assert.True(wall.IsDead, $"the wall stood with {wall.HitPoints} hp");
        Assert.InRange(stood, 0, within);
    }

    /// <summary>
    /// The wall is struck where its crates stand and not before them: rounds into the floor 5 m short of it leave it whole.
    /// (Before, its space was a square of 16 m round it, as every artefact's of a story is: those rounds took its hit points,
    /// and rounds at its crates burst in the air 7 m before them.)
    /// </summary>
    [Fact]
    public void Rounds_into_the_floor_before_the_wall_leave_it_whole()
    {
        var (_, first, _, wall) = Shoot(InReach, (new Vector2(0, 5), 0), grunts: false, seconds: 8);
        Assert.Equal(wall.MaxHitPoints, wall.HitPoints);
        Assert.Equal(-1, first);
    }

    /// <summary>A Bolter reaches 35 m: from 50 m up the lane its rounds do not get to the wall (the game's sight shows no target on it there).</summary>
    [Fact]
    public void Out_of_reach_the_rounds_do_not_get_to_the_wall()
    {
        var (_, first, _, wall) = Shoot(50, (new Vector2(0, 1), 2.2f), grunts: false, seconds: 8);
        Assert.Equal(wall.MaxHitPoints, wall.HitPoints);
        Assert.Equal(-1, first);
    }

    /// <summary>
    /// The Grunts told to shoot the wall do, from where they stand beside the Locator, and are through by themselves.
    /// (Before: both drove up against the wall's middle and stood there, in the Locator's line of fire, without a round fired
    /// in 40 s: they waited for a free way to a place before the wall where neither has room to stand.)
    /// </summary>
    [Fact]
    public void The_Grunts_shoot_the_wall_from_where_they_stand()
    {
        var (stood, first, nearest, wall) = Shoot(InReach, null, grunts: true, seconds: 40);
        Assert.True(wall.IsDead, $"the wall stood with {wall.HitPoints} hp");
        Assert.InRange(first, 0, 4);
        Assert.InRange(stood, 0, 12);
        Assert.True(nearest > 25, $"a Grunt drove up to {nearest:0} m before the wall");
    }

    /// <summary>All three firing, a wall is down in a few seconds; left out of reach, the Grunts go as near as they must and shoot it through.</summary>
    [Theory]
    [InlineData(InReach, 8)]
    [InlineData(50f, 20)]
    public void The_trio_is_through_a_wall_in_seconds(float off, float within)
    {
        var (stood, _, _, wall) = Shoot(off, (new Vector2(0, 1), 2.2f), grunts: true, seconds: 40);
        Assert.True(wall.IsDead, $"the wall stood with {wall.HitPoints} hp");
        Assert.InRange(stood, 0, within);
    }
}
