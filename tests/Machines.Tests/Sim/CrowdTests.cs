using System.Numerics;
using Machines.Import.Model;
using Machines.Sim;
using Machines.Sim.World;

namespace Machines.Tests.Sim;

/// <summary>Many machines of one side in one place (GameWorld.Crowds, <see cref="MatchOptions.Crowds"/>), on open ground of m_desert.</summary>
public class CrowdTests
{
    private static GameWorld New(bool crowds) => MatchSetup.Create(Battles.Data, "m_desert", "m_desert",
        new Dictionary<Race, Controller> { [Race.Red] = Controller.Player, [Race.Blue] = Controller.Player }, 7, new MatchOptions { Crowds = crowds });

    /// <summary>The place with the most open ground from 40 m behind it to 200 m ahead (along x).</summary>
    private static Vector2 Open(GameWorld world)
    {
        var (best, most) = (default(Vector2), -1);
        for (var x = 250f; x < 1500; x += 50)
            for (var y = 250f; y < 1500; y += 50)
            {
                var free = 0;
                for (var dx = -40f; dx <= 200; dx += 10)
                    for (var dy = -60f; dy <= 60; dy += 10)
                        if (world.Nav.OnPlanet(new(x + dx, y + dy)) && world.Nav.IsFree(new Vector2(x + dx, y + dy), crossesWater: false))
                            free++;
                if (free > most)
                    (most, best) = (free, new(x, y));
            }
        return best;
    }

    private static List<Machine> Group(GameWorld world, Vector2 at, int count, Race race = Race.Red)
    {
        var side = (int)MathF.Ceiling(MathF.Sqrt(count));
        return [.. Enumerable.Range(0, count).Select(i => world.AddMachine(race, at + new Vector2(i % side * 9 - side * 4.5f, i / side * 9 - side * 4.5f), "AGGRESSOR", "GRUNT", 1, "R_BOLTER"))];
    }

    private static bool Under(Machine machine) => machine.Path.Count > machine.PathIndex;

    /// <returns>The seconds until none of them is on its way, or null.</returns>
    private static float? Arrive(GameWorld world, IReadOnlyList<Machine> group, float limit)
    {
        for (var time = 0f; time < limit; time += GameWorld.Dt)
        {
            world.Step();
            if (time > 1 && !group.Any(Under))
                return time;
        }
        return null;
    }

    private static void NoneStandsInAnother(GameWorld world, IReadOnlyList<Machine> all)
    {
        for (var i = 0; i < 5 / GameWorld.Dt; i++)
            world.Step();
        for (var i = 0; i < all.Count; i++)
            for (var j = 0; j < i; j++)
                Assert.True(Vector2.Distance(all[i].Position, all[j].Position) >= all[i].Radius + all[j].Radius - 0.05f, $"{all[i].Id} stands in {all[j].Id}");
    }

    [Fact]
    public void A_group_gets_through_another_of_its_side()
    {
        var world = New(crowds: true);
        var at = Open(world);
        var (group, others) = (Group(world, at, 20), Group(world, at + new Vector2(80, 0), 20));
        world.Issue(new MoveCommand(Race.Red, [.. group.Select(m => m.Id)], at + new Vector2(160, 0)));
        Assert.NotNull(Arrive(world, group, 75));
        Assert.All(group, m => Assert.InRange(Vector2.Distance(m.Position, at + new Vector2(160, 0)), 0, 45));
        NoneStandsInAnother(world, [.. group, .. others]);
    }

    [Theory]
    [InlineData(true)]
    [InlineData(false)]
    public void Machines_sent_to_one_point_stand_round_it(bool crowds)
    {
        var world = New(crowds);
        var at = Open(world);
        var goal = at + new Vector2(80, 0);
        var group = Group(world, at, 20);
        foreach (var machine in group)
            world.Issue(new MoveCommand(Race.Red, [machine.Id], goal));
        Assert.Equal(crowds, Arrive(world, group, 75) is not null);
        if (!crowds)
            return;
        Assert.All(group, m => Assert.InRange(Vector2.Distance(m.Position, goal), 0, 45));
        NoneStandsInAnother(world, group);
    }

    [Fact]
    public void Enemies_do_not_go_through_each_other()
    {
        var world = New(crowds: true);
        var at = Open(world);
        var (mine, theirs) = (Group(world, at, 1)[0], Group(world, at + new Vector2(30, 0), 1, Race.Blue)[0]);
        mine.HitPoints = theirs.HitPoints = 100_000;
        world.Issue(new MoveCommand(Race.Red, [mine.Id], at + new Vector2(60, 0)));
        world.Issue(new MoveCommand(Race.Blue, [theirs.Id], at + new Vector2(-30, 0)));
        for (var i = 0; i < 15 / GameWorld.Dt; i++)
        {
            world.Step();
            Assert.True(Vector2.Distance(mine.Position, theirs.Position) >= mine.Radius + theirs.Radius - 0.05f);
        }
    }

    [Fact]
    public void A_saved_crowd_goes_on_as_it_was()
    {
        var world = New(crowds: true);
        var at = Open(world);
        var group = Group(world, at, 12);
        foreach (var machine in group)
            world.Issue(new MoveCommand(Race.Red, [machine.Id], at + new Vector2(80, 0)));
        for (var i = 0; i < 14 / GameWorld.Dt; i++)
            world.Step();
        var state = WorldState.Save(world);
        var again = New(crowds: true);
        WorldState.Load(again, state);
        for (var i = 0; i < 60 / GameWorld.Dt; i++)
        {
            world.Step();
            again.Step();
        }
        Assert.Equal(world.Machines.Select(m => (m.Id, m.Position)), again.Machines.Select(m => (m.Id, m.Position)));
        Assert.All(again.Machines.Where(m => m.Race == Race.Red), m => Assert.False(Under(m)));
    }
}
