using System.Text.Json;
using Godot;
using Machines.Import.Model;

namespace Machines.Game;

/// <summary>
/// Meshes and textures for units and buildings. Uses the models exported from the player's own copy of the
/// game (<c>classic/models</c>, see tools/classic-export) and loads textures straight from that copy; falls
/// back to simple race-coloured shapes when they are missing.
/// </summary>
public sealed partial class ClassicAssets
{
    private readonly string? _modelFolder;
    private readonly string? _planetFolder;
    private readonly string _ownPlanetFolder;
    private readonly string? _gameFolder;
    private readonly Dictionary<string, Lazy<Mesh?>> _meshes = [];
    private readonly Dictionary<string, Lazy<Material>> _materials = [];
    private readonly Dictionary<string, Lazy<Rig?>> _rigs = [];
    private readonly ModelLook? _models;

    /// <summary>The Wired heroes' models put together so far, by what they wear (see <see cref="HeroRig"/>).</summary>
    public Dictionary<string, Rig?> HeroRigs { get; } = [];

    /// <summary>What seating a hero's weapons has read of a rig, and of a chassis' rig its solid (see <see cref="HeroSeat"/>).</summary>
    public Dictionary<Rig, RigShape[]> HeroShapes { get; } = [];
    public Dictionary<Rig, HeroSolid> HeroSolids { get; } = [];

    /// <summary>Where the hangar's traces end on each hero, kept with its rig.</summary>
    public Dictionary<Rig, HullSpot[]> HeroSpots { get; } = [];

    /// <summary>The meshes made for heroes, by what they were made from: a weapon turned over, a body with its shoulder (see <see cref="HeroRig"/>).</summary>
    public Dictionary<Mesh, Mesh> HeroMeshes { get; } = [];

    /// <param name="look">The models' look for these assets alone, whatever the player chose (the model viewer
    /// shows each); null follows the chosen look.</param>
    public ClassicAssets(string repositoryFolder, ModelLook? look = null)
    {
        _models = look;
        var models = Path.Combine(repositoryFolder, "classic", "models");
        _modelFolder = Directory.Exists(models) ? models : null;
        var planets = Path.Combine(repositoryFolder, "classic", "planets");
        _planetFolder = Directory.Exists(planets) ? planets : null;
        _ownPlanetFolder = Path.Combine(repositoryFolder, "data", "planets");
        // The copy imported from (a relative path starts at the game's own folder, so a game packed with its copy can
        // move whole), or with the asset pack the original's files it opened.
        _gameFolder = ClassicImport.CopyIn(repositoryFolder);
    }

    public bool HasClassicModels => _modelFolder is not null;

    /// <summary>The player's own copy of the game, when imported; sounds and textures load from it.</summary>
    public string? GameFolder => _gameFolder;

    public static Color RaceColour(Race race) => race switch
    {
        Race.Red => new Color(0.85f, 0.18f, 0.15f),
        Race.Blue => new Color(0.2f, 0.4f, 0.95f),
        Race.Green => new Color(0.2f, 0.75f, 0.25f),
        _ => new Color(0.95f, 0.85f, 0.2f),
    };

    /// <summary>The planet's original overview image (<c>map.BMP</c>), if the game copy is present.</summary>
    public Texture2D? PlanetMap(string planet)
    {
        // An own planet may bring its picture (the arena): the original has none of it.
        if (OwnPlanet(planet) is { } own && Path.Combine(own, "map.png") is var picture && File.Exists(picture) && Image.LoadFromFile(picture) is { } image)
        {
            image.GenerateMipmaps();
            return ImageTexture.CreateFromImage(image);
        }
        if (_gameFolder is null)
            return null;
        var path = CaseFiles.Resolve(Path.Combine(_gameFolder, "models", "planet", planet, "map.BMP"));
        return File.Exists(path) ? LoadBmp(path) : null;
    }

    /// <summary>A menu description (<c>TEXT</c> in sceninfo.dat): the campaign text of <see cref="ScenarioTexts"/>, without markup.</summary>
    public string? MenuText(string? textFile) =>
        ScenarioTexts(textFile) is { } texts && Machines.Import.Text.ScenarioText.Plain(texts.CampaignText) is { Length: > 0 } text ? text : null;

    /// <summary>All the texts of a campaign entry (<c>TEXT</c> in sceninfo.dat) from the game copy's <c>pdata</c> folder.</summary>
    public Machines.Import.Text.ScenarioText? ScenarioTexts(string? textFile)
    {
        if (_gameFolder is null || textFile is null)
            return null;
        var path = CaseFiles.Resolve(Path.Combine(_gameFolder, "pdata", Path.ChangeExtension(textFile, "bin")));
        try
        {
            return File.Exists(path) ? Machines.Import.Text.ScenarioTextParser.Load(path) : null;
        }
        catch (InvalidDataException)
        {
            return null;
        }
    }

    /// <summary>
    /// The mesh for a model id such as <c>AGGRESSOR_1_GRUNT_R_BOLTER</c>; ids without an exact export fall back to
    /// another combo of the same type and level, then to a shape of the given size.
    /// </summary>
    public Mesh MeshFor(string id, Race race, Vector3 fallbackSize)
    {
        var key = $"{race}/{id}";
        return Cached(_meshes, key, () =>
        {
            var start = HitchLog.Start;
            var mesh = LoadClassic(id, race) ?? Shape(fallbackSize, race);
            HitchLog.Loaded($"model {key}", start);
            return mesh;
        })!;
    }

    /// <summary>
    /// The value <paramref name="cache"/> keeps for <paramref name="key"/>, made by <paramref name="make"/> the first
    /// time it is asked for. The warm-up (<see cref="Warmup"/>) loads on several threads at once: a value two of them
    /// ask for is made once, and the second waits for it.
    /// </summary>
    private static T Cached<T>(Dictionary<string, Lazy<T>> cache, string key, Func<T> make)
    {
        Lazy<T>? value;
        lock (cache)
            if (!cache.TryGetValue(key, out value))
                cache[key] = value = new Lazy<T>(make);
        return value.Value;
    }

    /// <summary>
    /// A weapon effect from the original (a projectile, an impact splat, the land mine, the wreck: <c>classic/models/fx</c>),
    /// or null. With the overhauled or HD models the solid ones are the remakes (<c>classic/remake/fx</c>, made by
    /// tools/blender/fx_models.py) where they have been made. A remake brings the original's glows (a missile's exhaust
    /// flare) only while the remake's effects are off: those draw their own.
    /// </summary>
    public IReadOnlyList<RigLight> EffectLights(string name)
    {
        if (_effectLights.TryGetValue(name, out var known))
            return known;
        var path = _modelFolder is null ? null : Path.Combine(_modelFolder, "fx", name + ".json");
        List<RigLight> lights = [];
        if (path is not null && File.Exists(path))
        {
            using var effect = JsonDocument.Parse(File.ReadAllBytes(path));
            if (effect.RootElement.TryGetProperty("lights", out var list))
                lights.AddRange(list.EnumerateArray().Select(RigLight.Read));
        }
        return _effectLights[name] = lights;
    }

    private readonly Dictionary<string, IReadOnlyList<RigLight>> _effectLights = [];

    public Mesh? EffectMesh(string name)
    {
        var remade = _modelFolder is null || !Upgraded ? null : Path.Combine(_modelFolder, "..", "remake", "fx", name + ".json");
        if (remade is not null && !File.Exists(remade))
            remade = null;
        var key = $"fx/{name}|{remade is not null}|{GraphicsSettings.Effects}";
        return Cached(_meshes, key, () =>
        {
            var start = HitchLog.Start;
            var path = _modelFolder is null ? null : Path.Combine(_modelFolder, "fx", name + ".json");
            var mesh = remade is not null ? MeshFromJson(remade) : path is not null && File.Exists(path) ? MeshFromJson(path) : null;
            if (remade is not null && !GraphicsSettings.Effects && mesh is ArrayMesh made && path is not null && File.Exists(path))
            {
                using var original = JsonDocument.Parse(File.ReadAllBytes(path));
                if (original.RootElement.TryGetProperty("sprites", out var glows))
                    AddSprites(made, glows, null);
            }
            if (mesh is ArrayMesh moving && path is not null && File.Exists(path))
                AddMotions(moving, path);
            if (mesh is not null)
                HitchLog.Loaded($"effect {name}", start);
            return mesh;
        });
    }

    /// <summary>Gives the surfaces of an effect whose textures the original animated materials of their own that say how, for <see cref="TextureMotion"/>.</summary>
    private void AddMotions(ArrayMesh mesh, string path)
    {
        using var document = JsonDocument.Parse(File.ReadAllBytes(path));
        if (!document.RootElement.TryGetProperty("motions", out var motions))
            return;
        foreach (var motion in motions.EnumerateArray())
            for (var s = 0; s < mesh.GetSurfaceCount(); s++)
            {
                var name = Path.GetFileName(motion.GetProperty("texture").GetString() ?? "").ToLowerInvariant();
                if (mesh.SurfaceGetMaterial(s) is not StandardMaterial3D shared || !shared.HasMeta("texture") || shared.GetMeta("texture").AsString() != name)
                    continue;
                var own = (StandardMaterial3D)shared.Duplicate();
                if (motion.TryGetProperty("scroll", out var scroll))
                    own.SetMeta("scroll", new Vector2(scroll[0].GetSingle(), scroll[1].GetSingle()));
                if (motion.TryGetProperty("frames", out var frames))
                {
                    // An untyped array: this runs on the warm-up's loading threads, and a typed one of objects
                    // (Array<Texture2D>) writes Godot's table of type names, which has no lock; two at once broke it
                    // for the rest of the run (every new C# node then failed).
                    own.SetMeta("frames", new Godot.Collections.Array(frames.EnumerateArray().Select(f => Texture(f.GetString() ?? "")).OfType<Texture2D>().Select(t => (Variant)t)));
                    own.SetMeta("repeats", motion.GetProperty("repeats").GetInt32());
                }
                mesh.SurfaceSetMaterial(s, own);
            }
    }

    /// <summary>
    /// An effect from the original whose parts move as it plays (<c>classic/models/fx/&lt;name&gt;.json</c> with a
    /// <c>rig</c>: the pieces a building breaks into), or null.
    /// </summary>
    public Rig? EffectRig(string name)
    {
        return Cached(_rigs, $"fx/{name}", () =>
        {
            var start = HitchLog.Start;
            Rig? rig = null;
            var path = _modelFolder is null ? null : Path.Combine(_modelFolder, "fx", name + ".json");
            if (path is not null && File.Exists(path))
            {
                using var document = JsonDocument.Parse(File.ReadAllBytes(path));
                if (document.RootElement.TryGetProperty("rig", out var element))
                    rig = Rig.Read(element, node => MeshFromParts(node));
            }
            if (rig is not null)
                HitchLog.Loaded($"effect {name}", start);
            return rig;
        });
    }

    private Mesh? LoadClassic(string id, Race race) => ModelPath(id, race) is { } path ? MeshFromJson(path, race) : null;

    private string? ModelPath(string id, Race race)
    {
        if (_modelFolder is null)
            return null;
        var colour = race.ToString().ToLowerInvariant();
        // A model that was only ever built (L-7's spider, GEO_LOCATOR_2_SPIDER_WIRED) has no export of its own to stand
        // in for: without this, FindModel took the original's Geo Locator 2, a tank, by its type and level.
        var own = Path.Combine(_modelFolder, "..", "built", "models", colour, id + ".json");
        // The machines only the HD look has keep their stand-ins in the others (HeroDonors.StandIns); the spider is itself in all.
        if ((id == "GEO_LOCATOR_2_SPIDER_WIRED" || !HeroDonors.StandIns.ContainsKey(id)) && Wired(colour, id) is null && !File.Exists(Path.Combine(_modelFolder, colour, id + ".json")) && File.Exists(own))
            return own;
        if ((Wired(colour, id) ?? FindModel(Path.Combine(_modelFolder, colour), id)) is not { } path)
            return OnlyHd(colour, id) ?? (HeroDonors.StandIns.TryGetValue(id, out var standIn) ? ModelPath(standIn, race) : null);
        // The classic export of a turret with other weapons stands in for a loadout only the HD look has.
        if (Path.GetFileNameWithoutExtension(path) != id && OnlyHd(colour, id) is { } hd)
            return hd;
        // The HD look shows the machines rebuilt by hand where they have been (classic/built: Grunt 1 and 2 with the bolter
        // and the electric charge, the Locator; renders/hd-plan/probe/tools/export_game.py, tools/tripo-hd), and the
        // overhauled ones everywhere else (user 2026-12-04: "alle HD-Modelle erstmal auf das Overhaul-Modell setzen, außer
        // die, wo ich in naher Vergangenheit Anpassungen gemacht habe"). A story shows the built ones in every look (the
        // prologue's Grunts; user 2026-11-29). The story's old Grunts are Wired's own models (classic/wired).
        var built = Path.Combine(_modelFolder, "..", "built", "models", colour, Path.GetFileName(path));
        if (Models == ModelLook.Hd || MeshySet || StoryBuilt)
        {
            // For comparing (MACHINES_HD_TRIAL=<folder>): a model of the same file name in there comes first, for every race.
            if (HdTrial is not null && Path.Combine(HdTrial, Path.GetFileName(path)) is var trial && File.Exists(trial))
                return trial;
            if (File.Exists(built))
                return built;
            // Painted by LackShader a machine needs one file, the red one: the race's colours come from the shader.
            var red = Path.Combine(_modelFolder, "..", "built", "models", "red", Path.GetFileName(path));
            if (race != Race.Red && File.Exists(red) && Mixed(red))
                return red;
        }
        // The Meshy remakes fitted into the original rigs (tools/blender/meshy_rig.py) only where asked for.
        var meshy = Path.Combine(_modelFolder, "..", "meshy", "models", colour, Path.GetFileName(path));
        if (MeshySet && File.Exists(meshy))
            return meshy;
        // The remake look uses the upgraded model (rounded edges, baked occlusion; tools/blender/upgrade_classic.py)
        // where it has been made.
        var upgraded = Path.Combine(_modelFolder, "..", "remake", "models", colour, Path.GetFileName(path));
        return Upgraded && File.Exists(upgraded) ? upgraded : path;
    }

    /// <summary>A machine there is no classic model of, which only the HD look can show (Wired's with automatic mounts); null in the others, where another stands in (<see cref="HeroDonors.StandIns"/>).</summary>
    private string? OnlyHd(string colour, string id) => Models != ModelLook.Hd && !StoryBuilt ? null : new[]
    {
        HdTrial is null ? null : Path.Combine(HdTrial, id + ".json"),
        Path.Combine(_modelFolder!, "..", "built", "models", colour, id + ".json"),
        Path.Combine(_modelFolder!, "..", "built", "models", "red", id + ".json") is var red && File.Exists(red) && Mixed(red) ? red : null,
    }.FirstOrDefault(File.Exists);

    private static readonly string? HdTrial = System.Environment.GetEnvironmentVariable("MACHINES_HD_TRIAL") is { Length: > 0 } folder ? folder : null;

    // Whether a built model names the maps LackShader mixes its paint from, by file; read once.
    private static readonly System.Collections.Concurrent.ConcurrentDictionary<string, bool> MixedModels = new();

    private static bool Mixed(string path) => MixedModels.GetOrAdd(path, p => File.ReadAllText(p).Contains("\"lack\":", StringComparison.Ordinal));

    /// <summary>The file a machine or building is built from in these assets' look (see <see cref="ModelPath"/>), or null.</summary>
    public string? ModelFile(string id, Race race) => ModelPath(id, race);

    private ModelLook Models => _models ?? GraphicsSettings.Models;

    /// <summary>
    /// The Meshy remakes (classic/meshy) in place of the overhauled models: for these assets alone (<see cref="MeshyRemakes"/>,
    /// the story's pod) or with MACHINES_MODEL_SET=meshy, to compare. Since 2026-12-04 no look shows them by itself.
    /// </summary>
    private bool MeshySet => Models != ModelLook.Original
        && (MeshyRemakes || System.Environment.GetEnvironmentVariable("MACHINES_MODEL_SET") == "meshy");

    /// <summary>Whether these assets show the Meshy remakes where they have been made (see <see cref="MeshySet"/>).</summary>
    public bool MeshyRemakes { get; init; }

    /// <summary>
    /// Whether the machines rebuilt in Blender or from Tripo (classic/built) show whatever look is chosen: in a story, as
    /// the player sees it (assets made for one look, the model viewer's or the setup page's, keep it). They are shown even
    /// where the HD look is not offered (<see cref="GraphicsSettings.HdModels"/>).
    /// </summary>
    private bool StoryBuilt => StoryHd && _models is null && GraphicsSettings.Story;

    /// <summary>MACHINES_STORY_HD=0 leaves the story's HD machines out (<see cref="StoryBuilt"/>), to compare.</summary>
    private static bool StoryHd => System.Environment.GetEnvironmentVariable("MACHINES_STORY_HD") != "0";

    /// <summary>
    /// The overhauled and HD models show the upgraded models and their bare metal; MACHINES_MODEL_UPGRADE=0 shows the
    /// classic ones in them, to compare.
    /// </summary>
    private bool Upgraded => Models != ModelLook.Original && System.Environment.GetEnvironmentVariable("MACHINES_MODEL_UPGRADE") != "0";

    /// <summary>
    /// Whether a texture shows sharpened (<see cref="HdTextures"/>): the planet's pictures (its ground, scenery and sky,
    /// all under models/planet) as the ground is chosen, the machines', buildings' and effects' as the models are.
    /// </summary>
    // The labs' screens, 32 pixels of green blocks, came out of the enlargement as a green blur.
    private bool Sharp(string relative) =>
        relative.Replace('\\', '/').StartsWith("models/planet/", StringComparison.OrdinalIgnoreCase)
            ? GraphicsSettings.Terrain != TerrainLook.Original
            : Models != ModelLook.Original && (!relative.EndsWith("/scrn1.bmp", StringComparison.OrdinalIgnoreCase) || HdTextures.Redrawn(relative));

    /// <summary>The ids of every machine and building exported in a race's colour (for <see cref="Warmup"/>).</summary>
    public IEnumerable<string> ModelIds(Race race) =>
        _modelFolder is not null && Path.Combine(_modelFolder, race.ToString().ToLowerInvariant()) is var folder && Directory.Exists(folder)
            ? Directory.GetFiles(folder, "*.json").Select(Path.GetFileNameWithoutExtension).OfType<string>()
            : [];

    /// <summary>The names of every effect of the original (<c>classic/models/fx</c>, e.g. <c>mis1</c>, <c>demolish/generic</c>; for <see cref="Warmup"/>).</summary>
    public IEnumerable<string> EffectNames() =>
        _modelFolder is not null && Path.Combine(_modelFolder, "fx") is var folder && Directory.Exists(folder)
            ? Directory.GetFiles(folder, "*.json", SearchOption.AllDirectories)
                .Select(f => Path.ChangeExtension(Path.GetRelativePath(folder, f), null).Replace('\\', '/'))
            : [];

    /// <summary>
    /// A machine of Wired's own (classic/wired/models/&lt;colour&gt;, listed in classic/wired/models.txt), put together
    /// from the original's parts and textures by tools/wired-models; never part of the original. Only by its exact id.
    /// </summary>
    private string? Wired(string colour, string id)
    {
        var path = Path.Combine(_modelFolder!, "..", "wired", "models", colour, id + ".json");
        return File.Exists(path) ? path : null;
    }

    /// <summary>
    /// A machine of Wired's own (<c>TYPE_LEVEL_SUBTYPE_COMBO</c>) carrying weapons its one model does not show: put together
    /// from that model and the weapons' as a hero is (<see cref="HeroRig"/>). Null for anything else, its model included.
    /// </summary>
    private Rig? WiredRig(string id, Race race)
    {
        var words = id.Split('_');
        if (words.Length < 4 || !int.TryParse(words[1], out var level) || HeroDonors.WiredChassis(words[0], words[2], level) is not { } chassis
            || HeroDonors.Chassis.GetValueOrDefault(chassis) == id)
            return null;
        var weapons = new string?[3];
        foreach (var (mounting, weapon) in Machines.Sim.Combat.WeaponCombos.Split(string.Join('_', words[3..])))
            weapons[(int)mounting] = weapon;
        return HeroRig.Compose(this, race, chassis, weapons);
    }

    private static string? FindModel(string folder, string id)
    {
        var path = Path.Combine(folder, id + ".json");
        if (File.Exists(path))
            return path;
        // e.g. a turret placed with another combo: use an export of the same type and level, best one with the same kind of
        // weapon. 1o2's reinforcements are Knights 3 with LR_PLASMA_CANNON2_X2, which only Knights 4 were exported with:
        // they carry the PLASMA_CANNON1, not the heavy bolters that came first in the folder (user 2026-12-30).
        var prefix = string.Join('_', id.Split('_').Take(3));
        if (!Directory.Exists(folder))
            return null;
        var kin = Directory.GetFiles(folder, prefix + "*.json");
        return kin.FirstOrDefault(f => Unnumbered(Path.GetFileNameWithoutExtension(f)) == Unnumbered(id)) ?? kin.FirstOrDefault();

        static string Unnumbered(string name) => string.Concat(name.Where(c => !char.IsAsciiDigit(c)));
    }

    /// <summary>
    /// The planet's original terrain tiles (<c>classic/planets/&lt;planet&gt;/terrain.json</c>, see
    /// tools/classic-export), or null when they have not been exported. One of the remake's own planets with heights
    /// of its own has its ground built from them (<see cref="OwnTerrain"/>).
    /// </summary>
    public Mesh? PlanetTerrain(string planet)
    {
        var path = _planetFolder is null ? null : Path.Combine(_planetFolder, planet, "terrain.json");
        return path is not null && File.Exists(path) ? MeshFromJson(path) : OwnTerrain(planet);
    }

    /// <summary>Whether the planet has ground of tiles, the original's or an own planet's (<see cref="PlanetTerrain"/>).</summary>
    public bool HasPlanetTiles(string planet) => (_planetFolder is not null && File.Exists(Path.Combine(_planetFolder, planet, "terrain.json")))
        || (OwnPlanet(planet) is { } own && File.Exists(Path.Combine(own, "heights.bin")) && OwnGrounds.ContainsKey(SkyPlanet(planet)));

    /// <summary>
    /// A satellite's picture in the planet's sky (<c>classic/planets/&lt;planet&gt;/sky/&lt;name&gt;.json</c>): its
    /// texture and its half size, a square seen from the original's 80 km orbit radius. Null when not exported.
    /// </summary>
    public SkySprite? PlanetSky(string planet, string satellite)
    {
        var path = _planetFolder is null ? null : Path.Combine(_planetFolder, SkyPlanet(planet), "sky", satellite + ".json");
        if (path is null || !File.Exists(path))
            return null;
        using var document = JsonDocument.Parse(File.ReadAllBytes(path));
        if (document.RootElement.GetProperty("parts").EnumerateArray().FirstOrDefault() is not { ValueKind: JsonValueKind.Object } part
            || LoadTexture(part.GetProperty("texture").GetString() ?? "").Texture is not { } texture)
            return null;
        var extent = part.GetProperty("positions").EnumerateArray().Select(e => Mathf.Abs(e.GetSingle())).DefaultIfEmpty(0).Max();
        return new SkySprite(texture, extent);
    }

    public sealed record SkySprite(Texture2D Texture, float HalfSize);

    /// <summary>
    /// The planet's sky dome (<c>classic/planets/&lt;planet&gt;/sky/sky.json</c>): its mesh, its texture and its
    /// radius, or null when the planet has none exported.
    /// </summary>
    public (Mesh Mesh, Texture2D Texture, float Radius)? PlanetSkyDome(string planet)
    {
        var path = _planetFolder is null ? null : Path.Combine(_planetFolder, SkyPlanet(planet), "sky", "sky.json");
        if (path is null || !File.Exists(path))
            return null;
        // The day-and-night planets' sky is a box, and its untextured lid and floor were drawn with it: fitted to the
        // camera, the floor lay a hundred metres or so below it and hid all the ground beneath. Only the pictured
        // sides are the sky.
        var root = System.Text.Json.Nodes.JsonNode.Parse(File.ReadAllBytes(path))!;
        var parts = root["parts"]!.AsArray();
        foreach (var bare in parts.Where(p => p?["texture"]?.GetValue<string>() is not { Length: > 0 }).ToList())
            parts.Remove(bare);
        using var document = JsonDocument.Parse(root.ToJsonString());
        if (document.RootElement.GetProperty("parts").EnumerateArray().FirstOrDefault() is not { ValueKind: JsonValueKind.Object } part
            || LoadTexture(part.GetProperty("texture").GetString() ?? "").Texture is not { } texture
            || MeshFromParts(document.RootElement) is not { } mesh)
            return null;
        var radius = part.GetProperty("positions").EnumerateArray().Select(e => Mathf.Abs(e.GetSingle())).DefaultIfEmpty(1).Max();
        return (mesh, texture, radius);
    }

    /// <summary>The planet's skyline (EnvSkyline), a ring of hills round the camera before the sky, and how far out it lies; null where it has none.</summary>
    public (Mesh Mesh, float Radius)? PlanetSkyline(string planet)
    {
        var path = _planetFolder is null ? null : Path.Combine(_planetFolder, SkyPlanet(planet), "sky", "skyline.json");
        if (path is null || !File.Exists(path))
            return null;
        using var document = JsonDocument.Parse(File.ReadAllBytes(path));
        if (MeshFromParts(document.RootElement) is not { } mesh)
            return null;
        var radius = document.RootElement.GetProperty("parts").EnumerateArray().SelectMany(p => p.GetProperty("positions").EnumerateArray())
            .Select(e => Mathf.Abs(e.GetSingle())).DefaultIfEmpty(1).Max();
        return (mesh, radius);
    }

    /// <summary>
    /// A scenery or destructible object's model, from the artefact models a scenario names (<c>MODELS
    /// models/planet/1o2/1o2.arf</c>, exported to <c>classic/planets/1o2/artefacts/&lt;name&gt;.json</c>), or null.
    /// </summary>
    public Mesh? ArtefactMesh(string modelsFile, string name)
    {
        var folder = Path.GetFileNameWithoutExtension(modelsFile.Replace('\\', '/'));
        return Cached(_meshes, $"artefact/{folder}/{name}".ToLowerInvariant(),
            () => (RemadeObject(folder, name) ?? ArtefactPath(folder, name)
                ?? (NatureOf.GetValueOrDefault(name) is { } home ? ArtefactPath(home, name) : null)) is { } path ? MeshFromJson(path) : null);
    }

    /// <summary>What grows and stands on the arena's other planets beside the hills' own rock, and the planet whose objects hold it.</summary>
    private static readonly Dictionary<string, string> NatureOf = new(StringComparer.OrdinalIgnoreCase)
    {
        ["baob"] = "m_desert", ["rok4"] = "m_moon", ["spike"] = "m_moon", ["spike2"] = "m_moon",
    };

    /// <summary>
    /// A map's object built anew for the HD look (user 2026-12-26: the stations' machinery, the temple, the asteroids ...):
    /// <c>classic/built/objects/&lt;name&gt;.json</c>, or <c>&lt;planet&gt;-&lt;name&gt;.json</c> where planets have different objects of one
    /// name (door, light, walla). It stands exactly where the original's does. Null in the other looks and where there is none.
    /// </summary>
    private string? RemadeObject(string planet, string name)
    {
        if (Models != ModelLook.Hd || _planetFolder is null)
            return null;
        var folder = ObjectTrial ?? Path.Combine(_planetFolder, "..", "built", "objects");
        return new[] { $"{planet}-{name}", name }.Select(n => Path.Combine(folder, n.ToLowerInvariant() + ".json")).FirstOrDefault(File.Exists);
    }

    // For trying them out (MACHINES_OBJECT_TRIAL=<folder>): objects from there only.
    private static readonly string? ObjectTrial = System.Environment.GetEnvironmentVariable("MACHINES_OBJECT_TRIAL") is { Length: > 0 } objects ? objects : null;

    private string? ArtefactPath(string folder, string name)
    {
        var planets = _planetFolder is null ? null : new DirectoryInfo(_planetFolder);
        // The planet folders keep the game's spelling (CommSat), the scenarios do not always.
        var planet = planets?.EnumerateDirectories().FirstOrDefault(d => d.Name.Equals(folder, StringComparison.OrdinalIgnoreCase));
        var path = planet is null ? null : Path.Combine(planet.FullName, "artefacts", name + ".json");
        return path is not null && File.Exists(path) ? path : null;
    }

    /// <summary>The plate painted on the ground under a machine or building as its shadow (see <see cref="IsPaintedShadow"/>), or null.</summary>
    public Mesh? PaintedShadow(string id, Race race)
    {
        if (ModelPath(id, race) is not { } path)
            return null;
        // The machines rebuilt by hand have no plate of their own: the original's under them, where there is one.
        return Plate(path) ?? (_modelFolder is not null && FindModel(Path.Combine(_modelFolder, race.ToString().ToLowerInvariant()), id) is { } original
            && original != path ? Plate(original) : null);
    }

    /// <summary>As <see cref="PaintedShadow"/> under an artefact.</summary>
    public Mesh? ArtefactShadow(string modelsFile, string name) =>
        ArtefactPath(Path.GetFileNameWithoutExtension(modelsFile.Replace('\\', '/')), name) is { } path ? Plate(path) : null;

    private Mesh? Plate(string path) => Cached(_plates, path, () => MakePlate(path));

    private static Mesh? MakePlate(string path)
    {
        var start = HitchLog.Start;
        using var document = JsonDocument.Parse(File.ReadAllBytes(path));
        var vertices = new List<Vector3>();
        var indices = new List<int>();
        foreach (var part in document.RootElement.GetProperty("parts").EnumerateArray())
        {
            var positions = part.GetProperty("positions").EnumerateArray().Select(e => e.GetSingle()).ToArray();
            var diffuse = part.GetProperty("diffuse").EnumerateArray().Select(e => e.GetSingle()).ToArray();
            if (positions.Length == 0 || !IsPaintedShadow(part, diffuse, positions))
                continue;
            var first = vertices.Count;
            for (var i = 0; i < positions.Length; i += 3)
                vertices.Add(new Vector3(positions[i], positions[i + 2] + GroundPlateLift, positions[i + 1]));
            indices.AddRange(part.GetProperty("indices").EnumerateArray().Select(e => first + e.GetInt32()));
        }
        ArrayMesh? mesh = null;
        if (vertices.Count > 0)
        {
            var arrays = new Godot.Collections.Array();
            arrays.Resize((int)Mesh.ArrayType.Max);
            arrays[(int)Mesh.ArrayType.Vertex] = vertices.ToArray();
            arrays[(int)Mesh.ArrayType.Index] = indices.ToArray();
            mesh = new ArrayMesh();
            mesh.AddSurfaceHeld(Mesh.PrimitiveType.Triangles, arrays);
        }
        HitchLog.Loaded($"shadow {Path.GetFileNameWithoutExtension(path)}", start);
        return mesh;
    }

    private readonly Dictionary<string, Lazy<Mesh?>> _plates = [];

    /// <summary>
    /// The terrain heights the original engine reported for the planet (<c>heights.bin</c>), if exported; one of the
    /// remake's own planets may bring its own.
    /// </summary>
    public byte[]? PlanetHeights(string planet)
    {
        var path = _planetFolder is null ? null : Path.Combine(_planetFolder, planet, "heights.bin");
        if (path is null || !File.Exists(path))
            path = OwnPlanet(planet) is { } own ? Path.Combine(own, "heights.bin") : null;
        return path is not null && File.Exists(path) ? File.ReadAllBytes(path) : null;
    }

    private Mesh? MeshFromJson(string path, Race? race = null)
    {
        using var document = JsonDocument.Parse(File.ReadAllBytes(path));
        return MeshFromParts(document.RootElement, race);
    }

    /// <summary>
    /// A machine's parts as the original animates them (the <c>rig</c> of its export), or null for buildings,
    /// older exports and the shape fallback.
    /// </summary>
    public Rig? RigFor(string id, Race race)
    {
        if (WiredRig(id, race) is { } composed)
            return composed;
        var key = $"{race}/{id}";
        return Cached(_rigs, key, () =>
        {
            var start = HitchLog.Start;
            Rig? rig = null;
            if (ModelPath(id, race) is { } path)
            {
                using var document = JsonDocument.Parse(File.ReadAllBytes(path));
                if (document.RootElement.TryGetProperty("rig", out var element))
                {
                    // The faceplate's eyes glow by their own plate's emission (the eye box texture), not by the original's
                    // flare sprites on top: those showed as a light sprite stuck on the machine's cameras.
                    var faceplate = element.TryGetProperty("faceplate", out var f) ? f.GetInt32() : -1;
                    var node = 0;
                    rig = Rig.Read(element, part => MeshFromParts(part, race, glowSprites: node++ != faceplate));
                    NudgeFaceplate(id, rig);
                    if (Models == ModelLook.Hd || StoryBuilt)
                        Emblems.Mark(Path.GetFileNameWithoutExtension(path), rig);
                }
            }
            HitchLog.Loaded($"rig {key}", start);
            return rig;
        });
    }

    /// <summary>
    /// Where a model's eye box (the faceplate node) sits further out than its export put it, in the node's parent's axes
    /// (x forward, y up). Old Iron (tools/wired-models' oldiron): its body grew and its front slopes back, so the box sank
    /// into the chassis up to half its height once the eyes glowed by the box itself (play test 2026-11-24); 0.2 forward and
    /// 0.1 up leaves its lower edge just proud of the slope.
    /// </summary>
    private static readonly Dictionary<string, Vector3> FaceplateNudges = new(StringComparer.Ordinal)
    {
        [HeavyGruntRig.ModelId] = new(0.2f, 0.1f, 0),
    };

    private static void NudgeFaceplate(string id, Rig rig)
    {
        if (!FaceplateNudges.TryGetValue(id, out var by) || rig.Faceplate < 0 || rig.Faceplate >= rig.Nodes.Length)
            return;
        var node = rig.Nodes[rig.Faceplate];
        rig.Nodes[rig.Faceplate] = node with { Rest = node.Rest with { Origin = node.Rest.Origin + by } };
    }

    /// <summary>
    /// A race's version of a texture (MachPhysRaceChangerBody::texturesVec): textures named in
    /// <c>data/logos.dat</c> come in four variants numbered 1 to 4 for Red, Blue, Green and Yellow, e.g.
    /// <c>pod1_b.bmp</c> and <c>pod2_b.bmp</c>. The exporter writes the Red ones; the swap happens here.
    /// </summary>
    private string RaceTexture(string texture, Race race)
    {
        var file = Path.GetFileName(texture).ToLowerInvariant();
        if (!RaceTextures.Value.TryGetValue(file, out var variant) || _gameFolder is null)
            return texture;
        var swapped = Path.Combine(Path.GetDirectoryName(texture) ?? "", $"{variant.Root}{(int)race + 1}{variant.Extension}").Replace('\\', '/');
        return File.Exists(CaseFiles.Resolve(Path.Combine(_gameFolder, swapped))) ? swapped : texture;
    }

    /// <summary>Every race's version of a race-coloured texture (see <see cref="RaceTexture"/>); none for others.</summary>
    public static IEnumerable<string> RaceVariants(string texture)
    {
        if (!RaceTextures.Value.TryGetValue(Path.GetFileName(texture).ToLowerInvariant(), out var variant))
            yield break;
        for (var race = 1; race <= 4; race++)
            yield return Path.Combine(Path.GetDirectoryName(texture) ?? "", $"{variant.Root}{race}{variant.Extension}").Replace('\\', '/');
    }

    /// <summary>The race-coloured textures of <c>logos.dat</c>, by their Red (first) name.</summary>
    private static readonly Lazy<Dictionary<string, (string Root, string Extension)>> RaceTextures = new(() =>
    {
        var map = new Dictionary<string, (string, string)>();
        var path = Path.Combine(Paths.OriginalData, "logos.dat");
        if (!File.Exists(path))
            return map;
        foreach (var raw in File.ReadLines(path))
        {
            var name = raw.Split("//")[0].Trim().ToLowerInvariant();
            // As the original reads the list: the root drops the "1" before the extension.
            var extension = name.EndsWith("_b.bmp", StringComparison.Ordinal) ? "_b.bmp"
                : name.EndsWith("_bt.bmp", StringComparison.Ordinal) ? "_bt.bmp"
                : name.EndsWith(".bmp", StringComparison.Ordinal) ? ".bmp" : null;
            if (extension is null || name.Length <= extension.Length + 1)
                continue;
            map[name] = (name[..^(extension.Length + 1)], extension);
        }
        return map;
    });

    /// <summary>
    /// The original's turn-to-face polygons (RenTTFRectangle): each a rectangle around a centre that always faces
    /// the camera — the glowing eyes and lamps of machines, flares, leaves. Every corner sits at the centre and
    /// carries its offset across the screen in UV2; the sprite shader spreads it out in view space, as the
    /// original's compose2DGeometry did. Glowing sprites add their light; the others are lit and see-through
    /// where their texture is magenta. A sprite's <c>depthOffset</c> moves it that many metres away from the camera
    /// (negative: nearer) for the depth test alone, as RenTTFPolygon::render did, so a big glow is not cut by the
    /// model it sits in.
    /// </summary>
    private void AddSprites(ArrayMesh mesh, JsonElement sprites, Race? race, bool glowSprites = true)
    {
        // Corners in the original's order (a triangle fan): right-down, right-up, left-up, left-down.
        Vector2[] corners = [new(1, -1), new(1, 1), new(-1, 1), new(-1, -1)];
        static float DepthOffset(JsonElement sprite) => sprite.TryGetProperty("depthOffset", out var offset) ? offset.GetSingle() : 0;
        foreach (var group in sprites.EnumerateArray().GroupBy(s => s.GetProperty("texture").GetString() + "|"
                     + s.GetProperty("diffuse").GetRawText() + "|" + s.GetProperty("emissive").GetRawText() + "|" + DepthOffset(s)))
        {
            if (!glowSprites && group.First().GetProperty("emissive").EnumerateArray().Any(e => e.GetSingle() > 0.03f))
                continue;
            var vertices = new List<Vector3>();
            var uvs = new List<Vector2>();
            var offsets = new List<Vector2>();
            var indices = new List<int>();
            foreach (var sprite in group)
            {
                var c = sprite.GetProperty("centre").EnumerateArray().Select(e => e.GetSingle()).ToArray();
                var half = new Vector2(sprite.GetProperty("width").GetSingle(), sprite.GetProperty("height").GetSingle()) / 2;
                var spriteUvs = sprite.GetProperty("uvs").EnumerateArray().Select(e => e.GetSingle()).ToArray();
                var first = vertices.Count;
                for (var i = 0; i < 4; i++)
                {
                    vertices.Add(new Vector3(c[0], c[2], c[1]));
                    uvs.Add(spriteUvs.Length >= 8 ? new Vector2(spriteUvs[i * 2], spriteUvs[i * 2 + 1]) : (corners[i] * new Vector2(1, -1) + Vector2.One) / 2);
                    offsets.Add(corners[i] * half);
                }
                indices.AddRange([first, first + 1, first + 2, first, first + 2, first + 3]);
            }
            var arrays = new Godot.Collections.Array();
            arrays.Resize((int)Mesh.ArrayType.Max);
            arrays[(int)Mesh.ArrayType.Vertex] = vertices.ToArray();
            arrays[(int)Mesh.ArrayType.TexUV] = uvs.ToArray();
            arrays[(int)Mesh.ArrayType.TexUV2] = offsets.ToArray();
            arrays[(int)Mesh.ArrayType.Index] = indices.ToArray();
            mesh.AddSurfaceHeld(Mesh.PrimitiveType.Triangles, arrays);

            var sample = group.First();
            var diffuse = sample.GetProperty("diffuse").EnumerateArray().Select(e => e.GetSingle()).ToArray();
            var emissive = sample.GetProperty("emissive").EnumerateArray().Select(e => e.GetSingle()).ToArray();
            var glowing = emissive.Max() > 0.03f;
            var material = new ShaderMaterial { Shader = glowing ? GlowSpriteShader.Value : LitSpriteShader.Value };
            var texture = sample.GetProperty("texture").GetString() ?? "";
            if (race is { } r)
                texture = RaceTexture(texture, r);
            if (LoadTexture(texture).Texture is { } image)
                material.SetShaderParameter("sprite", image);
            // A glowing sprite's material may be see-through (the rings of light along the Ballista's missile are a fifth
            // there, a smelter's flare a half): it adds that much less light.
            var share = glowing && diffuse.Length > 3 && diffuse[3] > 0.02f ? diffuse[3] : 1;
            material.SetShaderParameter("colour", glowing ? new Vector3(emissive[0], emissive[1], emissive[2]) * share : new Vector3(diffuse[0], diffuse[1], diffuse[2]));
            material.SetShaderParameter("depth_offset", DepthOffset(sample));
            mesh.SurfaceSetMaterial(mesh.GetSurfaceCount() - 1, material);
        }
    }

    /// <summary>
    /// Spin-to-face polygons (RenSpinTFPolygon: gun barrels, pipes): each vertex sits on its polygon's axis base,
    /// carries the axis as its normal and its corner (along, across the axis) in UV2; the shader turns the shape
    /// about the axis to face the camera, as the original did every frame.
    /// </summary>
    private void AddSpinners(ArrayMesh mesh, JsonElement spinners, Race? race)
    {
        foreach (var group in spinners.EnumerateArray().GroupBy(s => s.GetProperty("texture").GetString() + "|"
                     + s.GetProperty("diffuse").GetRawText() + "|" + s.GetProperty("emissive").GetRawText()))
        {
            var vertices = new List<Vector3>();
            var normals = new List<Vector3>();
            var uvs = new List<Vector2>();
            var corners = new List<Vector2>();
            var indices = new List<int>();
            foreach (var spinner in group)
            {
                var b = spinner.GetProperty("base").EnumerateArray().Select(e => e.GetSingle()).ToArray();
                var a = spinner.GetProperty("axis").EnumerateArray().Select(e => e.GetSingle()).ToArray();
                var c = spinner.GetProperty("corners").EnumerateArray().Select(e => e.GetSingle()).ToArray();
                var t = spinner.GetProperty("uvs").EnumerateArray().Select(e => e.GetSingle()).ToArray();
                var first = vertices.Count;
                var n = c.Length / 2;
                for (var i = 0; i < n; i++)
                {
                    // Original z up; the swap to Godot's y up mirrors, which flips the across direction too.
                    vertices.Add(new Vector3(b[0], b[2], b[1]));
                    normals.Add(new Vector3(a[0], a[2], a[1]));
                    corners.Add(new Vector2(c[i * 2], -c[i * 2 + 1]));
                    uvs.Add(t.Length >= n * 2 ? new Vector2(t[i * 2], t[i * 2 + 1]) : Vector2.Zero);
                }
                for (var i = 1; i + 1 < n; i++)
                    indices.AddRange([first, first + i, first + i + 1]);
            }
            if (indices.Count == 0)
                continue;
            var arrays = new Godot.Collections.Array();
            arrays.Resize((int)Mesh.ArrayType.Max);
            arrays[(int)Mesh.ArrayType.Vertex] = vertices.ToArray();
            arrays[(int)Mesh.ArrayType.Normal] = normals.ToArray();
            arrays[(int)Mesh.ArrayType.TexUV] = uvs.ToArray();
            arrays[(int)Mesh.ArrayType.TexUV2] = corners.ToArray();
            arrays[(int)Mesh.ArrayType.Index] = indices.ToArray();
            mesh.AddSurfaceHeld(Mesh.PrimitiveType.Triangles, arrays);

            var sample = group.First();
            var diffuse = sample.GetProperty("diffuse").EnumerateArray().Select(e => e.GetSingle()).ToArray();
            var emissive = sample.GetProperty("emissive").EnumerateArray().Select(e => e.GetSingle()).ToArray();
            var material = new ShaderMaterial { Shader = SpinnerShader.Value };
            var texture = sample.GetProperty("texture").GetString() ?? "";
            if (race is { } r)
                texture = RaceTexture(texture, r);
            if (LoadTexture(texture).Texture is { } image)
                material.SetShaderParameter("sprite", image);
            material.SetShaderParameter("colour", new Vector3(diffuse[0], diffuse[1], diffuse[2]));
            material.SetShaderParameter("glow", new Vector3(emissive[0], emissive[1], emissive[2]));
            mesh.SurfaceSetMaterial(mesh.GetSurfaceCount() - 1, material);
        }
    }

    /// <summary>A spin-to-face polygon: lit, see-through where its texture is, turned about its axis to the camera.</summary>
    private static readonly Lazy<Shader> SpinnerShader = new(() => new Shader
    {
        Code = """
            shader_type spatial;
            render_mode cull_disabled;
            uniform sampler2D sprite : source_color, filter_linear_mipmap;
            uniform vec3 colour = vec3(1.0);
            uniform vec3 glow = vec3(0.0);
            void vertex() {
                // In view space: along the axis, and across it square to the line of sight (RenSpinTFPolygon::spinPlan).
                vec3 base = (MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
                vec3 along = (MODELVIEW_MATRIX * vec4(NORMAL, 0.0)).xyz;
                float scale = length(along);
                along = normalize(along);
                // Seen straight along the axis, any direction square to it does (as the original picked one).
                vec3 across = cross(-base, along);
                if (length(across) <= 1e-5)
                    across = abs(along.z) < 0.9 ? cross(along, vec3(0.0, 0.0, 1.0)) : cross(along, vec3(0.0, 1.0, 0.0));
                across = normalize(across);
                vec3 position = base + (along * UV2.x + across * UV2.y) * scale;
                POSITION = PROJECTION_MATRIX * vec4(position, 1.0);
                NORMAL = normalize(cross(along, across));
            }
            void fragment() {
                vec4 c = texture(sprite, UV);
                ALBEDO = c.rgb * colour;
                EMISSION = c.rgb * glow;
                ALPHA = c.a;
                ALPHA_SCISSOR_THRESHOLD = 0.5;
            }
            """,
    });

    private const string SpriteVertex = """
        uniform float depth_offset = 0.0;
        void vertex() {
            // Every corner starts at the sprite's centre and moves by its offset across the screen.
            vec4 centre = MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
            centre.xy += UV2;
            POSITION = PROJECTION_MATRIX * centre;
            // Its depth is taken that much farther along the line of sight (the camera looks down -z), its place on the
            // screen kept; brought nearer, never closer than half way to the camera.
            vec4 tested = PROJECTION_MATRIX * vec4(centre.xy, min(centre.z - depth_offset, centre.z * 0.5), 1.0);
            POSITION.z = tested.z / tested.w * POSITION.w;
            NORMAL = normalize((inverse(MODELVIEW_MATRIX) * vec4(0.0, 0.0, 1.0, 0.0)).xyz);
        }
        """;

    /// <summary>A sprite that gives light: added on top, its black background vanishing.</summary>
    /// <summary>Whether a material is a glowing sprite's (a machine's eye glow, a flare), drawn by <see cref="GlowSpriteShader"/>.</summary>
    public static bool IsGlowSprite(Material material) => material is ShaderMaterial { Shader: var shader } && GlowSpriteShader.IsValueCreated && shader == GlowSpriteShader.Value;

    /// <summary>
    /// A ring of light on a sprite's square, for the remake's rings about the Ballista's missile (after the painted
    /// target the user liked, 2026-12-14): a thin white-hot line with a glow of its colour fading out to both sides and
    /// a faint sheen within, shimmering. Laid over what is behind it with its own light on top, so that its colour
    /// holds against bright ground, where light merely added to desert sand turns white.
    /// </summary>
    public static readonly Lazy<Shader> PaintedSpriteShader = new(() => new Shader
    {
        Code = $$"""
            shader_type spatial;
            render_mode unshaded, blend_premul_alpha, cull_disabled, depth_draw_never;
            uniform sampler2D sprite : source_color, filter_linear_mipmap;
            uniform vec3 colour = vec3(1.0);
            {{SpriteVertex}}
            void fragment() {
                vec2 p = UV * 2.0 - 1.0;
                float r = length(p);
                float d = (r - 0.66) / 0.34;
                float shimmer = 0.85 + 0.15 * sin(TIME * 23.0 + atan(p.y, p.x) * 3.0);
                float line = exp(-d * d * 160.0);
                float glow = exp(-d * d * 7.0) * smoothstep(1.0, 0.75, r);
                float sheen = smoothstep(0.66, 0.0, r) * 0.08;
                vec3 hot = mix(colour, vec3(1.0), 0.8);
                ALBEDO = (hot * line * 3.0 + colour * (glow * 1.6 + sheen)) * shimmer;
                ALPHA = clamp(line + glow * 0.55 + sheen, 0.0, 1.0);
            }
            """,
    });

    private static readonly Lazy<Shader> GlowSpriteShader = new(() => new Shader
    {
        Code = $$"""
            shader_type spatial;
            render_mode unshaded, blend_add, cull_disabled, depth_draw_never;
            uniform sampler2D sprite : source_color, filter_linear_mipmap;
            uniform vec3 colour = vec3(1.0);
            {{SpriteVertex}}
            void fragment() {
                vec4 c = texture(sprite, UV);
                ALBEDO = c.rgb * c.a * colour * 2.0;
            }
            """,
    });

    /// <summary>A lit sprite (leaves and the like), see-through where its texture is magenta.</summary>
    private static readonly Lazy<Shader> LitSpriteShader = new(() => new Shader
    {
        Code = $$"""
            shader_type spatial;
            render_mode cull_disabled;
            uniform sampler2D sprite : source_color, filter_linear_mipmap;
            uniform vec3 colour = vec3(1.0);
            {{SpriteVertex}}
            void fragment() {
                vec4 c = texture(sprite, UV);
                ALBEDO = c.rgb * colour;
                ALPHA = c.a;
                ALPHA_SCISSOR_THRESHOLD = 0.5;
            }
            """,
    });

    /// <summary>How far a model's plates on the ground are lifted above it, metres.</summary>
    private const float GroundPlateLift = 0.12f;

    /// <summary>
    /// A model's mesh from its export: the triangles of its <c>parts</c> and the <c>sprites</c> and <c>spinners</c> that
    /// face the camera. Parts are drawn from both sides, except the triangles that lie back to back on another (see
    /// <see cref="BackToBack"/>): those show their front alone, as the original showed them.
    /// </summary>
    private Mesh? MeshFromParts(JsonElement model, Race? race = null, bool glowSprites = true)
    {
        var mesh = new ArrayMesh();
        var parts = model.GetProperty("parts").EnumerateArray().ToArray();
        var allPositions = parts.Select(p => p.GetProperty("positions").EnumerateArray().Select(e => e.GetSingle()).ToArray()).ToArray();
        var backed = BackToBack(allPositions);
        for (var p = 0; p < parts.Length; p++)
        {
            var part = parts[p];
            var positions = allPositions[p];
            var uvs = part.GetProperty("uvs").EnumerateArray().Select(e => e.GetSingle()).ToArray();
            var count = positions.Length / 3;
            if (count == 0)
                continue;
            var diffuse = part.GetProperty("diffuse").EnumerateArray().Select(e => e.GetSingle()).ToArray();
            if (IsPaintedShadow(part, diffuse, positions))
                continue;

            // Original axes are z-up; Godot is y-up: (x, y, z) -> (x, z, y). The swap mirrors the model,
            // so each triangle's winding is reversed to keep its front face outward.
            // Flat plates lying on the ground (the pads before a building's doors) sit a little above it, or the
            // ground would show through them where the two meet.
            var lift = race is not null && Enumerable.Range(0, count).All(i => Mathf.Abs(positions[i * 3 + 2]) < 0.02f) ? GroundPlateLift : 0;
            var vertices = new Vector3[count];
            var texCoords = new Vector2[count];
            for (var i = 0; i < count; i++)
            {
                vertices[i] = new Vector3(positions[i * 3], positions[i * 3 + 2] + lift, positions[i * 3 + 1]);
                texCoords[i] = new Vector2(uvs[i * 2], uvs[i * 2 + 1]);
            }
            var indices = new int[count];
            for (var t = 0; t + 2 < count; t += 3)
                (indices[t], indices[t + 1], indices[t + 2]) = (t, t + 2, t + 1);

            // The original's own vertex normals, as it lit them. Older exports have none (nor has a vertex
            // the original stored none for); those triangles take the normal of their front face.
            var normals = new Vector3[count];
            if (part.TryGetProperty("normals", out var stored) && stored.GetArrayLength() == positions.Length)
            {
                var n = stored.EnumerateArray().Select(e => e.GetSingle()).ToArray();
                for (var i = 0; i < count; i++)
                    normals[i] = new Vector3(n[i * 3], n[i * 3 + 2], n[i * 3 + 1]).Normalized();
            }
            for (var t = 0; t + 2 < count; t += 3)
            {
                // Godot's front faces wind clockwise. A two-sided material lights a triangle's back with its
                // normal turned round, so a triangle wound against its normals (some original tiles are)
                // would face away from the light: it is wound the other way.
                var front = (vertices[t + 1] - vertices[t]).Cross(vertices[t + 2] - vertices[t]);
                var sum = normals[t] + normals[t + 1] + normals[t + 2];
                if (sum.LengthSquared() < 0.01f)
                    normals[t] = normals[t + 1] = normals[t + 2] = front.Normalized();
                else if (front.Dot(sum) < 0)
                    (indices[t + 1], indices[t + 2]) = (t + 1, t + 2);
            }

            var arrays = new Godot.Collections.Array();
            arrays.Resize((int)Mesh.ArrayType.Max);
            arrays[(int)Mesh.ArrayType.Vertex] = vertices;
            arrays[(int)Mesh.ArrayType.Normal] = normals;
            arrays[(int)Mesh.ArrayType.TexUV] = texCoords;
            arrays[(int)Mesh.ArrayType.Index] = indices;

            // Vertices with a material of their own (terrain tiles shade their corners that way, see
            // RenIIlluminator::applyVertexMaterials) bring their colour; it tints the texture instead of the part's.
            var vertexColours = part.TryGetProperty("colours", out var colourList) && colourList.GetArrayLength() == positions.Length;
            if (vertexColours)
            {
                var c = colourList.EnumerateArray().Select(e => e.GetSingle()).ToArray();
                arrays[(int)Mesh.ArrayType.Color] = Enumerable.Range(0, count).Select(i => new Color(c[i * 3], c[i * 3 + 1], c[i * 3 + 2])).ToArray();
                diffuse = [1, 1, 1, diffuse.Length > 3 ? diffuse[3] : 1];
            }
            // Upgraded models bring the occlusion baked into their vertices (1 is open); it darkens the colour.
            var occluded = part.TryGetProperty("ao", out var occlusion) && occlusion.GetArrayLength() == count && !vertexColours;
            if (occluded)
                arrays[(int)Mesh.ArrayType.Color] = occlusion.EnumerateArray().Select(e => e.GetSingle()).Select(a => new Color(a, a, a)).ToArray();
            // Meshy parts bring their own maps (colour, normal, occlusion-roughness-metal), relative to classic/.
            JsonElement? maps = part.TryGetProperty("maps", out var mapList) ? mapList : null;
            // The HD textures' normal maps need tangents along the texture's axes, as the Meshy ones do.
            var tangents = (Sharp(part.GetProperty("texture").GetString() ?? "") && HdTextures.Made) || maps is not null;

            var emissive = part.TryGetProperty("emissive", out var glow) ? glow.EnumerateArray().Select(e => e.GetSingle()).ToArray() : [0f, 0f, 0f];
            // Upgraded parts may say how rough they are (the tyres' rubber).
            float? roughness = part.TryGetProperty("roughness", out var given) ? given.GetSingle() : null;
            // The HD Vortex and Bee Bomber carry a little of what they fire: a part may be drawn by an effect's shader.
            Material? effect = part.TryGetProperty("fx", out var fx) ? fx.GetString() switch
            {
                "hole" => FxShaders.Hole.Value,
                "shell" => FxShaders.Shell.Value,
                "plasma" => FxShaders.PlasmaBall.Value,
                _ => null,
            } : null;
            var material = effect ?? (maps is { } meshyMaps
                ? MeshyMaterial(meshyMaps, part.TryGetProperty("emissionEnergy", out var energy) ? energy.GetSingle() : 1, occluded, race, part.TryGetProperty("ownGlow", out var own) && own.GetBoolean())
                : MaterialFor(part.GetProperty("texture").GetString() ?? "", diffuse, race, emissive, vertexColours, occluded, roughness));

            // The triangles drawn from both sides first, then those lying back to back on another, from the front alone.
            foreach (var culled in new[] { false, true })
            {
                var chosen = Enumerable.Range(0, count / 3).Where(t => backed[p][t] == culled).SelectMany(t => indices[(t * 3)..(t * 3 + 3)]).ToArray();
                if (chosen.Length == 0)
                    continue;
                var surface = arrays.Duplicate();
                surface[(int)Mesh.ArrayType.Index] = chosen;
                if (tangents)
                {
                    var tool = new SurfaceTool();
                    tool.CreateFromArrays(surface);
                    tool.GenerateTangents();
                    surface = tool.CommitToArrays();
                }
                mesh.AddSurfaceHeld(Mesh.PrimitiveType.Triangles, surface);
                mesh.SurfaceSetMaterial(mesh.GetSurfaceCount() - 1, culled ? FrontOnly(material) : material);
            }
        }
        if (model.TryGetProperty("sprites", out var sprites))
            AddSprites(mesh, sprites, race, glowSprites);
        if (model.TryGetProperty("spinners", out var spinners))
            AddSpinners(mesh, spinners, race);
        return mesh.GetSurfaceCount() > 0 ? mesh : null;
    }

    /// <summary>
    /// Which triangles of a model's parts (their <c>positions</c>, three corners each) lie back to back on another:
    /// in the same plane, facing the other way, overlapping. The original modelled two-faced things so: a gun's muzzle
    /// and the round end of its barrel seen from behind, a wheel's face and its dark inside, the two sides of a plate.
    /// It culled back faces, so each face showed from its own side alone; drawn from both sides, the two lie at the
    /// same depth and take turns over the pixels as the view moves, which flickers.
    /// </summary>
    private static bool[][] BackToBack(float[][] parts)
    {
        var backed = parts.Select(p => new bool[p.Length / 9]).ToArray();
        // Triangles by their plane: the normal made to point along its largest axis, and the distance from the origin
        // along it, in cells; a triangle's twin lies in the same cell or one beside it.
        const float NormalCell = 64, DistanceCell = 200;
        var planes = new Dictionary<(int, int, int, int), List<(int Part, int Triangle, Vector3 A, Vector3 B, Vector3 C, Vector3 Normal)>>();
        for (var p = 0; p < parts.Length; p++)
            for (var t = 0; t < backed[p].Length; t++)
            {
                var o = t * 9;
                var a = new Vector3(parts[p][o], parts[p][o + 1], parts[p][o + 2]);
                var b = new Vector3(parts[p][o + 3], parts[p][o + 4], parts[p][o + 5]);
                var c = new Vector3(parts[p][o + 6], parts[p][o + 7], parts[p][o + 8]);
                var normal = (b - a).Cross(c - a);
                if (normal.LengthSquared() < 1e-12f)
                    continue;
                normal = normal.Normalized();
                var axis = normal.Abs().MaxAxisIndex();
                var line = normal[(int)axis] < 0 ? -normal : normal;
                var cell = (X: (int)Mathf.Round(line.X * NormalCell), Y: (int)Mathf.Round(line.Y * NormalCell), Z: (int)Mathf.Round(line.Z * NormalCell), D: (int)Mathf.Round(line.Dot(a) * DistanceCell));
                for (var dx = -1; dx <= 1; dx++)
                    for (var dy = -1; dy <= 1; dy++)
                        for (var dz = -1; dz <= 1; dz++)
                            for (var dd = -1; dd <= 1; dd++)
                            {
                                if (!planes.TryGetValue((cell.X + dx, cell.Y + dy, cell.Z + dz, cell.D + dd), out var near))
                                    continue;
                                foreach (var other in near)
                                    if (normal.Dot(other.Normal) < -0.9995f && Mathf.Abs(normal.Dot((other.A + other.B + other.C) / 3 - a)) < 1e-3f
                                        && Overlapping(normal, [a, b, c], [other.A, other.B, other.C]))
                                        backed[p][t] = backed[other.Part][other.Triangle] = true;
                            }
                var key = (cell.X, cell.Y, cell.Z, cell.D);
                if (!planes.TryGetValue(key, out var list))
                    planes[key] = list = [];
                list.Add((p, t, a, b, c, normal));
            }
        return backed;
    }

    /// <summary>Whether two triangles in the plane square to <paramref name="normal"/> cover some of the same ground (more than touching).</summary>
    private static bool Overlapping(Vector3 normal, Vector3[] first, Vector3[] second)
    {
        var u = normal.Cross(Mathf.Abs(normal.X) < 0.9f ? Vector3.Right : Vector3.Up).Normalized();
        var v = normal.Cross(u);
        var a = first.Select(p => new Vector2(p.Dot(u), p.Dot(v))).ToArray();
        var b = second.Select(p => new Vector2(p.Dot(u), p.Dot(v))).ToArray();
        // Separated along an edge's perpendicular of either: apart.
        foreach (var triangle in new[] { a, b })
            for (var i = 0; i < 3; i++)
            {
                var edge = triangle[(i + 1) % 3] - triangle[i];
                var across = new Vector2(-edge.Y, edge.X).Normalized();
                float lowA = float.MaxValue, highA = float.MinValue, lowB = float.MaxValue, highB = float.MinValue;
                foreach (var point in a)
                    (lowA, highA) = (Mathf.Min(lowA, point.Dot(across)), Mathf.Max(highA, point.Dot(across)));
                foreach (var point in b)
                    (lowB, highB) = (Mathf.Min(lowB, point.Dot(across)), Mathf.Max(highB, point.Dot(across)));
                if (highA <= lowB + 1e-4f || highB <= lowA + 1e-4f)
                    return false;
            }
        return true;
    }

    /// <summary><paramref name="material"/> drawn from the front alone (a shader's material stays as it is), made once.</summary>
    private Material FrontOnly(Material material) => material is ShaderMaterial mixed && LackShader.Is(mixed)
        ? Cached(_frontOnly, material.GetInstanceId().ToString(), () => (Material)LackShader.FrontOnly(mixed))
        : material is not BaseMaterial3D standard ? material
        : Cached(_frontOnly, material.GetInstanceId().ToString(), () =>
        {
            var front = (BaseMaterial3D)standard.Duplicate();
            front.CullMode = BaseMaterial3D.CullModeEnum.Back;
            foreach (var name in standard.GetMetaList())
                front.SetMeta(name, standard.GetMeta(name));
            return (Material)front;
        });

    private readonly Dictionary<string, Lazy<Material>> _frontOnly = [];

    /// <summary>
    /// A Meshy model's material: its colour map, its normal map and the glTF metal-roughness map (roughness in
    /// green, metal in blue), all in classic/ under the paths the part names. The remade effect models may bring an
    /// emission map too, glowing <paramref name="emissionEnergy"/> times as bright; <paramref name="ownGlow"/> marks a
    /// weapon's light, which keeps its colour (see <see cref="LackShader"/>).
    /// </summary>
    private Material MeshyMaterial(JsonElement maps, float emissionEnergy = 1, bool occluded = false, Race? race = null, bool ownGlow = false)
    {
        string? MapPath(string key) => maps.TryGetProperty(key, out var p) && _modelFolder is not null
            ? OfRace(Path.Combine(_modelFolder, "..", p.GetString() ?? ""))
            : null;
        // A red model shown for another race (see ModelPath) still has painted parts, carried over from other machines: their
        // colour and glow maps have the race's version beside them.
        string OfRace(string path) => race is null or Race.Red || Path.GetFileNameWithoutExtension(path) is not ("albedo" or "emission")
            ? path
            : new[] { ".jpg", ".png" }.Select(e => Path.Combine(Path.GetDirectoryName(path)!, $"{Path.GetFileNameWithoutExtension(path)}-{race.ToString()!.ToLowerInvariant()}{e}"))
                .FirstOrDefault(p => File.Exists(p) || File.Exists(p + Packed)) ?? path;
        var albedo = MapPath("albedo") ?? "";
        if (MapPath("lack") is { } lack && MapPath("maske") is { } mask && MapPath("fest") is { } rest)
            return Cached(_materials, FormattableString.Invariant($"lack|{race ?? Race.Red}|{MapPath("emission")}|{emissionEnergy}|{ownGlow}|{QualityTiers.ModelMaps}|{QualityTiers.ModelFields}|{lack}"), () => MakeLack(lack, mask, rest, MapPath, race ?? Race.Red, emissionEnergy, ownGlow)
                ?? MakeMeshyMaterial(albedo, MapPath, emissionEnergy, occluded));
        return Cached(_materials, (occluded ? "meshy-ao|" : "meshy|") + albedo, () => MakeMeshyMaterial(albedo, MapPath, emissionEnergy, occluded));
    }

    /// <summary>The Meshy and built models' roughness map is read this many times as rough (capped at 1), their reflection this strong (Godot's 0.5 by default).</summary>
    private const float MeshyRoughness = 1.7f, MeshySpecular = 0.3f;

    // The buildings' paint takes only this share of the gloss picked for the machines: a wall is one large even plate, and in
    // the sun all of it flashed nearly white (2026-12-23). Their maps are named after them.
    private const float BuildingGloss = 0.3f;

    // The paint mixed as it is drawn; null where a map is missing, and the painted picture has to do.
    private Material? MakeLack(string lack, string mask, string rest, Func<string, string?> mapPath, Race race, float emissionEnergy, bool ownGlow)
    {
        // What is only a large even field keeps to 1024: which colour lies where, how rough it is, what shines. The paint's
        // wear and the joints stay as sharp as they were made. All of it at 2048 filled a card of 6 GB (2026-12-23).
        Texture2D? Map(string key, Image.CompressSource source, int most = 0) => mapPath(key) is { } path ? LoadPng(path, source, most) : null;
        var part = BuildingColours.PartOf(lack);
        return LoadPng(lack, Image.CompressSource.Generic, QualityTiers.ModelMaps) is { } l && LoadPng(mask, Image.CompressSource.Generic, QualityTiers.ModelFields) is { } m && LoadPng(rest, Image.CompressSource.Generic) is { } r
            ? LackShader.Make(new(l, m, r, Map("normal", Image.CompressSource.Normal, QualityTiers.ModelMaps), Map("orm", Image.CompressSource.Generic, QualityTiers.ModelFields), Map("emission", Image.CompressSource.Srgb, QualityTiers.ModelFields)),
                race, MeshyRoughness, MeshySpecular, ModelNormalScale, emissionEnergy, ownGlow, part is null ? 1 : BuildingGloss, part is null ? null : BuildingColours.Of(part, race),
                LoadPng(Emblems.SheetPath, Image.CompressSource.Generic))
            : null;
    }

    private Material MakeMeshyMaterial(string albedo, Func<string, string?> mapPath, float emissionEnergy, bool occluded)
    {
        var material = new StandardMaterial3D
        {
            AlbedoTexture = LoadPng(albedo, Image.CompressSource.Srgb),
            // The occlusion baked into the vertices (tools/blender/bake_ao.py, the HD machines' maps bring none) darkens
            // the colour, as the upgraded models' does.
            VertexColorUseAsAlbedo = occluded,
            TextureFilter = BaseMaterial3D.TextureFilterEnum.LinearWithMipmapsAnisotropic,
            CullMode = BaseMaterial3D.CullModeEnum.Disabled,
        };
        if (mapPath("normal") is { } normalPath && LoadPng(normalPath, Image.CompressSource.Normal) is { } normal)
        {
            material.NormalEnabled = true;
            material.NormalTexture = normal;
            material.NormalScale = ModelNormalScale;
        }
        if (mapPath("orm") is { } ormPath && LoadPng(ormPath, Image.CompressSource.Generic) is { } orm)
        {
            material.RoughnessTexture = orm;
            material.RoughnessTextureChannel = BaseMaterial3D.TextureChannel.Green;
            // Their maps bring no occlusion (its channel is white), so a glossy coat would mirror the bright sky even in
            // shade and under the hull, and the machine would seem to glow (user 2026-12-01, the HD Grunts): rougher than
            // the map says (its 0.35 reads as 0.6) and a weaker reflection.
            material.Roughness = MeshyRoughness;
            material.MetallicSpecular = MeshySpecular;
            material.MetallicTexture = orm;
            material.MetallicTextureChannel = BaseMaterial3D.TextureChannel.Blue;
            material.Metallic = 1;
        }
        if (mapPath("emission") is { } emissionPath && LoadPng(emissionPath, Image.CompressSource.Srgb) is { } emission)
        {
            material.EmissionEnabled = true;
            material.EmissionTexture = emission;
            // The map alone: by default the colour would be added to it, lighting the whole model.
            material.EmissionOperator = BaseMaterial3D.EmissionOperatorEnum.Multiply;
            material.Emission = Colors.White;
            material.EmissionEnergyMultiplier = emissionEnergy;
        }
        return material;
    }

    /// <summary>
    /// The flat, half-clear black plate the original laid under its models as their shadow (W4dShadow). It is left out
    /// of the model: the real shadows replace it, and in the classic look it is drawn by itself (see <see cref="PaintedShadow"/>).
    /// </summary>
    private static bool IsPaintedShadow(JsonElement part, float[] diffuse, float[] positions)
    {
        if (part.GetProperty("texture").GetString() is { Length: > 0 } || diffuse.Length < 4 || diffuse[3] > 0.99f || diffuse[0] + diffuse[1] + diffuse[2] > 0.03f)
            return false;
        float low = float.MaxValue, high = float.MinValue;
        for (var i = 2; i < positions.Length; i += 3)
            (low, high) = (Mathf.Min(low, positions[i]), Mathf.Max(high, positions[i]));
        return high - low < 0.1f;
    }

    /// <summary>How deep the HD normal maps look on machines and buildings, and on the ground.</summary>
    private const float ModelNormalScale = 1f;
    private const float PlanetNormalScale = 0.6f;

    /// <summary>How metallic the bare metal of machines and buildings is (the rest of them stays paint).</summary>
    private const float ModelMetal = 0.35f;

    /// <summary>The dark parts' grain (see MakeMaterial): below which tint a part counts as dark, how often the grain
    /// repeats in a metre, and how much of the surface's relief it takes over.</summary>
    private const float DarkTint = 0.45f, DarkGrainPerMetre = 3f, DarkGrainShare = 0.35f;

    private static readonly bool DarkGrainOn = System.Environment.GetEnvironmentVariable("MACHINES_DARK_GRAIN") != "0";

    /// <summary>A tiling grain of cast metal: what it darkens (its alpha the share of the relief) and its relief.</summary>
    private static readonly Lazy<(Texture2D Grain, Texture2D Relief)> DarkGrain = new(() =>
    {
        const int size = 256;
        var noise = new FastNoiseLite { Frequency = 0.06f, Seed = 7 };
        var height = noise.GetSeamlessImage(size, size);
        var grain = Image.CreateEmpty(size, size, false, Image.Format.Rgba8);
        for (var y = 0; y < size; y++)
            for (var x = 0; x < size; x++)
            {
                var light = 0.85f + 0.15f * height.GetPixel(x, y).R;
                grain.SetPixel(x, y, new Color(light, light, light, DarkGrainShare));
            }
        grain.GenerateMipmaps();
        height.BumpMapToNormalMap(4);
        height.GenerateMipmaps();
        return (ImageTexture.CreateFromImage(grain), ImageTexture.CreateFromImage(height));
    });

    private Material MaterialFor(string texture, float[] diffuse, Race? race = null, float[]? emissive = null, bool vertexColours = false, bool occluded = false,
        float? roughness = null)
    {
        if (race is { } r)
            texture = RaceTexture(texture, r);
        emissive ??= [0, 0, 0];
        var key = $"{texture}|{string.Join(',', diffuse)}|{string.Join(',', emissive)}|{race is not null}|{vertexColours}|{occluded}|{roughness}|{GraphicsSettings.Shown.GetHashCode()}";
        return Cached(_materials, key, () => MakeMaterial(texture, diffuse, race, emissive, vertexColours, occluded, roughness));
    }

    private Material MakeMaterial(string texture, float[] diffuse, Race? race, float[] emissive, bool vertexColours, bool occluded, float? roughness)
    {
        // As the original renderer did, the texture is tinted by the material's colour: the race colour of a
        // machine sits in the diffuse colour of its grey textures.
        var sharp = Sharp(texture);
        var material = new StandardMaterial3D
        {
            AlbedoColor = new Color(diffuse[0], diffuse[1], diffuse[2]),
            // Sharpened textures are filtered anisotropically where seen at a slant (the ground, mostly): far sharper.
            TextureFilter = sharp ? BaseMaterial3D.TextureFilterEnum.LinearWithMipmapsAnisotropic : BaseMaterial3D.TextureFilterEnum.LinearWithMipmaps,
            // The original's winding convention is not confirmed yet; draw both sides.
            CullMode = BaseMaterial3D.CullModeEnum.Disabled,
            // Vertex colours are material colours, given as the albedo colour is.
            VertexColorUseAsAlbedo = vertexColours || occluded,
            VertexColorIsSrgb = vertexColours,
        };
        // Overhauled machines and buildings get a little sheen; the ground stays matt.
        if (sharp && race is not null)
        {
            material.Roughness = 0.55f;
            material.Metallic = 0.2f;
            material.MetallicSpecular = 0.6f;
            // Rubber and the like: as rough as the part says, and no metal.
            if (roughness is { } rough)
                (material.Roughness, material.Metallic) = (rough, 0);
        }
        var (loaded, clearness) = LoadTexture(texture);
        material.AlbedoTexture = loaded;
        // Which original texture it shows (lower case, no folder): material plans find their parts by it.
        material.SetMeta("texture", Path.GetFileName(texture).ToLowerInvariant());
        // Glowing parts (the green of plasma weapons, lamps): the original added the emissive colour to the
        // lighting before the texture tinted it.
        if (emissive.Max() > 0.01f)
        {
            material.EmissionEnabled = true;
            material.Emission = new Color(emissive[0], emissive[1], emissive[2]);
            material.EmissionTexture = loaded;
            // Tinted by the texture, not added to it: the eyes (black, glowing white) show their white circles on
            // black instead of a white box.
            material.EmissionOperator = BaseMaterial3D.EmissionOperatorEnum.Multiply;
            material.EmissionEnergyMultiplier = GraphicsSettings.Lighting ? 1.6f : 1;
        }
        // The HD textures bring normal and roughness maps (see HdTextures): panel lines and rivets catch the light
        // on machines and buildings, grain and cracks on the ground. Glowing parts stay as they are.
        else if (sharp && HdTextures.Made
            && LoadPng(HdTextures.NormalPath(texture), Image.CompressSource.Normal) is { } normal
            && LoadPng(HdTextures.RoughnessPath(texture), Image.CompressSource.Generic) is { } rough)
        {
            material.NormalEnabled = true;
            material.NormalTexture = normal;
            material.NormalScale = race is null ? PlanetNormalScale : ModelNormalScale;
            // The map holds the roughness itself, a little sheen on machines and matt ground.
            material.RoughnessTexture = rough;
            material.RoughnessTextureChannel = BaseMaterial3D.TextureChannel.Red;
            material.Roughness = 1;
            // A planet's texture drawn again says itself where its metal is bare (tools/ground-tiles).
            if (race is null && HdTextures.Redrawn(texture))
            {
                material.SetMeta("redrawn", texture);
                material.NormalScale = 1;
                if (LoadPng(HdTextures.MetalPath(texture), Image.CompressSource.Generic) is { } bare)
                {
                    material.MetallicTexture = bare;
                    material.MetallicTextureChannel = BaseMaterial3D.TextureChannel.Red;
                    material.Metallic = ModelMetal;
                }
            }
            // Bare metal where the texture is grey and light (HdTextures.MakeMetalMap). A texture tinted by a
            // colour (the race's paint on grey) is paint, however grey the picture.
            if (race is not null && Upgraded && MakeMetalMap(texture)
                && LoadPng(HdTextures.MetalPath(texture), Image.CompressSource.Generic) is { } metal)
            {
                var tint = new Color(diffuse[0], diffuse[1], diffuse[2]);
                material.MetallicTexture = metal;
                material.MetallicTextureChannel = BaseMaterial3D.TextureChannel.Red;
                material.Metallic = ModelMetal * (1 - tint.S);
            }
        }
        // Dark parts of overhauled machines (a nearly black tint over the texture, which leaves nothing of the picture:
        // a dead flat surface) get a fine relief of cast metal and a little more gleam, so that light shows on them
        // (user 2026-12-08: "vllt auf die schwarzen teile noch ein rauschen legen?"; a trial). The grain lies in the
        // part's own space (triplanar, it moves with the part), not in the texture page's. MACHINES_DARK_GRAIN=0: off.
        if (DarkGrainOn && sharp && race is not null && roughness is null && emissive.Max() <= 0.01f
            && Mathf.Max(diffuse[0], Mathf.Max(diffuse[1], diffuse[2])) < DarkTint)
        {
            var (grain, relief) = DarkGrain.Value;
            material.DetailEnabled = true;
            material.Set("detail_uv_layer", 1);   // UV2, which is triplanar here: the meshes have no second UV set
            material.Set("detail_blend_mode", 3); // multiply: the grain darkens a little, its alpha is the relief's share
            material.Set("uv2_triplanar", true);
            material.Set("uv2_scale", Vector3.One * DarkGrainPerMetre);
            material.DetailAlbedo = grain;
            material.DetailNormal = relief;
            if (!material.NormalEnabled)
            {
                material.NormalEnabled = true;
                material.NormalScale = ModelNormalScale;
            }
            material.Metallic = Mathf.Max(material.Metallic, 0.45f);
            material.Roughness *= 0.8f;
        }
        // See-through textures: cut out where keyed, blended where they have an alpha map. On machines and buildings
        // what such a texture covers whole hides what lies behind it, as the original's depth buffer did (a wheel's
        // face its far side): blended surfaces are drawn back to front by the whole model, not face by face.
        if (clearness == Clearness.Keyed)
        {
            material.Transparency = BaseMaterial3D.TransparencyEnum.AlphaScissor;
            material.AlphaScissorThreshold = 0.5f;
        }
        else if (clearness == Clearness.Soft)
        {
            material.Transparency = race is not null ? BaseMaterial3D.TransparencyEnum.AlphaDepthPrePass : BaseMaterial3D.TransparencyEnum.Alpha;
        }
        // A see-through colour: the flat shadow that flying machines drag over the ground is half-clear black.
        if (diffuse.Length > 3 && diffuse[3] < 0.99f)
        {
            material.AlbedoColor = material.AlbedoColor with { A = diffuse[3] };
            material.Transparency = BaseMaterial3D.TransparencyEnum.Alpha;
        }

        // The planets' water tiles move on the painted ground: the lakes and rivers (watr*, the hills' wat00), the
        // falling water (watfal) and the foam at its foot (watflw).
        var name = Path.GetFileName(texture).ToLowerInvariant();
        var hills = texture.Contains("/hilly/", StringComparison.OrdinalIgnoreCase) || texture.Contains("/talonth8/", StringComparison.OrdinalIgnoreCase)
            || texture.Contains("/roller/", StringComparison.OrdinalIgnoreCase);
        var kind = name.StartsWith("watfal") ? 1 : name.StartsWith("watflw") ? 2 : name.StartsWith("watr") || (hills && name.StartsWith("wat00")) ? 0 : -1;
        if (GraphicsSettings.Terrain == TerrainLook.Painted && race is null && material.AlbedoTexture is { } water && kind >= 0)
        {
            var moving = new ShaderMaterial { Shader = WaterShader.Value };
            moving.SetMeta("texture", texture);
            moving.SetShaderParameter("albedo_tex", water);
            moving.SetShaderParameter("tint", new Vector3(diffuse[0], diffuse[1], diffuse[2]));
            moving.SetShaderParameter("kind", kind);
            moving.SetShaderParameter("waves", TerrainMaterials.WaveNormals);
            moving.SetShaderParameter("noise", TerrainMaterials.NoiseTexture);
            return moving;
        }
        return material;
    }

    /// <summary>
    /// Water (<see cref="TerrainMaterials.WaterGlsl"/>): dark and clear under drifting waves, on a smooth surface that
    /// catches the sun and mirrors its surroundings (screen-space reflections). Falling water runs down in streaks,
    /// the original's picture among them, and churns white at its foot, the foam thinning out downstream. Which way is
    /// down is read from the tile itself (how its height runs across its picture), so a tile laid either way flows
    /// downhill.
    /// </summary>
    private static readonly Lazy<Shader> WaterShader = new(() => new Shader
    {
        Code = $$"""
            shader_type spatial;
            render_mode cull_disabled;
            uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
            uniform vec3 tint = vec3(1.0);
            // 0 a lake or river, 1 falling water, 2 the foam at its foot.
            uniform int kind = 0;
            uniform sampler2D waves : filter_linear_mipmap, repeat_enable;
            uniform sampler2D noise : filter_linear, repeat_enable;
            varying vec3 world;

            {{TerrainMaterials.WaterGlsl}}

            void vertex() {
                world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
            }

            // Downhill across the picture: the height's slope over the texture coordinates, from how both change
            // from pixel to pixel, turned to the nearer of the picture's axes so both triangles of a tile agree.
            vec2 downhill(vec2 uv) {
                vec2 ux = dFdx(uv), uy = dFdy(uv);
                float hx = dFdx(world.y), hy = dFdy(world.y);
                float det = ux.x * uy.y - ux.y * uy.x;
                vec2 g = vec2(hx * uy.y - ux.y * hy, ux.x * hy - hx * uy.x) / (abs(det) > 1e-12 ? det : 1e-12);
                return abs(g.x) > abs(g.y) ? vec2(-sign(g.x), 0.0) : vec2(0.0, -sign(g.y));
            }

            void fragment() {
                float t = TIME;
                vec3 up = vec3(0.0, 1.0, 0.0);
                vec3 face = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
                vec3 surface = water_waves(waves, world.xz, t, 0.35);
                vec3 colour = water_body(noise, world.xz, 0.0);
                float rough = 0.04;
                if (kind > 0) {
                    vec2 down = downhill(UV);
                    vec2 across = vec2(-down.y, down.x);
                    // Along the flow from the tile's upper edge (0) to its lower (1), and across it.
                    float along = dot(UV, down);
                    along = down.x + down.y > 0.0 ? along : 1.0 + along;
                    float side = dot(UV, across);
                    if (kind == 1) {
                        // Streaks rushing down, two sizes at two speeds, over the original's picture running down too.
                        float s1 = texture(noise, vec2(side * 2.5, along * 0.35 - t * 0.55)).r;
                        float s2 = texture(noise, vec2(side * 6.0 + 0.31, along * 0.8 - t * 1.1)).r;
                        float streak = smoothstep(0.42, 0.75, s1 * 0.55 + s2 * 0.45);
                        vec3 old = texture(albedo_tex, UV - down * t * 0.8).rgb * tint;
                        vec3 sheet = mix(vec3(0.05, 0.13, 0.16), old * 0.8, 0.5);
                        // Whiter at the lip, where it tips over, and towards the foot, where it breaks.
                        float white = streak * 0.7 + smoothstep(0.12, 0.0, along) * 0.5 + smoothstep(0.75, 1.0, along) * 0.35;
                        colour = mix(sheet, vec3(0.78, 0.84, 0.86), clamp(white, 0.0, 0.9));
                        // The sheet keeps the face's own slope; the foam on it is rough, the clear water between glossy.
                        surface = face;
                        rough = mix(0.12, 0.5, streak);
                    } else {
                        // The foam the fall throws up: thick where it lands, breaking into drifts and thinning out
                        // downstream, churning as it goes.
                        float churn = texture(noise, vec2(side * 3.0, along * 2.0 - t * 0.35)).r * 0.6
                            + texture(noise, vec2(side * 7.0 + 0.5, along * 4.0 - t * 0.8) + 0.13 * sin(t * 1.3 + side * 9.0)).r * 0.4;
                        // Thinner towards the banks on either side, so the foam does not end in a straight line.
                        float side01 = across.x + across.y > 0.0 ? side : 1.0 + side;
                        float banks = smoothstep(0.0, 0.25, side01) * smoothstep(1.0, 0.75, side01);
                        float thick = (1.0 - smoothstep(0.0, 0.9, along)) * (0.4 + 0.6 * banks);
                        float lo = 0.62 - thick * 0.3;
                        float foam = smoothstep(lo, lo + 0.14, churn) * (0.3 + 0.6 * thick);
                        colour = mix(colour, vec3(0.8, 0.85, 0.86), clamp(foam, 0.0, 0.85));
                        surface = normalize(mix(water_waves(waves, world.xz * 2.0, t * 3.0, 0.6), up, foam * 0.6));
                        rough = mix(0.06, 0.6, foam);
                    }
                }
                ALBEDO = colour;
                NORMAL = normalize((VIEW_MATRIX * vec4(surface, 0.0)).xyz);
                ROUGHNESS = rough;
                SPECULAR = 0.5;
            }
            """,
    });

    private static Texture2D? LoadBmp(string path)
    {
        var image = DecodeBmp(File.ReadAllBytes(path));
        if (image is null)
            return null;
        image.GenerateMipmaps();
        return ImageTexture.CreateFromImage(image);
    }

    private readonly Dictionary<string, Lazy<Texture2D?>> _textures = [];

    /// <summary>An original texture by its path in the game folder, loaded once (sharpened as chosen), or null.</summary>
    public Texture2D? Texture(string relative) => Cached(_textures, $"{relative}|{Sharp(relative)}", () =>
    {
        var start = HitchLog.Start;
        var texture = LoadTexture(relative).Texture;
        HitchLog.Loaded($"texture {relative}", start);
        return texture;
    });

    private readonly Dictionary<string, Lazy<Texture2D?>> _pngs = [];

    /// <summary>
    /// A texture made by <see cref="HdTextures"/>, with mipmaps and compressed for the GPU (they are sixteen times
    /// the original's size); loaded once. Null when it has not been made. Compressing is nine tenths of the time a
    /// match takes to load its models, so the compressed texture is kept beside the picture (<c>.png.dds</c>) and
    /// read from there while the picture is not newer. With <paramref name="most"/>, no larger than that on the card.
    /// </summary>
    private Texture2D? LoadPng(string path, Image.CompressSource source, int most = 0) => Cached(_pngs, most > 0 ? $"{path}|{most}" : path, () =>
    {
        // The download brings the HD models' maps compressed and packed, without the pictures (tools/release/hd-set.py).
        if (!File.Exists(path))
            return File.Exists(path + Packed) && Unpacked(path + Packed) is { } packed ? ImageTexture.CreateFromImage(NoLarger(packed, most))
                // Of an enlarged picture it brings the compressed one alone where there is one (tools/release/looks.py).
                : File.Exists(path + ".dds") && new Image() is var alone && alone.LoadDdsFromBuffer(File.ReadAllBytes(path + ".dds")) == Error.Ok && !alone.IsEmpty()
                    ? ImageTexture.CreateFromImage(NoLarger(alone, most)) : null;
        var kept = path + ".dds";
        if (File.Exists(kept) && File.GetLastWriteTimeUtc(kept) >= File.GetLastWriteTimeUtc(path)
            && new Image() is var compressed && compressed.LoadDdsFromBuffer(File.ReadAllBytes(kept)) == Error.Ok && !compressed.IsEmpty())
            return ImageTexture.CreateFromImage(NoLarger(compressed, most));
        if (Image.LoadFromFile(path) is not { } image || image.IsEmpty())
            return null;
        image.GenerateMipmaps();
        // One that cannot be compressed (its sides no multiple of four) stays as it is, and nothing is kept.
        TextureSqueeze.Compress(image, source);
        if (image.IsCompressed() && image.SaveDdsToBuffer() is { Length: > 0 } dds)
        {
            // Written whole or not at all: a match left half way must not leave a broken texture behind.
            var writing = $"{kept}.{System.Environment.ProcessId}-{System.Environment.CurrentManagedThreadId}";
            try
            {
                File.WriteAllBytes(writing, dds);
                File.Move(writing, kept, overwrite: true);
            }
            catch (Exception e) when (e is IOException or UnauthorizedAccessException)
            {
                // Another game started beside this one keeps the same picture just now: its copy will do.
                try { File.Delete(writing); }
                catch (Exception again) when (again is IOException or UnauthorizedAccessException) { }
            }
        }
        return ImageTexture.CreateFromImage(NoLarger(image, most));
    });

    private const string Packed = ".dds.gz";

    private static Image? Unpacked(string file)
    {
        using var plain = new MemoryStream();
        using (var zip = new System.IO.Compression.GZipStream(File.OpenRead(file), System.IO.Compression.CompressionMode.Decompress))
            zip.CopyTo(plain);
        var image = new Image();
        return image.LoadDdsFromBuffer(plain.ToArray()) == Error.Ok && !image.IsEmpty() ? image : null;
    }

    // Leaves the largest mipmaps out until the longer side is no more than asked for (0: whatever it is).
    private static Image NoLarger(Image image, int most)
    {
        var level = 0;
        while (most > 0 && level < image.GetMipmapCount() && Math.Max(image.GetWidth(), image.GetHeight()) >> level > most)
            level++;
        return level == 0 ? image : Image.CreateFromData(image.GetWidth() >> level, image.GetHeight() >> level, true, image.GetFormat(),
            image.GetData()[(int)image.GetMipmapOffset(level)..]);
    }

    /// <summary>
    /// <see cref="HdTextures.MakeMetalMap"/> one texture at a time: the map is written the first time it is asked for,
    /// and the warm-up asks on several threads.
    /// </summary>
    private static bool MakeMetalMap(string texture)
    {
        lock (MetalMaps)
            return HdTextures.MakeMetalMap(texture);
    }

    private static readonly object MetalMaps = new();

    /// <summary>How a texture lets things through: not at all, cut out by a key colour, or softly by an alpha map.</summary>
    private enum Clearness { Opaque, Keyed, Soft }

    /// <summary>
    /// A model texture as the original loaded it (RenITexBody::read). Names ending in <c>_t</c> or <c>_bt</c> are
    /// see-through: where a colour map (<c>_c</c> / <c>_bc</c>) and an alpha map (<c>_a</c> / <c>_ba</c>) lie beside
    /// them, the colour comes from the one and the transparency from the other's brightness; otherwise magenta is
    /// cut out.
    /// </summary>
    private (Texture2D? Texture, Clearness Clearness) LoadTexture(string relative)
    {
        if (_gameFolder is null || relative.Length == 0)
            return (null, Clearness.Opaque);
        // Textures painted for Wired's own machines (tools/wired-models) lie in classic/wired, not in the game folder;
        // those made for the remade machines (the race emblems cut out to lie on them as decals,
        // tools/tripo-hd/cut_emblem.py) in classic/meshy.
        var path = (relative.StartsWith("wired/") || relative.StartsWith("meshy/")) && _modelFolder is not null
            ? Path.Combine(_modelFolder, "..", relative)
            : Path.Combine(_gameFolder, relative);
        // On Linux the game's files keep the case Windows gave their names; the models name them in lower case.
        var asked = path;
        path = CaseFiles.Resolve(path);
        var name = Path.GetFileName(relative).ToLowerInvariant();
        var transparent = name.EndsWith("_t.bmp") || name.EndsWith("_bt.bmp");
        string Sibling(char letter) => CaseFiles.Resolve(asked[..^5] + letter + asked[^4..]);
        var colourPath = Sibling('c');
        var alphaPath = Sibling('a');

        // Sharpened, the textures are those enlarged by HdTextures, their coverage already in their alpha.
        if (Sharp(relative) && HdTextures.Made && LoadPng(HdTextures.AlbedoPath(relative), Image.CompressSource.Srgb) is { } sharp)
            return (sharp, !transparent ? Clearness.Opaque : File.Exists(colourPath) && File.Exists(alphaPath) ? Clearness.Soft : Clearness.Keyed);

        if (!transparent)
            return (File.Exists(path) ? LoadBmp(path) : null, Clearness.Opaque);
        if (File.Exists(colourPath) && File.Exists(alphaPath)
            && DecodeBmp(File.ReadAllBytes(colourPath)) is { } colour && DecodeBmp(File.ReadAllBytes(alphaPath)) is { } alpha
            && colour.GetSize() == alpha.GetSize())
        {
            for (var y = 0; y < colour.GetHeight(); y++)
                for (var x = 0; x < colour.GetWidth(); x++)
                {
                    var c = colour.GetPixel(x, y);
                    colour.SetPixel(x, y, new Color(c.R, c.G, c.B, alpha.GetPixel(x, y).R));
                }
            colour.GenerateMipmaps();
            return (ImageTexture.CreateFromImage(colour), Clearness.Soft);
        }
        if (!File.Exists(path) || DecodeBmp(File.ReadAllBytes(path)) is not { } keyed)
            return (null, Clearness.Opaque);
        ClassicGui.KeyOut(keyed, black: false);
        keyed.GenerateMipmaps();
        return (ImageTexture.CreateFromImage(keyed), Clearness.Keyed);
    }

    /// <summary>
    /// Decodes the game's uncompressed 8-, 24- and 32-bit BMPs. Godot's own loader rejects some of them
    /// (their headers disagree with their size); this reads what is there.
    /// </summary>
    public static Image? DecodeBmp(byte[] data)
    {
        if (data.Length < 54 || data[0] != 'B' || data[1] != 'M')
            return null;
        var pixelOffset = BitConverter.ToInt32(data, 10);
        var headerSize = BitConverter.ToInt32(data, 14);
        var width = BitConverter.ToInt32(data, 18);
        var rawHeight = BitConverter.ToInt32(data, 22);
        var bpp = BitConverter.ToUInt16(data, 28);
        var compression = BitConverter.ToInt32(data, 30);
        var colours = BitConverter.ToInt32(data, 46);
        if (compression != 0 || width <= 0 || rawHeight == 0 || bpp is not (4 or 8 or 24 or 32))
            return null;

        var bottomUp = rawHeight > 0;
        var height = Math.Abs(rawHeight);
        var paletteStart = 14 + headerSize;
        if (colours <= 0 || colours > 256)
            colours = 256;
        var stride = (width * bpp + 31) / 32 * 4;
        var rgba = new byte[width * height * 4];

        for (var y = 0; y < height; y++)
        {
            var row = pixelOffset + (bottomUp ? height - 1 - y : y) * stride;
            for (var x = 0; x < width; x++)
            {
                byte r = 0, g = 0, b = 0;
                switch (bpp)
                {
                    case 4:
                    case 8:
                        var index = bpp == 8
                            ? (row + x < data.Length ? data[row + x] : 0)
                            : (row + x / 2 < data.Length ? (x % 2 == 0 ? data[row + x / 2] >> 4 : data[row + x / 2] & 0xF) : 0);
                        var entry = paletteStart + Math.Min(index, colours - 1) * 4;
                        if (entry + 2 < data.Length)
                            (b, g, r) = (data[entry], data[entry + 1], data[entry + 2]);
                        break;
                    default:
                        var p = row + x * (bpp / 8);
                        if (p + 2 < data.Length)
                            (b, g, r) = (data[p], data[p + 1], data[p + 2]);
                        break;
                }
                var o = (y * width + x) * 4;
                (rgba[o], rgba[o + 1], rgba[o + 2], rgba[o + 3]) = (r, g, b, 255);
            }
        }
        return Image.CreateFromData(width, height, false, Image.Format.Rgba8, rgba);
    }

    private Mesh Shape(Vector3 size, Race race)
    {
        var box = new BoxMesh { Size = size };
        box.Material = new StandardMaterial3D { AlbedoColor = RaceColour(race) };
        return box;
    }
}
