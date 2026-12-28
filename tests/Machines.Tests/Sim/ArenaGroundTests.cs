using System.Numerics;
using Machines.Import.Model;
using Machines.Sim;
using Machines.Sim.Navigation;
using Machines.Sim.Survival;
using Machines.Sim.World;

namespace Machines.Tests.Sim;

/// <summary>
/// The arena's ground (data/planets/arena, made by tools/planet-maker/arena.py): the same for both teams to the cell, every
/// place reached by the smallest and by the largest hero, and closed all round.
/// </summary>
public class ArenaGroundTests
{
    /// <summary>What the largest hero (a Behemoth, 8.8 m) keeps from its middle to a wall, a little more than it needs.</summary>
    private const float Largest = 9;

    private static readonly Lazy<(GameWorld World, ArenaMap Map)> Made = new(() =>
    {
        var data = GameData.Load(RepoPaths.OriginalDataFolder());
        var world = MatchSetup.Create(data, "arena", "arena", new Dictionary<Race, Controller> { [Race.Red] = Controller.Ai, [Race.Blue] = Controller.Ai }, seed: 1);
        return (world, ArenaMap.Load(data, "arena") ?? throw new InvalidOperationException("arena.arena.json is missing"));
    });

    private static Vector2 Mirrored(Vector2 at) => new(Made.Value.World.Planet.Surface.Width - at.X, at.Y);

    /// <summary>The cells free on the ground as the map has it: without the pods the scenario sets for looking round.</summary>
    private static bool Free(int x, int y)
    {
        var (world, map) = Made.Value;
        var nav = world.Nav;
        var at = nav.Centre(x, y);
        return nav.IsFree(x, y, false) || Vector2.Distance(at, map.BaseA.Core.Position) < 35 || Vector2.Distance(at, map.BaseB.Core.Position) < 35;
    }

    [Fact]
    public void Both_halves_are_the_same()
    {
        var (world, map) = Made.Value;
        var (nav, surface) = (world.Nav, world.Planet.Surface);
        var unlike = 0;
        for (var y = 0; y < nav.Depth; y++)
            for (var x = 0; x < nav.Width / 2; x++)
                if (Free(x, y) != Free(nav.Width - 1 - x, y))
                    unlike++;
        Assert.Equal(0, unlike);
        // The heights the game shows and shoots over: columns, rows, spacing, then a row after the other.
        var file = File.ReadAllBytes(Path.Combine(RepoPaths.OriginalDataFolder(), "..", "..", "data", "planets", "arena", "heights.bin"));
        var (columns, rows) = (BitConverter.ToInt32(file, 0), BitConverter.ToInt32(file, 4));
        Assert.Equal(surface.Width, (columns - 1) * BitConverter.ToSingle(file, 8));
        float Height(int x, int y) => BitConverter.ToSingle(file, 12 + 4 * (y * columns + x));
        for (var y = 0; y < rows; y++)
            for (var x = 0; x < columns / 2; x++)
                Assert.True(Height(x, y) == Height(columns - 1 - x, y), $"the heights differ at {x}, {y}");

        Assert.Equal(Mirrored(map.BaseA.Core.Position), map.BaseB.Core.Position);
        Assert.All(map.Lanes, lane =>
        {
            Assert.Equal(lane.Way.Select(p => Mirrored(p.Position)).Reverse(), lane.Way.Select(p => p.Position));
            Assert.Equal(Mirrored(lane.A.Gate.Position), lane.B.Gate.Position);
            Assert.Equal(lane.A.Towers.Select(t => Mirrored(t.Position)), lane.B.Towers.Select(t => t.Position));
        });
        Assert.All(map.Points, p => Assert.Equal(Mirrored(p.Position), p.Position));
        Assert.Equal(Mirrored(map.Boss.Position), map.Boss.Position);
    }

    [Theory]
    [InlineData(0f)]
    [InlineData(Largest)]
    public void Every_place_is_reached_and_no_ground_leads_out(float radius)
    {
        var (world, map) = Made.Value;
        var nav = world.Nav;
        var room = Room(nav, radius);
        var seen = new bool[nav.Width, nav.Depth];
        var open = new Queue<(int X, int Y)>();
        // From before A's core.
        var start = nav.Cell(map.Lanes[0].Way[0].Position);
        Assert.True(room[start.X, start.Y]);
        open.Enqueue(start);
        seen[start.X, start.Y] = true;
        while (open.TryDequeue(out var cell))
        {
            Assert.True(cell.X > 1 && cell.Y > 1 && cell.X < nav.Width - 2 && cell.Y < nav.Depth - 2, $"the ground runs out of the map at {nav.Centre(cell.X, cell.Y)}");
            foreach (var (x, y) in new[] { (cell.X + 1, cell.Y), (cell.X - 1, cell.Y), (cell.X, cell.Y + 1), (cell.X, cell.Y - 1) })
                if (room[x, y] && !seen[x, y])
                {
                    seen[x, y] = true;
                    open.Enqueue((x, y));
                }
        }
        var places = map.Lanes.SelectMany(l => l.Way.Select(p => p.Position))
            .Concat(map.Points.Select(p => p.Position)).Append(map.Boss.Position)
            .Append(map.BaseB.Core.Position + new Vector2(-40, 0));
        Assert.All(places, at => Assert.True(seen[nav.Cell(at).X, nav.Cell(at).Y], $"{at} is not reached"));

        // Nothing else is open: no pocket a machine could be set down or thrown into, beside the odd cell between rocks.
        var pockets = 0;
        for (var y = 0; y < nav.Depth; y++)
            for (var x = 0; x < nav.Width; x++)
                if (room[x, y] && !seen[x, y])
                    pockets++;
        Assert.True(pockets == 0, $"{pockets} open cells are cut off for a radius of {radius}");
    }

    [Fact]
    public void Nothing_drives_into_the_lake()
    {
        var nav = Made.Value.World.Nav;
        var lake = nav.Cell(new Vector2(640, 800));
        Assert.False(nav.IsFree(lake.X, lake.Y, false));
        Assert.False(nav.IsFree(lake.X, lake.Y, true));
    }

    /// <summary>The cells a machine of this radius can have its middle on.</summary>
    private static bool[,] Room(NavGrid nav, float radius)
    {
        var room = new bool[nav.Width, nav.Depth];
        var reach = (int)MathF.Ceiling(radius / nav.CellSize);
        for (var y = 0; y < nav.Depth; y++)
            for (var x = 0; x < nav.Width; x++)
            {
                room[x, y] = Free(x, y);
                for (var j = -reach; j <= reach && room[x, y]; j++)
                    for (var i = -reach; i <= reach && room[x, y]; i++)
                    {
                        // To the near side of the cell, not its middle.
                        var (dx, dy) = (MathF.Max(0, MathF.Abs(i) - 0.5f) * nav.CellSize, MathF.Max(0, MathF.Abs(j) - 0.5f) * nav.CellSize);
                        if (dx * dx + dy * dy < radius * radius && (x + i < 0 || y + j < 0 || x + i >= nav.Width || y + j >= nav.Depth || !Free(x + i, y + j)))
                            room[x, y] = false;
                    }
            }
        return room;
    }
}
