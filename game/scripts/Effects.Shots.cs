using Godot;
using Machines.Import.Model;

namespace Machines.Game;

/// <summary>
/// The shots: in the remake's effects a flash at the muzzle and, for the weapons that strike at once (bolters, the
/// autocannon), a tracer racing to the mark and sparks or dust where it lands; the flamethrower throws a stream of
/// flame. In the classic look a glow at the muzzle and a glowing bar.
/// </summary>
public partial class Effects
{
    /// <summary>A round on its way; <see cref="Impact"/> marks the one that struck the ground.</summary>
    private sealed class Round
    {
        public bool Ground;
    }

    // The last round sent off: Game reports a bolt striking the ground as its shot and then an impact at its mark.
    private (Vector3 To, Round Round)? _lastRound;

    /// <summary>
    /// A shot from <paramref name="from"/> to <paramref name="to"/> at <paramref name="speed"/> m/s, or only its
    /// muzzle flash when the two are the same (rounds that fly are drawn by <see cref="ProjectileViews"/>). One that
    /// <paramref name="fliesOff"/> meets nothing: it streaks on out of sight and lands nowhere.
    /// </summary>
    public void Shot(Vector3 from, Vector3 to, string weapon, float speed, WeaponSpec? spec = null, bool fliesOff = false)
    {
        if (!GraphicsSettings.Effects)
        {
            ClassicShot(from, weapon, spec);
            return;
        }
        var towards = to - from;
        var direction = towards.Length() < 0.5f ? (Vector3?)null : towards.Normalized();
        if (weapon.StartsWith("FLAME_THROWER", StringComparison.Ordinal))
        {
            FlameJet(from, to, weapon);
            return;
        }
        MuzzleFlash(from, direction, weapon);
        if (direction is not null)
            Tracer(from, to, weapon, speed, fliesOff);
    }

    /// <summary>
    /// What the classic look shows at the muzzle: grey smoke from bolters (MachPhysBolter::fire) and flamethrowers
    /// (MachPhysFlameThrower::fire), and the weapon's own light.
    /// </summary>
    private void ClassicShot(Vector3 at, string weapon, WeaponSpec? spec)
    {
        var grey = new Color(0.78f, 0.78f, 0.78f);
        if (weapon.StartsWith("FLAME_THROWER", StringComparison.Ordinal))
            Wisps(at, 3, 1.5f, 1.7f, grey);
        else if (weapon.Contains("BOLTER") || weapon == "AUTO_CANNON")
            Wisps(at, 3, weapon == "AUTO_CANNON" ? 6 : 1.8f, 0.9f, grey);
        else if (Smokes(weapon))
            FiringSmoke(at);
        if (MuzzleLight(weapon, spec) is { } lit)
            SteadyLight(at, lit.Colour, lit.Range, spec is null ? 0.1f : RoundLit(spec));
    }

    /// <summary>How long a weapon's light stays on with each round: three quarters of the round's time (MachPhysWeapon::lighting).</summary>
    public static float RoundLit(WeaponSpec spec) => 0.75f * spec.BurstDuration / Math.Max(1, spec.BurstRounds);

    // The light each weapon's fire puts on its machine (MachPhysWeapon::lighting), bolters and pulse weapons as strong
    // as their EXTRAS say. Plasma weapons, multi launchers and the punch have none: their rounds carry theirs.
    private static (Color Colour, float Range)? MuzzleLight(string weapon, WeaponSpec? spec)
    {
        var strength = spec is not null && Machines.Sim.Combat.Blast.Extras(spec) is [var first, ..] ? first : 1;
        return weapon switch
        {
            "BOLTER" or "AUTO_CANNON" or "HEAVY_BOLTER1" or "HEAVY_BOLTER2" => (new Color(strength, strength, strength * 0.87f), 3),
            "FLAME_THROWER1" or "FLAME_THROWER2" => (new Color(1, 1, 165 / 255f), 5),
            "ELECTRIC_CHARGE" => (new Color(82 / 255f, 220 / 255f, 1), 4),
            "LARGE_MISSILE" or "NUCLEAR_MISSILE" => (new Color(0.784f, 0.784f, 0.784f), 5),
            "PULSE_RIFLE" or "PULSE_CANNON" => (new Color(strength * 42 / 255, strength * 97 / 255, strength * 209 / 255), 3),
            "WASP_LIGHT_STING" => (new Color(10.2f, 8, 2), 3),
            "WASP_METAL_STING" => (new Color(5.1f, 1, 1), 3),
            "BEE_BOMB" => (new Color(1, 5.1f, 1), 1.5f),
            "VIRUS" => (new Color(1.5f, 1.5f, 0), 5),
            "ORB_OF_TREACHERY" => (new Color(1.5f, 1.5f, 0.5f), 8),
            _ => null,
        };
    }

    /// <summary>How big a weapon's muzzle flash is: the bolter's small (bolter.cpp's 0.8), the heavy bolter's large (1.5).</summary>
    private static float FlashSize(string weapon) => weapon switch
    {
        "BOLTER" => 0.8f,
        "AUTO_CANNON" => 1.2f,
        _ when weapon.StartsWith("HEAVY_BOLTER", StringComparison.Ordinal) => 1.5f,
        _ when weapon.StartsWith("MULTI_LAUNCHER", StringComparison.Ordinal) || weapon == "LARGE_MISSILE" => 1.3f,
        _ when weapon.Contains("CANNON") => 1.4f,
        _ => 1f,
    };

    /// <summary>
    /// The flash as a weapon fires: a star of light turned at random, a tongue of fire along the barrel when its
    /// direction is known, a flash of light on what is round it, and smoke from the guns that smoke. Energy weapons
    /// flash in their colour; launchers puff smoke as their missile leaves.
    /// </summary>
    private void MuzzleFlash(Vector3 at, Vector3? direction, string weapon)
    {
        var colour = WeaponColour(weapon);
        var size = FlashSize(weapon);
        var energy = weapon.Contains("PLASMA") || weapon.Contains("PULSE") || weapon.Contains("STING") || weapon == "VIRUS";
        var star = energy ? FxShaders.NewOrb(colour, 4, 1.4f * size) : FxShaders.NewFlash(colour, 5, 1.6f * size, (float)GD.RandRange(4, 6));
        AddChild(star);
        star.GlobalPosition = at;
        Fade(star, 0.07f, grow: 1.3f);

        if (direction is { } along && !energy)
        {
            // The tongue: from the muzzle forward, bright at the muzzle; the streak runs back along its +z.
            var tongue = FxShaders.NewStreak(colour, 4, 0.55f * size, 1.1f * size, head: 1, taper: 0.25f);
            AddChild(tongue);
            tongue.GlobalPosition = at;
            tongue.LookAt(at - along, Mathf.Abs(along.Y) > 0.98f ? Vector3.Right : Vector3.Up);
            Fade(tongue, 0.06f);
        }
        Light(at, colour, 2.5f, 8, 0.08f);
        if (Smokes(weapon))
            FiringSmoke(at);
        else if (weapon.StartsWith("MULTI_LAUNCHER", StringComparison.Ordinal) || weapon == "LARGE_MISSILE")
            LaunchSmoke(at);
    }

    /// <summary>
    /// A pulse round leaves the muzzle: a ring of blue light across the line of fire opens from 1 to 5 m round in a
    /// third of a second and fades (MachPhysPulseWeapon::createPulseDisc).
    /// </summary>
    public void PulseRing(Vector3 at, Vector3 direction, Color? colour = null)
    {
        if (direction.LengthSquared() < 0.0001f)
            return;
        var material = new StandardMaterial3D
        {
            ShadingMode = BaseMaterial3D.ShadingModeEnum.Unshaded,
            AlbedoTexture = Ring,
            AlbedoColor = (colour ?? new Color(0.37f, 0.68f, 1f)) * 2.2f,
            Transparency = BaseMaterial3D.TransparencyEnum.Alpha,
            BlendMode = BaseMaterial3D.BlendModeEnum.Add,
            CullMode = BaseMaterial3D.CullModeEnum.Disabled,
            DepthDrawMode = BaseMaterial3D.DepthDrawModeEnum.Disabled,
        };
        var ring = new MeshInstance3D
        {
            Mesh = new QuadMesh { Size = Vector2.One * 2 },
            MaterialOverride = material,
            CastShadow = GeometryInstance3D.ShadowCastingSetting.Off,
        };
        AddChild(ring);
        ring.GlobalPosition = at;
        ring.LookAt(at + direction, Mathf.Abs(direction.Normalized().Y) > 0.98f ? Vector3.Right : Vector3.Up);
        var open = ring.CreateTween().SetParallel();
        open.TweenProperty(ring, "scale", Vector3.One * 5, 0.33f).From(Vector3.One).SetEase(Tween.EaseType.Out).SetTrans(Tween.TransitionType.Quad);
        open.TweenProperty(material, "albedo_color:a", 0f, 0.33f).SetEase(Tween.EaseType.In).SetTrans(Tween.TransitionType.Quad);
        open.Chain().TweenCallback(Callable.From(ring.QueueFree));
    }

    /// <summary>A missile leaves its launcher in a puff of smoke.</summary>
    public void LaunchSmoke(Vector3 at) =>
        Burst(at, amount: 4, lifetime: 1.4f, texture: Particle("smoke_04"), new ParticleProcessMaterial
        {
            Spread = 180,
            InitialVelocityMin = 0.5f,
            InitialVelocityMax = 1.5f,
            Gravity = new Vector3(0, 0.5f, 0),
            DampingMin = 1,
            DampingMax = 2,
            ScaleMin = 1.2f,
            ScaleMax = 2f,
            ScaleCurve = Grow(0.4f),
            AngleMin = -180,
            AngleMax = 180,
            ColorRamp = Ramp(new Color(0.85f, 0.84f, 0.82f, 0), new Color(0.8f, 0.8f, 0.78f, 0.5f), new Color(0.7f, 0.7f, 0.7f, 0)),
        }, additive: false);

    /// <summary>How near the eye a tracer may come, in metres, when it strikes the hull the view looks out of.</summary>
    private const float EyeClear = 5;

    /// <summary>
    /// A tracer: a streak of light that leaves the muzzle, races to the mark at the weapon's speed (seen for at least
    /// a few frames) and draws its tail in after it, the heavier guns' thicker. Where it lands, sparks off metal, or
    /// dust and a small burn on the ground.
    /// </summary>
    private void Tracer(Vector3 from, Vector3 to, string weapon, float speed, bool fliesOff = false)
    {
        var colour = WeaponColour(weapon);
        var round = new Round();
        _lastRound = (to, round);
        // Game aims at the middle of the machine; the tracer stops where it meets its hull.
        var struck = fliesOff ? null : Strike(from, to);
        var mark = struck?.Point ?? to;
        // A bolt at the hero the view looks out of met its hull a metre before the eye, on the line to the one firing, so
        // its head and its spark covered the middle of the screen in white: seen from the hull it ends a few metres out.
        if (IsInsideTree() && GetViewport()?.GetCamera3D() is { } camera && camera.GlobalPosition.DistanceTo(mark) < EyeClear
            && from.DistanceTo(camera.GlobalPosition) > EyeClear * 2)
        {
            var back = (from - mark).Normalized();
            for (var moved = 0f; moved < EyeClear * 2 && mark.DistanceTo(camera.GlobalPosition) < EyeClear; moved += 0.25f)
                mark += back * 0.25f;
        }
        var distance = from.DistanceTo(mark);
        if (distance < 0.5f)
            return;
        var direction = (mark - from) / distance;
        var longest = Mathf.Min(distance * 0.6f, 7f);
        var flight = Mathf.Clamp(distance / Mathf.Max(speed, 1), 0.05f, 0.6f);
        var tracer = FxShaders.NewStreak(colour, 5, 0.22f * FlashSize(weapon), longest, head: 1, taper: 0.4f);
        AddChild(tracer);
        tracer.GlobalPosition = from;
        tracer.LookAt(mark, Mathf.Abs(direction.Y) > 0.98f ? Vector3.Right : Vector3.Up);
        var landed = false;
        var tween = tracer.CreateTween();
        // How far the head has gone: on to the mark, then the tail catches up with it there.
        tween.TweenMethod(Callable.From<float>(gone =>
        {
            var head = Mathf.Min(gone, distance);
            tracer.GlobalPosition = from + direction * head;
            tracer.SetInstanceShaderParameter("reach", Mathf.Max(0.01f, head - Mathf.Max(0, gone - longest)));
            if (gone < distance || landed)
                return;
            landed = true;
            if (fliesOff)
                return;
            if (round.Ground)
                GroundHit(mark, direction);
            else
                MetalHit(mark, direction, struck?.Normal);
        }), 0f, distance + longest, flight * (distance + longest) / distance);
        tween.TweenCallback(Callable.From(tracer.QueueFree));
    }

    /// <summary>
    /// Where a shot from <paramref name="from"/> to <paramref name="to"/> first meets a machine or building round its
    /// mark (the actor views beside the effects), or null when it meets none. See <see cref="Strike"/>.
    /// </summary>
    private Vector3? Hull(Vector3 from, Vector3 to) => Strike(from, to)?.Point;

    /// <summary>
    /// Where a shot from <paramref name="from"/> to <paramref name="to"/> first meets the model of a machine or building
    /// round its mark, and the face's normal there. The mark is the middle Game aims at, or where the world's round
    /// stopped, at its hit radius and short of the model (the pod's box reaches far past its dome): so the shot goes on
    /// through the box of what stands at its mark until it meets the model. A shot that slips through the model past
    /// its middle is taken to the middle; one that still meets nothing stops where it enters the box, as before.
    /// </summary>
    private (Vector3 Point, Vector3? Normal)? Strike(Vector3 from, Vector3 to)
    {
        (Vector3 Point, Vector3? Normal)? nearest = null;
        var towards = to - from;
        if (towards.LengthSquared() < 1e-4f)
            return null;
        var direction = towards.Normalized();
        foreach (var node in GetParent().GetChildren())
        {
            if (node is not ActorView view || view.GlobalPosition.DistanceSquaredTo(to) > 400)
                continue;
            var local = view.GlobalTransform.AffineInverse();
            var box = view.Bounds;
            // Not the shooter it leaves.
            if (box.HasPoint(local * from))
                continue;
            var mark = local * to;
            var reach = box.Size.Length();
            var atMark = Outside(box, mark) < 2;
            var end = atMark ? to + direction * reach : to;
            if (Entry(box, local * from, local * end) is null)
                continue;
            (Vector3 Point, Vector3? Normal)? hit = view.Surface(from, end) is { } surface ? (surface.Point, surface.Normal) : null;
            if (hit is null && box.HasPoint(mark))
            {
                var middle = view.Centre;
                hit = view.Surface(from, middle + (middle - from).Normalized() * reach) is { } inner ? (inner.Point, inner.Normal) : null;
            }
            if (hit is null && atMark && Entry(box, local * from, mark) is { } entry)
                hit = (view.GlobalTransform * entry, null);
            if (hit is { } found && (nearest is null || from.DistanceSquaredTo(found.Point) < from.DistanceSquaredTo(nearest.Value.Point)))
                nearest = found;
        }
        return nearest;
    }

    /// <summary>How far <paramref name="point"/> lies outside the box (0 inside it).</summary>
    private static float Outside(Aabb box, Vector3 point) => (point - point.Clamp(box.Position, box.End)).Length();

    /// <summary>Where the line from <paramref name="start"/> to <paramref name="end"/> enters the box, or null if it misses it.</summary>
    private static Vector3? Entry(Aabb box, Vector3 start, Vector3 end)
    {
        var along = end - start;
        float near = 0, far = 1;
        for (var axis = 0; axis < 3; axis++)
        {
            var (s, v, low, high) = (start[axis], along[axis], box.Position[axis], box.End[axis]);
            if (Mathf.Abs(v) < 1e-6f)
            {
                if (s < low || s > high)
                    return null;
                continue;
            }
            var (t0, t1) = ((low - s) / v, (high - s) / v);
            near = Mathf.Max(near, Mathf.Min(t0, t1));
            far = Mathf.Min(far, Mathf.Max(t0, t1));
            if (near > far)
                return null;
        }
        return start + along * near;
    }

    /// <summary>
    /// The flamethrower's stream (flamethr.cpp): balls of flame thrown from the nozzle that swell as they fly, sink a
    /// little and burn out at the mark, leaving smoke there; where they reach the ground a small fire and a burn.
    /// </summary>
    private void FlameJet(Vector3 from, Vector3 to, string weapon)
    {
        var towards = to - from;
        var distance = Mathf.Max(towards.Length(), 1);
        var heavy = weapon == "FLAME_THROWER2" ? 1.3f : 1f;
        const float life = 0.5f;
        Light(from, new Color(1, 0.55f, 0.2f), 3, 10 * heavy, 0.4f);
        // A stream of balls of fire (flamebal.cpp) swelling as they fly, glowing where they crowd: only the
        // flipbook's burning half, the smoke comes after.
        Burst(from, amount: 30, lifetime: life, Flipbook("fireball", additive: true), new ParticleProcessMaterial
        {
            Direction = new Vector3(0, 0, -1),
            Spread = 4,
            InitialVelocityMin = distance / life * 0.85f,
            InitialVelocityMax = distance / life * 1.05f,
            Gravity = new Vector3(0, -4, 0),
            ScaleMin = 3.2f * heavy,
            ScaleMax = 4.4f * heavy,
            ScaleCurve = Grow(0.25f),
            AngleMin = -180,
            AngleMax = 180,
            AnimSpeedMin = 0.5f,
            AnimSpeedMax = 0.55f,
            ColorRamp = Ramp(new Color(1.7f, 1.4f, 1.1f, 1), new Color(1.4f, 1.1f, 0.85f, 1), new Color(0.9f, 0.6f, 0.4f, 0), hold: 0.6f),
        }, explosiveness: 0, facing: towards);
        // The smoke it leaves where it ends.
        Burst(from + towards * 0.75f, amount: 6, lifetime: 1.2f, Flipbook("fireball"), new ParticleProcessMaterial
        {
            EmissionShape = ParticleProcessMaterial.EmissionShapeEnum.Sphere,
            EmissionSphereRadius = 0.6f,
            Direction = Vector3.Up,
            Spread = 30,
            InitialVelocityMin = 0.6f,
            InitialVelocityMax = 1.4f,
            Gravity = Vector3.Zero,
            ScaleMin = 3.5f * heavy,
            ScaleMax = 5f * heavy,
            ScaleCurve = Grow(0.6f),
            AngleMin = -180,
            AngleMax = 180,
            AnimOffsetMin = 0.5f,
            AnimOffsetMax = 0.6f,
            AnimSpeedMin = 0.4f,
            AnimSpeedMax = 0.4f,
            ColorRamp = Ramp(new Color(1, 1, 1, 0), new Color(1, 1, 1, 0.7f), new Color(1, 1, 1, 0)),
        }, explosiveness: 0.2f);
        var round = new Round();
        _lastRound = (to, round);
        GetTree().CreateTimer(life * 0.9f).Timeout += () =>
        {
            if (round.Ground)
            {
                Burst(to, amount: 3, lifetime: 0.8f, Flipbook("flame", tall: true), new ParticleProcessMaterial
                {
                    EmissionShape = ParticleProcessMaterial.EmissionShapeEnum.Sphere,
                    EmissionSphereRadius = 0.8f,
                    Direction = Vector3.Up,
                    Spread = 15,
                    InitialVelocityMin = 0.5f,
                    InitialVelocityMax = 1.5f,
                    Gravity = Vector3.Zero,
                    ScaleMin = 1.5f,
                    ScaleMax = 2.4f,
                    AnimSpeedMin = 1,
                    AnimSpeedMax = 1,
                    ColorRamp = Ramp(new Color(1.8f, 1.7f, 1.6f, 1), new Color(1.4f, 1.3f, 1.2f, 1), new Color(1, 1, 1, 0)),
                });
                Scorch(to, 2f);
            }
        };
    }

    /// <summary>Fades out a shader effect (<c>fade</c>) over <paramref name="duration"/>, growing it, then frees it.</summary>
    private static void Fade(Node3D effect, float duration, float grow = 1)
    {
        var tween = effect.CreateTween().SetParallel();
        tween.TweenMethod(Callable.From<float>(f => ((GeometryInstance3D)effect).SetInstanceShaderParameter("fade", f)), 1f, 0f, duration);
        if (grow != 1)
            tween.TweenProperty(effect, "scale", effect.Scale * grow, duration);
        tween.Chain().TweenCallback(Callable.From(effect.QueueFree));
    }
}
