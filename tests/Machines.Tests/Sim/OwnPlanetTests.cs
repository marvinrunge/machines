using System.Numerics;
using Machines.Import.Model;
using Machines.Sim;
using Machines.Sim.World;

namespace Machines.Tests.Sim;

/// <summary>
/// The remake's own planets (data/planets, made by tools/planet-maker): the crash planet of act 1 loads, and every place
/// of its plan (docs/story/akt1-karte.svg) but the crater can be reached from the pod over ground, past the cliffs and
/// steep slopes.
/// </summary>
public class OwnPlanetTests
{
    /// <summary>The plan's pixels are 3.04 m each.</summary>
    private static Vector2 Plan(float x, float y) => new(x * 3.04f, y * 3.04f);

    [Fact]
    public void The_crash_planet_loads_and_every_place_is_reached_from_the_pod()
    {
        var data = GameData.Load(RepoPaths.OriginalDataFolder());
        var world = MatchSetup.Create(data, "akt1", "wrackoede", new Dictionary<Race, Controller> { [Race.Red] = Controller.Ai, [Race.Blue] = Controller.Ai }, seed: 3);

        Assert.Equal(3040, world.Planet.Surface.Width);
        Assert.Equal(3040, world.Planet.Surface.Depth);
        var nav = world.Nav;
        // Beside the pod: the pod itself stands on its cells.
        var pod = nav.Cell(Plan(200, 790));
        Assert.True(nav.IsFree(pod.X, pod.Y, false));
        var home = nav.Region(pod.X, pod.Y, false);
        var places = new Dictionary<string, Vector2>
        {
            ["graveyard"] = Plan(360, 520),
            ["canyon's end"] = Plan(300, 135),
            ["mesa top"] = Plan(870, 540),
            ["crater rim"] = Plan(790, 415),
            ["open pit floor"] = Plan(690, 790),
            ["hull piece"] = Plan(615, 607),
        };
        Assert.All(places, place =>
        {
            var cell = nav.Cell(place.Value);
            Assert.True(nav.IsFree(cell.X, cell.Y, false), $"{place.Key} is blocked");
            Assert.True(nav.Region(cell.X, cell.Y, false) == home, $"{place.Key} cannot be reached from the pod");
        });
        // The upland's cliffs stand between the plain and its top, and the rim keeps machines off the dunes beyond it.
        var upland = nav.Cell(Plan(120, 200));
        Assert.NotEqual(home, nav.Region(upland.X, upland.Y, false));
        var beyond = nav.Cell(Plan(30, 980));
        Assert.False(nav.IsFree(beyond.X, beyond.Y, false));
        // The crater is closed: the mothership's wreck in it is only seen from the rim, never reached.
        var wreck = nav.Cell(Plan(760, 250));
        Assert.False(nav.IsFree(wreck.X, wreck.Y, false));

        for (var i = 0; i < 20 * GameWorld.TicksPerSecond; i++)
            world.Step();
        Assert.Null(world.Winner);
    }
}
