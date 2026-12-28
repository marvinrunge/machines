using Godot;
using Machines.Sim.Survival;
using Machines.Sim.World;
using NVector2 = System.Numerics.Vector2;

namespace Machines.Game;

// The corner map of an arena: the whole ground, north up, with the lanes, what stands on them, the points, the boss, the troops
// and the heroes, as a match of lanes is steered by what goes on elsewhere. A key changes to the radar every other mode has and
// back. Arena is the remake's own addition.
public partial class Radar
{
    /// <summary>How near an enemy must be to something of the team's to be seen on the whole map, in metres.</summary>
    private const float SeenBy = 85;

    /// <summary>In an arena, whether the corner shows the whole map rather than the machine's surroundings.</summary>
    public bool Whole { get; set; } = true;

    /// <summary>How often the whole map is drawn anew, in seconds.</summary>
    private const double WholeEvery = 1 / 30.0;

    private double _drawn;

    private bool ShowsWhole => Whole && _game.World?.Arena is not null;

    private void DrawWhole(CornerMap device, HudInk ink, Machine? machine)
    {
        var u = ink.U;
        var world = _game.World;
        var arena = world.Arena!;
        var run = world.Battle!;
        var surface = world.Planet.Surface;
        var box = device.Map;
        var scale = Mathf.Min(box.Size.X / surface.Width, box.Size.Y / surface.Depth);
        var ground = new Rect2(box.GetCenter() - new Vector2(surface.Width, surface.Depth) * scale / 2, new Vector2(surface.Width, surface.Depth) * scale);
        if ((MiniMaps.For(MatchRequest.Current.Scenario) ?? _planetMap) is { } map)
            DrawTextureRect(map, ground, false, new Color(0.62f, 0.7f, 0.62f, 0.8f));
        Vector2 On(NVector2 p) => ground.Position + new Vector2(p.X, p.Y) * scale;
        var signs = new ArenaSigns(this, u * 0.8f);
        var own = run.TeamOf(Game.Me) is >= 0 and var team ? team : 0;
        var blink = Mathf.PosMod((float)_time, 0.6f) < 0.36f;
        Color Of(int side) => ClassicAssets.RaceColour(Game.Look(run.Teams[side][0])).Lerp(Colors.White, 0.2f);
        foreach (var lane in arena.Map.Lanes)
            signs.Lane(lane.Way.Select(p => On(p.Position)), new Color(MenuTheme.Text, 0.35f));
        foreach (var point in arena.Points)
        {
            var colour = point.Taking >= 0 && blink ? Of(point.Taking) : point.Owner >= 0 ? Of(point.Owner) : MenuTheme.Text;
            signs.Point(On(point.Place.Position), point.Place.Radius * scale, colour, point.Owner >= 0 ? 1 : 0);
        }
        signs.Boss(On(arena.Map.Boss.Position), arena.Boss is not null);
        foreach (var building in arena.Buildings)
            signs.Building(building.Kind, On(building.Building.Position), Of(building.Team), building.Down, arena.Open(building),
                building.Team == own && !building.Down && blink && world.Time - building.LastHitAt < 3);

        // Whom the team sees: what is near one of its heroes, troops or buildings, a hero in its shadow left out.
        var eyes = arena.Troops.Where(t => t.Team == own).Select(t => t.Machine.Position)
            .Concat(run.Members[own].Select(world.HeroOf).OfType<Machine>().Select(m => m.Position))
            .Concat(arena.Buildings.Where(b => b.Team == own && !b.Down).Select(b => b.Building.Position)).ToList();
        bool Seen(NVector2 at) => eyes.Exists(eye => NVector2.DistanceSquared(eye, at) < SeenBy * SeenBy);
        foreach (var troop in arena.Troops)
        {
            if (troop.Machine.IsDead || troop.Team != own && !Seen(troop.Machine.Position))
                continue;
            var at = On(troop.Machine.Position);
            DrawCircle(at, 2.6f * u, new Color(0, 0, 0, 0.7f));
            DrawCircle(at, 1.9f * u, Of(troop.Team));
        }
        for (var side = 0; side < 2; side++)
        {
            foreach (var player in run.Members[side])
            {
                if (world.HeroOf(player) is not { } hero || hero.Id == machine?.Id || side != own && (!Seen(hero.Position) || _game.InShadow(hero)))
                    continue;
                device.Arrow(On(hero.Position), hero.Facing + Mathf.Pi / 2, 7.5f, Of(side));
                if (BattleReadout.NumberOf(world, player) is > 0 and var number)
                    ink.Say(On(hero.Position) + new Vector2(7, 9) * u, number.ToString(), 12, Colors.White, outline: 1);
            }
        }
        if (machine is not null)
        {
            var at = On(machine.Position);
            DrawArc(at, 10 * u, 0, Mathf.Tau, 24, new Color(1, 1, 1, 0.75f), Mathf.Max(1, 1.5f * u), true);
            device.Arrow(at, machine.Facing + Head + Mathf.Pi / 2, 8.5f, Colors.White);
        }
        // North is up the map here: the strip stands still.
        device.Compass(0);
        var health = machine is null ? 0 : machine.HitPoints / (float)Math.Max(1, machine.MaxHitPoints);
        device.Foot(machine is null ? null : CornerMap.PictureOf(_game, machine), health, machine is null ? 0 : machine.Armour / (float)Math.Max(1, machine.MaxArmour));
        if (machine is not null)
            WarnLow(health);
    }
}
