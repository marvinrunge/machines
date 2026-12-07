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
    /// capsule: that is 22 m across where the ground holds it, and the sand is heaped against its hull (the wall's inner
    /// edge lies inside it), so that no line shows where the hull goes into the ground.
    /// </summary>
    private static readonly CraterShape PodCrater = new(20.5f, 1.9f, 4.2f, 9f), FilmCrater = new(11.8f, 3.2f, 4.5f, 10f);

    /// <summary>
    /// The wall of thrown-up sand round the pod, as a ring over the ground (the planet's heights under each of its
    /// points): steep towards the pod, running out flat away from it, uneven all the way round, open before the pod's door
    /// where the trio leaves. Its edges lie in the ground and fade, so that no line shows where it begins.
    /// </summary>
    private Node3D? Act1Crater(CraterShape shape, bool open)
    {
        if (HeightField.Current is not { } ground)
            return null;
        var middle = ActorView.World(Act1.Pod);
        var door = ActorView.World(Act1.Door) - middle;
        var doorAngle = Mathf.Atan2(door.Z, door.X);
        const int Around = 144;
        float[] across = [-1, -0.72f, -0.45f, -0.2f, 0, 0.14f, 0.3f, 0.5f, 0.74f, 1];
        var tool = new SurfaceTool();
        tool.Begin(Mesh.PrimitiveType.Triangles);
        for (var i = 0; i <= Around; i++)
        {
            var angle = Mathf.Tau * i / Around;
            // Uneven: higher and lower, nearer and further, the same on every run.
            var height = shape.Height * (0.68f + 0.2f * Mathf.Sin(3 * angle + 1.3f) + 0.14f * Mathf.Sin(7 * angle + 0.4f) + 0.09f * Mathf.Sin(13 * angle + 2.1f));
            var crest = shape.Crest * (1 + 0.063f * Mathf.Sin(2 * angle + 0.7f) + 0.039f * Mathf.Sin(5 * angle + 2f));
            // Open before the door: nothing for 20 degrees either side, full height from 38.
            if (open)
                height *= Mathf.SmoothStep(0.35f, 0.66f, Mathf.Abs(Mathf.AngleDifference(angle, doorAngle)));
            foreach (var share in across)
            {
                var radius = crest + (share < 0 ? share * shape.In : share * shape.Out);
                var (x, z) = (middle.X + radius * Mathf.Cos(angle), middle.Z + radius * Mathf.Sin(angle));
                // A crest rounded on top, falling off steeply inwards and in a long hollow curve outwards.
                var rise = share < 0 ? Mathf.SmoothStep(0, 1, 1 + share) : Mathf.Pow(1 - share, 2.2f);
                var edge = Mathf.Min(1, (1 - Mathf.Abs(share)) * 4);
                tool.SetColor(new Color(Mathf.Clamp(0.5f - share * 0.6f, 0, 1), 0, 0, edge));
                tool.SetUV(new Vector2(x, z));
                tool.AddVertex(new Vector3(x - middle.X, ground.At(x, z) + rise * height - 0.25f * (1 - edge) - middle.Y, z - middle.Z));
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
        var crater = new Node3D { Name = "Act1Crater", Position = middle };
        crater.AddChild(new MeshInstance3D
        {
            Name = "Wall",
            Mesh = tool.Commit(),
            MaterialOverride = new ShaderMaterial { Shader = CraterShader.Value },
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

    // Loose sand, thrown up from under the surface: darker than the ground it lies on, mottled, and burnt towards the pod
    // (the vertices' red); it fades out at its edges (their alpha), and hides what lies behind it where it does not (its
    // depth is drawn first: a glowing hull behind it shone through it). UV is the world's x and z in metres.
    private static readonly Lazy<Shader> CraterShader = new(() => new Shader
    {
        Code = """
            shader_type spatial;
            render_mode blend_mix, depth_prepass_alpha, cull_back, diffuse_lambert, specular_disabled;
            uniform vec3 sand : source_color = vec3(0.6, 0.36, 0.19);
            uniform vec3 burnt : source_color = vec3(0.14, 0.09, 0.07);
            float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
            float noise(vec2 p) {
                vec2 i = floor(p), f = fract(p);
                f = f * f * (3.0 - 2.0 * f);
                return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
            }
            void fragment() {
                float coarse = noise(UV * 0.35) * 0.6 + noise(UV * 1.3) * 0.4;
                float fine = noise(UV * 6.0);
                float burn = smoothstep(0.35, 0.95, COLOR.r + (coarse - 0.5) * 0.5);
                ALBEDO = mix(sand * (0.7 + 0.45 * coarse) * (0.85 + 0.3 * fine), burnt * (0.7 + 0.6 * fine), burn * 0.7);
                ROUGHNESS = 1.0;
                // Clods and ripples: the normal nudged by the noise's slope.
                float e = 0.15;
                vec2 slope = vec2(noise(UV * 1.3 + vec2(e, 0.0)) - noise(UV * 1.3 - vec2(e, 0.0)), noise(UV * 1.3 + vec2(0.0, e)) - noise(UV * 1.3 - vec2(0.0, e)));
                NORMAL = normalize(NORMAL + (VIEW_MATRIX * vec4(-slope.x, 0.0, -slope.y, 0.0)).xyz * 0.9);
                ALPHA = COLOR.a * smoothstep(0.0, 0.3, COLOR.a + (fine - 0.5) * 0.3);
            }
            """,
    });
}
