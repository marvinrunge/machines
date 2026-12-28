using System.Text.RegularExpressions;
using Godot;
using Machines.Import.Model;

namespace Machines.Game;

/// <summary>
/// The buildings' colours after the original's textures (user 2026-12-23: the yellow ones looked wrong, "Ja, alle Gebäude").
/// In the original every race paints its buildings its own way: not only the walls but the sand-coloured plates (chimneys,
/// ramps) and the slate ones (flanks) as well, which <see cref="LackShader"/>'s maps hold as the red race has them. Red
/// therefore keeps the machines' colours and the maps' plates; the others have a set for all buildings and own ones where
/// the original strays from it.
/// </summary>
public static partial class BuildingColours
{
    /// <summary>What a part has instead of the machines' main colour, of the maps' sand and of their slate; null: those.</summary>
    public readonly record struct Walls(Color? Main, Color? Sand, Color? Slate);

    /// <summary>A row of the table: the start of a part's texture name (the longest one that has a colour counts), then main,
    /// sand and slate; "" leaves it to the shorter ones, "map" keeps the maps' colour. <paramref name="Bright"/> makes up for
    /// plates that are dark in the maps.</summary>
    private readonly record struct Row(string Part, string Main, string Sand, string Slate, float Bright = 1);

    private static readonly Dictionary<Race, Row[]> Table = new()
    {
        [Race.Blue] =
        [
            new("", "#3b5273", "#9c5e16", "#8a2030"),
            new("beacon", "#1e3474", "", "#202c56", 1.9f),
            new("civilian-lab", "#2c5678", "", "map"),
            new("garrison", "#2a3f78", "", "map"),
            new("icbm-5-barrel", "", "", "map"),
            new("military-factory-1-chimney", "#263c50", "", ""),
            new("military-factory-3-tower", "#263c50", "", ""),
            new("military-factory-5-tower", "#263c50", "", ""),
            new("military-factory-4", "", "#7f868e", ""),
            new("military-factory-4-chimney", "#1d2b58", "", ""),
            new("military-lab-1", "", "#5a5426", "", 2.2f),
            new("military-lab-3", "#2f5a80", "#56532c", "", 1.3f),
            new("mine-1", "", "#4a2e16", "#3c4048", 1.2f),
            new("mine-3", "", "#4a2e16", "#3c4048", 1.2f),
            new("mine-5", "#4c6a88", "", "map"),
            new("pod-1", "#2a3f78", "", ""),
            new("pod-1-dome", "#56606e", "", ""),
            new("smelter-1-furnace", "#2b3c4e", "", ""),
            new("smelter-1-hall", "", "", "map"),
            new("smelter-3", "", "#747a82", ""),
        ],
        [Race.Green] =
        [
            new("", "#214d18", "#94862a", "#a0963a"),
            new("beacon", "", "", "#1f3a1c", 1.9f),
            new("civilian-lab", "#1d4428", "", "map"),
            new("garrison", "", "", "#22351c"),
            new("icbm-5-barrel", "", "", "map"),
            new("military-factory-4", "", "#3c7a28", ""),
            new("military-factory-4-chimney", "#1b3420", "", ""),
            new("military-lab-1", "", "#28382a", "", 2.2f),
            new("military-lab-3", "", "#2a4630", "", 1.3f),
            new("mine-1", "", "#4a4418", "#2a4420", 1.2f),
            new("mine-3", "", "#4a4418", "#2a4420", 1.2f),
            new("mine-5", "", "", "map"),
            new("pod-1-dome", "#1a3a16", "", ""),
            new("smelter-1-furnace", "#1a3216", "", ""),
            new("smelter-1-hall", "", "", "#3a8426"),
            new("smelter-3", "", "#86888a", ""),
        ],
        [Race.Yellow] =
        [
            new("", "#947a18", "#4c4012", "#2c2822"),
            new("beacon", "", "", "#7a1c18", 1.9f),
            new("civilian-factory-3", "#2b2823", "#8a7418", ""),
            new("civilian-factory-5", "#2b2823", "#8a7418", ""),
            new("civilian-factory-5-front", "#6b5816", "", ""),
            new("civilian-lab-1-back", "#32110f", "", ""),
            new("civilian-lab-1-rear", "#32110f", "", ""),
            new("civilian-lab-3-side", "#32110f", "", ""),
            new("civilian-lab-3-roof", "#32110f", "", ""),
            new("icbm-5", "", "#7a6618", "map"),
            new("military-factory-4", "", "#747a80", ""),
            new("military-lab-1", "", "#5f7076", "", 2.2f),
            new("military-lab-3", "", "#5f7076", "", 1.3f),
            new("mine-1", "", "#26231f", "#33302c"),
            new("mine-3", "", "#26231f", "#33302c"),
            new("mine-5", "", "", "map"),
            new("smelter-1", "", "#8a7418", ""),
            new("smelter-1-furnace", "#5a4712", "", ""),
            new("smelter-3", "", "#3a3a3c", ""),
        ],
    };

    [GeneratedRegex(@"[/\\]((beacon|pod|garrison|mine|smelter|icbm|(civilian|military)-(factory|lab))-\d-[^/\\]*)[/\\]")]
    private static partial Regex Part();

    /// <summary>The name of the building's part a texture is of (or the first one a model's text names); null for anything but a building's.</summary>
    public static string? PartOf(string texture) => Part().Match(texture) is { Success: true } found ? found.Groups[1].Value : null;

    /// <summary>The colours of a building's part in a race.</summary>
    public static Walls Of(string part, Race race)
    {
        if (!Table.TryGetValue(race, out var rows))
            return default;
        var fitting = rows.Where(r => part.StartsWith(r.Part, StringComparison.Ordinal)).OrderByDescending(r => r.Part.Length).ToList();
        return new(Pick(r => r.Main), Pick(r => r.Sand, true), Pick(r => r.Slate, true));

        Color? Pick(Func<Row, string> which, bool plate = false)
        {
            var row = fitting.First(r => which(r) != "");
            return which(row) == "map" ? null : Color.FromHtml(which(row)) * (plate ? row.Bright : 1);
        }
    }
}
