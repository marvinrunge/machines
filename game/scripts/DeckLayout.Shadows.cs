using System.Numerics;
using Machines.Import.Model;

namespace Machines.Game;

// What stops the light on a deck where the sim's line of sight stops (play test 2026-12-12, P-06: "Das Licht des
// Threshers geht manchmal durch Wände"). The sim's sight ends at a wall cell and at a high stack ('h')
// (GameWorld.StoryEyeClear); the kit that is drawn there did not stop a lamp's light everywhere: the wall modules have
// fronts only and leave a seam at every inner corner, the rows' gantries were open frames, and no ceiling threw a shadow,
// so a beam left a low room through its ceiling. So the light's stops are made from the sim's own cells: boxes that are
// never drawn and only throw shadows (DeckView.ShadowCasters), one set for the walls, one plate over every ceiling, one
// box in every high stack. Each stands a little behind what is drawn there, so it never darkens a face the eye sees.
public sealed partial class DeckLayout
{
    /// <summary>
    /// How far behind a wall's face its shadow caster stands, metres: behind the wall modules' back plate (0.35 m behind
    /// the face), whose relief the light must still reach.
    /// </summary>
    public const float ShadowInset = 0.4f;

    /// <summary>
    /// How far behind a high stack's side its shadow caster stands, where the side shows: behind a pipe block's back
    /// plates (0.85 m in) and its end walls (0.5 m), and behind the crates of a tower, whose upper tiers stand in from
    /// the lower. A stack too thin for that keeps a core <see cref="StackCore"/> metres thick.
    /// </summary>
    public const float StackInset = 0.9f, StackCore = 0.2f;

    /// <summary>How far under a stack's top its caster ends: under its crates' lids and its roof plate, which it must not darken.</summary>
    public const float StackTopInset = 0.1f;

    /// <summary>
    /// How far under the floor the casters begin (under the pits of the grates, 1.2 m deep), how far over the deck's
    /// tallest ceiling the walls' casters end (the wall modules go as far into their ceilings), and how thick a ceiling's
    /// plate is: thin, so that its edge darkens next to nothing of a taller room's wall beside it.
    /// </summary>
    public const float ShadowDepth = 1.5f, ShadowRise = 0.5f, CeilingPlate = 0.05f;

    /// <summary>
    /// A pipe block's roof plate: how far behind the sides that show its edge stands (behind an end wall's back plate,
    /// over the pipe runs' middles), and the gap it leaves over the topmost pipe run and under the stack's top (the posts
    /// and end walls end there; a plate at their height would flicker with their tops).
    /// </summary>
    public const float LidInset = 0.6f, LidGap = 0.02f;

    /// <summary>
    /// The walls' shadow casters: the wall cells but for <see cref="ShadowInset"/> behind every face an open cell sees
    /// (and behind every corner one sees), from under the floor to over the deck's tallest ceiling. Cut cell by cell, so
    /// where wall meets wall there is no gap between two boxes, and every inner corner of a room is closed.
    /// </summary>
    public IReadOnlyList<DeckBox> WallShadows { get; }

    /// <summary>
    /// The ceilings' shadow casters: a plate over every open cell at its ceiling's height, going on over the strip of
    /// wall the walls' casters leave free beside it, so that plates and walls close every room. Always there, not only
    /// beside a taller room: the plates cost a few hundred boxes for a whole deck, where the ceiling modules themselves
    /// (116 triangles each, thousands of them) would have to be drawn into every shadow map. The lamps hang under them,
    /// so they darken nothing.
    /// </summary>
    public IReadOnlyList<DeckBox> CeilingShadows { get; }

    /// <summary>
    /// The high stacks' shadow casters, one a stack: its cells from under the floor to just under its top,
    /// <see cref="StackInset"/> behind every side that shows (<see cref="StackSideShows"/>), flush where it stands
    /// against a wall or another stack. In the order of <see cref="Stacks"/>.
    /// </summary>
    public IReadOnlyList<DeckBox> StackShadows { get; }

    /// <summary>The roof plates of the pipe blocks (the rows' gantries, the pipe banks), which the view draws as plain steel.</summary>
    public IReadOnlyList<DeckBox> Lids { get; }

    /// <summary>Every box that only throws shadows: the walls', the stacks' and the ceilings'.</summary>
    public IEnumerable<DeckBox> Shadows => WallShadows.Concat(StackShadows).Concat(CeilingShadows);

    /// <summary>The way a side of a rectangle faces.</summary>
    public static Vector2 Outward(DeckSide side) => side switch
    {
        DeckSide.West => -Vector2.UnitX,
        DeckSide.East => Vector2.UnitX,
        DeckSide.South => -Vector2.UnitY,
        _ => Vector2.UnitY,
    };

    /// <summary>
    /// Whether a side of a high stack shows: any cell beyond it is open and no stack itself. A side against a wall or
    /// another stack is seen from nowhere; it gets no pieces, and its caster stands flush with it.
    /// </summary>
    public bool StackSideShows(DeckRect stack, DeckSide side)
    {
        bool Free(int x, int y) => IsOpen(x, y) && Deck.Cell(x, y) != DeckCell.High;
        if (side is DeckSide.West or DeckSide.East)
        {
            var x = side == DeckSide.West ? stack.X0 - 1 : stack.X1;
            for (var y = stack.Y0; y < stack.Y1; y++)
                if (Free(x, y))
                    return true;
            return false;
        }
        var beyond = side == DeckSide.South ? stack.Y0 - 1 : stack.Y1;
        for (var x = stack.X0; x < stack.X1; x++)
            if (Free(x, beyond))
                return true;
        return false;
    }

    /// <summary>How far in from each of two opposite sides a stack's box stands: <paramref name="inset"/> behind a side that shows, less where the stack is too thin.</summary>
    private (float Low, float High) Insets(DeckRect stack, DeckSide low, DeckSide high, int extent, float inset, float core)
    {
        var (lowShows, highShows) = (StackSideShows(stack, low), StackSideShows(stack, high));
        var showing = (lowShows ? 1 : 0) + (highShows ? 1 : 0);
        if (showing == 0)
            return (0, 0);
        var each = Math.Max(0, Math.Min(inset, (extent - core) / showing));
        return (lowShows ? each : 0, highShows ? each : 0);
    }

    private DeckBox StackShadow(DeckRect stack)
    {
        var (west, east) = Insets(stack, DeckSide.West, DeckSide.East, stack.Width, StackInset, StackCore);
        var (south, north) = Insets(stack, DeckSide.South, DeckSide.North, stack.Depth, StackInset, StackCore);
        return new DeckBox(stack.X0 + west, stack.Y0 + south, stack.X1 - east, stack.Y1 - north, -ShadowDepth, StackHeight - StackTopInset);
    }

    /// <summary>A pipe block's roof plate, or null for any other stack and for a block too thin to have one between its sides.</summary>
    private DeckBox? Lid(DeckRect stack)
    {
        if (StackKind(stack) is not ("gantry" or "pipes"))
            return null;
        var (west, east) = Insets(stack, DeckSide.West, DeckSide.East, stack.Width, LidInset, 0);
        var (south, north) = Insets(stack, DeckSide.South, DeckSide.North, stack.Depth, LidInset, 0);
        var lid = new DeckBox(stack.X0 + west, stack.Y0 + south, stack.X1 - east, stack.Y1 - north, PipeLevels * PipeRunHeight + LidGap, StackHeight - LidGap);
        return lid.X1 - lid.X0 > 0.1f && lid.Y1 - lid.Y0 > 0.1f ? lid : null;
    }

    /// <summary>
    /// The walls' and the ceilings' casters. Every cell is cut in three each way, <see cref="ShadowInset"/> wide at its
    /// edges. A part of a wall cell is solid when no open cell lies within the inset of it (its neighbour on that side,
    /// at a corner the three round the corner); the solid parts, joined into rectangles, are the walls' boxes. Every other
    /// part lies under a ceiling: an open cell's own, a wall's free strip that of the open cells it faces (the tallest).
    /// The parts under one height, joined, are the ceilings' plates.
    /// </summary>
    private (List<DeckBox> Walls, List<DeckBox> Ceilings) FindShadows()
    {
        var (w, d) = (Deck.Width, Deck.Depth);
        var (parts, rows) = (3 * w, 3 * d);
        // The ceiling over each part; solid where the wall's caster stands.
        const float solid = -1;
        var over = new float[parts * rows];
        var tallest = 0f;
        // Which piece of floor a part lies over: a ceiling goes no further than its floor lies in one plane.
        var ground = new DeckGround?[parts * rows];
        for (var y = 0; y < d; y++)
            for (var x = 0; x < w; x++)
            {
                var open = IsOpen(x, y);
                tallest = Math.Max(tallest, Height(x, y));
                for (var j = 0; j < 3; j++)
                    for (var i = 0; i < 3; i++)
                    {
                        var height = open ? Height(x, y) : solid;
                        if (!open)
                            for (var dy = j == 0 ? -1 : 0; dy <= (j == 2 ? 1 : 0); dy++)
                                for (var dx = i == 0 ? -1 : 0; dx <= (i == 2 ? 1 : 0); dx++)
                                    if (IsOpen(x + dx, y + dy))
                                        height = Math.Max(height, Height(x + dx, y + dy));
                        over[(3 * y + j) * parts + 3 * x + i] = height;
                        ground[(3 * y + j) * parts + 3 * x + i] = height == solid ? null : Deck.Ground(x, y);
                    }
            }
        // Where part number n begins along an axis, metres.
        static float Edge(int n) => n / 3 + (n % 3) switch { 0 => 0, 1 => ShadowInset, _ => 1 - ShadowInset };
        var walls = new List<DeckBox>();
        var ceilings = new List<DeckBox>();
        var taken = new bool[parts * rows];
        for (var y = 0; y < rows; y++)
            for (var x = 0; x < parts; x++)
            {
                if (taken[y * parts + x])
                    continue;
                // Greedily, as Rects does: a run along x, grown north while the whole run goes on at the same height.
                var height = over[y * parts + x];
                var x1 = x + 1;
                var level = ground[y * parts + x];
                while (x1 < parts && !taken[y * parts + x1] && over[y * parts + x1] == height && ReferenceEquals(ground[y * parts + x1], level))
                    x1++;
                var y1 = y + 1;
                for (; y1 < rows; y1++)
                {
                    var whole = true;
                    for (var a = x; a < x1 && whole; a++)
                        whole = !taken[y1 * parts + a] && over[y1 * parts + a] == height && ReferenceEquals(ground[y1 * parts + a], level);
                    if (!whole)
                        break;
                }
                for (var b = y; b < y1; b++)
                    Array.Fill(taken, true, b * parts + x, x1 - x);
                if (height == solid)
                    walls.Add(new DeckBox(Edge(x), Edge(y), Edge(x1), Edge(y1), Deck.Lowest - ShadowDepth, Deck.Highest + tallest + ShadowRise) { Stands = true });
                else
                    ceilings.Add(new DeckBox(Edge(x), Edge(y), Edge(x1), Edge(y1), height, height + CeilingPlate));
            }
        return (walls, ceilings);
    }
}
