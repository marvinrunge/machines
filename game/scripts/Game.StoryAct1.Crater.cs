using Godot;
using Machines.Sim.Story;

namespace Machines.Game;

// The crater the pod made coming down: no hollow (the pod stands on its pad, and the ground is the sim's), but the sand it
// threw up, lying as a low wall round it, dark where the heat reached it.
public partial class Game
{
    // The wall round act 1's pod, and the one the landing's film shows round its slimmer capsule.
    private Node3D? _act1Crater, _act1FilmCrater;

    // Whether the landing's film has struck the ground yet (its cue "event crater"); outside the film the wall lies there.
    private bool _act1CraterStruck, _act1CraterHears;

    /// <summary>A wall's shape: how far from the middle its crest lies, how high it stands at the most, and how far it runs in and out from the crest, metres.</summary>
    private readonly record struct CraterShape(float Crest, float Height, float In, float Out);

    /// <summary>
    /// The wall round act 1's pod (over 30 m across, its walls 16 m from its middle), and the one round the landing film's
    /// capsule, which is 13.5 m from its middle to its wall where the ground holds it: there the crest stands a metre and
    /// a half off the hull, as a crater's rim does, and the wall's inner foot lies inside the hull. (The crest lay inside
    /// the hull, so only the flat of the outer slope showed.)
    /// </summary>
    private static readonly CraterShape PodCrater = new(20.5f, 2.5f, 4.2f, 11f), FilmCrater = new(15f, 4.6f, 3f, 13f);

    // Across the wall, from its inner foot (-1) over the crest (0) to its outer foot (1).
    private static readonly float[] CraterAcross = [-1, -0.8f, -0.55f, -0.3f, -0.12f, 0, 0.1f, 0.22f, 0.38f, 0.55f, 0.72f, 0.86f, 1];

    // The wall floats this far over the ground it follows, metres, less towards its feet: lying on it, it met the
    // ground's own triangles in a chequer of patches where it was thin, and where it dipped under the ground it ended in
    // a hard line.
    private const float CraterLift = 0.35f;

    /// <summary>
    /// The wall of thrown-up sand round the pod, as a ring over the ground (the planet's heights under each of its
    /// points): steep towards the pod, running out in a long hollow curve away from it, uneven all the way round in its
    /// height, in where its crest lies and in how far its tongues reach, open before the pod's door where the trio
    /// leaves. Its middle is solid; towards both feet it thins out into scattered sand (the shader leaves more and more
    /// of it out), so that no line shows where it begins.
    /// </summary>
    private Node3D? Act1Crater(CraterShape shape, bool open)
    {
        if (HeightField.Current is not { } ground)
            return null;
        var middle = ActorView.World(Act1.Pod);
        var door = ActorView.World(Act1.Door) - middle;
        var doorAngle = Mathf.Atan2(door.Z, door.X);
        const int Around = 180;
        var across = CraterAcross;
        var tool = new SurfaceTool();
        {
            tool.Begin(Mesh.PrimitiveType.Triangles);
            for (var i = 0; i <= Around; i++)
            {
                var angle = Mathf.Tau * i / Around;
                // Uneven: higher and lower, nearer and further, its tongues longer and shorter, the same on every run.
                var height = shape.Height * (0.7f + 0.2f * Mathf.Sin(3 * angle + 1.3f) + 0.13f * Mathf.Sin(7 * angle + 0.4f) + 0.09f * Mathf.Sin(13 * angle + 2.1f));
                var crest = shape.Crest * (1 + 0.05f * Mathf.Sin(2 * angle + 0.7f) + 0.035f * Mathf.Sin(5 * angle + 2f));
                var reach = shape.Out * (1 + 0.28f * Mathf.Sin(4 * angle + 0.9f) + 0.2f * Mathf.Sin(9 * angle + 2.3f) + 0.12f * Mathf.Sin(17 * angle + 0.2f));
                // Open before the door: nothing for 20 degrees either side, full height from 38.
                if (open)
                    height *= Mathf.SmoothStep(0.35f, 0.66f, Mathf.Abs(Mathf.AngleDifference(angle, doorAngle)));
                foreach (var share in across)
                {
                    var radius = crest + (share < 0 ? share * shape.In : share * reach);
                    var (x, z) = (middle.X + radius * Mathf.Cos(angle), middle.Z + radius * Mathf.Sin(angle));
                    // A crest rounded on top, falling off steeply inwards and in a long hollow curve outwards, with clods on it.
                    var rise = share < 0 ? Mathf.SmoothStep(0, 1, 1 + share) : Mathf.Pow(1 - share, 2.3f);
                    var clods = 1 + 0.1f * Mathf.Sin(angle * 37 + share * 9) * Mathf.Sin(angle * 23 - share * 5);
                    // Solid in its middle, thinning out towards its feet (the shader scatters it).
                    var shown = share < 0 ? Mathf.Clamp((1 + share) / 0.2f, 0, 1) : Mathf.Clamp((1 - share) / 0.45f, 0, 1);
                    tool.SetColor(new Color(Mathf.Clamp(0.5f - share * 0.6f, 0, 1), 0, 0, shown));
                    tool.SetUV(new Vector2(x, z));
                    tool.AddVertex(new Vector3(x - middle.X, ground.At(x, z) + rise * height * clods + CraterLift * (0.35f + 0.65f * shown) - middle.Y, z - middle.Z));
                }
            }
            for (var i = 0; i < Around; i++)
                for (var j = 0; j < across.Length - 1; j++)
                {
                    var (a, b) = (i * across.Length + j, (i + 1) * across.Length + j);
                    foreach (var index in new[] { a, a + 1, b, b, a + 1, b + 1 })
                        tool.AddIndex(index);
                }
            tool.GenerateNormals();
            tool.GenerateTangents();
        }
        var crater = new Node3D { Name = "Act1Crater", Position = middle };
        var material = new ShaderMaterial { Shader = CraterShader.Value };
        material.SetShaderParameter("grain", CraterGrain.Value);
        material.SetShaderParameter("bumps", CraterBumps.Value);
        crater.AddChild(new MeshInstance3D
        {
            Name = "Wall",
            Mesh = tool.Commit(),
            MaterialOverride = material,
            CastShadow = GeometryInstance3D.ShadowCastingSetting.Off,
        });
        // The burn inside it, for good (Effects.Scorch's fades after a minute): on the ground only, out to the crest.
        crater.AddChild(new Decal
        {
            Name = "Burn",
            TextureAlbedo = Effects.Burn,
            Size = new Vector3(shape.Crest * 2.3f, 16, shape.Crest * 2.3f),
            Modulate = new Color(1, 1, 1, 0.8f),
            UpperFade = 0.2f,
            LowerFade = 0.2f,
            CullMask = TerrainBuilder.GroundLayer,
        });
        AddChild(crater);
        return crater;
    }

    /// <summary>The wall is there but while the landing plays and has not struck yet; the film's cue "event crater" is the strike.</summary>
    private void FollowAct1Crater()
    {
        if (!_act1CraterHears)
        {
            _act1CraterHears = true;
            CutsceneTold += words =>
            {
                if (words.Trim() == "crater")
                    _act1CraterStruck = true;
            };
        }
        _act1Crater ??= Act1Crater(PodCrater, open: true);
        if (!_act1Filming)
            _act1CraterStruck = false;
        // The film's wall is made when a film begins, and stays (hidden) for the next.
        if (_act1Filming)
            _act1FilmCrater ??= Act1Crater(FilmCrater, open: false);
        if (_act1Crater is { } crater)
            crater.Visible = !_act1Filming;
        if (_act1FilmCrater is { } filmed)
            filmed.Visible = _act1Filming && _act1CraterStruck;
    }

    // Loose sand, thrown up from under the surface: darker than the ground it lies on, mottled, clods and ripples in it,
    // and burnt towards the pod (the vertices' red). Its pattern and its bumps come from a noise that has no grid (a
    // noise made of a hash per square metre showed as a chequerboard). It is drawn solid throughout, so a glowing hull
    // behind it does not shine through and all of it is lit alike (a blended fringe beside a solid middle showed their
    // seam); towards its feet, by the vertices' alpha, more and more of it is left out in specks and tongues, as sand
    // thrown on the ground thins out. UV is the world's x and z in metres.
    private static readonly Lazy<Shader> CraterShader = new(() => new Shader { Code = CraterCode });

    private const string CraterCode = """
        shader_type spatial;
        render_mode cull_back, diffuse_lambert, specular_disabled, depth_prepass_alpha;
        uniform sampler2D grain : repeat_enable, filter_linear_mipmap;
        uniform sampler2D bumps : hint_normal, repeat_enable, filter_linear_mipmap;
        uniform vec3 sand : source_color = vec3(0.6, 0.36, 0.19);
        uniform vec3 burnt : source_color = vec3(0.14, 0.09, 0.07);
        void fragment() {
            // The same noise at two sizes, the smaller turned against the larger so that neither's tiles show.
            vec2 turned = vec2(UV.x * 0.8 - UV.y * 0.6, UV.x * 0.6 + UV.y * 0.8);
            float coarse = texture(grain, UV * 0.031).r;
            float fine = texture(grain, turned * 0.21).r;
            float burn = smoothstep(0.35, 0.95, COLOR.r + (coarse - 0.5) * 0.6);
            ALBEDO = mix(sand * (0.72 + 0.5 * coarse) * (0.82 + 0.36 * fine), burnt * (0.7 + 0.6 * fine), burn * 0.7);
            ROUGHNESS = 1.0;
            NORMAL_MAP = mix(texture(bumps, turned * 0.11).rgb, texture(bumps, UV * 0.43).rgb, 0.4);
            NORMAL_MAP_DEPTH = 1.6;
            // How much of it is there: all of it in the middle, ragged tongues and then single specks towards the feet.
            float there = COLOR.a + (fine - 0.5) * 0.7 * sin(COLOR.a * 3.14159);
            float speck = texture(grain, UV * 1.3).r * 0.6 + texture(grain, turned * 4.1).r * 0.4;
            // Towards its feet it thins out softly into the ground under it (user 2026-12-14: its specks, each there or
            // not, stood on the plain as hard brown blotches): the tongues fade over a wide band, and fine grains break it up.
            float grains = texture(grain, turned * 9.0).r;
            float cover = smoothstep(-0.3, 0.3, there - clamp((speck - 0.25) / 0.5, 0.0, 1.0)) * smoothstep(0.0, 0.3, COLOR.a);
            cover *= mix(0.55 + 0.9 * grains, 1.0, cover);
            ALPHA = COLOR.a >= 0.999 ? 1.0 : clamp(cover, 0.0, 1.0);
        }
        """;

    private static readonly Lazy<NoiseTexture2D> CraterGrain = new(() => CraterNoise(bumps: false)), CraterBumps = new(() => CraterNoise(bumps: true));

    private static NoiseTexture2D CraterNoise(bool bumps) => new()
    {
        Width = 256,
        Height = 256,
        Seamless = true,
        GenerateMipmaps = true,
        AsNormalMap = bumps,
        BumpStrength = 6,
        Noise = new FastNoiseLite
        {
            NoiseType = FastNoiseLite.NoiseTypeEnum.SimplexSmooth,
            Frequency = 0.02f,
            FractalType = FastNoiseLite.FractalTypeEnum.Fbm,
            FractalOctaves = 4,
            Seed = 7,
        },
    };
}
