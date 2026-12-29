using System.Numerics;
using Machines.Import.Model;
using Machines.Sim;
using Machines.Sim.Combat;
using Machines.Sim.Navigation;
using Machines.Sim.World;

namespace Machines.Tests.Sim;

/// <summary>What flies passes over rocks and ridges, and nothing else does (<see cref="MatchOptions.OverRock"/>; user 2026-12-29).</summary>
public class OverRockTests
{
    private static readonly GameData Data = GameData.Load(RepoPaths.OriginalDataFolder());

    private static GameWorld New(bool over) => MatchSetup.Create(Data, "m_desert", "m_desert",
        new Dictionary<Race, Controller> { [Race.Red] = Controller.Player, [Race.Blue] = Controller.Player }, seed: 3, new MatchOptions { OverRock = over, FogOfWar = false });

    /// <summary>A place on either side of rock that lies straight between them, 60 m apart, the open ground wide enough for a machine.</summary>
    private static (Vector2 From, Vector2 To) Across(GameWorld world)
    {
        bool Open(Vector2 at) => new[] { Vector2.Zero, new(8, 0), new(-8, 0), new(0, 8), new(0, -8) }.All(o => world.Nav.IsFree(at + o, Mobility.Land));
        for (var x = 60f; x < world.Nav.Width * world.Nav.CellSize - 120; x += 10)
            for (var y = 60f; y < world.Nav.Depth * world.Nav.CellSize - 60; y += 10)
            {
                var (from, to) = (new Vector2(x, y), new Vector2(x + 60, y));
                if (Open(from) && Open(to) && Enumerable.Range(4, 5).All(i => !world.Nav.IsFree(Vector2.Lerp(from, to, i / 12f), Mobility.Land) && world.Nav.IsFree(Vector2.Lerp(from, to, i / 12f), new Mobility(false, 0, false, Air: true))))
                    return (from, to);
            }
        throw new InvalidOperationException("no rock on the map");
    }

    [Theory]
    [InlineData(true)]
    [InlineData(false)]
    public void A_glider_flies_over_rock_where_the_match_lets_it(bool over)
    {
        var (from, to) = Across(New(true));
        var world = New(over);
        var glider = world.AddMachine(Race.Red, from, "GEO_LOCATOR", null, 3, null);
        Assert.Equal(Locomotion.Glider, glider.Stats.Locomotion);
        world.Issue(new MoveCommand(Race.Red, [glider.Id], to));
        var overRock = false;
        for (var t = 0f; t < 20; t += GameWorld.Dt)
        {
            world.Step();
            overRock |= !world.Nav.IsFree(glider.Position, Mobility.Land);
        }
        Assert.Equal(over, overRock);
        if (over)
            Assert.True(Vector2.Distance(glider.Position, to) < 8, $"{glider.Position} instead of {to}");
    }

    [Fact]
    public void What_drives_goes_round_the_rock()
    {
        var world = New(true);
        var (from, to) = Across(world);
        var grunt = world.AddMachine(Race.Red, from, "AGGRESSOR", "GRUNT", 1, "R_BOLTER");
        world.Issue(new MoveCommand(Race.Red, [grunt.Id], to));
        for (var t = 0f; t < 20; t += GameWorld.Dt)
        {
            world.Step();
            Assert.True(world.Nav.IsFree(grunt.Position, Mobility.Land), $"{grunt.Position}");
        }
    }
}
