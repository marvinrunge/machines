// The test range, data/maps/testgelaende.scn: a skirmish map on which every machine and building can be tried
// (user 2026-12-20: "Baue mir eine Test karte in skirmish wo ich alle einheiten ausprobieren kann").
//
// Each of four starts, one near each corner of the planet, gets the same arsenal: every building and every machine the exporter lists
// (classic/models.txt, as tools/showcase-map.py takes them) and the Demon Warlord, in rows by kind, with everything
// researched (data/maps/testgelaende.rsi, written here too) and 10000 BMUs. The races have no AI script and no allies, so whichever start
// the player takes, the others are the same arsenal standing still as targets: nothing of theirs moves unless shot at
// or in reach, and nothing of theirs is ever built. The mineral sites are the original map's.
//
// Places are checked against what the sim walks on (NavGrid): a building's footprint must be free, as when it is placed
// in a match, a machine's cells too, and all of a race's things lie in one region with its pod.
//
//   dotnet run --project tools/test-range [-- <planet, m_moon>]
//
// The planet's own original scenario (data/original/<planet>.scn) gives the mineral sites. Another planet needs its
// line in data/maps/maps.txt changed too.
using System.Globalization;
using System.Numerics;
using Machines.Import.Model;
using Machines.Sim;
using Machines.Sim.Combat;
using Machines.Sim.Navigation;
using Machines.Sim.World;

var repo = AppContext.BaseDirectory;
while (!File.Exists(Path.Combine(repo, "Machines.sln")))
    repo = Path.GetDirectoryName(repo) ?? throw new DirectoryNotFoundException("Machines.sln not found");
var planetName = args.Length > 0 ? args[0] : "m_moon";
var data = GameData.Load(Path.Combine(repo, "data", "original"));
var planet = data.LoadPlanet(planetName);
var world = new GameWorld(data, planet, 1);
var heightsFile = Path.Combine(repo, "classic", "planets", planetName, "heights.bin");
var terrain = File.Exists(heightsFile) ? TerrainHeights.FromExport(File.ReadAllBytes(heightsFile)) : null;
var original = data.LoadScenario(planetName);
var nav = world.Nav;
var size = new Vector2(nav.Width * nav.CellSize, nav.Depth * nav.CellSize);
var inv = CultureInfo.InvariantCulture;

// TR_PICTURE=<file.ppm> draws the walkable ground (grey), each region in its own shade, for choosing a planet.
if (Environment.GetEnvironmentVariable("TR_PICTURE") is { Length: > 0 } picture)
{
    using var ppm = File.Create(picture);
    ppm.Write(System.Text.Encoding.ASCII.GetBytes($"P6 {nav.Width} {nav.Depth} 255\n"));
    for (var y = 0; y < nav.Depth; y++)
        for (var x = 0; x < nav.Width; x++)
        {
            var free = nav.IsFree(x, y, Mobility.Land);
            var r = free ? nav.Region(x, y, Mobility.Land) : 0;
            ppm.Write(free ? [(byte)(80 + r * 37 % 170), (byte)(80 + r * 71 % 170), (byte)(80 + r * 13 % 170)] : [0, 0, 0]);
        }
}


// ---- what each race gets ---------------------------------------------------------------------------------------------

var buildings = new List<Item>();
var machines = new List<Item>();
foreach (var line in File.ReadLines(Path.Combine(repo, "classic", "models.txt")))
{
    var w = line.Split(' ', StringSplitOptions.RemoveEmptyEntries);
    if (w.Length < 3)
        continue;
    var level = int.Parse(w[2], inv);
    if (w[0] == "CONSTRUCTION")
    {
        // CONSTRUCTION type level [subtype] [weapons]; FACTORY, HARDWARE_LAB and MISSILE_EMPLACEMENT have a subtype.
        var hasSub = w[1] is "FACTORY" or "HARDWARE_LAB" or "MISSILE_EMPLACEMENT";
        buildings.Add(new Item(true, w[1], hasSub ? w[3] : null, level, hasSub ? w.ElementAtOrDefault(4) : w.ElementAtOrDefault(3)));
    }
    else if (w[0] == "MACHINE")
    {
        var hasSub = w.Length > 3 && data.Parm.Machines.Any(m => m.Type == w[1] && m.SubType == w[3]);
        var sub = hasSub ? w[3] : null;
        var combo = w.ElementAtOrDefault(hasSub ? 4 : 3);
        machines.Add(new Item(false, w[1], sub, level, combo));
    }
}
// The Demon Warlord, the remake's own commander with the virus, whom no scenario and no model list knows.
machines.Add(new Item(false, VirusRules.Demon.Type, VirusRules.Demon.SubType, VirusRules.Demon.HardwareLevel, VirusRules.Demon.WeaponCombo));

string[] buildingRows = ["FACTORY", "HARDWARE_LAB", "SMELTER MINE GARRISON BEACON", "MISSILE_EMPLACEMENT"];
string[] machineRows = ["GRUNT", "ASSASSIN", "KNIGHT", "BALLISTA", "NINJA", "BOSS", "OVERSEER", "COMMANDER",
    "CONSTRUCTOR TECHNICIAN", "RESOURCE_CARRIER GEO_LOCATOR SPY_LOCATOR APC"];
int RowOf(Item item, string[] rows) => Array.FindIndex(rows, r => r.Split(' ').Contains(item.SubType ?? item.Type) || r.Split(' ').Contains(item.Type));
var rowsOfBuildings = buildings.Where(b => b.Type != "POD").GroupBy(b => RowOf(b, buildingRows)).OrderBy(g => g.Key)
    .Select(g => g.OrderBy(b => b.SubType).ThenBy(b => b.Level).ToList()).ToList();
var rowsOfMachines = machines.GroupBy(m => RowOf(m, machineRows)).OrderBy(g => g.Key)
    .Select(g => g.OrderBy(m => Array.IndexOf(machineRows[g.Key].Split(' '), m.SubType is { } s && machineRows[g.Key].Contains(s) ? s : m.Type))
        .ThenBy(m => m.Level).ToList()).ToList();
if (rowsOfBuildings.Any(r => RowOf(r[0], buildingRows) < 0) || rowsOfMachines.Any(r => RowOf(r[0], machineRows) < 0))
    throw new InvalidOperationException("a building or machine belongs to no row");
var pod = buildings.Single(b => b.Type == "POD");

// ---- laying it out ---------------------------------------------------------------------------------------------------

const float Step = 2, BuildingGap = 8, MachineGap = 9, RowGap = 10;
// The four corners of the planet, a sixth of its size in from the edges, far apart: the original's starts can lie near the
// middle (Yellow on the moon), where two arsenals would stand within each other's reach.
var corners = new Dictionary<Race, Vector2>
{
    [Race.Red] = new(1, 1), [Race.Blue] = new(5, 1), [Race.Green] = new(5, 5), [Race.Yellow] = new(1, 5),
};
var starts = Enum.GetValues<Race>().Select(r => (Race: r, Pod: nav.NearestFreePoint(corners[r] * size / 6, Mobility.Land)
    ?? throw new InvalidOperationException($"no ground near {corners[r] * size / 6}"))).ToList();
var output = new List<string>
{
    "// The test range: every machine and building of the game for whichever start you take, everything researched, and the",
    "// same arsenal standing still at the other starts as targets (no AI script, no allies). Written by tools/test-range.",
    "RACES_DEFAULT",
};
output.AddRange(starts.Select((s, i) => $"\t{s.Race.ToString().ToUpperInvariant()} {(i == 0 ? "PC" : "AI")}"));
output.Add("ENDRACES_DEFAULT");
output.Add("");
output.Add("RESEARCH_ITEMS data/testgelaende.rsi");
output.Add("ENDRESEARCH_ITEMS");
output.Add("");
output.Add("MINERAL SITES");
output.AddRange(original.MineralSites.Select(s => FormattableString.Invariant($"SITE {s.Grade} {s.Ore} {s.Position.X:0.##} {s.Position.Y:0.##} {s.Position.Z:0.##}")
    + (s.Level == ResourceLevel.Default ? "" : " " + s.Level.ToString().ToUpperInvariant())));
output.Add("ENDSITES");
output.Add("");

foreach (var (race, podAt) in starts)
{
    // The layout grows from the start towards the middle of the map, rows across, row after row away from the edge.
    var dir = new Vector2(podAt.X < size.X / 2 ? 1 : -1, podAt.Y < size.Y / 2 ? 1 : -1);
    var origin = podAt;
    const float Across = 330, Deep = 560;
    var taken = new List<(Vector2 Min, Vector2 Max)>();
    var placed = new List<(Item Item, Vector2 At)>();
    var podCell = nav.Cell(podAt);
    var region = nav.Region(podCell.X, podCell.Y, Mobility.Land);

    // Local u (across) and v (deep), both from 0 at the origin, turned into the world by dir.
    Vector2 World(float u, float v) => origin + new Vector2(u * dir.X, v * dir.Y);

    // The box an item takes at a world point, with its gap around it.
    (Vector2 Min, Vector2 Max) Footprint(Item item, Vector2 at, float gap)
    {
        if (item.Building)
        {
            var spec = data.Parm.Construction(item.SubType is null ? item.Type : $"{item.Type} {item.SubType}");
            var probe = new Construction(0, race, at, spec, spec.Level(item.Level), 0);
            return (probe.Footprint.Min - new Vector2(gap), probe.Footprint.Max + new Vector2(gap));
        }
        var mspec = data.Parm.Machine(item.SubType is null ? item.Type : $"{item.Type} {item.SubType}");
        var r = Machine.RadiusOf(mspec.Level(item.Level)) + gap;
        return (at - new Vector2(r), at + new Vector2(r));
    }

    bool Fits((Vector2 Min, Vector2 Max) box, (Vector2 Min, Vector2 Max) core)
    {
        if (!nav.OnPlanet(box.Min) || !nav.OnPlanet(box.Max) || !nav.IsAreaFree(core))
            return false;
        if (taken.Any(t => box.Min.X < t.Max.X && t.Min.X < box.Max.X && box.Min.Y < t.Max.Y && t.Min.Y < box.Max.Y))
            return false;
        var (x0, y0) = nav.Cell(core.Min);
        var (x1, y1) = nav.Cell(core.Max);
        for (var y = y0; y <= y1; y++)
            for (var x = x0; x <= x1; x++)
                if (nav.Region(x, y, Mobility.Land) != region)
                    return false;
        return true;
    }

    // Puts the items of a row in reading order from (u, v); returns the v below the row.
    float Row(List<Item> items, float v)
    {
        var u = 0f;
        var bottom = v;
        // Whether the line being filled has anything in it: an empty one moves down a step, not below itself.
        var line = false;
        foreach (var item in items)
        {
            var gap = item.Building ? BuildingGap : MachineGap;
            // The item's extent from its centre, along u and v.
            var probe = Footprint(item, Vector2.Zero, 0);
            var half = (probe.Max - probe.Min) / 2;
            var halfUV = new Vector2(half.X, half.Y);
            for (var tries = 0; ; tries++)
            {
                if (u + 2 * halfUV.X > Across)
                {
                    u = 0;
                    v = line ? bottom + RowGap : v + Step;
                    line = false;
                }
                if (v > Deep)
                    throw new InvalidOperationException($"{race}: no room left for {item}");
                var at = World(u + halfUV.X, v + halfUV.Y);
                var core = Footprint(item, at, 0);
                var box = Footprint(item, at, gap / 2);
                if (Fits(box, core))
                {
                    taken.Add(box);
                    placed.Add((item, at));
                    u += 2 * halfUV.X + gap;
                    bottom = Math.Max(bottom, v + 2 * halfUV.Y);
                    line = true;
                    break;
                }
                u += Step;
            }
        }
        return bottom + RowGap;
    }

    // The pod alone first, the machines row by row after it, then the buildings in rows.
    var debug = Environment.GetEnvironmentVariable("TR_DEBUG") == "1";
    var next = Row([pod], 0);
    foreach (var row in rowsOfMachines.Concat(rowsOfBuildings))
    {
        if (row[0].Building && !placed.Skip(1).Any(p => p.Item.Building))
            next += 10;
        next = Row(row, next);
        if (debug)
            Console.WriteLine($"  {row[0]}: v {next:0}");
    }

    var machinesPlaced = placed.Where(p => !p.Item.Building).ToList();
    var middle = machinesPlaced.Aggregate(Vector2.Zero, (s, p) => s + p.At) / machinesPlaced.Count;
    var raceName = race.ToString().ToUpperInvariant();
    output.Add($"RACE {raceName} none");
    // The camera stands south of the machines, looking north at them, as the original's cameras do.
    var camera = new Vector2(middle.X, Math.Max(placed.Where(p => !p.Item.Building).Max(p => p.At.Y), middle.Y) + 40);
    output.Add(FormattableString.Invariant($"CAMERA_POS {camera.X:0} {Math.Min(camera.Y, size.Y - 20):0} 120 -90 41 0 ZENITH"));
    output.Add("VIRTUAL_BEACON LEVEL_3_BEACON");
    output.Add("NBMU 10000");
    output.Add("CONSTRUCTIONS");
    foreach (var (item, at) in placed.Where(p => p.Item.Building))
        output.Add(string.Join(' ', new[] { item.Type, item.Level.ToString(inv), F(at.X), F(at.Y), Z(at), "0", item.SubType, item.Combo }.OfType<string>()));
    output.Add("MACHINES");
    foreach (var (item, at) in machinesPlaced)
        output.Add(string.Join(' ', new[] { item.Type, item.Level.ToString(inv), item.Level.ToString(inv), F(at.X), F(at.Y), Z(at), item.SubType, item.Combo }.OfType<string>()));
    output.Add("ENDRACE");
    output.Add("");
    var extent = placed.Select(p => p.At).ToList();
    Console.WriteLine($"{raceName}: {placed.Count(p => p.Item.Building)} buildings, {machinesPlaced.Count} machines, "
        + FormattableString.Invariant($"x {extent.Min(p => p.X):0}..{extent.Max(p => p.X):0}, y {extent.Min(p => p.Y):0}..{extent.Max(p => p.Y):0}"));
}

// Everything researched: every item of the research tree a scenario can name, for all races. The original's fulltech.rsi
// leaves out the Overseer 2 with the supercharger; the Demon Warlord is left to the match's option (MatchSetup.OfferDemon).
var research = new List<string>
{
    "// The test range's research (tools/test-range): every item of the research tree, researched, for all races.",
    "RACE ALL",
};
foreach (var item in data.ResearchTree.Items.Where(i => !i.Implicit && i.Key != VirusRules.Demon))
{
    var k = item.Key;
    research.Add(string.Join(' ', new[] { item.Kind == Machines.Import.Model.ResearchKind.Machine ? "MACHINE" : "CONSTRUCTION", "RESEARCHED", k.Type,
        k.HardwareLevel.ToString(inv), k.SubType is null ? null : "SUB " + k.SubType, k.WeaponCombo is null ? null : "WCOMBO " + k.WeaponCombo }.OfType<string>()));
}
File.WriteAllText(Path.Combine(repo, "data", "maps", "testgelaende.rsi"), string.Join("\r\n", research) + "\r\n");

var file = Path.Combine(repo, "data", "maps", "testgelaende.scn");
File.WriteAllText(file, string.Join("\r\n", output));
Console.WriteLine($"written {file} on {planetName}");

string F(float value) => value.ToString("0.00", inv);
string Z(Vector2 at) => (terrain?.At(at) ?? 0).ToString("0.000", inv);

internal sealed record Item(bool Building, string Type, string? SubType, int Level, string? Combo)
{
    public override string ToString() => $"{Type} {Level} {SubType} {Combo}".Trim();
}
