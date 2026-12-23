using Godot;
using Machines.Import.Model;

namespace Machines.Game;

/// <summary>
/// Every machine at a glance, without a map to load (user 2026-12-04: "zeig mal alle units im spiel … macht es sinn eine
/// mini anwendung oder scene zu bauen? dann lädt es nicht immer so lange"): run res://scenes/Studio.tscn with
/// <c>MACHINES_STUDIO=&lt;out folder&gt;</c> and <c>MACHINES_STUDIO_LINEUP=original,overhauled,hd</c> (any of them; hd needs
/// MACHINES_HD_MODELS=1 outside the editor). Per look, &lt;out&gt;/lineup-&lt;look&gt;.png holds every machine of
/// classic/models.txt (each type at each level with its first loadout), then Wired's (classic/wired/models.txt) and the
/// story's own (the rest of classic/wired/models/red: the old Grunts, the old Gorilla), built as the game builds them in
/// that look, in red, from the front left. MACHINES_STUDIO_LINEUP_FACE=1 frames each one's eye box instead, close up,
/// its eyes lit. MACHINES_STUDIO_VIEW turns the camera as for the other pictures.
/// </summary>
public partial class Studio
{
    private const int LineupCell = 512;

    /// <summary>
    /// Every machine once with its name: each type of classic/models.txt at each level with its first loadout, then
    /// Wired's (classic/wired/models.txt) and the story's own (the rest of classic/wired/models/red). Also the
    /// Showroom's.
    /// </summary>
    internal static List<(Export Export, string Label)> LineupExports(bool buildings = false)
    {
        // The buildings instead (the showroom's building hall, user 2026-12-18: "für die gebäude auch eine test scene"):
        // each kind at each level once.
        if (buildings)
            return ReadExports().Where(e => e.Building).GroupBy(e => (e.Kind, e.Level))
                .Select(g => (g.First(), $"{Names.GetValueOrDefault(g.Key.Kind, g.Key.Kind)} {g.Key.Level}")).ToList();
        System.Environment.SetEnvironmentVariable("MACHINES_STUDIO_WIRED", "1");  // Wired's list too, by type and level
        var exports = new List<(Export Export, string Label)>();
        foreach (var group in ReadExports().Where(e => !e.Building)
                     .GroupBy(e => (e.Kind, e.Level, Wired: e.Loadout == "WIRED" || e.Id.EndsWith("_WIRED", StringComparison.Ordinal))))
            // The loadout rebuilt in HD (classic/built) where there is one, so the HD column shows it (and the showroom's editor can move it).
            exports.Add((group.FirstOrDefault(e => File.Exists(Path.Combine(Paths.Classic, "built", "models", "red", e.Id + ".json"))) ?? group.First(), $"{Names.GetValueOrDefault(group.Key.Kind, group.Key.Kind)} {group.Key.Level}" + (group.Key.Wired ? " Wired" : "")));
        // The story's own machines: in Wired's folder, not in its list.
        var listed = exports.Select(e => e.Export.Id).ToHashSet();
        var story = Path.Combine(Paths.Classic, "wired", "models", "red");
        if (Directory.Exists(story))
            foreach (var file in Directory.GetFiles(story, "*.json").Order())
                if (Path.GetFileNameWithoutExtension(file) is var id && !listed.Contains(id))
                    exports.Add((new Export(id, "STORY", 0, null), id.Replace('_', ' ').ToLowerInvariant()));
        return exports;
    }

    private async Task Lineup(string output, string looks)
    {
        Directory.CreateDirectory(output);
        var exports = LineupExports();
        var faces = System.Environment.GetEnvironmentVariable("MACHINES_STUDIO_LINEUP_FACE") == "1";
        // MACHINES_STUDIO_LINEUP_RACE=Blue: them all in that race.
        var race = Enum.TryParse<Race>(System.Environment.GetEnvironmentVariable("MACHINES_STUDIO_LINEUP_RACE"), out var asked) ? asked : Race.Red;
        foreach (var name in looks.Split(',', StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries))
        {
            var look = name.ToLowerInvariant() switch
            {
                "original" or "classic" => ModelLook.Original,
                "overhauled" => ModelLook.Overhauled,
                _ => ModelLook.Hd,
            };
            _assets = new ClassicAssets(Paths.Root, look);
            var cells = new List<(string Label, Image Picture)>();
            foreach (var (export, label) in exports)
            {
                if (Build(export, race) is not { } unit)
                    continue;
                unit.View.Visible = true;
                Show(unit, _ => true);
                var points = faces && unit.Face.Count > 0 ? Points(unit, unit.Face.Contains) : Points(unit, _ => true);
                if (points.Count > 3)
                {
                    var (centre, distance) = Frame(points);
                    Aim(centre, distance);
                    cells.Add((label, (await Shoot(LineupCell)).OnWhite()));
                }
                unit.View.QueueFree();
            }
            var path = Path.Combine(output, $"lineup-{name.ToLowerInvariant()}{(faces ? "-faces" : "")}.png");
            Save(await Compose(cells, LineupCell, 44, 24), path);
            GD.Print($"Studio: {cells.Count} machines in {path}");
        }
        foreach (var line in _report)
            GD.Print(line);
    }
}
