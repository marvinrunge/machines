using System.Collections.Concurrent;
using System.Runtime.InteropServices;
using Godot;
using Machines.Import.Model;

namespace Machines.Game;

/// <summary>
/// The units' icons, kept without colours and coloured as they are drawn (user 2026-12-23: "farblos und dann dynamisch
/// einfärben"; the plan: docs/ICON-PLAN.md). An icon is two pictures of an HD model:
/// <list type="bullet">
/// <item><c>-farbe</c>: how much light each of the race's colours sends back: R main, G second, B metal, A energy</item>
/// <item><c>-fest</c>: RGB what has the same colour in every race (gloss, dirt, tyres, eyes, warning stripes, weapons' light), A the outline</item>
/// </list>
/// And, for units with something that shines, <c>-schein</c>: the soft light round it (user 2026-12-23: "ein bisschen Bloom"),
/// RGB that of the weapons and eyes, A that of the energy, which has the race's colour.
/// Light adds up, so the picture in any colours is the sum of these, each times its colour. Both hold linear light with
/// the outline multiplied in, as square roots of it over <see cref="Range"/> so that eight bits do for the dark.
/// </summary>
public static class UnitIcons
{
    /// <summary>The icons' side in pixels.</summary>
    public const int Size = 256;

    /// <summary>The brightest light the pictures hold.</summary>
    private const float Range = 4;

    /// <summary>The light of the lamps of a race that has no energy colour of its own: the maps' amber.</summary>
    public static readonly Color Amber = new(1, 0.43f, 0.04f);

    /// <summary>An icon as it was taken: linear light of <see cref="Size"/> x <see cref="Size"/> pixels, four numbers each.</summary>
    public sealed record Taken(float[] Shares, float[] Fixed, float[]? Halo)
    {
        public Image SharesImage => ToImage(Shares, 4);
        public Image FixedImage => ToImage(Fixed, 3);
        public Image? HaloImage => Halo is null ? null : ToImage(Halo, 4);

        /// <summary>Writes the icon's pictures to <see cref="Folder"/>.</summary>
        public void Save(string name)
        {
            SharesImage.SavePng(Path.Combine(Folder, name + SharesEnd));
            FixedImage.SavePng(Path.Combine(Folder, name + FixedEnd));
            var halo = Path.Combine(Folder, name + HaloEnd);
            if (HaloImage is { } image)
                image.SavePng(halo);
            else
                File.Delete(halo);
        }

        // The outline is no light and is kept as it is.
        private static Image ToImage(float[] light, int lights)
        {
            var bytes = new byte[light.Length];
            for (var i = 0; i < bytes.Length; i++)
                bytes[i] = (byte)Mathf.RoundToInt(255 * (i % 4 < lights ? Mathf.Sqrt(Mathf.Clamp(light[i] / Range, 0, 1)) : Mathf.Clamp(light[i], 0, 1)));
            return Image.CreateFromData(Size, Size, false, Image.Format.Rgba8, bytes);
        }
    }

    /// <summary>Where the icons lie that <see cref="UnitIconStudio"/> takes, by the names of the original's bitmaps.</summary>
    public static string Folder => Path.Combine(Paths.Classic, "built", "icons");

    private const string SharesEnd = "-farbe.png", FixedEnd = "-fest.png", HaloEnd = "-schein.png";

    private static readonly Lazy<HashSet<string>> Names = new(() => Directory.Exists(Folder)
        ? Directory.EnumerateFiles(Folder, "*" + FixedEnd).Select(f => Path.GetFileName(f)[..^FixedEnd.Length]).ToHashSet() : []);

    private static readonly ConcurrentDictionary<(string, LackShader.Scheme), Image?> Mixed = new();
    private static readonly Dictionary<(string, LackShader.Scheme), Texture2D?> Textures = [];
    private static readonly HashSet<LackShader.Scheme> Asked = [];

    /// <summary>
    /// A unit's icon in a race's colours on a clear ground, by the name of the original's bitmap (<c>agg1bolt</c>); with weapons
    /// it has none for, that of the same machine with others. Null when it was never taken.
    /// </summary>
    public static Texture2D? For(string name, Race race)
    {
        if (!Names.Value.Contains(name))
        {
            var level = name.IndexOfAny([.. "123456789"]);
            if (level < 0 || Names.Value.Where(n => !n.Contains('-') && n.StartsWith(name[..(level + 1)], StringComparison.Ordinal)).Order(StringComparer.Ordinal).FirstOrDefault() is not { } kin)
                return null;
            name = kin;
        }
        var key = (Own(name, race), SchemeOf(name, race));
        if (Textures.TryGetValue(key, out var texture))
            return texture;
        return Textures[key] = Mixed.GetOrAdd(key, Mix) is { } image ? ImageTexture.CreateFromImage(image) : null;
    }

    /// <summary>The pictures a race's icon of a unit is mixed from: a building has some for each race but the red one, whose
    /// walls and plates lie in them as what never changes (<see cref="BuildingColours"/>), and so has a machine with an emblem (<see cref="Emblems"/>).</summary>
    public static string Own(string name, Race race) => File.Exists(Path.Combine(Folder, OfRace(name, race) + FixedEnd)) ? OfRace(name, race) : name;

    /// <summary>The name a weapon's picture goes by, taken alone from a machine that carries it.</summary>
    public static string OfWeapon(string weapon) => $"waffe_{weapon.ToLowerInvariant()}";

    /// <summary>A weapon alone, black for every race; null when it was never taken.</summary>
    public static Texture2D? Weapon(string weapon) => Names.Value.Contains(OfWeapon(weapon)) ? For(OfWeapon(weapon), Race.Red) : null;

    // The weapons' pictures have one set of colours, black metal (user 2026-12-24: "Eine Farbvariante reicht (schwarze)").
    private static readonly LackShader.Scheme Black = new(LackShader.Coat.Of(Color.Color8(58, 60, 63)), LackShader.Coat.Of(Color.Color8(46, 47, 50)), LackShader.Coat.Of(Color.Color8(64, 64, 66)));

    /// <summary>The colours a picture is mixed in: its race's, a weapon's always black.</summary>
    public static LackShader.Scheme SchemeOf(string name, Race race) => name.StartsWith("waffe_", StringComparison.Ordinal) ? Black : LackShader.Presets[race];

    /// <summary>The name a race's own pictures of a unit go by.</summary>
    public static string OfRace(string name, Race race) => race == Race.Red ? name : $"{name}-{race.ToString().ToLowerInvariant()}";

    /// <summary>The icon that stands for an original bitmap (<c>machines/red/agg1bolt.bmp</c>) in the HD look; null for any other bitmap or look.</summary>
    public static Texture2D? Instead(string path, Race race) => GraphicsSettings.Models == ModelLook.Hd
        && (path.StartsWith("machines/", StringComparison.Ordinal) || path.StartsWith("construc/", StringComparison.Ordinal))
            ? For(Path.GetFileNameWithoutExtension(path), race) : null;

    /// <summary>Mixes every icon in a race's colours in the background, so that opening a menu does not wait for them.</summary>
    public static void Warm(Race race)
    {
        var scheme = LackShader.Presets[race];
        if (!Asked.Add(scheme))
            return;
        var names = Names.Value.Where(n => !n.Contains('-')).Select(n => Own(n, race)).ToList();
        Task.Run(() =>
        {
            foreach (var name in names)
                Mixed.GetOrAdd((name, SchemeOf(name, race)), Mix);
        });
    }

    /// <summary>An icon in a race's colours from its pictures on the disk; null when one of them is missing.</summary>
    public static Image? Mix((string Name, LackShader.Scheme Scheme) key)
    {
        if (Image.LoadFromFile(Path.Combine(Folder, key.Name + SharesEnd)) is not { } shareImage || Image.LoadFromFile(Path.Combine(Folder, key.Name + FixedEnd)) is not { } fixedImage)
            return null;
        shareImage.Convert(Image.Format.Rgba8);
        fixedImage.Convert(Image.Format.Rgba8);
        var (shares, still) = (shareImage.GetData(), fixedImage.GetData());
        var haloFile = Path.Combine(Folder, key.Name + HaloEnd);
        var haloImage = File.Exists(haloFile) ? Image.LoadFromFile(haloFile) : null;
        haloImage?.Convert(Image.Format.Rgba8);
        var halo = haloImage?.GetData();
        var energy = key.Scheme.Energy ?? Amber;
        Vector3[] coats = [ToLight(key.Scheme.Main.Base), ToLight(key.Scheme.Second.Base), ToLight(key.Scheme.Metal.Base), ToLight(new Vector3(energy.R, energy.G, energy.B))];
        var decoded = Enumerable.Range(0, 256).Select(b => b / 255f * (b / 255f) * Range).ToArray();
        var mixed = new byte[Size * Size * 4];
        for (var y = 0; y < Size; y++)
            for (var x = 0; x < Size; x++)
            {
                var i = (y * Size + x) * 4;
                var shape = still[i + 3] / 255f;
                // The soft light lies on the unit and on the ground round it, there as opaque as it is bright. No dark line
                // goes round the unit (user 2026-12-23: "diese schwarze Outline wollen wir nicht").
                var shine = halo is null ? Vector3.Zero
                    : new Vector3(decoded[halo[i]], decoded[halo[i + 1]], decoded[halo[i + 2]]) + coats[3] * decoded[halo[i + 3]];
                var around = ToScreen(Soft(shine));
                var all = shape + around[(int)around.MaxAxisIndex()] * (1 - shape);
                if (all <= 0)
                    continue;
                var light = new Vector3(decoded[still[i]], decoded[still[i + 1]], decoded[still[i + 2]]);
                for (var c = 0; c < 4; c++)
                    light += coats[c] * decoded[shares[i + c]];
                var unit = ToScreen(Soft(Exposed(light / Math.Max(shape, 0.02f)) + shine));
                var seen = (unit * shape + around * (1 - shape)) / all;
                for (var c = 0; c < 3; c++)
                    mixed[i + c] = (byte)Mathf.RoundToInt(255 * Mathf.Clamp(seen[c], 0, 1));
                mixed[i + 3] = (byte)Mathf.RoundToInt(255 * Math.Min(all, 1));
            }
        var image = Image.CreateFromData(Size, Size, false, Image.Format.Rgba8, mixed);
        image.GenerateMipmaps();
        return image;
    }

    private static Vector3 ToLight(Vector3 c) => new(ToLight(c.X), ToLight(c.Y), ToLight(c.Z));
    private static float ToLight(float c) => c < 0.04045f ? c / 12.92f : Mathf.Pow((c + 0.055f) / 1.055f, 2.4f);
    private static Vector3 ToScreen(Vector3 c) => new(ToScreen(c.X), ToScreen(c.Y), ToScreen(c.Z));

    // The studio's light is bright and even; in the match the same paint is darker and stands out more (user 2026-12-23:
    // "Icons immer noch überbelichtet").
    private const float Exposure = 0.6f, Contrast = 1.12f;
    private static Vector3 Exposed(Vector3 c) => new(Exposed(c.X), Exposed(c.Y), Exposed(c.Z));
    private static float Exposed(float c) => Exposure * Mathf.Pow(Math.Max(c, 0), Contrast);

    // The brightest runs into white softly, the rest stays as it is.
    private static Vector3 Soft(Vector3 c) => new(Soft(c.X), Soft(c.Y), Soft(c.Z));
    private static float Soft(float c) => c <= 0.6f ? c : 0.6f + 0.4f * ((c - 0.6f) / (c - 0.2f));
    private static float ToScreen(float c) => c < 0.0031308f ? c * 12.92f : 1.055f * Mathf.Pow(c, 1 / 2.4f) - 0.055f;

    /// <summary>
    /// The soft light round what shines: the light of the lamps, cores and fields alone (four numbers a pixel), spread a
    /// little. Kept close and without its faint ends, which lay on the whole unit like a veil (user 2026-12-23: "sehr
    /// verwaschen"); white eyes throw none, lamps little. Null when nothing shines.
    /// </summary>
    public static float[]? Halo(float[] shining)
    {
        const float strength = 0.45f, lamps = 0.35f, most = 1.2f, faint = 0.035f;
        var bright = new float[shining.Length];
        for (var i = 0; i < shining.Length; i += 4)
        {
            var (high, low) = (Math.Max(shining[i], Math.Max(shining[i + 1], shining[i + 2])), Math.Min(shining[i], Math.Min(shining[i + 1], shining[i + 2])));
            var coloured = high <= 0 ? 0 : Mathf.SmoothStep(0.15f, 0.5f, (high - low) / high);
            for (var c = 0; c < 3; c++)
                bright[i + c] = Mathf.Clamp(shining[i + c], 0, most) * coloured;
            bright[i + 3] = Mathf.Clamp(shining[i + 3], 0, most) * lamps;
        }
        var halo = new float[bright.Length];
        foreach (var (wide, part) in new[] { (2.5f, 0.55f), (6f, 0.45f) })
        {
            var spread = Blur(bright, wide);
            for (var i = 0; i < halo.Length; i++)
                halo[i] += spread[i] * part * strength;
        }
        for (var i = 0; i < halo.Length; i += 4)
        {
            // The faint end goes from all colours alike, so that the light keeps its own.
            var high = Math.Max(halo[i], Math.Max(halo[i + 1], halo[i + 2]));
            var left = high <= faint ? 0 : (high - faint) / high;
            for (var c = 0; c < 3; c++)
                halo[i + c] *= left;
            halo[i + 3] = Math.Max(0, halo[i + 3] - faint);
        }
        return halo.Max() < 0.01f ? null : halo;
    }

    private static float[] Blur(float[] picture, float wide)
    {
        var reach = Mathf.CeilToInt(wide * 2.5f);
        var weights = Enumerable.Range(-reach, 2 * reach + 1).Select(d => Mathf.Exp(-d * d / (2 * wide * wide))).ToArray();
        var sum = weights.Sum();
        // Once along the rows, once along the columns.
        foreach (var step in new[] { 1, Size })
        {
            var spread = new float[picture.Length];
            for (var i = 0; i < picture.Length; i++)
            {
                var pixel = i / 4;
                var at = step == 1 ? pixel % Size : pixel / Size;
                for (var d = -reach; d <= reach; d++)
                    if (at + d is >= 0 and < Size)
                        spread[i] += picture[i + d * step * 4] * weights[d + reach] / sum;
            }
            picture = spread;
        }
        return picture;
    }

    /// <summary>A viewport's picture in linear light (it has to draw in HDR), four numbers a pixel, every block of <paramref name="shrink"/> pixels made one.</summary>
    public static float[] Light(SubViewport viewport, int shrink)
    {
        var image = viewport.GetTexture().GetImage();
        image.Convert(Image.Format.Rgbah);
        var (width, height) = (image.GetWidth() / shrink, image.GetHeight() / shrink);
        var halves = MemoryMarshal.Cast<byte, Half>(image.GetData());
        var light = new float[width * height * 4];
        for (var y = 0; y < height * shrink; y++)
            for (var x = 0; x < width * shrink; x++)
                for (var c = 0; c < 4; c++)
                    light[(y / shrink * width + x / shrink) * 4 + c] += (float)halves[(y * width * shrink + x) * 4 + c] / (shrink * shrink);
        return light;
    }
}
