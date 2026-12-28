using System.Collections.Concurrent;
using Godot;
using Machines.Import.Model;

namespace Machines.Game;

/// <summary>
/// What the drawer of the HD look (<see cref="ClassicPanel"/>'s Drawer part) is drawn with: its painted metal
/// (assets/panel), the signs of its buttons, and pictures of the HD machines and buildings, one for each of the original's
/// bitmaps under the same name (<c>agg1bolt</c>). The pictures lie in red in <c>classic/built/panel-icons/red</c> and are
/// repainted in the race's colours as they are read. They stand in for what <see cref="UnitIcons"/> has no icon of yet.
/// </summary>
public static class PanelArt
{
    private const int Side = 192;

    private static string Folder => Path.Combine(Paths.Classic, "built", "panel-icons", "red");

    private static readonly Lazy<HashSet<string>> Names = new(() => Directory.Exists(Folder)
        ? Directory.EnumerateFiles(Folder, "*.png").Select(f => Path.GetFileNameWithoutExtension(f).ToLowerInvariant()).ToHashSet() : []);

    private static readonly ConcurrentDictionary<(string, Race), Image?> Read = new();
    private static readonly Dictionary<(string, Race), Texture2D?> Icons = [];
    private static readonly Dictionary<(string, int), Texture2D?> Signs = [];
    private static readonly HashSet<Race> Asked = [];

    public static Texture2D Rail => _rail ??= Metal("rail");
    public static Texture2D Frame => _frame ??= Metal("frame");
    public static Texture2D FramePaint => _framePaint ??= Metal("frame_paint");
    private static Texture2D? _rail, _frame, _framePaint;

    // Straight from the file while the editor has not imported it yet: its .import then names no imported texture.
    private static Texture2D Metal(string name)
    {
        var path = $"res://assets/panel/{name}.png";
        var settings = new ConfigFile();
        var imported = settings.Load(path + ".import") != Error.Ok || settings.GetValue("remap", "path", "").AsString() is { Length: > 0 } made && Godot.FileAccess.FileExists(made);
        if (imported && ResourceLoader.Exists(path) && GD.Load<Texture2D>(path) is { } texture)
            return texture;
        var image = Image.LoadFromFile(ProjectSettings.GlobalizePath(path));
        image.GenerateMipmaps();
        return ImageTexture.CreateFromImage(image);
    }

    /// <summary>Has every picture read in the race's colours in the background, so that opening a menu does not wait for them.</summary>
    public static void Warm(Race look)
    {
        if (!Asked.Add(look))
            return;
        UnitIcons.Warm(look);
        var names = Names.Value.ToList();
        Task.Run(() =>
        {
            foreach (var name in names)
                Read.GetOrAdd((name, look), Load);
        });
    }

    /// <summary>
    /// The picture of <paramref name="prefix"/> (<c>agg</c>) at a level with a weapon's <paramref name="suffix"/>; without one of
    /// its own that of the nearest level, with the same weapon if it can be. Null when there is none of the kind.
    /// </summary>
    public static Texture2D? Icon(string prefix, int level, string suffix, Race look)
    {
        var name = $"{prefix}{level}{suffix}";
        // The icon taken of the model itself; the stand-ins here are for what has none yet.
        if (UnitIcons.For(name, look) is { } taken)
            return taken;
        if (!Names.Value.Contains(name))
        {
            var kin = Names.Value.Where(n => n.Length > prefix.Length && n.StartsWith(prefix, StringComparison.Ordinal) && char.IsDigit(n[prefix.Length]))
                .OrderBy(n => n[(prefix.Length + 1)..] == suffix ? 0 : 1).ThenBy(n => Math.Abs(n[prefix.Length] - '0' - level)).ThenBy(n => n, StringComparer.Ordinal).FirstOrDefault();
            if (kin is null)
                return null;
            name = kin;
        }
        if (Icons.TryGetValue((name, look), out var icon))
            return icon;
        return Icons[(name, look)] = Read.GetOrAdd((name, look), Load) is { } image ? ImageTexture.CreateFromImage(image) : null;
    }

    private static Image? Load((string Name, Race Look) key)
    {
        if (Image.LoadFromFile(Path.Combine(Folder, key.Name + ".png")) is not { } image)
            return null;
        image.Convert(Image.Format.Rgba8);
        image.Resize(Side, Side, Image.Interpolation.Lanczos);
        var (from, to) = (LackShader.Defaults[Race.Red], LackShader.Presets[key.Look]);
        if (from != to)
        {
            var data = image.GetData();
            for (var i = 0; i < data.Length; i += 4)
            {
                if (data[i + 3] == 0)
                    continue;
                var c = new Vector3(data[i], data[i + 1], data[i + 2]) / 255f;
                var (high, low) = (Math.Max(c.X, Math.Max(c.Y, c.Z)), Math.Min(c.X, Math.Min(c.Y, c.Z)));
                // Only the warm paint: red up to a hue of about 20 degrees is the first colour, orange and yellow the second.
                if (c.X < high || high < 0.08f)
                    continue;
                var paint = Mathf.SmoothStep(0.35f, 0.6f, (high - low) / high);
                if (paint <= 0)
                    continue;
                var second = Mathf.SmoothStep(0.3f, 0.42f, (c.Y - low) / Math.Max(0.001f, high - low));
                var main = to.Main.Base * (high / from.Main.Base.X);
                var other = to.Second.Base * (high / from.Second.Base.X);
                var mixed = c.Lerp(main.Lerp(other, second), paint).Clamp(Vector3.Zero, Vector3.One);
                (data[i], data[i + 1], data[i + 2]) = ((byte)(mixed.X * 255), (byte)(mixed.Y * 255), (byte)(mixed.Z * 255));
            }
            image = Image.CreateFromData(Side, Side, false, Image.Format.Rgba8, data);
        }
        image.GenerateMipmaps();
        return image;
    }

    /// <summary>A sign in white, drawn for <paramref name="pixels"/> of height; null for a name there is none of.</summary>
    public static Texture2D? Sign(string name, int pixels)
    {
        if (Signs.TryGetValue((name, pixels), out var sign))
            return sign;
        if (Strokes.TryGetValue(name, out var path))
        {
            var image = new Image();
            var svg = $"<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"24\" height=\"24\" viewBox=\"0 0 24 24\"><path d=\"{path}\" fill=\"none\" stroke=\"#fff\" stroke-width=\"1.9\" stroke-linecap=\"round\" stroke-linejoin=\"round\"/></svg>";
            if (image.LoadSvgFromString(svg, pixels / 24f) == Error.Ok)
                sign = ImageTexture.CreateFromImage(image);
        }
        return Signs[(name, pixels)] = sign;
    }

    // Lines on a field of 24 by 24. A command's sign goes by its bitmap's name in gui/commands.
    private static readonly Dictionary<string, string> Strokes = new()
    {
        ["move"] = "M12 3v18M3 12h18M9 6l3-3 3 3M9 18l3 3 3-3M6 9l-3 3 3 3M18 9l3 3-3 3",
        ["stop"] = "M8 3h8l5 5v8l-5 5H8l-5-5V8zM8.5 12h7",
        ["attack"] = "M12 2v5M12 17v5M2 12h5M17 12h5M12 12h.01M12 5a7 7 0 100 14 7 7 0 000-14",
        ["const"] = "M4 20h16M6 20V9l6-5 6 5v11M10 20v-6h4v6",
        ["repair"] = "M14.5 6.5a4 4 0 015-3l-2.500 2.800 1.700 1.700L21.500 5.500a4 4 0 01-5.300 5L8 19a2.100 2.100 0 01-3-3l8.300-8.300",
        ["capture"] = "M6 21V4M6 4h11l-3 4 3 4H6",
        ["deconst"] = "M4 20h16M6 20V11l4-3M18 20v-8M13 3l-2 5 4 1-3 6",
        ["recycle"] = "M8 8l4-6 4 6M18 11l3 6h-7M6 11l-3 6h7M14 14l-3 3 3 3",
        ["patrol"] = "M5 8a8 8 0 0114-1M19 3v4h-4M19 16a8 8 0 01-14 1M5 21v-4h4",
        ["formsqad"] = "M12 3l3 5H9zM6 13l3 5H3zM18 13l3 5h-6z",
        ["stand"] = "M12 3l8 3v6c0 5-4 8-8 9-4-1-8-4-8-9V6zM12 8v8M8 12h8",
        ["defco"] = "M13 2L5 14h6l-1 8 8-12h-6z",
        ["assemble"] = "M12 21s-7-6-7-11a7 7 0 0114 0c0 5-7 11-7 11zM12 8v4M10 10h4",
        ["selfdes"] = "M12 2l2 6 6-2-3 5 5 3-6 1 1 6-5-4-5 4 1-6-6-1 5-3-3-5 6 2z",
        ["machine"] = "M4 16h16v3H4zM6 16v-5h12v5M9 11V7h6v4M15 8h6M7 21h.01M17 21h.01",
        ["building"] = "M3 21h18M5 21V10l5 3v-3l5 3V5h4v16M9 17h2M14 17h2",
        ["menu"] = "M4 6h16M4 12h16M4 18h16",
        ["cam"] = "M3 8l9-5 9 5-9 5zM12 13v8M8 18l4 3 4-3",
        ["eye"] = "M2 12s4-6 10-6 10 6 10 6-4 6-10 6S2 12 2 12zM12 9a3 3 0 100 6 3 3 0 000-6",
        ["ore"] = "M12 3l7 5-2 9-5 4-5-4-2-9zM5 8l7 3 7-3M12 11v10",
        ["hill"] = "M2 19l6-10 4 6 3-4 7 8z",
        ["lab"] = "M9 3h6M10 3v6l-6 10a1.500 1.500 0 001 2h14a1.500 1.500 0 001-2L14 9V3M7 15h10",
        ["shield"] = "M12 3l8 3v6c0 5-4 8-8 9-4-1-8-4-8-9V6z",
        ["left"] = "M15 5l-7 7 7 7",
        ["right"] = "M9 5l7 7-7 7",
        ["up"] = "M5 15l7-7 7 7",
        ["down"] = "M5 9l7 7 7-7",
        ["x"] = "M5 5l14 14M19 5L5 19",
        ["list"] = "M8 6h12M8 12h12M8 18h12M4 6h.01M4 12h.01M4 18h.01",
        ["locate"] = "M10 3a7 7 0 100 14 7 7 0 000-14M15 15l6 6M10 7v6M7 10h6",
        ["dropmine"] = "M12 3v7M8 7l4 4 4-4M4 19h16M7 19a5 5 0 0110 0",
        ["refill"] = "M20 12a8 8 0 11-3-6M20 3v4h-4M9 14a3 3 0 016 0zM8 14h8",
        ["deploy"] = "M3 6h9v9H3zM12 10h8M17 7l4 3-4 3M5 19h5",
        ["transprt"] = "M3 6h11v10H3zM14 10h4l3 3v3h-7M7 19h.01M17 19h.01",
        ["pickup"] = "M4 14v6h16v-6M12 15V3M8 7l4-4 4 4",
        ["scavenge"] = "M5 3v6a3 3 0 006 0M8 12v9M14 21l6-6M14 15l6 6M15 4l5 5M20 4l-5 5",
        ["treach"] = "M4 8h13M13 4l4 4-4 4M20 16H7M11 12l-4 4 4 4",
        ["heal"] = "M9 3h6v6h6v6h-6v6H9v-6H3V9h6z",
        ["give"] = "M3 12h11M10 8l4 4-4 4M17 4h4v16h-4",
        ["nukeattk"] = "M12 2c3 3 4 6 4 10l3 4h-4l-1 3h-4l-1-3H5l3-4c0-4 1-7 4-10M12 9h.01M12 22v-1",
        ["ionattk"] = "M8 3h8M12 3v11M9 6l3 3 3-3M4 20l8-6 8 6M12 18v3",
        ["camo"] = "M3 3l18 18M6 7c-3 2-4 5-4 5s4 6 10 6c2 0 3-.5 4.500-1M10 6.200c6-1 12 5.800 12 5.800s-1 2-3 3.500",
        ["contents"] = "M10 4H4v16h6M9 12h12M17 8l4 4-4 4",
        ["bullet"] = "M9 20V9c0-3 1.500-5 3-6 1.500 1 3 3 3 6v11zM9 16h6",
        ["bolt"] = "M13 2L5 14h6l-1 8 8-12h-6z",
        ["flame"] = "M12 2c1 4 6 6 6 12a6 6 0 01-12 0c0-3 2-4 2-7 2 1 3 2 3 4 1-2 2-5 1-9",
        ["drop"] = "M12 3a9 9 0 100 18 9 9 0 000-18M12 8a4 4 0 100 8 4 4 0 000-8",
        ["rocket"] = "M12 2c3 3 4 6 4 10l3 4h-4l-1 3h-4l-1-3H5l3-4c0-4 1-7 4-10",
        ["pulse"] = "M2 12h5l3-8 4 16 3-8h5",
        ["star"] = "M12 2l3 7 7 1-5 5 1 7-6-4-6 4 1-7-5-5 7-1z",
        ["swirl"] = "M12 12a2 2 0 112 2 5 5 0 11-5-5 8 8 0 018 8M4 12a8 8 0 018-9",
    };
}
