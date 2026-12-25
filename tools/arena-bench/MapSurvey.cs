using System.Numerics;
using Machines.Import.Model;
using Machines.Sim;
using Machines.Sim.Navigation;
using Machines.Sim.World;

namespace Machines.ArenaBench;

/// <summary>
/// Looks over every scenario with two pods or more: how far apart the pods are by land, and how much longer the way gets when a
/// broad strip round the middle of the shortest one is closed. A second way hardly longer than the first is a second lane.
/// </summary>
internal static class MapSurvey
{
    /// <summary>How broad a strip round the first way is closed, and the shares of it left open near either end.</summary>
    private const float Strip = 70, Ends = 0.2f;

    public static void Run(GameData data, string? pictures, string? only)
    {
        foreach (var file in Directory.GetFiles(data.Folder, "*.scn").Order(StringComparer.Ordinal))
        {
            var name = Path.GetFileNameWithoutExtension(file);
            if (only is not null && name != only || !Directory.Exists(Path.Combine(data.Folder, "models", "planet", name)))
                continue;
            GameWorld world;
            try
            {
                var scenario = data.LoadScenario(name);
                var races = scenario.Races.Where(r => r.Constructions.Any(c => c.Type == "POD") || r.Machines.Count > 0)
                    .Select(r => r.Race).ToDictionary(r => r, _ => Controller.Player);
                if (races.Count < 2)
                    continue;
                world = MatchSetup.Create(data, name, name, races);
            }
            catch (Exception e)
            {
                Console.WriteLine($"{name}: {e.Message}");
                continue;
            }
            // The ground without the scenario's own buildings: an arena sets down its own.
            foreach (var building in world.Constructions.ToList())
                world.Nav.SetBuilding(building.Footprint, present: false);
            var nav = world.Nav;
            var pods = world.Constructions.Where(c => c.IsType("POD")).Select(c => (Name: c.Race.ToString(), c.Position))
                .Concat(world.Races.Keys.Where(r => !world.Constructions.Any(c => c.Race == r && c.IsType("POD")))
                    .Select(r => (Name: r + "*", Position: world.Machines.FirstOrDefault(m => m.Race == r)?.Position ?? default))
                    .Where(p => p.Position != default)).ToList();
            var free = 0;
            for (var y = 0; y < nav.Depth; y++)
            {
                for (var x = 0; x < nav.Width; x++)
                    free += nav.IsFree(x, y, false) ? 1 : 0;
            }
            Console.WriteLine($"{name}: {nav.Width * 4} x {nav.Depth * 4} m, {100f * free / (nav.Width * nav.Depth):0} % open; "
                + string.Join(", ", pods.Select(p => $"{p.Name} {p.Position.X:0},{p.Position.Y:0}")));
            for (var i = 0; i < pods.Count; i++)
            {
                for (var j = i + 1; j < pods.Count; j++)
                {
                    if (Ways(nav, pods[i].Position, pods[j].Position) is { } ways)
                        Console.WriteLine($"   {pods[i].Name,-7} {pods[j].Name,-7} first {ways.First:0} m, second "
                            + (ways.Second is { } s ? $"{s:0} m, ratio {s / ways.First:0.00}, {ways.Apart:0} m apart at most" : "none"));
                }
            }
            if (pictures is not null)
                Draw(nav, pods.Select(p => p.Position), Path.Combine(pictures, name + ".pgm"));
        }
    }

    private static (float First, float? Second, float Apart)? Ways(NavGrid nav, Vector2 a, Vector2 b)
    {
        if (nav.NearestFreePoint(a, false) is not { } from || nav.NearestFreePoint(b, false) is not { } to
            || Route(nav, from, to) is not { } first)
            return null;
        var length = Length(first);
        var closed = Between(first, length).ToList();
        foreach (var at in closed)
            nav.SetBuilding((at - new Vector2(Strip), at + new Vector2(Strip)), present: true);
        var second = Route(nav, from, to);
        foreach (var at in closed)
            nav.SetBuilding((at - new Vector2(Strip), at + new Vector2(Strip)), present: false);
        if (second is null)
            return (length, null, 0);
        return (length, Length(second), Between(second, Length(second)).Max(p => closed.Min(q => Vector2.Distance(p, q))));
    }

    internal static List<Vector2>? Route(NavGrid nav, Vector2 from, Vector2 to)
    {
        var path = nav.FindPath(from, to, false, int.MaxValue).ToList();
        if (path.Count == 0 || Vector2.Distance(path[^1], to) > 12)
            return null;
        path.Insert(0, from);
        return path;
    }

    internal static float Length(List<Vector2> path) => path.Zip(path.Skip(1), Vector2.Distance).Sum();

    private static IEnumerable<Vector2> Between(List<Vector2> path, float length)
    {
        var gone = 0f;
        for (var i = 1; i < path.Count; i++)
        {
            var step = Vector2.Distance(path[i - 1], path[i]);
            for (var at = 0f; at < step; at += 20)
            {
                if (gone + at > length * Ends && gone + at < length * (1 - Ends))
                    yield return Vector2.Lerp(path[i - 1], path[i], at / step);
            }
            gone += step;
        }
    }

    /// <summary>A picture of the ground: open light, water grey, blocked dark, the marks white. Its rows go up the map's y as they go down the picture.</summary>
    internal static void Draw(NavGrid nav, IEnumerable<Vector2> marks, string file)
    {
        var pixels = new byte[nav.Width * nav.Depth];
        for (var y = 0; y < nav.Depth; y++)
        {
            for (var x = 0; x < nav.Width; x++)
                pixels[y * nav.Width + x] = (byte)(nav.IsFree(x, y, false) ? 200 : nav.IsFree(x, y, true) ? 110 : 30);
        }
        foreach (var at in marks)
        {
            var (cx, cy) = nav.Cell(at);
            for (var y = Math.Max(0, cy - 3); y <= Math.Min(nav.Depth - 1, cy + 3); y++)
            {
                for (var x = Math.Max(0, cx - 3); x <= Math.Min(nav.Width - 1, cx + 3); x++)
                    pixels[y * nav.Width + x] = 255;
            }
        }
        using var stream = File.Create(file);
        stream.Write(System.Text.Encoding.ASCII.GetBytes($"P5 {nav.Width} {nav.Depth} 255\n"));
        stream.Write(pixels);
    }
}
