using Godot;
using Machines.Import.Model;
using Machines.Sim.Survival;
using Machines.Sim.World;
using NVector2 = System.Numerics.Vector2;

namespace Machines.Game;

/// <summary>
/// The signs of an arena on a map: lanes, towers, gates, cores, points and the boss' place, the same on the rules' page and on
/// the corner map. Sizes are in pixels times <paramref name="unit"/>.
/// </summary>
public sealed class ArenaSigns(CanvasItem canvas, float unit)
{
    private static readonly Color Rim = new(0, 0, 0, 0.8f);

    /// <summary>A lane from core to core, faint, so that the way of the troops reads on any ground.</summary>
    public void Lane(IEnumerable<Vector2> way, Color colour)
    {
        var points = way.ToArray();
        canvas.DrawPolyline(points, new Color(0, 0, 0, 0.35f), 4 * unit, true);
        canvas.DrawPolyline(points, colour, 2 * unit, true);
    }

    public void Building(ArenaKind kind, Vector2 at, Color colour, bool down = false, bool open = false, bool struck = false)
    {
        Vector2 P(float x, float y) => at + new Vector2(x, y) * unit;
        if (down)
        {
            foreach (var (a, b) in new[] { (P(-3, -3), P(3, 3)), (P(-3, 3), P(3, -3)) })
                canvas.DrawLine(a, b, new Color(colour.Darkened(0.35f), 0.8f), 1.5f * unit, true);
            return;
        }
        Vector2[] shape = kind switch
        {
            ArenaKind.Core => [P(-7, 6), P(-7, -1), P(0, -8), P(7, -1), P(7, 6)],
            ArenaKind.Gate => [P(-6, -5), P(6, -5), P(6, 5), P(2.5f, 5), P(2.5f, 0), P(-2.5f, 0), P(-2.5f, 5), P(-6, 5)],
            _ => [P(-3.5f, 5), P(-2, -5), P(2, -5), P(3.5f, 5)],
        };
        Shape(shape, colour);
        if (open)
            canvas.DrawPolyline([.. shape, shape[0]], Colors.White, Mathf.Max(1, unit), true);
        if (struck)
            canvas.DrawArc(at, 11 * unit, 0, Mathf.Tau, 20, HudInk.Danger, 2 * unit, true);
    }

    /// <summary>A point: its circle and a diamond, filled in the colour of whoever holds it.</summary>
    public void Point(Vector2 at, float radius, Color colour, float held)
    {
        canvas.DrawArc(at, Mathf.Max(radius, 7 * unit), 0, Mathf.Tau, 28, new Color(colour, 0.8f), 1.5f * unit, true);
        Vector2[] Diamond(float s) => [at + new Vector2(0, -s), at + new Vector2(s, 0), at + new Vector2(0, s), at + new Vector2(-s, 0)];
        canvas.DrawColoredPolygon(Diamond(6 * unit), Rim);
        if (held > 0.05f)
            canvas.DrawColoredPolygon(Diamond(4.5f * unit * Mathf.Sqrt(held)), colour);
        var line = Diamond(4.5f * unit);
        canvas.DrawPolyline([.. line, line[0]], colour, Mathf.Max(1, unit), true);
    }

    /// <summary>The boss, or the place it comes to.</summary>
    public void Boss(Vector2 at, bool here)
    {
        var colour = here ? HudInk.Gold : new Color(HudInk.Gold, 0.45f);
        Vector2 P(float x, float y) => at + new Vector2(x, y) * unit;
        // A star of four points: no other sign of the map has it.
        Vector2[] star = [P(0, -8), P(2, -2), P(8, 0), P(2, 2), P(0, 8), P(-2, 2), P(-8, 0), P(-2, -2)];
        if (here)
            Shape(star, colour);
        else
            canvas.DrawPolyline([.. star, star[0]], colour, 1.5f * unit, true);
    }

    private void Shape(Vector2[] points, Color colour)
    {
        canvas.DrawPolyline([.. points, points[0]], Rim, 3 * unit, true);
        canvas.DrawColoredPolygon(points, colour);
    }
}

/// <summary>An arena's map with all that stands on it, for the rules' page.</summary>
public partial class ArenaPlan(ArenaMap? map, Texture2D? picture, Vector2 ground) : Control
{
    public override void _Ready() => MouseFilter = MouseFilterEnum.Ignore;

    public override void _Draw()
    {
        if (map is null)
            return;
        var foot = 64f;
        var scale = Mathf.Min(Size.X / ground.X, (Size.Y - foot) / ground.Y);
        var box = new Rect2((Size.X - ground.X * scale) / 2, (Size.Y - foot - ground.Y * scale) / 2, ground.X * scale, ground.Y * scale);
        DrawRect(box, MenuTheme.Well);
        if (picture is not null)
            DrawTextureRect(picture, box, false, new Color(0.8f, 0.85f, 0.8f));
        DrawRect(box, MenuTheme.Edge, false, 2);
        Vector2 On(NVector2 p) => box.Position + new Vector2(p.X, p.Y) * scale;
        var unit = Mathf.Clamp(scale * 1280 / 420, 1.2f, 2.4f);
        var signs = new ArenaSigns(this, unit);
        var (a, b) = (ClassicAssets.RaceColour(Race.Red).Lerp(Colors.White, 0.2f), ClassicAssets.RaceColour(Race.Blue).Lerp(Colors.White, 0.2f));
        void Name(Vector2 at, string text, Color colour)
        {
            var width = MenuTheme.Font.GetStringSize(text, HorizontalAlignment.Left, -1, 17).X;
            at.X = Mathf.Clamp(at.X - width / 2, 4, Size.X - width - 4);
            DrawStringOutline(MenuTheme.Font, at, text, HorizontalAlignment.Left, -1, 17, 5, Colors.Black);
            DrawString(MenuTheme.Font, at, text, HorizontalAlignment.Left, -1, 17, colour);
        }
        foreach (var lane in map.Lanes)
        {
            signs.Lane(lane.Way.Select(p => On(p.Position)), new Color(MenuTheme.Bright, 0.75f));
            Name(On(lane.Way[lane.Way.Count / 2].Position) + new Vector2(0, -8 * unit), WiredHud.PlaceName(lane.Name), MenuTheme.Bright);
            foreach (var (side, colour) in new[] { (lane.A, a), (lane.B, b) })
            {
                signs.Building(ArenaKind.Gate, On(side.Gate.Position), colour);
                foreach (var tower in side.Towers)
                    signs.Building(ArenaKind.Tower, On(tower.Position), colour);
            }
        }
        foreach (var (home, colour) in new[] { (map.BaseA, a), (map.BaseB, b) })
        {
            foreach (var tower in home.Towers)
                signs.Building(ArenaKind.BaseTower, On(tower.Position), colour);
            signs.Building(ArenaKind.Core, On(home.Core.Position), colour);
        }
        foreach (var point in map.Points)
        {
            signs.Point(On(point.Position), point.Radius * scale, MenuTheme.Glow, 1);
            Name(On(point.Position) + new Vector2(0, 17 * unit), WiredHud.PlaceName(point.Name), MenuTheme.Glow);
        }
        signs.Boss(On(map.Boss.Position), true);

        // The signs' meaning, under the map.
        (string Text, Action<Vector2> Sign)[] key =
        [
            (Lang.T("Pod"), at => signs.Building(ArenaKind.Core, at, a)), (Lang.T("Military Factory"), at => signs.Building(ArenaKind.Gate, at, a)),
            (Lang.T("Turret"), at => signs.Building(ArenaKind.Tower, at, a)), (Lang.T("Point"), at => signs.Point(at, 0, MenuTheme.Glow, 1)), (Lang.T("Boss"), at => signs.Boss(at, true)),
        ];
        var step = Size.X / key.Length;
        for (var i = 0; i < key.Length; i++)
        {
            var at = new Vector2(step * i + step * 0.22f, Size.Y - foot / 2 + 6);
            key[i].Sign(at);
            DrawString(MenuTheme.Font, at + new Vector2(16 * unit, 7), key[i].Text, HorizontalAlignment.Left, -1, 19, MenuTheme.Text);
        }
    }
}
