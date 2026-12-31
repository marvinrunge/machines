using Godot;
using Machines.Sim.Presentation;
using Machines.Sim.World;

namespace Machines.Game;

/// <summary>
/// The rounds in flight (<see cref="GameWorld.Projectiles"/>) as the original drew them: each weapon's own
/// projectile model (plasma and pulse bolts, missiles, stings) flying nose first at the height it was fired
/// from, and where one strikes, its weapon's splat. Without the exported effects a glowing streak stands in.
/// </summary>
public partial class ProjectileViews : Node3D
{
    // The projectile model each weapon fires (machphys: plasmbol, pulseblb, missile, stingl, stingm).
    private static readonly Dictionary<string, string> Models = new()
    {
        ["PLASMA_RIFLE"] = "plaboltr", ["PLASMA_CANNON1"] = "plaboltc", ["PLASMA_CANNON2"] = "plabolt2",
        ["PULSE_RIFLE"] = "pulboltr", ["PULSE_CANNON"] = "pulboltc",
        // Not launcher n's missile n: MachPhysMultiLauncher::createMissile gives launcher 1 missile 6 and so on (MissileLook).
        ["MULTI_LAUNCHER1"] = "mis6", ["MULTI_LAUNCHER2"] = "mis5", ["MULTI_LAUNCHER3"] = "mis1", ["MULTI_LAUNCHER4"] = "mis4",
        ["MULTI_LAUNCHER5"] = "mis2", ["MULTI_LAUNCHER6"] = "mis3", ["MULTI_LAUNCHER7"] = "mis7",
        // The Hailstorm's box of nine, the remake's own (Salvo), and so is its short fat rocket.
        ["MULTI_LAUNCHER8"] = "mis8",
        ["LARGE_MISSILE"] = "lmiss", ["WASP_LIGHT_STING"] = "stinglight", ["WASP_METAL_STING"] = "stingmetal",
    };

    /// <summary>The original's missile in the place of one of the remake's own: the original look has no other, and the remake's have the flame part from it.</summary>
    private static string Original(string model) => model == "mis8" ? "mis1" : model;

    /// <summary>Rounds leave the gun about this high above the ground and keep to it.</summary>
    private const float Height = 1.6f;

    private readonly Dictionary<int, (Projectile Projectile, Node3D View, Vector3 Muzzle)> _shown = [];
    private Func<int, ActorView?> _viewOf = _ => null;

    /// <summary>
    /// A round flies straight from its muzzle to the point it was fired at, where it meets the line the simulation flies it along
    /// from the machine's middle; one fired at a point nearer than this meets that line here. It once came onto it within 20 m and
    /// was seen to bend (user 2026-12-29: "der fliegt in so eine Kurve am Anfang").
    /// </summary>
    private const float NearestAim = 10;
    private GameWorld _world = null!;
    private ClassicAssets _assets = null!;

    /// <param name="barrelOf">
    /// The barrel a round leaves by, where the game keeps count of it across a gun's rounds (the copies of a Wired hero's
    /// battery fire from one gun); without it, the barrel its weapon counted.
    /// </param>
    public static ProjectileViews Create(GameWorld world, ClassicAssets assets, Func<int, ActorView?> viewOf, Effects? effects = null, GameAudio? audio = null,
        Func<Projectile, int>? barrelOf = null) =>
        new() { Name = "Projectiles", _world = world, _assets = assets, _viewOf = viewOf, _effects = effects, _audio = audio, _barrelOf = barrelOf ?? (p => p.Barrel) };

    private Func<Projectile, int> _barrelOf = p => p.Barrel;

    private Effects? _effects;
    private GameAudio? _audio;

    /// <summary>Of a salvo only so many are heard flying, as a sound card's voices gave out.</summary>
    private const int FlightVoices = 6;
    private int _flying;

    /// <summary>The round of a projectile as it is shown, while it flies.</summary>
    public Node3D? ViewOf(int projectile) => _shown.TryGetValue(projectile, out var shown) ? shown.View : null;

    /// <summary>Missiles (the multi-launchers' and the large missile) trail vapour and burst in fireballs (MachPhysMissile).</summary>
    /// <summary>The model of the solid round a weapon fires (a missile, a metal sting); null for one that fires light, bullets or none.</summary>
    public static string? RoundOf(string weapon) => IsMissile(weapon) || weapon == "WASP_METAL_STING" ? Models.GetValueOrDefault(weapon) : null;

    private static bool IsMissile(string weapon) => weapon.StartsWith("MULTI_LAUNCHER") || weapon == "LARGE_MISSILE";

    public override void _Process(double delta)
    {
        var live = new HashSet<int>();
        foreach (var projectile in _world.Projectiles)
        {
            live.Add(projectile.Id);
            if (!_shown.TryGetValue(projectile.Id, out var shown))
            {
                // It leaves the weapon's muzzle, straight to where it was fired at.
                var muzzle = _viewOf(projectile.Shooter)?.Muzzle(projectile.Mounting, projectile.Weapon, _barrelOf(projectile)) is { } at
                    ? at - Ground(projectile.Start)
                    : Vector3.Zero;
                shown = (projectile, NewView(projectile), muzzle);
                _shown[projectile.Id] = shown;
                _line[projectile.Id] = projectile.Position;
                // Straight from the muzzle's height to the height of what it was fired at, whatever the ground
                // does in between, as the original's rounds flew.
                var from = Ground(projectile.Start).Y + muzzle.Y;
                var to = AimHeight(projectile);
                _climb[projectile.Id] = (from, (to - from) / Mathf.Max(1, System.Numerics.Vector2.Distance(projectile.Start, projectile.Aim)));
                AddChild(shown.View);
                // A missile flies with its own sound, to the one who launched it in first person only the launch.
                if (_audio is not null && SoundTable.FlightSound(projectile.Weapon.TypeName) is { } flight && _flying < FlightVoices
                    && _world.Find<Machine>(projectile.Shooter) is not { DrivenByPlayer: true })
                {
                    var sound = _audio.Loop("Flight");
                    shown.View.AddChild(sound.Player);
                    sound.Play(flight);
                    _flying++;
                    sound.Player.TreeExiting += () => _flying--;
                }
                // A pulse weapon puts out a ring with every round (MachPhysPulseWeapon::createPulseDisc).
                if (projectile.Weapon.TypeName.StartsWith("PULSE") && muzzle != Vector3.Zero)
                {
                    var (mouth, along) = (Ground(projectile.Start) + muzzle, Direction(projectile) + Vector3.Up * _climb[projectile.Id].Item2);
                    if (GraphicsSettings.Effects)
                        _effects?.PulseRing(mouth, along);
                    else
                        Blowup.PulseDisc(mouth, along, _assets, this);
                }
            }
            // Between ticks the round flies on at its speed, so it moves smoothly; the tick sets it right again.
            var ahead = _line[projectile.Id] + projectile.Direction * projectile.Speed * (float)delta;
            _line[projectile.Id] = System.Numerics.Vector2.Distance(ahead, projectile.Position) < projectile.Speed * 0.1f
                ? ahead
                : projectile.Position;
            var travelled = System.Numerics.Vector2.Distance(_line[projectile.Id], projectile.Start);
            var (height, slope) = _climb[projectile.Id];
            var sideways = shown.Muzzle with { Y = 0 };
            // Past the point it was fired at it goes on straight, but never farther from its line than it began.
            var meets = Mathf.Max(NearestAim, System.Numerics.Vector2.Distance(projectile.Start, projectile.Aim));
            var share = 1 - travelled / meets;
            // A salvo's rocket climbs over that line and comes down on its point, nose first all the way.
            if (projectile.Lofted)
            {
                var along = Mathf.Clamp(travelled / Mathf.Max(0.1f, projectile.Reach), 0, 1);
                height += 4 * projectile.Rise * along * (1 - along);
                Place(shown.View, _line[projectile.Id], projectile, sideways * Mathf.Max(share, 0), -sideways / meets, height + slope * travelled,
                    slope + 4 * projectile.Rise * (1 - 2 * along) / Mathf.Max(0.1f, projectile.Reach));
            }
            else
                Place(shown.View, _line[projectile.Id], projectile, sideways * Mathf.Max(share, -1), share > -1 ? -sideways / meets : Vector3.Zero, height + slope * travelled, slope);
            if (shown.View is MeshInstance3D { Mesh: { } round })
                TextureMotion.Show(round, _world.Time);
            MissileLook.Of(projectile.Weapon.TypeName)?.Flick(shown.View, projectile.Id, _world.Time);
        }

        foreach (var id in _shown.Keys.Where(id => !live.Contains(id)).ToList())
        {
            _line.Remove(id);
            _climb.Remove(id);
            var (projectile, view, _) = _shown[id];
            _shown.Remove(id);
            // Struck short of its range: the weapon's splat where it hit.
            if (projectile.Travelled < projectile.Weapon.Range - 0.5f)
                Splat(view.GlobalPosition, projectile.Weapon.TypeName, view.GlobalBasis.X);
            // A missile or metal sting bursts wherever its flight ends.
            if (Blowup.BlastStrength(projectile.Weapon.TypeName) is > 0 and var strength)
            {
                if (!GraphicsSettings.Effects)
                    Blowup.Burst(projectile.Weapon.TypeName, _effects?.BurstPoint(view.GlobalPosition, view.GlobalBasis.X) ?? view.GlobalPosition, _assets, this);
                else if (IsMissile(projectile.Weapon.TypeName))
                    _effects?.MissileHit(view.GlobalPosition, view.GlobalBasis.X, strength);
            }
            if (IsMissile(projectile.Weapon.TypeName))
            {
                // Its trail drifts on and thins out behind it.
                if (view.GetNodeOrNull<GpuParticles3D>("Trail") is { } trail)
                {
                    trail.Reparent(this);
                    trail.Emitting = false;
                    GetTree().CreateTimer(trail.Lifetime + 0.2).Timeout += trail.QueueFree;
                }
            }
            // The orb of treachery stops where it got to and opens out to 10 m across as it fades in half a second
            // (MachPhysTreacheryOrb::suckRaceAt).
            if (projectile.Weapon.TypeName == "ORB_OF_TREACHERY" && view is MeshInstance3D { MaterialOverride: StandardMaterial3D ring })
            {
                // The remake's ball of colour in it goes out at once.
                foreach (var child in view.GetChildren())
                    child.QueueFree();
                var close = view.CreateTween().SetParallel();
                close.TweenProperty(view, "scale", Vector3.One * 5, 0.5f);
                close.TweenProperty(ring, "albedo_color:a", 0f, 0.5f);
                close.Chain().TweenCallback(Callable.From(view.QueueFree));
            }
            else
                view.QueueFree();
        }
        ShowMissilesInFlight((float)delta);
        // The posed ones drift along slowly, so that their trails are laid, and flicker as those in flight do.
        foreach (var (view, weapon, id) in _posed)
        {
            view.GlobalPosition += view.GlobalBasis.X * PosedSpeed * (float)delta;
            if (view is MeshInstance3D { Mesh: { } round })
                TextureMotion.Show(round, _world.Time);
            MissileLook.Of(weapon)?.Flick(view, id, _world.Time);
        }
    }

    private static Vector3 Direction(Projectile projectile) => new(projectile.Direction.X, 0, projectile.Direction.Y);

    private static Vector3 Ground(System.Numerics.Vector2 at) => ActorView.World(at) + Vector3.Up * Height;

    /// <summary>
    /// The local driver's machine, and how far above where its rounds of a run are sent the sight rests, on the picture of
    /// what it met: only its own rounds sent to the sight are drawn so lifted.
    /// </summary>
    public (int Shooter, float Lift) SightLift { get; set; } = (-1, 0);

    /// <summary>
    /// How high the point a round was fired at lies: the point under the crosshair it was fired at in first person (one that
    /// left along a turning gun, to where the world sent it);
    /// else the middle of the actor there (or the one it was aimed to miss, which the simulation aims at most 4.5 m
    /// beside it), so it flies up to a flyer; else above the ground.
    /// </summary>
    private float AimHeight(Projectile projectile)
    {
        if (projectile.Lofted)
            return projectile.AimHeight;
        if (projectile.Sighted)
            return projectile.AimHeight + (!projectile.OffSight && projectile.Shooter == SightLift.Shooter ? SightLift.Lift : 0);
        var target = _world.Actors
            .Where(a => a.Id != projectile.Shooter && !a.IsDead
                && System.Numerics.Vector2.Distance(a.Position, projectile.Aim) <= a.Radius + 5)
            .OrderBy(a => System.Numerics.Vector2.Distance(a.Position, projectile.Aim) - a.Radius)
            .FirstOrDefault();
        return target is not null && _viewOf(target.Id) is { } view ? view.Centre.Y : Ground(projectile.Aim).Y;
    }

    private static void Place(Node3D view, System.Numerics.Vector2 at, Projectile projectile, Vector3 offset, Vector3 drift, float height, float slope)
    {
        // Nose along the line of flight, climbing or falling with it; the models point along their x axis and
        // the basis keeps Godot's handedness.
        var forward = (Direction(projectile) + drift + Vector3.Up * slope).Normalized();
        var side = forward.Cross(Vector3.Up).Normalized();
        var position = ActorView.World(at) + offset;
        view.GlobalTransform = new Transform3D(new Basis(forward, side.Cross(forward), side), position with { Y = height });
    }

    // Where each round is on its line of flight, moved on smoothly between ticks, and the height it starts at
    // and climbs (or falls) by per metre.
    private readonly Dictionary<int, System.Numerics.Vector2> _line = [];
    private readonly Dictionary<int, (float Height, float Slope)> _climb = [];

    /// <summary>Energy rounds in flight that light their way, at most this many at once.</summary>
    private const int MostLitRounds = 8;
    private int _litRounds;

    /// <summary>
    /// For the warm-up (see <see cref="Warmup"/>): a round of every weapon that flies as it looks in flight, the nuke
    /// in flight, and what each does where its flight ends, all at <paramref name="at"/>.
    /// </summary>
    /// <summary>
    /// For pictures (MACHINES_SCREENSHOT_MISSILES): the seven launchers' missiles and the large one one above the other,
    /// <paramref name="gap"/> metres apart about <paramref name="at"/>, launcher 1's on top, each flying slowly along
    /// <paramref name="across"/> with its glow and trail.
    /// </summary>
    public void ShowMissiles(Machines.Import.Model.Race race, Vector3 at, Vector3 across, Vector3 up, float gap, int only = -1)
    {
        var names = new[] { "MULTI_LAUNCHER1", "MULTI_LAUNCHER2", "MULTI_LAUNCHER3", "MULTI_LAUNCHER4", "MULTI_LAUNCHER5", "MULTI_LAUNCHER6", "MULTI_LAUNCHER7", "LARGE_MISSILE" };
        for (var i = 0; i < names.Length; i++)
        {
            if (_world.Data.Parm.Weapons.FirstOrDefault(w => w.TypeName == names[i]) is not { } weapon || only >= 0 && i != only)
                continue;
            var view = NewView(new Projectile(-100 - i, weapon, 0, race, default, new System.Numerics.Vector2(1, 0)));
            AddChild(view);
            view.GlobalTransform = new Transform3D(new Basis(across, up, across.Cross(up)), only >= 0 ? at : at - up * (i - 3.5f) * gap);
            _posed.Add((view, names[i], -100 - i));
        }
    }

    private readonly List<(Node3D View, string Weapon, int Id)> _posed = [];

    /// <summary>The Ballista's rings for the remake's effects: the original's, glowing in the missile's blue.</summary>
    private Mesh? _blueRings;

    /// <summary>A copy of a mesh of glowing sprites that glows in another colour.</summary>
    private static Mesh Tinted(Mesh mesh, Color colour)
    {
        var copy = (Mesh)mesh.Duplicate();
        for (var surface = 0; surface < copy.GetSurfaceCount(); surface++)
            if (copy.SurfaceGetMaterial(surface)?.Duplicate() is ShaderMaterial material)
            {
                material.Shader = ClassicAssets.PaintedSpriteShader.Value;
                material.SetShaderParameter("colour", new Vector3(colour.R, colour.G, colour.B));
                copy.SurfaceSetMaterial(surface, material);
            }
        return copy;
    }

    /// <summary>How fast the posed missiles cross the picture, m/s: near a missile's own speed, so that the trail is laid as in a fight.</summary>
    public const float PosedSpeed = 35;

    public void ShowEach(IEnumerable<Machines.Import.Model.WeaponSpec> weapons, Machines.Import.Model.Race race, Vector3 at)
    {
        var id = 0;
        foreach (var weapon in weapons.Where(GameWorld.Flies))
        {
            var name = weapon.TypeName;
            var view = NewView(new Projectile(--id, weapon, 0, race, default, new System.Numerics.Vector2(1, 0)));
            AddChild(view);
            view.GlobalPosition = at;
            if (name.StartsWith("PULSE") && GraphicsSettings.Effects)
                _effects?.PulseRing(at, Vector3.Right);
            else if (name.StartsWith("PULSE"))
                Blowup.PulseDisc(at, Vector3.Right, _assets, this);
            Splat(at, name, Vector3.Right);
            var strength = Blowup.BlastStrength(name);
            if (strength > 0 && !GraphicsSettings.Effects)
                Blowup.Burst(name, at, _assets, this);
            else if (strength > 0 && IsMissile(name))
                _effects?.MissileHit(at, Vector3.Right, strength);
        }
        if (NukeView() is { } nuke)
        {
            AddChild(nuke);
            nuke.GlobalPosition = at;
        }
    }

    private Node3D NewView(Projectile projectile)
    {
        var view = Shape(projectile);
        var name = projectile.Weapon.TypeName;
        // Missiles trail vapour from their tail; the models point along their x axis. In the remake's effects they
        // burn with an exhaust flame and trail smoke from their real tail.
        // Each in its weapon's colours, and the first launcher's without a trail (MissileLook); the wasp's metal sting
        // trails red in the original's look.
        var look = MissileLook.Of(name);
        // The original's "flame" part of the missile's model (fx/<model>flame.json: the exporter writes it apart, since the
        // game hides it until the launch): cones of heat behind launchers 2, 3 and 5's, a streak behind 1's and 4's, and
        // the rings of light along the Ballista's (launcher 1 flies missile 6), which the user missed (2026-12-14). It
        // flickers and turns (MissileLook.Flick). The remake's exhaust stands in for it, but keeps the Ballista's rings.
        if (look is not null && Models.TryGetValue(name, out var body) && (!GraphicsSettings.Effects || name == "MULTI_LAUNCHER1")
            && _assets.EffectMesh(Original(body) + "flame") is { } flames)
            view.AddChild(new MeshInstance3D { Name = "Flame", Mesh = GraphicsSettings.Effects ? _blueRings ??= Tinted(flames, new Color(0.15f, 0.5f, 1.6f)) : flames,
                CastShadow = GeometryInstance3D.ShadowCastingSetting.Off });
        if (IsMissile(name) && GraphicsSettings.Effects && view is MeshInstance3D { Mesh: { } model })
            RoundLooks.Exhaust(view, model, look);
        else if (look is not null && (IsMissile(name) || !GraphicsSettings.Effects))
        {
            if (look.Trail is { } smoke)
            {
                var trail = Effects.VapourTrail(smoke);
                view.AddChild(trail);
                trail.Position = new Vector3(-0.8f, 0, 0);
            }
        }
        // The wasp's metal sting glows hot at its tip and streaks through the air.
        if (GraphicsSettings.Effects && name == "WASP_METAL_STING" && view is MeshInstance3D { Mesh: { } sting })
            RoundLooks.HotTip(view, sting);
        // In the remake energy rounds and missiles light the ground and machines they pass.
        var glow = name.Contains("PLASMA") ? RoundLooks.Plasma : name.Contains("PULSE") ? RoundLooks.Pulse
            : name == "WASP_LIGHT_STING" ? RoundLooks.Sting : IsMissile(name) ? look?.Glow ?? new Color(1, 0.6f, 0.3f) : (Color?)null;
        if (GraphicsSettings.Effects && _litRounds < MostLitRounds && glow is { } colour)
        {
            _litRounds++;
            view.AddChild(new OmniLight3D
            {
                LightColor = colour,
                LightEnergy = name == "PULSE_CANNON" ? 5 : 2,
                OmniRange = name == "PULSE_CANNON" ? 18 : 9,
                ShadowEnabled = false,
            });
            view.TreeExiting += () => _litRounds--;
        }
        // In the classic look a round carries the lights of its model (MachPhysPlasmaBolt::CreateLights).
        if (!GraphicsSettings.Effects && _litRounds < MostLitRounds && Models.TryGetValue(name, out var round) && _assets.EffectLights(Original(round)) is [var lit, ..])
        {
            _litRounds++;
            var strength = Mathf.Max(lit.Colour.R, Mathf.Max(lit.Colour.G, lit.Colour.B));
            view.AddChild(new OmniLight3D
            {
                LightColor = new Color(lit.Colour.R / strength, lit.Colour.G / strength, lit.Colour.B / strength),
                LightEnergy = Mathf.Sqrt(strength),
                OmniRange = lit.Range,
                Position = lit.Position,
                ShadowEnabled = false,
            });
            view.TreeExiting += () => _litRounds--;
        }
        return view;
    }

    private Node3D Shape(Projectile projectile)
    {
        if (projectile.Weapon.TypeName == "ORB_OF_TREACHERY" && Orb(projectile.Race) is { } orb)
            return orb;
        // The original had no picture of the virus's bolt: the remake's in either look.
        if (projectile.Weapon.TypeName == "VIRUS")
            return RoundLooks.Virus();
        // The remake's energy bolts in place of the original's flares.
        if (GraphicsSettings.Effects && RoundLooks.Bolt(projectile.Weapon.TypeName) is { } bolt)
        {
            if (projectile.Weapon.TypeName == "PULSE_CANNON" && _assets.EffectMesh("pulboltc") is { } arrow)
            {
                var light = new MeshInstance3D { Mesh = arrow, CastShadow = GeometryInstance3D.ShadowCastingSetting.Off };
                // Its flare in blue and faint: white and whole it glowed out into a ball of wool that hid the arrow.
                for (var s = 0; s < arrow.GetSurfaceCount(); s++)
                    if (arrow.SurfaceGetMaterial(s) is ShaderMaterial flare && flare.Duplicate() is ShaderMaterial faint)
                    {
                        faint.SetShaderParameter("colour", new Vector3(0.05f, 0.16f, 0.42f));
                        light.SetSurfaceOverrideMaterial(s, faint);
                    }
                bolt.AddChild(light);
            }
            return bolt;
        }
        if (Models.TryGetValue(projectile.Weapon.TypeName, out var model) && (_assets.EffectMesh(model) ?? _assets.EffectMesh(Original(model))) is { } mesh)
            return new MeshInstance3D { Mesh = mesh, CastShadow = GeometryInstance3D.ShadowCastingSetting.Off };

        // A streak in the weapon's colour.
        var colour = projectile.Weapon.TypeName.Contains("PLASMA") ? new Color(0.3f, 1, 0.4f)
            : projectile.Weapon.TypeName.Contains("PULSE") ? new Color(0.4f, 0.7f, 1)
            : new Color(1, 0.8f, 0.4f);
        return new MeshInstance3D
        {
            Mesh = new BoxMesh { Size = new Vector3(1.6f, 0.2f, 0.2f) },
            MaterialOverride = new StandardMaterial3D
            {
                ShadingMode = BaseMaterial3D.ShadingModeEnum.Unshaded,
                AlbedoColor = colour,
                EmissionEnabled = true,
                Emission = colour,
                EmissionEnergyMultiplier = 3,
            },
            CastShadow = GeometryInstance3D.ShadowCastingSetting.Off,
        };
    }

    /// <summary>
    /// The orb of treachery (MachPhysTreacheryOrb): a ring of the shooter's colour (MachPhysRadialDisc's ring_bt)
    /// that opens from nothing to 4 m across over 0.7 s, fading in, and flies on at half strength. It always faces
    /// the camera; the original's disc faced along its flight, edge-on from above. It is laid over what is behind
    /// it, as the original's was, not added to it: added, a red ring vanishes on red sand.
    /// </summary>
    private Node3D? Orb(Machines.Import.Model.Race race)
    {
        if (_assets.Texture("models/texture4/ring_bt.bmp") is not { } ring)
            return null;
        var colour = ClassicAssets.RaceColour(race);
        var material = new StandardMaterial3D
        {
            ShadingMode = BaseMaterial3D.ShadingModeEnum.Unshaded,
            Transparency = BaseMaterial3D.TransparencyEnum.Alpha,
            BillboardMode = BaseMaterial3D.BillboardModeEnum.Enabled,
            BillboardKeepScale = true,
            AlbedoTexture = ring,
            AlbedoColor = colour with { A = 0 },
            CullMode = BaseMaterial3D.CullModeEnum.Disabled,
        };
        var orb = new MeshInstance3D
        {
            Mesh = new QuadMesh { Size = new Vector2(2, 2) },
            MaterialOverride = material,
            CastShadow = GeometryInstance3D.ShadowCastingSetting.Off,
            Scale = Vector3.One * 0.01f,
        };
        // In the remake's effects the ring glows brighter, and a swirling ball of the colour in it.
        var lit = colour;
        if (GraphicsSettings.Effects)
        {
            lit = colour * 1.6f;
            orb.AddChild(FxShaders.NewOrb(colour, 2.5f, 1.1f));
        }
        var open = CreateTween().BindNode(orb).SetParallel();
        open.TweenProperty(orb, "scale", Vector3.One * 2, 0.7f);
        open.TweenProperty(material, "albedo_color", lit with { A = 1 }, 0.7f);
        open.Chain().TweenProperty(material, "albedo_color", lit with { A = 0.5f }, 0.05f);
        return orb;
    }

    /// <summary>The energy weapons' splat and aura where they hit (see <see cref="Blowup.Hit"/>; in the remake <see cref="Effects.EnergySplat"/>).</summary>
    private void Splat(Vector3 at, string weapon, Vector3 heading)
    {
        if (GraphicsSettings.Effects && _effects is not null && (weapon.Contains("PLASMA") || weapon.Contains("PULSE") || weapon == "WASP_LIGHT_STING"))
            _effects.EnergySplat(at, weapon, heading);
        else if (!GraphicsSettings.Effects)
            Blowup.Hit(weapon, at, _assets, this);
    }
}
