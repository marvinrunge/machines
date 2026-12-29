using Godot;

namespace Machines.Game;

/// <summary>
/// How the remake's effects draw rounds in flight (see <see cref="ProjectileViews"/>), each pointing along its x
/// axis: energy bolts (plasma, pulse, the wasp's light sting) as a swirling ball of light with a tail, in place of
/// the original's flares; and on a missile's model an exhaust flame flickering at its tail, a hot glow in its
/// nozzle and a trail of smoke.
/// </summary>
public static class RoundLooks
{
    public static readonly Color Plasma = new(0.2f, 1f, 0.3f), Pulse = new(0.3f, 0.55f, 1f), Sting = new(1f, 0.38f, 0.12f);

    /// <summary>The bolt a weapon fires, or null for one that fires something else.</summary>
    public static Node3D? Bolt(string weapon) => weapon switch
    {
        "PLASMA_RIFLE" => Bolt(Plasma, 1.3f, 5f),
        "PLASMA_CANNON1" => Bolt(Plasma, 2f, 7f),
        "PLASMA_CANNON2" => Bolt(Plasma, 2.5f, 8f),
        "PULSE_RIFLE" => Bolt(Pulse, 1.1f, 4.5f),
        "PULSE_CANNON" => HeavyPulse(),
        "WASP_LIGHT_STING" => Bolt(Sting, 0.9f, 3.5f),
        "VIRUS" => Virus(),
        _ => null,
    };

    /// <summary>
    /// The pulse cannon's heavy round (user 2026-12-29: "Das sieht viel stumpfer aus jetzt"): a big ball of blue with a hot heart and
    /// a long tail with a bright thread. ProjectileViews lays the original's arrow of light over it.
    /// </summary>
    private static Node3D HeavyPulse()
    {
        var bolt = Bolt(Pulse, 2.1f, 9f);
        var thread = FxShaders.NewStreak(Pulse.Lerp(Colors.White, 0.4f), 4, 0.45f, 7, head: 1, taper: 0.2f, flicker: 0.3f, white: 0.7f);
        thread.Basis = Backwards;
        bolt.AddChild(thread);
        return bolt;
    }

    /// <summary>
    /// The virus's bolt, which the original never drew (its virusblt was not made): a crackling ball of yellow light, a short
    /// tail behind it and arcs leaping about it, the short circuit it brings (VirusArcs). In both looks.
    /// </summary>
    public static Node3D Virus()
    {
        var bolt = Bolt(VirusArcs.Yellow, 1.2f, 3f);
        bolt.AddChild(VirusArcs.Over(new Aabb(-Vector3.One * 0.55f, Vector3.One * 1.1f), quiet: 60));
        return bolt;
    }

    /// <summary>A ball of light <paramref name="size"/> metres across with a tail <paramref name="tail"/> metres long behind it.</summary>
    private static Node3D Bolt(Color colour, float size, float tail)
    {
        var bolt = new Node3D();
        bolt.AddChild(FxShaders.NewOrb(colour, 2.6f, size));
        var streak = FxShaders.NewStreak(colour, 2.2f, size * 0.5f, tail, head: 1, taper: 0.3f, white: 0.3f);
        streak.Basis = Backwards;
        bolt.AddChild(streak);
        return bolt;
    }

    /// <summary>A child's basis whose +z runs back along the round's -x, so a streak trails behind it.</summary>
    private static readonly Basis Backwards = new(new Vector3(0, 0, 1), Vector3.Up, new Vector3(-1, 0, 0));

    /// <summary>A sting's tip glowing hot (the front of <paramref name="model"/>) and a faint streak behind it.</summary>
    public static void HotTip(Node3D view, Mesh model)
    {
        var bounds = model.GetAabb();
        var centre = bounds.GetCenter();
        var tip = FxShaders.NewOrb(Sting, 2.5f, 0.6f);
        tip.Position = new Vector3(bounds.End.X - 0.1f, centre.Y, centre.Z);
        view.AddChild(tip);
        var streak = FxShaders.NewStreak(Sting, 1.5f, 0.15f, 2.5f, head: 1, taper: 0.3f, white: 0.3f);
        streak.Basis = Backwards;
        streak.Position = new Vector3(bounds.Position.X, centre.Y, centre.Z);
        view.AddChild(streak);
    }

    // The smoke of a missile's trail and the lumps in it, torn up as they thin out; one picture each for all missiles.
    private static readonly Lazy<Mesh> TrailSmoke = new(() => Effects.TornSmoke("smoke_04", 0.85f)),
        PuffSmoke = new(() => Effects.TornSmoke("smoke_08", 0.7f)), PuffSmokeSeven = new(() => Effects.TornSmoke("smoke_07", 0.7f));

    /// <summary>Thin at the nozzle and ever wider behind.</summary>
    private static readonly Lazy<CurveTexture> Widening = new(() =>
    {
        var curve = new Curve();
        curve.AddPoint(new Vector2(0, 0.12f));
        curve.AddPoint(new Vector2(0.25f, 0.42f));
        curve.AddPoint(new Vector2(1, 1));
        return new CurveTexture { Curve = curve };
    });

    /// <summary>
    /// A missile's exhaust at the tail of <paramref name="model"/> (the back of its bounds): a flickering flame as long
    /// as about five times its body is wide, a glow in its nozzle, and a smoke trail (named "Trail", which
    /// <see cref="ProjectileViews"/> leaves to drift when the missile is gone).
    /// </summary>
    public static void Exhaust(Node3D view, Mesh model, MissileLook? look = null)
    {
        // Each missile burns in the colour of its own light and trails smoke tinged with its trail's; the first
        // launcher's, which has no trail, burns clean with a longer flame.
        var burn = look?.Glow ?? new Color(1, 0.6f, 0.15f);
        var clean = look is { Trail: null };
        var tint = look?.Trail ?? new Color(1, 1, 1);
        var bounds = model.GetAabb();
        var centre = bounds.GetCenter();
        // The body's width: its fins make the bounds wider, so no more than a sixth of its length.
        var width = Mathf.Min(Mathf.Min(bounds.Size.Y, bounds.Size.Z), bounds.Size.X * 0.16f);
        var tail = new Vector3(bounds.Position.X, centre.Y, centre.Z);
        // The flame is sized by the body but never a mere spark: the thin missiles' would hardly show.
        var jet = Mathf.Max(width, 0.36f);
        // Its shape is the original's flame part's (MissileLook.Flame): a long cone, a short wide one, a thin streak, or none.
        var (reach, girth) = look is null ? (jet * 13, jet * 2.4f) : (look.Flame.Length * 1.3f, Mathf.Min(look.Flame.Width * 1.5f, look.Flame.Length * 0.75f));
        var flame = FxShaders.NewStreak(burn, 3.2f, Mathf.Max(girth, 0.01f), Mathf.Max(reach, 0.01f), head: 1, taper: 0.3f, flicker: look is { Rotate: true } ? 0.6f : 0.35f, white: 0.12f);
        flame.Name = "Jet";
        flame.SetMeta("reach", reach);
        flame.Visible = reach > 0;
        flame.Basis = Backwards;
        flame.Position = tail;
        view.AddChild(flame);
        // A white-hot core in the flame, and the glow in the nozzle, which flickers in size as the original's flame does (named "Glow").
        var core = FxShaders.NewStreak(burn.Lerp(Colors.White, clean ? 0.3f : 0.4f), clean ? 3 : 4, Mathf.Max(girth * 0.45f, 0.01f), Mathf.Max(reach * 0.5f, 0.01f), head: 1, taper: 0.2f, flicker: 0.5f, white: clean ? 0.35f : 0.55f);
        core.Name = "JetCore";
        core.SetMeta("reach", reach * 0.5f);
        core.Visible = reach > 0;
        core.Basis = Backwards;
        core.Position = tail;
        view.AddChild(core);
        // The light at the tail as large as the original's sprite reads, a star where the original's is one.
        var size = look is null ? jet * 3 : look.Rays > 0 ? look.GlowSize * 0.8f : look.GlowSize * 0.5f;
        var glow = look is { Rays: > 0 } ? FxShaders.NewFlash(burn.Lerp(Colors.White, 0.2f), 2.6f, size, look.Rays) : FxShaders.NewOrb(burn.Lerp(Colors.White, 0.25f), 3.5f, size);
        glow.Name = "Glow";
        glow.SetMeta("size", size);
        glow.Position = tail;
        view.AddChild(glow);
        if (clean)
            return;
        var smoke = Mathf.Max(jet * 6, 1.8f);
        var trail = new GpuParticles3D
        {
            Name = "Trail",
            Amount = bounds.Size.X > 5 ? 360 : 260,
            Lifetime = bounds.Size.X > 5 ? 3.4f : 2.5f,
            // The oldest first: by their places in the list the trail's order would jump where the list begins again.
            DrawOrder = GpuParticles3D.DrawOrderEnum.Lifetime,
            // A puff every third of a metre at the missiles' 50 m/s, so that the thin start of the trail is a line and not beads.
            FixedFps = 0,
            Interpolate = true,
            LocalCoords = false,
            CastShadow = GeometryInstance3D.ShadowCastingSetting.Off,
            DrawPass1 = TrailSmoke.Value,
            ProcessMaterial = new ParticleProcessMaterial
            {
                Spread = 180,
                InitialVelocityMin = 0,
                InitialVelocityMax = 1.3f,
                Gravity = new Vector3(0, 0.4f, 0),
                DampingMin = 0.5f,
                DampingMax = 1,
                // Thin where it leaves the nozzle, swelling quickly and then slowly as it thins out behind (user
                // 2026-12-14: the even tube looked dull), and curling a little in the air.
                // Wider still at its end, and to be seen through (user 2026-12-28): a dozen puffs lie over one another there, so
                // that each has to be thin.
                ScaleMin = smoke * 2.2f,
                ScaleMax = smoke * 5f,
                ScaleCurve = Widening.Value,
                TurbulenceEnabled = true,
                TurbulenceNoiseStrength = 0.7f,
                TurbulenceNoiseScale = 2.5f,
                TurbulenceInfluenceMin = 0.02f,
                TurbulenceInfluenceMax = 0.07f,
                AngleMin = -180,
                AngleMax = 180,
                // Lit by the flame where it leaves the nozzle, then its trail's colour thinning into grey.
                ColorRamp = Effects.Ramp(burn.Lerp(Colors.White, 0.5f) with { A = 0.6f }, tint.Lerp(new Color(0.8f, 0.79f, 0.78f), 0.22f) with { A = 0.24f }, tint.Lerp(new Color(0.6f, 0.6f, 0.61f), 0.6f) with { A = 0 }, hold: 0.2f),
            },
        };
        trail.Position = tail - Vector3.Right * width * 2;
        view.AddChild(trail);
        // The original's trail is sixteen puffs, each swelling from half of 1.5 m to five and a half times it in its
        // weapon's colour (MachPhysVapourTrail): the same puffs ride on the remake's smoke, so that it billows in
        // lumps as the original's does rather than running out as an even hose. Launcher 7's are of another smoke,
        // as the original gives it a texture of its own.
        var puffs = new GpuParticles3D
        {
            Name = "Puffs",
            Amount = 16,
            Lifetime = bounds.Size.X > 5 ? 2.6f : 2f,
            DrawOrder = GpuParticles3D.DrawOrderEnum.Lifetime,
            FixedFps = 0,
            Interpolate = true,
            LocalCoords = false,
            CastShadow = GeometryInstance3D.ShadowCastingSetting.Off,
            DrawPass1 = (look is { Model: "mis7" } ? PuffSmokeSeven : PuffSmoke).Value,
            ProcessMaterial = new ParticleProcessMaterial
            {
                Spread = 180,
                InitialVelocityMin = 0.2f,
                InitialVelocityMax = 0.9f,
                Gravity = new Vector3(0, 0.5f, 0),
                ScaleMin = smoke * 4.4f,
                ScaleMax = smoke * 6f,
                ScaleCurve = Widening.Value,
                AngleMin = -180,
                AngleMax = 180,
                // Unseen while it is still small at the nozzle, where it would sit as a dark ball on the flame.
                ColorRamp = Effects.Ramp(tint.Lerp(Colors.White, 0.35f) with { A = 0 }, tint.Lerp(new Color(0.8f, 0.8f, 0.8f), 0.4f) with { A = 0.34f },
                    tint.Lerp(new Color(0.6f, 0.6f, 0.61f), 0.6f) with { A = 0 }, hold: 0.45f),
            },
        };
        puffs.Position = trail.Position;
        view.AddChild(puffs);
        // The first metres of the trail still glow in the flame's colour: sparks of light that shrink away in a third of a second.
        var afterglow = new GpuParticles3D
        {
            Name = "Afterglow",
            Amount = 60,
            Lifetime = 0.3f,
            FixedFps = 0,
            Interpolate = true,
            LocalCoords = false,
            CastShadow = GeometryInstance3D.ShadowCastingSetting.Off,
            DrawPass1 = Effects.Billboard(Effects.Soft, additive: true),
            ProcessMaterial = new ParticleProcessMaterial
            {
                Spread = 180,
                InitialVelocityMin = 0,
                InitialVelocityMax = 0.3f,
                Gravity = Vector3.Zero,
                ScaleMin = Mathf.Min(smoke * 0.45f, 1.1f),
                ScaleMax = Mathf.Min(smoke * 0.7f, 1.6f),
                ScaleCurve = Effects.Shrink(),
                ColorRamp = Effects.Ramp(burn.Lerp(Colors.White, 0.4f) with { A = 0.8f }, burn with { A = 0.45f }, burn with { A = 0 }),
            },
        };
        afterglow.Position = tail - Vector3.Right * width;
        view.AddChild(afterglow);
    }
}
