using Godot;

namespace Machines.Game;

/// <summary>The looks the player can choose at once (see <see cref="GraphicsSettings.Look"/>), each setting every part.</summary>
public enum Look
{
    /// <summary>The original as it was: its models, ground, lighting and effects.</summary>
    Classic,
    /// <summary>
    /// The original sharpened: its models with rounded edges and baked occlusion and HD textures, on the painted ground,
    /// with the remake's lighting, sky, effects, weather, trees and rocks.
    /// </summary>
    Overhauled,
    /// <summary>
    /// The remade models (rebuilt by hand, in the original rigs: Grunt 1 and 2, the Locator) and the painted ground, with
    /// the rest of the remake; everything else shows overhauled (the Meshy remakes left out since 2026-12-04).
    /// </summary>
    Hd,
    /// <summary>The parts chosen one by one, as no look has them.</summary>
    Custom,
}

/// <summary>How the ground looks (see <see cref="TerrainBuilder"/>).</summary>
public enum TerrainLook
{
    /// <summary>The original's tiles and pictures.</summary>
    Original,
    /// <summary>The original's tiles, their pictures upscaled (<see cref="HdTextures"/>) with relief and roughness.</summary>
    Sharpened,
    /// <summary>A finer shape, the natural planets painted with the remake's materials (<see cref="TerrainMaterials"/>).</summary>
    Painted,
}

/// <summary>How the machines and buildings look (see <see cref="ClassicAssets"/>).</summary>
public enum ModelLook
{
    /// <summary>The original's models and textures.</summary>
    Original,
    /// <summary>The original's models with rounded edges, baked occlusion, HD textures, bare metal and a little sheen.</summary>
    Overhauled,
    /// <summary>The machines rebuilt by hand (classic/built: Grunt 1 and 2, the Locator), in the original rigs; overhauled everywhere else.</summary>
    Hd,
}

/// <summary>
/// The six parts of the look, each chosen on its own: the ground, the machines and buildings, the lighting and sky
/// (tone mapping, the planet's colour grade, eye adaptation, glow, ambient occlusion, soft shadows, temporal smoothing,
/// the photographed skies, lamps at night), the effects
/// (explosions, machines flying apart, smoke, tracks, scorch marks, lights of fire and plasma), the weather, and the
/// trees and rocks (the remade scenery, grass and stones on the painted ground).
/// </summary>
public sealed record GraphicsParts(TerrainLook Terrain, ModelLook Models, bool Lighting, bool Effects, bool Weather, bool Scenery)
{
    public static readonly GraphicsParts Classic = new(TerrainLook.Original, ModelLook.Original, false, false, false, false);
    // The painted ground since 0.7.4 (the sharpened tiles looked flat), for a look chosen before as well (see Read).
    public static readonly GraphicsParts Overhauled = new(TerrainLook.Painted, ModelLook.Overhauled, true, true, true, true);
    public static readonly GraphicsParts Hd = new(TerrainLook.Painted, ModelLook.Hd, true, true, true, true);

    /// <summary>The parts a look sets; the custom one keeps <paramref name="custom"/>.</summary>
    public static GraphicsParts Of(Look look, GraphicsParts custom) => look switch
    {
        Look.Classic => Classic,
        Look.Overhauled => Overhauled,
        Look.Hd => Hd,
        _ => custom,
    };

    /// <summary>The look these parts make, or the custom one when no look has them all.</summary>
    public Look Look => this == Classic ? Look.Classic : this == Overhauled ? Look.Overhauled : this == Hd ? Look.Hd : Look.Custom;
}

/// <summary>
/// The player's choice of look, kept in <c>user://settings.cfg</c>: a whole look (<see cref="Look"/>) or each part on
/// its own (<see cref="GraphicsParts"/>). MACHINES_LOOK sets it for one run (screenshots, checks), unsaved: a look,
/// then parts to change, such as <c>Overhauled,terrain=painted,lighting=off</c> or <c>Classic,models=hd</c>.
/// </summary>
public static class GraphicsSettings
{
    private const string File = "user://settings.cfg";

    /// <summary>The section that keeps the parts last chosen one by one, so the custom look comes back as it was.</summary>
    private const string CustomSection = "graphics_custom";

    /// <summary>The custom look before any part was chosen: the original's ground under the overhauled models.</summary>
    private static readonly GraphicsParts FirstCustom = GraphicsParts.Overhauled with { Terrain = TerrainLook.Original };

    private static GraphicsParts? _parts;

    /// <summary>Every part as chosen; parts that make no look are kept as the custom one too.</summary>
    public static GraphicsParts Parts
    {
        get => _parts ??= Offered(Asked(System.Environment.GetEnvironmentVariable("MACHINES_LOOK"), Saved()));
        set
        {
            value = Offered(value);
            _parts = value;
            var config = new ConfigFile();
            config.Load(File);
            config.SetValue("graphics", "look", value.Look.ToString());
            Write(config, "graphics", value);
            // What builds from before the parts read: whether anything of the remake is on.
            config.SetValue("graphics", "remake", value != GraphicsParts.Classic);
            if (value.Look == Look.Custom)
                Write(config, CustomSection, value);
            config.Save(File);
            // A soundtrack not chosen follows the look.
            Music.Refresh();
        }
    }

    /// <summary>The look the parts make; setting one sets every part as it has them, the custom one as last chosen.</summary>
    public static Look Look
    {
        get => Parts.Look;
        set => Parts = GraphicsParts.Of(value, Custom);
    }

    /// <summary>The parts last chosen one by one.</summary>
    private static GraphicsParts Custom
    {
        get
        {
            var config = new ConfigFile();
            return config.Load(File) == Error.Ok ? Read(config, CustomSection, FirstCustom) : FirstCustom;
        }
    }

    /// <summary>
    /// Whether the HD models are offered: wherever they are there (<see cref="HdSetThere"/>), in the downloads too since
    /// every machine and building has one (user 2026-12-26: "HD für Standard vorbereiten"). Without them no look, part or
    /// model viewer shows them, and a choice of them kept from before shows the overhauled models.
    /// </summary>
    public static bool HdModels => HdSetThere && (Downloaded & AssetDownload.HdLook) != 0;

    /// <summary>The overhauled models are there: always, but in a download without that look.</summary>
    public static bool OverhauledModels => (Downloaded & AssetDownload.OverhauledLook) != 0;

    private static int? _downloaded;

    /// <summary>The looks whose files the packaged game has downloaded (<see cref="AssetDownload.State.Looks"/>); every one in a checkout.</summary>
    public static int Downloaded => _downloaded ??= AssetDownload.Variant(Paths.Root) is null ? AssetDownload.EveryLook
        : AssetDownload.State.Load(Paths.Root).Looks ?? AssetDownload.EveryLook;

    /// <summary>After a download: what is there is read anew, and a <paramref name="look"/> that came with it is chosen.</summary>
    public static void DownloadChanged(Look? look = null)
    {
        (_downloaded, _parts) = (null, null);
        if (look is { } fresh)
            Look = fresh;
    }

    /// <summary>What a look is called where downloads are chosen (<see cref="AssetDownload.OriginalLook"/> ...).</summary>
    public static int DownloadOf(Look look) => look switch { Look.Classic => AssetDownload.OriginalLook, Look.Overhauled => AssetDownload.OverhauledLook, _ => AssetDownload.HdLook };

    /// <summary>
    /// The HD models' files are there (<c>classic/built</c> or <c>classic/meshy</c>): an asset pack from before 0.9.6 has
    /// none, and without them no look offers them; a machine whose HD model is missing shows the
    /// overhauled one in any case (<see cref="ClassicAssets"/>).
    /// </summary>
    public static bool HdSetThere =>
        Directory.Exists(System.IO.Path.Combine(Paths.Classic, "built", "models")) || Directory.Exists(System.IO.Path.Combine(Paths.Classic, "meshy", "models"));

    /// <summary>The looks the menus offer, in their order.</summary>
    public static Look[] Looks => [.. Enum.GetValues<Look>().Where(look => look switch
    {
        Look.Overhauled => OverhauledModels,
        Look.Hd => HdModels,
        _ => true,
    })];

    /// <summary>The models that can be shown, in their order.</summary>
    public static ModelLook[] ModelLooks => [.. Enum.GetValues<ModelLook>().Where(Shows)];

    private static bool Shows(ModelLook models) => models switch { ModelLook.Overhauled => OverhauledModels, ModelLook.Hd => HdModels, _ => true };

    /// <summary><paramref name="parts"/> as this build can show them (see <see cref="HdModels"/>).</summary>
    private static GraphicsParts Offered(GraphicsParts parts)
    {
        // The sharpened ground is made of pictures only the remake's looks bring.
        if (parts.Terrain == TerrainLook.Sharpened && Downloaded == AssetDownload.OriginalLook)
            parts = parts with { Terrain = TerrainLook.Original };
        if (Shows(parts.Models))
            return parts;
        var other = parts.Models == ModelLook.Hd && OverhauledModels ? ModelLook.Overhauled : HdModels ? ModelLook.Hd : ModelLook.Original;
        return parts.Look == Look.Custom ? parts with { Models = other }
            : other switch { ModelLook.Hd => GraphicsParts.Hd, ModelLook.Overhauled => GraphicsParts.Overhauled, _ => GraphicsParts.Classic };
    }

    /// <summary>
    /// Whether a story chapter is being played: the story is told in the remake's look, never the original's (its decks
    /// and their light are the remake's own). The player's choice stays as saved; <see cref="Shown"/> is what the view takes.
    /// </summary>
    public static bool Story { get; set; }

    /// <summary>
    /// The parts the view shows: the chosen ones, but in a story the classic look shows the overhauled one, and a custom look
    /// at least the overhauled models in the remake's light.
    /// </summary>
    public static GraphicsParts Shown => Story ? ForStory(Parts) : Parts;

    /// <summary>The parts a story shows for <paramref name="parts"/> (see <see cref="Shown"/>).</summary>
    public static GraphicsParts ForStory(GraphicsParts parts) =>
        parts == GraphicsParts.Classic ? GraphicsParts.Overhauled
        : parts with { Models = parts.Models == ModelLook.Original ? ModelLook.Overhauled : parts.Models, Lighting = true };

    public static TerrainLook Terrain => Shown.Terrain;
    public static ModelLook Models => Shown.Models;
    public static bool Lighting => Shown.Lighting;
    public static bool Effects => Shown.Effects;
    public static bool Weather => Shown.Weather;
    public static bool Scenery => Shown.Scenery;

    /// <summary>The glow round bright light: 0 off, 1 low, 2 high (see <see cref="PlanetLook.ApplyBloom"/>).</summary>
    public static readonly string[] BloomLevels = ["Off", "Low", "High"];

    /// <summary>
    /// How much bright light glows (an index into <see cref="BloomLevels"/>). Not chosen yet, it is high with the remake's
    /// lighting on a good computer (<see cref="GoodComputer"/>), low on others, and off with the original's, which never glowed. MACHINES_BLOOM=off|low|high sets it for one run, unsaved.
    /// </summary>
    public static int Bloom
    {
        get => Array.FindIndex(BloomLevels, l => l.Equals(System.Environment.GetEnvironmentVariable("MACHINES_BLOOM"), StringComparison.OrdinalIgnoreCase)) is >= 0 and var asked
            ? asked
            : Math.Clamp((int)SavedValue("bloom", Lighting ? GoodComputer ? 2 : 1 : 0), 0, BloomLevels.Length - 1);
        set => Save("bloom", value);
    }

    /// <summary>
    /// Whether the glow shows the smudges of a dirty lens (on unless turned off; it shows only with <see cref="Bloom"/>
    /// on). MACHINES_LENS_DIRT=on|off sets it for one run, unsaved.
    /// </summary>
    public static bool LensDirt
    {
        get => System.Environment.GetEnvironmentVariable("MACHINES_LENS_DIRT")?.ToLowerInvariant() is { } asked and ("on" or "off" or "1" or "0")
            ? asked is "on" or "1"
            : (bool)SavedValue("lens_dirt", true);
        set => Save("lens_dirt", value);
    }

    private static Variant SavedValue(string key, Variant fallback)
    {
        var config = new ConfigFile();
        return config.Load(File) == Error.Ok ? config.GetValue("graphics", key, fallback) : fallback;
    }

    private static void Save(string key, Variant value)
    {
        var config = new ConfigFile();
        config.Load(File);
        config.SetValue("graphics", key, value);
        config.Save(File);
    }

    private static GraphicsParts Saved()
    {
        var config = new ConfigFile();
        return config.Load(File) == Error.Ok ? Read(config) : GraphicsParts.Hd;
    }

    /// <summary>
    /// The parts kept in settings: each as saved, those not saved as the saved look has them. Settings from before the
    /// parts kept only the look, and those from before the three looks only whether the remake was on. With nothing kept it is
    /// the HD look (user 2026-12-29: "HD sollte immer Default sein jetzt"), or the best one that is there (<see cref="Offered"/>).
    /// </summary>
    public static GraphicsParts Read(ConfigFile config)
    {
        var look = Enum.TryParse<Look>((string)config.GetValue("graphics", "look", ""), out var kept) ? kept
            : (bool)config.GetValue("graphics", "remake", true) ? Look.Hd : Look.Classic;
        var custom = Read(config, CustomSection, FirstCustom);
        // A whole look is kept as that look has its parts now, whatever parts were saved with it: settings from before
        // 0.7.4 kept the Overhauled look's sharpened ground, which would otherwise make it a custom look of its own.
        return look == Look.Custom ? Read(config, "graphics", custom) : GraphicsParts.Of(look, custom);
    }

    /// <summary>The parts kept in <paramref name="section"/>, those not kept as <paramref name="from"/> has them.</summary>
    private static GraphicsParts Read(ConfigFile config, string section, GraphicsParts from)
    {
        T Part<T>(string key, T fallback) where T : struct, Enum =>
            Enum.TryParse<T>((string)config.GetValue(section, key, ""), out var value) ? value : fallback;
        bool On(string key, bool fallback) => (bool)config.GetValue(section, key, fallback);
        return new GraphicsParts(Part("terrain", from.Terrain), Part("models", from.Models),
            On("lighting", from.Lighting), On("effects", from.Effects), On("weather", from.Weather), On("scenery", from.Scenery));
    }

    private static void Write(ConfigFile config, string section, GraphicsParts parts)
    {
        config.SetValue(section, "terrain", parts.Terrain.ToString());
        config.SetValue(section, "models", parts.Models.ToString());
        config.SetValue(section, "lighting", parts.Lighting);
        config.SetValue(section, "effects", parts.Effects);
        config.SetValue(section, "weather", parts.Weather);
        config.SetValue(section, "scenery", parts.Scenery);
    }

    /// <summary>The parts MACHINES_LOOK asks for: its look, or <paramref name="saved"/>, with the parts it names changed.</summary>
    private static GraphicsParts Asked(string? asked, GraphicsParts saved)
    {
        if (string.IsNullOrWhiteSpace(asked))
            return saved;
        var words = asked.Split(',', StringSplitOptions.TrimEntries | StringSplitOptions.RemoveEmptyEntries);
        var parts = words.Length > 0 && Enum.TryParse<Look>(words[0], true, out var look) ? GraphicsParts.Of(look, saved) : saved;
        foreach (var word in words.Where(w => w.Contains('=')))
        {
            var (key, value) = (word[..word.IndexOf('=')].ToLowerInvariant(), word[(word.IndexOf('=') + 1)..]);
            var on = value.ToLowerInvariant() is "on" or "true" or "remake" or "1";
            parts = key switch
            {
                "terrain" when Enum.TryParse<TerrainLook>(value, true, out var terrain) => parts with { Terrain = terrain },
                "models" when Enum.TryParse<ModelLook>(value, true, out var models) => parts with { Models = models },
                "lighting" => parts with { Lighting = on },
                "effects" => parts with { Effects = on },
                "weather" => parts with { Weather = on },
                "scenery" => parts with { Scenery = on },
                _ => parts,
            };
        }
        return parts;
    }

    private static GraphicsQuality? _quality;

    /// <summary>
    /// How much the remake's look may cost (<see cref="GraphicsQuality"/>), kept in the settings; MACHINES_QUALITY sets it
    /// for one run (fastest, low, medium, high or ultra), unsaved. Until chosen it is the one measured for this computer
    /// at the first start (<see cref="QualityProbe"/>), High before that.
    /// </summary>
    public static GraphicsQuality Quality
    {
        get => _quality ??= Enum.TryParse<GraphicsQuality>(System.Environment.GetEnvironmentVariable("MACHINES_QUALITY"), true, out var asked) ? asked
            : new ConfigFile() is var config && config.Load(File) == Error.Ok
              && Enum.TryParse<GraphicsQuality>((string)config.GetValue("graphics", "quality", ""), out var kept) ? kept
            : GraphicsQuality.High;
        set
        {
            _quality = value;
            var config = new ConfigFile();
            config.Load(File);
            config.SetValue("graphics", "quality", value.ToString());
            // Chosen by hand: not measured for again.
            config.SetValue("graphics", "quality_measured_on", "");
            // Each quality brings its own FSR and size; what was chosen for the last one goes.
            foreach (var key in new[] { "fsr", "resolution" })
            {
                if (config.HasSectionKey("graphics", key))
                    config.EraseSectionKey("graphics", key);
            }
            config.Save(File);
            (_upscaling, _resolution) = (null, null);
            PictureChanged?.Invoke();
        }
    }

    /// <summary>
    /// Whether the picture's quality is High or Ultra, as measured or chosen: the glow, the depth of field and the film look not
    /// chosen by the player are then on, as the user plays (2026-12-29: "Meine aktuellen Grafikeinstellungen sollten der Default sein
    /// für gute Rechner").
    /// </summary>
    public static bool GoodComputer => Quality >= GraphicsQuality.High;

    /// <summary>The graphics card the quality was measured on, or empty once the player has chosen one.</summary>
    private static string MeasuredOn => (string)SavedValue("quality_measured_on", "");

    /// <summary>Whether the quality is the one measured for this computer, not one the player chose.</summary>
    public static bool QualityMeasured => MeasuredOn.Length > 0;

    /// <summary>Whether to measure: the player has not chosen a quality, and none was measured with this graphics card.</summary>
    public static bool MeasureDue(string card) =>
        ((string)SavedValue("quality", "")).Length == 0 || QualityMeasured && MeasuredOn != card;

    /// <summary>Keeps the quality measured with this graphics card (see <see cref="QualityProbe"/>).</summary>
    public static void Measured(GraphicsQuality quality, string card)
    {
        Quality = quality;
        Save("quality_measured_on", card.Length > 0 ? card : "unknown");
    }

    /// <summary>The picture's size or how it is brought up to the window's changed: a match under way takes it at once (PlanetLook.Smooth).</summary>
    public static event Action? PictureChanged;

    private static Upscaling? _upscaling;
    private static float? _resolution;

    /// <summary>The share of the window's size the 3D picture is drawn at, at the least and at the most.</summary>
    public const float LowestResolution = 0.5f, HighestResolution = 1;

    /// <summary>
    /// Whether and how the 3D picture is drawn smaller and brought up to the window's size (the user's wish of
    /// 2026-12-10, "fsr sollte einstellbar sein"): as chosen, else as the <see cref="Quality"/> has it, whose next choice
    /// takes this one away. MACHINES_FSR sets it for one run (off, fsr1 or fsr2), unsaved.
    /// </summary>
    public static Upscaling Upscaling
    {
        get => _upscaling ??= Enum.TryParse<Upscaling>(System.Environment.GetEnvironmentVariable("MACHINES_FSR"), true, out var asked) ? asked
            : Enum.TryParse<Upscaling>(Kept("fsr").AsString(), true, out var kept) ? kept
            : QualityTiers.RenderScale < 1 ? Upscaling.Fsr1 : Upscaling.Off;
        set
        {
            _upscaling = value;
            Keep("fsr", value.ToString());
        }
    }

    /// <summary>The share of the window's size the 3D picture is drawn at with FSR: as chosen, else as the quality has it; full size without FSR.</summary>
    public static float Resolution
    {
        get => Upscaling == Upscaling.Off ? 1
            : _resolution ??= Kept("resolution") is { VariantType: Variant.Type.Float or Variant.Type.Int } kept ? Math.Clamp(kept.AsSingle(), LowestResolution, HighestResolution)
            : QualityTiers.RenderScale;
        set
        {
            _resolution = Math.Clamp(value, LowestResolution, HighestResolution);
            Keep("resolution", _resolution.Value);
        }
    }

    private static Variant Kept(string key) =>
        new ConfigFile() is var config && config.Load(File) == Error.Ok ? config.GetValue("graphics", key, "") : "";

    private static void Keep(string key, Variant value)
    {
        var config = new ConfigFile();
        config.Load(File);
        config.SetValue("graphics", key, value);
        config.Save(File);
        PictureChanged?.Invoke();
    }

    /// <summary>How the look is called in the menus.</summary>
    public static string Name(Look look) => look switch
    {
        Look.Classic => "Classic",
        Look.Overhauled => "Overhauled classic",
        Look.Hd => "HD",
        _ => "Custom",
    };
}
