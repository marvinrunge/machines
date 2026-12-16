using Godot;
using Machines.Sim.Story;
using Machines.Sim.World;
using NVector2 = System.Numerics.Vector2;

namespace Machines.Game;

// The crash planet's map (play test 2026-12-12, A1-01, A1-02, A1-08). The tracker in the corner shows the ground round the
// Locator from above, turned the way the view looks, under a fog of war the Locator uncovers as it goes and farther with
// its scanner's pulse (Machines.Sim.Story.StoryFog, in the run and in the host's save). Tab opens the whole map, north
// up, with the same fog, the pod, the goals, the trio, and the quest log beside it. The ground is the picture MiniMaps
// took of the scenario. The marks of points of interest (the spots' diamonds, the goals' pointers, the tracker's notches
// and points) have a black edge, as gold on sand was hard to see. A deck keeps the tracker it had.
public partial class StoryHud
{
    /// <summary>How far the tracker shows the ground on the crash planet, metres from its middle to its rim (motion is still heard within <see cref="StoryReadout.TrackerRange"/>, the ring inside it).</summary>
    public const float MapRange = 160;

    /// <summary>How often the uncovered map is written to the host's save while it grows, seconds.</summary>
    private const double FogKeepEvery = 8;

    private static readonly Color FogInk = new(0.012f, 0.03f, 0.02f), MarkEdge = new(0, 0, 0, 0.9f);

    /// <summary>Whether the whole map is open (its key, <see cref="KeyMap.Act.Map"/>).</summary>
    public bool MapOpen { get; private set; }

    /// <summary>The map's key: opens and shuts it, on the crash planet.</summary>
    public void ToggleMap()
    {
        if (!MapOpen && _game.World?.Story is not { Fog.Any: true })
            return;
        MapOpen = !MapOpen;
        Heeded(MapHint);
    }

    // ---- the save ------------------------------------------------------------------------------------------------

    private int _fogKept = -1;
    private double _fogKeptAt;
    private bool _mapHinted;

    /// <summary>
    /// The map as far as it is uncovered goes into the host's save while it grows (the Locator's player's, as the
    /// checkpoints: not a spectator's, nor a recording's), every few seconds at most; a checkpoint, a start from one and the
    /// way into the tomb keep it too. And by day the map's key is named once, until the map is opened.
    /// </summary>
    private void FollowFog(StoryReadout now)
    {
        if (_game.World?.Story is not { Fog: { Any: true } fog } run)
            return;
        if (!_mapHinted && Driving && now.Ending is null && run.Flags.Contains(StoryMarks.Daylight) && Shows(BootPart.Tracker))
        {
            _mapHinted = true;
            if (!_game.PutBackFromSave)
                Hint(MapHint);
        }
        if (!now.IsLocator || _demo is not null || _game.Watching)
            return;
        if (_fogKept < 0)
            (_fogKept, _fogKeptAt) = (fog.Count, _time);
        if (fog.Count == _fogKept || _time - _fogKeptAt < FogKeepEvery)
            return;
        (_fogKept, _fogKeptAt) = (fog.Count, _time);
        var progress = StoryProgress.Load();
        progress.Seen = run.Seen;
        progress.Save();
    }

    // ---- the fog's picture ---------------------------------------------------------------------------------------

    private ImageTexture? _fogTexture;
    private StoryFog? _fogOf;
    private int _fogDrawn = -1;

    /// <summary>
    /// The fog as a picture, a pixel for each cell: dark where nothing is seen, clear where the Locator has been. Drawn
    /// stretched over the map, its pixels blend into each other, so the fog's edge is soft. Made anew when a cell is uncovered.
    /// </summary>
    private Texture2D FogTexture(StoryFog fog)
    {
        if (_fogTexture is not null && ReferenceEquals(_fogOf, fog) && _fogDrawn == fog.Count)
            return _fogTexture;
        var image = Image.CreateEmpty(fog.Columns, fog.Rows, false, Image.Format.Rgba8);
        for (var row = 0; row < fog.Rows; row++)
            for (var column = 0; column < fog.Columns; column++)
                image.SetPixel(column, row, new Color(FogInk, fog.Seen(column, row) ? 0 : 0.97f));
        if (_fogTexture is not null && ReferenceEquals(_fogOf, fog))
            _fogTexture.Update(image);
        else
            _fogTexture = ImageTexture.CreateFromImage(image);
        (_fogOf, _fogDrawn) = (fog, fog.Count);
        return _fogTexture;
    }

    // ---- the tracker's ground ------------------------------------------------------------------------------------

    /// <summary>
    /// The ground under the tracker on the crash planet: the map's picture round a place, turned so that
    /// <paramref name="ahead"/> (a unit vector on the map) is up, out to <see cref="MapRange"/>, and the fog over it. A
    /// disc of the picture: each point of its rim takes the picture where it lies on the map.
    /// </summary>
    private void DrawTrackerGround(Vector2 centre, float radius, GameWorld world, StoryFog fog, NVector2 middle, NVector2 ahead)
    {
        const int Points = 48;
        var right = new NVector2(-ahead.Y, ahead.X);
        var surface = world.Planet.Surface;
        var (points, ground, mist) = (new Vector2[Points], new Vector2[Points], new Vector2[Points]);
        for (var i = 0; i < Points; i++)
        {
            var angle = Mathf.Tau * i / Points;
            var way = new Vector2(Mathf.Cos(angle), Mathf.Sin(angle));
            points[i] = centre + way * radius;
            // Right on the screen is the view's right on the map, up is ahead.
            var at = middle + (right * way.X - ahead * way.Y) * MapRange;
            ground[i] = new Vector2(at.X / surface.Width, at.Y / surface.Depth);
            mist[i] = new Vector2(at.X / (fog.Columns * StoryFog.Cell), at.Y / (fog.Rows * StoryFog.Cell));
        }
        if (_game.StoryMapGround is { } picture)
            DrawPolygon(points, new[] { new Color(0.82f, 0.82f, 0.82f) }, ground, picture);
        else
            DrawColoredPolygon(points, new Color(0.3f, 0.26f, 0.18f));
        DrawPolygon(points, new[] { Colors.White }, mist, FogTexture(fog));
    }

    // ---- marks with a black edge (A1-08) -------------------------------------------------------------------------

    /// <summary>A filled diamond with a black edge round it, <paramref name="r"/> pixels from its middle to a corner.</summary>
    private void Diamond(Vector2 at, float r, Color colour)
    {
        var edge = r + 2.5f * _u;
        DrawColoredPolygon([at + new Vector2(0, -edge), at + new Vector2(edge, 0), at + new Vector2(0, edge), at + new Vector2(-edge, 0)], new Color(MarkEdge, MarkEdge.A * colour.A));
        DrawColoredPolygon([at + new Vector2(0, -r), at + new Vector2(r, 0), at + new Vector2(0, r), at + new Vector2(-r, 0)], colour);
    }

    /// <summary>A filled shape with a black line round it.</summary>
    private void Edged(Vector2[] shape, Color colour)
    {
        DrawColoredPolygon(shape, colour);
        DrawPolyline([.. shape, shape[0]], new Color(MarkEdge, MarkEdge.A * colour.A), Mathf.Max(1.5f, 1.8f * _u), true);
    }

    /// <summary>A dot with a black edge.</summary>
    private void Dot(Vector2 at, float r, Color colour)
    {
        DrawCircle(at, r + 2 * _u, new Color(MarkEdge, MarkEdge.A * colour.A));
        DrawCircle(at, r, colour);
    }

    // ---- the whole map on Tab --------------------------------------------------------------------------------------

    /// <summary>
    /// The whole map: the picture north up under the fog, the pod, the goals with their names, what the last pulse found,
    /// the machines the radio gives away, the Grunts, and the player's own hero as an arrow the way it looks; beside it the
    /// quest log. The game goes on under it.
    /// </summary>
    private void DrawMap(StoryReadout now)
    {
        if (!MapOpen || now.Ending is not null || _game.World is not { Story: { Fog: { Any: true } fog } run } world)
            return;
        var view = new Rect2(Left, 0, _size.X - Left, _size.Y);
        DrawRect(view, new Color(0, 0, 0, 0.6f));
        var box = view.Grow(-36 * _u);
        _ink.Plate(_ink.Corners(box, 16, 0, 16, 0), new Color(HudInk.Plating, 0.96f), MenuTheme.Edge, 1.5f);
        _ink.Say(box.Position + new Vector2(22, 32) * _u, Lang.T("Map").Caps(), 18, MenuTheme.Glow);
        _ink.Say(new Vector2(box.End.X - 22 * _u, box.Position.Y + 32 * _u), Lang.T("[{0}] close", KeyMap.Name(KeyMap.Act.Map)), 13, MenuTheme.Dim, 1);

        // The map, as large as the plate's height allows, with at least a third of the width left for the log.
        var surface = world.Planet.Surface;
        var room = new Rect2(box.Position + new Vector2(22, 48) * _u, box.Size - new Vector2(44, 70) * _u);
        var scale = Mathf.Min(room.Size.Y / surface.Depth, room.Size.X * 0.64f / surface.Width);
        var map = new Rect2(room.Position, new Vector2(surface.Width, surface.Depth) * scale);
        if (_game.StoryMapGround is { } picture)
            DrawTextureRect(picture, map, false, new Color(0.88f, 0.88f, 0.88f));
        else
            DrawRect(map, new Color(0.3f, 0.26f, 0.18f));
        // The fog's grid reaches a little past the map's far edges: only its part over the map is drawn.
        DrawTextureRectRegion(FogTexture(fog), map, new Rect2(0, 0, surface.Width / StoryFog.Cell, surface.Depth / StoryFog.Cell));
        DrawRect(map, MenuTheme.Edge, false, Mathf.Max(1, 1.5f * _u));

        Vector2 On(NVector2 at) => map.Position + new Vector2(at.X, at.Y) * scale;
        void Name(Vector2 at, string text, Color colour) => _ink.Say(at + new Vector2(0, 26) * _u, text, 14, colour, 0.5f, outline: 1);

        // The pod: a white square, named.
        var pod = On(Act1.Pod);
        Edged([pod + new Vector2(-6, -6) * _u, pod + new Vector2(6, -6) * _u, pod + new Vector2(6, 6) * _u, pod + new Vector2(-6, 6) * _u], Colors.White);
        Name(pod, Lang.T("Pod"), Colors.White);
        // The goals, or the objective's one place.
        foreach (var (name, at) in now.Goals)
        {
            Diamond(On(at), 8 * _u, HudInk.Gold);
            Name(On(at), Lang.T(name), HudInk.Gold);
        }
        if (now.Goals.Count == 0 && now.ObjectivePlace is { } place)
        {
            Diamond(On(place), 8 * _u, HudInk.Gold);
            Name(On(place), Lang.T("Objective"), HudInk.Gold);
        }
        // What the scanner's last pulse found, while it shows; the machines the survivors' radio gives away.
        foreach (var (at, share) in PulsedFinds(world, run))
            Diamond(On(at), 5 * _u, new Color(HudInk.Gold, share));
        foreach (var at in now.Radio)
        {
            DrawArc(On(at), 6 * _u, 0, Mathf.Tau, 20, MarkEdge, 4 * _u, true);
            DrawArc(On(at), 6 * _u, 0, Mathf.Tau, 20, HudInk.Warning, 1.8f * _u, true);
        }
        // The trio: the others as dots, the player's own hero as an arrow the way the view looks (or the hull, with no camera).
        foreach (var seat in run.Seats)
        {
            if (world.HeroOf(seat) is not { IsDead: false } hero)
                continue;
            var at = On(hero.Position);
            if (seat != Game.Me)
            {
                Dot(at, 4.5f * _u, seat == run.Locator ? MenuTheme.Glow : HudInk.Ice);
                continue;
            }
            var ahead = MapAhead(GetViewport().GetCamera3D()) ?? new NVector2(MathF.Cos(hero.Facing), MathF.Sin(hero.Facing));
            var way = new Vector2(ahead.X, ahead.Y);
            var side = new Vector2(-way.Y, way.X);
            Edged([at + way * 13 * _u, at - way * 8 * _u + side * 8 * _u, at - way * 3 * _u, at - way * 8 * _u - side * 8 * _u], MenuTheme.Glow);
        }
        // What the marks mean, under the map's title.
        var seen = Mathf.RoundToInt(100f * fog.Count / (fog.Columns * fog.Rows));
        _ink.Say(new Vector2(map.Position.X, box.End.Y - 14 * _u), Lang.T("Uncovered: {0} %", seen), 13, MenuTheme.Dim);

        // Beside it, the quest log.
        var goals = LogGoals(run);
        var left = map.End.X + 28 * _u;
        var width = (box.End.X - 22 * _u - left) / _u;
        if (goals.Count == 0 || width < 240)
            return;
        var fit = Mathf.Min(1, room.Size.Y / _u / (LogHeight(goals) + 40));
        var u = _u * fit;
        var before = _ink.U;
        _ink.U = u;
        _ink.Say(new Vector2(left, room.Position.Y + 18 * u), Lang.T("Quest log").Caps(), 17, MenuTheme.Glow);
        DrawLogLines(new Vector2(left, room.Position.Y + 26 * u), width * _u / u, goals, u);
        _ink.U = before;
    }

    /// <summary>The way the view looks on the map, a unit vector (x east, y as the sim's y: down the map's picture); null with no camera.</summary>
    private static NVector2? MapAhead(Camera3D? camera)
    {
        if (camera is null)
            return null;
        // The view's right lies level whatever its pitch; ahead on the ground is square to it.
        var right = camera.GlobalBasis.X;
        var flat = new NVector2(right.X, right.Z);
        if (flat.LengthSquared() < 1e-6f)
            return null;
        flat = NVector2.Normalize(flat);
        return new NVector2(flat.Y, -flat.X);
    }
}
