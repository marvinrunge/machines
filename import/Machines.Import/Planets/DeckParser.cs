using System.Numerics;
using Machines.Import.Model;
using Machines.Import.Parm;

namespace Machines.Import.Planets;

/// <summary>
/// Reads a ship deck (<c>&lt;planet&gt;.deck</c>), the remake's own format for the story's interiors:
/// <code>
/// DECK name width depth
/// GRID
/// ...      one row of width characters per metre, the north edge (y = depth - 1) first, the south edge last
/// ENDGRID
/// DOORS    letter name kind state             ENDDOORS
/// MARKERS  name x y angle [tags]              ENDMARKERS
/// PROPS    name type x y angle id             ENDPROPS
/// ZONES    name x0 y0 x1 y1 [tags]            ENDZONES
/// LIGHTS   name zone on|off|emergency         ENDLIGHTS
/// CAMS     name x y z yaw pitch               ENDCAMS
/// RAILS    name x y z x y z ...               ENDRAILS
/// SLIDES   name prop x0 y0 x1 y1 [tags]       ENDSLIDES
/// GROUND   name x0 y0 x1 y1 height            ENDGROUND
///          name x0 y0 x1 y1 x|y low high      (a ramp: low at its west or south edge, high across from it)
/// </code>
/// The grid's characters are <see cref="DeckCell"/>'s; <c>//</c> starts a comment. Every letter in the grid must be a
/// door, every door in the grid, every light's zone a zone, every slide's prop a prop, and every prop's id unique and below
/// <see cref="DoorTagBase"/> (the doors' artefacts are tagged from there). A zone tagged <c>variant=name cells=c</c> is
/// filled with the grid character c when the deck is read with that variant (off by default), so a deck can keep a
/// second layout of a place ready (the prologue's deck B: <c>variant=short</c>). tools/deck/deck.mjs reads the same file.
/// </summary>
public static class DeckParser
{
    /// <summary>The first scenario tag of the doors' artefacts: door i of DOORS is tagged DoorTagBase + 10 i (its second leaf one more).</summary>
    public const int DoorTagBase = 1000;

    public static Deck Load(string path, string? variant = null) => Planet.WithFileName(path, () => Parse(File.ReadAllText(path), variant));

    public static Deck Parse(string text, string? variant = null)
    {
        var lines = TextLines.Read(text).ToList();
        string? name = null;
        int width = 0, depth = 0, gapScale = 1;
        char[]? cells = null;
        List<DeckDoor> doors = [];
        List<DeckMarker> markers = [];
        List<DeckProp> props = [];
        List<DeckZone> zones = [];
        List<DeckLight> lights = [];
        List<DeckCamera> cameras = [];
        List<DeckRail> rails = [];
        List<DeckSlide> slides = [];
        List<DeckGround> grounds = [];

        for (var i = 0; i < lines.Count; i++)
        {
            var line = lines[i];
            switch (line.Keyword)
            {
                case "DECK":
                    Count(line, 3, 4);
                    name = line.Args[0];
                    (width, depth) = (Int(line, 1), Int(line, 2));
                    gapScale = line.Args.Count > 3 ? Int(line, 3) : 1;
                    if (gapScale < 1)
                        throw new ParmFormatException("a deck's scale is 1 or more", line.LineNumber);
                    if (width <= 0 || depth <= 0)
                        throw new ParmFormatException("a deck needs a size above 0", line.LineNumber);
                    break;

                case "GRID":
                    if (name is null)
                        throw new ParmFormatException("GRID before DECK", line.LineNumber);
                    cells = new char[width * depth];
                    for (var row = 0; row < depth; row++)
                    {
                        if (++i >= lines.Count || lines[i].Keyword == "ENDGRID")
                            throw new ParmFormatException($"the grid has {row} rows, not {depth}", line.LineNumber);
                        var cellsRow = lines[i];
                        if (cellsRow.Args.Count != 0 || cellsRow.Keyword.Length != width)
                            throw new ParmFormatException($"a grid row must be {width} characters without spaces", cellsRow.LineNumber);
                        var y = depth - 1 - row;
                        for (var x = 0; x < width; x++)
                        {
                            var c = cellsRow.Keyword[x];
                            if (!Deck.Known(c))
                                throw new ParmFormatException($"unknown grid character '{c}'", cellsRow.LineNumber);
                            cells[y * width + x] = c;
                        }
                    }
                    if (++i >= lines.Count || lines[i].Keyword != "ENDGRID")
                        throw new ParmFormatException($"expected ENDGRID after {depth} rows", line.LineNumber);
                    break;

                case "DOORS":
                    foreach (var entry in Section(lines, ref i, "ENDDOORS"))
                    {
                        Count(entry, 3, 3);
                        if (entry.Keyword.Length != 1 || entry.Keyword[0] is < 'A' or > 'Z')
                            throw new ParmFormatException($"a door's letter is one of A to Z, not '{entry.Keyword}'", entry.LineNumber);
                        if (entry.Args[2] is not ("open" or "closed" or "locked"))
                            throw new ParmFormatException($"a door is open, closed or locked, not '{entry.Args[2]}'", entry.LineNumber);
                        doors.Add(new DeckDoor(entry.Keyword[0], entry.Args[0], entry.Args[1], entry.Args[2], entry.LineNumber));
                    }
                    break;

                case "MARKERS":
                    foreach (var entry in Section(lines, ref i, "ENDMARKERS"))
                    {
                        Count(entry, 3, int.MaxValue);
                        markers.Add(new DeckMarker(entry.Keyword, new Vector2(Float(entry, 0), Float(entry, 1)), Float(entry, 2), entry.Args.Skip(3).ToList(), entry.LineNumber));
                    }
                    break;

                case "PROPS":
                    foreach (var entry in Section(lines, ref i, "ENDPROPS"))
                    {
                        Count(entry, 5, 5);
                        props.Add(new DeckProp(entry.Keyword, entry.Args[0], new Vector2(Float(entry, 1), Float(entry, 2)), Float(entry, 3), Int(entry, 4), entry.LineNumber));
                    }
                    break;

                case "ZONES":
                    foreach (var entry in Section(lines, ref i, "ENDZONES"))
                    {
                        Count(entry, 4, int.MaxValue);
                        var (min, max) = (new Vector2(Float(entry, 0), Float(entry, 1)), new Vector2(Float(entry, 2), Float(entry, 3)));
                        if (min.X >= max.X || min.Y >= max.Y)
                            throw new ParmFormatException("a zone must run from low to high", entry.LineNumber);
                        zones.Add(new DeckZone(entry.Keyword, min, max, entry.Args.Skip(4).ToList(), entry.LineNumber));
                    }
                    break;

                case "LIGHTS":
                    foreach (var entry in Section(lines, ref i, "ENDLIGHTS"))
                    {
                        Count(entry, 2, 2);
                        if (entry.Args[1] is not ("on" or "off" or "emergency"))
                            throw new ParmFormatException($"a light is on, off or emergency, not '{entry.Args[1]}'", entry.LineNumber);
                        lights.Add(new DeckLight(entry.Keyword, entry.Args[0], entry.Args[1], entry.LineNumber));
                    }
                    break;

                case "CAMS":
                    foreach (var entry in Section(lines, ref i, "ENDCAMS"))
                    {
                        Count(entry, 5, 5);
                        cameras.Add(new DeckCamera(entry.Keyword, new Vector3(Float(entry, 0), Float(entry, 1), Float(entry, 2)), Float(entry, 3), Float(entry, 4), entry.LineNumber));
                    }
                    break;

                case "RAILS":
                    foreach (var entry in Section(lines, ref i, "ENDRAILS"))
                    {
                        if (entry.Args.Count < 6 || entry.Args.Count % 3 != 0)
                            throw new ParmFormatException("a rail needs two or more points of x y z", entry.LineNumber);
                        rails.Add(new DeckRail(entry.Keyword,
                            Enumerable.Range(0, entry.Args.Count / 3).Select(k => new Vector3(Float(entry, 3 * k), Float(entry, 3 * k + 1), Float(entry, 3 * k + 2))).ToList(),
                            entry.LineNumber));
                    }
                    break;

                case "SLIDES":
                    foreach (var entry in Section(lines, ref i, "ENDSLIDES"))
                    {
                        Count(entry, 5, int.MaxValue);
                        slides.Add(new DeckSlide(entry.Keyword, entry.Args[0], new Vector2(Float(entry, 1), Float(entry, 2)),
                            new Vector2(Float(entry, 3), Float(entry, 4)), entry.Args.Skip(5).ToList(), entry.LineNumber));
                    }
                    break;

                case "GROUND":
                    foreach (var entry in Section(lines, ref i, "ENDGROUND"))
                    {
                        Count(entry, 5, 7);
                        var (min, max) = (new Vector2(Float(entry, 0), Float(entry, 1)), new Vector2(Float(entry, 2), Float(entry, 3)));
                        if (min.X >= max.X || min.Y >= max.Y)
                            throw new ParmFormatException("a piece of floor must run from low to high", entry.LineNumber);
                        if (entry.Args.Count == 5)
                            grounds.Add(new DeckGround(entry.Keyword, min, max, true, Float(entry, 4), Float(entry, 4), entry.LineNumber));
                        else if (entry.Args.Count == 7 && entry.Args[4] is "x" or "y")
                            grounds.Add(new DeckGround(entry.Keyword, min, max, entry.Args[4] == "x", Float(entry, 5), Float(entry, 6), entry.LineNumber));
                        else
                            throw new ParmFormatException("a ramp runs along x or y, from one height to another", entry.LineNumber);
                    }
                    break;

                default:
                    throw new ParmFormatException($"unexpected '{line.Keyword}'", line.LineNumber);
            }
        }

        if (name is null || cells is null)
            throw new ParmFormatException("a deck needs DECK and GRID", lines.Count > 0 ? lines[^1].LineNumber : 0);
        if (variant is not null)
            Fill(cells, width, depth, zones, variant);
        Check(cells, doors, zones, lights);
        CheckProps(props, slides);
        return new Deck(name, width, depth, cells, doors, markers, props, zones, lights, cameras, rails, gapScale, slides, variant, grounds);
    }

    /// <summary>Fills the zones of a variant (<c>variant=name cells=c</c>) with their character.</summary>
    private static void Fill(char[] cells, int width, int depth, List<DeckZone> zones, string variant)
    {
        var any = false;
        foreach (var zone in zones.Where(z => z.Tag("variant") == variant))
        {
            any = true;
            if (zone.Tag("cells") is not { Length: 1 } fill || !Deck.Known(fill[0]))
                throw new ParmFormatException($"zone {zone.Name} of variant {variant} needs cells= one grid character", zone.LineNumber);
            for (var y = Math.Max(0, (int)zone.Min.Y); y < Math.Min(depth, (int)MathF.Ceiling(zone.Max.Y)); y++)
                for (var x = Math.Max(0, (int)zone.Min.X); x < Math.Min(width, (int)MathF.Ceiling(zone.Max.X)); x++)
                    cells[y * width + x] = fill[0];
        }
        if (!any)
            throw new ParmFormatException($"the deck has no variant {variant}", 0);
    }

    private static void CheckProps(List<DeckProp> props, List<DeckSlide> slides)
    {
        if (props.GroupBy(p => p.Id).FirstOrDefault(g => g.Count() > 1) is { } twice)
            throw new ParmFormatException($"prop id {twice.Key} is given twice ({string.Join(", ", twice.Select(p => p.Name))})", twice.Last().LineNumber);
        if (props.FirstOrDefault(p => p.Id >= DoorTagBase) is { } high)
            throw new ParmFormatException($"prop {high.Name}'s id {high.Id} is {DoorTagBase} or more, where the doors' ids start", high.LineNumber);
        if (slides.FirstOrDefault(s => props.All(p => p.Name != s.Prop)) is { } loose)
            throw new ParmFormatException($"slide {loose.Name} carries no prop {loose.Prop}", loose.LineNumber);
    }

    private static void Check(char[] cells, List<DeckDoor> doors, List<DeckZone> zones, List<DeckLight> lights)
    {
        var letters = cells.Where(c => c is >= 'A' and <= 'Z').ToHashSet();
        if (letters.FirstOrDefault(l => doors.All(d => d.Letter != l)) is var stray and not '\0')
            throw new ParmFormatException($"door {stray} in the grid is not in DOORS", 0);
        if (doors.FirstOrDefault(d => !letters.Contains(d.Letter)) is { } missing)
            throw new ParmFormatException($"door {missing.Letter} ({missing.Name}) is not in the grid", missing.LineNumber);
        if (doors.GroupBy(d => d.Letter).FirstOrDefault(g => g.Count() > 1) is { } twice)
            throw new ParmFormatException($"door {twice.Key} is listed twice", twice.Last().LineNumber);
        if (lights.FirstOrDefault(l => zones.All(z => z.Name != l.Zone)) is { } dark)
            throw new ParmFormatException($"light {dark.Name} names no zone {dark.Zone}", dark.LineNumber);
    }

    private static IEnumerable<ParmLine> Section(List<ParmLine> lines, ref int i, string end)
    {
        var start = lines[i].LineNumber;
        var entries = new List<ParmLine>();
        while (++i < lines.Count && lines[i].Keyword != end)
            entries.Add(lines[i]);
        if (i >= lines.Count)
            throw new ParmFormatException($"expected {end}", start);
        return entries;
    }

    private static void Count(ParmLine line, int least, int most)
    {
        if (line.Args.Count < least || line.Args.Count > most)
            throw new ParmFormatException($"'{line.Keyword}' has {line.Args.Count} values", line.LineNumber);
    }

    private static float Float(ParmLine line, int index) => ParmDataParser.ParseFloat(line.Args[index], line);

    private static int Int(ParmLine line, int index) => ParmDataParser.ParseInt(line.Args[index], line);
}
