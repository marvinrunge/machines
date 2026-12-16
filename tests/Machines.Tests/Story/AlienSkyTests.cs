using System.Numerics;
using Machines.Game;
using Xunit;

namespace Machines.Tests.Story;

/// <summary>What stands in the crash planet's sky (AlienSky): the giant, the moons, the second sun and the wreckage in orbit.</summary>
public class AlienSkyTests
{
    private static AlienSky Sky => AlienSky.For("wrackoede")!;

    private static float Degrees(Vector3 a, Vector3 b) => MathF.Acos(Math.Clamp(Vector3.Dot(Vector3.Normalize(a), Vector3.Normalize(b)), -1, 1)) * 180 / MathF.PI;

    [Fact]
    public void Only_the_crash_planet_has_an_alien_sky()
    {
        Assert.NotNull(AlienSky.For("wrackoede"));
        Assert.NotNull(AlienSky.For("WRACKOEDE"));
        Assert.Null(AlienSky.For("m_desert"));
        Assert.Null(AlienSky.For("daynight"));
    }

    [Fact]
    public void The_giant_stands_over_the_crater_well_above_the_dust_with_its_ring_open()
    {
        var sky = Sky;
        // From the pod (608, 2508) the crater's wreck (2250, 1100) lies this way; the map's y is Godot's z.
        var crater = Vector3.Normalize(new Vector3(2250 - 608, 0, 1100 - 2508));
        var level = Vector3.Normalize(sky.Giant with { Y = 0 });
        Assert.InRange(Degrees(level, crater), 0, 15);
        var height = MathF.Asin(Vector3.Normalize(sky.Giant).Y) * 180 / MathF.PI;
        Assert.InRange(height - sky.GiantRadius, 12, 40);
        // Seen neither edge on (a line) nor from above (a circle): an ellipse round the giant.
        Assert.InRange(MathF.Abs(Vector3.Dot(Vector3.Normalize(sky.Giant), Vector3.Normalize(sky.GiantAxis))), 0.2f, 0.75f);
        Assert.True(sky.Ring.Inner > 1 && sky.Ring.Outer > sky.Ring.Inner);
    }

    [Fact]
    public void Each_moon_goes_round_the_sky_half_of_its_time_above_the_horizon_and_one_is_seen_moving()
    {
        var sky = Sky;
        Assert.InRange(sky.Moons.Count, 2, AlienSky.MostMoons);
        foreach (var moon in sky.Moons)
        {
            var up = 0;
            for (var i = 0; i < 1000; i++)
            {
                var at = AlienSky.MoonAt(moon, moon.Period * i / 1000);
                Assert.InRange(at.Length(), 0.999f, 1.001f);
                if (at.Y > 0)
                    up++;
            }
            Assert.InRange(up, 480, 520);
            Assert.InRange(Degrees(AlienSky.MoonAt(moon, 0), AlienSky.MoonAt(moon, moon.Period)), 0, 0.1f);
            Assert.True(moon.Radius < sky.GiantRadius / 4, "a moon is small beside the giant");
        }
        // The quickest crosses its own width in a few seconds.
        var quick = sky.Moons.MinBy(m => m.Period)!;
        Assert.InRange(Degrees(AlienSky.MoonAt(quick, 100), AlienSky.MoonAt(quick, 101)), 0.25f, 1f);
        Assert.True(sky.Moons.Select(m => m.Period).Distinct().Count() == sky.Moons.Count);
    }

    [Fact]
    public void The_second_sun_stays_beside_the_sun_whatever_the_hour()
    {
        var sky = Sky;
        Assert.True(sky.CompanionAway > 0);
        foreach (var sun in new[] { AlienSky.Towards(122, 6), AlienSky.Towards(250, 50), AlienSky.Towards(70, -12), AlienSky.Towards(10, 89.9f), new Vector3(0, 1, 0) })
            Assert.InRange(Degrees(sky.CompanionAt(sun), sun), sky.CompanionAway - 0.05f, sky.CompanionAway + 0.05f);
        // A sun a little further on has its companion a little further on, not on its other side.
        Assert.InRange(Degrees(sky.CompanionAt(AlienSky.Towards(122, 6)), sky.CompanionAt(AlienSky.Towards(123, 6.2f))), 0, 2);
    }

    [Fact]
    public void The_wreckage_comes_down_where_the_ship_did_and_pieces_burn_up_along_it_now_and_then()
    {
        var sky = Sky;
        var track = sky.Debris!.Value;
        Assert.InRange(Degrees(sky.OnTrack(0, 0), track.Down), 0, 0.1f);
        Assert.InRange(Degrees(sky.OnTrack(MathF.PI / 2, 0), track.Top), 0, 0.1f);
        Assert.InRange(track.Down.Y, -0.01f, 0.01f);

        var seen = new Dictionary<int, List<AlienSky.Meteor>>();
        for (var tick = 0; tick < 3600 * 20; tick++)
        {
            var time = tick / 20f;
            if (sky.MeteorAt(time) is not { } piece)
                continue;
            Assert.Equal(piece, sky.MeteorAt(time));
            Assert.InRange(piece.Glow, 0, 1);
            Assert.True(piece.Head.Y > 0 && piece.Tail.Y > 0, $"a piece burns up above the horizon (at {time} s)");
            Assert.InRange(piece.Head.Length(), 0.999f, 1.001f);
            (seen.TryGetValue((int)(time / sky.MeteorEvery), out var frames) ? frames : seen[(int)(time / sky.MeteorEvery)] = []).Add(piece);
        }
        // One in some ten seconds (the ship broke up days ago), each a second or two long and falling towards where the ship came down.
        Assert.InRange(seen.Count, 280, 420);
        foreach (var frames in seen.Values)
        {
            Assert.InRange(frames.Count, 18, 52);
            Assert.True(Degrees(frames[^1].Head, track.Down) < Degrees(frames[0].Head, track.Down) - 8, "the piece falls along the track");
            Assert.InRange(Degrees(frames[^1].Head, frames[^1].Tail), 3, 30);
        }
        Assert.Null(sky.MeteorAt(-5));
    }
}
