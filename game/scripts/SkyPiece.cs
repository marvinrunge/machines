using Godot;

namespace Machines.Game;

/// <summary>
/// A piece of the mothership's wreckage coming down on act 1's plain (the sim's StorySkyfall, shown by Game.StorySkyfall):
/// a glowing lump of the hull falling along the track the wreckage goes in the sky, its trail behind it, towards a place
/// the Locator's sensors mark on the ground (a ring as wide as the strike reaches, beating faster as it nears). It strikes
/// with a blast, a fountain of sand and a burn, and lies there half buried, cooling, for a while.
/// </summary>
public sealed partial class SkyPiece : Node3D
{
    /// <summary>How fast it falls, metres a second, and how steeply, degrees under the horizon.</summary>
    public const float Speed = 230, Dive = 36;

    /// <summary>
    /// The way it falls: as the wreckage goes over the sky, from the north-west towards the crater the ship lies in
    /// (AlienSky's CraterHeading, -40.5 degrees from the pod), and down.
    /// </summary>
    public static readonly Vector3 Way = new Vector3(
        Mathf.Cos(Mathf.DegToRad(-40.5f)) * Mathf.Cos(Mathf.DegToRad(Dive)), -Mathf.Sin(Mathf.DegToRad(Dive)),
        Mathf.Sin(Mathf.DegToRad(-40.5f)) * Mathf.Cos(Mathf.DegToRad(Dive))).Normalized();

    /// <summary>How long it lies where it struck before it is cleared away, seconds.</summary>
    public const float LiesFor = 150;

    /// <summary>The pieces of the hull it may be (user 2026-12-14: charred, their torn edges glowing; the frame, the girder, the skin and the engine bell of the approved sheet).</summary>
    private static readonly string[] Models = ["debris_rib", "debris_girder", "debris_skin", "debris_nozzle"];

    private readonly Vector3 _target;
    private readonly float _seconds, _reach;
    private readonly Effects _effects;
    private readonly Node3D _chunk = new() { Name = "Chunk" };
    private readonly List<Vector3> _past = [];
    private MeshInstance3D? _fire, _trail;
    private OmniLight3D? _light, _markLight;
    private Decal? _mark;
    private ShaderMaterial? _heat, _char;
    private float _size = 6;
    private Vector3 _spinAxis = Vector3.Right;
    private float _spin;
    private double _age, _sampled = -1, _struckAt = -1;

    /// <param name="target">Where it strikes, on the ground.</param>
    /// <param name="seconds">How long until it does.</param>
    /// <param name="reach">How far its strike reaches, metres.</param>
    public SkyPiece(Vector3 target, float seconds, float reach, Effects effects)
    {
        _target = HeightField.Current is { } ground ? new Vector3(target.X, ground.At(target.X, target.Z), target.Z) : target;
        _seconds = seconds;
        _reach = reach;
        _effects = effects;
    }

    public override void _Ready()
    {
        // No two alike: its size, how it tumbles and which piece of the hull it is, from where it falls.
        var dice = new RandomNumberGenerator { Seed = (ulong)(Mathf.Abs(_target.X) * 131 + Mathf.Abs(_target.Z) * 977) + 1 };
        _size = dice.RandfRange(5, 8.5f);
        _spinAxis = new Vector3(dice.RandfRange(-1, 1), dice.RandfRange(-1, 1), dice.RandfRange(-1, 1)).Normalized();
        _spin = dice.RandfRange(2.5f, 5);
        AddChild(_chunk);
        _heat = new ShaderMaterial { Shader = FilmCamera.HeatShader.Value };
        _heat.SetShaderParameter("reach", _size * 1.5f);
        if (Props.Get(Models[dice.RandiRange(0, Models.Length - 1)]) is { } model)
        {
            var scale = _size / Mathf.Max(Mathf.Max(model.Size.X, model.Size.Y), Mathf.Max(model.Size.Z, 0.5f));
            _chunk.AddChild(new MeshInstance3D
            {
                Mesh = model.Mesh,
                Transform = Props.Place(model, Vector3.Zero, 0, Vector3.One * scale),
                MaterialOverride = Charred(model.Mesh),
                MaterialOverlay = _heat,
                CastShadow = GeometryInstance3D.ShadowCastingSetting.Off,
            });
        }
        // The fire round it: a ball of light that shows from far off by day.
        _fire = new MeshInstance3D
        {
            Name = "Fire",
            Mesh = new QuadMesh { Size = Vector2.One * _size * 4.5f },
            MaterialOverride = FireMaterial.Value,
            CastShadow = GeometryInstance3D.ShadowCastingSetting.Off,
            ExtraCullMargin = 50,
        };
        _chunk.AddChild(_fire);
        _light = new OmniLight3D { LightColor = new Color(1, 0.6f, 0.3f), LightEnergy = 6, OmniRange = 90, OmniAttenuation = 1.3f, ShadowEnabled = false };
        _chunk.AddChild(_light);
        _trail = new MeshInstance3D { Name = "Trail", MaterialOverride = FilmCamera.TrailMaterial.Value, CastShadow = GeometryInstance3D.ShadowCastingSetting.Off, TopLevel = true };
        _trail.SetInstanceShaderParameter("width", _size * 2.4f);
        AddChild(_trail);
        // Where it will strike: a soft ring of light on the ground, its band where the strike's reach ends, and its glow.
        _mark = new Decal
        {
            Name = "Mark",
            TextureAlbedo = Ring.Value,
            TextureEmission = Ring.Value,
            Size = new Vector3(_reach * 2.3f, 14, _reach * 2.3f),
            Modulate = new Color(1, 0.32f, 0.1f, 0.9f),
            EmissionEnergy = 1.5f,
            UpperFade = 0.2f,
            LowerFade = 0.2f,
            CullMask = TerrainBuilder.GroundLayer,
        };
        AddChild(_mark);
        _mark.GlobalPosition = _target;
        _markLight = new OmniLight3D { LightColor = new Color(1, 0.45f, 0.18f), LightEnergy = 0, OmniRange = _reach * 1.5f, OmniAttenuation = 1.2f, ShadowEnabled = false };
        AddChild(_markLight);
        _markLight.GlobalPosition = _target + Vector3.Up * 4;
        Fly();
    }

    public override void _Process(double delta)
    {
        _age += delta;
        if (_struckAt < 0)
        {
            Fly();
            _chunk.Basis = _chunk.Basis.Rotated(_spinAxis, _spin * (float)delta).Orthonormalized();
            if (_age >= _seconds)
                Strike();
            return;
        }
        // Down: the trail draws itself in from its far end, and the lump cools to a dull glow.
        var since = (float)(_age - _struckAt);
        if (_trail is { Visible: true } trail)
        {
            for (var i = 0; i < 4 && _past.Count > 0; i++)
                _past.RemoveAt(_past.Count - 1);
            trail.Visible = _past.Count >= 2;
            if (trail.Visible)
                trail.Mesh = FxShaders.RibbonMesh(_past);
        }
        var hot = Mathf.Max(0.1f, Mathf.Exp(-since / 7));
        _heat?.SetShaderParameter("heat", hot);
        _char?.SetShaderParameter("glow", Mathf.Max(0.25f, Mathf.Exp(-since / 40)));
        if (_light is not null)
            _light.LightEnergy = hot * 2.5f;
        if (since > LiesFor)
            QueueFree();
    }

    /// <summary>Where it is on its way, the trail behind it, and the mark on the ground beating as it nears.</summary>
    private void Fly()
    {
        var left = Mathf.Max(0, _seconds - (float)_age);
        var at = _target - Way * Speed * left;
        _chunk.GlobalPosition = at;
        _heat?.SetShaderParameter("bow", at + Way * _size * 0.6f);
        _heat?.SetShaderParameter("axis", -Way);
        _heat?.SetShaderParameter("heat", 1f);
        if (_age - _sampled >= 0.05)
        {
            _sampled = _age;
            _past.Insert(0, at);
            if (_past.Count > 70)
                _past.RemoveAt(_past.Count - 1);
        }
        else if (_past.Count > 0)
            _past[0] = at;
        if (_trail is not null && _past.Count >= 2 && _past[0].DistanceSquaredTo(_past[^1]) >= 1)
        {
            _trail.Mesh = FxShaders.RibbonMesh(_past);
            _trail.ExtraCullMargin = _size * 10;
        }
        var near = _seconds <= 0 ? 1 : Mathf.Clamp((float)_age / _seconds, 0, 1);
        var beat = 0.55f + 0.45f * Mathf.Sin((float)_age * (5 + 22 * near * near));
        if (_mark is not null)
            _mark.EmissionEnergy = (1.6f + 4.4f * near) * beat;
        if (_markLight is not null)
            _markLight.LightEnergy = near * near * 5 * beat;
    }

    /// <summary>It strikes (the sim's cue, or its own clock, whichever comes first): the blast, the sand, the burn; the lump stays.</summary>
    public void Strike()
    {
        if (_struckAt >= 0)
            return;
        _struckAt = _age;
        _mark?.QueueFree();
        _markLight?.QueueFree();
        (_mark, _markLight) = (null, null);
        if (_fire is not null)
            _fire.Visible = false;
        // Stuck in the ground the way it came, half of it under the sand.
        _chunk.GlobalPosition = _target - Way * _size * 0.1f;
        if (GraphicsSettings.Effects)
        {
            var sand = new Color(0.62f, 0.47f, 0.32f);
            _effects.Explosion(_target, 5f);
            _effects.KickUp(_target, new Vector2(_reach * 0.7f, _reach * 0.7f));
            _effects.SandFountain(_target, _reach * 1.8f, sand);
            _effects.DustBurst(_target, _reach * 2.2f, (sand * Mathf.Lerp(1, 0.45f, PlanetLook.Night)) with { A = 1 });
        }
        _effects.Scorch(_target, _reach * 1.3f);
        CameraRig.Shake(_target, 5, 0.8f);
        StoryAudio.Play("pod_impact", _target, 0, 1.3f, -2);
    }

    // The piece's own look (user 2026-12-14: darker, blacker, more charred): its colour map pressed down to soot, with a
    // little of the steel's grey left on what faces up, and only what the map paints as glowing (red far above blue) lit
    // of itself, which fades to embers over the minutes it lies there.
    private ShaderMaterial? Charred(Mesh mesh)
    {
        if (mesh.GetSurfaceCount() == 0 || mesh.SurfaceGetMaterial(0) is not BaseMaterial3D { AlbedoTexture: { } map } made)
            return null;
        _char = new ShaderMaterial { Shader = CharShader.Value };
        _char.SetShaderParameter("map", map);
        if (made.NormalTexture is { } bumps)
            _char.SetShaderParameter("bumps", bumps);
        _char.SetShaderParameter("glow", 1f);
        return _char;
    }

    private static readonly Lazy<Shader> CharShader = new(() => new Shader
    {
        Code = """
            shader_type spatial;
            render_mode cull_disabled;
            uniform sampler2D map : source_color, filter_linear_mipmap;
            uniform sampler2D bumps : hint_normal, filter_linear_mipmap;
            uniform float glow = 1.0;
            void fragment() {
                vec3 c = texture(map, UV).rgb;
                float grey = dot(c, vec3(0.3, 0.5, 0.2));
                // What the map paints as glowing: bright, and red far above blue.
                float ember = smoothstep(0.3, 0.6, c.r - c.b) * smoothstep(0.55, 0.85, c.r);
                // Soot in patches, so it is not one flat black.
                float patches = 0.6 + 0.4 * sin(UV.x * 37.0 + sin(UV.y * 23.0) * 3.0) * sin(UV.y * 41.0);
                ALBEDO = mix(vec3(grey * grey) * 0.22 * patches, vec3(0.02, 0.012, 0.01), ember);
                ROUGHNESS = 0.92;
                METALLIC = 0.0;
                NORMAL_MAP = texture(bumps, UV).rgb;
                EMISSION = vec3(1.0, 0.24, 0.04) * ember * (0.2 + 0.9 * glow) * (0.85 + 0.15 * sin(TIME * 3.0 + UV.x * 40.0));
            }
            """,
    });

    // The ball of fire: a quad turned to the camera, white-hot in the middle, orange out to its rim, unfogged, and never
    // smaller than a few pixels however far off.
    private static readonly Lazy<ShaderMaterial> FireMaterial = new(() => new ShaderMaterial
    {
        Shader = new Shader
        {
            Code = """
                shader_type spatial;
                render_mode unshaded, blend_add, depth_draw_never, shadows_disabled, cull_disabled, fog_disabled;
                void vertex() {
                    float far = length((MODELVIEW_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz);
                    MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0], INV_VIEW_MATRIX[1], INV_VIEW_MATRIX[2], MODEL_MATRIX[3]);
                    VERTEX *= clamp(far / 400.0, 1.0, 3.0);
                }
                void fragment() {
                    float d = length(UV - vec2(0.5)) * 2.0;
                    float flicker = 0.9 + 0.1 * sin(TIME * 37.0);
                    vec3 rim = vec3(1.0, 0.42, 0.1) * smoothstep(1.0, 0.0, d) * 1.6;
                    vec3 core = vec3(1.0, 0.9, 0.7) * smoothstep(0.4, 0.0, d) * 5.0;
                    ALBEDO = (rim + core) * flicker;
                }
                """,
        },
    });

    // The mark's ring: a soft band of light at 0.86 of its half width (where the strike's reach ends, the decal being
    // 2.3 times the reach across), a faint glow inside it, and nothing at its edge; no line in it is sharp (its rim and
    // its ticks were, and from a machine's height the ring read as a flat bar with hard ends). Its colour carries the
    // shape too, since the decal's glow goes by the colour. Act 1's download draws its ring with it too (Game.FollowDownloadRing).
    internal static readonly Lazy<ImageTexture> Ring = new(() =>
    {
        const int Size = 256;
        var image = Image.CreateEmpty(Size, Size, false, Image.Format.Rgba8);
        for (var y = 0; y < Size; y++)
            for (var x = 0; x < Size; x++)
            {
                var (u, v) = ((x + 0.5f) / Size * 2 - 1, (y + 0.5f) / Size * 2 - 1);
                var d = Mathf.Sqrt(u * u + v * v);
                var rim = Mathf.Exp(-Mathf.Pow((d - 0.86f) / 0.09f, 2));
                var inside = 0.2f * (1 - Mathf.SmoothStep(0.4f, 0.9f, d)) + 0.12f;
                var a = Mathf.Clamp(0.85f * rim + inside, 0, 1) * (1 - Mathf.SmoothStep(0.9f, 1, d));
                image.SetPixel(x, y, new Color(a, a, a, a));
            }
        image.GenerateMipmaps();
        return ImageTexture.CreateFromImage(image);
    });
}
