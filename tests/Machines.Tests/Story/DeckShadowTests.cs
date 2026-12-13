using System.Collections.Concurrent;
using System.Numerics;
using System.Text.Json;
using Machines.Game;
using Machines.Import.Model;
using Machines.Import.Planets;

namespace Machines.Tests.Story;

/// <summary>
/// What stops the light on a deck where the sim's sight stops (play test 2026-12-12, P-06 and the gantries of P-09),
/// checked without Godot on the prologue's deck, its short variant and the wreck act 1 plays on (the decks with rows of
/// gantries): the walls' shadow casters fill every wall cell but for the inset behind the faces, the ceilings' plates
/// close every room, every high stack has its caster, the gantries' drawn pieces close all their sides from the floor to
/// 8 m, and none of their pieces is stretched.
/// </summary>
public class DeckShadowTests
{
    private static readonly ConcurrentDictionary<string, DeckLayout> Loaded = new();

    /// <summary>A deck by its name, or <c>name:variant</c>.</summary>
    private static DeckLayout Layout(string name) => Loaded.GetOrAdd(name, asked =>
    {
        var parts = asked.Split(':');
        return new DeckLayout(DeckParser.Load(Repo("data", "planets", parts[0], parts[0] + ".deck"), parts.Length > 1 ? parts[1] : null));
    });

    public static TheoryData<string> Decks => ["prolog", "prolog:short", "wrack"];

    private static string Repo(params string[] parts) =>
        Path.GetFullPath(Path.Combine([RepoPaths.OriginalDataFolder(), "..", "..", .. parts]));

    /// <summary>The middles of the three parts a cell is cut into each way (DeckLayout.FindShadows).</summary>
    private static readonly float[] Middles = [DeckLayout.ShadowInset / 2, 0.5f, 1 - DeckLayout.ShadowInset / 2];

    /// <summary>The cells a part of a cell lies within the inset of, along one axis: its own, and its neighbour's at an edge.</summary>
    private static int[] Reach(int part) => part switch { 0 => [-1, 0], 1 => [0], _ => [0, 1] };

    [Theory]
    [MemberData(nameof(Decks))]
    public void The_casters_fill_every_wall_up_to_its_height_but_for_the_inset_and_the_plates_close_every_room(string name)
    {
        var layout = Layout(name);
        var deck = layout.Deck;
        var (w, d) = (deck.Width, deck.Depth);
        // At least 0.36 m behind a face: the wall modules' back plate stands 0.35 m behind it.
        Assert.True(DeckLayout.ShadowInset >= 0.36f);
        var tallest = 0f;
        for (var y = 0; y < d; y++)
            for (var x = 0; x < w; x++)
                tallest = MathF.Max(tallest, layout.Height(x, y));
        // What stands over the middle of each part: -1 a wall's caster, else a plate's height; NaN nothing.
        var over = new float[9 * w * d];
        Array.Fill(over, float.NaN);
        void Mark(DeckBox box, float value)
        {
            for (var y = Math.Max(0, (int)MathF.Floor(box.Y0)); y < Math.Min(d, (int)MathF.Ceiling(box.Y1)); y++)
                for (var x = Math.Max(0, (int)MathF.Floor(box.X0)); x < Math.Min(w, (int)MathF.Ceiling(box.X1)); x++)
                    for (var j = 0; j < 3; j++)
                        for (var i = 0; i < 3; i++)
                            if (box.Covers(x + Middles[i], y + Middles[j]))
                            {
                                var part = (3 * y + j) * 3 * w + 3 * x + i;
                                Assert.True(float.IsNaN(over[part]), $"{name}: two casters over {x + Middles[i]},{y + Middles[j]}");
                                over[part] = value;
                            }
        }
        foreach (var box in layout.WallShadows)
        {
            Assert.True(box.Bottom <= -1.3f, $"{name}: a wall's caster begins at {box.Bottom}, over the grates' pits");
            Assert.True(box.Top >= tallest + 0.49f, $"{name}: a wall's caster ends at {box.Top} under the tallest ceiling, {tallest}");
            Mark(box, -1);
        }
        foreach (var box in layout.CeilingShadows)
        {
            Assert.InRange(box.Top - box.Bottom, 0.01f, 0.1f);
            Mark(box, box.Bottom);
        }
        var wrong = new List<string>();
        for (var y = 0; y < d; y++)
            for (var x = 0; x < w; x++)
                for (var j = 0; j < 3; j++)
                    for (var i = 0; i < 3; i++)
                    {
                        // A wall's part is solid when no open cell lies within the inset of it; under a ceiling else:
                        // an open cell's own, a wall's free strip the tallest of the open cells it faces.
                        var expected = layout.IsOpen(x, y) ? layout.Height(x, y) : -1;
                        if (!layout.IsOpen(x, y))
                            foreach (var dy in Reach(j))
                                foreach (var dx in Reach(i))
                                    if (layout.IsOpen(x + dx, y + dy))
                                        expected = MathF.Max(expected, layout.Height(x + dx, y + dy));
                        var found = over[(3 * y + j) * 3 * w + 3 * x + i];
                        if (found != expected && wrong.Count < 10)
                            wrong.Add($"{x + Middles[i]},{y + Middles[j]}: {found} for {expected}");
                    }
        Assert.True(wrong.Count == 0, $"{name}: {string.Join("; ", wrong)}");
    }

    [Theory]
    [MemberData(nameof(Decks))]
    public void Behind_every_inner_corner_of_the_walls_the_casters_join_without_a_gap(string name)
    {
        var layout = Layout(name);
        var deck = layout.Deck;
        var corners = 0;
        for (var y = 1; y < deck.Depth; y++)
            for (var x = 1; x < deck.Width; x++)
            {
                // The four cells round the point: an inner corner of a room has one open cell and three of wall.
                var open = new List<(int Dx, int Dy)>();
                foreach (var (dx, dy) in new[] { (-1, -1), (0, -1), (-1, 0), (0, 0) })
                    if (layout.IsOpen(x + dx, y + dy))
                        open.Add((dx, dy));
                if (open.Count != 1)
                    continue;
                corners++;
                // Away from the open cell, behind both faces: an L of the casters, no more than 0.45 m behind the corner.
                var (ox, oy) = (open[0].Dx == 0 ? 1 : -1, open[0].Dy == 0 ? 1 : -1);
                var elbow = new Vector2(x - ox * 0.45f, y - oy * 0.45f);
                for (var step = 0; step <= 19; step++)
                {
                    foreach (var at in new[] { elbow + new Vector2(0, oy * step * 0.05f), elbow + new Vector2(ox * step * 0.05f, 0) })
                        Assert.True(layout.WallShadows.Any(box => box.Covers(at.X, at.Y)), $"{name}: the corner at {x},{y} is open at {at}");
                }
            }
        Assert.True(corners > 50, $"{name}: {corners} inner corners");
    }

    [Theory]
    [MemberData(nameof(Decks))]
    public void Every_high_stack_has_a_caster_from_the_floor_to_its_top_behind_the_sides_that_show(string name)
    {
        var layout = Layout(name);
        var deck = layout.Deck;
        var high = 0;
        for (var y = 0; y < deck.Depth; y++)
            for (var x = 0; x < deck.Width; x++)
                high += deck.Cell(x, y) == DeckCell.High ? 1 : 0;
        Assert.Equal(high, layout.Stacks.Sum(s => s.Width * s.Depth));
        Assert.Equal(layout.Stacks.Count, layout.StackShadows.Count);
        for (var i = 0; i < layout.Stacks.Count; i++)
        {
            var (stack, box) = (layout.Stacks[i], layout.StackShadows[i]);
            Assert.True(box.Bottom <= 0, $"{name}: the caster of {stack} begins at {box.Bottom}");
            Assert.InRange(box.Top, DeckLayout.StackHeight - 0.11f, DeckLayout.StackHeight - 0.01f);
            Assert.True(box.X1 - box.X0 >= DeckLayout.StackCore - 0.001f && box.Y1 - box.Y0 >= DeckLayout.StackCore - 0.001f, $"{name}: no caster left in {stack}");
            foreach (var side in Enum.GetValues<DeckSide>())
            {
                var inset = side switch
                {
                    DeckSide.West => box.X0 - stack.X0,
                    DeckSide.East => stack.X1 - box.X1,
                    DeckSide.South => box.Y0 - stack.Y0,
                    _ => stack.Y1 - box.Y1,
                };
                // Behind what is drawn on a side that shows; flush where a wall or another stack stands, so no slit opens.
                if (layout.StackSideShows(stack, side))
                    Assert.InRange(inset, 0.36f, DeckLayout.StackInset + 0.001f);
                else
                    Assert.Equal(0f, inset, 3);
            }
        }
    }

    /// <summary>A prop's box in its own frame (x across its front, y up, z out of its front), from its sheet beside the model.</summary>
    private static (Vector3 Min, Vector3 Max) Bounds(string prop) => Sheets.GetOrAdd(prop, name =>
    {
        using var sheet = JsonDocument.Parse(File.ReadAllText(Repo("game", "assets", "story", "props", name + ".json")));
        Vector3 Read(string key)
        {
            var values = sheet.RootElement.GetProperty("bounds").GetProperty(key);
            return new Vector3(values[0].GetSingle(), values[1].GetSingle(), values[2].GetSingle());
        }
        return (Read("min"), Read("max"));
    });

    private static readonly ConcurrentDictionary<string, (Vector3 Min, Vector3 Max)> Sheets = new();

    /// <summary>Where a piece stands: its box on the deck's floor plan and from what height to what, as Props.Place sets it.</summary>
    private static DeckBox Stands(DeckPiece piece)
    {
        var (min, max) = Bounds(piece.Prop);
        var angle = piece.Angle * MathF.PI / 180;
        var (front, across) = (new Vector2(MathF.Cos(angle), MathF.Sin(angle)), new Vector2(MathF.Sin(angle), -MathF.Cos(angle)));
        var corners = new[] { (min.X, min.Z), (min.X, max.Z), (max.X, min.Z), (max.X, max.Z) }
            .Select(c => new Vector2(piece.Position.X, piece.Position.Y) + across * (c.Item1 * piece.Scale.X) + front * (c.Item2 * piece.Scale.Z)).ToList();
        return new DeckBox(corners.Min(c => c.X), corners.Min(c => c.Y), corners.Max(c => c.X), corners.Max(c => c.Y),
            piece.Position.Z + min.Y * piece.Scale.Y, piece.Position.Z + max.Y * piece.Scale.Y);
    }

    private static List<DeckRect> PipeBlocks(DeckLayout layout) => [.. layout.Stacks.Where(s => layout.StackKind(s) is "gantry" or "pipes")];

    /// <summary>Whether a height is one a pipe block's pipe runs stand at (a valve's pipe hangs through a stack at another).</summary>
    private static bool Level(float z) => MathF.Abs(z / DeckLayout.PipeRunHeight - MathF.Round(z / DeckLayout.PipeRunHeight)) < 0.001f;

    /// <summary>A pipe block's own pieces: its posts, pipe runs and end walls (a clamp may hang in a gantry besides).</summary>
    private static List<DeckPiece> PiecesIn(DeckLayout layout, DeckRect stack) =>
        [.. layout.Pieces.Where(p => p.Position.X > stack.X0 && p.Position.X < stack.X1 && p.Position.Y > stack.Y0 && p.Position.Y < stack.Y1
                                     && (p.Prop is "kit_pillar" or "kit_wall" or "kit_wall_plain" || p.Prop == "pipe_run" && Level(p.Position.Z)))];

    [Theory]
    [MemberData(nameof(Decks))]
    public void A_gantry_is_closed_on_every_side_that_shows_from_the_floor_to_its_top(string name)
    {
        var layout = Layout(name);
        var blocks = PipeBlocks(layout);
        // Deck A's two rows and deck B's row, and the pipe banks: the six gantries of row B are 4 m by 12 m.
        Assert.Equal(6, blocks.Count(b => b is { Y0: 184, Width: 4, Depth: 12 }));
        Assert.Equal(23, blocks.Count(b => layout.StackKind(b) == "gantry"));
        Assert.Contains(blocks, b => layout.StackKind(b) == "pipes");
        foreach (var stack in blocks)
        {
            var standing = PiecesIn(layout, stack).Select(Stands).ToList();
            var lids = layout.Lids.Where(l => l.X0 >= stack.X0 && l.X1 <= stack.X1 && l.Y0 >= stack.Y0 && l.Y1 <= stack.Y1).ToList();
            foreach (var side in Enum.GetValues<DeckSide>())
            {
                if (!layout.StackSideShows(stack, side))
                    continue;
                var alongX = side is DeckSide.South or DeckSide.North;
                // How far behind the side a box's front stands, and whether it spans a place along the side.
                float Behind(DeckBox box) => side switch
                {
                    DeckSide.West => box.X0 - stack.X0,
                    DeckSide.East => stack.X1 - box.X1,
                    DeckSide.South => box.Y0 - stack.Y0,
                    _ => stack.Y1 - box.Y1,
                };
                bool Spans(DeckBox box, float at) => alongX ? at >= box.X0 - 0.001f && at <= box.X1 + 0.001f : at >= box.Y0 - 0.001f && at <= box.Y1 + 0.001f;
                // A piece that looks out of this side is a metre deep at most; an end wall of the side round the corner is not.
                bool Faces(DeckBox box) => (alongX ? box.Y1 - box.Y0 : box.X1 - box.X0) <= 1.001f;
                var (from, to) = alongX ? (stack.X0, stack.X1) : (stack.Y0, stack.Y1);
                for (var at = from + 0.125f; at < to; at += 0.25f)
                {
                    // The pieces whose fronts stand at this side (posts on it, pipes and end walls 0.15 m behind it) and the
                    // roof plate's edge: together no gap of more than three centimetres up to the stack's 8 m.
                    var spans = standing.Where(box => Behind(box) is > -0.001f and <= 0.2f && Faces(box) && Spans(box, at))
                        .Concat(lids.Where(lid => Behind(lid) <= DeckLayout.LidInset + 0.001f && Spans(lid, at)))
                        .Select(box => (box.Bottom, box.Top)).Order().ToList();
                    var reached = 0f;
                    foreach (var (bottom, top) in spans)
                    {
                        Assert.True(bottom - reached <= 0.03f, $"{name}: {stack} is open on its {side} side at {at} from {reached} to {bottom} m");
                        reached = MathF.Max(reached, top);
                    }
                    Assert.True(DeckLayout.StackHeight - reached <= 0.03f, $"{name}: {stack} is open on its {side} side at {at} above {reached} m");
                }
            }
        }
    }

    [Theory]
    [MemberData(nameof(Decks))]
    public void No_piece_of_a_gantry_is_stretched_and_no_pipe_run_anywhere_along_its_length(string name)
    {
        var layout = Layout(name);
        foreach (var stack in PipeBlocks(layout))
        {
            var pieces = PiecesIn(layout, stack);
            Assert.NotEmpty(pieces);
            Assert.All(pieces, piece => Assert.True(piece.Scale == Vector3.One, $"{name}: {piece.Prop} at {piece.Position} in {stack} is scaled {piece.Scale}"));
            // Whole pieces between the posts: nothing stands out of the stack's cells.
            Assert.All(pieces.Select(Stands), box => Assert.True(
                box.X0 >= stack.X0 - 0.001f && box.X1 <= stack.X1 + 0.001f && box.Y0 >= stack.Y0 - 0.001f && box.Y1 <= stack.Y1 + 0.001f && box.Top <= DeckLayout.StackHeight + 0.001f,
                $"{name}: a piece stands out of {stack}: {box}"));
        }
        // The valves' pipes, the walls' and the pipe blocks': a run is whole pieces, each scaled alike all round if at all.
        var runs = layout.Pieces.Where(p => p.Prop == "pipe_run").ToList();
        Assert.NotEmpty(runs);
        Assert.All(runs, run => Assert.True(run.Scale.X == run.Scale.Y && run.Scale.Y == run.Scale.Z, $"{name}: the pipe run at {run.Position} is scaled {run.Scale}"));
        Assert.All(runs, run => Assert.InRange(run.Scale.X, 0.85f, 1.15f));
    }

    [Fact]
    public void A_run_between_two_posts_is_whole_pieces_without_a_gap_and_none_stands_out_past_the_posts()
    {
        for (var inner = 0; inner <= 60; inner++)
        {
            var (pieces, posts) = DeckLayout.Tile(inner);
            var spans = pieces.Select(p => (From: p - DeckLayout.Module / 2f, To: p + DeckLayout.Module / 2f))
                .Concat(posts.Select(p => (From: p - 0.5f, To: p + 0.5f))).Order().ToList();
            // The posts at the run's ends are a metre wide: what a piece has over stands inside them.
            Assert.All(spans, span => Assert.True(span.From >= -1 && span.To <= inner + 1, $"{inner} m: a piece from {span.From} to {span.To}"));
            var reached = 0f;
            foreach (var (from, to) in spans)
            {
                Assert.True(MathF.Abs(from - reached) < 0.001f || from < 0 && reached == 0, $"{inner} m: {reached} to {from}");
                reached = to;
            }
            Assert.True(reached >= inner, $"{inner} m: filled to {reached}");
        }
    }
}
