using Godot;

namespace Machines.Game;

/// <summary>
/// Lasting effects a map sets like artefacts (the scenario's ARTEFACTS: <c>DUMB fx_...</c>, then <c>AT x y z angle</c>, z the
/// height they stand at): the smoke column over a burning wreck, the gloom its smoke lays in a hollow, fires. They burn
/// from the match's start, the same every time, and only for the eye. Act 1's crater (data/maps/akt1.scn) has them.
/// </summary>
public partial class Effects
{
    /// <summary>Which way the smoke drifts as it rises: the crash planet's wind comes from the west (metres a second).</summary>
    private static readonly Vector3 SmokeWind = new(2.4f, 0, -0.6f);

    /// <summary>
    /// The effect a map's artefact of that name stands for at <paramref name="at"/>, or null when the name is none:
    /// <c>fx_wreck_smoke</c>, <c>fx_gloom_&lt;radius&gt;</c>, <c>fx_fire_&lt;width&gt;</c>.
    /// </summary>
    public static Node3D? MapEffect(string name, Vector3 at)
    {
        Node3D? effect = name switch
        {
            "fx_wreck_smoke" => WreckSmoke(),
            _ when name.StartsWith("fx_gloom_", StringComparison.Ordinal) && float.TryParse(name[9..], out var radius) => Gloom(radius),
            _ when name.StartsWith("fx_fire_", StringComparison.Ordinal) && float.TryParse(name[8..], out var width) => WreckFire(width),
            _ => null,
        };
        if (effect is not null)
        {
            effect.Name = name;
            effect.Position = at;
        }
        return effect;
    }

    /// <summary>
    /// A burning wreck's smoke: a thick, dark column of filmed cloud rising from it some 800 m, swelling and leaning with
    /// the wind, seen from anywhere on the map; and lower down a pall of it spread over the wreck. Without the remake's
    /// effects, the original's puffs, much bigger.
    /// </summary>
    private static Node3D WreckSmoke()
    {
        var root = new Node3D();
        var dark = new Color(0.075f, 0.068f, 0.062f);
        if (!GraphicsSettings.Effects)
        {
            var plain = Plume(30, 60, 500, 90, dark with { A = 0.85f });
            plain.Emitting = true;
            plain.Preprocess = 60;
            root.AddChild(plain);
            return root;
        }
        var column = Bigger(new GpuParticles3D
        {
            Name = "Column",
            Amount = 360,
            Lifetime = 120,
            Preprocess = 120,
            LocalCoords = false,
            DrawPass1 = Lit(Book("cloud", 8, 8, loop: true, fade: 40), fog: false),
            CastShadow = GeometryInstance3D.ShadowCastingSetting.Off,
            ProcessMaterial = new ParticleProcessMaterial
            {
                EmissionShape = ParticleProcessMaterial.EmissionShapeEnum.Sphere,
                EmissionSphereRadius = 55,
                // Leaning with the wind from the start (a steady drift, not a push that grows: that laid the column flat
                // within a minute, 250 m up), slowing a little as it climbs.
                Direction = (Vector3.Up * 7 + SmokeWind).Normalized(),
                Spread = 8,
                InitialVelocityMin = 7f,
                InitialVelocityMax = 9.5f,
                DampingMin = 0.01f,
                DampingMax = 0.02f,
                Gravity = new Vector3(0, 0.01f, 0),
                ScaleMin = 110,
                ScaleMax = 170,
                ScaleCurve = Grow(0.4f),
                AngleMin = -180,
                AngleMax = 180,
                AnimSpeedMin = 0.04f,
                AnimSpeedMax = 0.08f,
                AnimOffsetMax = 1,
                // Thick from the start, still thick high up where it has paled a little, thinning only at the top.
                ColorRamp = new GradientTexture1D
                {
                    Gradient = new Gradient
                    {
                        Offsets = [0, 0.04f, 0.72f, 1],
                        Colors = [dark with { A = 0 }, dark with { A = 0.95f }, new Color(0.17f, 0.16f, 0.15f, 0.8f), new Color(0.22f, 0.21f, 0.2f, 0)],
                    },
                    UseHdr = true,
                },
            },
        }, 1200);
        root.AddChild(column);
        var pall = Bigger(new GpuParticles3D
        {
            Name = "Pall",
            Amount = 90,
            Lifetime = 70,
            Preprocess = 70,
            LocalCoords = false,
            DrawPass1 = Lit(Book("cloud", 8, 8, loop: true, fade: 60), fog: true),
            CastShadow = GeometryInstance3D.ShadowCastingSetting.Off,
            ProcessMaterial = new ParticleProcessMaterial
            {
                EmissionShape = ParticleProcessMaterial.EmissionShapeEnum.Box,
                EmissionBoxExtents = new Vector3(320, 30, 320),
                Direction = Vector3.Up,
                Spread = 80,
                InitialVelocityMin = 0.3f,
                InitialVelocityMax = 1.2f,
                Gravity = Vector3.Zero,
                ScaleMin = 140,
                ScaleMax = 220,
                ScaleCurve = Grow(0.6f),
                AngleMin = -180,
                AngleMax = 180,
                AnimSpeedMin = 0.03f,
                AnimSpeedMax = 0.05f,
                AnimOffsetMax = 1,
                ColorRamp = Ramp(dark with { A = 0 }, dark with { A = 0.75f }, dark with { A = 0 }, hold: 0.4f),
            },
        }, 700);
        root.AddChild(pall);
        return root;
    }

    /// <summary>
    /// The flipbook lit by the scene's sun, moon and fires, as smoke is (the effects' puffs are drawn unlit, bright at
    /// night), and for the column without the planet's fog: a column that dark and that large stands out against the haze
    /// from anywhere on the map, where the sandy fog had washed it out to a pale smudge a kilometre off.
    /// </summary>
    private static QuadMesh Lit(QuadMesh book, bool fog)
    {
        var mesh = (QuadMesh)book.Duplicate();
        mesh.Material = (Material)book.Material.Duplicate();
        if (mesh.Material is ShaderMaterial pages)
            pages.Shader = BookShader(new BookKind(Additive: false, Lit: true, fog));
        // A plain plume (Plume) is no flipbook but one soft picture.
        else if (mesh.Material is StandardMaterial3D plain)
            (plain.ShadingMode, plain.DisableFog) = (BaseMaterial3D.ShadingModeEnum.PerPixel, !fog);
        return mesh;
    }

    /// <summary>
    /// Dark, smoky air filling a hollow <paramref name="radius"/> metres across, thickest at the bottom: a fog volume
    /// (the remake's light draws fog volumes; without it the hollow stays as lit).
    /// </summary>
    /// <summary>The gloom's density at its bottom (the camp's clearing takes most of it away, Game.StoryAct1.Camp).</summary>
    public const float GloomDensity = 0.025f;

    private static Node3D Gloom(float radius) => new FogVolume
    {
        Size = new Vector3(radius * 2, 220, radius * 2),
        Shape = RenderingServer.FogVolumeShape.Ellipsoid,
        Material = new FogMaterial
        {
            // Thin and smoke-brown rather than black: the crater reads as hazy shade, its walls and the wreck still seen
            // (user 2026-12-01: "das dunkel unten am wrack ist zu viel"; it was 0.08 and nearly black).
            Albedo = new Color(0.16f, 0.13f, 0.11f),
            Density = GloomDensity,
            HeightFalloff = 0.008f,
            EdgeFade = 0.35f,
        },
    };

    /// <summary>
    /// A fire burning on a wreck <paramref name="width"/> metres across: the rendered flames, smoke rising from it and an
    /// orange light that flickers (seen from far at night).
    /// </summary>
    private static Node3D WreckFire(float width)
    {
        var root = new Node3D();
        if (DamageFire(width, width * 1.6f) is { } flames)
        {
            flames.Emitting = true;
            flames.Amount = 20;
            root.AddChild(flames);
        }
        var smoke = Plume(10, 18, width * 9, width * 1.4f, new Color(0.1f, 0.09f, 0.085f, 0.8f));
        smoke.DrawPass1 = Lit((QuadMesh)smoke.DrawPass1, fog: true);
        smoke.Emitting = true;
        smoke.Preprocess = 18;
        root.AddChild(smoke);
        var light = new OmniLight3D
        {
            LightColor = new Color(1f, 0.55f, 0.22f),
            LightEnergy = 4,
            OmniRange = width * 5,
            OmniAttenuation = 1.2f,
            ShadowEnabled = false,
            Position = Vector3.Up * width * 0.6f,
        };
        root.AddChild(light);
        var flicker = new Godot.Timer { WaitTime = 0.09, Autostart = true };
        var random = new RandomNumberGenerator { Seed = (ulong)(width * 1000) };
        flicker.Timeout += () => light.LightEnergy = 3.2f + random.Randf() * 1.8f;
        root.AddChild(flicker);
        return root;
    }
}
