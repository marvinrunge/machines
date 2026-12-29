using Godot;

namespace Machines.Game;

/// <summary>
/// Weather in the remake look, purely for the eye (the simulation knows nothing of it), as the player chose on the
/// planet page: on the desert sand blowing off ridges and cliff edges, and sandstorms; on the ice snowfall, snow
/// drifts and blizzards; on the green planets, hills and forts rain showers that wet the ground, and morning mist; on
/// Gracko and the red moons ash and embers; on the airless grey moons shooting stars. Light weather comes and goes
/// almost all the time, a storm every ten to fifteen minutes. When is drawn from the match's seed, so every player
/// (and a replay) sees the same weather. The wind blows the grass and the drifts; its sound is made here, from noise,
/// the rain's are two recordings that loop (game/assets/sounds). Storms roll billows of sand, snow or ash over the
/// ground. The particles' pictures are Kenney's (game/assets/particles, CC0).
/// </summary>
public partial class Weather : Node3D
{
    internal enum Kind { Desert, Green, Ice, Ash, Moon }

    /// <summary>The kind of planet <paramref name="planet"/> is, for its weather and its colour grade; null for stations and industrial worlds.</summary>
    internal static Kind? KindOf(string planet) => Planets.TryGetValue(planet, out var kind) ? kind : null;

    private static readonly Dictionary<string, Kind> Planets = new(StringComparer.OrdinalIgnoreCase)
    {
        ["m_desert"] = Kind.Desert, ["desspy"] = Kind.Desert, ["daynight"] = Kind.Desert, ["desert"] = Kind.Desert, ["wrackoede"] = Kind.Desert, ["arena_desert"] = Kind.Desert,
        ["m_green"] = Kind.Green, ["mgreendn"] = Kind.Green, ["m_dales"] = Kind.Green, ["mdalesdn"] = Kind.Green, ["finger"] = Kind.Green,
        ["hilly"] = Kind.Green, ["talonth8"] = Kind.Green, ["arena"] = Kind.Green, ["fortmdn"] = Kind.Green, ["fortmult"] = Kind.Green, ["fortsdn"] = Kind.Green,
        ["fortseig"] = Kind.Green, ["seige"] = Kind.Green, ["5o1"] = Kind.Green,
        ["ice"] = Kind.Ice, ["icedn"] = Kind.Ice, ["micey"] = Kind.Ice, ["miceydn"] = Kind.Ice, ["resfac"] = Kind.Ice,
        ["arena_gracko"] = Kind.Ash, ["arena_moon"] = Kind.Moon,
        ["gracko"] = Kind.Ash, ["mgrack"] = Kind.Ash, ["dogbar"] = Kind.Ash, ["multidog"] = Kind.Ash, ["commsat"] = Kind.Ash,
        ["m_moon"] = Kind.Moon, ["mmoony"] = Kind.Moon, ["1o1"] = Kind.Moon, ["1o2"] = Kind.Moon, ["1o3"] = Kind.Moon, ["seekndes"] = Kind.Moon,
    };

    /// <summary>The colour of the dust machines kick up on each kind of planet.</summary>
    private static readonly Dictionary<Kind, Color> Dust = new()
    {
        [Kind.Desert] = new(0.72f, 0.62f, 0.48f), [Kind.Green] = new(0.55f, 0.48f, 0.38f), [Kind.Ice] = new(0.85f, 0.88f, 0.93f),
        [Kind.Ash] = new(0.45f, 0.28f, 0.2f), [Kind.Moon] = new(0.5f, 0.52f, 0.49f),
    };

    /// <summary>The wind, metres a second over the ground (x east, y south), for the grass and what blows.</summary>
    public static Vector2 Wind { get; private set; } = new(1.5f, 0.8f);

    /// <summary>How thick a storm's air is (0 to 1), and its colour; the sky and light follow it (PlanetLook).</summary>
    public static float Haze { get; private set; }

    public static Color HazeColour { get; private set; } = Colors.White;

    private Kind _kind;
    private Func<float> _time = null!;
    private Func<Vector3> _focus = null!;
    private Func<float> _distance = null!;
    private (float Start, float Length)[] _storms = [];
    private float[] _phases = [];
    private float _windAngle, _wet, _nextMeteor;
    private Random _random = null!;

    private GpuParticles3D? _fall, _fallNear, _splash, _embers, _drift, _clouds;
    private RainStreaks? _rain, _rainNear;
    private GpuParticlesCollisionHeightField3D? _ground;
    private CloudShadows? _cloudShadows;
    private Color _cloudColour = Colors.White;
    private ShaderMaterial? _driftMaterial;
    private FogVolume? _mist;
    private FogMaterial? _mistMaterial;
    private AudioStreamPlayer? _windSound, _rainSound;
    private bool _raining;

    /// <summary>For automated checks: MACHINES_WEATHER=&lt;0..1&gt; holds a storm that strong.</summary>
    private float? _forced;

    /// <summary>
    /// A storm the match asks for while it lasts (act 1's first night, Act1.Storm), as strong as it says; null: the
    /// weather's own. Set by the match for its whole length.
    /// </summary>
    public static Func<float?>? Asked { get; set; }

    /// <summary>The weather of a planet, or null for planets without (stations, industrial worlds).</summary>
    public static Weather? Create(string planet, int seed, Func<float> time, Func<Vector3> focus, Func<float> distance)
    {
        EnsureGlobals();
        if (!GraphicsSettings.Weather || !Planets.TryGetValue(planet, out var kind))
            return null;
        Effects.DustTint = Dust[kind];
        var weather = new Weather { Name = "Weather", _kind = kind, _time = time, _focus = focus, _distance = distance };
        weather._random = new Random(seed ^ 0x5eed);
        weather.Plan();
        if (float.TryParse(System.Environment.GetEnvironmentVariable("MACHINES_WEATHER"), System.Globalization.CultureInfo.InvariantCulture, out var forced))
            weather._forced = Mathf.Clamp(forced, 0, 1);
        weather.Build();
        return weather;
    }

    /// <summary>
    /// The shader values the weather sets for every material that reads them: the wind (grass), how wet the
    /// ground is (TerrainMaterials). Added once, before any shader that reads them is made.
    /// </summary>
    public static void EnsureGlobals()
    {
        if (_globals)
        {
            // A new match starts calm and dry.
            RenderingServer.GlobalShaderParameterSet("weather_wetness", 0f);
            return;
        }
        _globals = true;
        RenderingServer.GlobalShaderParameterAdd("weather_wind", RenderingServer.GlobalShaderParameterType.Vec2, Wind);
        RenderingServer.GlobalShaderParameterAdd("weather_wetness", RenderingServer.GlobalShaderParameterType.Float, 0f);
    }

    private static bool _globals;

    // ---- when ----------------------------------------------------------------------------------

    /// <summary>
    /// The match's storms (the first after three to seven minutes, then one every ten to fifteen, each one and a half
    /// to three minutes long) and the phases of the slow swell of light weather, all from the seed.
    /// </summary>
    private void Plan()
    {
        var storms = new List<(float, float)>();
        var t = 180 + (float)_random.NextDouble() * 240;
        while (t < 4 * 3600)
        {
            var length = 90 + (float)_random.NextDouble() * 90;
            storms.Add((t, length));
            t += length + 600 + (float)_random.NextDouble() * 300;
        }
        _storms = [.. storms];
        _phases = [.. Enumerable.Range(0, 4).Select(_ => (float)_random.NextDouble() * Mathf.Tau)];
        _windAngle = (float)_random.NextDouble() * Mathf.Tau;
        _nextMeteor = 5;
    }

    /// <summary>How strong the storm is at a time: rising and falling over 25 seconds at its ends.</summary>
    private float StormAt(float t)
    {
        if ((_forced ?? Asked?.Invoke()) is { } forced)
            return forced;
        foreach (var (start, length) in _storms)
        {
            if (t < start - 30)
                break;
            if (t <= start + length + 30)
                return Mathf.SmoothStep(0, 1, (t - start) / 25) * Mathf.SmoothStep(0, 1, (start + length - t) / 25);
        }
        return 0;
    }

    /// <summary>The light weather's swell, 0 to 1, over periods of a few minutes.</summary>
    private float LightAt(float t) =>
        Mathf.Clamp(0.5f + 0.3f * Mathf.Sin(t / 170 + _phases[0]) + 0.2f * Mathf.Sin(t / 61 + _phases[1]) + 0.1f * Mathf.Sin(t / 23 + _phases[2]), 0, 1);

    // ---- what ----------------------------------------------------------------------------------

    private void Build()
    {
        switch (_kind)
        {
            case Kind.Green:
                (_fall, _splash) = Splashes();
                AddChild(_rain = new RainStreaks("Rain", Math.Max(1, (int)(6500 * QualityTiers.WeatherShare)), 1));
                AddChild(_rainNear = new RainStreaks("RainNear", Math.Max(1, (int)(1500 * QualityTiers.WeatherShare)), 2));
                _mistMaterial = new FogMaterial { Albedo = new Color(0.85f, 0.88f, 0.92f), HeightFalloff = 0.12f, EdgeFade = 0.3f, Density = 0 };
                _mist = new FogVolume { Size = new Vector3(600, 30, 600), Shape = RenderingServer.FogVolumeShape.Box, Material = _mistMaterial, Name = "Mist" };
                AddChild(_mist);
                break;
            case Kind.Ice:
                (_fall, _fallNear) = (Flakes(6000, "circle_05", new Color(0.95f, 0.97f, 1f, 0.9f), 1.6f, 0.24f), Flakes(1200, "circle_05", new Color(0.95f, 0.97f, 1f, 0.9f), 1.6f, 0.18f));
                _drift = Drift(new Color(0.95f, 0.97f, 1f, 0.7f));
                _clouds = Clouds(_cloudColour = new Color(0.9f, 0.93f, 0.97f));
                break;
            case Kind.Desert:
                // Lighter than the sand, so the wisps show against it.
                _drift = Drift(new Color(0.97f, 0.88f, 0.72f, 0.8f));
                (_fall, _fallNear) = (Flakes(5000, "dirt_03", new Color(0.85f, 0.66f, 0.44f, 0.8f), 0.4f, 0.09f, sideways: true),
                    Flakes(1500, "dirt_03", new Color(0.85f, 0.66f, 0.44f, 0.7f), 0.4f, 0.07f, sideways: true));
                _clouds = Clouds(_cloudColour = new Color(0.82f, 0.62f, 0.4f));
                break;
            case Kind.Ash:
                (_fall, _fallNear) = (Flakes(3000, "dirt_02", new Color(0.62f, 0.6f, 0.58f, 0.95f), 0.7f, 0.25f), Flakes(500, "dirt_02", new Color(0.62f, 0.6f, 0.58f, 0.95f), 0.7f, 0.18f));
                _embers = Embers();
                _clouds = Clouds(_cloudColour = new Color(0.5f, 0.4f, 0.35f));
                break;
        }
        // Clouds pass over the sun where there is air, their shadows drifting over the land, in the remake's light.
        if (_kind != Kind.Moon && GraphicsSettings.Lighting)
            _cloudShadows = new CloudShadows();
        foreach (var node in new Node?[] { _fall, _fallNear, _splash, _embers, _drift, _clouds, _cloudShadows })
            if (node is not null)
                AddChild(node);
        // Fewer particles at the lower graphics qualities.
        foreach (var particles in new[] { _fall, _fallNear, _splash, _embers, _drift, _clouds })
            if (particles is not null)
                particles.Amount = Math.Max(1, (int)(particles.Amount * QualityTiers.WeatherShare));
        if (_fall is not null)
        {
            // The ground under the view stops what falls (splashing rain): a height field of what is drawn. It lies round
            // the focus and follows it in steps: fastened to the camera it moved with every turn, and until it was drawn
            // anew everything falling counted as having met the ground and was gone.
            AddChild(_ground = new GpuParticlesCollisionHeightField3D
            {
                Size = new Vector3(520, 900, 520), Resolution = GpuParticlesCollisionHeightField3D.ResolutionEnum.Resolution1024,
                UpdateMode = GpuParticlesCollisionHeightField3D.UpdateModeEnum.WhenMoved, Name = "Ground",
            });
        }
        if (_kind != Kind.Moon)
        {
            // The airless moons are silent.
            _windSound = Loop(WindSound.Value, "Wind");
            if (_kind == Kind.Green)
                _rainSound = Loop(Rain(_phases[2] < Mathf.Pi ? 1 : 2), "Rain");
        }
    }

    public override void _Process(double delta)
    {
        var t = _time();
        var storm = StormAt(t);
        var light = _forced is not null ? 1 : LightAt(t);
        var dt = (float)delta;
        var focus = _focus();
        var distance = _distance();
        var camera = GetViewport().GetCamera3D();

        // The wind swings slowly round and freshens with the weather.
        var angle = _windAngle + 0.6f * Mathf.Sin(t / 500 + _phases[3]);
        var speed = _kind == Kind.Moon ? 0 : 1.5f + 4 * light + 13 * storm;
        Wind = new Vector2(Mathf.Cos(angle), Mathf.Sin(angle)) * speed;
        RenderingServer.GlobalShaderParameterSet("weather_wind", Wind);

        // What falls, and how much of it: rain only in showers; snow now and then and in blizzards; sand only blown by
        // a storm; ash always a little.
        var fall = _kind switch
        {
            Kind.Green => storm,
            Kind.Ice => Mathf.Max(0, light - 0.45f) * 1.4f + storm,
            Kind.Desert => storm,
            Kind.Ash => 0.25f + 0.3f * light + 0.6f * storm,
            _ => 0,
        };
        var reach = Mathf.Clamp(distance * 0.75f, 40, 220);
        // Seen from high up, what falls is drawn larger, or it would vanish under a pixel.
        var seen = Mathf.Clamp(distance / 45, 1, 5);
        Place(_fall, focus + new Vector3(0, _kind == Kind.Desert ? 8 : 35, 0), reach, Mathf.Clamp(fall, 0, 1) * Mathf.Clamp(reach * reach / (220 * 220), 0.25f, 1));
        if (_ground is not null)
        {
            var step = new Vector3(Mathf.Snapped(focus.X, GroundStep), Mathf.Snapped(focus.Y, 100), Mathf.Snapped(focus.Z, GroundStep));
            if (_ground.GlobalPosition != step)
                _ground.GlobalPosition = step;
        }
        if (_rain is not null && _rainNear is not null)
        {
            var velocity = new Vector3(Wind.X, -26, Wind.Y);
            var amount = Mathf.Clamp(fall, 0, 1);
            // The box round the focus grows with the view in steps, or its streaks would jump all through a zoom.
            var wide = 40 * Mathf.Pow(1.5f, Mathf.Ceil(Mathf.Log(reach / 40) / Mathf.Log(1.5f)));
            _rain.Fall(focus + Vector3.Up * 16, new Vector3(2 * wide, 44, 2 * wide), velocity, amount * Mathf.Clamp(wide * wide / (220 * 220), 0.25f, 1), seen, dt);
            if (camera is not null)
                _rainNear.Fall(camera.GlobalPosition - camera.GlobalBasis.Z * 18, new Vector3(50, 40, 50), velocity, amount, Mathf.Sqrt(seen), dt);
        }
        if (camera is not null)
            Place(_fallNear, camera.GlobalPosition - camera.GlobalBasis.Z * 18 + Vector3.Up * 12, 25, Mathf.Clamp(fall, 0, 1));
        Blow(_fall, fall, seen);
        Blow(_fallNear, fall, Mathf.Sqrt(seen));

        if (_drift is not null && _driftMaterial is not null)
        {
            // Off the ridges and cliff edges in the wind, faintly, a little more as it freshens. In a storm the
            // billows and the haze carry it; the wisps belong to the windy days between.
            var drift = _kind == Kind.Desert ? 0.12f + 0.2f * light + 0.1f * storm : 0.08f + 0.18f * light + 0.12f * storm;
            _drift.GlobalPosition = focus;
            _drift.AmountRatio = Mathf.Clamp(drift, 0.05f, 1);
            _driftMaterial.SetShaderParameter("wind", Wind);
            _driftMaterial.SetShaderParameter("area", Mathf.Clamp(distance * 0.8f, 40, 260));
            _driftMaterial.SetShaderParameter("strength", Mathf.Clamp(drift, 0, 1) * (1 - 0.9f * Mathf.Max(PlanetLook.ForcedDark, PlanetLook.Dusk)));
            _driftMaterial.SetShaderParameter("size", Mathf.Sqrt(seen));
        }
        if (_embers is not null)
            _embers.GlobalPosition = focus + Vector3.Up * 2;
        if (_clouds?.ProcessMaterial is ParticleProcessMaterial clouds)
        {
            // In a storm, billows of sand, snow or ash roll over the ground with the wind.
            var billows = _kind == Kind.Ash ? 0.3f * light + storm : storm;
            _clouds.GlobalPosition = focus + Vector3.Up * 4;
            _clouds.AmountRatio = Mathf.Clamp(billows, 0, 1);
            _clouds.Emitting = billows > 0.03f;
            clouds.EmissionBoxExtents = new Vector3(Mathf.Clamp(distance, 60, 260), 4, Mathf.Clamp(distance, 60, 260));
            clouds.Direction = new Vector3(Wind.X, 0.05f, Wind.Y).Normalized();
            clouds.InitialVelocityMin = Wind.Length() * 0.6f;
            clouds.InitialVelocityMax = Wind.Length() * 1.0f;
            // As bright as the day, dark at night.
            if (_clouds.DrawPass1 is QuadMesh { Material: ShaderMaterial cloudLook })
            {
                var lit = _cloudColour * Mathf.Lerp(1, 0.18f, Mathf.Max(PlanetLook.Night, PlanetLook.Dusk));
                cloudLook.SetShaderParameter("tint", new Vector3(lit.R, lit.G, lit.B));
            }
        }

        if (_cloudShadows is not null)
        {
            // Some clouds on most days, more as the weather freshens; a storm covers the sky whole and dims the sun
            // itself (Haze, below), and its shadows go into the gloom. The desert's sky is the clearest.
            var cover = _kind switch { Kind.Green => 0.3f, Kind.Ice => 0.28f, Kind.Ash => 0.26f, _ => 0.18f } + 0.14f * light;
            var ground = HeightField.Current?.At(focus.X, focus.Z) ?? focus.Y;
            _cloudShadows.Set(Mathf.Clamp(cover, 0, 0.8f), 0.33f * (1 - Mathf.Clamp(storm * 1.5f, 0, 1)), Wind, dt, ground,
                Mathf.Clamp(distance * 5, 450, 1600));
        }

        // Rain wets the ground over a minute; it dries over three.
        var target = _kind == Kind.Green && storm > 0.15f ? 1 : 0;
        _wet = Mathf.MoveToward(_wet, target, dt / (target > _wet ? 50 : 180));
        RenderingServer.GlobalShaderParameterSet("weather_wetness", _wet);

        // Storms thicken the air and dim the sun (PlanetLook reads this).
        Haze = _kind switch { Kind.Desert => storm, Kind.Ice => storm * 0.7f, Kind.Green => storm * 0.45f, Kind.Ash => storm * 0.5f, _ => 0 };
        HazeColour = _kind switch
        {
            Kind.Desert => new Color(0.92f, 0.72f, 0.48f),
            Kind.Ice => new Color(0.86f, 0.89f, 0.94f),
            Kind.Green => new Color(0.45f, 0.48f, 0.52f),
            _ => new Color(0.35f, 0.25f, 0.2f),
        };

        if (_mist is not null && _mistMaterial is not null)
        {
            // Mist in the hollows when the sun is low on the planets that have mornings, and in damp spells after rain.
            var low = PlanetLook.SunElevation is var e and > -2 and < 14 ? 1 - Mathf.Abs(e - 6) / 8 : 0;
            var mist = Mathf.Clamp(Mathf.Max(low, _wet * 0.6f), 0, 1);
            _mist.GlobalPosition = new Vector3(focus.X, HeightField.Current?.At(focus.X, focus.Z) ?? focus.Y, focus.Z);
            _mistMaterial.Density = 0.025f * mist;
        }

        if (_kind == Kind.Moon && camera is not null)
            ShootingStars(t, storm, camera);

        if (_windSound is not null)
            _windSound.VolumeDb = Mathf.LinearToDb(0.04f + 0.08f * light + 0.5f * Haze + 0.15f * storm);
        if (_rainSound is not null)
        {
            // One recording a shower: once a shower has died away, the next takes the other.
            var rain = Mathf.Clamp(fall, 0, 1);
            if (_raining && rain <= 0)
            {
                _rainSound.Stream = Rain(_rainSound.Stream == Rain(1) ? 2 : 1);
                _rainSound.Play();
            }
            _raining = rain > 0;
            _rainSound.VolumeDb = Mathf.LinearToDb(Mathf.Max(0.0001f, rain));
        }
    }

    /// <summary>Puts an emitter's box over a point, as wide as the view, and sets how much of it falls.</summary>
    private static void Place(GpuParticles3D? particles, Vector3 at, float reach, float amount)
    {
        if (particles is null)
            return;
        particles.GlobalPosition = at;
        particles.AmountRatio = Mathf.Clamp(amount, 0, 1);
        particles.Emitting = amount > 0.01f;
        if (particles.ProcessMaterial is ParticleProcessMaterial process)
            process.EmissionBoxExtents = new Vector3(reach, process.EmissionBoxExtents.Y, reach);
    }

    /// <summary>What falls drifts with the wind, drawn <paramref name="scale"/> times its size.</summary>
    private void Blow(GpuParticles3D? particles, float strength, float scale)
    {
        if (particles?.ProcessMaterial is not ParticleProcessMaterial process)
            return;
        var fallSpeed = _kind == Kind.Green ? 26f : _kind == Kind.Desert ? 1 : 1.6f;
        process.Direction = new Vector3(Wind.X, -fallSpeed, Wind.Y).Normalized();
        var speed = new Vector2(Wind.Length(), fallSpeed).Length();
        process.InitialVelocityMin = speed * 0.85f;
        process.InitialVelocityMax = speed * 1.15f;
        process.ScaleMin = 0.7f * scale;
        process.ScaleMax = 1.3f * scale;
    }

    // ---- the particles --------------------------------------------------------------------------

    /// <summary>How far the focus goes before the height field follows it, metres.</summary>
    private const float GroundStep = 60;

    /// <summary>
    /// The rain's splashes: drops falling 26 m/s that nobody sees (what is seen falling is <see cref="RainStreaks"/>), each
    /// splashing where it meets the ground.
    /// </summary>
    private static (GpuParticles3D Drops, GpuParticles3D Splash) Splashes()
    {
        // Each splash plays its flipbook once (a crown of drops and a spreading ring, rendered in Blender), standing where
        // the drop met the ground.
        var splashLook = Effects.Billboard(Effects.Particle("flipbooks/splash"), additive: false);
        if (splashLook.Material is StandardMaterial3D look)
            (look.ParticlesAnimHFrames, look.ParticlesAnimVFrames, look.ParticlesAnimLoop) = (4, 4, false);
        var splash = new GpuParticles3D
        {
            Name = "Splash", Amount = 4000, Lifetime = 0.4f, Emitting = false, LocalCoords = false,
            CastShadow = GeometryInstance3D.ShadowCastingSetting.Off, VisibilityAabb = new Aabb(-Vector3.One * 400, Vector3.One * 800),
            DrawPass1 = splashLook,
            ProcessMaterial = new ParticleProcessMaterial
            {
                Direction = Vector3.Up, Spread = 0, InitialVelocityMin = 0, InitialVelocityMax = 0, Gravity = Vector3.Zero,
                ScaleMin = 0.35f, ScaleMax = 0.6f, AnimSpeedMin = 1, AnimSpeedMax = 1,
                ColorRamp = Effects.Ramp(new Color(0.85f, 0.9f, 1, 0.7f), new Color(0.85f, 0.9f, 1, 0.6f), new Color(0.85f, 0.9f, 1, 0.2f)),
            },
        };
        var drops = new GpuParticles3D
        {
            Name = "Drops", Amount = 9000, Lifetime = 2.2f, Emitting = false, LocalCoords = false, CollisionBaseSize = 0.02f,
            CastShadow = GeometryInstance3D.ShadowCastingSetting.Off, VisibilityAabb = new Aabb(-Vector3.One * 400, Vector3.One * 800),
            // Drawn as nothing: a mesh there has to be, or they would not fall.
            DrawPass1 = new QuadMesh
            {
                Size = Vector2.One * 0.001f,
                Material = new StandardMaterial3D
                {
                    AlbedoColor = Colors.Transparent, Transparency = BaseMaterial3D.TransparencyEnum.Alpha,
                    ShadingMode = BaseMaterial3D.ShadingModeEnum.Unshaded, DisableReceiveShadows = true,
                },
            },
            ProcessMaterial = new ParticleProcessMaterial
            {
                EmissionShape = ParticleProcessMaterial.EmissionShapeEnum.Box, EmissionBoxExtents = new Vector3(120, 2, 120),
                Direction = Vector3.Down, Spread = 2, InitialVelocityMin = 24, InitialVelocityMax = 29, Gravity = Vector3.Zero,
                CollisionMode = ParticleProcessMaterial.CollisionModeEnum.HideOnContact,
                SubEmitterMode = ParticleProcessMaterial.SubEmitterModeEnum.AtCollision,
            },
            SubEmitter = "../Splash",
        };
        return (drops, splash);
    }

    /// <summary>Snow, ash or blown sand: flakes or grit drifting down (or along, for sand) and tumbling.</summary>
    private static GpuParticles3D Flakes(int amount, string picture, Color colour, float fall, float size, bool sideways = false) => new()
    {
        Name = "Flakes", Amount = amount, Lifetime = sideways ? 4 : 9, Emitting = false, LocalCoords = false, CollisionBaseSize = 0.05f,
        CastShadow = GeometryInstance3D.ShadowCastingSetting.Off, VisibilityAabb = new Aabb(-Vector3.One * 400, Vector3.One * 800),
        DrawPass1 = new QuadMesh
        {
            Size = Vector2.One * size * (sideways ? 1.5f : 1),
            Material = new StandardMaterial3D
            {
                AlbedoTexture = Effects.Particle(picture), AlbedoColor = colour, ShadingMode = BaseMaterial3D.ShadingModeEnum.Unshaded,
                Transparency = BaseMaterial3D.TransparencyEnum.Alpha, VertexColorUseAsAlbedo = true,
                BillboardMode = BaseMaterial3D.BillboardModeEnum.Particles, BillboardKeepScale = true,
            },
        },
        ProcessMaterial = new ParticleProcessMaterial
        {
            EmissionShape = ParticleProcessMaterial.EmissionShapeEnum.Box, EmissionBoxExtents = new Vector3(120, sideways ? 6 : 3, 120),
            Direction = Vector3.Down, Spread = 10, InitialVelocityMin = fall * 0.8f, InitialVelocityMax = fall * 1.2f, Gravity = Vector3.Zero,
            TurbulenceEnabled = true, TurbulenceNoiseStrength = sideways ? 0.6f : 1.2f, TurbulenceNoiseScale = 6, TurbulenceInfluenceMin = 0.05f, TurbulenceInfluenceMax = 0.15f,
            ScaleMin = 0.6f, ScaleMax = 1.4f, AngleMin = -180, AngleMax = 180,
            ColorRamp = Effects.Ramp(Colors.White with { A = 0 }, Colors.White, Colors.White with { A = 0 }),
            CollisionMode = ParticleProcessMaterial.CollisionModeEnum.HideOnContact,
        },
    };

    /// <summary>
    /// A storm's billows: big clouds of sand, snow or ash rolling low over the ground with the wind. Each plays the
    /// cloud flipbook (rendered in Blender) once over its long life, swelling, rolling and thinning, with the frames
    /// blended into one another (StormCloudShader) so it moves as one soft mass instead of stepping from picture to
    /// picture; it barely turns, and fades where it meets the ground.
    /// </summary>
    private static GpuParticles3D Clouds(Color colour)
    {
        var material = new ShaderMaterial { Shader = StormCloudShader.Value };
        material.SetShaderParameter("frames", Effects.Particle("flipbooks/billow"));
        material.SetShaderParameter("noise", TerrainMaterials.NoiseTexture);
        material.SetShaderParameter("tint", new Vector3(colour.R, colour.G, colour.B));
        return new GpuParticles3D
        {
            Name = "StormClouds", Amount = 110, Lifetime = 16, Preprocess = 16, LocalCoords = false,
            CastShadow = GeometryInstance3D.ShadowCastingSetting.Off, VisibilityAabb = new Aabb(-Vector3.One * 400, Vector3.One * 800),
            // Wide and low, so the billows overlap into a bank of dust rolling along the ground, not a heap of balls.
            DrawPass1 = new QuadMesh { Size = new Vector2(2.2f, 1), Material = material },
            ProcessMaterial = new ParticleProcessMaterial
            {
                EmissionShape = ParticleProcessMaterial.EmissionShapeEnum.Box, EmissionBoxExtents = new Vector3(150, 3, 150),
                Direction = Vector3.Right, Spread = 15, InitialVelocityMin = 4, InitialVelocityMax = 8, Gravity = Vector3.Zero,
                ScaleMin = 18, ScaleMax = 36, ScaleCurve = Effects.Grow(0.6f),
                AngleMin = -10, AngleMax = 10, AngularVelocityMin = -1, AngularVelocityMax = 1,
                AnimSpeedMin = 1, AnimSpeedMax = 1,
                // Coming and going slowly over the first and last third of its life.
                ColorRamp = Effects.Ramp(Colors.White with { A = 0 }, Colors.White with { A = 0.42f }, Colors.White with { A = 0 }),
            },
        };
    }

    /// <summary>
    /// The billows' look: facing the view as particles do, the flipbook's frame for the particle's age blended with the
    /// next (a 4 by 4 sheet over its life), its inside stirred a little by a slow noise, tinted (unshaded: a billow is
    /// mostly the light scattered in it) and faded out where it cuts into the ground or comes near the camera.
    /// </summary>
    private static readonly Lazy<Shader> StormCloudShader = new(() => new Shader
    {
        Code = """
            shader_type spatial;
            render_mode unshaded, depth_draw_never, cull_disabled, shadows_disabled;
            uniform sampler2D frames : source_color, filter_linear_mipmap;
            uniform sampler2D noise : repeat_enable, filter_linear;
            uniform sampler2D depth_texture : hint_depth_texture, filter_linear;
            uniform vec3 tint = vec3(1.0);
            uniform float ground_fade = 8.0;
            varying float age;
            varying float seed;

            void vertex() {
                // Faces the view, turned by the particle's angle, keeping its size (as BillboardMode.Particles does).
                mat4 placed = mat4(normalize(INV_VIEW_MATRIX[0]), normalize(INV_VIEW_MATRIX[1]), normalize(INV_VIEW_MATRIX[2]), MODEL_MATRIX[3]);
                float turn = INSTANCE_CUSTOM.x;
                placed = placed * mat4(vec4(cos(turn), -sin(turn), 0.0, 0.0), vec4(sin(turn), cos(turn), 0.0, 0.0), vec4(0.0, 0.0, 1.0, 0.0), vec4(0.0, 0.0, 0.0, 1.0));
                MODELVIEW_MATRIX = VIEW_MATRIX * placed * mat4(vec4(length(MODEL_MATRIX[0].xyz), 0.0, 0.0, 0.0),
                    vec4(0.0, length(MODEL_MATRIX[1].xyz), 0.0, 0.0), vec4(0.0, 0.0, length(MODEL_MATRIX[2].xyz), 0.0), vec4(0.0, 0.0, 0.0, 1.0));
                MODELVIEW_NORMAL_MATRIX = mat3(MODELVIEW_MATRIX);
                // How far through the flipbook it is (0 to 1 over its life), and something of its own for the stirring.
                age = clamp(INSTANCE_CUSTOM.z, 0.0, 1.0);
                seed = fract(MODEL_MATRIX[3].x * 0.013 + MODEL_MATRIX[3].z * 0.017);
            }

            vec4 frame(int index, vec2 uv) {
                vec2 cell = vec2(float(index % 4), float(index / 4));
                return texture(frames, (clamp(uv, 0.002, 0.998) + cell) / 4.0);
            }

            void fragment() {
                // Its inside stirs slowly, so no billow is ever still.
                vec2 stir = texture(noise, UV * 0.6 + vec2(seed, TIME * 0.015)).rg - 0.5;
                vec2 uv = UV + stir * 0.05;
                float at = age * 15.0;
                int first = int(floor(at));
                vec4 picture = mix(frame(first, uv), frame(min(first + 1, 15), uv), fract(at));
                // The flipbook's shading kept a little, lifted towards the dust's own colour so it does not go grey.
                ALBEDO = tint * mix(picture.rgb, vec3(1.0), 0.4) * COLOR.rgb;
                ALPHA = picture.a * COLOR.a;
                // Fades where it cuts into the ground, and away right before the camera.
                float depth = texture(depth_texture, SCREEN_UV).r;
                vec4 behind = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, depth, 1.0);
                behind.xyz /= behind.w;
                ALPHA *= clamp((VERTEX.z - behind.z) / ground_fade, 0.0, 1.0);
                ALPHA *= smoothstep(4.0, 20.0, -VERTEX.z);
            }
            """,
    });

    /// <summary>Embers rising over Gracko and the red moons, glowing as they go.</summary>
    private static GpuParticles3D Embers() => new()
    {
        Name = "Embers", Amount = 160, Lifetime = 6, LocalCoords = false,
        CastShadow = GeometryInstance3D.ShadowCastingSetting.Off, VisibilityAabb = new Aabb(-Vector3.One * 400, Vector3.One * 800),
        DrawPass1 = Effects.Billboard(Effects.Particle("star_01"), additive: true),
        ProcessMaterial = new ParticleProcessMaterial
        {
            EmissionShape = ParticleProcessMaterial.EmissionShapeEnum.Box, EmissionBoxExtents = new Vector3(110, 1, 110),
            Direction = Vector3.Up, Spread = 25, InitialVelocityMin = 0.6f, InitialVelocityMax = 1.6f, Gravity = new Vector3(0, 0.3f, 0),
            TurbulenceEnabled = true, TurbulenceNoiseStrength = 1.5f, TurbulenceNoiseScale = 3,
            ScaleMin = 0.25f, ScaleMax = 0.45f, AngleMin = -180, AngleMax = 180,
            ColorRamp = Effects.Ramp(new Color(4, 1.4f, 0.3f, 0), new Color(3.5f, 1.1f, 0.2f, 1), new Color(1.5f, 0.3f, 0.05f, 0)),
        },
    };

    /// <summary>
    /// Sand or snow blown off the land's edges: wisps that start where the ground drops away downwind (a ridge, the lip
    /// of a cliff or a dune) and run with the wind, laid on the ground's height (from the height field) and carried out
    /// over the drop, sinking and fading as they go. Each looks at a few places round the view and starts at the one
    /// most on an edge; the open flats get few.
    /// </summary>
    private GpuParticles3D Drift(Color colour)
    {
        var field = HeightField.Current;
        var heights = new float[(field?.VerticesX ?? 1) * (field?.VerticesY ?? 1)];
        if (field is not null)
            for (var y = 0; y < field.VerticesY; y++)
                for (var x = 0; x < field.VerticesX; x++)
                    heights[y * field.VerticesX + x] = field.Vertex(x, y);
        var bytes = new byte[heights.Length * 4];
        Buffer.BlockCopy(heights, 0, bytes, 0, bytes.Length);
        var heightMap = ImageTexture.CreateFromImage(Image.CreateFromData(field?.VerticesX ?? 1, field?.VerticesY ?? 1, false, Image.Format.Rf, bytes));
        _driftMaterial = new ShaderMaterial { Shader = DriftShader.Value };
        _driftMaterial.SetShaderParameter("height_map", heightMap);
        _driftMaterial.SetShaderParameter("spacing", field?.Spacing ?? 4);
        _driftMaterial.SetShaderParameter("vertices", new Vector2(field?.VerticesX ?? 1, field?.VerticesY ?? 1));
        _driftMaterial.SetShaderParameter("tint", colour);
        return new GpuParticles3D
        {
            Name = "Drift", Amount = 220, Lifetime = 4f, LocalCoords = false,
            CastShadow = GeometryInstance3D.ShadowCastingSetting.Off, VisibilityAabb = new Aabb(-Vector3.One * 400, Vector3.One * 800),
            ProcessMaterial = _driftMaterial,
            DrawPass1 = new PlaneMesh
            {
                Size = Vector2.One,
                Material = new StandardMaterial3D
                {
                    AlbedoTexture = Wisp.Value, ShadingMode = BaseMaterial3D.ShadingModeEnum.Unshaded, Transparency = BaseMaterial3D.TransparencyEnum.Alpha,
                    VertexColorUseAsAlbedo = true, CullMode = BaseMaterial3D.CullModeEnum.Disabled, DisableReceiveShadows = true,
                },
            },
        };
    }

    private static readonly Lazy<Shader> DriftShader = new(() => new Shader
    {
        Code = """
            shader_type particles;
            uniform sampler2D height_map : filter_linear;
            uniform float spacing = 4.0;
            uniform vec2 vertices = vec2(401.0);
            uniform vec2 wind = vec2(3.0, 1.0);
            uniform float area = 80.0;
            uniform float strength = 0.5;
            uniform float size = 1.0;
            uniform vec4 tint = vec4(1.0);

            float rnd(inout uint s) {
                s = s * 747796405u + 2891336453u;
                uint w = ((s >> ((s >> 28u) + 4u)) ^ s) * 277803737u;
                return float((w >> 22u) ^ w) / 4294967295.0;
            }
            float ground(vec2 p) { return texture(height_map, (p / spacing + 0.5) / vertices).r; }

            // How far the ground drops away downwind of a point, from none (flat, or rising) to a cliff's lip.
            float edge(vec2 p, vec2 d) {
                float here = ground(p);
                float drop = here - min(ground(p + d * 4.0), min(ground(p + d * 8.0), ground(p + d * 14.0)));
                return smoothstep(1.0, 5.0, drop);
            }

            void start() {
                uint s = NUMBER * 1664525u + RANDOM_SEED * 22695477u + 1u;
                vec2 d = normalize(wind + vec2(1e-4, 0.0));
                // The place most on an edge of a few round the view.
                vec2 p = EMISSION_TRANSFORM[3].xz;
                float best = -1.0;
                for (int i = 0; i < 6; i++) {
                    vec2 q = EMISSION_TRANSFORM[3].xz + (vec2(rnd(s), rnd(s)) - 0.5) * 2.0 * area;
                    float e = edge(q, d);
                    if (e > best) {
                        best = e;
                        p = q;
                    }
                }
                // x: phase, y: age, z: size, w: how much of an edge it started on.
                CUSTOM = vec4(rnd(s), 0.0, 0.5 + rnd(s) * 0.7, best);
                TRANSFORM = mat4(1.0);
                TRANSFORM[3].xyz = vec3(p.x, ground(p) + 0.15, p.y);
                VELOCITY = vec3(wind.x, 0.0, wind.y) * (0.8 + 0.5 * rnd(s));
            }

            void process() {
                CUSTOM.y += DELTA / LIFETIME;
                vec3 pos = TRANSFORM[3].xyz + VELOCITY * DELTA;
                // Over the ground, or out over a drop it was blown off, sinking slowly.
                float floor_at = ground(pos.xz) + 0.15;
                pos.y = max(floor_at + 0.04 * sin(TIME * 2.3 + CUSTOM.x * 30.0), TRANSFORM[3].y - DELTA * 1.2);
                vec2 d = normalize(wind + vec2(1e-4, 0.0));
                float along = (2.5 + length(wind) * 0.25) * CUSTOM.z * size;
                float across = 0.7 * CUSTOM.z * size;
                TRANSFORM[0] = vec4(d.x * along, 0.0, d.y * along, 0.0);
                TRANSFORM[1] = vec4(0.0, 1.0, 0.0, 0.0);
                TRANSFORM[2] = vec4(-d.y * across, 0.0, d.x * across, 0.0);
                TRANSFORM[3].xyz = pos;
                // Fading in and out slowly, so no wisp pops; gone a few metres out over a drop.
                float fade = smoothstep(0.0, 0.35, CUSTOM.y) * (1.0 - smoothstep(0.55, 1.0, CUSTOM.y));
                fade *= 1.0 - smoothstep(1.5, 5.0, pos.y - floor_at);
                // On an edge a wisp shows whole; on the open flats hardly.
                fade *= mix(0.1, 1.5, CUSTOM.w);
                COLOR = vec4(tint.rgb, tint.a * fade * strength);
            }
            """,
    });

    /// <summary>On the airless moons a shooting star now and then; in a shower one every second or two.</summary>
    private void ShootingStars(float t, float storm, Camera3D camera)
    {
        if (t < _nextMeteor)
            return;
        _nextMeteor = t + (storm > 0.3f ? 0.6f + (float)_random.NextDouble() * 1.5f : 12 + (float)_random.NextDouble() * 30);
        var heading = (float)_random.NextDouble() * Mathf.Tau;
        var height = Mathf.DegToRad(20 + (float)_random.NextDouble() * 45);
        var direction = new Vector3(Mathf.Cos(height) * Mathf.Cos(heading), Mathf.Sin(height), Mathf.Cos(height) * Mathf.Sin(heading));
        var distance = camera.Far * 0.7f;
        var across = direction.Cross(Vector3.Up).Normalized().Rotated(direction, ((float)_random.NextDouble() - 0.5f) * 1.2f);
        var length = distance * 0.05f;
        var streak = new MeshInstance3D
        {
            Mesh = new QuadMesh { Size = new Vector2(length, length * 0.012f) },
            MaterialOverride = new StandardMaterial3D
            {
                AlbedoTexture = Trail.Value, AlbedoColor = new Color(2.5f, 2.4f, 2.1f, 1), ShadingMode = BaseMaterial3D.ShadingModeEnum.Unshaded,
                Transparency = BaseMaterial3D.TransparencyEnum.Alpha, BlendMode = BaseMaterial3D.BlendModeEnum.Add, DisableFog = true,
            },
            CastShadow = GeometryInstance3D.ShadowCastingSetting.Off, Name = "ShootingStar",
        };
        AddChild(streak);
        var from = camera.GlobalPosition + direction * distance;
        streak.GlobalPosition = from;
        // Facing the camera, its long side along its flight.
        streak.GlobalBasis = new Basis(across, (-direction).Cross(across).Normalized(), -direction);
        var tween = streak.CreateTween();
        var flight = 0.6f + (float)_random.NextDouble() * 0.6f;
        tween.TweenProperty(streak, "global_position", from + across * length * 3, flight);
        tween.Parallel().TweenProperty(streak.MaterialOverride, "albedo_color:a", 0f, flight).SetEase(Tween.EaseType.In);
        tween.TweenCallback(Callable.From(streak.QueueFree));
    }

    // ---- sounds ---------------------------------------------------------------------------------

    private AudioStreamPlayer Loop(AudioStream stream, string name)
    {
        // On the effects' bus like the match's other sounds: played straight out, the wind blew on through a cutscene's silence.
        var player = new AudioStreamPlayer { Stream = stream, Name = name, VolumeDb = -60, Autoplay = true, Bus = GameAudio.EffectsBus };
        AddChild(player);
        return player;
    }

    private const int Rate = 22050;

    /// <summary>Wind: brown noise rising and falling in gusts, looped over nine seconds.</summary>
    private static readonly Lazy<AudioStreamWav> WindSound = new(() => Synth(9, (random, i, state) =>
    {
        state[0] = state[0] * 0.997f + ((float)random.NextDouble() - 0.5f) * 0.06f;
        state[1] += (((float)random.NextDouble() - 0.5f) * 0.0004f - state[1] * 0.00002f);
        var gust = 0.55f + 0.45f * Mathf.Sin(i / (float)Rate * 0.9f) * Mathf.Sin(i / (float)Rate * 0.37f + 1);
        // A gentle low-pass for the howl.
        state[2] += (state[0] - state[2]) * 0.08f;
        return state[2] * 3.2f * gust;
    }));

    /// <summary>
    /// Rain: one of two recordings of twenty seconds that loop without a seam, made Ogg from MP3s and brought to the
    /// same loudness (-24 LUFS).
    /// </summary>
    private static AudioStream Rain(int which) => Rains[which - 1].Value;

    // Loaded once and kept: loaded at a shower's change, the recording no one held any longer came from the disk again.
    private static readonly Lazy<AudioStream>[] Rains = [.. new[] { 1, 2 }.Select(which => new Lazy<AudioStream>(() =>
    {
        var stream = GD.Load<AudioStreamOggVorbis>($"res://assets/sounds/rain-{which}.ogg");
        stream.Loop = true;
        return stream;
    }))];

    /// <summary>Some seconds of sound from a sample function, the end blended into the start so it loops without a seam.</summary>
    private static AudioStreamWav Synth(float seconds, Func<Random, int, float[], float> sample)
    {
        var random = new Random(7);
        var state = new float[4];
        var fade = Rate;
        var total = (int)(seconds * Rate) + fade;
        var raw = new float[total];
        for (var i = 0; i < total; i++)
            raw[i] = sample(random, i, state);
        var length = total - fade;
        var data = new byte[length * 2];
        for (var i = 0; i < length; i++)
        {
            var v = raw[i];
            if (i < fade)
                v = Mathf.Lerp(raw[length + i], raw[i], i / (float)fade);
            var s = (short)Math.Clamp(v * 32767, short.MinValue, short.MaxValue);
            (data[i * 2], data[i * 2 + 1]) = ((byte)(s & 0xff), (byte)((s >> 8) & 0xff));
        }
        return new AudioStreamWav
        {
            Data = data, Format = AudioStreamWav.FormatEnum.Format16Bits, MixRate = Rate, Stereo = false,
            LoopMode = AudioStreamWav.LoopModeEnum.Forward, LoopBegin = 0, LoopEnd = length,
        };
    }

    // ---- pictures -------------------------------------------------------------------------------

    /// <summary>A shooting star's trail: bright at its head, fading behind.</summary>
    private static readonly Lazy<Texture2D> Trail = new(() => Effects.Generate(64, (x, y) =>
        new Color(1, 1, 1, Mathf.Clamp((x + 1) / 2, 0, 1) * Mathf.Clamp(1 - Mathf.Abs(y) * 1.2f, 0, 1))));

    /// <summary>A wisp of blown sand or snow: a long streak with ragged density along it.</summary>
    private static readonly Lazy<Texture2D> Wisp = new(() =>
    {
        var noise = new FastNoiseLite { Frequency = 0.08f, Seed = 11 };
        return Effects.Generate(64, (x, y) =>
        {
            var along = Mathf.Clamp(1 - Mathf.Abs(x), 0, 1);
            var across = Mathf.Clamp(1 - Mathf.Abs(y) * 1.3f, 0, 1);
            var ragged = 0.5f + 0.5f * noise.GetNoise2D(x * 40, y * 6);
            return new Color(1, 1, 1, Mathf.Pow(along, 0.7f) * across * across * ragged);
        });
    });
}
