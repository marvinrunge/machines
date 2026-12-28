using Godot;

namespace Machines.Game;

/// <summary>
/// Thin mist that lies on the ground and drifts over it in banks, on the gloomy planets (PlanetLook's moods; user 2026-12-28: "ein
/// wenig volumetrischer Nebel"). A fog volume round the camera, in the environment's volumetric fog: the low sun, the lamps and the
/// shots light it, and what stands in the light throws its shadow through it. It follows the ground's own height, so the plateaus have
/// theirs as the lanes do.
/// </summary>
public partial class GroundMist : FogVolume
{
    /// <summary>How far round the camera it reaches (metres), and how high above and below it.</summary>
    private const float Reach = 660, High = 220;

    /// <summary>The ground's height is looked up on this many points along a side.</summary>
    private const int Points = 256;

    private static readonly Lazy<Shader> Mist = new(() => new Shader
    {
        Code = """
            shader_type fog;
            uniform sampler2D ground : filter_linear, repeat_disable;
            uniform vec2 span = vec2(1024.0);
            uniform vec3 colour = vec3(0.6);
            uniform vec3 glow = vec3(0.0);
            uniform float density = 0.02;
            uniform float depth = 5.0;
            uniform vec2 wind = vec2(1.6, 0.7);

            float hash(vec3 p) {
                p = fract(p * vec3(0.1031, 0.1030, 0.0973));
                p += dot(p, p.yxz + 33.33);
                return fract((p.x + p.y) * p.z);
            }
            float noise(vec3 p) {
                vec3 i = floor(p), f = fract(p);
                f = f * f * (3.0 - 2.0 * f);
                return mix(mix(mix(hash(i), hash(i + vec3(1, 0, 0)), f.x), mix(hash(i + vec3(0, 1, 0)), hash(i + vec3(1, 1, 0)), f.x), f.y),
                    mix(mix(hash(i + vec3(0, 0, 1)), hash(i + vec3(1, 0, 1)), f.x), mix(hash(i + vec3(0, 1, 1)), hash(i + vec3(1, 1, 1)), f.x), f.y), f.z);
            }
            void fog() {
                float above = WORLD_POSITION.y - texture(ground, WORLD_POSITION.xz / span).r;
                float low = exp(-max(above, 0.0) / depth);
                if (low < 0.02) {
                    DENSITY = 0.0;
                } else {
                    vec3 drift = vec3(wind.x, 0.0, wind.y) * TIME;
                    float bank = 0.65 * noise((WORLD_POSITION - drift) / vec3(46.0, 18.0, 46.0)) + 0.35 * noise((WORLD_POSITION - drift * 1.7) / vec3(17.0, 9.0, 17.0));
                    float thick = low * mix(0.12, 1.0, smoothstep(0.38, 0.72, bank));
                    DENSITY = density * thick;
                    ALBEDO = colour;
                    EMISSION = glow * thick;
                }
            }
            """,
    });

    private readonly ShaderMaterial _look = new() { Shader = Mist.Value };
    private HeightField? _ground;

    public GroundMist(Color colour, Color glow, float density)
    {
        Name = "GroundMist";
        Shape = RenderingServer.FogVolumeShape.Box;
        Size = new Vector3(Reach, High, Reach);
        Material = _look;
        _look.SetShaderParameter("colour", new Vector3(colour.R, colour.G, colour.B));
        _look.SetShaderParameter("glow", new Vector3(glow.R, glow.G, glow.B));
        _look.SetShaderParameter("density", density);
    }

    // Only the engine's own copies use this one.
    public GroundMist() : this(Colors.Gray, Colors.Black, 0.02f) { }

    public override void _Process(double delta)
    {
        if (HeightField.Current is not { } ground || GetViewport()?.GetCamera3D() is not { } camera)
        {
            Visible = false;
            return;
        }
        Visible = !PlanetLook.InRoom;
        if (_ground != ground)
        {
            _ground = ground;
            var image = Image.CreateEmpty(Points, Points, false, Image.Format.Rf);
            for (var y = 0; y < Points; y++)
                for (var x = 0; x < Points; x++)
                    image.SetPixel(x, y, new Color(ground.At((x + 0.5f) / Points * ground.Width, (y + 0.5f) / Points * ground.Depth), 0, 0));
            _look.SetShaderParameter("ground", ImageTexture.CreateFromImage(image));
            _look.SetShaderParameter("span", new Vector2(ground.Width, ground.Depth));
        }
        GlobalPosition = camera.GlobalPosition;
    }
}
