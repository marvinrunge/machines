using System.Numerics;
using System.Runtime.CompilerServices;
using Machines.Import.Model;

namespace Machines.Sim.Navigation;

/// <summary>
/// A walkability grid over the planet, built from the original obstacle polygons (<c>.csp</c>) and the
/// footprints of buildings, or from a ship deck's cells (<see cref="Deck"/>). Paths are found with A* and then straightened.
/// </summary>
/// <remarks>
/// The original used a visibility graph over the same polygons; a grid gives the same walls with far less code.
/// Water obstacles block everything except hover and glider machines (a remake rule).
/// A deck's grid is fine (1 m cells, <see cref="Fine"/>): there a machine also needs room for its size (<see cref="Mobility.Size"/>:
/// each cell knows how far its middle is from the nearest blocked cell), and the ducts admit only machines that crawl.
/// The original planets' grid is coarse (4 m) and knows only the water, so every query on it is what it always was.
/// </remarks>
public sealed class NavGrid
{
    /// <summary>The cell size of the original planets' grid.</summary>
    public const float CoarseCellSize = 4f;

    private readonly byte[] _static;   // 0 free, 1 obstacle, 2 water, 3 duct (crawl only)
    private readonly int[] _buildings; // number of building footprints covering the cell

    // On a fine grid: the largest size class (Mobility.Size) each cell has room for, for machines that keep out of ducts
    // (ducts count as blocked) and for machines that crawl (ducts count as open). Null on a coarse grid.
    private readonly byte[]? _roomLand;
    private readonly byte[]? _roomCrawl;

    public NavGrid(float width, float depth, IEnumerable<Obstacle> obstacles)
    {
        CellSize = CoarseCellSize;
        Width = (int)MathF.Ceiling(width / CellSize);
        Depth = (int)MathF.Ceiling(depth / CellSize);
        _static = new byte[Width * Depth];
        _buildings = new int[Width * Depth];

        foreach (var obstacle in obstacles)
            Rasterise(obstacle);
    }

    /// <summary>
    /// The fine grid of a ship deck: a cell for each of its 1 m cells. Walls, high stacks, grates and cover block; ducts and their lips
    /// admit only machines that crawl; floor, catwalks and door slots are open (a closed door is an artefact on its slot).
    /// </summary>
    public NavGrid(Deck deck)
    {
        CellSize = 1;
        Fine = true;
        Width = deck.Width;
        Depth = deck.Depth;
        _static = new byte[Width * Depth];
        _buildings = new int[Width * Depth];
        for (var y = 0; y < Depth; y++)
        {
            for (var x = 0; x < Width; x++)
            {
                _static[y * Width + x] = deck.Cell(x, y) switch
                {
                    DeckCell.Floor or DeckCell.Catwalk or DeckCell.Door => 0,
                    DeckCell.Duct or DeckCell.Lip => 3,
                    _ => 1,
                };
            }
        }
        GapScale = deck.GapScale;
        _roomLand = new byte[Width * Depth];
        _roomCrawl = new byte[Width * Depth];
        Measure(0, 0, Width - 1, Depth - 1);
    }

    /// <summary>A cell's side in metres: 4 on the original planets, 1 on a ship deck.</summary>
    public float CellSize { get; }

    /// <summary>Whether what flies passes over solid ground, rocks and ridges (<see cref="World.MatchOptions.OverRock"/>); buildings stay in its way. Set before the match begins, never on a deck.</summary>
    public bool OverRock { get; internal set; }

    /// <summary>Whether this is a ship deck's fine grid, where machines need room for their size and only crawlers enter ducts.</summary>
    public bool Fine { get; }

    /// <summary>
    /// How many times its plan the deck was scaled (<see cref="Deck.GapScale"/>; 1 on the original planets): a size class needs
    /// that many times its room on land (<see cref="Mobility.Room(int, int)"/>), while a crawler keeps its own, as the crawl
    /// ducts keep their cross-section.
    /// </summary>
    public int GapScale { get; } = 1;

    public int Width { get; }
    public int Depth { get; }

    public (int X, int Y) Cell(Vector2 p) =>
        (Math.Clamp((int)(p.X / CellSize), 0, Width - 1), Math.Clamp((int)(p.Y / CellSize), 0, Depth - 1));

    public Vector2 Centre(int x, int y) => new((x + 0.5f) * CellSize, (y + 0.5f) * CellSize);

    public bool IsFree(int x, int y, bool crossesWater) => IsFree(x, y, crossesWater ? Mobility.Waterborne : Mobility.Land);

    public bool IsFree(int x, int y, Mobility mobility)
    {
        if (x < 0 || y < 0 || x >= Width || y >= Depth)
            return false;
        var index = y * Width + x;
        if (_buildings[index] != 0)
            return false;
        var open = _static[index] switch { 0 => true, 2 => mobility.Water, 3 => mobility.Crawl, _ => mobility.Air && OverRock };
        if (!open || mobility.Size <= 0 || _roomLand is null)
            return open;
        return (mobility.Crawl ? _roomCrawl! : _roomLand)[index] >= mobility.Size;
    }

    public bool IsFree(Vector2 p, bool crossesWater) => IsFree(p, crossesWater ? Mobility.Waterborne : Mobility.Land);

    public bool IsFree(Vector2 p, Mobility mobility)
    {
        var (x, y) = Cell(p);
        return IsFree(x, y, mobility);
    }

    /// <summary>Whether the ground itself is passable at a point, whatever building stands on it.</summary>
    public bool IsGround(Vector2 p, bool crossesWater) => IsGround(p, crossesWater ? Mobility.Waterborne : Mobility.Land);

    /// <summary>Whether the ground itself is passable at a point, whatever building stands on it.</summary>
    public bool IsGround(Vector2 p, Mobility mobility)
    {
        var (x, y) = Cell(p);
        return _static[y * Width + x] switch { 0 => true, 2 => mobility.Water, 3 => mobility.Crawl, _ => mobility.Air && OverRock };
    }

    /// <summary>On a fine grid, the largest size class (<see cref="Mobility.Size"/>) a cell has room for; 0 for a blocked one.</summary>
    public int RoomAt(int x, int y, bool crawl) =>
        _roomLand is null || x < 0 || y < 0 || x >= Width || y >= Depth ? 0 : (crawl ? _roomCrawl! : _roomLand)[y * Width + x];

    /// <summary>Marks (or unmarks) a building footprint as blocked.</summary>
    public void SetBuilding((Vector2 Min, Vector2 Max) footprint, bool present)
    {
        StopAhead(wait: true);
        var (x0, y0) = Cell(footprint.Min);
        var (x1, y1) = Cell(footprint.Max);
        for (var y = y0; y <= y1; y++)
            for (var x = x0; x <= x1; x++)
                _buildings[y * Width + x] += present ? 1 : -1;
        Changed(x0, y0, x1, y1);
    }

    /// <summary>
    /// Marks (or unmarks) the cells a polygon covers as blocked, as building footprints are: an active artefact's
    /// boundary (MachLogArtefact::addObstaclePolygon).
    /// </summary>
    public void SetArea(IReadOnlyList<Vector2> polygon, bool present)
    {
        StopAhead(wait: true);
        var (x0, y0, x1, y1) = Cover(polygon, present ? 1 : -1);
        Changed(x0, y0, x1, y1);
    }

    /// <summary>Adds <paramref name="by"/> to the building count of each cell a polygon covers; the box it covered.</summary>
    private (int X0, int Y0, int X1, int Y1) Cover(IReadOnlyList<Vector2> polygon, int by)
    {
        var (x0, y0) = Cell(new Vector2(polygon.Min(p => p.X), polygon.Min(p => p.Y)));
        var (x1, y1) = Cell(new Vector2(polygon.Max(p => p.X), polygon.Max(p => p.Y)));
        var covered = 0;
        for (var y = y0; y <= y1; y++)
            for (var x = x0; x <= x1; x++)
                if (Contains(polygon, Centre(x, y)))
                {
                    _buildings[y * Width + x] += by;
                    covered++;
                }
        // A polygon smaller than a cell (a palm's trunk) still blocks the cell it stands in.
        if (covered == 0)
        {
            var middle = polygon.Aggregate(Vector2.Zero, (sum, p) => sum + p) / polygon.Count;
            var (x, y) = Cell(middle);
            _buildings[y * Width + x] += by;
        }
        return (x0, y0, x1, y1);
    }

    /// <summary>
    /// Whether blocking the cells a polygon covers (as <see cref="SetArea"/> would) cuts a way: free cells round it that were
    /// one connected area for a way of moving fall into two or more. Asked before something is set down on open floor (a
    /// story's falling debris beside a machine), so it does not shut a lane or a doorway; the grid is left as it was.
    /// The cells are blocked for the question alone: the room round them is measured again and put back, but the regions
    /// and the machines' flow fields are kept (the grid comes back exactly as it was), and the cells round the polygon are
    /// found again by a flood from one of them that stops once it has reached the others. A ring search for a place to set
    /// a piece down asks this a couple of hundred times in one tick; labelling the whole deck each time stalled the tick.
    /// </summary>
    public bool Cuts(IReadOnlyList<Vector2> polygon, Mobility mobility, int margin = 4)
    {
        var (x0, y0) = Cell(new Vector2(polygon.Min(p => p.X), polygon.Min(p => p.Y)));
        var (x1, y1) = Cell(new Vector2(polygon.Max(p => p.X), polygon.Max(p => p.Y)));
        (x0, y0, x1, y1) = (Math.Max(0, x0 - margin), Math.Max(0, y0 - margin), Math.Min(Width - 1, x1 + margin), Math.Min(Depth - 1, y1 + margin));
        var before = new SortedDictionary<int, List<int>>();
        for (var y = y0; y <= y1; y++)
            for (var x = x0; x <= x1; x++)
                if (Region(x, y, mobility) is var region and not 0)
                {
                    if (!before.TryGetValue(region, out var cells))
                        before[region] = cells = [];
                    cells.Add(y * Width + x);
                }
        var (bx0, by0, bx1, by1) = Cover(polygon, 1);
        if (_roomLand is not null)
            Measure(bx0 - RoomReach, by0 - RoomReach, bx1 + RoomReach, by1 + RoomReach);
        try
        {
            foreach (var cells in before.Values)
            {
                var free = cells.Where(c => IsFree(c % Width, c / Width, mobility)).ToList();
                if (free.Count > 1 && !Joined(free, mobility))
                    return true;
            }
            return false;
        }
        finally
        {
            Cover(polygon, -1);
            if (_roomLand is not null)
                Measure(bx0 - RoomReach, by0 - RoomReach, bx1 + RoomReach, by1 + RoomReach);
        }
    }

    // The flood's marks: a cell is seen in the flood whose number it holds.
    private int[]? _floodSeen;
    private int _flood;

    /// <summary>Whether free cells are all one connected area, moving as the path search does: a flood from the first until it has reached every other.</summary>
    private bool Joined(List<int> cells, Mobility mobility)
    {
        _floodSeen ??= new int[Width * Depth];
        if (++_flood == int.MaxValue)
        {
            Array.Clear(_floodSeen);
            _flood = 1;
        }
        var targets = new HashSet<int>(cells);
        var queue = new Queue<int>();
        _floodSeen[cells[0]] = _flood;
        targets.Remove(cells[0]);
        queue.Enqueue(cells[0]);
        while (queue.Count > 0 && targets.Count > 0)
        {
            var current = queue.Dequeue();
            var (cx, cy) = (current % Width, current / Width);
            for (var dy = -1; dy <= 1; dy++)
            {
                for (var dx = -1; dx <= 1; dx++)
                {
                    var (nx, ny) = (cx + dx, cy + dy);
                    if ((dx == 0 && dy == 0) || !IsFree(nx, ny, mobility) || _floodSeen[ny * Width + nx] == _flood)
                        continue;
                    if (dx != 0 && dy != 0 && (!IsFree(cx + dx, cy, mobility) || !IsFree(cx, cy + dy, mobility)))
                        continue;
                    _floodSeen[ny * Width + nx] = _flood;
                    targets.Remove(ny * Width + nx);
                    queue.Enqueue(ny * Width + nx);
                }
            }
        }
        return targets.Count == 0;
    }

    /// <summary>The cells buildings and artefacts cover, and how many each (a saved state's, <see cref="World.WorldState"/>).</summary>
    internal IReadOnlyList<(int Cell, int By)> Blocked()
    {
        var blocked = new List<(int, int)>();
        for (var i = 0; i < _buildings.Length; i++)
        {
            if (_buildings[i] != 0)
                blocked.Add((i, _buildings[i]));
        }
        return blocked;
    }

    /// <summary>Exactly these cells covered, whatever was before: the grid of a saved state put back.</summary>
    internal void Block(IReadOnlyList<(int Cell, int By)> blocked)
    {
        StopAhead(wait: true);
        Array.Clear(_buildings);
        foreach (var (cell, by) in blocked)
            _buildings[cell] = by;
        Changed(0, 0, Width - 1, Depth - 1);
    }

    /// <summary>Cells in a box were blocked or opened: the room round them is measured again, and the regions and fields forgotten.</summary>
    private void Changed(int x0, int y0, int x1, int y1)
    {
        if (_roomLand is not null)
            Measure(x0 - RoomReach, y0 - RoomReach, x1 + RoomReach, y1 + RoomReach);
        ForgetRegions();
        ReleaseFields();
    }

    // ---- room (fine grids) ----------------------------------------------------------------------

    // How far round a cell a blocked cell can take room from the largest class: one 4 cells off is 3.5 m from the middle,
    // which the largest class still accepts (on a deck scaled 2x, one 7 cells off is 6.5 m).
    private int RoomReach => Mobility.Largest * GapScale;

    /// <summary>
    /// Works out the room of the cells in a box: for each, the distance from its middle to the nearest point of a blocked
    /// cell (or the grid's edge), as the largest size class it admits. In whole numbers (twice the distance, squared), so it
    /// is the same on every machine, and as tools/deck/deck.mjs measures it.
    /// </summary>
    private void Measure(int x0, int y0, int x1, int y1)
    {
        (x0, y0, x1, y1) = (Math.Max(0, x0), Math.Max(0, y0), Math.Min(Width - 1, x1), Math.Min(Depth - 1, y1));
        for (var y = y0; y <= y1; y++)
        {
            for (var x = x0; x <= x1; x++)
            {
                _roomLand![y * Width + x] = Room(x, y, crawl: false, GapScale);
                _roomCrawl![y * Width + x] = Room(x, y, crawl: true, 1);
            }
        }
    }

    private bool BlocksRoom(int x, int y, bool crawl)
    {
        if (x < 0 || y < 0 || x >= Width || y >= Depth)
            return true;
        var index = y * Width + x;
        return _buildings[index] != 0 || _static[index] switch { 0 => false, 3 => !crawl, _ => true };
    }

    private byte Room(int x, int y, bool crawl, int scale)
    {
        if (BlocksRoom(x, y, crawl))
            return 0;
        var nearest = int.MaxValue;
        var reach = Mobility.Largest * scale;
        // Ring by ring outward (the same answer as the whole square, sooner by a wall, where most cells of a deck are): a cell
        // r rings out is at least (2r - 1)^2 away, so once that is no nearer than the nearest blocked cell found (or than the
        // largest class needs) nothing further out can change the class; and one too near for the smallest class is 0 at once.
        var enough = Mobility.RoomSquared4(Mobility.Largest, scale);
        var least = Mobility.RoomSquared4(1, scale);
        for (var r = 1; r <= reach; r++)
        {
            if ((2 * r - 1) * (2 * r - 1) >= Math.Min(nearest, enough))
                break;
            for (var dy = -r; dy <= r; dy++)
            {
                var step = dy == -r || dy == r ? 1 : 2 * r;
                for (var dx = -r; dx <= r; dx += step)
                {
                    if (!BlocksRoom(x + dx, y + dy, crawl))
                        continue;
                    // From the middle to the nearest point of the blocked square, doubled: 2|d| - 1 along each axis.
                    var (ax, ay) = (Math.Max(0, 2 * Math.Abs(dx) - 1), Math.Max(0, 2 * Math.Abs(dy) - 1));
                    nearest = Math.Min(nearest, ax * ax + ay * ay);
                }
            }
            if (nearest < least)
                return 0;
        }
        for (var size = Mobility.Largest; size > 0; size--)
        {
            if (nearest >= Mobility.RoomSquared4(size, scale))
                return (byte)size;
        }
        return 0;
    }

    // ---- regions --------------------------------------------------------------------------------

    // For each way of moving (on land; across water too), the connected area each free cell belongs to,
    // numbered from 1 (0: blocked). Worked out again after buildings change.
    private readonly int[]?[] _regions = new int[]?[16];

    /// <summary>The connected area a free cell belongs to (0 for a blocked one), moving as the path search does.</summary>
    public int Region(int x, int y, bool crossesWater) => Region(x, y, crossesWater ? Mobility.Waterborne : Mobility.Land);

    /// <summary>The connected area a free cell belongs to (0 for a blocked one), moving as the path search does.</summary>
    public int Region(int x, int y, Mobility mobility)
    {
        var regions = _regions[KeyOf(mobility)] ??= Label(mobility);
        return regions[y * Width + x];
    }

    /// <summary>The caches' key for a way of moving: on a coarse grid only the water tells them apart.</summary>
    private int KeyOf(Mobility mobility) => Fine ? mobility.Key : mobility.Air && OverRock ? 2 : mobility.Water ? 1 : 0;

    private int[] Label(Mobility mobility)
    {
        var regions = new int[Width * Depth];
        var stack = new Stack<int>();
        var next = 0;
        for (var start = 0; start < regions.Length; start++)
        {
            if (regions[start] != 0 || !IsFree(start % Width, start / Width, mobility))
                continue;
            regions[start] = ++next;
            stack.Push(start);
            while (stack.Count > 0)
            {
                var current = stack.Pop();
                var (cx, cy) = (current % Width, current / Width);
                for (var dy = -1; dy <= 1; dy++)
                {
                    for (var dx = -1; dx <= 1; dx++)
                    {
                        var (nx, ny) = (cx + dx, cy + dy);
                        if ((dx == 0 && dy == 0) || !IsFree(nx, ny, mobility) || regions[ny * Width + nx] != 0)
                            continue;
                        if (dx != 0 && dy != 0 && (!IsFree(cx + dx, cy, mobility) || !IsFree(cx, cy + dy, mobility)))
                            continue;
                        regions[ny * Width + nx] = next;
                        stack.Push(ny * Width + nx);
                    }
                }
            }
        }
        return regions;
    }

    private void ForgetRegions()
    {
        Array.Clear(_regions);
        Array.Clear(_walkable);
        _nearestIn.Clear();
    }

    // For each way of moving (by KeyOf), whether each cell is free (IsFree), for the searches; worked out again after the
    // grid changes. A search made ahead on another thread reads only this, never the grid itself.
    private readonly bool[]?[] _walkable = new bool[]?[16];

    private bool[] Walkable(Mobility mobility)
    {
        var key = KeyOf(mobility);
        if (_walkable[key] is { } known)
            return known;
        // As IsFree has it, cell by cell.
        var walk = new bool[Width * Depth];
        for (var y = 0; y < Depth; y++)
            for (var x = 0; x < Width; x++)
                walk[y * Width + x] = IsFree(x, y, mobility);
        return _walkable[key] = walk;
    }

    // The answers of NearestIn until the regions change: machines sent at something out of reach (across a gap
    // in space on deepspac) ask the same again every tick, and from far away the rings are many.
    private readonly Dictionary<(int Cell, int Region, int Mobility), (int X, int Y)?> _nearestIn = [];

    /// <summary>The cell nearest to <paramref name="cell"/> in a region, searching ring by ring.</summary>
    private (int X, int Y)? NearestIn((int X, int Y) cell, int region, Mobility mobility)
    {
        var key = (Index(cell), region, KeyOf(mobility));
        if (_nearestIn.TryGetValue(key, out var nearest))
            return nearest;
        if (_nearestIn.Count >= 4096)
            _nearestIn.Clear();
        return _nearestIn[key] = Nearest(cell, (x, y) => Region(x, y, mobility) == region, Math.Max(Width, Depth));
    }

    /// <summary>The free cell nearest to <paramref name="cell"/>, at most 40 cells away.</summary>
    private (int X, int Y)? NearestFree((int X, int Y) cell, Mobility mobility) =>
        Nearest(cell, (x, y) => IsFree(x, y, mobility), 40);

    /// <summary>The middle of the free cell nearest to <paramref name="p"/>, at most 40 cells away, or null.</summary>
    public Vector2? NearestFreePoint(Vector2 p, bool crossesWater) => NearestFreePoint(p, crossesWater ? Mobility.Waterborne : Mobility.Land);

    /// <summary>The middle of the free cell nearest to <paramref name="p"/>, at most 40 cells away, or null.</summary>
    public Vector2? NearestFreePoint(Vector2 p, Mobility mobility) =>
        NearestFree(Cell(p), mobility) is { } cell ? Centre(cell.X, cell.Y) : null;

    /// <summary>A point itself if it lies in a region, or else the middle of the region's nearest cell; null if there is none.</summary>
    public Vector2? NearestPointIn(Vector2 p, int region, bool crossesWater) =>
        NearestPointIn(p, region, crossesWater ? Mobility.Waterborne : Mobility.Land);

    /// <summary>A point itself if it lies in a region, or else the middle of the region's nearest cell; null if there is none.</summary>
    public Vector2? NearestPointIn(Vector2 p, int region, Mobility mobility)
    {
        var cell = Cell(p);
        if (Region(cell.X, cell.Y, mobility) == region)
            return p;
        return NearestIn(cell, region, mobility) is { } near ? Centre(near.X, near.Y) : null;
    }

    /// <summary>Whether a point lies on the planet.</summary>
    public bool OnPlanet(Vector2 p) => p.X >= 0 && p.Y >= 0 && p.X < Width * CellSize && p.Y < Depth * CellSize;

    private (int X, int Y)? Nearest((int X, int Y) cell, Func<int, int, bool> accept, int rings)
    {
        for (var r = 0; r < rings; r++)
        {
            (int, int)? best = null;
            var bestDistance = int.MaxValue;
            for (var dy = -r; dy <= r; dy++)
            {
                // Only the ring itself: its top and bottom rows whole, of the rows between their two ends.
                var step = Math.Abs(dy) == r ? 1 : 2 * r;
                for (var dx = -r; dx <= r; dx += step)
                {
                    var (x, y) = (cell.X + dx, cell.Y + dy);
                    if (x < 0 || y < 0 || x >= Width || y >= Depth || !accept(x, y))
                        continue;
                    var d = dx * dx + dy * dy;
                    if (d < bestDistance)
                    {
                        bestDistance = d;
                        best = (x, y);
                    }
                }
            }
            if (best is not null)
                return best;
        }
        return null;
    }

    /// <summary>True when nothing in the static map or buildings blocks the footprint.</summary>
    public bool IsAreaFree((Vector2 Min, Vector2 Max) area)
    {
        var (x0, y0) = Cell(area.Min);
        var (x1, y1) = Cell(area.Max);
        for (var y = y0; y <= y1; y++)
            for (var x = x0; x <= x1; x++)
                if (!IsFree(x, y, Mobility.Land))
                    return false;
        return area.Min.X >= 0 && area.Min.Y >= 0 && area.Max.X <= Width * CellSize && area.Max.Y <= Depth * CellSize;
    }

    /// <summary>
    /// A path from start to goal as a list of waypoints (excluding the start). If the goal cannot be reached
    /// (blocked, or cut off by water or cliffs), the path ends at the nearest cell that can. Returns an empty list
    /// when nothing is reachable.
    /// </summary>
    public List<Vector2> FindPath(Vector2 start, Vector2 goal, bool crossesWater, int maxExpanded = 60_000) =>
        FindPath(start, goal, crossesWater ? Mobility.Waterborne : Mobility.Land, maxExpanded);

    /// <summary>The same for a way of moving that may need room and crawl (on a deck's fine grid).</summary>
    public List<Vector2> FindPath(Vector2 start, Vector2 goal, Mobility mobility, int maxExpanded = 60_000)
    {
        Calls++;
        var from = Cell(start);

        // A machine standing in a blocked cell (next to a fresh building, or set down on rock) first walks out to
        // the nearest free cell.
        if (!IsFree(from.X, from.Y, mobility))
        {
            if (NearestFree(from, mobility) is not { } exit)
                return [];
            var outside = Centre(exit.X, exit.Y);
            return [outside, .. FindPath(outside, goal, mobility, maxExpanded)];
        }

        // A goal in another area would have the search comb through everything reachable; aim for the nearest
        // reachable cell instead.
        var reachable = Region(from.X, from.Y, mobility);
        var goalCell = Cell(goal);
        var goalReachable = Region(goalCell.X, goalCell.Y, mobility) == reachable;
        if (NearestIn(goalCell, reachable, mobility) is not { } to)
            return [];
        // A blocked goal right beside it (a building to attack or work on) it drives up to; one across a gap it
        // cannot cross it leaves be.
        if (from == to)
            return goalReachable || !IsFree(goalCell.X, goalCell.Y, mobility) && Borders(to, goal, mobility) ? [goal] : [];

        // In the open, the search and straightening below end in the straight line anyway.
        if (goalReachable && LineOfSight(start, goal, mobility))
            return [goal];

        var goalIndex = Index(to);
        var cells = FieldPath(from, to, mobility) ?? SearchPath(from, to, mobility, maxExpanded);
        if (cells.Count == 0)
            return [];

        var points = cells.Select(c => Centre(c % Width, c / Width)).ToList();
        if (cells[^1] == goalIndex && goalReachable)
            points[^1] = goal;
        return Smooth(start, points, mobility);
    }

    /// <summary>A* from one cell towards another: the cells walked (without the start), ending as near as it got.</summary>
    private List<int> SearchPath((int X, int Y) from, (int X, int Y) to, Mobility mobility, int maxExpanded)
    {
        Searches++;
        // A search made ahead for this very trip (SearchAhead) found what this one would: the same cells, as many expanded.
        if (TakeAhead((Index(from), Index(to), KeyOf(mobility), maxExpanded)) is { } found)
        {
            TakenAhead++;
            ExpandedAhead += found.Expanded;
            Expanded += found.Expanded;
            if (found.Expanded >= maxExpanded) GaveUp++;
            return [.. found.Cells];
        }
        var (cells, expanded) = Search(_space, from, to, Walkable(mobility), maxExpanded, null)!.Value;
        Expanded += expanded;
        if (expanded >= maxExpanded) GaveUp++;
        return cells;
    }

    /// <summary>
    /// The A* itself, in <paramref name="space"/>'s bookkeeping, over <paramref name="walk"/> (<see cref="Walkable"/>): the
    /// cells walked and how many were expanded; null when <paramref name="stop"/> said to stop (a search made ahead that is
    /// no longer wanted). Reads nothing of the grid but its size, so it may run on another thread.
    /// </summary>
    private (List<int> Cells, int Expanded)? Search(SearchSpace space, (int X, int Y) from, (int X, int Y) to, bool[] walk, int maxExpanded, StrongBox<bool>? stop)
    {
        var (width, depth) = (Width, Depth);
        Span<bool> around = stackalloc bool[9];
        // The search's bookkeeping lives in arrays reused from search to search; a cell's entries count only
        // when it was touched in this search.
        space.Stamp++;
        var open = space.Open;
        open.Clear();
        space.Fit(width * depth);
        var (cost, cameFrom, touched, stamp) = (space.Cost, space.CameFrom, space.Touched, space.Stamp);
        var start = from.Y * width + from.X;
        cost[start] = 0;
        touched[start] = stamp;
        open.Enqueue(start, Heuristic(from, to));
        var goalIndex = to.Y * width + to.X;
        var expanded = 0;
        var best = start;
        var bestH = Heuristic(from, to);

        while (open.Count > 0 && expanded++ < maxExpanded)
        {
            if (stop is not null && (expanded & 1023) == 0 && Volatile.Read(ref stop.Value))
                return null;
            var current = open.Dequeue();
            if (current == goalIndex)
            {
                best = current;
                break;
            }

            var (cx, cy) = (current % width, current / width);
            var currentCost = cost[current];
            var h = Heuristic((cx, cy), to);
            if (h < bestH)
            {
                bestH = h;
                best = current;
            }

            // The cell's neighbourhood, free or not, looked up once.
            for (var dy = -1; dy <= 1; dy++)
            {
                for (var dx = -1; dx <= 1; dx++)
                {
                    var (x, y) = (cx + dx, cy + dy);
                    around[(dy + 1) * 3 + dx + 1] = (uint)x < (uint)width && (uint)y < (uint)depth && walk[y * width + x];
                }
            }
            for (var dy = -1; dy <= 1; dy++)
            {
                for (var dx = -1; dx <= 1; dx++)
                {
                    if (dx == 0 && dy == 0)
                        continue;
                    var (nx, ny) = (cx + dx, cy + dy);
                    if (!around[(dy + 1) * 3 + dx + 1])
                        continue;
                    // No cutting corners past blocked cells.
                    if (dx != 0 && dy != 0 && (!around[4 + dx] || !around[(dy + 1) * 3 + 1]))
                        continue;

                    var next = ny * width + nx;
                    var nextCost = currentCost + (dx != 0 && dy != 0 ? 1.4142f : 1f);
                    if (touched[next] == stamp && cost[next] <= nextCost)
                        continue;
                    cost[next] = nextCost;
                    touched[next] = stamp;
                    cameFrom[next] = current;
                    open.Enqueue(next, nextCost + Heuristic((nx, ny), to));
                }
            }
        }

        var cells = new List<int>();
        for (var c = best; c != start; c = cameFrom[c])
            cells.Add(c);
        cells.Reverse();
        return (cells, expanded);
    }

    // ---- searches made ahead --------------------------------------------------------------------

    /// <summary>
    /// Whether <see cref="SearchAhead"/> may search on other threads (the game sets it): commands given in one tick are
    /// carried out at the start of the next, so their searches can run in between, while the frames are drawn, instead
    /// of all in that tick's frame. Off, nothing is searched ahead.
    /// </summary>
    public bool Ahead { get; set; }

    // The searches made ahead, by the trip they are for (start cell, goal cell, way of moving, most cells); each finds
    // exactly what the search in the tick would (the same A*, in a bookkeeping of its own, over the same free cells), and
    // none outlives a change of the grid, which stops them first. Told to stop together, by the box they share.
    private readonly Dictionary<(int From, int To, int Mobility, int Most), Task<(List<int> Cells, int Expanded)?>> _ahead = [];
    private StrongBox<bool> _stopAhead = new(false);

    /// <summary>
    /// Starts the searches the trips will need, each on a thread of its own, as far as they can be told now: a trip whose
    /// path the tick would find without a search (in the open, out of reach, or from a blocked cell) is left out, and
    /// what the tick asks for after all is searched there as ever. Searches made ahead and not taken are let go.
    /// </summary>
    public void SearchAhead(IEnumerable<(Vector2 Start, Vector2 Goal, Mobility Mobility)> trips)
    {
        if (!Ahead)
            return;
        StopAhead(wait: false);
        var goals = new Dictionary<(int Goal, int Mobility), int>();
        foreach (var (start, goal, mobility) in trips)
        {
            var from = Cell(start);
            if (!IsFree(from.X, from.Y, mobility))
                continue;
            // As FindPath goes about it, on this thread: the regions and the nearest cell are worked out here.
            var reachable = Region(from.X, from.Y, mobility);
            var goalCell = Cell(goal);
            var goalReachable = Region(goalCell.X, goalCell.Y, mobility) == reachable;
            if (NearestIn(goalCell, reachable, mobility) is not { } to || from == to || goalReachable && LineOfSight(start, goal, mobility))
                continue;
            var stop = _stopAhead;
            var way = KeyOf(mobility);
            var free = Walkable(mobility);
            // Two or more sent to one cell share a search there (FieldPath): it is spread ahead, the whole of it.
            if ((goals[(Index(to), way)] = goals.GetValueOrDefault((Index(to), way)) + 1) == 2)
            {
                var (goalIndex, cells) = (Index(to), Width * Depth);
                _fieldsAhead[(goalIndex, way)] = Task.Run(() =>
                {
                    var field = new SharedField(System.Buffers.ArrayPool<float>.Shared.Rent(cells), System.Buffers.ArrayPool<bool>.Shared.Rent(cells));
                    Array.Fill(field.Cost, float.PositiveInfinity, 0, cells);
                    Array.Clear(field.Settled, 0, cells);
                    field.Cost[goalIndex] = 0;
                    field.Open.Enqueue(goalIndex, 0);
                    return Spread(field, -1, free, stop) ? field : null;
                });
            }
            // The first of them searches on its own, the others walk the shared search.
            var key = (Index(from), Index(to), way, 60_000);
            if (_ahead.ContainsKey(key) || goals[(Index(to), way)] > 1)
                continue;
            StartedAhead++;
            _ahead[key] = Task.Run(() => Search(_worker ??= new SearchSpace(), from, to, free, key.Item4, stop));
        }
    }

    // The shared searches spread ahead, by their goal cell and way of moving.
    private readonly Dictionary<(int Goal, int Mobility), Task<SharedField?>> _fieldsAhead = [];

    /// <summary>The shared search spread ahead for a goal, waited for if it is still spreading; null if there is none.</summary>
    private SharedField? TakeFieldAhead((int, int) key)
    {
        if (_fieldsAhead.Count == 0 || !_fieldsAhead.Remove(key, out var task))
            return null;
        try
        {
            return task.Result;
        }
        catch (AggregateException)
        {
            return null;
        }
    }

    /// <summary>Whether a search made ahead is still going: the next tick would wait for it.</summary>
    public bool AheadRunning
    {
        get
        {
            foreach (var task in _ahead.Values)
                if (!task.IsCompleted)
                    return true;
            foreach (var task in _fieldsAhead.Values)
                if (!task.IsCompleted)
                    return true;
            return false;
        }
    }

    /// <summary>The search made ahead for a trip, waited for if it is still going; null if there is none.</summary>
    private (List<int> Cells, int Expanded)? TakeAhead((int, int, int, int) key)
    {
        if (_ahead.Count == 0 || !_ahead.Remove(key, out var task))
            return null;
        try
        {
            return task.Result;
        }
        catch (AggregateException)
        {
            return null;
        }
    }

    // Searches told to stop that may still be running.
    private readonly List<Task> _stopping = [];

    /// <summary>Tells every search made ahead to stop and forgets them; before the grid changes, waits until they have.</summary>
    private void StopAhead(bool wait)
    {
        if (_ahead.Count > 0 || _fieldsAhead.Count > 0)
        {
            Volatile.Write(ref _stopAhead.Value, true);
            _stopping.AddRange(_ahead.Values);
            _stopping.AddRange(_fieldsAhead.Values);
            _ahead.Clear();
            _fieldsAhead.Clear();
            _stopAhead = new StrongBox<bool>(false);
        }
        _stopping.RemoveAll(task => task.IsCompleted);
        if (!wait || _stopping.Count == 0)
            return;
        try
        {
            Task.WaitAll([.. _stopping]);
        }
        catch (AggregateException)
        {
        }
        _stopping.Clear();
    }

    /// <summary>A search's bookkeeping, reused from search to search: a cell's entries count only when its stamp is the search's.</summary>
    private sealed class SearchSpace
    {
        public float[] Cost = [];
        public int[] CameFrom = [];
        public int[] Touched = [];
        public int Stamp;
        public readonly PriorityQueue<int, float> Open = new();

        public void Fit(int cells)
        {
            if (Cost.Length == cells)
                return;
            (Cost, CameFrom, Touched) = (new float[cells], new int[cells], new int[cells]);
        }
    }

    private readonly SearchSpace _space = new();

    [ThreadStatic]
    private static SearchSpace? _worker;

    // ---- shared searches ------------------------------------------------------------------------

    // Many machines sent to one place in the same tick (a group order, or attackers closing on one target)
    // share a search. From the second request for a goal on, a search spreads out from the goal (Dijkstra)
    // just far enough to settle the asking machine's cell, and keeps its frontier for the next one; each machine
    // walks down the costs: as short a path as its own A* would find, for a fraction of the work.
    private sealed class SharedField(float[] cost, bool[] settled)
    {
        public readonly float[] Cost = cost;
        public readonly bool[] Settled = settled;
        public readonly PriorityQueue<int, float> Open = new();
    }

    private readonly Dictionary<(int Goal, int Mobility), int> _asked = [];
    private readonly Dictionary<(int Goal, int Mobility), SharedField> _fields = [];

    /// <summary>Forgets the shared searches; the world calls it every tick.</summary>
    public void NewTick()
    {
        _asked.Clear();
        ReleaseFields();
    }

    private void ReleaseFields()
    {
        foreach (var field in _fields.Values)
        {
            System.Buffers.ArrayPool<float>.Shared.Return(field.Cost);
            System.Buffers.ArrayPool<bool>.Shared.Return(field.Settled);
        }
        _fields.Clear();
    }

    private List<int>? FieldPath((int X, int Y) from, (int X, int Y) to, Mobility mobility)
    {
        var key = (Index(to), KeyOf(mobility));
        _asked[key] = _asked.GetValueOrDefault(key) + 1;
        if (_asked[key] < 2)
            return null;
        if (!_fields.TryGetValue(key, out var field) && TakeFieldAhead(key) is { } spread)
        {
            // Spread all the way ahead of the tick: every cell settled with the cost it would have had, so the walk
            // down below goes as it would on a field spread just far enough.
            _fields[key] = field = spread;
            Searches++;
        }
        if (field is null)
        {
            field = new SharedField(System.Buffers.ArrayPool<float>.Shared.Rent(Width * Depth), System.Buffers.ArrayPool<bool>.Shared.Rent(Width * Depth));
            Array.Fill(field.Cost, float.PositiveInfinity, 0, Width * Depth);
            Array.Clear(field.Settled, 0, Width * Depth);
            field.Cost[Index(to)] = 0;
            field.Open.Enqueue(Index(to), 0);
            _fields[key] = field;
            Searches++;
        }
        Spread(field, Index(from), Walkable(mobility));
        var cost = field.Cost;
        if (!field.Settled[Index(from)])
            return null;

        var cells = new List<int>();
        var current = from;
        for (var guard = 0; Index(current) != Index(to); guard++)
        {
            // Step to the neighbour that is cheapest to finish from; every cell nearer the goal is settled.
            (int X, int Y)? next = null;
            var nextCost = float.MaxValue;
            for (var dy = -1; dy <= 1; dy++)
            {
                for (var dx = -1; dx <= 1; dx++)
                {
                    var (nx, ny) = (current.X + dx, current.Y + dy);
                    if ((dx == 0 && dy == 0) || !IsFree(nx, ny, mobility))
                        continue;
                    if (dx != 0 && dy != 0 && (!IsFree(current.X + dx, current.Y, mobility) || !IsFree(current.X, current.Y + dy, mobility)))
                        continue;
                    var through = cost[ny * Width + nx] + (dx != 0 && dy != 0 ? 1.4142f : 1f);
                    if (through < nextCost)
                    {
                        nextCost = through;
                        next = (nx, ny);
                    }
                }
            }
            if (next is not { } step || nextCost >= cost[Index(current)] + 0.001f || guard > Width * Depth)
                return null;   // no way down the costs; let A* decide
            cells.Add(Index(step));
            current = step;
        }
        return cells;
    }

    /// <summary>
    /// Carries a shared search on (Dijkstra from its goal) until a cell's cost is final; with <paramref name="until"/> -1
    /// over everything it reaches, unless <paramref name="stop"/> says to stop (false then).
    /// </summary>
    private bool Spread(SharedField field, int until, bool[] walk, StrongBox<bool>? stop = null)
    {
        var (cost, settled, open) = (field.Cost, field.Settled, field.Open);
        var (width, depth) = (Width, Depth);
        bool Free(int x, int y) => (uint)x < (uint)width && (uint)y < (uint)depth && walk[y * width + x];
        var spread = 0;
        while ((until < 0 || !settled[until]) && open.TryDequeue(out var current, out var known))
        {
            if (stop is not null && (++spread & 1023) == 0 && Volatile.Read(ref stop.Value))
                return false;
            if (settled[current] || known > cost[current])
                continue;
            settled[current] = true;
            // Counted only on the world's own thread: one spread ahead counts as nothing.
            if (stop is null)
                Expanded++;
            var (cx, cy) = (current % width, current / width);
            for (var dy = -1; dy <= 1; dy++)
            {
                for (var dx = -1; dx <= 1; dx++)
                {
                    var (nx, ny) = (cx + dx, cy + dy);
                    if ((dx == 0 && dy == 0) || !Free(nx, ny))
                        continue;
                    if (dx != 0 && dy != 0 && (!Free(cx + dx, cy) || !Free(cx, cy + dy)))
                        continue;
                    var next = ny * width + nx;
                    var nextCost = known + (dx != 0 && dy != 0 ? 1.4142f : 1f);
                    if (nextCost >= cost[next])
                        continue;
                    cost[next] = nextCost;
                    open.Enqueue(next, nextCost);
                }
            }
        }
        return true;
    }


    /// <summary>True when a straight walk between two points crosses no blocked cell.</summary>
    public bool LineOfSight(Vector2 a, Vector2 b, bool crossesWater) => LineOfSight(a, b, crossesWater ? Mobility.Waterborne : Mobility.Land);

    /// <summary>True when a straight walk between two points crosses no cell blocked to a way of moving.</summary>
    public bool LineOfSight(Vector2 a, Vector2 b, Mobility mobility)
    {
        var distance = Vector2.Distance(a, b);
        var steps = (int)(distance / (CellSize * 0.5f)) + 1;
        SightSteps += steps;
        for (var i = 1; i <= steps; i++)
        {
            if (!IsFree(Vector2.Lerp(a, b, i / (float)steps), mobility))
                return false;
        }
        return true;
    }

    /// <summary>
    /// True when only blocked cells lie between a cell and a point: the point is inside the building or rock the
    /// cell borders, not somewhere beyond open ground.
    /// </summary>
    private bool Borders((int X, int Y) cell, Vector2 point, Mobility mobility)
    {
        var from = Centre(cell.X, cell.Y);
        var steps = (int)(Vector2.Distance(from, point) / (CellSize * 0.5f)) + 1;
        for (var i = 1; i <= steps; i++)
        {
            var (x, y) = Cell(Vector2.Lerp(from, point, i / (float)steps));
            if ((x, y) != cell && (IsFree(x, y, mobility) || Fine && Walled(x, y, mobility)))
                return false;
        }
        return true;
    }

    /// <summary>
    /// On a deck's fine grid, whether a cell is shut to a way of moving by the deck itself (a wall, a grate, high cover, a duct
    /// it cannot crawl into) rather than by something standing on open floor (an artefact, a building) or by want of room: a
    /// goal behind such a cell lies beyond a wall, not inside what the machine is to drive up to (stage 4's finding 20: a
    /// Reaper in Parallelgang 2 was handed a spot in the cable duct behind the wall, and the end of its run set it down there).
    /// </summary>
    private bool Walled(int x, int y, Mobility mobility) =>
        _static[y * Width + x] switch { 0 => false, 2 => !mobility.Water, 3 => !mobility.Crawl, _ => true };

    private List<Vector2> Smooth(Vector2 start, List<Vector2> points, Mobility mobility)
    {
        var result = new List<Vector2>();
        var anchor = start;
        var i = 0;
        while (i < points.Count)
        {
            // Skip ahead to a far point still in a straight line from the anchor: leaps doubling until one is
            // out of sight, then halving back between the last point in sight and that one.
            var furthest = i;
            var leap = 1;
            var blocked = points.Count;
            while (furthest + leap < points.Count && LineOfSight(anchor, points[furthest + leap], mobility))
            {
                furthest += leap;
                leap *= 2;
            }
            blocked = Math.Min(blocked, furthest + leap);
            while (blocked - furthest > 1)
            {
                var middle = (furthest + blocked) / 2;
                if (LineOfSight(anchor, points[middle], mobility))
                    furthest = middle;
                else
                    blocked = middle;
            }
            result.Add(points[furthest]);
            anchor = points[furthest];
            i = furthest + 1;
        }
        return result;
    }

    private int Index((int X, int Y) c) => c.Y * Width + c.X;

    /// <summary>For profiling (tools/sim-bench): searches run, cells expanded, searches that hit the limit.</summary>
    public long Searches, Expanded, GaveUp, Calls, SightSteps;

    /// <summary>For measuring: the searches taken from those made ahead (<see cref="SearchAhead"/>), those started, and the cells they expanded.</summary>
    public long TakenAhead, StartedAhead, ExpandedAhead;

    private static float Heuristic((int X, int Y) a, (int X, int Y) b)
    {
        var dx = Math.Abs(a.X - b.X);
        var dy = Math.Abs(a.Y - b.Y);
        return Math.Max(dx, dy) + 0.4142f * Math.Min(dx, dy);
    }

    private void Rasterise(Obstacle obstacle)
    {
        var polygon = obstacle.Polygon;
        var min = new Vector2(polygon.Min(p => p.X), polygon.Min(p => p.Y));
        var max = new Vector2(polygon.Max(p => p.X), polygon.Max(p => p.Y));
        var (x0, y0) = Cell(min);
        var (x1, y1) = Cell(max);
        var value = obstacle.Water ? (byte)2 : (byte)1;

        for (var y = y0; y <= y1; y++)
        {
            for (var x = x0; x <= x1; x++)
            {
                // A cell is blocked when its centre or any corner is inside the polygon.
                var c = Centre(x, y);
                var h = CellSize / 2;
                if (Contains(polygon, c) || Contains(polygon, c + new Vector2(-h, -h)) || Contains(polygon, c + new Vector2(h, -h))
                    || Contains(polygon, c + new Vector2(-h, h)) || Contains(polygon, c + new Vector2(h, h)))
                {
                    var index = y * Width + x;
                    // Solid wins over water where they overlap.
                    if (_static[index] != 1)
                        _static[index] = value;
                }
            }
        }
    }

    public static bool Contains(IReadOnlyList<Vector2> polygon, Vector2 p)
    {
        var inside = false;
        for (int i = 0, j = polygon.Count - 1; i < polygon.Count; j = i++)
        {
            var (a, b) = (polygon[i], polygon[j]);
            if ((a.Y > p.Y) != (b.Y > p.Y) && p.X < (b.X - a.X) * (p.Y - a.Y) / (b.Y - a.Y) + a.X)
                inside = !inside;
        }
        return inside;
    }
}
