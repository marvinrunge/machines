using Godot;

namespace Machines.Game;

/// <summary>
/// Falling rain that is there wherever the camera looks: a box of streaks in which each falls for ever, coming in again on
/// the far side when it leaves (<c>mod</c> in the shader). So the rain fills the view at once however fast the camera
/// turns or moves; as particles the streaks were left behind and took two seconds to come back, and a turn emptied the
/// sky (a player, 2026-12-29: "the rain effect didn't adjust to the camera"). Each streak lies along its fall and faces
/// the camera. The ground hides what is below it.
/// </summary>
public sealed partial class RainStreaks : MultiMeshInstance3D
{
    // The streaks fall at four speeds, each group having come this far (kept within the box, for precision).
    private static readonly float[] Speeds = [0.85f, 0.95f, 1.05f, 1.15f];
    private readonly Vector3[] _fallen = new Vector3[Speeds.Length];
    private readonly ShaderMaterial _material;
    private readonly int _most;

    public RainStreaks(string name, int most, int seed)
    {
        Name = name;
        _most = most;
        _material = new ShaderMaterial { Shader = Streaks.Value };
        _material.SetShaderParameter("picture", Effects.Particle("trace_06"));
        var random = new Random(seed);
        var streaks = new MultiMesh
        {
            TransformFormat = MultiMesh.TransformFormatEnum.Transform3D, UseCustomData = true, InstanceCount = most,
            Mesh = new QuadMesh { Size = new Vector2(0.25f, 1.2f), Material = _material },
        };
        for (var i = 0; i < most; i++)
        {
            streaks.SetInstanceTransform(i, Transform3D.Identity);
            // Where in the box it starts, as shares, and its size.
            streaks.SetInstanceCustomData(i, new Color(random.NextSingle(), random.NextSingle(), random.NextSingle(), random.NextSingle()));
        }
        Multimesh = streaks;
        CastShadow = ShadowCastingSetting.Off;
        CustomAabb = new Aabb(-Vector3.One * 5000, Vector3.One * 10000);
        Visible = false;
    }

    /// <summary>
    /// The rain in the box of <paramref name="size"/> metres round <paramref name="centre"/>, falling with
    /// <paramref name="velocity"/> (m/s): <paramref name="amount"/> (0 to 1) of its streaks, <paramref name="scale"/> times
    /// their size.
    /// </summary>
    public void Fall(Vector3 centre, Vector3 size, Vector3 velocity, float amount, float scale, float delta)
    {
        Visible = amount > 0.01f;
        if (!Visible)
            return;
        Multimesh.VisibleInstanceCount = Math.Clamp((int)(_most * amount), 1, _most);
        for (var i = 0; i < _fallen.Length; i++)
            _fallen[i] = (_fallen[i] + velocity * Speeds[i] * delta).PosMod(size);
        _material.SetShaderParameter("fallen", _fallen);
        _material.SetShaderParameter("centre", centre);
        _material.SetShaderParameter("box", size);
        _material.SetShaderParameter("way", velocity.Normalized());
        _material.SetShaderParameter("scale", scale);
    }

    private static readonly Lazy<Shader> Streaks = new(() => new Shader
    {
        Code = """
            shader_type spatial;
            render_mode unshaded, depth_draw_never, cull_disabled, shadows_disabled, skip_vertex_transform;
            uniform sampler2D picture : source_color, filter_linear_mipmap;
            uniform vec4 colour = vec4(0.8, 0.85, 0.95, 0.55);
            uniform vec3 fallen[4];
            uniform vec3 centre;
            uniform vec3 box = vec3(100.0);
            uniform vec3 way = vec3(0.0, -1.0, 0.0);
            uniform float scale = 1.0;
            varying float shown;

            void vertex() {
                vec3 low = centre - 0.5 * box;
                vec3 at = low + mod(INSTANCE_CUSTOM.xyz * box + fallen[INSTANCE_ID % 4] - low, box);
                vec3 to_camera = CAMERA_POSITION_WORLD - at;
                float away = length(to_camera);
                vec3 side = cross(way, to_camera);
                side = length(side) > 0.001 ? normalize(side) : vec3(1.0, 0.0, 0.0);
                float size = scale * mix(0.7, 1.3, INSTANCE_CUSTOM.w);
                vec3 world = at + side * VERTEX.x * size - way * VERTEX.y * size;
                VERTEX = (VIEW_MATRIX * vec4(world, 1.0)).xyz;
                // It fades in and out at the sides of the box, and right before the camera.
                vec3 edge = abs(at - centre) / (0.5 * box);
                shown = (1.0 - smoothstep(0.85, 1.0, max(edge.x, max(edge.y, edge.z)))) * smoothstep(1.0, 4.0, away);
            }

            void fragment() {
                vec4 streak = texture(picture, UV) * colour;
                ALBEDO = streak.rgb;
                ALPHA = streak.a * shown;
            }
            """,
    });
}
