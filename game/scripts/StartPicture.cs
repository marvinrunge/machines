using Godot;

namespace Machines.Game;

/// <summary>
/// The remake's loading picture, alive (user 2026-12-29: the loading screen had no animation any more): the wall of fire
/// burns behind the HD Reaper, embers fly past it and its barrels turn while the game loads; once it has, the guns fire
/// (<see cref="Firing"/>). The machine is rendered from the game's own model (Studio.Poster), its guns in
/// <see cref="Turns"/> places of their turn, each still and lit by their fire. It opens on the still picture the boot
/// splash showed (machine.jpg) and fades over from it, whose lower part, the title, stays.
/// </summary>
public sealed partial class StartPicture : Control
{
    private const string Folder = "res://assets/start/";

    /// <summary>The picture's size, and the part of it the turning guns are in.</summary>
    public static readonly Vector2 Whole = new(2560, 1440);
    public static readonly Rect2I Guns = new(768, 48, 1184, 432);

    /// <summary>How many pictures there are of the barrels turning on by one, 60 degrees.</summary>
    public const int Turns = 8;

    // Below it lies the title on black.
    private const int Floor = 1090;
    private const float FadeSeconds = 0.7f;

    private static readonly string[] Pictures = ["machine.jpg", "reaper.webp", "reaper_firing.webp", "guns.webp"];

    /// <summary>Whether the game has all its pictures.</summary>
    public static bool There => Pictures.All(p => ResourceLoader.Exists(Folder + p));

    /// <summary>The guns fire.</summary>
    public bool Firing { get; set; }

    private readonly Random _random = new();
    private ShaderMaterial _fire = null!, _machine = null!;
    private TextureRect _reaper = null!, _still = null!;
    private float _time, _turn, _speed, _flash, _burst;

    public override void _Ready()
    {
        Size = Whole;
        MouseFilter = MouseFilterEnum.Ignore;
        ClipContents = true;
        var picture = GD.Load<Texture2D>(Folder + "machine.jpg");

        _fire = new ShaderMaterial { Shader = new Shader { Code = FireCode } };
        AddChild(new ColorRect { Size = Whole, Material = _fire, MouseFilter = MouseFilterEnum.Ignore });
        AddChild(Embers(110, 0.7f));

        _machine = new ShaderMaterial { Shader = new Shader { Code = MachineCode } };
        _machine.SetShaderParameter("firing_picture", GD.Load<Texture2D>(Folder + "reaper_firing.webp"));
        _machine.SetShaderParameter("guns", GD.Load<Texture2D>(Folder + "guns.webp"));
        _machine.SetShaderParameter("guns_at", new Vector4(Guns.Position.X, Guns.Position.Y, Guns.Size.X, Guns.Size.Y));
        AddChild(_reaper = new TextureRect { Texture = GD.Load<Texture2D>(Folder + "reaper.webp"), Size = Whole, Material = _machine, MouseFilter = MouseFilterEnum.Ignore });
        AddChild(Embers(28, 1.7f));

        AddChild(_still = new TextureRect { Texture = picture, Size = Whole, MouseFilter = MouseFilterEnum.Ignore });
        AddChild(new TextureRect
        {
            Texture = new AtlasTexture { Atlas = picture, Region = new Rect2(0, Floor, Whole.X, Whole.Y - Floor) },
            Position = new Vector2(0, Floor), Size = new Vector2(Whole.X, Whole.Y - Floor), MouseFilter = MouseFilterEnum.Ignore,
        });
    }

    public override void _Process(double delta)
    {
        // A long frame while the menus load moves it no further than a short one.
        var step = (float)Math.Min(delta, 1.0 / 20);
        _time += step;
        _still.Modulate = Colors.White with { A = 1 - Mathf.SmoothStep(0, FadeSeconds, _time) };
        _still.Visible = _time < FadeSeconds;

        // Barrels a second: they turn over while the game loads and spin up to fire.
        _speed = Mathf.MoveToward(_speed, Firing ? 11 : 2.2f, step * (Firing ? 40 : 1.6f));
        _turn = (_turn + _speed * step) % 1;
        if (Firing && (_burst -= step) <= 0)
        {
            _burst = 0.03f + 0.03f * _random.NextSingle();
            _flash = _flash < 0.4f ? 0.75f + 0.25f * _random.NextSingle() : 0.1f + 0.2f * _random.NextSingle();
            _machine.SetShaderParameter("tongues", new Vector2(_random.NextSingle(), _random.NextSingle()) * Mathf.Tau);
        }
        else if (!Firing)
            _flash = 0;
        _reaper.Position = new Vector2(_random.NextSingle() - 0.5f, _random.NextSingle() - 0.5f) * 5 * _flash;
        _machine.SetShaderParameter("turn", Mathf.Min((int)(_turn * Turns), Turns - 1));
        _machine.SetShaderParameter("flash", _flash);
        _machine.SetShaderParameter("time", _time);
        _fire.SetShaderParameter("time", _time);
        _fire.SetShaderParameter("flash", _flash);
    }

    // Glowing bits carried up and across by the heat, some of them before the machine and nearer.
    private static CpuParticles2D Embers(int amount, float near)
    {
        var streak = new Gradient { Offsets = [0, 0.5f, 1], Colors = [Colors.White with { A = 0 }, Colors.White, Colors.White with { A = 0 }] };
        return new CpuParticles2D
        {
            Amount = amount, Lifetime = 4, Preprocess = 4, Randomness = 1, LifetimeRandomness = 0.5,
            Position = new Vector2(Whole.X * 0.42f, Floor * 0.62f), EmissionShape = CpuParticles2D.EmissionShapeEnum.Rectangle,
            EmissionRectExtents = new Vector2(Whole.X * 0.55f, Floor * 0.5f),
            Texture = new GradientTexture2D { Gradient = streak, Width = 5, Height = 22, FillFrom = new Vector2(0.5f, 0), FillTo = new Vector2(0.5f, 1) },
            ParticleFlagAlignY = true, Direction = new Vector2(0.75f, -1), Spread = 28, InitialVelocityMin = 90 * near, InitialVelocityMax = 330 * near,
            Gravity = new Vector2(30, -45) * near, ScaleAmountMin = 0.35f * near, ScaleAmountMax = 1.1f * near,
            ColorRamp = new Gradient
            {
                Offsets = [0, 0.12f, 0.6f, 1],
                Colors = [new Color(1, 0.8f, 0.4f, 0), new Color(1, 0.8f, 0.4f), new Color(1, 0.5f, 0.15f, 0.9f), new Color(0.9f, 0.2f, 0.05f, 0)],
            },
            Material = new CanvasItemMaterial { BlendMode = CanvasItemMaterial.BlendModeEnum.Add },
        };
    }

    // The fire of tools/icon/make-start-picture.py, rising: thick on the left, a blast of its own on the right, dark
    // between, above and towards the floor.
    private const string FireCode = """
        shader_type canvas_item;
        uniform float time = 0.0;
        uniform float flash = 0.0;

        float hash(vec2 p) {
            vec3 q = fract(vec3(p.xyx) * 0.1031);
            q += dot(q, q.yzx + 33.33);
            return fract((q.x + q.y) * q.z);
        }
        float value(vec2 p) {
            vec2 i = floor(p), f = fract(p);
            f = f * f * (3.0 - 2.0 * f);
            return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
        }
        // Clouds, their finer parts rising faster.
        float clouds(vec2 p, float rise, int octaves) {
            float sum = 0.0, strength = 1.0, total = 0.0;
            for (int o = 0; o < octaves; o++) {
                sum += strength * value(p + vec2(17.3 * float(o), rise));
                total += strength;
                strength *= 0.52;
                p *= 2.0;
                rise *= 2.5;
            }
            return sum / total;
        }
        vec3 ramp(float v) {
            vec3 c = mix(vec3(0.0), vec3(0.235, 0.031, 0.008), clamp(v / 0.22, 0.0, 1.0));
            c = mix(c, vec3(0.745, 0.176, 0.024), clamp((v - 0.22) / 0.2, 0.0, 1.0));
            c = mix(c, vec3(0.98, 0.51, 0.086), clamp((v - 0.42) / 0.2, 0.0, 1.0));
            c = mix(c, vec3(1.0, 0.804, 0.353), clamp((v - 0.62) / 0.18, 0.0, 1.0));
            return mix(c, vec3(1.0, 0.96, 0.784), clamp((v - 0.8) / 0.2, 0.0, 1.0));
        }

        void fragment() {
            vec2 at = UV * vec2(2560.0, 1440.0);
            vec2 p = at / 2560.0;
            vec2 bend = vec2(clouds(p * 5.0, time * 0.35, 3), clouds(p * 6.0 + 40.0, time * 0.4, 3)) - 0.5;
            float flames = clouds((p + bend * vec2(0.16, 0.2)) * vec2(8.0, 5.0) + 80.0, time * 0.9, 6);
            flames = clamp((flames - 0.33) / 0.34, 0.0, 1.0);
            // The whole of it breathes.
            float breath = 1.0 + 0.10 * (value(vec2(time * 1.7, 3.0)) - 0.5) + 0.06 * (value(vec2(time * 7.0, 9.0)) - 0.5);
            float wall = pow(clamp(1.25 - at.x / 1500.0, 0.0, 1.0), 0.8);
            vec2 off = (at - vec2(2060.0, 600.0)) / vec2(300.0, 330.0);
            float blast = exp(-dot(off, off) * 1.1);
            float heat = clamp(wall * 0.8 + blast * 0.85, 0.0, 1.1) * breath;
            float v = heat * (0.36 + 0.66 * flames) - (1.0 - flames) * 0.24;
            float smoke = clamp((clouds(p * 4.0 + bend * 0.5 + 120.0, time * 0.25, 4) - 0.42) * 3.0, 0.0, 1.0);
            vec3 colour = ramp(clamp(v, 0.0, 1.0)) * (1.0 - 0.55 * smoke * clamp(1.15 - heat, 0.0, 1.0));
            colour = max(colour, vec3(0.102, 0.035, 0.02) * (0.4 + smoke) * (1.0 + 1.5 * flash));
            float fade = pow(clamp((1090.0 - at.y) / 230.0, 0.0, 1.0), 0.8) * clamp((at.y + 60.0) / 260.0, 0.0, 1.0) * clamp((2560.0 - at.x) / 260.0, 0.0, 1.0);
            COLOR = vec4(colour * fade, 1.0);
        }
        """;

    // The machine: the guns' part out of the sheet of their turning (still on the left, firing on the right), the rest
    // still or lit by their fire, and the fire at the muzzles over it.
    private static string MachineCode => """
        shader_type canvas_item;
        render_mode blend_premul_alpha;
        uniform sampler2D firing_picture : filter_linear;
        uniform sampler2D guns : filter_linear;
        uniform vec4 guns_at;
        uniform int turn = 0;
        uniform float flash = 0.0;
        uniform float time = 0.0;
        uniform vec2 tongues = vec2(0.0);
        const vec2 LEFT = vec2(@LEFT@);
        const vec2 RIGHT = vec2(@RIGHT@);

        vec3 burst(vec2 at, vec2 from, float way) {
            vec2 d = (at - from) / 300.0;
            float r = length(d), a = atan(d.y, d.x);
            float t = 0.55 + 0.3 * cos(a * 5.0 + way) + 0.2 * cos(a * 11.0 + way * 3.0);
            float core = exp(-pow(r / (0.16 + 0.24 * t), 2.0));
            float glow = exp(-pow(r / 1.1, 2.0)) * 0.5;
            return core * vec3(1.11, 1.11, 0.8) + glow * vec3(1.0, 0.51, 0.118);
        }

        void fragment() {
            vec2 at = UV * vec2(2560.0, 1440.0);
            vec2 inside = (at - guns_at.xy) / guns_at.zw;
            vec4 still, firing;
            if (inside.x > 0.0 && inside.y > 0.0 && inside.x < 1.0 && inside.y < 1.0) {
                vec2 half_texel = 0.5 / guns_at.zw;
                vec2 cell = clamp(inside, half_texel, 1.0 - half_texel);
                vec2 place = vec2(cell.x * 0.5, (cell.y + float(turn)) / @TURNS@.0);
                still = textureLod(guns, place, 0.0);
                firing = textureLod(guns, place + vec2(0.5, 0.0), 0.0);
            } else {
                still = textureLod(TEXTURE, UV, 0.0);
                firing = textureLod(firing_picture, UV, 0.0);
            }
            vec4 seen = mix(still, firing, clamp(flash, 0.0, 1.0));
            // The wall of fire flickers on it, most on its left.
            float flicker = 0.5 + 0.25 * sin(time * 9.1) + 0.15 * sin(time * 23.7 + 1.0) + 0.1 * sin(time * 41.3 + 2.0);
            seen.rgb *= 1.0 + vec3(0.30, 0.16, 0.05) * flicker * clamp(1.3 - at.x / 2200.0, 0.2, 1.0);
            float fade = pow(clamp((1090.0 - at.y) / 230.0, 0.0, 1.0), 0.8) * clamp((at.y + 60.0) / 260.0, 0.0, 1.0);
            vec3 fire = flash * (burst(at, LEFT, tongues.x) + burst(at, RIGHT, tongues.y));
            COLOR = vec4((seen.rgb * seen.a + fire) * fade, seen.a);
        }
        """.Replace("@TURNS@", Turns.ToString()).Replace("@LEFT@", "1118.0, 228.0").Replace("@RIGHT@", "1835.0, 283.0");
}
