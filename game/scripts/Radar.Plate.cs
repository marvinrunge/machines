using Godot;
using Machines.Sim.World;
using NVector2 = System.Numerics.Vector2;

namespace Machines.Game;

// The radar on the remake's own device (CornerMap): the same blips, range and warnings as on the original's scanner, as signs
// that point the way each machine faces, on a square of the continent map turned with the view. In a run of Wired and a battle
// whatever the look, and in the HD look everywhere; the original's painted scanner stays in the other looks' ordinary matches.
public partial class Radar
{
    private HudInk? _ink;

    /// <summary>Whether it is drawn as the remake's device rather than as the original's scanner.</summary>
    private bool Plated => _game.World?.Wired is not null || GraphicsSettings.Models == ModelLook.Hd;

    private HudInk Ink
    {
        get
        {
            var ink = _ink ??= new HudInk(this);
            ink.U = HudInk.ScaleFor(GetViewportRect().Size);
            return ink;
        }
    }

    private void DrawPlated(Machine machine, Vector2 size)
    {
        var ink = Ink;
        var u = ink.U;
        var device = new CornerMap(ink, this, size);
        var opened = (float)((_time - _started) / StartupSeconds);
        device.Plate(opened);
        if (opened < 1)
            return;
        if (ShowsWhole)
        {
            DrawWhole(device, ink, machine);
            return;
        }

        var world = _game.World;
        var range = (float)Math.Max(machine.Stats.ScannerRange, 1);
        var reach = CornerMap.Reach * u / range;
        // In a Wired run the dark takes away what the scanners no longer reach, at the same scale.
        if (world.Wired is not null)
            range = MathF.Max(world.ScannerReach(machine), 1);
        var turn = machine.Facing + Head + MathF.PI / 2;
        var (cos, sin) = (MathF.Cos(turn), MathF.Sin(turn));
        // A way on the ground as it lies on the map, where ahead is up.
        Vector2 Turned(float x, float y) => new(x * cos + y * sin, -x * sin + y * cos);
        Vector2 Spot(NVector2 position) => device.Middle + Turned(position.X - machine.Position.X, position.Y - machine.Position.Y) * reach;
        bool Reached(NVector2 position) => (position - machine.Position).LengthSquared() < range * range;

        DrawMap(device, machine.Position, cos, sin, reach);
        device.Scale(3);
        foreach (var site in world.Sites.Where(s => s.DiscoveredBy.Count > 0 && s.Ore > 0 && Reached(s.Position)))
        {
            var at = Spot(site.Position);
            device.Shape([at + new Vector2(-6, 4) * u, at + new Vector2(-1, -5) * u, at + new Vector2(2, -1) * u, at + new Vector2(6, 4) * u], new Color(0.71f, 1, 0.68f));
        }
        foreach (var wreck in world.Debris.Where(w => Reached(w.Position)))
            DrawRect(new Rect2(Spot(wreck.Position) - new Vector2(2, 2) * u, new Vector2(4, 4) * u), new Color(0.32f, 0.32f, 0.32f));
        if (world.Wired is { } run)
        {
            foreach (var crate in world.WiredPickups.Where(c => Reached(c.Position)))
            {
                var at = Spot(crate.Position);
                device.Shape([at + new Vector2(0, -6) * u, at + new Vector2(6, 0) * u, at + new Vector2(0, 6) * u, at + new Vector2(-6, 0) * u], HudInk.Gold);
            }
            foreach (var strike in run.Strikes)
                device.Ring(Spot(strike.Position), strike.Radius * reach, new Color(1, 0.25f, 0.12f, 0.7f + 0.3f * Mathf.Sin((float)_time * 12)), 2 * u);
        }
        var blink = Mathf.PosMod((float)_time, 0.5f) < 0.3f;
        // Buildings first, so that a machine beside one lies on it.
        foreach (var actor in world.Actors.OrderBy(a => a is Machine))
        {
            // A Wired hero hiding in its shadow shows no blip; an enemy a geo locator's pulse has located blinks, in a ring.
            if (actor.Id == machine.Id || actor is Machine { Inside: not null } || !Reached(actor.Position) || _game.InShadow(actor))
                continue;
            var at = Spot(actor.Position);
            var colour = ClassicAssets.RaceColour(Game.Look(actor is Machine { Camouflaged: true } ? Game.Player : actor.Race)).Lerp(Colors.White, 0.2f);
            Vector2 P(float x, float y) => at + new Vector2(x, y) * u;
            var located = _game.LocatedFoe(actor);
            if (located)
                DrawArc(at, 12 * u, 0, Mathf.Tau, 20, new Color(HudInk.Warning, blink ? 1 : 0.6f), 2 * u, true);
            if (!located || blink)
                switch (actor)
                {
                    case Machine other:
                        var way = Turned(MathF.Cos(other.Facing), MathF.Sin(other.Facing));
                        device.Arrow(at, Mathf.Atan2(way.X, -way.Y), 8.5f, colour);
                        break;
                    case Construction c when c.IsType("POD"):
                        device.Shape([P(-7, 6), P(-7, -1), P(0, -8), P(7, -1), P(7, 6)], colour);
                        break;
                    case Construction c when c.IsType("MISSILE_EMPLACEMENT"):
                        device.Shape([P(0, -6), P(6, 5), P(-6, 5)], colour);
                        break;
                    default:
                        device.Shape([P(-5, -5), P(5, -5), P(5, 5), P(-5, 5)], colour);
                        break;
                }
            if (HeroNumber(world, actor) is > 0 and var number)
                ink.Say(at + new Vector2(8, 11) * u, number.ToString(), 14, Colors.White, outline: 1);
        }
        // The view looks up the map; the arrow shows the way the hull goes from there.
        device.Own(-Head);
        device.Compass(-turn);
        var health = machine.HitPoints / (float)Math.Max(1, machine.MaxHitPoints);
        device.Foot(CornerMap.PictureOf(_game, machine), health, machine.Armour / (float)Math.Max(1, machine.MaxArmour));
        WarnLow(health);
    }

    /// <summary>The continent map under the signs, a square of it turned as they are.</summary>
    private void DrawMap(CornerMap device, NVector2 position, float cos, float sin, float reach)
    {
        if ((MiniMaps.For(MatchRequest.Current.Scenario) ?? _planetMap) is not { } map)
            return;
        var surface = _game.World.Planet.Surface;
        var box = device.Map;
        Vector2 On(Vector2 point)
        {
            // Back from the map to the ground: the signs' turn undone.
            var o = (point - device.Middle) / reach;
            return new Vector2(position.X + o.X * cos - o.Y * sin, position.Y + o.X * sin + o.Y * cos) / new Vector2(surface.Width, surface.Depth);
        }
        Vector2[] corners = [box.Position, new(box.End.X, box.Position.Y), box.End, new(box.Position.X, box.End.Y)];
        // Past the continent's edge the ground is dark: only what lies on it is drawn.
        var ground = corners.Select(On).ToArray();
        var parts = Geometry2D.IntersectPolygons(ground, new[] { Vector2.Zero, Vector2.Right, Vector2.One, Vector2.Down });
        foreach (var part in parts.Where(p => p.Length > 2))
            DrawPolygon(part.Select(Back).ToArray(), new[] { new Color(0.72f, 0.8f, 0.72f, 0.72f) }, part, map);

        Vector2 Back(Vector2 uv)
        {
            var d = new Vector2(uv.X * surface.Width - position.X, uv.Y * surface.Depth - position.Y);
            return device.Middle + new Vector2(d.X * cos + d.Y * sin, -d.X * sin + d.Y * cos) * reach;
        }
    }
}
