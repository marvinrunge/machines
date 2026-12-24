using Godot;
using Machines.Import.Model;
using Machines.Sim.World;

namespace Machines.Game;

/// <summary>
/// The device in the lower right corner of the remake's HUDs, the same in every mode (user 2026-12-24: "B und in Story auch
/// immer die Variante verwenden"): a square map under a strip of compass points, and at its foot the machine's picture with
/// its condition and armour. What stands on the map its owner draws, in a machine's radar (<see cref="Radar"/>) the ground and
/// the blips, in the story (StoryHud) the motion tracker. Sizes are in the HUD's pixels (<see cref="HudInk"/>).
/// </summary>
public sealed class CornerMap
{
    public const float Right = 16, Low = 8, Wide = 344, High = 344;
    private const float Rim = 11, MapHigh = 250, Strip = 23, Picture = 62;

    /// <summary>How far the map's middle circle goes, which fits on it whole.</summary>
    public const float Reach = 109;

    /// <summary>What it takes of the screen.</summary>
    public Rect2 Box { get; }

    /// <summary>The map, under the strip.</summary>
    public Rect2 Map { get; }

    /// <summary>Where the machine stands on the map, a little under its middle.</summary>
    public Vector2 Middle { get; }

    private readonly HudInk _ink;
    private readonly CanvasItem _canvas;
    private readonly Vector2 _corner;

    public CornerMap(HudInk ink, CanvasItem canvas, Vector2 screen)
    {
        var u = ink.U;
        (_ink, _canvas) = (ink, canvas);
        Box = new Rect2(screen - new Vector2(Right + Wide, Low + High) * u, new Vector2(Wide, High) * u);
        _corner = Box.Position + new Vector2(Rim, Rim) * u;
        Map = new Rect2(_corner + new Vector2(0, Strip * u), new Vector2(Wide - 2 * Rim, MapHigh - Strip) * u);
        Middle = Map.Position + new Vector2(Map.Size.X / 2, (Reach + 4) * u);
    }

    /// <summary>The plate, as far as it has opened (0 to 1), and the dark ground of the map.</summary>
    public void Plate(float open = 1)
    {
        var u = _ink.U;
        var box = open >= 1 ? Box : new Rect2(Box.Position.X, Box.End.Y - Box.Size.Y * Mathf.Max(open, 0.1f), Box.Size.X, Box.Size.Y * Mathf.Max(open, 0.1f));
        _ink.Plate(box, HudInk.Plating, MenuTheme.Edge, 12);
        if (open >= 1)
            _canvas.DrawRect(new Rect2(_corner, new Vector2(Map.Size.X, MapHigh * u)), MenuTheme.Well);
    }

    /// <summary>The scale over the map: rings round the machine and the wedge of the view.</summary>
    public void Scale(int rings, float reach = Reach)
    {
        var u = _ink.U;
        for (var ring = 1; ring <= rings; ring++)
            Ring(Middle, reach * u * ring / rings, new Color(MenuTheme.Glow, ring == rings ? 0.42f : 0.2f), Mathf.Max(1, u));
        const int Steps = 12;
        var (points, colours) = (new Vector2[Steps + 2], new Color[Steps + 2]);
        (points[0], colours[0]) = (Middle, new Color(MenuTheme.Glow, 0.26f));
        for (var i = 0; i <= Steps; i++)
            (points[i + 1], colours[i + 1]) = (Middle + Vector2.FromAngle(-Mathf.Pi / 2 + (i / (float)Steps - 0.5f) * 1.15f) * Reach * 0.95f * u, new Color(MenuTheme.Glow, 0));
        _canvas.DrawPolygon(points, colours);
    }

    /// <summary>A circle, as much of it as lies on the map.</summary>
    public void Ring(Vector2 at, float radius, Color colour, float width)
    {
        const int Steps = 72;
        var line = new List<Vector2>();
        void Draw()
        {
            if (line.Count > 1)
                _canvas.DrawPolyline([.. line], colour, width, true);
            line.Clear();
        }
        for (var i = 0; i <= Steps; i++)
        {
            var point = at + Vector2.FromAngle(i * Mathf.Tau / Steps) * radius;
            if (Map.HasPoint(point))
                line.Add(point);
            else
                Draw();
        }
        Draw();
    }

    /// <summary>A place on the map moved to its rim where it lies beyond it.</summary>
    public Vector2 Inside(Vector2 at)
    {
        var free = Map.Grow(-7 * _ink.U);
        if (free.HasPoint(at))
            return at;
        // Along the line from the middle, so that it still shows which way the place lies.
        var way = at - Middle;
        var share = 1f;
        if (way.X != 0)
            share = Mathf.Min(share, ((way.X > 0 ? free.End.X : free.Position.X) - Middle.X) / way.X);
        if (way.Y != 0)
            share = Mathf.Min(share, ((way.Y > 0 ? free.End.Y : free.Position.Y) - Middle.Y) / way.Y);
        return Middle + way * share;
    }

    /// <summary>A pointed sign turned clockwise from straight ahead, dark-rimmed to read on any ground: a machine.</summary>
    public void Arrow(Vector2 at, float turn, float size, Color colour)
    {
        var s = size * _ink.U;
        Vector2 P(float x, float y) => at + new Vector2(x, y).Rotated(turn) * s;
        Shape([P(0, -1), P(0.75f, 0.8f), P(0, 0.4f), P(-0.75f, 0.8f)], colour);
    }

    /// <summary>A filled sign with a dark rim.</summary>
    public void Shape(Vector2[] points, Color colour)
    {
        _canvas.DrawPolyline([.. points, points[0]], new Color(0, 0, 0, 0.75f * colour.A), 3 * _ink.U, true);
        _canvas.DrawColoredPolygon(points, colour);
    }

    /// <summary>The machine itself, in the middle, pointing the way its hull goes: <paramref name="turn"/> clockwise from the view's way.</summary>
    public void Own(float turn = 0) => Arrow(Middle, turn, 10, Colors.White);

    // The compass' points, clockwise from the top of the continent map.
    private static readonly string[] Points = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"];

    /// <summary>The strip of compass points and the map's frame; <paramref name="north"/>: how far clockwise from the view's way north lies.</summary>
    public void Compass(float north)
    {
        var u = _ink.U;
        var strip = new Rect2(_corner, new Vector2(Map.Size.X, Strip * u));
        _canvas.DrawRect(strip, HudInk.Plating);
        // Half a turn across the strip.
        for (var i = 0; i < 16; i++)
        {
            var off = Mathf.Wrap(north + i * Mathf.Tau / 16, -Mathf.Pi, Mathf.Pi) / Mathf.Pi;
            if (Mathf.Abs(off) > 0.46f)
                continue;
            var at = new Vector2(strip.GetCenter().X + off * strip.Size.X, strip.Position.Y);
            var fade = 1 - Mathf.Clamp((Mathf.Abs(off) - 0.3f) / 0.16f, 0, 1);
            if (i % 2 == 0)
                _ink.Say(at + new Vector2(0, 16 * u), Lang.T(Points[i / 2]), 14, new Color(i == 0 ? MenuTheme.Glow : MenuTheme.Text, (i % 4 == 0 ? 1 : 0.6f) * fade), 0.5f);
            else
                _canvas.DrawLine(at + new Vector2(0, 9 * u), at + new Vector2(0, 14 * u), new Color(MenuTheme.Dim, fade), Mathf.Max(1, u));
        }
        var foot = strip.GetCenter().X;
        _canvas.DrawColoredPolygon([new Vector2(foot - 4 * u, strip.End.Y), new Vector2(foot, strip.End.Y - 5 * u), new Vector2(foot + 4 * u, strip.End.Y)], MenuTheme.Glow);
        _canvas.DrawRect(new Rect2(_corner, new Vector2(Map.Size.X, MapHigh * u)), MenuTheme.Edge, false, Mathf.Max(1, u));
    }

    /// <summary>The machine's picture, its condition and its armour, under the map.</summary>
    public void Foot(Texture2D? picture, float health, float armour)
    {
        var u = _ink.U;
        var at = _corner + new Vector2(0, (MapHigh + 9) * u);
        var frame = new Rect2(at, new Vector2(Picture, Picture) * u);
        _canvas.DrawRect(frame, MenuTheme.Well);
        if (picture is not null)
        {
            var size = picture.GetSize() * Mathf.Min(frame.Size.X / picture.GetWidth(), frame.Size.Y / picture.GetHeight());
            _canvas.DrawTextureRect(picture, new Rect2(frame.GetCenter() - size / 2, size), false);
        }
        _canvas.DrawRect(frame, health <= 0.2f ? HudInk.Danger : MenuTheme.Edge, false, Mathf.Max(1, u));
        var left = frame.End.X + 11 * u;
        var wide = Map.End.X - left;
        void Row(float y, string word, float share, Color colour)
        {
            _ink.Say(new Vector2(left, at.Y + (y + 15) * u), Lang.T(word), 15, MenuTheme.Text);
            _ink.Say(new Vector2(left + wide, at.Y + (y + 15) * u), $"{Mathf.CeilToInt(Mathf.Clamp(share, 0, 1) * 100)} %", 15, colour, 1);
            _ink.Bar(new Rect2(left, at.Y + (y + 20) * u, wide, 8 * u), share, colour);
        }
        Row(-1, "Condition", health, health <= 1 / 3f ? HudInk.Danger : health <= 0.57f ? HudInk.Warning : MenuTheme.Glow);
        Row(33, "Armour", armour, HudInk.Ice);
    }

    /// <summary>The picture a machine is shown with: a hero's photograph, else its icon of the HD look; null without either.</summary>
    public static Texture2D? PictureOf(Game game, Machine machine) => game.HeroPicture(machine)
        ?? UnitIcons.For($"{ClassicPanel.MachinePrefix(machine.Key.Type, machine.Key.SubType)}{machine.Key.HardwareLevel}{ClassicPanel.WeaponSuffix(machine.Key.WeaponCombo)}", Game.Look(machine.Race));
}
