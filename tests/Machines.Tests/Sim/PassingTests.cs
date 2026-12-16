using System.Numerics;
using Machines.Import.Model;
using Machines.Sim;
using Machines.Sim.World;

namespace Machines.Tests.Sim;

/// <summary>What stands in whose way: rounds meet an artefact where its own ground is, and what flies passes over what drives.</summary>
public class PassingTests
{
    private static readonly Lazy<GameData> DataLoader = new(() => GameData.Load(RepoPaths.OriginalDataFolder()));

    private static GameWorld Control() =>
        MatchSetup.Create(DataLoader.Value, "control", "control",
            new Dictionary<Race, Controller> { [Race.Red] = Controller.Player }, seed: 5);

    /// <summary>A wreck 20 m long and 2 m wide lying askew at <paramref name="at"/>, whose square box reaches 10 m every way.</summary>
    private static Artefact Wreck(GameWorld world, Vector2 at)
    {
        var turn = Matrix3x2.CreateRotation(MathF.PI / 4);
        Vector2[] corners = [new(-10, -1), new(10, -1), new(10, 1), new(-10, 1)];
        var type = new ArtefactType("long wreck", true, 0, 1000, 0, null, 4, corners);
        return world.AddArtefact(900, at, type, 0, corners.Select(c => at + Vector2.Transform(c, turn)).ToList());
    }

    private static Vector2 Open(GameWorld world) => world.Artefacts.First(a => a.Type.Name == "cool1").Position + new Vector2(60, 0);

    [Fact]
    public void A_round_passes_beside_a_wreck_lying_askew_though_within_its_box()
    {
        var world = Control();
        var at = Open(world);
        Wreck(world, at);
        // Along the wreck, seven metres off its middle line: inside the square round it, clear of the wreck itself.
        var shooter = world.AddMachine(Race.Red, at + new Vector2(-7, -17), "AGGRESSOR", "GRUNT", 1, "L_BOLTER");
        var target = world.AddMachine(Race.Blue, at + new Vector2(17, 7), "AGGRESSOR", "GRUNT", 1, "L_BOLTER");
        Assert.True(world.ClearShot(shooter, target));
    }

    [Fact]
    public void A_round_across_a_wreck_meets_it()
    {
        var world = Control();
        var at = Open(world);
        Wreck(world, at);
        var shooter = world.AddMachine(Race.Red, at + new Vector2(-12, 12), "AGGRESSOR", "GRUNT", 1, "L_BOLTER");
        var target = world.AddMachine(Race.Blue, at + new Vector2(12, -12), "AGGRESSOR", "GRUNT", 1, "L_BOLTER");
        Assert.False(world.ClearShot(shooter, target));
    }

    [Fact]
    public void A_machine_on_the_ground_drives_straight_on_under_a_glider()
    {
        // The same drive over open sand south of the red start, once with a glider hovering in the middle of the way and
        // once without: the grunt's way is the same to the centimetre.
        List<Vector2> Drive(bool glider)
        {
            var world = MatchSetup.Create(DataLoader.Value, "m_desert", "m_desert",
                new Dictionary<Race, Controller> { [Race.Red] = Controller.Player }, seed: 5);
            var at = new Vector2(400, 250);
            var grunt = world.AddMachine(Race.Red, at + new Vector2(-20, 0), "AGGRESSOR", "GRUNT", 1, "L_BOLTER");
            if (glider)
                world.AddMachine(Race.Red, at, "GEO_LOCATOR", null, 3, null);
            world.Issue(new MoveCommand(Race.Red, [grunt.Id], at + new Vector2(20, 0)));
            var way = new List<Vector2>();
            for (var i = 0; i < 12 * GameWorld.TicksPerSecond; i++)
            {
                world.Step();
                way.Add(grunt.Position);
            }
            return way;
        }
        var (under, open) = (Drive(glider: true), Drive(glider: false));
        var apart = under.Zip(open, Vector2.Distance).Max();
        Assert.True(apart < 0.01f, $"the glider turned it {apart} m off its way");
        Assert.True(Vector2.Distance(open[0], open[^1]) > 30, "the grunt hardly moved");
    }
}
