using Godot;

namespace Machines.Game;

/// <summary>
/// The remake's trees, rocks and rock spires, built in Blender from code and from Poly Haven scans (CC0) by
/// tools/blender/build-nature.sh into models/nature, and read from there as glTF. They stand in for the original's
/// natural artefacts as the player chose on the trees and rocks page, a model picked by chance for each one, scaled
/// to the original's height (rocks to its footprint): drawn only, as the originals are. Trees and bushes sway in the
/// weather's wind; the scans, enlarged many times, wear a finer rock picture over their own. The light versions of
/// the scans lie scattered on the ground (<see cref="GroundScatter"/>), with bushes and dead trees between.
/// Without the models (not built) everything stays as the original had it.
/// </summary>
public static class Scenery
{
    private enum Fit { Height, Footprint }

    /// <summary>The models standing in for each natural artefact of the original (by its name), and how they are fitted to it.</summary>
    private static readonly Dictionary<string, (string[] Models, Fit Fit)> Swaps = new(StringComparer.OrdinalIgnoreCase)
    {
        ["palm01"] = (["palm_a", "palm_b", "palm_c"], Fit.Height),
        ["palm02"] = (["palm_a", "palm_b", "palm_c"], Fit.Height),
        ["palm03"] = (["palm_shrub"], Fit.Height),
        ["hrock1"] = (["rock_moss_set_01_3", "rock_moss_set_01_4", "rock_moss_set_01_1", "rock_moss_set_01_6", "boulder_01", "namaqualand_boulder_02"], Fit.Footprint),
        // 5o1's tiered and round-crowned trees.
        ["bonz"] = (["fir"], Fit.Height),
        ["conz"] = (["baobab_leafy"], Fit.Height),
        ["donz"] = (["baobab_leafy"], Fit.Height),
        ["baob"] = (["baobab_leafy", "baobab_bare", "dead_tree"], Fit.Height),
        ["sfir"] = (["fir_snow"], Fit.Height),
        ["snow"] = (["fir_slim_snow", "fir_snow"], Fit.Height),
        ["rok4"] = (["moon_rock_01", "moon_rock_03", "moon_rock_05"], Fit.Footprint),
        ["spike"] = (["spire_stub", "spire_cluster"], Fit.Height),
        ["spike2"] = (["spire_horn", "spire_cluster", "spire_stub"], Fit.Height),
    };

    /// <summary>Models that sway in the wind (trees and bushes), and how far their tops move per metre of height.</summary>
    private static readonly HashSet<string> Plants = ["palm_a", "palm_b", "palm_c", "palm_shrub", "fir", "fir_snow", "fir_slim_snow",
        "baobab_leafy", "baobab_bare", "dead_tree", "bush_green", "bush_dry", "fern", "broadleaf"];
    private const float SwayPerMetre = 0.02f;

    /// <summary>
    /// What the leaves of the plants made of photographed twigs are darkened by: their pictures are a pale lime, which stood out
    /// of the ground as if lit from within (user 2026-12-28: "zu überbelichtet"). The palms, ferns and big leaves are painted as dark as they are.
    /// </summary>
    private static readonly Dictionary<string, Color> Shades = new()
    {
        ["baobab_leafy"] = new(0.68f, 0.76f, 0.66f), ["fir"] = new(0.8f, 0.86f, 0.8f),
    };

    /// <summary>The stones scattered on each kind of planet (the light scans), as chosen on the page.</summary>
    private static readonly (string[] Planets, string[] Stones)[] StoneKinds =
    [
        (["m_green", "mgreendn", "m_dales", "mdalesdn", "finger", "hilly", "talonth8", "arena", "fortmdn", "fortmult", "fortsdn", "fortseig", "seige", "5o1"],
            ["rock_moss_set_01_1", "rock_moss_set_01_2", "rock_moss_set_01_3", "rock_moss_set_01_4", "rock_moss_set_01_5", "rock_moss_set_01_6"]),
        (["m_desert", "daynight", "desspy", "wrackoede", "dogbar", "multidog", "commsat", "gracko", "mgrack", "arena_desert", "arena_gracko"],
            ["namaqualand_boulder_05_1", "namaqualand_boulder_05_2", "namaqualand_boulder_02", "stone_01"]),
        (["m_moon", "mmoony", "1o1", "1o2", "1o3", "seekndes", "ice", "icedn", "micey", "miceydn", "resfac", "arena_moon"],
            ["moon_rock_01", "moon_rock_03", "moon_rock_05"]),
    ];

    private static string Folder => Path.Combine(Paths.Root, "models", "nature");

    /// <summary>MACHINES_NATURE=0 leaves the remade models out, as a build without them has (films shot as players see them).</summary>
    private static bool Off => System.Environment.GetEnvironmentVariable("MACHINES_NATURE") == "0";

    /// <summary>A loaded model: its mesh (with levels of detail) and its size in its own metres.</summary>
    public sealed record Model(string Name, Mesh Mesh, Aabb Bounds);

    private static readonly Dictionary<string, Model?> Loaded = [];

    /// <summary>The model by its name (small: the light version for scattering), or null when it was not built.</summary>
    public static Model? Load(string name, bool small = false)
    {
        var key = small ? "small/" + name : name;
        if (Loaded.TryGetValue(key, out var cached))
            return cached;
        if (Off)
            return Loaded[key] = null;
        var path = Path.Combine(Folder, key + ".glb");
        Model? model = null;
        if (File.Exists(path))
        {
            var document = new GltfDocument();
            var state = new GltfState();
            if (document.AppendFromFile(path, state) == Error.Ok && state.GetMeshes() is { Count: > 0 } meshes && meshes[0].Mesh is { } importer)
            {
                // The importer's levels of detail, as for an imported scene: far rocks draw a few hundred triangles.
                // Not for plants: their cards are already only a few triangles each, and simplifying tore them apart.
                if (!Plants.Contains(name))
                    importer.GenerateLods(25, 60, []);
                var mesh = importer.GetMesh();
                // Plants sway by their height; the big scans, only ever drawn enlarged many times, get the finer rock
                // picture; the light ones lie on the ground and take some of its colour.
                var height = mesh.GetAabb().Size.Y;
                var (sway, detail, tint) = Plants.Contains(name) ? (height, 0f, 0f) : name.StartsWith("spire") ? (0f, 0f, 0f) : small ? (0f, 0f, 0.35f) : (0f, 0.6f, 0f);
                for (var s = 0; s < mesh.GetSurfaceCount(); s++)
                    mesh.SurfaceSetMaterial(s, Restyle(mesh.SurfaceGetMaterial(s), sway, detail, tint, Shades.GetValueOrDefault(name, Colors.White)));
                model = new Model(name, mesh, mesh.GetAabb());
            }
        }
        Loaded[key] = model;
        return model;
    }

    /// <summary>
    /// The scenery in place of the original's natural artefacts: a node of models for the placements it knows, and the
    /// placements left to the original (everything that is not a tree or a rock, or all when the models are missing).
    /// </summary>
    public static (Node3D Node, List<T> Left) Place<T>(IEnumerable<T> placements, Func<T, (string Name, Vector3 At, float Orientation, Mesh? Original)> read)
    {
        var root = new Node3D { Name = "Scenery" };
        var left = new List<T>();
        foreach (var placement in placements)
        {
            var (name, at, orientation, original) = read(placement);
            if (!Swaps.TryGetValue(name, out var swap) || original is null)
            {
                left.Add(placement);
                continue;
            }
            // The same model for the same place every time and for every player: by the place, not by the order (and
            // not by HashCode, which differs from run to run).
            var dice = new Random(Mathf.RoundToInt(at.X * 10) * 73856093 ^ Mathf.RoundToInt(at.Z * 10) * 19349663);
            if (Load(swap.Models[dice.Next(swap.Models.Length)]) is not { } model)
            {
                left.Add(placement);
                continue;
            }
            var (was, size) = (original.GetAabb().Size, model.Bounds.Size);
            var scale = swap.Fit == Fit.Height
                ? was.Y / Mathf.Max(size.Y, 0.01f)
                : Mathf.Sqrt(was.X * was.Z / Mathf.Max(size.X * size.Z, 0.0001f));
            scale *= 0.9f + 0.2f * (float)dice.NextDouble();
            // Rocks sink a little, so they sit in a slope rather than on it.
            var sink = swap.Fit == Fit.Footprint ? size.Y * scale * 0.12f : 0;
            root.AddChild(new MeshInstance3D
            {
                Name = name,
                Mesh = model.Mesh,
                Transform = new Transform3D(new Basis(Vector3.Up, -Mathf.DegToRad(orientation)).Scaled(Vector3.One * scale), at - Vector3.Up * sink),
            });
        }
        return (root, left);
    }

    /// <summary>The highest a boulder set up on its end stands in for a rock much higher than broad, in metres (<see cref="Sized"/>).</summary>
    private const float StandingStone = 20;

    /// <summary>The scans that stand for the higher ones.</summary>
    private static readonly string[] Tall = ["spire_stub", "spire_horn", "spire_cluster"];

    /// <summary>
    /// The size (across, high, deep) of a rock set at one of its own (<see cref="Sized"/>): what it blocks, or for one only seen
    /// what its name says, hrock1@9x7x5 (across, deep, high in whole metres). Null for anything else.
    /// </summary>
    public static Vector3? SizeOf(Machines.Import.Model.ArtefactType? type)
    {
        if (type is { Boundary.Count: > 0, Height: { } high })
            return new Vector3(type.Boundary.Max(p => p.X) - type.Boundary.Min(p => p.X), high, type.Boundary.Max(p => p.Y) - type.Boundary.Min(p => p.Y));
        var sides = type?.Name[(type.Name.IndexOf('@') + 1)..].Split('x').Select(s => int.TryParse(s, out var side) ? side : 0).ToArray();
        return sides is { Length: 3 } && sides.All(s => s > 0) ? new Vector3(sides[0], sides[2], sides[1]) : null;
    }

    /// <summary>The scans of the green planets' mossy rock, which <see cref="Sized"/> takes there; other planets take their own stones.</summary>
    private static readonly string[] Broad = ["rock_moss_set_01_1", "rock_moss_set_01_3", "rock_moss_set_01_4", "rock_moss_set_01_5", "rock_moss_set_01_6"];

    /// <summary>
    /// A rock of the original's at a size of its own, which a map of the remake's own sets as <c>&lt;name&gt;@&lt;size&gt;</c>
    /// (hrock1@block, tools/planet-maker/arena.py): it fills its box (<paramref name="size"/>, <see cref="SizeOf"/>), as the original's model or, with the remade scenery, as one of the scans that stand in for it.
    /// </summary>
    public static MeshInstance3D Sized(string name, Mesh original, Vector3 at, float orientation, Vector3 size, string planet)
    {
        var (mesh, sink, stood) = (original, 0f, Basis.Identity);
        if (GraphicsSettings.Scenery && Swaps.ContainsKey(name))
        {
            var tall = size.Y > 1.4f * Mathf.Max(size.X, size.Z);
            var own = Array.FindIndex(StoneKinds, k => k.Planets.Contains(planet, StringComparer.OrdinalIgnoreCase));
            var broad = own > 0 ? StoneKinds[own].Stones : Broad;
            var models = tall && size.Y > StandingStone ? Tall : broad;
            var dice = new Random(Mathf.RoundToInt(at.X * 10) * 73856093 ^ Mathf.RoundToInt(at.Z * 10) * 19349663);
            if (Load(models[dice.Next(models.Length)]) is { } model)
                (mesh, sink) = (model.Mesh, 0.08f * size.Y);
            // A standing stone is a boulder set up on its end: they are longest along z.
            if (tall && models == broad)
                stood = new Basis(Vector3.Right, Mathf.Pi / 2);
        }
        // A little broader than what it blocks: rocks have corners, the box's are never filled.
        var box = new Transform3D(stood, Vector3.Zero) * mesh.GetAabb();
        var scale = new Vector3(size.X * 1.1f / Mathf.Max(box.Size.X, 0.01f), (size.Y + sink) / Mathf.Max(box.Size.Y, 0.01f), size.Z * 1.1f / Mathf.Max(box.Size.Z, 0.01f));
        var centre = box.GetCenter();
        return new MeshInstance3D
        {
            Name = name,
            Mesh = mesh,
            Transform = new Transform3D(new Basis(Vector3.Up, -Mathf.DegToRad(orientation)) * Basis.FromScale(scale), at - Vector3.Up * sink)
                * new Transform3D(Basis.Identity, new Vector3(-centre.X, -box.Position.Y, -centre.Z)) * new Transform3D(stood, Vector3.Zero),
        };
    }

    /// <summary>The light scans scattered as stones on a planet, each with what brings it to a unit across; empty when none.</summary>
    public static (Mesh Mesh, float Unit)[] Stones(string planet)
    {
        var kind = Array.Find(StoneKinds, k => k.Planets.Contains(planet, StringComparer.OrdinalIgnoreCase));
        return kind.Stones is null ? [] : kind.Stones.Select(n => Load(n, small: true)).OfType<Model>()
            .Select(m => (m.Mesh, 1 / Mathf.Max(Mathf.Max(m.Bounds.Size.X, m.Bounds.Size.Z), 0.01f))).ToArray();
    }

    /// <summary>
    /// What grows between the grass and stones (the player chose a middling amount): bushes per square metre of grass
    /// on the green planets; dry bushes and dead trees per square metre of ground in the desert.
    /// </summary>
    public static (Model Model, float PerGrass, float PerGround)[] Decoration(string planet)
    {
        var list = new List<(Model, float, float)>();
        var green = StoneKinds[0].Planets.Contains(planet, StringComparer.OrdinalIgnoreCase);
        var desert = planet.ToLowerInvariant() is "m_desert" or "daynight" or "desspy" or "wrackoede" or "arena_desert";
        // Undergrowth in patches (GroundScatter.Clump): ferns and big leaves among the bushes.
        if (green && Load("bush_green") is { } bush)
            list.Add((bush, 0.004f, 0));
        if (green && Load("fern") is { } fern)
            list.Add((fern, 0.018f, 0));
        if (green && Load("broadleaf") is { } broad)
            list.Add((broad, 0.009f, 0));
        if (desert && Load("bush_dry") is { } dry)
            list.Add((dry, 0, 0.00035f));
        if (desert && Load("dead_tree") is { } dead)
            list.Add((dead, 0, 0.00003f));
        return [.. list];
    }

    /// <summary>
    /// A glTF material as the scenery shader draws it: its pictures and values carried over, and the model's height in
    /// its own metres when it sways (0 when not), the share of the finer rock picture and of the ground's colour.
    /// </summary>
    private static Material Restyle(Material? from, float sway, float detail, float tint, Color shade)
    {
        if (from is not BaseMaterial3D source)
            return from ?? new StandardMaterial3D();
        // Foliage cards are cut out where their picture is clear (glTF's alpha mask).
        var foliage = source.Transparency == BaseMaterial3D.TransparencyEnum.AlphaScissor;
        var twoSided = source.CullMode == BaseMaterial3D.CullModeEnum.Disabled;
        var shader = new ShaderMaterial
        {
            Shader = foliage ? Foliage.Value : twoSided ? TwoSided.Value : OneSided.Value,
            ResourceName = source.ResourceName,
        };
        if (source.AlbedoTexture is { } picture)
            shader.SetShaderParameter("albedo_tex", Mipmapped(picture, foliage));
        shader.SetShaderParameter("albedo_colour", foliage ? source.AlbedoColor * shade : source.AlbedoColor);
        if (source.NormalEnabled && source.NormalTexture is { } normal)
        {
            shader.SetShaderParameter("normal_tex", Mipmapped(normal));
            shader.SetShaderParameter("use_normal", true);
        }
        if (source.RoughnessTexture is { } rough)
        {
            shader.SetShaderParameter("rough_tex", Mipmapped(rough));
            shader.SetShaderParameter("use_rough", true);
        }
        shader.SetShaderParameter("roughness", source.Roughness);
        if (detail > 0 && TerrainDetail.LayerAlbedo("rock") is { } rock)
        {
            shader.SetShaderParameter("detail_tex", rock);
            shader.SetShaderParameter("detail", detail);
        }
        shader.SetShaderParameter("model_height", sway);
        shader.SetShaderParameter("ground_tint", tint);
        return shader;
    }

    private static readonly Dictionary<Texture2D, Texture2D> WithMipmaps = [];

    /// <summary>The pictures by what is in them: the four palms bring the same bark and fronds each, and share them here.</summary>
    private static readonly Dictionary<string, Texture2D> Shared = [];

    /// <summary>
    /// A picture read from glTF at runtime, with mipmaps: without them bark and rock shimmer far off and the leaves'
    /// edges sparkle.
    /// </summary>
    private static Texture2D Mipmapped(Texture2D texture, bool leaves = false)
    {
        if (WithMipmaps.TryGetValue(texture, out var done))
            return done;
        var result = texture;
        if (texture.GetImage() is { } image && !image.HasMipmaps())
        {
            var key = $"{image.GetWidth()} {image.GetFormat()} {Convert.ToHexString(System.Security.Cryptography.SHA1.HashData(image.GetData()))}";
            if (Shared.TryGetValue(key, out var same))
                result = same;
            else
            {
                if (image.IsCompressed())
                    image.Decompress();
                // Leaves keep as much of themselves above the cut in the small mipmaps as in the full picture.
                if (leaves)
                    image.GenerateMipmaps(preserveAlphaTestCoverage: true, alphaTestThreshold: 0.4f);
                else
                    image.GenerateMipmaps();
                Shared[key] = result = ImageTexture.CreateFromImage(image);
            }
        }
        WithMipmaps[texture] = result;
        return result;
    }

    /// <summary>
    /// The spray where the green planets' waterfall lands (in its model's frame, the original's "waterfal": the fall
    /// 35 m across, its foot from 15 m out to the end of its foam): soft white wisps thrown up and drifting downstream,
    /// thinning as they rise, lit as the ground is so they dim at night. <paramref name="lift"/> raises it from where the
    /// model stands to the height the scenario set it at.
    /// </summary>
    public static GpuParticles3D WaterfallSpray(float lift)
    {
        var swell = new Curve();
        swell.AddPoint(new Vector2(0, 0.35f));
        swell.AddPoint(new Vector2(1, 1));
        return new GpuParticles3D
        {
            Name = "Spray",
            Amount = 160,
            Lifetime = 4f,
            Randomness = 0.4f,
            Preprocess = 4,
            CastShadow = GeometryInstance3D.ShadowCastingSetting.Off,
            // Original axes, z up, as the models: where the water lands, 13 m out from the foot's far end, a metre up.
            Position = new Vector3(0.5f, 1 + lift, 13),
            VisibilityAabb = new Aabb(new Vector3(-26, -4, -22), new Vector3(52, 26, 36)),
            DrawPass1 = new QuadMesh
            {
                Material = new StandardMaterial3D
                {
                    AlbedoTexture = Effects.Soft,
                    VertexColorUseAsAlbedo = true,
                    BillboardMode = BaseMaterial3D.BillboardModeEnum.Particles,
                    BillboardKeepScale = true,
                    Transparency = BaseMaterial3D.TransparencyEnum.Alpha,
                    DepthDrawMode = BaseMaterial3D.DepthDrawModeEnum.Disabled,
                    // Soft where it meets the water and the banks.
                    ProximityFadeEnabled = true,
                    ProximityFadeDistance = 2.5f,
                    Roughness = 1,
                },
            },
            ProcessMaterial = new ParticleProcessMaterial
            {
                EmissionShape = ParticleProcessMaterial.EmissionShapeEnum.Box,
                EmissionBoxExtents = new Vector3(15, 0.5f, 1.5f),
                // Up and away from the fall, downstream.
                Direction = new Vector3(0, 1, -0.45f),
                Spread = 30,
                InitialVelocityMin = 3,
                InitialVelocityMax = 6.5f,
                Gravity = new Vector3(0, -0.4f, 0),
                DampingMin = 0.3f,
                DampingMax = 0.7f,
                ScaleMin = 6,
                ScaleMax = 11,
                ScaleCurve = new CurveTexture { Curve = swell },
                AngleMin = 0,
                AngleMax = 360,
                ColorRamp = Effects.Ramp(new Color(0.9f, 0.93f, 0.95f, 0), new Color(0.9f, 0.93f, 0.95f, 0.42f), new Color(0.9f, 0.93f, 0.95f, 0), 0.25f),
            },
        };
    }

    /// <summary>
    /// A lava pool the scenarios set (the red moons' "lava"): mostly open melt with a little crust drifting on it, as
    /// the lava on the ground is drawn; null (it keeps its own picture) when the lava maps were not fetched.
    /// </summary>
    public static Material? Lava()
    {
        if (TerrainMaterials.LavaMaps is not { } maps)
            return null;
        var material = new ShaderMaterial { Shader = LavaShader.Value };
        material.SetShaderParameter("lava_maps", maps);
        material.SetShaderParameter("lava_noise", LavaNoise.Value);
        return material;
    }

    private static readonly Lazy<Texture2D> LavaNoise = new(() => ImageTexture.CreateFromImage(TerrainMaterials.WarpNoise()));

    private static readonly Lazy<Shader> LavaShader = new(() => new Shader
    {
        Code = $$"""
            shader_type spatial;
            uniform sampler2DArray lava_maps : source_color, filter_linear_mipmap, repeat_enable;
            uniform sampler2D lava_noise : filter_linear, repeat_enable;
            varying vec3 world_position;
            {{TerrainMaterials.LavaGlsl}}
            void vertex() {
                world_position = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
            }
            void fragment() {
                vec3 glow;
                // A lake: open melt with crust drifting on it.
                ALBEDO = lava_at(lava_maps, lava_noise, world_position, 0.6, TIME, glow);
                EMISSION = glow;
                ROUGHNESS = 0.8;
            }
            """,
    });

    private static readonly Lazy<Shader> OneSided = new(() => new Shader { Code = Code("cull_back", foliage: false) });
    private static readonly Lazy<Shader> TwoSided = new(() => new Shader { Code = Code("cull_disabled", foliage: false) });
    private static readonly Lazy<Shader> Foliage = new(() => new Shader { Code = Code("cull_disabled", foliage: true) });

    /// <summary>
    /// The scenery's shader: the glTF pictures; for plants, the top swaying in the weather's wind (the trunk's foot
    /// stays), each at its own pace by where it stands; for enlarged scans, the ground's rock picture laid over in
    /// world metres from three sides; for scattered stones, a share of the ground's colour (the instance colour).
    /// </summary>
    private static string Code(string cull, bool foliage) => $$"""
        shader_type spatial;
        render_mode {{cull}};
        uniform sampler2D albedo_tex : source_color, hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
        uniform vec4 albedo_colour : source_color = vec4(1.0);
        uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
        uniform bool use_normal = false;
        uniform sampler2D rough_tex : hint_default_white, filter_linear_mipmap, repeat_enable;
        uniform bool use_rough = false;
        uniform float roughness = 0.85;
        uniform sampler2D detail_tex : source_color, hint_default_white, filter_linear_mipmap, repeat_enable;
        // A plant's height in its own metres (0: it stands still); how much of the rock picture lies over a scan; how
        // much of the ground's colour (the instance colour) a scattered stone takes.
        uniform float model_height = 0.0;
        uniform float detail = 0.0;
        uniform float ground_tint = 0.0;
        global uniform vec2 weather_wind;
        varying vec3 world_position;
        varying vec3 world_normal;
        varying flat vec2 plant_at;

        void vertex() {
            plant_at = floor(MODEL_MATRIX[3].xz * 10.0);
            if (model_height > 0.0) {
                vec3 origin = MODEL_MATRIX[3].xyz;
                // As tall as it is drawn; the top moves so much per metre of that.
                float tall = model_height * length(MODEL_MATRIX[1].xyz);
                float sway = tall * {{SwayPerMetre.ToString(System.Globalization.CultureInfo.InvariantCulture)}};
                // The share of the height over the foot, squared, so the trunk bends rather than tilts.
                float up = clamp(((MODEL_MATRIX * vec4(VERTEX, 1.0)).y - origin.y) / tall, 0.0, 1.0);
                float strength = length(weather_wind);
                vec2 along = weather_wind / max(strength, 0.001);
                float phase = origin.x * 0.13 + origin.z * 0.11;
                float swing = sin(TIME * (0.8 + strength * 0.04) + phase) + 0.35 * sin(TIME * 2.1 + phase * 1.7 + VERTEX.x * 0.5);
                vec2 bend = (along * min(strength, 12.0) * 0.06 + vec2(0.8, 0.6) * swing * (0.35 + strength * 0.05)) * sway * up * up;
                VERTEX += inverse(mat3(MODEL_MATRIX)) * vec3(bend.x, 0.0, bend.y);
            }
            world_position = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
            world_normal = normalize(mat3(MODEL_MATRIX) * NORMAL);
        }

        void fragment() {
            vec4 picture = texture(albedo_tex, UV);
            vec3 colour = picture.rgb * albedo_colour.rgb;
            if (detail > 0.0) {
                // The rock picture from three sides, three metres to a repeat, against its own average (its smallest mipmap).
                vec3 w = pow(abs(world_normal), vec3(4.0));
                w /= w.x + w.y + w.z;
                vec3 p = world_position / 3.0;
                vec3 rock = texture(detail_tex, p.zy).rgb * w.x + texture(detail_tex, p.xz).rgb * w.y + texture(detail_tex, p.xy).rgb * w.z;
                vec3 average = textureLod(detail_tex, vec2(0.5), 12.0).rgb;
                float light = dot(rock, vec3(0.333)) / max(dot(average, vec3(0.333)), 0.02);
                colour *= mix(1.0, clamp(light, 0.3, 2.0), detail);
            }
            if (ground_tint > 0.0)
                colour *= mix(vec3(1.0), COLOR.rgb * 2.2, ground_tint);
            if (model_height > 0.0) {
                // How much light reaches a plant's points (their colour: dark in the depth of its crown), and each plant a
                // little greener or yellower, lighter or darker than the next.
                float open = min(COLOR.r, 1.0);
                float own = fract(sin(dot(plant_at, vec2(12.9898, 78.233))) * 43758.5453);
                float other = fract(own * 57.31);
                colour *= mix(0.55, 1.0, open) * mix(0.82, 1.12, other) * mix(vec3(0.98, 1.0, 0.80), vec3(1.22, 1.02, 0.66), own);
                AO = mix(0.35, 1.0, open);
                AO_LIGHT_AFFECT = 0.35;
            }
            ALBEDO = colour;
            if (use_normal)
                NORMAL_MAP = texture(normal_tex, UV).rgb;
            ROUGHNESS = use_rough ? texture(rough_tex, UV).g : roughness;
            {{(foliage ? FoliageFragment : "")}}
        }
        """;

    /// <summary>
    /// What a foliage card adds: cut out where its picture is clear (the cut lowered as the picture's mipmaps blur its
    /// edges far off, so the crowns do not thin out with distance), its normals out of the crown on both sides alike
    /// (both faces of a card belong to the same crown), and sunlight shining through its leaves.
    /// </summary>
    private const string FoliageFragment = """
            ALPHA = picture.a;
            #if CURRENT_RENDERER == RENDERER_COMPATIBILITY
            ALPHA_SCISSOR_THRESHOLD = 0.35; // OpenGL does not tell the mipmap, and the whole shader failed over it.
            #else
            ALPHA_SCISSOR_THRESHOLD = clamp(0.5 - textureQueryLod(albedo_tex, UV).x * 0.07, 0.2, 0.5);
            #endif
            // No ALPHA_ANTIALIASING_EDGE: see GroundScatter's blades.
            if (!FRONT_FACING)
                NORMAL = -NORMAL;
            // The sun shines through the leaves, yellower than they are, less in the depth of the crown.
            BACKLIGHT = colour * vec3(0.55, 0.52, 0.14) * mix(0.3, 1.0, min(COLOR.r, 1.0));
            SPECULAR = 0.22;
        """;
}
