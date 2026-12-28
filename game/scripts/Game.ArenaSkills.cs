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
    }

    private sealed class ZoneLook
    {
        public required Node3D Node { get; init; }
        public Action<float>? Follow { get; init; }
        public List<GpuParticles3D> Particles { get; } = [];
    }

    private readonly Dictionary<int, HeroLights> _heroLights = [];
    private readonly Dictionary<int, ZoneLook> _zoneLooks = [];

    // ---- the keys -----------------------------------------------------------------------------------

    private static KeyMap.Act SkillKey(int slot) => slot switch { 0 => KeyMap.Act.Ability1, 1 => KeyMap.Act.Ability2, _ => KeyMap.Act.Special };

    /// <summary>The keys only a growing hero has. True if the event was one of them.</summary>
    private bool GrowthInput(InputEvent @event)
    {
        for (var slot = 0; slot < 3; slot++)
        {
            if (!KeyMap.Is(@event, SkillKey(slot)))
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
        if (hero.Skill(slot).Aim == ArenaAim.Self)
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
        lights.Mantle?.Follow(powers.MantleUntil > now && powers.MantleLeft > 0 ? 0.55f + 0.45f * Math.Clamp(powers.MantleLeft / MathF.Max(1, powers.MantleWhole), 0, 1) : 0, struck, seen);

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
            _audio.Play("SID_IONCANNON", view.Centre);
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
                const int Fires = 7;
                return Burning(Enumerable.Range(0, Fires).Select(i =>
                {
                    var fire = Effects.DamageFire(zone.Radius * 1.5f, 3.2f);
                    fire.Position = ActorView.World(zone.At + zone.Way * ((i + 0.5f) / Fires - 0.5f) * zone.Length) + Vector3.Up * 0.3f;
                    return fire;
                }));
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
                // A thin light from the sky says where it will strike, and grows as it comes.
                var pointer = FxShaders.NewStreak(ShineOf(zone.Owner), 3, 0.8f, 160, head: 0, flicker: 0.3f);
                node.AddChild(pointer);
                pointer.LookAtFromPosition(at, at + Vector3.Down, Vector3.Right);
                return new ZoneLook
                {
                    Node = node,
                    Follow = now => pointer.SetInstanceShaderParameter("thickness", Mathf.Lerp(0.5f, 2.6f, Math.Clamp((now - zone.From) / (zone.StrikeAt - zone.From), 0, 1))),
                };
            case "wall":
                var wall = Effects.NewWall(zone, ShineOf(zone.Owner));
                node.AddChild(wall);
                return new ZoneLook
                {
                    Node = node,
                    Follow = now =>
                    {
                        // Up out of the ground, and gone as fast.
                        var up = Math.Clamp(MathF.Min((now - zone.From) / 0.25f, (zone.Until - now) / 0.3f), 0.02f, 1);
                        wall.Scale = new Vector3(1, up, 1);
                    },
                };
            case "alarm":
                return new ZoneLook { Node = node, Follow = Alarm(zone) };
            default:
                return BossLookOf(zone, node, at) ?? new ZoneLook { Node = node };
        }
    }

    /// <summary>A ring runs out from an alert every other second, and each tower and turret in it throws sparks.</summary>
    private Action<float> Alarm(ArenaZone zone)
    {
        var next = zone.From;
        return now =>
        {
            if (now < next)
                return;
            next = now + 2;
            _effects.LocatePulse(ActorView.World(zone.At), zone.Radius, EnergyOf(zone.Owner), 0.3f);
            foreach (var building in World.Constructions.Where(c => c.Weapons.Count > 0 && !World.AreEnemies(c.Race, World.Players.RaceOf(zone.Owner)) && NVector2.Distance(c.Position, zone.At) < zone.Radius))
            {
                if (_views.TryGetValue(building.Id, out var tower))
                    _effects.SparkShower(tower.Centre + Vector3.Up * tower.Bounds.Size.Y * 0.4f, Vector3.Up, 14, ShineOf(zone.Owner));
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

    /// <summary>The rockets of a carpet: three abreast for each part of the strip, coming down in the half second before it is struck.</summary>
    private static Action<float> Rockets(ArenaZone zone, Node3D node)
    {
        const float Falls = 0.55f, High = 70;
        var rockets = new List<(MeshInstance3D Light, Vector3 At, float Lands)>();
        var across = new NVector2(-zone.Way.Y, zone.Way.X);
        for (var step = 0; step < ArenaPower.CarpetSteps; step++)
        {
            for (var row = -1; row <= 1; row++)
            {
                var place = zone.At + zone.Way * (((step + 0.5f) / ArenaPower.CarpetSteps - 0.5f) * zone.Length) + across * (row * zone.Radius * 0.62f);
                var light = FxShaders.NewStreak(new Color(1f, 0.6f, 0.25f), 4, 0.9f, 7);
                light.Visible = false;
                node.AddChild(light);
                rockets.Add((light, ActorView.World(place), zone.StrikeAt + step * ArenaPower.CarpetSpread / ArenaPower.CarpetSteps));
            }
        }
        // They come in over the shooter's head, not straight down.
        var slant = new Vector3(-zone.Way.X, 1.6f, -zone.Way.Y).Normalized();
        return now =>
        {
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
            case "step":
                _effects.KickUp(from, Vector2.One * machine.Radius);
                _audio.Play("SID_APC_FLY_SMALL", centre);
                break;
            case "leap":
                _effects.KickUp(from, Vector2.One * machine.Radius * 1.5f);
                _audio.Play("SID_FLY_BLAST", centre);
                break;
            case "blade":
                var facing = World.HeadingOf(machine);
                _effects.Slash(centre, facing, machine.Radius + (hero.Has("blade2") ? ArenaPower.BladeLonger : hero.Skill(1).Reach), hero.Skill(1).Width, shine);
                _audio.Play("SID_PUNCH", centre);
                break;
            case "burn":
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
                _audio.Play("SID_MLAUNCH8", centre);
                break;
            case "turret":
                _effects.SparkShower(at + Vector3.Up * 2, Vector3.Up, 40, shine);
                _audio.Play("SID_CONSTRUCTING", at);
                break;
            case "wall":
                _audio.Play("SID_SUPERHEAL", centre);
                break;
            case "alarm":
                _audio.Play("SID_GEOLOCATE", centre);
                break;
            case "jam":
                _effects.Bolt(centre, at + Vector3.Up * 2.5f, shine, 1.4f, 0.35f);
                _effects.PulseRing(at + Vector3.Up * 2.5f, (at - from).Normalized());
                _audio.Play("SID_PULSECANNON", centre);
                break;
            case "workshop":
                _audio.Play("SID_SUPERHEAL", centre);
                _effects.LocatePulse(from, hero.Skill(1).Width, energy);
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
                _effects.SkyStrike(at, radius, e.Player is { } caller ? ShineOf(caller) : HudInk.Ice);
                _audio.Play("SID_IONCANNON", at);
                _audio.Play("SID_XPLODE_CONSTR_SMALL", at);
                CameraRig.Shake(at, 5, 0.8f);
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
                _effects.SparkShower(at + Vector3.Up * 2.5f, null, 8, World.Arena?.Zones.Find(z => z.Kind == "wall" && NVector2.Distance(z.At, e.Position) <= z.Radius + 1) is { } held ? ShineOf(held.Owner) : HudInk.Ice);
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
