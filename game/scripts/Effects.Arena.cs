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

    /// <summary>
    /// A builder's energy wall: tall panels with their corners cut off, folded against one another like a screen, of the same
    /// see-through plasma as the Knight's mantle, each standing on the ground where it is.
    /// </summary>
    public static Node3D NewWall(Machines.Sim.Survival.ArenaZone zone, Color colour)
    {
        const float High = 6.5f, Wide = 3.6f, Fold = 0.26f, Cut = 0.7f, Frame = 0.45f;
        var panels = Mathf.Max(2, Mathf.RoundToInt(zone.Radius * 2 / Wide));
        var wide = zone.Radius * 2 / panels;
        var root = new Node3D { Name = "EnergyWall", Position = ActorView.World(zone.At) };
        var (ahead, across) = (new Vector3(zone.Way.X, 0, zone.Way.Y), new Vector3(-zone.Way.Y, 0, zone.Way.X));
        var (points, normals, uvs, seconds, indices) = (new List<Vector3>(), new List<Vector3>(), new List<Vector2>(), new List<Vector2>(), new List<int>());
        for (var i = 0; i < panels; i++)
        {
            var side = (i + 0.5f) * wide - zone.Radius;
            var turn = i % 2 == 0 ? Fold : -Fold;
            var along = across * Mathf.Cos(turn) + ahead * Mathf.Sin(turn);
            var face = along.Cross(Vector3.Up).Normalized();
            var foot = ActorView.World(zone.At + new System.Numerics.Vector2(across.X, across.Z) * side) - root.Position + Vector3.Down * 0.6f;
            var half = wide / 2 / Mathf.Cos(Fold) - 0.08f;
            Vector2[] outer = [new(-half, 0), new(half, 0), new(half, High - Cut), new(half - Cut, High), new(Cut - half, High), new(-half, High - Cut)];
            Vector2[] inner = [new(Frame - half, 0), new(half - Frame, 0), new(half - Frame, High - Cut - Frame * 0.6f), new(half - Cut - Frame * 0.6f, High - Frame), new(Cut + Frame * 0.6f - half, High - Frame), new(Frame - half, High - Cut - Frame * 0.6f)];
            foreach (var back in new[] { false, true })
            {
                int Corner(Vector2 at, float edge)
                {
                    var point = foot + along * at.X + Vector3.Up * at.Y;
                    points.Add(point);
                    normals.Add(back ? -face : face);
                    uvs.Add(new Vector2(point.X, point.Y));
                    seconds.Add(new Vector2(point.Z, edge));
                    return points.Count - 1;
                }
                void Face(int a, int b, int c) => indices.AddRange(back ? [a, c, b] : [a, b, c]);
                var rim = outer.Select(p => Corner(p, 1)).ToArray();
                var core = inner.Select(p => Corner(p, 0)).ToArray();
                for (var k = 0; k < rim.Length; k++)
                {
                    var next = (k + 1) % rim.Length;
                    Face(rim[k], rim[next], core[k]);
                    Face(core[k], rim[next], core[next]);
                    if (k is > 0 and < 5)
                        Face(core[0], core[k], core[next]);
                }
            }
        }
        var arrays = new Godot.Collections.Array();
        arrays.Resize((int)Mesh.ArrayType.Max);
        arrays[(int)Mesh.ArrayType.Vertex] = points.ToArray();
        arrays[(int)Mesh.ArrayType.Normal] = normals.ToArray();
        arrays[(int)Mesh.ArrayType.TexUV] = uvs.ToArray();
        arrays[(int)Mesh.ArrayType.TexUV2] = seconds.ToArray();
        arrays[(int)Mesh.ArrayType.Index] = indices.ToArray();
        var mesh = new ArrayMesh();
        mesh.AddSurfaceFromArrays(Mesh.PrimitiveType.Triangles, arrays);
        var skin = new MeshInstance3D { Name = "Panels", Mesh = mesh, MaterialOverride = FormShell.Look.Value, CastShadow = GeometryInstance3D.ShadowCastingSetting.Off };
        skin.SetInstanceShaderParameter("colour", new Vector3(colour.R, colour.G, colour.B));
        skin.SetInstanceShaderParameter("strength", 1.3f);
        root.AddChild(skin);
        return root;
    }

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

    /// <summary>The ion strike: a column from the sky as wide as its hard middle, and the ground torn up under it.</summary>
    public void SkyStrike(Vector3 at, float radius, Color colour)
    {
        Bolt(at, at + Vector3.Up * 160, colour, radius * 1.5f, 0.55f);
        Bolt(at, at + Vector3.Up * 160, Colors.White, radius * 0.6f, 0.35f);
        Explosion(at + Vector3.Up, radius * 0.9f);
        Blast(at, radius, colour);
        LocatePulse(at, radius * 1.5f, colour);
        SparkShower(at + Vector3.Up, Vector3.Up, 40, colour);
    }

    /// <summary>A blade's cut: a fan of light before the machine, swept across.</summary>
    public void Slash(Vector3 at, float yaw, float reach, float half, Color colour)
    {
        const int Steps = 9;
        for (var i = 0; i < Steps; i++)
        {
            var angle = yaw + Mathf.DegToRad(half) * (2f * i / (Steps - 1) - 1);
            var way = new Vector3(MathF.Cos(angle), 0, MathF.Sin(angle));
            Bolt(at + way * reach * 0.3f, at + way * reach, colour, 1.3f, 0.3f + 0.04f * i);
        }
        Light(at, colour, 4, reach * 1.6f, 0.25f);
    }
}
