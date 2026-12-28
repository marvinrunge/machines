using System.Text.Json;
using System.Text.Json.Nodes;
using Godot;
using Machines.Import.Model;
using Machines.Sim.Survival;

namespace Machines.Game;

/// <summary>
/// The HD machines' paint mixed as it is drawn (user 2026-12-22: "baue die dynamischen farben komplett ein"; the plan:
/// docs/HD-FARBEN-PLAN.md) instead of painted once for each race. Two maps say what lies where (renders/hd-parts/rad/zutaten.py
/// writes them, with the same sum in numpy):
/// <list type="bullet">
/// <item><c>lack</c>: R the coat's tone (dark, itself, light), G its shade (joints, baked shadow), B dirt, A how soon it wears off</item>
/// <item><c>maske</c>: R main colour, G second colour, B metal, A dust; the rest has the colour of <c>fest</c> in every race</item>
/// </list>
/// A race is a preset (<see cref="Presets"/>) in a material its machines share. A single machine may have colours of its own
/// and an age of its own (<see cref="Paint"/>): values of the instance, so it still shares the material.
/// </summary>
public static class LackShader
{
    /// <summary>A coat's colour in its dark patches, itself, and in its light ones; sRGB.</summary>
    public readonly record struct Coat(Vector3 Dark, Vector3 Base, Vector3 Light)
    {
        /// <summary>The coat of one freely picked colour, as the shader makes it for an instance's own.</summary>
        public static Coat Of(Color c) => Of(new Vector3(c.R, c.G, c.B));

        private static Coat Of(Vector3 c) => new(c * 0.58f, c, (c * 1.28f + Vector3.One * 0.035f).Clamp(Vector3.Zero, Vector3.One));
    }

    /// <summary>A machine's three colours, and the light of its lamps and energy fields (null: their own amber).</summary>
    public readonly record struct Scheme(Coat Main, Coat Second, Coat Metal, Color? Energy = null);

    // The dark metal, the same in every race, as the recolouring left it.
    private static readonly Coat Black = new(new(0.165f, 0.158f, 0.162f), new(0.300f, 0.295f, 0.300f), new(0.425f, 0.430f, 0.445f));

    /// <summary>The races' colours. The red ones are those of the painter (lack.py), the others what the recoloured pictures showed.</summary>
    public static readonly IReadOnlyDictionary<Race, Scheme> Defaults = new Dictionary<Race, Scheme>
    {
        [Race.Red] = new(
            new(new(0.435f, 0.070f, 0.080f), new(0.665f, 0.150f, 0.120f), new(0.800f, 0.245f, 0.150f)),
            new(new(0.640f, 0.365f, 0.110f), new(0.900f, 0.610f, 0.200f), new(0.960f, 0.740f, 0.330f)),
            Black),
        [Race.Blue] = new(
            new(new(0.094f, 0.192f, 0.443f), new(0.150f, 0.300f, 0.665f), new(0.255f, 0.425f, 0.830f)),
            new(new(0.500f, 0.080f, 0.070f), new(0.800f, 0.160f, 0.145f), new(0.860f, 0.300f, 0.250f)),
            Black),
        [Race.Green] = new(
            new(new(0.035f, 0.145f, 0.027f), new(0.060f, 0.235f, 0.045f), new(0.110f, 0.310f, 0.090f)),
            new(new(0.460f, 0.075f, 0.065f), new(0.740f, 0.150f, 0.140f), new(0.810f, 0.290f, 0.240f)),
            Black),
        [Race.Yellow] = new(
            new(new(0.450f, 0.384f, 0.094f), new(0.678f, 0.592f, 0.169f), new(0.850f, 0.745f, 0.250f)),
            new(new(0.045f, 0.090f, 0.230f), new(0.075f, 0.149f, 0.376f), new(0.160f, 0.250f, 0.500f)),
            Black),
    };

    /// <summary>The colours of one race that were set by hand (<see cref="RaceColours"/>); null: those of <see cref="Defaults"/>.</summary>
    public readonly record struct Picked(Color? Main, Color? Second, Color? Metal, Color? Energy)
    {
        public Scheme Over(Scheme scheme) => new(
            Main is { } m ? Coat.Of(m) : scheme.Main, Second is { } s ? Coat.Of(s) : scheme.Second, Metal is { } t ? Coat.Of(t) : scheme.Metal, Energy ?? scheme.Energy);
    }

    /// <summary>Where the colours set by hand are kept (user 2026-12-23: the races' colours preset in a test scene); MACHINES_RACE_COLOURS names another file.</summary>
    public static string PickedFile => System.Environment.GetEnvironmentVariable("MACHINES_RACE_COLOURS") is { Length: > 0 } file
        ? file : Path.Combine(Paths.Classic, "built", "race-colours.json");

    private static readonly Lazy<IReadOnlyDictionary<Race, Scheme>> Loaded = new(() =>
    {
        var picked = ReadPicked();
        return Defaults.ToDictionary(d => d.Key, d => picked.TryGetValue(d.Key, out var own) ? own.Over(d.Value) : d.Value);
    });

    /// <summary>The races' colours as the game shows them: <see cref="Defaults"/> with those set by hand over them, read once.</summary>
    public static IReadOnlyDictionary<Race, Scheme> Presets => Loaded.Value;

    /// <summary>How much the main and second colour shine, 0 (as the maps say) to 1 (fresh varnish), the same for every race;
    /// set in <see cref="RaceColours"/> (user 2026-12-23: the coloured parts "brauchen ein bisschen mehr Glanz").</summary>
    public static float Gloss => LoadedGloss.Value;

    private static readonly Lazy<float> LoadedGloss = new(ReadGloss);

    /// <summary>The shine set by hand; 0 without one.</summary>
    public static float ReadGloss()
    {
        try
        {
            return File.Exists(PickedFile) && JsonNode.Parse(File.ReadAllText(PickedFile))?["gloss"]?.GetValue<float>() is { } gloss ? Mathf.Clamp(gloss, 0, 1) : 0;
        }
        catch (Exception e) when (e is JsonException or IOException or InvalidOperationException)
        {
            return 0;
        }
    }

    /// <summary>The colours set by hand; empty without a file, or with one that cannot be read.</summary>
    public static Dictionary<Race, Picked> ReadPicked()
    {
        var picked = new Dictionary<Race, Picked>();
        if (!File.Exists(PickedFile))
            return picked;
        try
        {
            var races = JsonNode.Parse(File.ReadAllText(PickedFile));
            foreach (var race in Defaults.Keys)
                if (races?[race.ToString()] is { } own)
                    picked[race] = new(Read(own, "main"), Read(own, "second"), Read(own, "metal"), Read(own, "energy"));
        }
        catch (Exception e) when (e is JsonException or IOException or InvalidOperationException)
        {
            GD.PushWarning($"race colours: {PickedFile} cannot be read ({e.Message})");
            picked.Clear();
        }
        return picked;

        static Color? Read(JsonNode own, string name) => own[name]?.GetValue<string>() is { } html && Color.HtmlIsValid(html) ? Color.FromHtml(html) : null;
    }

    /// <summary>Keeps the colours and the shine set by hand for the next start.</summary>
    public static void WritePicked(IReadOnlyDictionary<Race, Picked> picked, float gloss)
    {
        var races = new JsonObject();
        foreach (var (race, own) in picked.OrderBy(p => p.Key))
        {
            var one = new JsonObject();
            foreach (var (name, colour) in new[] { ("main", own.Main), ("second", own.Second), ("metal", own.Metal), ("energy", own.Energy) })
                if (colour is { } c)
                    one[name] = "#" + c.ToHtml(false);
            if (one.Count > 0)
                races[race.ToString()] = one;
        }
        if (gloss > 0)
            races["gloss"] = Math.Round(gloss, 2);
        File.WriteAllText(PickedFile, races.ToJsonString(new JsonSerializerOptions { WriteIndented = true }) + "\n");
    }

    /// <summary>Puts a scheme (and a shine, null: as it is) into every material of this kind under <paramref name="root"/>, and so on all machines sharing them; returns how many meshes that were.</summary>
    public static int Recolour(Node root, Scheme scheme, float? gloss = null)
    {
        var meshes = 0;
        foreach (var mesh in root.FindChildren("*", nameof(MeshInstance3D), true, false).OfType<MeshInstance3D>().Select(i => i.Mesh).OfType<Mesh>())
        {
            var mixed = Enumerable.Range(0, mesh.GetSurfaceCount()).Select(mesh.SurfaceGetMaterial).Where(Is).Cast<ShaderMaterial>().ToList();
            foreach (var material in mixed)
            {
                Set(material, scheme);
                if (gloss is { } shine)
                    material.SetShaderParameter("coat_gloss", shine);
            }
            meshes += mixed.Count > 0 ? 1 : 0;
        }
        return meshes;
    }

    private static void Set(ShaderMaterial material, Scheme scheme)
    {
        foreach (var (name, coat) in new[] { ("main", scheme.Main), ("second", scheme.Second), ("metal", scheme.Metal) })
        {
            material.SetShaderParameter(name + "_dark", coat.Dark);
            material.SetShaderParameter(name + "_base", coat.Base);
            material.SetShaderParameter(name + "_light", coat.Light);
        }
        material.SetShaderParameter("energy_race", scheme.Energy is { } e ? new Vector4(e.R, e.G, e.B, 1) : Vector4.Zero);
    }

    private static readonly StringName LackMap = "lack", MainOwn = "main_own", SecondOwn = "second_own", MetalOwn = "metal_own", EnergyOwn = "energy_own", Glow = "glow", Age = "wear";

    private static bool _bounceMade;

    /// <summary>
    /// The light the sunlit ground throws back onto the machines and buildings, for all of them at once (user 2026-12-24: "Warum
    /// sind alle Modelle auf dem Wüstenplaneten scheinbar so dunkel?"): a wall takes half of it, an underside all of it, a roof none.
    /// Black where no sun shines on the ground; see <see cref="PlanetLook"/>, which sets it as the day goes.
    /// </summary>
    public static Color Bounce
    {
        set
        {
            EnsureBounce();
            RenderingServer.GlobalShaderParameterSet("ground_bounce", new Vector3(value.R, value.G, value.B));
        }
    }

    // Added once, before the first shader that reads it is made.
    private static void EnsureBounce()
    {
        if (_bounceMade)
            return;
        _bounceMade = true;
        RenderingServer.GlobalShaderParameterAdd("ground_bounce", RenderingServer.GlobalShaderParameterType.Vec3, Vector3.Zero);
    }

    /// <summary>A camouflage pattern on the main colour, for trying them out: MACHINES_CAMO=1 blotches, 2 splinters, 3 pixels, 4 stripes, 5 hexagons.</summary>
    private static readonly int Trial = int.TryParse(System.Environment.GetEnvironmentVariable("MACHINES_CAMO"), out var camo) ? camo : 0;

    private static readonly Lazy<Shader> BothSides = new(() => new Shader { Code = Code("cull_disabled") });
    private static readonly Lazy<Shader> FrontSide = new(() => new Shader { Code = Code("cull_back") });

    /// <summary>The maps a part names; <c>Emission</c> is left out where nothing glows.</summary>
    public readonly record struct Maps(Texture2D Lack, Texture2D Mask, Texture2D Fixed, Texture2D? Normal, Texture2D? Orm, Texture2D? Emission);

    /// <summary>The material of a part in a race's preset; its roughness and reflection are read as the painted HD maps are.
    /// <paramref name="ownGlow"/>: its light says what a weapon fires and keeps its colour, even where that is red or amber.</summary>
    public static ShaderMaterial Make(Maps maps, Race race, float roughness, float specular, float normalScale, float emissionEnergy, bool ownGlow = false, float glossShare = 1, BuildingColours.Walls? walls = null, Texture2D? emblems = null)
    {
        EnsureBounce();
        var material = new ShaderMaterial { Shader = BothSides.Value };
        material.SetShaderParameter(LackMap, maps.Lack);
        material.SetShaderParameter("maske", maps.Mask);
        material.SetShaderParameter("fest", maps.Fixed);
        if (maps.Normal is { } normal)
            material.SetShaderParameter("normal_map", normal);
        if (maps.Orm is { } orm)
            material.SetShaderParameter("orm", orm);
        if (maps.Emission is { } emission)
            material.SetShaderParameter("emission_map", emission);
        material.SetShaderParameter("emission_energy", maps.Emission is null ? 0 : emissionEnergy);
        material.SetShaderParameter("own_glow", ownGlow);
        material.SetShaderParameter("rough_scale", roughness);
        material.SetShaderParameter("specular", specular);
        material.SetShaderParameter("normal_scale", normalScale);
        material.SetShaderParameter("coat_gloss", Gloss);
        material.SetShaderParameter("camo", (float)Trial);
        material.SetShaderParameter("gloss_share", glossShare);
        if (emblems is not null)
            material.SetShaderParameter("emblems", emblems);
        material.SetShaderParameter("emblem_race", (float)(int)race);
        Set(material, Presets[race]);
        if (walls is not { } own)
            return material;
        // One of a building, whose race may paint walls and plates its own way.
        if (own.Main is { } main)
            Set(material, Presets[race] with { Main = Coat.Of(main) });
        if (own.Sand is { } sand)
            material.SetShaderParameter("sand_race", new Vector4(sand.R, sand.G, sand.B, 1));
        if (own.Slate is { } slate)
            material.SetShaderParameter("slate_race", new Vector4(slate.R, slate.G, slate.B, 1));
        return material;
    }

    /// <summary>Whether a material is one of these.</summary>
    public static bool Is(Material? material) => material is ShaderMaterial { Shader: { } shader }
        && ((BothSides.IsValueCreated && shader == BothSides.Value) || (FrontSide.IsValueCreated && shader == FrontSide.Value));

    /// <summary>The same material drawn from the front alone.</summary>
    public static ShaderMaterial FrontOnly(ShaderMaterial material)
    {
        var front = (ShaderMaterial)material.Duplicate();
        front.Shader = FrontSide.Value;
        return front;
    }

    /// <summary>Whether anything under <paramref name="root"/> is painted so.</summary>
    public static bool Paints(Node root) => root.FindChildren("*", nameof(MeshInstance3D), true, false).OfType<MeshInstance3D>()
        .Any(i => i.Mesh is { } mesh && Enumerable.Range(0, mesh.GetSurfaceCount()).Any(s => Is(mesh.SurfaceGetMaterial(s))));

    /// <summary>
    /// Gives everything painted so under <paramref name="root"/> its own colours (null: its race's) and age (0 straight from
    /// the factory, 1 long in use); returns how many meshes that were. <paramref name="energy"/> is the light of the lamps and
    /// energy fields (null: their own amber), <paramref name="glow"/> how strongly they shine; a weapon's green or blue core
    /// says what it fires and keeps its colour.
    /// </summary>
    public static int Paint(Node root, Color? main, Color? second, Color? metal, float age, Color? energy = null, float glow = 1, float wreck = 0, int camo = 0)
    {
        var painted = 0;
        foreach (var instance in root.FindChildren("*", nameof(MeshInstance3D), true, false).OfType<MeshInstance3D>())
        {
            if (instance.Mesh is not { } mesh || !Enumerable.Range(0, mesh.GetSurfaceCount()).Any(s => Is(mesh.SurfaceGetMaterial(s))))
                continue;
            instance.SetInstanceShaderParameter(MainOwn, Own(main));
            instance.SetInstanceShaderParameter(SecondOwn, Own(second));
            instance.SetInstanceShaderParameter(MetalOwn, Own(metal));
            instance.SetInstanceShaderParameter(EnergyOwn, Own(energy));
            instance.SetInstanceShaderParameter(Glow, glow);
            instance.SetInstanceShaderParameter(Age, Packed(age, wreck, 0) + camo * Pattern);
            painted++;
        }
        return painted;

        // No alpha says "the race's".
        static Vector4 Own(Color? c) => c is { } own ? new Vector4(own.R, own.G, own.B, 1) : Vector4.Zero;
    }

    /// <summary>How worn a machine or building comes out of the factory, 0 to 1 (user 2026-12-24: "ganz am Anfang sollte sie geringer sein").</summary>
    public const float FreshAge = 0.3f;

    /// <summary>
    /// Wears everything painted so under <paramref name="root"/> as far as <paramref name="age"/> says, its colours left alone.
    /// <paramref name="wreck"/> goes on where age ends, 0 whole to 1 all but lost (user 2026-12-25: "dass wirklich richtig kaputt
    /// aussehen"): rust, soot, burns, shot holes, dents and failing lamps. <paramref name="seed"/> says where they lie.
    /// </summary>
    public static void Wear(Node root, float age, float wreck = 0, int seed = 0, bool building = false)
    {
        var packed = Packed(age, wreck, seed, building);
        foreach (var instance in root.FindChildren("*", nameof(MeshInstance3D), true, false).OfType<MeshInstance3D>())
            if (Covers(instance))
            {
                // The hero's pattern (Paint) stays.
                var had = instance.GetInstanceShaderParameter(Age);
                var camo = had.VariantType == Variant.Type.Float ? Mathf.Floor(had.AsSingle() / Pattern) * Pattern : 0;
                instance.SetInstanceShaderParameter(Age, packed + camo);
            }
    }

    /// <summary>Whether this paint is on any of its surfaces.</summary>
    public static bool Covers(MeshInstance3D instance) =>
        instance.Mesh is { } mesh && Enumerable.Range(0, mesh.GetSurfaceCount()).Any(s => Is(mesh.SurfaceGetMaterial(s)));

    // All in one number, since the shader has all sixteen values an instance may have: age, 2 for each twentieth of the
    // wreck, 64 for each of 64 seeds, 4096 for a building, whose damage is larger and less sooty, 8192 for each of the patterns.
    private const float Pattern = 8192;

    private static float Packed(float age, float wreck, int seed, bool building = false) =>
        Mathf.Clamp(age, 0, 1) + 2 * Mathf.RoundToInt(Mathf.Clamp(wreck, 0, 1) * 20) + 64 * (seed & 63) + (building ? 4096 : 0);

    /// <summary>Gives a hero's model the colours its player gave it; null is its race's.</summary>
    public static int Paint(Node root, HeroPaint? paint)
    {
        paint = HeroPaint.Kept(paint);
        return Paint(root, Of(paint?.Main), Of(paint?.Second), Of(paint?.Metal), ActorView.Weathered ? 1 : FreshAge, Of(paint?.Energy), camo: paint?.Camo ?? 0);

        static Color? Of(string? html) => html is null ? null : Color.FromHtml(html);
    }

    // Paint on beaten sheet metal (user 2026-12-23: a drawing looked "so metallisch", ours "so plastisch"; "Ja, für alle Maschinen und
    // Gebäude"): calm coats without clouds, dark patches with ragged borders, a bright line along every edge.
    private static string Code(string cull) => $$"""
        shader_type spatial;
        render_mode {{cull}};

        global uniform vec3 ground_bounce;
        uniform sampler2D lack : filter_linear_mipmap_anisotropic;
        uniform sampler2D maske : hint_default_black, filter_linear_mipmap_anisotropic;
        uniform sampler2D fest : hint_default_black, filter_linear_mipmap;
        uniform sampler2D normal_map : hint_normal, filter_linear_mipmap_anisotropic;
        uniform sampler2D orm : filter_linear_mipmap_anisotropic;
        uniform sampler2D emission_map : source_color, hint_default_black, filter_linear_mipmap;
        uniform float emission_energy = 0.0;
        uniform bool own_glow = false;
        uniform float rough_scale = 1.0;
        uniform float specular = 0.5;
        uniform float normal_scale = 1.0;
        uniform float coat_gloss = 0.0;
        uniform float camo = 0.0;  // the pattern on the main colour, 0 none
        uniform float gloss_share = 1.0;  // of the picked gloss, that this part takes
        // sRGB as they are: the paint is mixed as the painter mixed it and turned to light at the end.
        uniform vec3 main_dark; uniform vec3 main_base; uniform vec3 main_light;
        uniform vec3 second_dark; uniform vec3 second_base; uniform vec3 second_light;
        uniform vec3 metal_dark; uniform vec3 metal_base; uniform vec3 metal_light;
        uniform vec4 energy_race = vec4(0.0);  // alpha 0: the maps' amber
        uniform vec4 sand_race = vec4(0.0);  // a building's sand and slate plates; alpha 0: as the maps have them
        uniform vec4 slate_race = vec4(0.0);
        // One machine's own colours (alpha 0: its race's) and age.
        instance uniform vec4 main_own = vec4(0.0);
        instance uniform vec4 second_own = vec4(0.0);
        instance uniform vec4 metal_own = vec4(0.0);
        instance uniform vec4 energy_own = vec4(0.0);
        instance uniform float glow = 1.0;
        instance uniform float wear = 1.0;  // age, wreck and seed, see Packed
        // The race's emblems (Emblems.cs): which signs, 0 none, and where they lie in the part's own space.
        uniform sampler2D emblems : hint_default_transparent, filter_linear_mipmap_anisotropic, repeat_disable;
        uniform float emblem_race = 0.0;
        instance uniform vec4 emblem_signs = vec4(0.0);
        instance uniform vec4 emblem1_across = vec4(0.0);
        instance uniform vec4 emblem1_up = vec4(0.0);
        instance uniform vec4 emblem1_out = vec4(0.0);
        instance uniform vec4 emblem2_across = vec4(0.0);
        instance uniform vec4 emblem2_up = vec4(0.0);
        instance uniform vec4 emblem2_out = vec4(0.0);
        instance uniform vec4 emblem3_across = vec4(0.0);
        instance uniform vec4 emblem3_up = vec4(0.0);
        instance uniform vec4 emblem3_out = vec4(0.0);
        varying vec3 spot;
        varying vec3 facing;

        const vec3 DIRT = vec3(0.150, 0.092, 0.060);
        const vec3 DUST = vec3(0.300, 0.225, 0.131);

        vec3 coat(vec3 dark, vec3 base, vec3 light, vec4 own, float tone) {
            if (own.a > 0.5) {
                base = own.rgb;
                dark = base * 0.58;
                light = min(base * 1.28 + 0.035, vec3(1.0));
            }
            return tone > 0.0 ? mix(base, light, tone) : mix(base, dark, -tone);
        }

        vec3 to_light(vec3 c) {
            return mix(pow((c + 0.055) / 1.055, vec3(2.4)), c / 12.92, lessThan(c, vec3(0.04045)));
        }

        // The paint with a sign on it, where the surface lies under the sign and faces its way.
        vec3 sprayed(vec3 c, vec3 here, vec3 way, float tone, float sign_, vec4 across, vec4 up, vec4 away) {
            vec4 h = vec4(here, 1.0);
            vec2 p = vec2(dot(across, h), dot(up, h));
            vec2 px = dFdx(p);
            vec2 py = dFdy(p);
            if (sign_ < 0.5 || abs(p.x) > 1.0 || abs(p.y) > 1.0 || abs(dot(away, h)) > 0.4 || dot(normalize(away.xyz), way) < 0.45) {
                return c;
            }
            vec2 cell = vec2(0.125, -1.0 / 12.0);
            vec4 s = textureGrad(emblems, vec2((emblem_race + 0.5) * 0.25, (sign_ - 0.5) / 6.0) + p * cell, px * cell, py * cell);
            return mix(c, s.rgb * mix(0.82, 1.0, tone), s.a * 0.96);
        }

        float hash(vec3 p) {
            p = fract(p * 0.3183099 + 0.1) * 17.0;
            return fract(p.x * p.y * p.z * (p.x + p.y + p.z));
        }

        float noise(vec3 p) {
            vec3 i = floor(p);
            vec3 f = fract(p);
            f = f * f * (3.0 - 2.0 * f);
            return mix(mix(mix(hash(i), hash(i + vec3(1, 0, 0)), f.x), mix(hash(i + vec3(0, 1, 0)), hash(i + vec3(1, 1, 0)), f.x), f.y),
                mix(mix(hash(i + vec3(0, 0, 1)), hash(i + vec3(1, 0, 1)), f.x), mix(hash(i + vec3(0, 1, 1)), hash(i + vec3(1, 1, 1)), f.x), f.y), f.z);
        }

        // The mark of a hit in this square of a plate's plane: xy from its middle, z its size, w whether there is one.
        vec4 hit(vec2 q, float cell, float seed, float share) {
            vec2 i = floor(q / cell);
            vec3 k = vec3(i, seed + cell * 7.0);
            vec2 middle = (i + 0.30 + 0.40 * vec2(hash(k + 3.7), hash(k + 9.1))) * cell;
            return vec4(q - middle, mix(0.5, 1.0, hash(k + 5.3)), step(hash(k + 1.9), share));
        }

        // Camouflage out of the main colour itself, so that a race is still told by it: its own tone, a dark and a dusty one.
        // The patterns lie in the plane a plate mostly faces; blotches and stripes run on round the corners.
        vec3 camouflage(vec3 c, vec3 at, vec3 way, float kind) {
            vec3 dark = c * 0.40 + vec3(0.012);
            at *= 1.9;
            vec3 dusty = mix(c, vec3(0.60, 0.55, 0.46) * (0.45 + 0.9 * max(c.r, max(c.g, c.b))), 0.55);
            vec3 most = abs(way);
            vec2 q = most.x > most.y && most.x > most.z ? at.zy : most.y > most.z ? at.xz : at.xy;
            float a;
            float b;
            if (kind < 1.5) {
                a = noise(at * 0.95) * 0.72 + noise(at * 2.7) * 0.28;
                b = noise(at * 0.85 + 31.0) * 0.72 + noise(at * 2.5 + 7.0) * 0.28;
            } else if (kind < 2.5) {
                // Long shards: which side of a few crossing lines a spot lies on.
                a = 0.0;
                b = 0.0;
                for (int i = 0; i < 2; i++) {
                    float turn = i == 0 ? 0.46 : 2.05;
                    vec2 r = mat2(vec2(cos(turn), sin(turn)), vec2(-sin(turn), cos(turn))) * q / vec2(2.3, 0.95) + float(i) * 13.7;
                    vec2 cell = floor(r);
                    vec2 f = fract(r);
                    float half_ = step(f.x * (0.6 + 0.8 * hash(vec3(cell, 3.0))) + 0.15, f.y);
                    float h = hash(vec3(cell, half_ + 5.0 * float(i)));
                    if (i == 0) { a = h; } else { b = h; }
                }
                a = a * 0.45 + 0.29;
                b = b * 0.45 + 0.27;
            } else if (kind < 3.5) {
                vec3 k = vec3(floor(q / 0.21), dot(sign(way), step(vec3(0.57), most)) * 9.0);
                a = noise(k * vec3(0.19, 0.27, 1.0)) * 0.70 + noise(k * vec3(0.45, 0.60, 1.0) + 5.0) * 0.18 + hash(k) * 0.12;
                b = noise(k * vec3(0.17, 0.25, 1.0) + 40.0) * 0.70 + noise(k * vec3(0.45, 0.60, 1.0) + 60.0) * 0.18 + hash(k + 9.0) * 0.12;
            } else if (kind < 4.5) {
                vec3 bent = at + vec3(0.0, 0.9, 0.0) * (noise(at * 0.9) - 0.5) + 0.35 * (noise(at * 2.3) - 0.5);
                float tiger = sin((bent.y * 1.5 + (bent.x + bent.z) * 0.55) * 5.2) * 0.5 + 0.5;
                a = 0.30 + 0.40 * tiger * (0.45 + 0.9 * noise(at * vec3(0.8, 1.6, 0.8) + 3.0));
                b = noise(at * 0.8 + 31.0);
            } else {
                vec2 s = vec2(1.0, 1.7320508);
                vec2 u = q / 0.50;
                vec4 cells = floor(vec4(u, u - vec2(0.5, 1.0)) / s.xyxy) + 0.5;
                vec4 h = vec4(u - cells.xy * s, u - (cells.zw + 0.5) * s);
                bool nearer = dot(h.xy, h.xy) < dot(h.zw, h.zw);
                vec2 middle = nearer ? cells.xy : cells.zw + 0.5;
                vec2 f = abs(nearer ? h.xy : h.zw);
                float edge = 0.5 - max(dot(f, s * 0.5), f.x);
                a = noise(vec3(middle * 0.42, 1.0)) * 0.8 + hash(vec3(middle, 2.0)) * 0.2;
                b = noise(vec3(middle * 0.36, 17.0)) * 0.8 + hash(vec3(middle, 8.0)) * 0.2;
                c = mix(c * 0.72, c, smoothstep(0.015, 0.05, edge));
            }
            float soft = max(fwidth(a), 0.004);
            float soft_b = max(fwidth(b), 0.004);
            if (kind > 1.5 && kind < 3.5 || kind > 4.5) {
                soft = 0.001;
                soft_b = 0.001;
            }
            c = mix(c, dusty, smoothstep(0.535 - soft_b, 0.535 + soft_b, b));
            return mix(c, dark, smoothstep(0.520 - soft, 0.520 + soft, a));
        }

        void vertex() {
            spot = VERTEX;
            facing = NORMAL;
        }

        void fragment() {
            vec4 l = texture(lack, UV);
            vec4 m = texture(maske, UV);
            float age = mod(wear, 2.0);
            float wreck = floor(mod(wear, 64.0) * 0.5) * 0.05;
            float seed = floor(mod(wear, 4096.0) / 64.0);
            float building = step(4096.0, mod(wear, 8192.0));
            float pattern = max(camo, floor(wear / 8192.0));
            vec3 place = spot * mix(1.0, 0.36, building);
            float a = (l.r * 2.0 - 1.0) * 0.28 * mix(0.4, 1.0, age);
            // Lamps and energy fields are amber in the maps; the green and blue of weapons is no energy of the machine,
            // nor is the red or amber of one marked own_glow.
            vec3 shine = texture(emission_map, UV).rgb;
            float bright = max(shine.r, max(shine.g, shine.b));
            float amber = emission_energy > 0.0 && !own_glow ? smoothstep(0.01, 0.06, bright) * step(shine.g, shine.r * 0.9) * step(shine.b, shine.g * 0.9) : 0.0;
            vec3 ground = texture(fest, UV).rgb;
            // The maps know a building's two plates by their hue: sand is (1, 0.79, 0.52), slate the only bluish grey.
            vec2 hue = ground.gb / max(ground.r, 0.01);
            float plate = smoothstep(0.12, 0.25, ground.r) * clamp(1.0 - m.r - m.g - m.b, 0.0, 1.0);
            float sand = plate * (1.0 - smoothstep(0.09, 0.15, abs(hue.x - 0.79))) * (1.0 - smoothstep(0.12, 0.20, abs(hue.y - 0.52)));
            float slate = plate * smoothstep(1.02, 1.06, hue.y);
            float grey = ground.r;
            ground = mix(ground, min(sand_race.rgb * clamp(grey / 0.62, 0.0, 1.15), vec3(1.0)), sand * sand_race.a);
            ground = mix(ground, min(slate_race.rgb * clamp(grey / 0.42, 0.0, 1.15), vec3(1.0)), slate * slate_race.a);
            vec4 energy = energy_own.a > 0.5 ? energy_own : energy_race;
            if (energy.a > 0.5) {
                ground = mix(ground, energy.rgb * 0.4, amber);
                shine = mix(shine, to_light(energy.rgb) * bright, amber);
            }
            shine *= mix(1.0, glow, amber);
            if (wreck > 0.0) {
                // Some lamps are dead, others fail and catch again; a weapon's own light stays.
                float lamp = hash(floor(spot * 0.8 + 0.5) + seed * 1.7);
                float fails = step(lamp, wreck * 0.9);
                float lit = lamp < wreck * 0.4 ? 0.0 : mix(0.12, 1.0, smoothstep(0.40, 0.48, noise(vec3(TIME * 7.0, lamp * 91.0, seed))));
                shine *= mix(1.0, lit, fails * amber);
                ground *= mix(1.0, 0.45 + 0.55 * lit, fails * amber);
            }
            float rest = clamp(1.0 - m.r - m.g - m.b, 0.0, 1.0);
            vec3 first = coat(main_dark, main_base, main_light, main_own, a);
            if (pattern > 0.5) {
                first = camouflage(first, place, normalize(facing), pattern);
            }
            vec3 c = first * m.r
                + coat(second_dark, second_base, second_light, second_own, a) * m.g
                + coat(metal_dark, metal_base, metal_light, metal_own, a) * m.b
                + ground * (1.0 + 0.28 * max(a, 0.0) - 0.42 * max(-a, 0.0)) * rest;
            if (emblem_signs.x > 0.5) {
                vec3 way = normalize(facing);
                c = sprayed(c, spot, way, l.r, emblem_signs.x, emblem1_across, emblem1_up, emblem1_out);
                c = sprayed(c, spot, way, l.r, emblem_signs.y, emblem2_across, emblem2_up, emblem2_out);
                c = sprayed(c, spot, way, l.r, emblem_signs.z, emblem3_across, emblem3_up, emblem3_out);
            }
            c = mix(c, DIRT, l.b * mix(0.25, 1.0, age));
            c = mix(c, DUST, m.a * age);
            // The field falls with the age left: what wears first (edges, corners) shows first.
            float w = l.a * 1.3 - 0.62 * (1.0 - age) + 0.10 * wreck;
            float chip = smoothstep(0.625, 0.675, w);
            float solid = clamp(m.r + m.g + m.b + (sand + slate) * (1.0 - amber), 0.0, 1.0);
            float n = noise(spot * 1.7) * 0.5 + noise(spot * 5.3) * 0.27 + noise(spot * 15.0) * 0.15 + noise(spot * 41.0) * 0.08;
            float brushed = noise(spot * vec3(5.0, 90.0, 90.0)) * 0.5 + noise(spot * vec3(90.0, 7.0, 90.0)) * 0.5;
            // The coat is nearly even.
            c *= mix(1.0, 0.95 + 0.10 * (n - 0.5), clamp(m.r + m.g, 0.0, 1.0));
            // Paint burnt and rubbed down to the dark ground, most at the edges and where the clouds were dark.
            float f = (n - 0.5) * 1.5 + (0.5 - l.r) * 0.42 + smoothstep(0.02, 0.4, w) * 0.40;
            float patch = smoothstep(0.185, 0.22, f) * solid * age;
            float thin = smoothstep(0.02, 0.24, f) * solid * age;
            vec3 paint = mix(c, c * 0.70, 0.55 * thin);
            paint = mix(paint, c * 0.30 + vec3(0.085, 0.062, 0.058), 0.82 * patch);
            vec3 bare = mix(c * (0.86 + 0.28 * brushed), c * 0.62, 0.6 * patch);
            // The bevel of every edge, rubbed bright: a line that breaks off here and there and widens into flakes.
            float line = smoothstep(0.31, 0.43, w + (n - 0.5) * 0.62) * solid;
            chip = max(chip * 0.7, line);
            vec3 steel = vec3(0.60, 0.59, 0.61) * (0.72 + 0.5 * brushed);
            paint = mix(paint, steel, 0.80 * line);
            bare = mix(bare, steel * 1.12, 0.72 * line);
            c = clamp(mix(paint, bare, m.b) * l.g, 0.0, 1.0) * COLOR.rgb;
            float dull = 0.0;  // rust, soot and burns: no shine
            float open = 0.0;  // the raw metal round a hole
            if (wreck > 0.0) {
                float plain = 1.0 - smoothstep(0.02, 0.10, bright);
                vec3 there = place + seed * vec3(3.1, 1.7, 5.3);
                // Rust eats in from the worn edges and runs down the plates.
                float rusty = noise(there * 2.1) * 0.40 + noise(there * 8.0) * 0.25 + noise(there * vec3(12.0, 1.4, 12.0)) * 0.35
                    + smoothstep(0.05, 0.5, w) * 0.16;
                float rust = smoothstep(0.80, 0.89, rusty + 0.25 * wreck) * plain * smoothstep(0.0, 0.3, wreck);
                float grain = noise(there * 27.0) * 0.6 + noise(there * 70.0) * 0.4;
                c = mix(c, mix(vec3(0.17, 0.075, 0.045), vec3(0.53, 0.25, 0.10), grain) * (0.45 + 0.55 * l.g), 0.88 * rust);
                // Soot in wide clouds.
                float soot = smoothstep(0.66, 0.86, noise(there * 0.8) * 0.65 + noise(there * 3.0) * 0.35 + 0.19 * wreck) * plain;
                // Hits lie in the plane a plate mostly faces, so they are round on it.
                vec3 way = normalize(facing);
                vec3 most = abs(way);
                vec3 across = most.x > most.y && most.x > most.z ? vec3(0.0, 0.0, 1.0) : vec3(1.0, 0.0, 0.0);
                vec3 along = most.y >= most.x && most.y >= most.z ? vec3(0.0, 0.0, 1.0) : vec3(0.0, 1.0, 0.0);
                vec2 q = vec2(dot(place, across), dot(place, along)) + sign(dot(way, cross(across, along))) * 17.3;
                vec4 burn = hit(q, 1.7, seed, 0.75 * wreck);
                float b = length(burn.xy) / (0.62 * burn.z) + (n - 0.5) * 1.1;
                float burnt = burn.w * (1.0 - smoothstep(0.30, 1.0, b)) * plain;
                vec4 shot = hit(q, 0.80, seed + 11.0, 0.65 * wreck);
                float from = length(shot.xy);
                float d = from / (0.125 * shot.z * shot.z + 0.015) + (noise(place * 34.0) - 0.5) * 0.7;
                float inside = shot.w * (1.0 - smoothstep(0.85, 1.05, d)) * plain;
                float lip = shot.w * smoothstep(0.85, 1.05, d) * (1.0 - smoothstep(1.35, 1.75, d)) * plain;
                float halo = shot.w * (1.0 - smoothstep(1.2, 2.5, d)) * plain;
                float black = max(max(soot * mix(0.62, 0.38, building), burnt * mix(0.92, 0.75, building)), halo * 0.75);
                c = mix(c, vec3(0.045, 0.040, 0.038) + 0.03 * grain, black);
                c = mix(c, vec3(0.62, 0.60, 0.60) * (0.7 + 0.5 * grain), 0.85 * lip);
                c = mix(c, vec3(0.008), inside);
                dull = max(max(rust, black), inside) * (1.0 - lip);
                open = lip;
                // Dents, and the lip of a hole beaten inwards.
                vec2 e = vec2(0.12, 0.0);
                vec3 at = there * 1.5;
                vec3 bent = (vec3(noise(at + e.xyy), noise(at + e.yxy), noise(at + e.yyx)) - noise(at)) / 0.12 * 0.45 * wreck;
                bent -= (across * shot.x + along * shot.y) / max(from, 0.001) * (lip * 0.9);
                NORMAL = normalize(NORMAL + (VIEW_MATRIX * MODEL_MATRIX * vec4(bent, 0.0)).xyz);
            }
            ALBEDO = to_light(c);

            vec3 r = texture(orm, UV).rgb;
            float painted = 1.0 - m.b;
            ROUGHNESS = clamp((r.g + 0.06 * chip * painted) * rough_scale, 0.0, 1.0);
            METALLIC = mix(r.b, 0.6, chip * painted * step(r.b, 0.6));
            // The coloured coats' varnish: none on dirt, dust and bare metal.
            float varnish = coat_gloss * gloss_share * clamp(m.r + m.g, 0.0, 1.0) * (1.0 - chip) * (1.0 - 0.8 * clamp(l.b + m.a, 0.0, 1.0) * age);
            ROUGHNESS *= 1.0 - 0.6 * varnish;
            // Partly as a metal, which mirrors in its own colour: a clear varnish only mirrored the grey sky and looked milky.
            METALLIC = max(METALLIC, 0.6 * varnish);
            ROUGHNESS = clamp(ROUGHNESS * mix(0.86, 1.14, brushed) + 0.22 * patch * (1.0 - line), 0.05, 1.0);
            ROUGHNESS = mix(ROUGHNESS, 0.30 + 0.18 * brushed, line);
            METALLIC = mix(METALLIC * (1.0 - 0.5 * patch * painted), 0.85, line);
            ROUGHNESS = mix(mix(ROUGHNESS, 0.94, dull), 0.34, open);
            METALLIC = mix(METALLIC * (1.0 - 0.92 * dull), 0.85, open);
            NORMAL_MAP = texture(normal_map, UV).rgb;
            NORMAL_MAP_DEPTH = normal_scale;
            // What the ground throws back, for which the engine has no light of its own: more the farther a face looks down.
            float down = 0.5 - 0.5 * (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).y;
            EMISSION = shine * emission_energy + ALBEDO * ground_bounce * down;
        }
        """;
}
