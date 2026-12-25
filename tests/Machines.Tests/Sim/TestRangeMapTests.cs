using System.Numerics;
using Machines.Import.Model;
using Machines.Sim;
using Machines.Sim.Combat;
using Machines.Sim.Navigation;
using Machines.Sim.World;

namespace Machines.Tests.Sim;

/// <summary>
/// The test range (data/maps/testgelaende.scn, written by tools/test-range): whichever start the player takes, they have
/// every machine the research tree offers and every building, all researched and 10000 BMUs, standing where the sim can
/// walk; the other starts hold the same arsenal with no AI to move it, far enough away to be shot at in peace.
/// </summary>
public class TestRangeMapTests
{
    private static readonly GameData Data = GameData.Load(RepoPaths.OriginalDataFolder());

    [Fact]
    public void Every_start_has_every_machine_and_building_researched_on_free_ground()
    {
        var scenario = Data.LoadScenario("testgelaende");
        Assert.Empty(scenario.Warnings);
        Assert.Equal(4, scenario.Races.Count);
        // Every machine of the research tree that a scenario can name (not the original's implicit large-missile levels),
        // and the Demon Warlord.
        var wanted = Data.ResearchTree.Items.Where(i => i.Kind == ResearchKind.Machine && !i.Implicit).Select(i => i.Key)
            .Append(VirusRules.Demon).Select(Key).ToHashSet();
        foreach (var race in Enum.GetValues<Race>())
        {
            var players = new Dictionary<Race, Controller> { [race] = Controller.Player };
            foreach (var other in Enum.GetValues<Race>().Where(r => r != race))
                players[other] = Controller.Ai;
            var world = MatchSetup.Create(Data, "testgelaende", "m_moon", players, seed: 3);
            var setup = scenario.Race(race)!;
            var have = setup.Machines.Select(m => Key(new ResearchKey(m.Type, m.SubType, m.HardwareLevel, m.WeaponCombo))).ToHashSet();
            Assert.Empty(wanted.Except(have));

            var state = world.Races[race];
            Assert.Equal(10000, state.Bmu);
            Assert.All(state.Available, key => Assert.Contains(key, state.Researched));
            Assert.All(setup.Machines.Where(m => m.Type != "ADMINISTRATOR" || m.WeaponCombo != VirusRules.Demon.WeaponCombo)
                .Where(m => Data.ResearchTree.Find(new ResearchKey(m.Type, m.SubType, m.HardwareLevel, m.WeaponCombo)) is not null),
                m => Assert.Contains(new ResearchKey(m.Type, m.SubType, m.HardwareLevel, m.WeaponCombo), state.Researched));
            Assert.Equal(setup.Machines.Count, world.Machines.Count(m => m.Race == race));
            Assert.Equal(setup.Constructions.Count, world.Constructions.Count(c => c.Race == race));
            Assert.Contains(world.Constructions, c => c.Race == race && c.IsType("POD"));
            foreach (var kind in new[] { "FACTORY", "HARDWARE_LAB", "SMELTER", "MINE", "GARRISON", "BEACON", "MISSILE_EMPLACEMENT" })
                Assert.Contains(world.Constructions, c => c.Race == race && c.IsType(kind));

            // All of it stands on ground the sim walks, in one region with the pod.
            var pod = world.Constructions.First(c => c.Race == race && c.IsType("POD"));
            var podCell = world.Nav.Cell(pod.EntranceOutside ?? pod.Position + new Vector2(0, 30));
            var region = world.Nav.Region(podCell.X, podCell.Y, Mobility.Land);
            Assert.All(world.Machines.Where(m => m.Race == race), m =>
            {
                var (x, y) = world.Nav.Cell(m.Position);
                Assert.Equal(region, world.Nav.Region(x, y, Mobility.Land));
            });
            Assert.All(Enum.GetValues<Race>().Where(r => r != race), other => Assert.True(world.AreEnemies(race, other)));
        }
    }

    [Fact]
    public void The_targets_stand_still_and_nobody_fights()
    {
        var players = new Dictionary<Race, Controller> { [Race.Red] = Controller.Player, [Race.Blue] = Controller.Ai, [Race.Green] = Controller.Ai, [Race.Yellow] = Controller.Ai };
        var world = MatchSetup.Create(Data, "testgelaende", "m_moon", players, seed: 3);
        var start = world.Actors.ToDictionary(a => a.Id, a => (a.Position, a.HitPoints));

        for (var i = 0; i < 30 * GameWorld.TicksPerSecond; i++)
            world.Step();

        Assert.Empty(world.AiControllers);
        Assert.All(world.Actors, a => Assert.Equal(start[a.Id], (a.Position, a.HitPoints)));
        Assert.Null(world.Winner);
        // The arsenals lie far apart: no two races' things within 600 m of each other.
        var byRace = world.Actors.OfType<Machine>().GroupBy(m => m.Race).ToDictionary(g => g.Key, g => g.Select(m => m.Position).ToList());
        foreach (var (race, mine) in byRace)
            foreach (var (other, theirs) in byRace.Where(o => o.Key > race))
                Assert.True(mine.Min(a => theirs.Min(b => Vector2.Distance(a, b))) > 600, $"{race} and {other} stand too close");
    }

    private static string Key(ResearchKey key) => key.ToString();
}
