using System.Numerics;
using Machines.Import.Model;
using Machines.Sim;
using Machines.Sim.Navigation;
using Machines.Sim.Survival;
using Machines.Sim.World;

namespace Machines.ArenaBench;

/// <summary>
/// Whether an arena's places suit its ground (renders/concepts/arena/map-format.md): room for every building, open lanes of
/// some breadth with nothing between their points, ways as long for either team, and the towers apart.
/// </summary>
internal static class MapCheck
{
    public static int Run(GameData data, string scenario, string planetName, string? picture)
    {
        if (ArenaMap.Load(data, scenario) is not { } map)
        {
            Console.WriteLine($"no {scenario}.arena.json in {data.MapsFolder}");
            return 1;
        }
        var planet = data.LoadPlanet(planetName);
        // The ground with its artefacts, before the arena's buildings stand on it.
        var bare = Machines.Sim.World.MatchSetup.Create(data, scenario, planetName,
            new Dictionary<Race, Controller> { [map.TeamA] = Controller.Player, [map.TeamB] = Controller.Player }, options: new MatchOptions());
        foreach (var building in bare.Constructions.ToList())
            bare.Nav.SetBuilding(building.Footprint, present: false);
        var nav = bare.Nav;
        var wrong = 0;
        void Say(string text)
        {
            Console.WriteLine("  ! " + text);
            wrong++;
        }
        bool Clear(Vector2 at, float half)
        {
            for (var x = -half; x <= half; x += 2)
            {
                for (var y = -half; y <= half; y += 2)
                {
                    var p = at + new Vector2(x, y);
                    if (!nav.OnPlanet(p) || !nav.IsFree(p, crossesWater: false))
                        return false;
                }
            }
            return true;
        }
        float Breadth(Vector2 at, Vector2 along)
        {
            var across = new Vector2(-along.Y, along.X);
            float Side(float sign)
            {
                var far = 0f;
                while (far < 40 && nav.IsFree(at + across * (far + 2) * sign, crossesWater: false))
                    far += 2;
                return far;
            }
            return Side(1) + Side(-1);
        }
        Console.WriteLine($"{scenario} on {planetName}, {planet.Surface.Width} x {planet.Surface.Depth} m");
        for (var team = 0; team < 2; team++)
        {
            var home = map.Base(team);
            var name = team == 0 ? "A" : "B";
            if (!Clear(home.Core.Position, 18))
                Say($"core {name}: no room for the pod");
            var ahead = home.Core.Turn switch { 90 => Vector2.UnitY, 180 => -Vector2.UnitX, 270 => -Vector2.UnitY, _ => Vector2.UnitX };
            if (!Clear(home.Core.Position + ahead * 34, 10))
                Say($"core {name}: its door is blocked");
            foreach (var tower in home.Towers.Where(t => !Clear(t.Position, 3)))
                Say($"core {name}: tower at {tower.X},{tower.Y} stands on rock");
        }
        foreach (var lane in map.Lanes)
        {
            var way = lane.Way.Select(p => p.Position).ToList();
            for (var i = 0; i < way.Count; i++)
            {
                if (!nav.IsFree(way[i], crossesWater: false))
                    Say($"{lane.Name}: point {i} ({way[i]}) is blocked");
                else if (i + 1 < way.Count)
                {
                    if (!nav.LineOfSight(way[i], way[i + 1], Mobility.Land))
                        Say($"{lane.Name}: something stands between points {i} and {i + 1}");
                    var along = Vector2.Normalize(way[i + 1] - way[i]);
                    var narrow = Enumerable.Range(0, 5).Min(k => Breadth(Vector2.Lerp(way[i], way[i + 1], k / 5f), along));
                    if (narrow < 24)
                        Say($"{lane.Name}: only {narrow} m broad between points {i} and {i + 1}");
                }
            }
            float Along(Vector2 place)
            {
                var (best, at, gone) = (float.MaxValue, 0f, 0f);
                for (var i = 0; i + 1 < way.Count; i++)
                {
                    var step = way[i + 1] - way[i];
                    var t = Math.Clamp(Vector2.Dot(place - way[i], step) / step.LengthSquared(), 0, 1);
                    var off = Vector2.Distance(place, way[i] + step * t);
                    if (off < best)
                        (best, at) = (off, gone + step.Length() * t);
                    gone += step.Length();
                }
                return at;
            }
            var length = Enumerable.Range(0, way.Count - 1).Sum(i => Vector2.Distance(way[i], way[i + 1]));
            foreach (var (name, side, flip) in new[] { ("A", lane.A, false), ("B", lane.B, true) })
            {
                float From(ArenaPlace p) => flip ? length - Along(p.Position) : Along(p.Position);
                Console.WriteLine($"  {lane.Name} {name}: {length:0} m; gate at {From(side.Gate):0}, towers at {string.Join(", ", side.Towers.Select(t => $"{From(t):0}"))} from the base");
                // A factory: 20 x 28 m, its middle a little behind.
                if (!Clear(side.Gate.Position, 14))
                    Say($"{lane.Name} {name}: no room for the gate");
                foreach (var tower in side.Towers.Where(t => !Clear(t.Position, 3)))
                    Say($"{lane.Name} {name}: tower at {tower.X},{tower.Y} stands on rock");
                foreach (var tower in side.Towers)
                {
                    var off = Enumerable.Range(0, way.Count - 1).Min(i => Off(tower.Position, way[i], way[i + 1]));
                    if (off is < 7 or > 30)
                        Say($"{lane.Name} {name}: tower at {tower.X},{tower.Y} is {off:0} m from the way");
                }
            }
        }
        foreach (var point in map.Points)
        {
            if (!Clear(point.Position, point.Radius * 0.7f))
                Say($"point {point.Name}: its circle is not open");
            Ways($"point {point.Name}", point.Position);
        }
        if (!Clear(map.Boss.Position, 10))
            Say("the boss' lair is not open");
        Ways("boss", map.Boss.Position);
        Console.WriteLine(wrong == 0 ? "  all right" : $"  {wrong} things to mend");
        if (picture is not null)
            MapSurvey.Draw(nav, [.. map.Lanes.SelectMany(l => l.Way.Select(p => p.Position))], picture);
        return wrong == 0 ? 0 : 1;

        void Ways(string name, Vector2 to)
        {
            float Way(ArenaBase home)
            {
                var from = nav.NearestFreePoint(home.Core.Position + new Vector2(home.Core.Turn == 180 ? -28 : 28, 0), crossesWater: false) ?? home.Core.Position;
                return MapSurvey.Route(nav, from, to) is { } path ? MapSurvey.Length(path) : 0;
            }
            var (a, b) = (Way(map.BaseA), Way(map.BaseB));
            Console.WriteLine($"  {name}: {a:0} m from A, {b:0} m from B");
            if (a <= 0 || b <= 0 || MathF.Abs(a - b) > 0.08f * MathF.Max(a, b))
                Say($"{name}: not as far from one base as from the other");
        }
    }

    private static float Off(Vector2 place, Vector2 from, Vector2 to)
    {
        var step = to - from;
        var t = Math.Clamp(Vector2.Dot(place - from, step) / step.LengthSquared(), 0, 1);
        return Vector2.Distance(place, from + step * t);
    }
}
