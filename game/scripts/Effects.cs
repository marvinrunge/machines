using Godot;

namespace Machines.Game;

/// <summary>
/// The remake's battle effects, in place of the plain beams and flashes of the classic look: muzzle flashes,
/// glowing bolts that fly at the weapon's speed, sparks where they hit, explosions of fire, smoke and debris
/// with a flash of light, and scorch marks that stay on the ground for a while. Everything is made in code from
/// a few generated textures, and each effect frees itself.
/// </summary>
public partial class Effects : Node3D
{
    private const int MaxLights = 10, MaxScorches = 80;

    private readonly Queue<Decal> _scorches = new();
    private int _lights;

    // Shots are in Effects.Shots.cs, impacts and explosions in Effects.Impacts.cs.

    /// <summary>Bolters, the autocannon, flamethrowers and electric chargers puff out smoke as they fire (MachPhysSmokeCloud).</summary>
    private static bool Smokes(string weapon) =>
        weapon.Contains("BOLTER") || weapon == "AUTO_CANNON" || weapon.StartsWith("FLAME_THROWER") || weapon.StartsWith("ELECTRIC");

    /// <summary>Three grey wisps rising from the muzzle and spreading as they thin out.</summary>
    private void FiringSmoke(Vector3 at) =>
        Burst(at, amount: 3, lifetime: 1.2f, texture: Soft, new ParticleProcessMaterial
        {
            Direction = Vector3.Up,
            Spread = 25,
            InitialVelocityMin = 1,
            InitialVelocityMax = 2,
            Gravity = Vector3.Zero,
            DampingMin = 0.5f,
            DampingMax = 1,
            ScaleMin = 0.8f,
            ScaleMax = 1.3f,
            ScaleCurve = Grow(0.4f),
            ColorRamp = Ramp(new Color(0.55f, 0.55f, 0.55f, 0), new Color(0.5f, 0.5f, 0.5f, 0.45f), new Color(0.55f, 0.55f, 0.55f, 0)),
        }, additive: false);

    /// <summary>Wisps of a colour, <paramref name="size"/> metres across, doubling as they fade (MachPhysSmokeCloud).</summary>
    private void Wisps(Vector3 at, int amount, float size, float rise, Color colour, float strength = 0.5f) =>
        Burst(at, amount, lifetime: 1.2f, texture: Soft, new ParticleProcessMaterial
        {
            Direction = Vector3.Up,
            Spread = 15,
            InitialVelocityMin = rise * 0.7f,
            InitialVelocityMax = rise * 1.3f,
            Gravity = Vector3.Zero,
            DampingMin = 0.5f,
            DampingMax = 1,
            ScaleMin = size * 0.9f,
            ScaleMax = size * 1.1f,
            ScaleCurve = Grow(0.5f),
            ColorRamp = Ramp(new Color(colour, 0), new Color(colour, strength), new Color(colour, 0)),
        }, additive: false);

    /// <summary>
    /// The electric charger fires (MachPhysElectroCharger::fire, createElectro): white smoke and a white flash at its
    /// muzzle, a blue light on the machine through the burst, and purple smoke at four points along the bolt.
    /// </summary>
    public void ChargerFires(Vector3 from, Vector3 to, float flashSize)
    {
        Wisps(from, 3, 1.5f, 1.7f, Colors.White);
        Glow(from, Colors.White * 4, flashSize, 0.25f);
        Light(from, new Color(0.32f, 0.86f, 1f), 3, 4, 0.35f);
        for (var i = 0; i < 4; i++)
            Wisps(from.Lerp(to, i / 3f), 1, 5.5f, 0, new Color(0.72f, 0.24f, 0.77f), 0.35f);
    }

    /// <summary>When the lightning has run its <paramref name="delay"/> over a machine, black smoke comes from its faceplate (MachPhysElectroCharger::applyVictimAnimation).</summary>
    public void FaceplateSmoke(ActorView victim, float delay)
    {
        if (!victim.IsBuilding)
            GetTree().CreateTimer(delay).Timeout += () =>
            {
                if (IsInstanceValid(this) && IsInstanceValid(victim) && victim.FaceplateTop is { } plate)
                    Wisps(plate.Top, 3, plate.Width * 4, 0, Colors.Black);
            };
    }

    /// <summary>An area weapon goes off: a big flash and a scorch the size of its reach.</summary>
    public void Blast(Vector3 at, float radius, Color colour)
    {
        Light(at + Vector3.Up * 6, colour, 10, radius * 2.5f, 1.2f);
        Glow(at + Vector3.Up * 3, colour * 6, radius * 0.6f, 0.4f);
        Scorch(at, radius * 1.4f);
    }

    // ---- ground ---------------------------------------------------------------------------------

    /// <summary>
    /// Dust thrown up from the ground at once over a patch <paramref name="extents"/> wide each way from its middle, low and
    /// spreading, in the planet's ground colour: tracks biting in or letting go, a tower set down on its site.
    /// </summary>
    public void KickUp(Vector3 at, Vector2 extents) =>
        Burst(at, amount: Math.Clamp((int)(extents.X * extents.Y), 8, 28), lifetime: 1.6f, texture: GraphicsSettings.Effects ? Particle("smoke_04") : Soft, new ParticleProcessMaterial
        {
            EmissionShape = ParticleProcessMaterial.EmissionShapeEnum.Box,
            EmissionBoxExtents = new Vector3(extents.X, 0.2f, extents.Y),
            Direction = Vector3.Up,
            Spread = 70,
            InitialVelocityMin = 1,
            InitialVelocityMax = 3,
            Gravity = new Vector3(0, -0.6f, 0),
            DampingMin = 1,
            DampingMax = 2,
            ScaleMin = 2,
            ScaleMax = 3.5f,
            ScaleCurve = Grow(0.5f),
            AngleMin = -180,
            AngleMax = 180,
            ColorRamp = Ramp(DustTint with { A = 0 }, DustTint with { A = 0.55f }, DustTint.Darkened(0.05f) with { A = 0 }),
        }, additive: false);

    /// <summary>
    /// A geo locator's pulse going out over the ground: a ring of light in <paramref name="colour"/>, printed on the ground as
    /// it lies, that runs from the locator out to <paramref name="reach"/> metres in about two thirds of a second and fades
    /// as it gets there. It shines by itself, by night as by day. Only the ground takes it.
    /// </summary>
    public void LocatePulse(Vector3 at, float reach, Color colour)
    {
        const float Out = 0.7f, Gone = 1, Energy = 1.6f;
        var decal = new Decal
        {
            TextureAlbedo = Ring,
            TextureEmission = RingGlow,
            EmissionEnergy = Energy,
            Modulate = colour,
            Size = new Vector3(4, 80, 4),
            UpperFade = 0.1f,
            LowerFade = 0.1f,
            CullMask = TerrainBuilder.GroundLayer,
        };
        AddChild(decal);
        decal.GlobalPosition = at;
        // The ring texture's rim lies at 0.86 of its half size: the decal grows until the rim stands at the reach.
        var run = decal.CreateTween().SetParallel();
        run.TweenProperty(decal, "size", new Vector3(reach * 2 / 0.86f, 80, reach * 2 / 0.86f), Out).SetEase(Tween.EaseType.Out).SetTrans(Tween.TransitionType.Quad);
        run.TweenProperty(decal, "modulate:a", 0f, Gone - Out * 0.5f).SetDelay(Out * 0.5f);
        run.TweenProperty(decal, "emission_energy", 0f, Gone - Out * 0.5f).SetDelay(Out * 0.5f);
        run.Chain().TweenCallback(Callable.From(decal.QueueFree));
    }

    /// <summary>A dark burn on the ground that fades away after a minute.</summary>
    public void Scorch(Vector3 at, float size)
    {
        var decal = new Decal
        {
            TextureAlbedo = Burn,
            Size = new Vector3(size, 12, size),
            Modulate = new Color(1, 1, 1, 0.85f),
            UpperFade = 0.2f,
            LowerFade = 0.2f,
            CullMask = TerrainBuilder.GroundLayer,
        };
        AddChild(decal);
        decal.GlobalPosition = at;
        decal.RotateY((float)GD.RandRange(0, Mathf.Tau));
        _scorches.Enqueue(decal);
        if (_scorches.Count > MaxScorches && _scorches.Dequeue() is { } oldest && IsInstanceValid(oldest))
            oldest.QueueFree();
        var fade = decal.CreateTween();
        fade.TweenInterval(45);
        fade.TweenProperty(decal, "modulate:a", 0f, 15);
        fade.TweenCallback(Callable.From(decal.QueueFree));
    }

    private const int MaxTreadMarks = 300;
    private readonly Queue<Decal> _treadMarks = new();

    /// <summary>
    /// A stretch of the marks a tracked or wheeled machine leaves on the ground: two ribbed stripes as far apart as
    /// it is wide, along its heading, fading after half a minute. Only the ground takes them.
    /// </summary>
    public void TreadMark(Vector3 at, float yaw, float width, float length)
    {
        var decal = new Decal
        {
            TextureAlbedo = Treads,
            Size = new Vector3(length, 3, width),
            Modulate = new Color(1, 1, 1, 0.55f),
            UpperFade = 0.3f,
            LowerFade = 0.3f,
            CullMask = TerrainBuilder.GroundLayer,
        };
        AddChild(decal);
        decal.GlobalPosition = at;
        decal.Rotation = new Vector3(0, yaw, 0);
        _treadMarks.Enqueue(decal);
        if (_treadMarks.Count > MaxTreadMarks && _treadMarks.Dequeue() is { } oldest && IsInstanceValid(oldest))
            oldest.QueueFree();
        var fade = decal.CreateTween();
        fade.TweenInterval(20);
        fade.TweenProperty(decal, "modulate:a", 0f, 10);
        fade.TweenCallback(Callable.From(decal.QueueFree));
    }

    /// <summary>Two dark ribbed stripes along the picture's length, clear between and beside them.</summary>
    private static readonly Texture2D Treads = MakeTreads();

    private static Texture2D MakeTreads()
    {
        const int length = 64, width = 32;
        var image = Image.CreateEmpty(length, width, false, Image.Format.Rgba8);
        image.Fill(new Color(0.1f, 0.08f, 0.06f, 0));
        foreach (var (from, to) in new[] { (1, 9), (23, 31) })
            for (var y = from; y < to; y++)
                for (var x = 0; x < length; x++)
                {
                    // Ribs across the stripe, a little darker at its middle.
                    var rib = x % 8 < 5 ? 0.8f : 0.45f;
                    var middle = 1 - Mathf.Abs((y - (from + to) / 2f) / ((to - from) / 2f)) * 0.4f;
                    image.SetPixel(x, y, new Color(0.1f, 0.08f, 0.06f, rib * middle));
                }
        image.GenerateMipmaps();
        return ImageTexture.CreateFromImage(image);
    }

    /// <summary>
    /// A particle picture from game/assets/particles (Kenney's Particle Pack, CC0), or the soft spot when it is missing.
    /// Imported pictures load as resources; ones not yet imported (a fresh checkout run without the editor) straight from
    /// their file.
    /// </summary>
    public static Texture2D Particle(string name)
    {
        lock (Particles)
        {
            if (Particles.TryGetValue(name, out var cached))
                return cached;
            var start = HitchLog.Start;
            // "flipbooks/billow" names one of the animated sheets rendered in Blender (tools/blender/flipbooks.py).
            var path = $"res://assets/particles/{name}.png";
            Texture2D texture = Soft;
            if (ResourceLoader.Exists(path))
                texture = GD.Load<Texture2D>(path);
            else if (Image.LoadFromFile(ProjectSettings.GlobalizePath(path)) is { } image && !image.IsEmpty())
            {
                image.GenerateMipmaps();
                texture = ImageTexture.CreateFromImage(image);
            }
            HitchLog.Loaded($"particle {name}", start);
            return Particles[name] = texture;
        }
    }

    private static readonly Dictionary<string, Texture2D> Particles = [];

    /// <summary>The names of every particle picture (see <see cref="Particle"/>), for <see cref="Warmup"/>.</summary>
    public static IEnumerable<string> ParticleNames(string folder = "")
    {
        foreach (var entry in ResourceLoader.ListDirectory($"res://assets/particles/{folder}"))
        {
            if (entry.EndsWith('/'))
                foreach (var inner in ParticleNames(folder + entry))
                    yield return inner;
            else if (entry.EndsWith(".png", StringComparison.OrdinalIgnoreCase))
                yield return folder + entry[..^4];
        }
    }

    /// <summary>The colour of the dust machines kick up: the planet's ground (sand by default; see Weather).</summary>
    public static Color DustTint { get; set; } = new(0.72f, 0.62f, 0.48f);

    /// <summary>A puff of dust kicked up behind a moving machine.</summary>
    public static GpuParticles3D DustTrail()
    {
        var dust = new GpuParticles3D
        {
            Amount = 10,
            Lifetime = 1.4f,
            Emitting = false,
            LocalCoords = false,
            CastShadow = GeometryInstance3D.ShadowCastingSetting.Off,
            // Billowing puffs in the remake look, the soft spot in the classic one.
            DrawPass1 = Billboard(GraphicsSettings.Effects ? Particle("smoke_04") : Soft, additive: false),
            ProcessMaterial = new ParticleProcessMaterial
            {
                EmissionShape = ParticleProcessMaterial.EmissionShapeEnum.Box,
                EmissionBoxExtents = new Vector3(1, 0.1f, 1),
                Direction = Vector3.Up,
                Spread = 50,
                InitialVelocityMin = 0.3f,
                InitialVelocityMax = 1.2f,
                Gravity = new Vector3(0, 0.3f, 0),
                ScaleMin = 2.2f,
                ScaleMax = 4f,
                ScaleCurve = Grow(0.35f),
                AngleMin = -180,
                AngleMax = 180,
                ColorRamp = Ramp(DustTint with { A = 0 }, DustTint with { A = 0.35f }, DustTint.Darkened(0.05f) with { A = 0 }),
            },
        };
        return dust;
    }

    /// <summary>
    /// A chimney's smoke (MachPhysSmokePlume) while it is <see cref="GpuParticles3D.Emitting"/>: puffs that rise
    /// <paramref name="height"/> metres over <paramref name="rise"/> seconds with a little drift, swelling to
    /// about <paramref name="size"/> halfway and thinning out at the top. <paramref name="wisps"/>, the original's
    /// puffs per plume, sets how thick it is.
    /// </summary>
    public static GpuParticles3D Plume(int wisps, float rise, float height, float size, Color colour)
    {
        var swell = new Curve();
        swell.AddPoint(new Vector2(0, 0.2f));
        swell.AddPoint(new Vector2(0.5f, 1));
        swell.AddPoint(new Vector2(1, 0.7f));
        return new GpuParticles3D
        {
            Amount = Math.Max(1, wisps) * 6,
            Lifetime = rise,
            Randomness = 0.3f,
            Emitting = false,
            LocalCoords = false,
            CastShadow = GeometryInstance3D.ShadowCastingSetting.Off,
            VisibilityAabb = new Aabb(new Vector3(-size * 2, -size, -size * 2), new Vector3(size * 4, height + size * 2, size * 4)),
            DrawPass1 = Billboard(Soft, additive: false),
            ProcessMaterial = new ParticleProcessMaterial
            {
                Direction = Vector3.Up,
                // The original's path wanders a tenth of the height either way.
                Spread = 6,
                InitialVelocityMin = height / rise * 0.9f,
                InitialVelocityMax = height / rise * 1.1f,
                Gravity = Vector3.Zero,
                ScaleMin = size * 0.9f,
                ScaleMax = size * 1.3f,
                ScaleCurve = new CurveTexture { Curve = swell },
                AngleMin = 0,
                AngleMax = 360,
                ColorRamp = Ramp(new Color(colour, colour.A * 0.6f), colour, new Color(colour, 0)),
            },
        };
    }

    /// <summary>
    /// The smoke of a damaged building, set emitting: the original's puffs in its <paramref name="colour"/>, or in the remake's
    /// effects a filmed column, grey at first and black when <paramref name="thick"/>, from <paramref name="height"/> metres of
    /// building <paramref name="width"/> wide (user 2026-12-25, of the original's colours: "Verbessere beide Schwächen").
    /// </summary>
    public static GpuParticles3D BuildingSmoke(float height, float width, (float R, float G, float B) colour, bool thick)
    {
        if (!GraphicsSettings.Effects)
            return Plume(5, 4, height + 4, width * 0.5f, new Color(colour.R, colour.G, colour.B, 0.7f));
        const float life = 7;
        var (rise, puff) = ((height + 6) * 1.7f, Mathf.Clamp(width * 0.42f, 2, 16));
        var tint = thick ? new Color(0.09f, 0.08f, 0.075f) : new Color(0.27f, 0.25f, 0.235f);
        return Bigger(new GpuParticles3D
        {
            Name = "BuildingSmoke",
            Amount = thick ? 26 : 18,
            Lifetime = life,
            Randomness = 0.3f,
            LocalCoords = false,
            Emitting = false,
            CastShadow = GeometryInstance3D.ShadowCastingSetting.Off,
            DrawPass1 = Book("cloud", 8, 8, loop: true, fade: puff * 0.35f),
            ProcessMaterial = new ParticleProcessMaterial
            {
                EmissionShape = ParticleProcessMaterial.EmissionShapeEnum.Sphere,
                EmissionSphereRadius = puff * 0.25f,
                // It leans a little with the wind and slows as it climbs.
                Direction = new Vector3(0.16f, 1, 0.08f).Normalized(),
                Spread = 7,
                InitialVelocityMin = rise / life * 1.1f,
                InitialVelocityMax = rise / life * 1.5f,
                DampingMin = rise / life * 0.06f,
                DampingMax = rise / life * 0.1f,
                Gravity = Vector3.Zero,
                ScaleMin = puff * 0.9f,
                ScaleMax = puff * 1.5f,
                ScaleCurve = Grow(0.3f),
                AngleMin = -180,
                AngleMax = 180,
                AngularVelocityMin = -8,
                AngularVelocityMax = 8,
                AnimSpeedMin = 0.25f,
                AnimSpeedMax = 0.45f,
                AnimOffsetMax = 1,
                ColorRamp = Ramp(tint with { A = 0 }, tint with { A = thick ? 0.85f : 0.6f }, tint.Lightened(0.12f) with { A = 0 }, hold: 0.18f),
            },
        }, rise + puff * 3);
    }

    /// <summary>
    /// Black puffs (MachPhysSmokeCloud): every <paramref name="period"/> seconds so many at once, <paramref name="size"/>
    /// metres across, doubling as they rise <paramref name="rise"/> metres and fade in their second; set it emitting.
    /// </summary>
    public static GpuParticles3D Puffs(int wisps, float period, float rise, float size)
    {
        var life = 1 / period;
        var swell = new Curve();
        swell.AddPoint(new Vector2(0, 0.5f));
        swell.AddPoint(new Vector2(life, 1));
        swell.AddPoint(new Vector2(1, 1));
        var black = new Color(0.02f, 0.02f, 0.02f);
        return new GpuParticles3D
        {
            Amount = wisps,
            Lifetime = period,
            Explosiveness = 1,
            Emitting = false,
            LocalCoords = false,
            CastShadow = GeometryInstance3D.ShadowCastingSetting.Off,
            VisibilityAabb = new Aabb(new Vector3(-size * 2, -size * 2, -size * 2), new Vector3(size * 4, rise + size * 4, size * 4)),
            DrawPass1 = Billboard(Soft, additive: false),
            ProcessMaterial = new ParticleProcessMaterial
            {
                Direction = Vector3.Up,
                Spread = 0,
                InitialVelocityMin = rise,
                InitialVelocityMax = rise,
                Gravity = Vector3.Zero,
                ScaleMin = size * 2,
                ScaleMax = size * 2,
                ScaleCurve = new CurveTexture { Curve = swell },
                AngleMin = 0,
                AngleMax = 360,
                ColorRamp = new GradientTexture1D
                {
                    Gradient = new Gradient
                    {
                        Offsets = [0, life * 0.3f, life, 1],
                        Colors = [new Color(black, 0.8f), new Color(black, 0.8f), new Color(black, 0), new Color(black, 0)],
                    },
                },
            },
        };
    }

    /// <summary>
    /// The vapour a missile leaves behind it (MachPhysVapourTrail: sixteen puffs of about 1.5 m), white turning
    /// grey as the puffs swell and thin out; set it emitting at the missile's tail.
    /// </summary>
    public static GpuParticles3D VapourTrail() => VapourTrail(new Color(1, 1, 1));

    /// <summary>
    /// The trail in the colour its weapon gives it (parmdata.dat's TRAIL lines): each puff a sprite of 1.5 m that swells
    /// from half its size to five and a half times it (MachPhysVapourPuff::scalePlanPtr).
    /// </summary>
    public static GpuParticles3D VapourTrail(Color colour) => new()
    {
        Name = "Trail",
        Amount = 16,
        Lifetime = 1.1f,
        LocalCoords = false,
        CastShadow = GeometryInstance3D.ShadowCastingSetting.Off,
        DrawPass1 = Billboard(Soft, additive: false),
        ProcessMaterial = new ParticleProcessMaterial
        {
            Spread = 180,
            InitialVelocityMin = 0,
            InitialVelocityMax = 0.4f,
            Gravity = new Vector3(0, 0.3f, 0),
            ScaleMin = 7.4f,
            ScaleMax = 8.25f,
            ScaleCurve = Grow(0.09f),
            ColorRamp = Ramp(new Color(0.9f * colour.R, 0.9f * colour.G, 0.9f * colour.B, 0.6f), new Color(0.75f * colour.R, 0.75f * colour.G, 0.75f * colour.B, 0.4f),
                new Color(0.6f * colour.R, 0.6f * colour.G, 0.6f * colour.B, 0)),
        },
    };

    /// <summary>
    /// Flames licking up from a badly damaged machine or building (MachPhysDoublesidedFlame, MachPhysSTFFlame)
    /// over <paramref name="width"/> metres, about <paramref name="height"/> metres high, while it is emitting; in the
    /// remake's effects the filmed fire the mothership burns with in the cutscene (Unity Labs' FireBall02, as
    /// <see cref="HullFire"/>): fireballs boiling up out of the wound, rising and swelling as they burn out.
    /// </summary>
    public static GpuParticles3D DamageFire(float width, float height) => GraphicsSettings.Effects ? new()
    {
        Name = "DamageFire",
        Amount = 14,
        Lifetime = 1.3f,
        LocalCoords = false,
        Emitting = false,
        CastShadow = GeometryInstance3D.ShadowCastingSetting.Off,
        DrawPass1 = Book("fireball_loop", 8, 8, additive: true, loop: true, fade: Mathf.Max(width * 0.5f, 1)),
        ProcessMaterial = new ParticleProcessMaterial
        {
            EmissionShape = ParticleProcessMaterial.EmissionShapeEnum.Box,
            EmissionBoxExtents = new Vector3(width * 0.35f, 0.2f, width * 0.35f),
            Direction = Vector3.Up,
            Spread = 14,
            InitialVelocityMin = height / 1.3f * 0.35f,
            InitialVelocityMax = height / 1.3f * 0.6f,
            Gravity = new Vector3(0, height * 0.25f, 0),
            ScaleMin = Mathf.Max(width, height * 0.5f) * 0.75f,
            ScaleMax = Mathf.Max(width, height * 0.5f) * 1.15f,
            ScaleCurve = Grow(0.45f),
            AngleMin = -180,
            AngleMax = 180,
            AnimSpeedMin = 0.8f,
            AnimSpeedMax = 1.2f,
            AnimOffsetMax = 1,
            ColorRamp = Ramp(new Color(1.4f, 1.2f, 1f, 0), new Color(1.5f, 1.15f, 0.9f, 1), new Color(0.5f, 0.25f, 0.12f, 0), hold: 0.2f),
        },
    } : new()
    {
        Name = "DamageFire",
        Amount = 18,
        Lifetime = 0.7f,
        LocalCoords = false,
        Emitting = false,
        CastShadow = GeometryInstance3D.ShadowCastingSetting.Off,
        DrawPass1 = Billboard(Soft, additive: true),
        ProcessMaterial = new ParticleProcessMaterial
        {
            EmissionShape = ParticleProcessMaterial.EmissionShapeEnum.Box,
            EmissionBoxExtents = new Vector3(width / 2, 0.2f, width / 2),
            Direction = Vector3.Up,
            Spread = 10,
            InitialVelocityMin = height / 0.7f * 0.8f,
            InitialVelocityMax = height / 0.7f * 1.2f,
            Gravity = Vector3.Zero,
            ScaleMin = width * 0.7f,
            ScaleMax = width * 1.1f,
            ScaleCurve = Grow(0.6f),
            ColorRamp = Ramp(new Color(2.6f, 1.4f, 0.4f), new Color(2f, 0.6f, 0.1f, 0.8f), new Color(0.4f, 0.08f, 0.02f, 0)),
        },
    };

    // ---- building blocks ------------------------------------------------------------------------

    private void Burst(Vector3 at, int amount, float lifetime, Texture2D texture, ParticleProcessMaterial process, bool additive) =>
        Burst(at, amount, lifetime, Billboard(texture, additive), process);

    /// <summary>
    /// Particles thrown out all at once and freed when they are gone, each drawn as <paramref name="look"/>; turned
    /// to <paramref name="facing"/> (its -z), which the process's direction follows.
    /// </summary>
    private GpuParticles3D Burst(Vector3 at, int amount, float lifetime, Mesh look, ParticleProcessMaterial process,
        float explosiveness = 0.9f, Vector3? facing = null)
    {
        var particles = new GpuParticles3D
        {
            Amount = Math.Max(1, amount),
            Lifetime = lifetime,
            OneShot = true,
            Explosiveness = explosiveness,
            LocalCoords = false,
            CastShadow = GeometryInstance3D.ShadowCastingSetting.Off,
            ProcessMaterial = process,
            DrawPass1 = look,
        };
        AddChild(particles);
        particles.GlobalPosition = at;
        if (facing is { } towards && towards.LengthSquared() > 0.0001f)
            particles.LookAt(at + towards, Mathf.Abs(towards.Normalized().Y) > 0.98f ? Vector3.Right : Vector3.Up);
        particles.Emitting = true;
        GetTree().CreateTimer(lifetime + 0.5).Timeout += particles.QueueFree;
        return particles;
    }

    /// <summary>
    /// A particle quad playing one of the flipbooks rendered in Blender (<c>flipbooks/name</c>, 4 by 4 frames) once
    /// over each particle's life (the process sets AnimSpeed 1); <paramref name="tall"/> ones are twice as high as wide.
    /// <paramref name="grey"/> ones lose their colour (each pixel as bright as its brightest channel), for the
    /// process's colours to tint: the bee bomb's blue fire.
    /// </summary>
    internal static QuadMesh Flipbook(string name, bool additive = false, bool tall = false, bool grey = false)
    {
        var key = $"{name}|{additive}|{tall}|{grey}";
        if (Flipbooks.TryGetValue(key, out var cached))
            return cached;
        var texture = Particle($"flipbooks/{name}");
        var mesh = Billboard(grey ? Greyed(texture) : texture, additive);
        var material = (StandardMaterial3D)mesh.Material;
        (material.ParticlesAnimHFrames, material.ParticlesAnimVFrames, material.ParticlesAnimLoop) = (4, 4, false);
        if (tall)
            mesh.Size = new Vector2(1, 2);
        return Flipbooks[key] = mesh;
    }

    private static readonly Dictionary<string, QuadMesh> Flipbooks = [];

    private static Texture2D Greyed(Texture2D texture)
    {
        var image = texture.GetImage();
        if (image.IsCompressed())
            image.Decompress();
        image.ClearMipmaps();
        image.Convert(Image.Format.Rgba8);
        var data = image.GetData();
        for (var i = 0; i < data.Length; i += 4)
            data[i] = data[i + 1] = data[i + 2] = Math.Max(data[i], Math.Max(data[i + 1], data[i + 2]));
        var grey = Image.CreateFromData(image.GetWidth(), image.GetHeight(), false, Image.Format.Rgba8, data);
        grey.GenerateMipmaps();
        return ImageTexture.CreateFromImage(grey);
    }

    /// <summary>A brief glowing sprite (muzzle flash, blast core).</summary>
    private void Glow(Vector3 at, Color colour, float size, float duration)
    {
        var sprite = new MeshInstance3D
        {
            Mesh = new QuadMesh { Size = new Vector2(size, size) },
            MaterialOverride = Sprite(Soft, colour, additive: true),
            CastShadow = GeometryInstance3D.ShadowCastingSetting.Off,
        };
        AddChild(sprite);
        sprite.GlobalPosition = at;
        var tween = sprite.CreateTween();
        tween.TweenProperty(sprite, "scale", Vector3.One * 1.6f, duration);
        tween.TweenCallback(Callable.From(sprite.QueueFree));
    }

    /// <summary>
    /// How much a shot's or a blast's light shows in the volumetric fog: on a story's smoky deck the plasma's green flashes lit
    /// the whole fogged chamber, and Erwischt's emergency darkness read as green flashes; elsewhere as before.
    /// </summary>
    private static float FogShare => GraphicsSettings.Story ? 0.15f : 1f;

    /// <summary>A short flash of light; only a few at a time, as lights are the costly part.</summary>
    private void Light(Vector3 at, Color colour, float energy, float range, float duration)
    {
        if (_lights >= MaxLights)
            return;
        _lights++;
        var light = new OmniLight3D { LightColor = colour, LightEnergy = energy, OmniRange = range, ShadowEnabled = false, LightVolumetricFogEnergy = FogShare };
        AddChild(light);
        light.GlobalPosition = at;
        var tween = light.CreateTween();
        tween.TweenProperty(light, "light_energy", 0f, duration);
        tween.TweenCallback(Callable.From(() =>
        {
            _lights--;
            light.QueueFree();
        }));
    }

    // A light that stays as it is until it goes out, a colour over 1 being its strength, as the original's are.
    private void SteadyLight(Vector3 at, Color colour, float range, float duration)
    {
        if (_lights >= MaxLights)
            return;
        _lights++;
        var strength = Mathf.Max(1, Mathf.Max(colour.R, Mathf.Max(colour.G, colour.B)));
        var light = new OmniLight3D
        {
            LightColor = new Color(colour.R / strength, colour.G / strength, colour.B / strength),
            LightEnergy = 2 * Mathf.Sqrt(strength),
            OmniRange = range,
            ShadowEnabled = false,
            LightVolumetricFogEnergy = FogShare,
        };
        AddChild(light);
        light.GlobalPosition = at;
        var tween = light.CreateTween();
        tween.TweenInterval(duration);
        tween.TweenCallback(Callable.From(() =>
        {
            _lights--;
            light.QueueFree();
        }));
    }

    private static Color WeaponColour(string weapon) =>
        weapon.Contains("PLASMA") ? new Color(0.35f, 1f, 0.45f)
        : weapon.Contains("FLAME") ? new Color(1f, 0.5f, 0.12f)
        : weapon.Contains("ELECTRIC") || weapon.Contains("PULSE") ? new Color(0.45f, 0.7f, 1f)
        : weapon.Contains("LASER") || weapon.Contains("STING") ? new Color(1f, 0.3f, 0.3f)
        : weapon == "VIRUS" ? VirusArcs.Yellow
        : new Color(1f, 0.85f, 0.4f);

    private static StandardMaterial3D Emissive(Color colour, float energy) => new()
    {
        ShadingMode = BaseMaterial3D.ShadingModeEnum.Unshaded,
        AlbedoColor = colour * energy,
        BlendMode = BaseMaterial3D.BlendModeEnum.Add,
        Transparency = BaseMaterial3D.TransparencyEnum.Alpha,
    };

    private static StandardMaterial3D Sprite(Texture2D texture, Color colour, bool additive) => new()
    {
        ShadingMode = BaseMaterial3D.ShadingModeEnum.Unshaded,
        AlbedoTexture = texture,
        AlbedoColor = colour,
        BillboardMode = BaseMaterial3D.BillboardModeEnum.Enabled,
        Transparency = BaseMaterial3D.TransparencyEnum.Alpha,
        BlendMode = additive ? BaseMaterial3D.BlendModeEnum.Add : BaseMaterial3D.BlendModeEnum.Mix,
        DepthDrawMode = BaseMaterial3D.DepthDrawModeEnum.Disabled,
    };

    internal static QuadMesh Billboard(Texture2D texture, bool additive)
    {
        var material = Sprite(texture, Colors.White, additive);
        material.BillboardMode = BaseMaterial3D.BillboardModeEnum.Particles;
        material.BillboardKeepScale = true;
        material.VertexColorUseAsAlbedo = true;
        return new QuadMesh { Material = material };
    }

    /// <summary>A size that grows from <paramref name="start"/> of the particle's scale to all of it.</summary>
    /// <summary>A particle's size over its life: from <paramref name="start"/> of it quickly to most and then slowly to all, as smoke swells.</summary>
    internal static CurveTexture Swell(float start)
    {
        var curve = new Curve();
        curve.AddPoint(new Vector2(0, start));
        curve.AddPoint(new Vector2(0.25f, 0.55f));
        curve.AddPoint(new Vector2(1, 1));
        return new CurveTexture { Curve = curve };
    }

    /// <summary>A particle's size over its life: from all of it down to nothing.</summary>
    internal static CurveTexture Shrink()
    {
        var curve = new Curve();
        curve.AddPoint(new Vector2(0, 1));
        curve.AddPoint(new Vector2(1, 0.05f));
        return new CurveTexture { Curve = curve };
    }

    internal static CurveTexture Grow(float start)
    {
        var curve = new Curve();
        curve.AddPoint(new Vector2(0, start));
        curve.AddPoint(new Vector2(1, 1));
        return new CurveTexture { Curve = curve };
    }

    /// <summary>A particle's colour over its life: <paramref name="middle"/> at <paramref name="hold"/> of it.</summary>
    internal static GradientTexture1D Ramp(Color start, Color middle, Color end, float hold = 0.3f) => new()
    {
        Gradient = new Gradient { Offsets = [0, hold, 1], Colors = [start, middle, end] },
        UseHdr = true,
    };

    // ---- generated textures ---------------------------------------------------------------------

    /// <summary>A soft round spot, white in the middle fading out at the edge.</summary>
    internal static readonly Texture2D Soft = Generate(64, (x, y) =>
    {
        var d = Mathf.Clamp(1 - new Vector2(x, y).Length(), 0, 1);
        return new Color(1, 1, 1, d * d);
    });

    private static readonly Texture2D Square = Generate(8, (_, _) => Colors.White);

    /// <summary>
    /// The light of a pulse's ring (LocatePulse): its rim alone, bright in colour and black elsewhere, since a decal's
    /// emission shines by its colour and not by its alpha.
    /// </summary>
    private static readonly Texture2D RingGlow = Generate(256, (x, y) =>
    {
        var rim = Mathf.Exp(-Mathf.Pow((new Vector2(x, y).Length() - 0.86f) * 14, 2));
        return new Color(rim, rim, rim, rim);
    });

    /// <summary>A burn mark: dark in the middle, ragged at the edge.</summary>
    internal static readonly Texture2D Burn = Generate(128, (x, y) =>
    {
        var angle = Mathf.Atan2(y, x);
        var ragged = 0.78f + 0.06f * Mathf.Sin(angle * 5) + 0.04f * Mathf.Sin(angle * 11 + 1.3f) + 0.03f * Mathf.Sin(angle * 23 + 0.4f);
        var d = new Vector2(x, y).Length() / ragged;
        var alpha = Mathf.Clamp(1.2f - d * 1.2f, 0, 1);
        return new Color(0.05f, 0.04f, 0.035f, alpha * alpha * 0.9f);
    });

    internal static Texture2D Generate(int size, Func<float, float, Color> pixel)
    {
        var image = Image.CreateEmpty(size, size, true, Image.Format.Rgba8);
        for (var y = 0; y < size; y++)
            for (var x = 0; x < size; x++)
                image.SetPixel(x, y, pixel(x / (size - 1f) * 2 - 1, y / (size - 1f) * 2 - 1));
        image.GenerateMipmaps();
        return ImageTexture.CreateFromImage(image);
    }
}
