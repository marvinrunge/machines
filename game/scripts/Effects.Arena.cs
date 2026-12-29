using Godot;

namespace Machines.Game;

// What the arena's abilities look like beside the ground they mark: shields, beams, strikes from the sky and a blade's cut. Built
// from the game's own effects. Arena is the remake's own addition.
public partial class Effects
{
    /// <summary>
    /// A shield's shell: hexagons that show at its rim and where it was struck, all round a machine or only a part of it ahead
    /// (<c>open</c>, the least cosine to its x axis). One material for all, told apart by instance uniforms.
    /// </summary>
    public static readonly Lazy<ShaderMaterial> ShieldSkin = new(() => new ShaderMaterial
    {
        Shader = new Shader
        {
            Code = """
                shader_type spatial;
                render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
                instance uniform vec3 colour = vec3(0.48, 0.8, 1.0);
                instance uniform float open = -1.0;
                instance uniform float strength = 1.0;
                instance uniform float struck = 0.0;
                varying vec3 from;

                void vertex() {
                    from = normalize(VERTEX);
                }

                // How near a place lies to the rim of its hexagon: 0 in its middle, 0.5 on the rim.
                float hex(vec2 p) {
                    const vec2 s = vec2(1.0, 1.7320508);
                    vec4 c = floor(vec4(p, p - vec2(0.5, 1.0)) / s.xyxy) + 0.5;
                    vec4 h = vec4(p - c.xy * s, p - (c.zw + 0.5) * s);
                    vec2 q = abs(dot(h.xy, h.xy) < dot(h.zw, h.zw) ? h.xy : h.zw);
                    return max(dot(q, s * 0.5), q.x);
                }

                void fragment() {
                    vec3 way = normalize(from);
                    float side = way.x - open;
                    if (side < 0.0) {
                        discard;
                    }
                    float rim = pow(1.0 - abs(dot(normalize(NORMAL), VIEW)), 3.0);
                    float border = open > -0.99 ? 1.0 - smoothstep(0.0, 0.05, side) : 0.0;
                    // The net is laid on from ahead, so that it lies even where the shield is looked at; it goes out towards the sides.
                    float net = smoothstep(0.42, 0.5, hex(way.zy * 5.0)) * smoothstep(0.1, 0.5, abs(way.x));
                    float sweep = 0.6 + 0.4 * sin(way.y * 9.0 - TIME * 5.0);
                    float lit = rim * 0.5 + border * 0.8 + net * (0.12 + 0.12 * sweep + 0.6 * struck) + 0.03 + 0.12 * struck;
                    ALBEDO = colour * lit * strength * 1.5;
                }
                """,
        },
    });

    /// <summary>A shield of a metre's radius, its x axis ahead; <paramref name="open"/> is -1 for one all round.</summary>
    public static MeshInstance3D NewShield(Color colour, float open)
    {
        var shield = new MeshInstance3D
        {
            Name = "SkillShield",
            Mesh = new SphereMesh { Radius = 1, Height = 2, RadialSegments = 40, Rings = 20 },
            MaterialOverride = ShieldSkin.Value,
            CastShadow = GeometryInstance3D.ShadowCastingSetting.Off,
        };
        shield.SetInstanceShaderParameter("colour", new Vector3(colour.R, colour.G, colour.B));
        shield.SetInstanceShaderParameter("open", open);
        return shield;
    }

    /// <summary>How high a builder's wall stands, metres.</summary>
    public const float WallHigh = 7;

    // The stations' wall in bare steel: theirs is blue, which on a red hero's would read as the enemy's.
    private static readonly Dictionary<Mesh, Mesh> SteelOf = [];

    private static Mesh Steel(Mesh wall)
    {
        if (SteelOf.TryGetValue(wall, out var known))
            return known;
        var steel = (Mesh)wall.Duplicate();
        for (var s = 0; s < steel.GetSurfaceCount(); s++)
        {
            if (steel.SurfaceGetMaterial(s)?.Duplicate() is not StandardMaterial3D look || look.AlbedoTexture?.GetImage() is not { } picture)
                continue;
            if (picture.IsCompressed())
                picture.Decompress();
            picture.ClearMipmaps();
            picture.Convert(Image.Format.Rgb8);
            if (picture.GetWidth() > 512)
                picture.Resize(512, 512 * picture.GetHeight() / picture.GetWidth(), Image.Interpolation.Bilinear);
            picture.AdjustBcs(1.5f, 1.05f, 0.12f);
            picture.GenerateMipmaps();
            look.AlbedoTexture = ImageTexture.CreateFromImage(picture);
            ((ArrayMesh)steel).SurfaceSetMaterial(s, look);
        }
        return SteelOf[wall] = steel;
    }

    /// <summary>
    /// A builder's wall (user 2026-12-29: "vielleicht wäre es cool, einfach eine echte Mauer zu haben"): the stations' own armoured wall
    /// <paramref name="model"/>, as wide as the ability closes; plain steel plates where there is none.
    /// </summary>
    public static Node3D NewWall(Machines.Sim.Survival.ArenaZone zone, Mesh? model)
    {
        var root = new Node3D { Name = "SteelWall" };
        var across = new Vector3(-zone.Way.Y, 0, zone.Way.X);
        var turned = new Basis(across, Vector3.Up, across.Cross(Vector3.Up));
        var mesh = model is ArrayMesh ? Steel(model) : model ?? new BoxMesh { Size = new Vector3(4, 2, 0.5f), Material = new StandardMaterial3D { AlbedoColor = new Color(0.3f, 0.31f, 0.33f), Metallic = 0.6f, Roughness = 0.5f } };
        var box = mesh.GetAabb();
        var scale = new Vector3(zone.Radius * 2 / box.Size.X, WallHigh / box.Size.Y, Mathf.Max(zone.Radius * 2 / box.Size.X, 1.1f / box.Size.Z));
        root.AddChild(new MeshInstance3D
        {
            Name = "Plates",
            Mesh = mesh,
            Transform = new Transform3D(turned * Basis.FromScale(scale), Vector3.Zero) * new Transform3D(Basis.Identity, -new Vector3(box.GetCenter().X, box.Position.Y + 0.5f / scale.Y, box.GetCenter().Z)),
        });
        return root;
    }

    /// <summary>Green sparks that rise over a field <paramref name="reach"/> metres round, while it is emitting: a repair field.</summary>
    public static GpuParticles3D MendingMotes(float reach, Color colour) => new()
    {
        Name = "MendingMotes",
        Amount = 90,
        Lifetime = 1.6f,
        Randomness = 0.5f,
        LocalCoords = false,
        Emitting = false,
        CastShadow = GeometryInstance3D.ShadowCastingSetting.Off,
        VisibilityAabb = new Aabb(-Vector3.One * reach * 1.5f, Vector3.One * reach * 3),
        DrawPass1 = Billboard(Soft, additive: true),
        ProcessMaterial = new ParticleProcessMaterial
        {
            EmissionShape = ParticleProcessMaterial.EmissionShapeEnum.Ring,
            EmissionRingAxis = Vector3.Up,
            EmissionRingRadius = reach * 0.95f,
            EmissionRingInnerRadius = 0,
            EmissionRingHeight = 0.2f,
            Direction = Vector3.Up,
            Spread = 8,
            InitialVelocityMin = 1.5f,
            InitialVelocityMax = 4.5f,
            Gravity = Vector3.Zero,
            TangentialAccelMin = 0.5f,
            TangentialAccelMax = 2,
            ScaleMin = 0.25f,
            ScaleMax = 0.6f,
            ColorRamp = Ramp((colour * 3) with { A = 0 }, (colour * 3) with { A = 1 }, (colour * 1.5f) with { A = 0 }),
        },
    };

    /// <summary>
    /// The sign of an atom, three rings about a core, that glows (<c>energy</c>) and burns whiter the more has gone into it
    /// (<c>load</c>): the Gorilla's back in an arena.
    /// </summary>
    public static readonly Lazy<ShaderMaterial> AtomSkin = new(() => new ShaderMaterial
    {
        Shader = new Shader
        {
            Code = """
                shader_type spatial;
                render_mode unshaded, blend_add, cull_back, depth_draw_never, shadows_disabled, fog_disabled;
                instance uniform vec3 colour = vec3(1.0, 0.62, 0.12);
                instance uniform float energy = 1.0;
                instance uniform float load = 0.0;

                float ring(vec2 p, float turn) {
                    vec2 q = vec2(cos(turn) * p.x - sin(turn) * p.y, sin(turn) * p.x + cos(turn) * p.y) / vec2(0.78, 0.3);
                    float d = abs(length(q) - 1.0) * 0.3;
                    return smoothstep(0.075, 0.03, d) + 0.35 * smoothstep(0.22, 0.0, d);
                }

                void fragment() {
                    vec2 p = UV * 2.0 - 1.0;
                    float r = length(p);
                    float lit = max(max(ring(p, 1.5708), ring(p, 0.5236)), ring(p, 2.618));
                    lit = max(lit, smoothstep(0.2, 0.12, r));
                    lit += 0.3 * smoothstep(0.95, 0.0, r);
                    ALBEDO = mix(colour, vec3(1.0, 0.95, 0.85), load * 0.8) * lit * energy * smoothstep(1.0, 0.85, r);
                }
                """,
        },
    });

    /// <summary>An atom's sign, <paramref name="width"/> metres across, looking along its z axis.</summary>
    public static MeshInstance3D NewAtomSign(Color colour, float width)
    {
        var sign = new MeshInstance3D
        {
            Name = "AtomSign",
            Mesh = new QuadMesh { Size = Vector2.One * width },
            MaterialOverride = AtomSkin.Value,
            CastShadow = GeometryInstance3D.ShadowCastingSetting.Off,
        };
        sign.SetInstanceShaderParameter("colour", new Vector3(colour.R, colour.G, colour.B));
        return sign;
    }

    /// <summary>A bank of grey smoke that lies on the ground and churns, <paramref name="reach"/> metres about the node, while it is emitting.</summary>
    public static GpuParticles3D SmokeBank(float reach) => new()
    {
        Name = "SmokeBank",
        Amount = 16,
        Lifetime = 2.6f,
        Preprocess = 0.4f,
        Randomness = 0.4f,
        LocalCoords = false,
        Emitting = false,
        CastShadow = GeometryInstance3D.ShadowCastingSetting.Off,
        VisibilityAabb = new Aabb(-Vector3.One * reach * 3, Vector3.One * reach * 6),
        DrawPass1 = Book("cloud", 8, 8, loop: true, fade: 1.5f),
        ProcessMaterial = new ParticleProcessMaterial
        {
            EmissionShape = ParticleProcessMaterial.EmissionShapeEnum.Box,
            EmissionBoxExtents = new Vector3(reach * 0.6f, 1.5f, reach * 0.6f),
            Direction = Vector3.Up,
            Spread = 80,
            InitialVelocityMin = 0.3f,
            InitialVelocityMax = 1.2f,
            Gravity = Vector3.Zero,
            ScaleMin = reach * 0.8f,
            ScaleMax = reach * 1.3f,
            ScaleCurve = Grow(0.4f),
            AngleMin = -180,
            AngleMax = 180,
            AnimSpeedMin = 0.8f,
            AnimSpeedMax = 1.2f,
            AnimOffsetMax = 1,
            ColorRamp = Ramp(new Color(0.5f, 0.52f, 0.55f, 0), new Color(0.46f, 0.48f, 0.5f, 0.85f), new Color(0.42f, 0.44f, 0.46f, 0), hold: 0.5f),
        },
    };

    /// <summary>One barrel's share of the Knight's steady beam: a white core in a wide glow and a ball of light at the muzzle, for a node whose -z points back from where it goes.</summary>
    public static Node3D NewBeam(Color colour, float reach)
    {
        var beam = new Node3D { Name = "SkillBeam" };
        beam.AddChild(FxShaders.NewStreak(colour, 5, 0.75f, reach, head: 0, flicker: 0.25f, white: 0.9f));
        beam.AddChild(FxShaders.NewStreak(colour, 1.8f, 2.3f, reach, head: 0, flicker: 0.35f, white: 0.1f));
        beam.AddChild(FxShaders.NewOrb(colour, 2.2f, 1.9f));
        return beam;
    }

    /// <summary>A streak of light between two points that is gone at once: a pulse, a cut, a strike from the sky.</summary>
    public void Bolt(Vector3 from, Vector3 to, Color colour, float thickness, float lasts)
    {
        var way = to - from;
        if (way.LengthSquared() < 0.01f)
            return;
        var bolt = FxShaders.NewStreak(colour, 4, thickness, way.Length(), head: 0, flicker: 0.2f);
        AddChild(bolt);
        bolt.GlobalPosition = from;
        bolt.LookAt(from - way, Mathf.Abs(way.Normalized().Y) > 0.98f ? Vector3.Right : Vector3.Up);
        Fade(bolt, lasts);
    }

    /// <summary>A blade's sweep: the blade itself at its head, and the light it leaves in the air behind it.</summary>
    private static readonly Lazy<ShaderMaterial> SweepSkin = new(() => new ShaderMaterial
    {
        Shader = new Shader
        {
            Code = """
                shader_type spatial;
                render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
                instance uniform vec3 colour = vec3(0.48, 0.8, 1.0);
                instance uniform float head = 0.0;
                instance uniform float fade = 1.0;
                void fragment() {
                    // UV.x runs along the sweep, UV.y from the grip to the tip.
                    float behind = head - UV.x;
                    float on = step(0.0, behind);
                    float tail = on * pow(clamp(1.0 - behind / 0.75, 0.0, 1.0), 2.0);
                    float rim = smoothstep(0.55, 0.93, UV.y) * smoothstep(1.0, 0.955, UV.y);
                    float body = smoothstep(0.12, 0.8, UV.y) * smoothstep(1.0, 0.95, UV.y);
                    float strands = 0.75 + 0.25 * sin(UV.y * 70.0 + sin(UV.x * 9.0) * 2.0);
                    float edge = on * smoothstep(0.05, 0.0, behind) * smoothstep(0.1, 0.25, UV.y) * smoothstep(1.0, 0.96, UV.y);
                    vec3 lit = colour * (tail * (body * 0.55 * strands + rim * 2.2)) + mix(colour, vec3(1.0), 0.75) * (edge * 3.0 + rim * tail * tail * 1.2);
                    ALBEDO = lit * fade;
                }
                """,
        },
    });

    /// <summary>
    /// A blade's cut (user 2026-12-29: a real stroke, no rays): one blade swung across before the machine from its right to its left,
    /// a little downwards, <paramref name="half"/> degrees to either side, with the light it draws behind it.
    /// </summary>
    public void Slash(Vector3 at, float yaw, float reach, float half, Color colour)
    {
        const int Steps = 28;
        const float Windup = 0.1f, Sweep = 0.17f, Inner = 0.16f;
        var (points, uvs, indices) = (new Vector3[(Steps + 1) * 2], new Vector2[(Steps + 1) * 2], new List<int>());
        for (var i = 0; i <= Steps; i++)
        {
            var share = i / (float)Steps;
            var angle = Mathf.DegToRad(half) * 1.15f * (1 - 2 * share);
            var way = new Vector3(MathF.Cos(angle), 0, MathF.Sin(angle));
            var drop = Vector3.Up * Mathf.Lerp(0.9f, -0.7f, share);
            (points[i * 2], uvs[i * 2]) = (way * reach * Inner, new Vector2(share, 0));
            (points[i * 2 + 1], uvs[i * 2 + 1]) = (way * reach + drop, new Vector2(share, 1));
            if (i < Steps)
                indices.AddRange([i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 1, i * 2 + 3, i * 2 + 2]);
        }
        var arrays = new Godot.Collections.Array();
        arrays.Resize((int)Mesh.ArrayType.Max);
        arrays[(int)Mesh.ArrayType.Vertex] = points;
        arrays[(int)Mesh.ArrayType.TexUV] = uvs;
        arrays[(int)Mesh.ArrayType.Index] = indices.ToArray();
        var mesh = new ArrayMesh();
        mesh.AddSurfaceFromArrays(Mesh.PrimitiveType.Triangles, arrays);
        var cut = new MeshInstance3D { Name = "Slash", Mesh = mesh, MaterialOverride = SweepSkin.Value, CastShadow = GeometryInstance3D.ShadowCastingSetting.Off };
        cut.SetInstanceShaderParameter("colour", new Vector3(colour.R, colour.G, colour.B));
        cut.SetInstanceShaderParameter("head", -1f);
        AddChild(cut);
        cut.GlobalTransform = new Transform3D(new Basis(Vector3.Up, -yaw), at);
        var tween = cut.CreateTween();
        tween.TweenInterval(Windup);
        tween.TweenMethod(Callable.From<float>(h => cut.SetInstanceShaderParameter("head", h)), 0f, 1f, Sweep).SetTrans(Tween.TransitionType.Sine).SetEase(Tween.EaseType.InOut);
        tween.TweenCallback(Callable.From(() => Light(at + new Vector3(MathF.Cos(yaw), 0, MathF.Sin(yaw)) * reach * 0.5f, colour, 2.5f, reach * 1.3f, 0.2f)));
        tween.TweenMethod(Callable.From<float>(f =>
        {
            cut.SetInstanceShaderParameter("fade", f);
            cut.SetInstanceShaderParameter("head", 1 + (1 - f) * 0.5f);
        }), 1f, 0f, 0.22f);
        tween.TweenCallback(Callable.From(cut.QueueFree));
    }
}
