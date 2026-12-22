using Godot;
using Machines.Import.Model;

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

    /// <summary>A machine's three colours.</summary>
    public readonly record struct Scheme(Coat Main, Coat Second, Coat Metal);

    // The dark metal, the same in every race, as the recolouring left it.
    private static readonly Coat Black = new(new(0.165f, 0.158f, 0.162f), new(0.300f, 0.295f, 0.300f), new(0.425f, 0.430f, 0.445f));

    /// <summary>The races' colours. The red ones are those of the painter (lack.py), the others what the recoloured pictures showed.</summary>
    public static readonly IReadOnlyDictionary<Race, Scheme> Presets = new Dictionary<Race, Scheme>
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

    private static readonly StringName LackMap = "lack", MainOwn = "main_own", SecondOwn = "second_own", MetalOwn = "metal_own", Age = "age";

    private static readonly Lazy<Shader> BothSides = new(() => new Shader { Code = Code("cull_disabled") });
    private static readonly Lazy<Shader> FrontSide = new(() => new Shader { Code = Code("cull_back") });

    /// <summary>The maps a part names; <c>Emission</c> is left out where nothing glows.</summary>
    public readonly record struct Maps(Texture2D Lack, Texture2D Mask, Texture2D Fixed, Texture2D? Normal, Texture2D? Orm, Texture2D? Emission);

    /// <summary>The material of a part in a race's preset; its roughness and reflection are read as the painted HD maps are.</summary>
    public static ShaderMaterial Make(Maps maps, Race race, float roughness, float specular, float normalScale, float emissionEnergy)
    {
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
        material.SetShaderParameter("rough_scale", roughness);
        material.SetShaderParameter("specular", specular);
        material.SetShaderParameter("normal_scale", normalScale);
        var scheme = Presets[race];
        foreach (var (name, coat) in new[] { ("main", scheme.Main), ("second", scheme.Second), ("metal", scheme.Metal) })
        {
            material.SetShaderParameter(name + "_dark", coat.Dark);
            material.SetShaderParameter(name + "_base", coat.Base);
            material.SetShaderParameter(name + "_light", coat.Light);
        }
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
    /// the factory, 1 long in use); returns how many meshes that were.
    /// </summary>
    public static int Paint(Node root, Color? main, Color? second, Color? metal, float age)
    {
        var painted = 0;
        foreach (var instance in root.FindChildren("*", nameof(MeshInstance3D), true, false).OfType<MeshInstance3D>())
        {
            if (instance.Mesh is not { } mesh || !Enumerable.Range(0, mesh.GetSurfaceCount()).Any(s => Is(mesh.SurfaceGetMaterial(s))))
                continue;
            instance.SetInstanceShaderParameter(MainOwn, Own(main));
            instance.SetInstanceShaderParameter(SecondOwn, Own(second));
            instance.SetInstanceShaderParameter(MetalOwn, Own(metal));
            instance.SetInstanceShaderParameter(Age, age);
            painted++;
        }
        return painted;

        // No alpha says "the race's".
        static Vector4 Own(Color? c) => c is { } own ? new Vector4(own.R, own.G, own.B, 1) : Vector4.Zero;
    }

    private static string Code(string cull) => $$"""
        shader_type spatial;
        render_mode {{cull}};

        uniform sampler2D lack : filter_linear_mipmap_anisotropic;
        uniform sampler2D maske : hint_default_black, filter_linear_mipmap_anisotropic;
        uniform sampler2D fest : hint_default_black, filter_linear_mipmap;
        uniform sampler2D normal_map : hint_normal, filter_linear_mipmap_anisotropic;
        uniform sampler2D orm : filter_linear_mipmap_anisotropic;
        uniform sampler2D emission_map : source_color, hint_default_black, filter_linear_mipmap;
        uniform float emission_energy = 0.0;
        uniform float rough_scale = 1.0;
        uniform float specular = 0.5;
        uniform float normal_scale = 1.0;
        // sRGB as they are: the paint is mixed as the painter mixed it and turned to light at the end.
        uniform vec3 main_dark; uniform vec3 main_base; uniform vec3 main_light;
        uniform vec3 second_dark; uniform vec3 second_base; uniform vec3 second_light;
        uniform vec3 metal_dark; uniform vec3 metal_base; uniform vec3 metal_light;
        // One machine's own colours (alpha 0: its race's) and age.
        instance uniform vec4 main_own = vec4(0.0);
        instance uniform vec4 second_own = vec4(0.0);
        instance uniform vec4 metal_own = vec4(0.0);
        instance uniform float age = 1.0;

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

        void fragment() {
            vec4 l = texture(lack, UV);
            vec4 m = texture(maske, UV);
            float a = (l.r * 2.0 - 1.0) * mix(0.4, 1.0, age);
            float rest = clamp(1.0 - m.r - m.g - m.b, 0.0, 1.0);
            vec3 c = coat(main_dark, main_base, main_light, main_own, a) * m.r
                + coat(second_dark, second_base, second_light, second_own, a) * m.g
                + coat(metal_dark, metal_base, metal_light, metal_own, a) * m.b
                + texture(fest, UV).rgb * (1.0 + 0.28 * max(a, 0.0) - 0.42 * max(-a, 0.0)) * rest;
            c = mix(c, DIRT, l.b * mix(0.25, 1.0, age));
            c = mix(c, DUST, m.a * age);
            // The field falls with the age left: what wears first (edges, corners) shows first.
            float w = l.a * 1.3 - 0.62 * (1.0 - age);
            float chip = smoothstep(0.625, 0.675, w);
            float ring = smoothstep(0.57, 0.625, w) * (1.0 - chip);
            float grain = 0.8 + 0.3 * l.r;
            vec3 paint = mix(c, c * 0.42 + vec3(0.310, 0.267, 0.260), 0.62 * smoothstep(0.34, 0.62, w));
            paint = mix(paint, paint * 0.45 + DIRT * 0.1, 0.5 * ring);
            paint = mix(paint, vec3(0.600, 0.575, 0.565) * grain, 0.93 * chip);
            vec3 bare = mix(c, vec3(0.495), 0.6 * smoothstep(0.40, 0.72, w));
            bare = mix(bare, vec3(0.670, 0.660, 0.650) * grain, 0.85 * chip);
            c = clamp(mix(paint, bare, m.b) * l.g, 0.0, 1.0) * COLOR.rgb;
            ALBEDO = mix(pow((c + 0.055) / 1.055, vec3(2.4)), c / 12.92, lessThan(c, vec3(0.04045)));

            vec3 r = texture(orm, UV).rgb;
            float painted = 1.0 - m.b;
            ROUGHNESS = clamp((r.g + 0.06 * chip * painted) * rough_scale, 0.0, 1.0);
            METALLIC = mix(r.b, 0.6, chip * painted * step(r.b, 0.6));
            SPECULAR = specular;
            NORMAL_MAP = texture(normal_map, UV).rgb;
            NORMAL_MAP_DEPTH = normal_scale;
            EMISSION = texture(emission_map, UV).rgb * emission_energy;
        }
        """;
}
