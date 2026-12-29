using Godot;
using Machines.Sim.Survival;
using Machines.Sim.World;
using NVector2 = System.Numerics.Vector2;

namespace Machines.Game;

// The growing heroes of an arena in the match: the keys of their abilities, held to see where one goes and let go to use it, the
// choice of an upgrade, and what the abilities look and sound like. Arena is the remake's own addition.
public partial class Game
{
    /// <summary>The sparks of a machine whose abilities are blocked, whoever did it.</summary>
    private static readonly Color JamColour = new(1f, 0.55f, 0.95f);

    /// <summary>What a race's energy glows like where nobody set it: the lamps' own amber.</summary>
    private static readonly Color Amber = new(1f, 0.72f, 0.3f);

    private readonly Dictionary<(Machines.Import.Model.Race Race, string? Energy), Color> _energies = [];

    /// <summary>
    /// The colour of a hero's energy: what its player chose for it, else its race's (user 2026-12-28: the abilities' marks "sollten
    /// die Farbe der ausgewählten Energie haben"). A dark choice is raised to where it can still glow.
    /// </summary>
    public Color EnergyOf(PlayerId player)
    {
        var key = (Race: Look(World.Players.RaceOf(player)), PaintOf(player)?.Energy);
        if (_energies.TryGetValue(key, out var known))
            return known;
        var picked = key.Energy is { } html ? Color.FromHtml(html) : LackShader.Presets[key.Race].Energy ?? Amber;
        var most = Mathf.Max(picked.R, Mathf.Max(picked.G, picked.B));
        return _energies[key] = most < 0.02f ? Colors.White : new Color(picked.R / most, picked.G / most, picked.B / most);
    }

    /// <summary>The same for what shines by adding light, whose shaders take it as it is: without this a soft colour burns out to white.</summary>
    private Color ShineOf(PlayerId player) => EnergyOf(player).SrgbToLinear();

    /// <summary>The ability whose key is held; -1 while none is.</summary>
    private int _aimingSkill = -1;

    private sealed class HeroLights
    {
        public MeshInstance3D? Plate;
        public FormShell? Mantle;
        public List<Node3D> Beams { get; } = [];
        public double Sparks;
        public GameAudio.LoopSound? Burning;
    }

    private sealed class ZoneLook
    {
        public required Node3D Node { get; init; }
        public Action<float>? Follow { get; init; }
        public List<GpuParticles3D> Particles { get; init; } = [];
    }

    private readonly Dictionary<int, HeroLights> _heroLights = [];
    private readonly Dictionary<int, ZoneLook> _zoneLooks = [];

    // ---- the keys -----------------------------------------------------------------------------------

    private static KeyMap.Act SkillKey(int slot) => slot switch { 0 => KeyMap.Act.Ability1, 1 => KeyMap.Act.Ability2, _ => KeyMap.Act.Special };

    /// <summary>Whether an ability is the side step, which has a key of its own.</summary>
    private bool Steps(int slot) => World.ArenaHeroOf(Me) is { Line: { } } hero && hero.Skill(slot).Id == "step";

    /// <summary>The keys only a growing hero has. True if the event was one of them.</summary>
    private bool GrowthInput(InputEvent @event)
    {
        for (var slot = 0; slot < 3; slot++)
        {
            if (!KeyMap.Is(@event, SkillKey(slot)) && !(Steps(slot) && KeyMap.Is(@event, KeyMap.Act.SideStep)))
                continue;
            BeginSkill(slot);
            return true;
        }
        if (KeyMap.Is(@event, KeyMap.Act.Bought))
        {
            _aimingSkill = -1;
            UseAbility(0);
            return true;
        }
        if (KeyMap.Is(@event, KeyMap.Act.Choice1) || KeyMap.Is(@event, KeyMap.Act.Choice2))
        {
            if (!RefusesOrders() && World.ArenaHeroOf(Me) is { ChoiceDue: > 0 and var due })
                Issue(new ArenaChoiceCommand(Player, due, KeyMap.Is(@event, KeyMap.Act.Choice1) ? 0 : 1));
            return true;
        }
        if (KeyMap.Is(@event, KeyMap.Act.Dash))
            _aimingSkill = -1;
        return false;
    }

    /// <summary>
    /// An ability's key goes down: one that works on the hero itself is used at once, any other shows the ground it would cover
    /// until the key is let go. Another ability's key calls the first one off.
    /// </summary>
    private void BeginSkill(int slot)
    {
        if (RefusesOrders() || World.Wired?.Heroes.GetValueOrDefault(Me) is not { } state || World.ArenaHeroOf(Me) is not { Line: { } } hero)
            return;
        var held = _aimingSkill;
        _aimingSkill = -1;
        if (World.WhyNoSkill(state, slot) is { } why)
        {
            RunRefused(HangarText.Reason(why));
            return;
        }
        if (held >= 0 && held != slot)
            return;
        // A side step gets out of the way of something: it goes at once, with no area shown first.
        if (hero.Skill(slot).Aim == ArenaAim.Self || hero.Skill(slot).Id is "step" or "beam" or "recoil")
            Issue(new ArenaSkillCommand(Player, slot, SkillAim(slot)));
        else
            _aimingSkill = slot;
    }

    /// <summary>The key of the ability aimed is let go: it is used where the sight rests. Watched before any panel can take the release.</summary>
    private void SkillReleased(InputEvent @event)
    {
        if (_aimingSkill is not (>= 0 and var slot) || !KeyMap.IsUp(@event, SkillKey(slot)))
            return;
        _aimingSkill = -1;
        if (!ScreenOver && !RefusesOrders() && World.HeroOf(Me) is not null)
            Issue(new ArenaSkillCommand(Player, slot, SkillAim(slot)));
    }

    /// <summary>Where an ability goes: the side step the way the hero drives, all others where the sight rests.</summary>
    private NVector2 SkillAim(int slot)
    {
        if (World.HeroOf(Me) is { } machine && World.ArenaHeroOf(Me) is { Line: { } } hero && hero.Skill(slot).Id == "step")
            return machine.Position + DriveWay(machine) * 10;
        var (sight, _) = SightAt(GetViewport().GetVisibleRect().Size / 2, OrderSight);
        return new NVector2(sight.X, sight.Z);
    }

    // ---- every frame --------------------------------------------------------------------------------

    /// <summary>The area of the ability aimed, and the lights and flames of all that work.</summary>
    private void FollowSkills(double delta)
    {
        if (!World.Growing || World.Arena is not { } arena || _marks is null)
            return;
        var state = World.Wired!.Heroes.GetValueOrDefault(Me);
        if (_aimingSkill >= 0 && (state is null || ScreenOver || MatchOver || World.HeroOf(Me) is null))
            _aimingSkill = -1;
        _marks.Aimed = _aimingSkill >= 0 ? World.SkillAreas(state!, _aimingSkill, SkillAim(_aimingSkill)) : [];
        _marks.AimedReady = _aimingSkill >= 0 && World.WhyNoSkill(state!, _aimingSkill) is null;
        if (_hud.Wired is { } hud)
            hud.AimedSkill = _aimingSkill;
        foreach (var (player, hero) in arena.Heroes)
            LightHero(player, hero, delta);
        foreach (var id in _heroLights.Keys.Where(id => !_views.ContainsKey(id)).ToList())
        {
            foreach (var light in (Node3D?[])[_heroLights[id].Plate, _heroLights[id].Mantle, .. _heroLights[id].Beams])
                light?.QueueFree();
            _heroLights.Remove(id);
        }
        LightZones(arena);
        LightBoss(arena, delta);
    }

    /// <summary>A hero's plate, mantle and beam, and the sparks of its overload, stun or blocked abilities.</summary>
    private void LightHero(PlayerId player, ArenaHero hero, double delta)
    {
        if (World.HeroOf(player) is not { } machine || !_views.TryGetValue(machine.Id, out var view))
            return;
        if (!_heroLights.TryGetValue(machine.Id, out var lights))
            _heroLights[machine.Id] = lights = new HeroLights();
        var (now, powers) = (World.Time, hero.Powers);
        var seen = view.Visible && !(machine.Id == _driven?.Id && InsideOwnHero);
        var struck = Math.Clamp(1 - (now - powers.GuardedAt) / 0.3f, 0, 1);
        var size = view.Bounds.Size * view.Scale.X;
        var around = new Vector3(Mathf.Max(size.X, size.Z), size.Y, Mathf.Max(size.X, size.Z)) * 0.5f;
        var colour = ShineOf(player);

        void Shield(ref MeshInstance3D? shield, bool on, float open, float wide, float strength)
        {
            if (!on)
            {
                if (shield is not null)
                    shield.Visible = false;
                return;
            }
            if (shield is null)
                _effects.AddChild(shield = Effects.NewShield(colour, open));
            shield.Visible = seen;
            var heading = World.HeadingOf(machine);
            var ahead = new Vector3(MathF.Cos(heading), 0, MathF.Sin(heading));
            shield.GlobalTransform = new Transform3D(new Basis(ahead * around.X * wide, Vector3.Up * around.Y * wide, ahead.Cross(Vector3.Up) * around.Z * wide), view.Centre);
            shield.SetInstanceShaderParameter("open", open);
            shield.SetInstanceShaderParameter("strength", strength);
            shield.SetInstanceShaderParameter("struck", struck);
        }

        Shield(ref lights.Plate, powers.PlateUntil > now, hero.Has("plate2") ? ArenaPower.WidePlateCos : ArenaPower.PlateCos, 1.35f, 1.4f * Math.Clamp((powers.PlateUntil - now) / 0.25f, 0, 1));
        // The mantle lies round the machine as that is shaped; another machine or other weapons need another.
        if (lights.Mantle is { } worn && !worn.Fits(view.Parts))
        {
            worn.QueueFree();
            lights.Mantle = null;
        }
        if (lights.Mantle is null && view.Parts is { } parts)
            _effects.AddChild(lights.Mantle = new FormShell(parts, colour));
        lights.Mantle?.Follow(powers.MantleUntil > now && powers.MantleLeft > 0 ? 0.1f + 0.12f * Math.Clamp(powers.MantleLeft / MathF.Max(1, powers.MantleWhole), 0, 1) : 0, struck, seen);

        BeamOf(hero, machine, view, lights);
        view.Cloak(InShadow(machine) && World.Cloaked(machine) ? 1 : World.CloakLeft(World.Wired!.Heroes[player]) == 0 ? 0.55f : 0, delta);

        // Sparks fly while the weapons are overloaded, the machine is stunned or its abilities are blocked.
        var stunned = World.Arena!.Statuses.TryGetValue(machine.Id, out var status) && status.StunUntil > now;
        Color? spark = powers.OverUntil > now ? colour : stunned ? HudInk.Ice : World.Silenced(machine) ? JamColour : null;
        lights.Sparks -= delta;
        if (spark is { } lit && lights.Sparks <= 0 && view.Visible && seen)
        {
            lights.Sparks = 0.35;
            _effects.SparkShower(view.Centre + Vector3.Up * around.Y * 0.5f, Vector3.Up, 10, lit);
        }
    }

    /// <summary>
    /// The steady beam leaves every plasma cannon the hero carries (user 2026-12-28: "der soll aus den Laserkanonen kommen"); it is
    /// their green whatever the energy chosen (user 2026-12-28: "immer grün ... entsprechend der Plasmakanonen"); they
    /// point where it goes, and the beams meet where it ends.
    /// </summary>
    private void BeamOf(ArenaHero hero, Machine machine, ActorView view, HeroLights lights)
    {
        var powers = hero.Powers;
        if (powers.BeamUntil <= World.Time)
        {
            foreach (var beam in lights.Beams)
                beam.QueueFree();
            lights.Beams.Clear();
            lights.Burning?.Play(null);
            view.BeamBearing = null;
            return;
        }
        view.BeamBearing = powers.BeamFacing;
        var guns = machine.Weapons.Concat(machine.AutoGuns.SelectMany(a => a.Weapons)).Where(w => w.Spec.TypeName.StartsWith("PLASMA")).DistinctBy(w => w.Mounting).ToList();
        var reach = hero.Skill(2).Reach;
        if (lights.Beams.Count == 0)
        {
            foreach (var _ in Enumerable.Range(0, Math.Max(1, guns.Count)))
            {
                var beam = Effects.NewBeam(RoundLooks.Plasma, reach);
                _effects.AddChild(beam);
                lights.Beams.Add(beam);
            }
            _audio.Play("SID_ARENA_BEAM", view.Centre);
            if (lights.Burning is null || !IsInstanceValid(lights.Burning.Player))
            {
                lights.Burning = _audio.Loop("Beam");
                view.AddChild(lights.Burning.Player);
            }
            lights.Burning.Play("SID_ARENA_BEAM_ON");
        }
        var way = new Vector3(MathF.Cos(powers.BeamFacing), 0, MathF.Sin(powers.BeamFacing));
        // Along the ground where that rises or falls away ahead.
        var end = ActorView.World(machine.Position + new NVector2(way.X, way.Z) * reach) + Vector3.Up * view.Bounds.Size.Y * view.Scale.Y * 0.4f;
        for (var i = 0; i < lights.Beams.Count; i++)
        {
            var from = i < guns.Count && view.Muzzle(guns[i].Mounting, guns[i].Spec, 0) is { } muzzle ? muzzle : view.Centre + way * machine.Radius;
            lights.Beams[i].Visible = view.Visible;
            lights.Beams[i].LookAtFromPosition(from, from - (end - from), Vector3.Up);
        }
    }

    /// <summary>Whether the view is from inside the own hero, where a shield round it would lie over all there is to see.</summary>
    private bool InsideOwnHero => !ChaseView;

    /// <summary>What an ability has laid on the ground, beside its mark: a grenade in flight, flames, smoke, rockets, the light from the sky.</summary>
    private void LightZones(ArenaRun arena)
    {
        foreach (var zone in arena.Zones)
        {
            if (!_zoneLooks.TryGetValue(zone.Id, out var look))
                _zoneLooks[zone.Id] = look = LookOf(zone);
            look.Follow?.Invoke(World.Time);
        }
        foreach (var id in _zoneLooks.Keys.Where(id => !arena.Zones.Exists(z => z.Id == id)).ToList())
        {
            var gone = _zoneLooks[id];
            _zoneLooks.Remove(id);
            foreach (var particles in gone.Particles)
                particles.Emitting = false;
            // The last flames and clouds burn out where they are.
            if (gone.Particles.Count > 0)
                gone.Node.GetTree().CreateTimer(gone.Particles.Max(p => p.Lifetime)).Timeout += gone.Node.QueueFree;
            else
                gone.Node.QueueFree();
        }
    }

    private ZoneLook LookOf(ArenaZone zone)
    {
        var node = new Node3D { Name = $"Skill{zone.Kind}" };
        _effects.AddChild(node);
        var at = ActorView.World(zone.At);
        ZoneLook Burning(IEnumerable<GpuParticles3D> particles)
        {
            var look = new ZoneLook { Node = node };
            foreach (var one in particles)
            {
                node.AddChild(one);
                one.Emitting = true;
                look.Particles.Add(one);
            }
            return look;
        }
        switch (zone.Kind)
        {
            case "grenade":
                var from = World.HeroOf(zone.Owner) is { } thrower && _views.TryGetValue(thrower.Id, out var hand) ? hand.Centre : at + Vector3.Up * 4;
                var ball = FxShaders.NewOrb(ShineOf(zone.Owner), 3, 1.3f);
                node.AddChild(ball);
                return new ZoneLook
                {
                    Node = node,
                    Follow = now =>
                    {
                        var t = Math.Clamp((now - zone.From) / MathF.Max(0.05f, zone.StrikeAt - zone.From), 0, 1);
                        ball.GlobalPosition = from.Lerp(at, t) + Vector3.Up * (MathF.Sin(t * MathF.PI) * (3 + from.DistanceTo(at) * 0.15f));
                    },
                };
            case "burn":
                // They spread out along the strip as the Knight's jets lay it.
                const int Fires = 8;
                Vector3 Fire(int i) => ActorView.World(zone.At + zone.Way * ((i + 0.5f) / Fires - 0.5f) * zone.Length) + Vector3.Up * 0.3f;
                var burning = Burning(Enumerable.Range(0, Fires).Select(i =>
                {
                    var fire = Effects.DamageFire(zone.Radius * 1.5f, 3.2f);
                    fire.Position = Fire(i);
                    return fire;
                }));
                return new ZoneLook
                {
                    Node = node,
                    Particles = burning.Particles,
                    Follow = _ =>
                    {
                        for (var i = 0; i < Fires; i++)
                            burning.Particles[i].Position = Fire(i);
                    },
                };
            case "smoke":
                const int Clouds = 7;
                return Burning(Enumerable.Range(0, Clouds).Select(i =>
                {
                    var cloud = Effects.SmokeBank(zone.Radius * 0.62f);
                    var angle = Mathf.Tau * i / (Clouds - 1);
                    var off = i == Clouds - 1 ? NVector2.Zero : new NVector2(MathF.Cos(angle), MathF.Sin(angle)) * (zone.Radius * 0.6f);
                    cloud.Position = ActorView.World(zone.At + off) + Vector3.Up * 1.5f;
                    return cloud;
                }));
            case "carpet":
                return new ZoneLook { Node = node, Follow = Rockets(zone, node) };
            case "ion":
                return new ZoneLook { Node = node, Follow = IonPointers(zone, node, at) };
            case "wall":
                var wall = Effects.NewWall(zone, _assets.ArtefactMesh("commsat", "walla"));
                node.AddChild(wall);
                var risen = false;
                return new ZoneLook
                {
                    Node = node,
                    Follow = now =>
                    {
                        // Pushed up out of the ground, trembling when it is struck, and drawn back into it.
                        var up = Math.Clamp(MathF.Min((now - zone.From) / 0.3f, (zone.Until - now) / 0.6f), 0, 1);
                        var worn = 1 - Math.Clamp(zone.Left / MathF.Max(1, zone.Whole), 0, 1);
                        wall.Position = at + Vector3.Down * ((1 - up * up * (3 - 2 * up)) * Effects.WallHigh + worn * 0.5f);
                        if (up >= 1 && !risen)
                        {
                            risen = true;
                            _effects.KickUp(at, new Vector2(zone.Radius, zone.Radius) * 0.7f);
                            CameraRig.Shake(at, 1.5f, 0.25f);
                        }
                    },
                };
            case "splinters":
                // Splinters of the grenade keep springing up where they lie.
                var next = zone.From;
                return new ZoneLook
                {
                    Node = node,
                    Follow = now =>
                    {
                        if (now < next)
                            return;
                        next = now + 0.12f;
                        var (angle, off) = (GD.Randf() * Mathf.Tau, MathF.Sqrt(GD.Randf()) * zone.Radius);
                        _effects.SparkShower(ActorView.World(zone.At + new NVector2(MathF.Cos(angle), MathF.Sin(angle)) * off) + Vector3.Up * 0.3f, Vector3.Up, 7, new Color(1f, 0.75f, 0.35f));
                    },
                };
            case "alarm":
                return new ZoneLook { Node = node, Follow = Alarm(zone, node) };
            case "workshop":
                return Mended(zone, node);
            default:
                return BossLookOf(zone, node, at) ?? new ZoneLook { Node = node };
        }
    }

    /// <summary>What a red alert looks like, whoever calls it.</summary>
    private static readonly Color AlarmRed = new(1f, 0.12f, 0.06f);

    /// <summary>What mends glows green, whatever energy the hero chose (user 2026-12-29).</summary>
    private static readonly Color MendGreen = new(0.2f, 1f, 0.35f);

    /// <summary>
    /// A red alert: a red ring runs out every other second, and over each machine, tower and turret it speeds up a red lamp
    /// flashes, so that everybody sees whom it makes stronger.
    /// </summary>
    private Action<float> Alarm(ArenaZone zone, Node3D node)
    {
        var next = zone.From;
        var lamps = new Dictionary<int, MeshInstance3D>();
        return now =>
        {
            if (now >= next)
            {
                next = now + 1.6f;
                _effects.LocatePulse(ActorView.World(zone.At), zone.Radius, AlarmRed, 0.6f);
            }
            var race = World.Players.RaceOf(zone.Owner);
            var stirred = World.Constructions.Where(c => c.Weapons.Count > 0 && c.Complete && !World.AreEnemies(c.Race, race)).Cast<Actor>()
                .Concat(World.Machines.Where(m => !m.IsDead && !World.AreEnemies(m.Race, race))).Where(a => NVector2.Distance(a.Position, zone.At) < zone.Radius).Select(a => a.Id).ToHashSet();
            var beat = MathF.Pow(0.5f + 0.5f * MathF.Sin((now - zone.From) * MathF.Tau * 1.6f), 3);
            foreach (var id in stirred)
            {
                if (!_views.TryGetValue(id, out var view))
                    continue;
                if (!lamps.TryGetValue(id, out var lamp))
                    node.AddChild(lamps[id] = lamp = FxShaders.NewOrb(AlarmRed.SrgbToLinear(), 3, 1.6f));
                lamp.Visible = view.Visible;
                lamp.GlobalPosition = view.Centre with { Y = view.Top + 1.2f };
                lamp.SetInstanceShaderParameter("energy", 0.4f + 5 * beat);
            }
            foreach (var id in lamps.Keys.Where(id => !stirred.Contains(id) || !_views.ContainsKey(id)).ToList())
            {
                lamps[id].QueueFree();
                lamps.Remove(id);
            }
        };
    }

    /// <summary>A repair field: green sparks rise all over it, a green ring runs out, and welding light plays over whoever it mends.</summary>
    private ZoneLook Mended(ArenaZone zone, Node3D node)
    {
        var motes = Effects.MendingMotes(zone.Radius, MendGreen);
        node.AddChild(motes);
        motes.Emitting = true;
        var (next, spark) = (zone.From, zone.From + 0.2f);
        return new ZoneLook
        {
            Node = node,
            Particles = [motes],
            Follow = now =>
            {
                motes.Position = ActorView.World(zone.At) + Vector3.Up * 0.3f;
                if (now >= next)
                {
                    next = now + 1.1f;
                    _effects.LocatePulse(ActorView.World(zone.At), zone.Radius, MendGreen, 0.45f);
                }
                if (now < spark)
                    return;
                spark = now + 0.35f;
                var race = World.Players.RaceOf(zone.Owner);
                foreach (var patient in World.Machines.Where(m => !m.IsDead && !World.AreEnemies(m.Race, race) && NVector2.Distance(m.Position, zone.At) < zone.Radius
                    && (m.HitPoints < m.MaxHitPoints || m.Armour < m.MaxArmour)))
                    if (_views.TryGetValue(patient.Id, out var view) && view.Visible)
                        _effects.SparkShower(view.Centre + new Vector3((float)GD.RandRange(-1.2, 1.2), (float)GD.RandRange(-0.5, 1.2), (float)GD.RandRange(-1.2, 1.2)), Vector3.Up, 9, MendGreen);
            },
        };
    }

    /// <summary>
    /// Before the ion cannon strikes, five thin rays from the sky feel out the ground it will burn: they circle in from its rim,
    /// faster and faster, and meet where the column comes down.
    /// </summary>
    private Action<float> IonPointers(ArenaZone zone, Node3D node, Vector3 at)
    {
        var rays = Enumerable.Range(0, 5).Select(_ => FxShaders.NewStreak(ShineOf(zone.Owner), 3, 0.7f, 160, head: 0, flicker: 0.3f)).ToList();
        foreach (var ray in rays)
            node.AddChild(ray);
        return now =>
        {
            var t = Math.Clamp((now - zone.From) / (zone.StrikeAt - zone.From), 0, 1);
            for (var i = 0; i < rays.Count; i++)
            {
                rays[i].Visible = t < 1;
                var angle = Mathf.Tau * i / rays.Count + t * t * 7;
                var foot = at + new Vector3(MathF.Cos(angle), 0, MathF.Sin(angle)) * (zone.Radius * (1 - t * t));
                rays[i].LookAtFromPosition(foot, foot + Vector3.Down, Vector3.Right);
                rays[i].SetInstanceShaderParameter("thickness", Mathf.Lerp(0.35f, 1.4f, t));
            }
        };
    }

    /// <summary>The healing guns' beams (GameWorld.UpdateHealingGun), drawn as every healer's.</summary>
    private void ShowMending(List<(int, Vector3, ActorView)> healing)
    {
        if (!World.Growing)
            return;
        foreach (var (player, hero) in World.Arena!.Heroes)
        {
            if (hero.Powers.Mending == 0 || World.HeroOf(player) is not { } healer || healer.Weapons.Find(w => w.IsHealer) is not { } gun
                || !_views.TryGetValue(healer.Id, out var from) || !_views.TryGetValue(hero.Powers.Mending, out var patient))
                continue;
            healing.Add((healer.Id, from.Muzzle(gun.Mounting, gun.Spec, 0) ?? from.Centre, patient));
        }
    }

    /// <summary>
    /// The rockets of a carpet: the hero's guns tip up and send them off one after another in a high arc (user 2026-12-29), and they
    /// come down three abreast for each part of the strip in the half second before it is struck.
    /// </summary>
    private Action<float> Rockets(ArenaZone zone, Node3D node)
    {
        const float Falls = 0.55f, High = 70, Raise = 0.3f, Speed = 75, Climbs = 0.8f, Steep = 0.95f;
        var glow = new Color(1f, 0.6f, 0.25f);
        var rockets = new List<(MeshInstance3D Light, Vector3 At, float Lands)>();
        var across = new NVector2(-zone.Way.Y, zone.Way.X);
        for (var step = 0; step < ArenaPower.CarpetSteps; step++)
        {
            for (var row = -1; row <= 1; row++)
            {
                var place = zone.At + zone.Way * (((step + 0.5f) / ArenaPower.CarpetSteps - 0.5f) * zone.Length) + across * (row * zone.Radius * 0.62f);
                var light = FxShaders.NewStreak(glow, 4, 0.9f, 7);
                light.Visible = false;
                node.AddChild(light);
                rockets.Add((light, ActorView.World(place), zone.StrikeAt + step * ArenaPower.CarpetSpread / ArenaPower.CarpetSteps));
            }
        }
        // They come in over the shooter's head, not straight down.
        var slant = new Vector3(-zone.Way.X, 1.6f, -zone.Way.Y).Normalized();
        var rise = new Vector3(zone.Way.X * MathF.Cos(Steep), MathF.Sin(Steep), zone.Way.Y * MathF.Cos(Steep));
        // Those that leave: when each goes, and from where once it has. A second carpet begins to be fired only shortly before it.
        var begin = MathF.Max(zone.From, zone.StrikeAt - ArenaPower.CarpetDelay);
        var pause = (zone.StrikeAt - Falls - begin - Raise) / rockets.Count;
        var leaving = Enumerable.Range(0, rockets.Count).Select(i =>
        {
            var light = FxShaders.NewStreak(glow, 5, 1, 5);
            light.Visible = false;
            node.AddChild(light);
            return (Light: light, Goes: begin + Raise + i * pause);
        }).ToList();
        var from = new Vector3?[rockets.Count];
        return now =>
        {
            if (World.HeroOf(zone.Owner) is { } shooter && _views.TryGetValue(shooter.Id, out var view))
            {
                view.GunTilt = now >= begin && now < leaving[^1].Goes + 0.25f ? Steep : 0;
                var guns = shooter.Weapons;
                for (var i = 0; i < leaving.Count && guns.Count > 0; i++)
                {
                    if (from[i] is not null || now < leaving[i].Goes)
                        continue;
                    var gun = guns[i % guns.Count];
                    var muzzle = view.Muzzle(gun.Mounting, gun.Spec, i / guns.Count) ?? view.Centre + Vector3.Up * 2;
                    from[i] = muzzle;
                    view.Fire(gun.Mounting, gun.Spec);
                    _effects.LaunchSmoke(muzzle);
                    if (i % 2 == 0)
                        _audio.Play("SID_MLAUNCH1", muzzle);
                }
            }
            for (var i = 0; i < leaving.Count; i++)
            {
                var flown = now - leaving[i].Goes;
                leaving[i].Light.Visible = from[i] is not null && flown is >= 0 and < Climbs;
                if (from[i] is { } left && leaving[i].Light.Visible)
                {
                    var here = left + rise * (Speed * flown);
                    leaving[i].Light.LookAtFromPosition(here, here - rise, Vector3.Up);
                }
            }
            foreach (var (light, at, lands) in rockets)
            {
                var left = lands - now;
                light.Visible = left is > 0 and < Falls;
                if (light.Visible)
                    light.LookAtFromPosition(at + slant * (High * left / Falls), at - slant * 10, Vector3.Up);
            }
        };
    }

    // ---- what happens -------------------------------------------------------------------------------

    /// <summary>What a growing hero does, seen, heard and called out.</summary>
    private void ShowSkillEvent(WiredHud hud, GameEvent e, Vector3 at)
    {
        var view = _views.GetValueOrDefault(e.Actor);
        switch (e.Kind)
        {
            case GameEventKind.ArenaSkillUsed:
                ShowSkillUsed(e, at, view);
                break;
            case GameEventKind.ArenaSkillLanded:
                ShowSkillLanded(e, at, view);
                break;
            case GameEventKind.ArenaStunned:
                _effects.SparkShower((view?.Centre ?? at) + Vector3.Up * 2, Vector3.Up, 30, HudInk.Ice);
                view?.Shake();
                if (_driven?.Id == e.Actor)
                    RunRefused(Lang.T("Stunned"));
                break;
            case GameEventKind.ArenaChanging:
                _effects.LocatePulse(at, 14, HudInk.Gold);
                _audio.Play("SID_CONSTRUCTING", at);
                break;
            case GameEventKind.ArenaChanged:
                if (view is not null)
                {
                    _effects.LocatePulse(at, 20, HudInk.Gold);
                    _effects.SparkShower(view.Centre, Vector3.Up, 60, HudInk.Gold);
                }
                // On the proving ground whoever chose it knows.
                if (e.Player == Me && World.Arena!.Proving is null)
                {
                    hud.Call(Lang.T("You are now: {0}", HangarText.Name(e.Detail ?? "")), Lang.T(e.Other == ArenaLines.GreatFrom ? "Your great ability is ready to use" : "The last machine of its line"), HudInk.Gold, 3.2f);
                    _audio.PlayGui("gui/sounds/taskmach.wav");
                }
                break;
        }
    }

    private void ShowSkillUsed(GameEvent e, Vector3 at, ActorView? view)
    {
        if (view is null || World.Find<Machine>(e.Actor) is not { } machine || World.ArenaHeroOf(e.Player ?? Me) is not { Line: { } } hero)
            return;
        var centre = view.Centre;
        var from = ActorView.World(machine.Position);
        var (energy, shine) = (EnergyOf(machine.Owner), ShineOf(machine.Owner));
        switch (e.Detail)
        {
            case "grenade":
                _audio.Play("SID_MLAUNCH1", centre);
                break;
            case "plate":
            case "mantle":
                _audio.Play("SID_SUPERHEAL", centre);
                break;
            case "charge":
                _effects.KickUp(from, Vector2.One * machine.Radius);
                _audio.Play("SID_ARENA_CHARGE", centre);
                break;
            case "step":
                _effects.KickUp(from, Vector2.One * machine.Radius);
                _audio.Play("SID_ARENA_STEP", centre);
                break;
            case "leap":
                _effects.KickUp(from, Vector2.One * machine.Radius * 1.5f);
                _audio.Play("SID_ARENA_LEAP", centre);
                break;
            case "blade":
                var facing = World.HeadingOf(machine);
                view.Strike();
                _effects.Slash(from + Vector3.Up * MathF.Max(1.6f, (centre.Y - from.Y) * 0.9f), facing, machine.Radius + (hero.Has("blade2") ? hero.Gear.Wide(ArenaPower.BladeLonger) : hero.Skill(1).Reach), hero.Skill(1).Width, shine);
                _audio.Play("SID_ARENA_BLADE", centre);
                break;
            case "burn":
                _effects.KickUp(from, Vector2.One * machine.Radius * 1.3f);
                _audio.Play("SID_ARENA_STEP", centre);
                _audio.Play("SID_FLAMETHROWER", centre);
                break;
            case "overload":
                _effects.LocatePulse(from, 12, energy);
                _audio.Play("SID_ELECTRICCHARGE", centre);
                break;
            case "recoil":
                var heading = World.HeadingOf(machine);
                var ahead = new Vector3(MathF.Cos(heading), 0, MathF.Sin(heading));
                _effects.Explosion(centre + ahead * (machine.Radius + 3), 4.5f);
                _effects.KickUp(from + ahead * 6, new Vector2(5, 5));
                _audio.Play("SID_LARGEMLAUNCH", centre);
                if (_driven?.Id == machine.Id)
                    CameraRig.Shake(centre, 3, 0.35f);
                break;
            case "anchor":
                _effects.KickUp(from, Vector2.One * machine.Radius);
                _audio.Play("SID_MISSDOMECLOSE", centre);
                break;
            case "carpet":
                _audio.Play("SID_ELECTRICCHARGE", centre);
                break;
            case "turret":
                _effects.SparkShower(at + Vector3.Up * 2, Vector3.Up, 40, shine);
                _audio.Play("SID_CONSTRUCTING", at);
                break;
            case "wall":
                _effects.KickUp(at, Vector2.One * 5);
                _audio.Play("SID_ARENA_WALL", at);
                break;
            case "alarm":
                _audio.Play("SID_ARENA_ALARM", centre);
                break;
            case "jam":
                _effects.Bolt(centre, at + Vector3.Up * 2.5f, shine, 1.4f, 0.35f);
                _effects.PulseRing(at + Vector3.Up * 2.5f, (at - from).Normalized(), shine);
                _effects.SparkShower(at + Vector3.Up * 2.5f, null, 30, energy);
                _audio.Play("SID_PULSECANNON", centre);
                break;
            case "workshop":
                _audio.Play("SID_SUPERHEAL", centre);
                _effects.LocatePulse(from, hero.Skill(1).Width, MendGreen);
                break;
            case "ion":
                _audio.Play("SID_GEOLOCATE", at);
                break;
            case "smoke":
                _audio.Play("SID_FLY_BLAST_SMALL", centre);
                break;
            case "takeover":
                _effects.LocatePulse(at, hero.Skill(2).Width, energy);
                _audio.Play("SID_TREACHERY", at);
                break;
        }
    }

    private void ShowSkillLanded(GameEvent e, Vector3 at, ActorView? view)
    {
        var parts = (e.Detail ?? "").Split(':');
        var radius = parts.Length > 1 && float.TryParse(parts[1], System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out var wide) ? wide : 8;
        switch (parts[0])
        {
            case "grenade":
                _effects.Explosion(at + Vector3.Up, radius * 0.75f);
                _effects.SparkShower(at + Vector3.Up, Vector3.Up, 40);
                _audio.Play("SID_XPLODE", at);
                CameraRig.Shake(at, 1.5f, 0.35f);
                break;
            case "ion":
                _effects.AddChild(GroundBlast.SkillIon(_assets, e.Position, radius, ArenaPower.IonGrow, e.Player is { } caller ? ShineOf(caller) : HudInk.Ice));
                _audio.Play("SID_IONCANNON", at);
                CameraRig.Shake(at, 4, ArenaPower.IonGrow);
                break;
            case "carpet" when World.Arena?.Zones.Find(z => z.Id == e.Other) is { } zone:
                for (var row = -1; row <= 1; row++)
                    _effects.Explosion(ActorView.World(e.Position + new NVector2(-zone.Way.Y, zone.Way.X) * (row * zone.Radius * 0.62f)) + Vector3.Up, zone.Radius * 0.7f);
                _effects.Scorch(at, zone.Radius * 1.6f);
                _audio.Play("SID_XPLODE", at);
                CameraRig.Shake(at, 2.5f, 0.4f);
                break;
            case "leap":
                _effects.KickUp(at, new Vector2(8, 8));
                _effects.LocatePulse(at, 10, e.Player is { } leaper ? EnergyOf(leaper) : HudInk.Warning);
                _audio.Play("SID_PUCHIT", at);
                CameraRig.Shake(at, 4, 0.5f);
                break;
            case "wall":
                _effects.SparkShower(at + Vector3.Up * 2.5f, null, 12);
                break;
            case "wall down":
                for (var i = -1; i <= 1; i++)
                    _effects.KickUp(at + new Vector3(i * 3, 0, i * 2), Vector2.One * 4);
                _effects.Explosion(at + Vector3.Up * 2.5f, 5);
                _effects.SparkShower(at + Vector3.Up * 3, Vector3.Up, 60);
                _audio.Play("SID_XPLODE_CONSTR_SMALL", at);
                CameraRig.Shake(at, 3, 0.5f);
                break;
            case "armed":
                _effects.SparkShower(view?.Centre ?? at, Vector3.Up, 14, e.Player is { } readies ? ShineOf(readies) : HudInk.Ice);
                _audio.Play("SID_ARENA_ARMED", view?.Centre ?? at);
                break;
            case "turret":
                _effects.SparkShower(at + Vector3.Up * 3, Vector3.Up, 40, MendGreen);
                _effects.LocatePulse(at, 8, e.Player is { } builder ? EnergyOf(builder) : HudInk.Ice);
                _audio.Play("SID_SUPERHEAL", at);
                break;
            case "turret lost":
                _effects.KickUp(at, Vector2.One * 4);
                _effects.Explosion(at + Vector3.Up, 3);
                _audio.Play("SID_XPLODE_CONSTR_SMALL", at);
                break;
            case "mantle":
                _effects.SparkShower(view?.Centre ?? at, null, 50, e.Player is { } bearer ? ShineOf(bearer) : HudInk.Ice);
                break;
            case var boss when boss.StartsWith("boss"):
                ShowBossLanded(e, boss, at, radius, view);
                break;
            case "jam" when view is not null && e.Other is { } second && _views.TryGetValue(second, out var next):
                _effects.Bolt(view.Centre, next.Centre, e.Player is { } jammer ? ShineOf(jammer) : JamColour, 1.2f, 0.35f);
                break;
        }
    }
}
