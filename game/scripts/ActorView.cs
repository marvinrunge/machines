using Godot;
using Machines.Import.Model;
using Machines.Sim.Presentation;
using Machines.Sim.Survival;
using Machines.Sim.World;

namespace Machines.Game;

/// <summary>Shows one simulation actor: its model, and a wireframe box when selected or pointed at, which shows a selected one's health by its colour.</summary>
public partial class ActorView : Node3D
{
    private MeshInstance3D _marker = null!;
    private StandardMaterial3D _markerMaterial = null!;
    private bool _selected, _highlighted;
    private float _healthShare = 1;
    private GpuParticles3D? _dust;
    private Light3D? _lamp;
    private float _lampEnergy;
    private Vector3 _target;
    private float _targetYaw;

    // Between two ticks of the sim the view goes evenly from where the tick before left the actor to where the last one
    // has it (play test 2026-12-12, A1-37: the weapon and legs trembled in first person, the whole model in third). Until
    // then it chased the last tick's place with a spring, which starts fast after each tick and slows towards the next:
    // at 20 ticks a second the drawn speed swung by about a third either way twenty times a second, and the walk, the sway
    // and the camera, all measured from how the view moved, swung with it. The view is one tick behind the sim, as before.
    /// <summary>The sim's tick the views are being synced to, and how far into the next the frame is, seconds: set by the game before it syncs.</summary>
    public static int StepTick { get; set; } = -1;
    public static float StepCarry { get; set; }
    private Vector3 _from;
    private float _fromYaw, _stepSince = float.MaxValue;
    private int _stepTick = int.MinValue;
    private bool _stepFresh;

    // MACHINES_STEP_SPRING=1 chases with the old spring instead, to compare by eye; MACHINES_STEP_LOG=1 prints, every two
    // seconds for each view that moved, the slowest and fastest speed it was drawn at in a frame against the mean.
    private static readonly bool StepSpring = System.Environment.GetEnvironmentVariable("MACHINES_STEP_SPRING") == "1";
    private static readonly bool StepLog = System.Environment.GetEnvironmentVariable("MACHINES_STEP_LOG") == "1";
    private float _logSlow = float.MaxValue, _logFast, _logWay, _logTime;
    private int _logFrames;

    private void LogStep(float delta)
    {
        if (!StepLog || !_placed || delta <= 0)
            return;
        var speed = new Vector2(Position.X - _lastPosition.X, Position.Z - _lastPosition.Z).Length() / delta;
        (_logSlow, _logFast, _logWay, _logTime, _logFrames) = (Mathf.Min(_logSlow, speed), Mathf.Max(_logFast, speed), _logWay + speed * delta, _logTime + delta, _logFrames + 1);
        if (_logTime < 2)
            return;
        var mean = _logWay / _logTime;
        if (mean > 1)
            GD.Print($"step: actor {ActorId} mean {mean:0.00} m/s, slowest {_logSlow:0.00}, fastest {_logFast:0.00} (swing {(_logFast - _logSlow) / mean * 50:0} % either way) over {_logFrames} frames{(StepSpring ? ", spring" : "")}");
        (_logSlow, _logFast, _logWay, _logTime, _logFrames) = (float.MaxValue, 0, 0, 0, 0);
    }

    /// <summary>How far a view may be from where a tick has its actor and still walk there; farther off it is set down (a teleport, a pod's drop).</summary>
    private const float StepReach = 12;

    /// <summary>How far between its two ticks the view is drawn, 0 to 1.</summary>
    private float StepShare => Mathf.Clamp(_stepSince / (float)Machines.Sim.World.GameWorld.Dt, 0, 1);
    private bool _placed;

    public int ActorId { get; private set; }

    /// <summary>The model it shows, by its id (AGGRESSOR_1_GRUNT_R_BOLTER ...), for the hitch log.</summary>
    public string ModelId { get; private set; } = "";

    /// <summary>
    /// On a ship deck (the story's), whether a machine's lamp may shine, by its actor's id: the rows of switched-off machines
    /// stay dark however dark it is, and a hero's Lamp key switches its own (the sim's, GameWorld.StoryLampOn). Null in
    /// every other match, where the lamps follow the dark alone.
    /// </summary>
    public static Func<int, bool>? LampAllowed { get; set; }

    /// <summary>
    /// On the story's deck, whether a machine's lamp is damaged, by its actor's id (the trio's: the Locator's and the Grunts'
    /// lamps came through the update badly): it shines dimmer and flickers now and then (<see cref="LampFlicker"/>). The
    /// view's alone, so the sim, its sight and every client stay as they are. Null in every other match.
    /// </summary>
    public static Func<int, bool>? LampDamaged { get; set; }

    /// <summary>How bright a damaged lamp shines at most, as a share of a sound one.</summary>
    public const float DamagedLampShare = 0.4f;

    private LampFlicker? _flicker;

    /// <summary>
    /// On a ship deck, whether a machine carries a searchlight (the Thresher, GameWorld.StorySight): its lamp is a long,
    /// narrow, shadowed beam carried level ahead, the cone the sim sees by. Act 1's view sets it for its crater's guards.
    /// Null in every other match.
    /// </summary>
    public static Func<int, bool>? Searchlight { get; set; }

    /// <summary>
    /// A lamp that shines by day as well, and how strongly (a share of the night's): act 1's guards' searchlights in the
    /// crater's smoke. 0 (or null for every machine) shows a lamp by the dark alone.
    /// </summary>
    public static Func<int, float>? DayLamp { get; set; }

    /// <summary>
    /// A machine kept out of the picture while a story's cutscene plays (act 1: the trio during its films, the landing and
    /// the crater's rim; the prologue: the trio aboard pod 3 from its drop on). Null in every other match.
    /// </summary>
    public static Func<int, bool>? FilmedAway { get; set; }

    // Whether this view's lamp was made a searchlight.
    private bool _searchlight;

    /// <summary>The race the view was built for; a view is rebuilt when its actor changes sides.</summary>
    public Race Race { get; private set; }

    /// <summary>The race whose colours it wears (<see cref="Actor.ShownRace"/>).</summary>
    public Race Shown { get; private set; }

    /// <summary>
    /// The player the actor last belonged to as the view saw it (<see cref="Actor.Owner"/>): what is told of an actor gone from
    /// the world, as a tower pulled down, goes to its owner alone.
    /// </summary>
    public PlayerId OwnedBy { get; private set; }

    public float Size { get; private set; } = 3;

    /// <summary>A building rather than a machine; it explodes with the construction sounds.</summary>
    public bool IsBuilding { get; private set; }

    private GameAudio.EngineSound? _engine;
    private Vector3 _lastTarget;

    // Animated parts
    private RigView? _rigView;

    /// <summary>The model with its moving parts; null for one without.</summary>
    public RigView? Parts => _rigView;
    // The speed the walk is clocked by and the walk's top rate (see Gait).
    private float _maxSpeed;
    private float _fastestWalk = RigView.FastestWalk;
    private float _aim;
    private Vector3 _lastPosition;
    private float _lastYaw;

    // Ground contact (MachPhysLocomotionMethodImpl): wheeled, tracked and legged machines stand on the ground
    // at their front and back ends and lean with it; hovering and gliding ones keep level.
    private bool _followsGround;
    private float _fore = 1, _aft = -1;
    private float _yaw;

    /// <summary>The direction the view faces, about the vertical (Godot's sense); leaning on slopes leaves it.</summary>
    public float Yaw => _yaw;

    // The model's box in its own space, for an eye when the export names no faceplate.
    private Aabb _bounds = new(new Vector3(-1, 0, -1), new Vector3(2, 2, 2));

    /// <summary>
    /// Where first person looks out from: the centre front of the faceplate, as the original attached its camera,
    /// or high at the front of the model without one.
    /// </summary>
    /// <summary>
    /// Where a weapon's round leaves it (MachPhysWeapon::launchTransform): its mounting part (r_gun, l_gun or
    /// gun, MachPhysCanAttack) moved out by the weapon's LAUNCH_OFFSET for that barrel; null without a rig. Every copy of a
    /// Wired hero's battery fires from it: the battery is the one gun on its mount.
    /// </summary>
    public Vector3? Muzzle(Machines.Sim.Combat.Mounting mounting, Machines.Import.Model.WeaponSpec weapon, int barrel)
    {
        if (_rigView?.PartTransform(MountPart(mounting)) is not { } at)
            return null;
        var offsets = weapon.Presentation.Where(l => l.Keyword == "LAUNCH_OFFSET" && l.Args.Count >= 3)
            .Select(l => l.Args.Select(a => float.Parse(a, System.Globalization.CultureInfo.InvariantCulture)).ToArray())
            .ToList();
        // Original axes, z up.
        var offset = offsets.Count > 0 ? offsets[barrel % offsets.Count] : [0f, 0f, 0f];
        return at * new Vector3(offset[0], offset[2], offset[1]);
    }

    /// <summary>The way a weapon's barrel points, the x axis of its mounting part; null without a rig.</summary>
    public Vector3? BarrelAxis(Machines.Sim.Combat.Mounting mounting) =>
        _rigView?.PartTransform(MountPart(mounting)) is { } at ? at.Basis.X.Normalized() : null;

    private static string MountPart(Machines.Sim.Combat.Mounting mounting) => mounting switch
    {
        Machines.Sim.Combat.Mounting.Right => "r_gun",
        Machines.Sim.Combat.Mounting.Left => "l_gun",
        _ when HeroDonors.AutoPart(mounting) is { } auto => auto,
        _ => "gun",
    };

    /// <summary>The weapon at <paramref name="mounting"/> fires one round and moves with it (see <see cref="RigView.Fire(Machines.Sim.Combat.Mounting, Machines.Import.Model.WeaponSpec)"/>).</summary>
    public void Fire(Machines.Sim.Combat.Mounting mounting, Machines.Import.Model.WeaponSpec weapon) => _rigView?.Fire(mounting, weapon);

    /// <summary>A building's interior (see <see cref="RigView.ShowInterior"/>).</summary>
    public bool HasInterior => _rigView?.HasInterior ?? false;

    /// <summary>
    /// Shows the interior while first person looks out from <paramref name="eye"/> inside it, or drives
    /// <paramref name="inside"/> the building; null hides it. True when it shows.
    /// </summary>
    public bool ShowInteriorFrom(Vector3? eye, bool inside)
    {
        var shown = _rigView is not null && (inside || eye is { } point && _rigView.InInterior(point));
        if (_rigView is not null)
            _rigView.ShowInterior = shown;
        return shown;
    }

    /// <summary>Its interior is lit from its own lamps (see <see cref="RigView.LitByLamps"/>), and shut: the planet's light stays out.</summary>
    public bool LitByLamps => _rigView is { LitByLamps: true, OpenEntrance: false };

    /// <summary>Whether a point lies in the building's interior (see <see cref="RigView.InInterior"/>).</summary>
    public bool Encloses(Vector3 point) => _rigView?.InInterior(point) ?? false;

    /// <summary>A machine in a building shows to an eye looking round the same interior, and to no one else.</summary>
    public bool SeenInside { get; set; }

    /// <summary>The height of the floor a machine in a building stands on, in place of the ground; null out on the ground.</summary>
    public float? Floor { get; set; }

    /// <summary>The model's bounds in the view's own space.</summary>
    public Aabb Bounds => _bounds;

    /// <summary>
    /// Where the upper body (or a tower's head) should turn, radians anticlockwise from the hull in the original's
    /// axes; <see cref="Sync"/> sets it to the target, first person to where the driver looks.
    /// </summary>
    public float UpperBodyAngle
    {
        set => _aim = value;
    }

    /// <summary>
    /// Whether the upper body points along <see cref="GunBearing"/> at once, without turning at its own rate: a sighted
    /// driver's, so that its barrels and the gun sight always agree.
    /// </summary>
    public bool UpperBodySnaps { get; set; }

    /// <summary>Where a snapping upper body points, radians anticlockwise in the original's axes (in the world, not from the hull).</summary>
    public float GunBearing { get; set; }

    /// <summary>Where the upper body turns whatever the machine attacks, as <see cref="UpperBodyAngle"/> (a film's direction); null leaves it to the target.</summary>
    public float? Steered { get; set; }

    /// <summary>Where the weapons point while a steady beam leaves them, as <see cref="GunBearing"/>; null when none does.</summary>
    public float? BeamBearing
    {
        get => _beamBearing;
        set
        {
            // Without an upper body the weapons were angled on their mounts; whoever drives angles them anew each frame.
            if (value is null && _beamBearing is not null && _rigView is { Rig.UpperBody: <= 0 })
                GunSwing = 0;
            _beamBearing = value;
        }
    }

    private float? _beamBearing;

    /// <summary>Where the upper body has turned to so far (it turns at its own rate), radians as <see cref="UpperBodyAngle"/>.</summary>
    public float UpperBodyNow => _rigView?.UpperBody ?? 0;

    /// <summary>
    /// How far a sighted hero without an upper body has its weapons angled on their mounts, radians as
    /// <see cref="UpperBodyAngle"/> (see <see cref="RigView.GunSwing"/>); 0 for any other machine.
    /// </summary>
    public float GunSwing
    {
        get => _rigView?.GunSwing ?? 0;
        set
        {
            if (_rigView is not null)
                _rigView.GunSwing = value;
        }
    }

    /// <summary>Turns a Wired hero's automatic guns to where the simulation has them (see <see cref="RigView.TurnTurret"/>).</summary>
    public void TurnAutoGuns(IReadOnlyList<Machines.Sim.Combat.AutoGun> guns)
    {
        foreach (var gun in guns)
            _rigView?.TurnTurret(gun.Mounting, BeamBearing is null ? gun.Bearing : 0); // The body faces along the beam.
    }

    /// <summary>The middle of the model, where rounds fired at it fly to (high up for a flyer).</summary>
    public Vector3 Centre => GlobalTransform * _bounds.GetCenter();

    /// <summary>How high the top of the model stands, as it is shown.</summary>
    public float Top => (GlobalTransform * new Vector3(_bounds.GetCenter().X, _bounds.End.Y, _bounds.GetCenter().Z)).Y;

    /// <summary>The top of its faceplate and the plate's width, if it has one.</summary>
    public (Vector3 Top, float Width)? FaceplateTop => _rigView?.FaceplateTop;

    public Vector3 Eye => _rigView?.Eye
        ?? GlobalTransform * new Vector3(_bounds.End.X, _bounds.Position.Y + _bounds.Size.Y * 0.8f, _bounds.GetCenter().Z);

    /// <summary>
    /// Puts the headlight at the machine's eyes, looking where its faceplate looks (the hull's heading turned by the
    /// upper body, as first person looks), tipped down to the ground ahead.
    /// </summary>
    private void Beam(SpotLight3D beam)
    {
        var heading = _yaw - UpperBodyNow;
        var ahead = new Vector3(Mathf.Cos(heading), 0, -Mathf.Sin(heading));
        var eye = _rigView?.Eye ?? GlobalTransform * new Vector3(Mathf.Max(0.5f, _fore), 1.6f, 0);
        // Tipped down so the light lands about ten metres ahead, however high the eyes stand; a searchlight's much further.
        var tilt = _searchlight
            ? Mathf.Clamp(Mathf.Atan2(eye.Y - GlobalPosition.Y, SearchlightReach), 0.03f, 0.3f)
            : Mathf.Clamp(Mathf.Atan2(eye.Y - GlobalPosition.Y, BeamReach), 0.1f, 0.6f);
        var along = (ahead * Mathf.Cos(tilt) + Vector3.Down * Mathf.Sin(tilt)).Normalized();
        beam.GlobalTransform = new Transform3D(Basis.LookingAt(along, Vector3.Up), eye + ahead * 0.15f);
    }

    /// <summary>How far ahead the middle of the headlight's cone meets the ground, metres.</summary>
    private const float BeamReach = 10;

    /// <summary>A searchlight's: where the middle of its cone meets the ground, and how far it lights (the sim's beam is 40 m, StorySight.BeamLength).</summary>
    private const float SearchlightReach = 28, SearchlightRange = 46;

    /// <summary>A headlamp's light, a little warm, and how much of it the haze shows; a searchlight's, cold white and thicker.</summary>
    private static readonly Color HeadlampColour = new(1, 0.95f, 0.82f), SearchlightColour = new(0.85f, 0.92f, 1f);
    private const float HeadlampFog = 0.25f, SearchlightFog = 0.8f;

    /// <summary>Makes the lamp the searchlight the sim sees by: narrower (the sim's 25° either way), longer, brighter, and stopped by the deck's walls.</summary>
    private void MakeSearchlight(SpotLight3D beam)
    {
        _searchlight = true;
        beam.SpotRange = SearchlightRange;
        beam.SpotAngle = 25;
        beam.SpotAngleAttenuation = 0.8f;
        beam.SpotAttenuation = 0.3f;
        beam.ShadowEnabled = true;
        beam.LightColor = SearchlightColour;
        beam.LightVolumetricFogEnergy = SearchlightFog;
        _lampEnergy = 30;
    }

    /// <summary>Tips its weapons up (see <see cref="RigView.GunTilt"/>).</summary>
    public float GunTilt
    {
        set
        {
            if (_rigView is not null)
                _rigView.GunTilt = value;
        }
    }

    /// <summary>A stroke with a blade (see <see cref="RigView.Strike"/>).</summary>
    public void Strike() => _rigView?.Strike();

    /// <summary>How far a leap is, 0 to 1, for the legs; null on the ground.</summary>
    public float? Leap
    {
        set
        {
            if (_rigView is not null)
                _rigView.Leap = value;
        }
    }

    /// <summary>The Gorilla's punch: one of its two plans, picked at random as the original did (MachPhysPunchWeapon).</summary>
    public void Punch() => Play(Random.Shared.Next(2) == 0 ? "punchA" : "punchB");

    /// <summary>Plays one of the machine's exported animations once; false without a rig or that animation.</summary>
    public bool Play(string animation, float pace = 1) => _rigView?.Play(animation, pace) ?? false;

    /// <summary>Where a part of the machine stands now, by its name in the model; the machine itself where it has no such part.</summary>
    public Transform3D PartTransform(string part) => _rigView?.PartTransform(part) ?? GlobalTransform;

    /// <summary>A silo's dome stands open or shut (see <see cref="RigView.Dome"/>); true when it started to move, as only a silo's can.</summary>
    public bool Dome(bool open) => _rigView?.Dome(open) ?? false;

    /// <summary>A building's doors open for machines coming in or out.</summary>
    public bool DoorsOpen
    {
        get;
        set
        {
            field = value;
            if (_rigView is not null)
                _rigView.DoorsOpen = value;
        }
    }

    private GameAudio.LoopSound? _hum, _burning;

    /// <summary>What it plays over and over where it stands: a building's hum or work, a locator's scan.</summary>
    public string? Hum
    {
        set => _hum?.Play(value);
    }

    /// <summary>A burning machine crackles for so many seconds (MachPhysMachineBurning).</summary>
    public void Crackle(float seconds) => _burning?.PlayFor("SID_BURNING", seconds);

    // A constructor at work (MachPhysConstructor::startConstructing): per jet a torch beam reaching for the
    // building's centre, sparks, and a flickering light.
    // Jet is the part's name in the model, or null for a jet in place of one (see JetAt); Left says whose flicker it keeps.
    private readonly List<(string? Jet, bool Left, Node3D Torch, Node3D Sparks, OmniLight3D Light, MeshInstance3D? Patch)> _jets = [];

    // The models whose constructors were found without jets, told of once each.
    private static readonly HashSet<string> JetlessModels = [];

    /// <summary>How far a patch of light lies above the ground, "plus the z-buffer resolution" (MachPhysWeapon::lighting).</summary>
    public const float GroundLightHeight = 0.066f;
    // In the remake's effects the torch is a flowing beam of light and the sparks fly as particles.
    private bool _remadeJets;
    private Vector3? _constructAt;
    private double _constructTime;

    /// <summary>
    /// A constructor builds or repairs at <paramref name="target"/> (the building's centre), or stops (null):
    /// its arms play the building cycle and its jets reach out with the original's torch beam and sparks.
    /// </summary>
    public void Construct(Vector3? target, Mesh? torch, Mesh? sparks, Mesh? groundLight)
    {
        if (_rigView is null)
            return;
        _rigView.Constructing = target is not null;
        _constructAt = target;
        // MachLogConstructor::constructing: the torches' sound takes the engine's place.
        Hum = target is null ? null : "SID_CONSTRUCTING";
        if (target is null)
        {
            foreach (var jet in _jets)
            {
                jet.Torch.QueueFree();
                jet.Sparks.QueueFree();
                jet.Light.QueueFree();
                jet.Patch?.QueueFree();
            }
            _jets.Clear();
            return;
        }
        if (_jets.Count > 0)
            return;
        _remadeJets = GraphicsSettings.Effects;
        foreach (var (jet, left) in Jets())
        {
            if (_remadeJets)
            {
                // Green, as the original's torch glows (its emissive 0, 1, 0).
                var flowing = FxShaders.NewStreak(new Color(0.1f, 1f, 0.15f), 1.5f, 0.45f, 5, head: 0, taper: 0.5f, flicker: 0.3f, white: 0.1f);
                flowing.SetInstanceShaderParameter("flow", 25f);
                var shower = TorchSparks();
                var glare = new OmniLight3D { LightColor = new Color(0.5f, 1, 0.5f), LightEnergy = 3, OmniRange = 10 };
                AddChild(flowing);
                AddChild(shower);
                AddChild(glare);
                _jets.Add((jet, left, flowing, shower, glare, null));
                continue;
            }
            var beam = new MeshInstance3D { Mesh = torch ?? new BoxMesh { Size = new Vector3(5, 0.15f, 0.15f) }, CastShadow = GeometryInstance3D.ShadowCastingSetting.Off };
            var spray = new MeshInstance3D { Mesh = sparks ?? new SphereMesh { Radius = 0.3f, Height = 0.6f }, CastShadow = GeometryInstance3D.ShadowCastingSetting.Off };
            // The original's light: blue-white, a few metres.
            var light = new OmniLight3D { LightColor = new Color(0.6f, 0.8f, 1), LightEnergy = 3, OmniRange = 10 };
            AddChild(beam);
            AddChild(spray);
            AddChild(light);
            // Its patch on the ground, kept under the jet and level (MachPhysConstructor's light shadows).
            var patch = groundLight is null ? null : new MeshInstance3D { Mesh = groundLight, TopLevel = true, CastShadow = GeometryInstance3D.ShadowCastingSetting.Off };
            if (patch is not null)
                AddChild(patch);
            _jets.Add((jet, left, beam, spray, light, patch));
        }
    }

    /// <summary>
    /// The jets a constructor's torches burn from: the model's l_jet and r_jet (MachPhysConstructor), else parts named as
    /// jets in some other way, else two in place of them at its flanks (see <see cref="JetAt"/>), so that every
    /// constructor at work is seen to build. A Behemoth was seen building with none (review of 0.7.6); a model without
    /// its jets is named in the log once.
    /// </summary>
    private List<(string? Jet, bool Left)> Jets()
    {
        var named = new List<(string? Jet, bool Left)>();
        foreach (var jet in new[] { "l_jet", "r_jet" })
            if (_rigView!.Find(jet) >= 0)
                named.Add((jet, jet == "l_jet"));
        if (named.Count > 0)
            return named;
        var parts = _rigView!.Rig.Nodes.Select(n => n.Name).ToArray();
        foreach (var name in parts.Where(n => n.Contains("jet", StringComparison.OrdinalIgnoreCase)).Take(2))
            named.Add((name, named.Count == 0));
        if (JetlessModels.Add(ModelId))
            GD.Print($"constructor {ModelId}: no l_jet or r_jet, the torches burn from "
                + (named.Count > 0 ? string.Join(" and ", named.Select(j => j.Jet)) : "its flanks")
                + $"; building cycle {(_rigView.Rig.Animations.ContainsKey("construct") ? "yes" : "none")}; parts: {string.Join(", ", parts)}");
        return named.Count > 0 ? named : [(null, true), (null, false)];
    }

    /// <summary>
    /// Where a jet stands now: its part, or for one in place of a part, high on the model's flank towards
    /// <paramref name="target"/>, a little to the left or right of the line to it.
    /// </summary>
    private Vector3? JetAt(string? jet, bool left, Vector3 target)
    {
        if (jet is not null)
            return _rigView?.PartTransform(jet)?.Origin;
        var centre = GlobalTransform * _bounds.GetCenter();
        var toward = new Vector3(target.X - centre.X, 0, target.Z - centre.Z);
        var along = toward.LengthSquared() > 0.01f ? toward.Normalized() : GlobalBasis.X.Normalized();
        var across = along.Cross(Vector3.Up);
        // The box's half width and length as shown; the jets sit within them, so on the model's skin or just inside.
        var half = Mathf.Min((GlobalBasis * new Vector3(_bounds.Size.X / 2, 0, 0)).Length(), (GlobalBasis * new Vector3(0, 0, _bounds.Size.Z / 2)).Length());
        var high = (GlobalTransform * new Vector3(0, _bounds.Position.Y + _bounds.Size.Y * 0.7f, 0)).Y;
        var at = centre + along * (half * 0.8f) + across * (left ? -half * 0.4f : half * 0.4f);
        return new Vector3(at.X, high, at.Z);
    }

    private void UpdateJets(double delta)
    {
        if (_constructAt is not { } target || _rigView is null)
            return;
        _constructTime += delta;
        // The lights' flicker over 1.1 s, the left jet's (on, off at 0.3 s, on at 0.5 s ...) and the right's.
        var t = _constructTime % 1.1;
        var leftLit = t < 0.3 || t is >= 0.5 and < 0.6 || t is >= 0.8 and < 0.9;
        var rightLit = t < 0.1 || t is >= 0.2 and < 0.5 || t is >= 0.8 and < 0.9;
        foreach (var (jet, left, torch, sparks, light, patch) in _jets)
        {
            if (JetAt(jet, left, target) is not { } from)
                continue;
            // Level, as the original flattened the beam's direction, and stretched to reach: the torch is 5 m long.
            var reach = new Vector3(target.X - from.X, 0, target.Z - from.Z);
            var length = reach.Length();
            if (length > 0.1f)
            {
                var along = reach / length;
                if (_remadeJets)
                {
                    // The beam runs back along its +z from its origin: from the jet towards the building.
                    torch.GlobalTransform = new Transform3D(Basis.LookingAt(-along, Vector3.Up), from);
                    ((GeometryInstance3D)torch).SetInstanceShaderParameter("reach", length);
                }
                else
                {
                    torch.GlobalTransform = new Transform3D(new Basis(along * (length / 5), Vector3.Up, along.Cross(Vector3.Up)), from);
                    if (torch is MeshInstance3D { Mesh: { } beam })
                        TextureMotion.Show(beam, (float)_constructTime);
                }
            }
            if (_remadeJets)
                sparks.GlobalPosition = from;
            else
            {
                sparks.GlobalTransform = new Transform3D(new Basis(Vector3.Up, (float)GD.RandRange(0, Mathf.Tau)), from);
                sparks.Visible = GD.Randf() < 0.8f;
            }
            var lit = _remadeJets || left ? leftLit : rightLit;
            light.GlobalPosition = from;
            light.Visible = lit;
            if (patch is not null && HeightField.Current is { } ground)
            {
                patch.GlobalPosition = new Vector3(from.X, ground.At(from.X, from.Z) + GroundLightHeight, from.Z);
                patch.Visible = lit;
            }
        }
    }

    /// <summary>
    /// The torch's sparks in the remake's effects: a thick, steady shower of hot streaks in the torch's green from
    /// the jet, falling as they cool.
    /// </summary>
    private static GpuParticles3D TorchSparks() => new()
    {
        Amount = 70,
        Lifetime = 0.6f,
        LocalCoords = false,
        CastShadow = GeometryInstance3D.ShadowCastingSetting.Off,
        DrawPass1 = FxShaders.SparkQuad.Value,
        ProcessMaterial = new ParticleProcessMaterial
        {
            ParticleFlagAlignY = true,
            Direction = Vector3.Up,
            Spread = 70,
            InitialVelocityMin = 3,
            InitialVelocityMax = 8,
            Gravity = new Vector3(0, -12, 0),
            ScaleMin = 0.3f,
            ScaleMax = 0.6f,
            ColorRamp = Effects.Ramp(new Color(0.7f, 2.6f, 0.7f, 1), new Color(0.15f, 2f, 0.25f, 1), new Color(0.05f, 0.8f, 0.1f, 0)),
        },
    };

    /// <summary>A building at work plays its working motion (fans turn, arms dig) and smokes from its chimneys.</summary>
    public bool Working
    {
        set
        {
            if (_rigView is not null)
                _rigView.Working = value;
            _working = value;
        }
    }

    private bool _working;
    private readonly List<GpuParticles3D> _plumes = [];

    /// <summary>The building's chimneys (<see cref="ChimneyTable"/>): an emitter at each, smoking while it works.</summary>
    private void AddChimneys(Construction building)
    {
        var rise = ChimneyTable.Rise(building.Spec.Type);
        foreach (var chimney in ChimneyTable.For(building.Spec.Type, building.Spec.SubType, building.Stats.HardwareLevel))
        {
            var colour = chimney.Smoke switch
            {
                ChimneySmoke.Civilian => new Color(0.86f, 0.87f, 0.88f, 0.55f),
                ChimneySmoke.Military => new Color(0.32f, 0.04f, 0.04f, 0.6f),
                _ => new Color(0.22f, 0.21f, 0.2f, 0.65f),
            };
            var plume = Effects.Plume(chimney.Wisps, rise, ChimneyTable.Height, ChimneyTable.WispSize, colour);
            // Original axes, z up, as the models (see ClassicAssets): y and z swap.
            plume.Position = new Vector3(chimney.X, chimney.Z, chimney.Y);
            AddChild(plume);
            _plumes.Add(plume);
        }
    }

    private GpuParticles3D? _damageSmoke, _thickSmoke, _damageFire;

    // The classic look's painted shadow, and whether it turns with the head.
    private MeshInstance3D? _plate;
    private bool _plateTurns;

    /// <summary>
    /// Smoke and fire as the damage mounts, at the original's thresholds: a machine smokes black from 65 % damage,
    /// and from 90 % it smokes thickly and burns (MachPhysMachineDamage), in the classic look as
    /// <see cref="ShowClassicDamage"/>; a finished building shows <see cref="BuildingDamage"/>. The smoke trails behind
    /// what moves.
    /// </summary>
    private void ShowDamage(Actor actor)
    {
        if (actor.MaxHitPoints <= 0 || actor is Construction { Complete: false } || actor is not (Machine or Construction))
            return;
        var damage = 100 * (1 - actor.HitPoints / (float)actor.MaxHitPoints);
        if (actor is Construction building)
        {
            ShowBuildingDamage(building, damage);
            return;
        }
        BurnOn(damage, actor.HitPoints);
        if (!GraphicsSettings.Effects)
        {
            ShowClassicDamage(damage);
            return;
        }
        var size = Mathf.Clamp(Size * 0.5f, 1.5f, 6);
        _damageSmoke = Emitter(_damageSmoke, damage >= 65,
            () => Effects.Plume(4, 3, size * 3, size * 1.2f, new Color(0.08f, 0.08f, 0.08f, 0.85f)));
        _thickSmoke = Emitter(_thickSmoke, damage >= 90,
            () => Effects.Plume(6, 4, size * 4, size * 1.4f, new Color(0.14f, 0.07f, 0.05f, 0.8f)));
        _damageFire = Emitter(_damageFire, damage >= 90, () =>
        {
            var fire = Effects.DamageFire(size * 0.8f, size);
            // In the remake the flames light what is around them.
            if (GraphicsSettings.Effects)
                fire.AddChild(new OmniLight3D { LightColor = new Color(1, 0.55f, 0.2f), LightEnergy = 2, OmniRange = size * 4, Position = Vector3.Up * size * 0.5f });
            return fire;
        });
    }

    /// <summary>Starts or stops a damage emitter at the top of the model, making it the first time it is needed.</summary>
    private GpuParticles3D? Emitter(GpuParticles3D? emitter, bool on, Func<GpuParticles3D> make)
    {
        if (emitter is null)
        {
            if (!on)
                return null;
            emitter = make();
            AddChild(emitter);
            emitter.Position = new Vector3(_bounds.GetCenter().X, _bounds.End.Y * 0.9f, _bounds.GetCenter().Z);
        }
        emitter.Emitting = on;
        if (emitter.GetChildCount() > 0 && emitter.GetChild(0) is OmniLight3D light)
            light.Visible = on;
        return emitter;
    }

    /// <summary>Smoke flows from the chimneys while the building works; what is in the air rises on when it stops.</summary>
    private void Smoke()
    {
        foreach (var plume in _plumes)
            if (plume.Emitting != _working)
                plume.Emitting = _working;
    }

    /// <summary>Render layer of a machine being driven: the first-person camera does not draw it, so it never blocks the view.</summary>
    public const uint DrivenLayer = 2;

    /// <summary>Hides the model from the first-person camera (ShowSelf shows it again but for the parts the camera sits in, which cast only their shadow); in a story its lamp still lights the view.</summary>
    public void SetDriven(bool driven)
    {
        SetLayers(this, driven ? DrivenLayer : 1);
        if (!driven)
            RestoreSelf(this);
        if (driven || _inHead)
            Hum = driven ? "SID_INHEAD" : null;
        _inHead = _driven = driven;
        ShowMarker();
    }

    /// <summary>The cabin's sound stops, as when the machine first moves: its driver sees it from behind (Game.Chase.cs).</summary>
    public void LeaveCabinSound()
    {
        if (!_inHead)
            return;
        _inHead = false;
        Hum = null;
    }

    // Whether the player sits in it, from first to last.
    private bool _driven;

    // Embodied, it idles to the sound of its cabin until it first moves (MachGuiFirstPerson::embodyActor).
    private bool _inHead;

    // In a story its lights stay on the usual layer: a light on a layer the camera culls lights nothing for that camera, so
    // the Locator's own lamp left the first-person view of a dark deck black (Godot 4's cull mask counts for lights too).
    // Elsewhere the driven machine's headlight goes with it as before, so first person at night looks as it always did.
    private static void SetLayers(Node node, uint layers)
    {
        foreach (var child in node.GetChildren())
        {
            if (child is VisualInstance3D visual && (visual is not Light3D || !GraphicsSettings.Story))
                visual.Layers = layers;
            SetLayers(child, layers);
        }
    }

    /// <param name="paint">The colours its player gave a Wired hero, null for its race's.</param>
    /// <param name="hero">What a Wired hero wears; its model is put together from that, not found by its name.</param>
    /// <param name="baseHigh">How many times as high as its model a tower's base stands (<see cref="Rig.OnHigherBase"/>).</param>
    public static ActorView Create(Actor actor, ClassicAssets assets, GameAudio audio, HeroLoadout? hero = null, HeroPaint? paint = null, float baseHigh = 1)
    {
        var view = new ActorView { ActorId = actor.Id, Race = actor.Race, Shown = actor.ShownRace, OwnedBy = actor.Owner, Name = $"Actor{actor.Id}", IsBuilding = actor is Construction };
        var (id, size) = ModelOf(actor);
        view.ModelId = id;
        view.Size = Mathf.Max(size.X, size.Z);
        if (actor is Machine machine)
        {
            view._engine = audio.EngineFor(machine);
            if (view._engine is not null)
                view.AddChild(view._engine.Player);
            view._burning = audio.Loop("Burning");
            view.AddChild(view._burning.Player);
            view._refits = machine.Refits;
        }
        view._hum = audio.Loop("Hum");
        view.AddChild(view._hum.Player);

        // Machines and buildings with an exported rig move their parts; everything else is one mesh.
        if ((hero is not null ? HeroRig.Compose(assets, Game.Look(actor.ShownRace), hero) : assets.RigFor(id, Game.Look(actor.ShownRace))) is { } rig)
        {
            view._rigView = RigView.Create(baseHigh == 1 ? rig : rig.OnHigherBase(baseHigh));
            view._paint = paint;
            if (paint is not null)
                LackShader.Paint(view._rigView, paint);
            if (actor is Construction lab && lab.IsType("HARDWARE_LAB"))
                view._rigView.RestingScreen = assets.Texture("models/texture4/static.bmp");
            if (actor is Machine rigged)
                view.Gait(rigged, hero is not null);
            else
                view._maxSpeed = 0;
            // The Reapers' (assassins') stop step looks wrong: they go from the walk straight to standing.
            if (actor is Machine reaper && reaper.IsType("AGGRESSOR", "ASSASSIN"))
                view._rigView.StopsWalking = false;
            // A machine's upper body turns at its BODY_TURN_RATE, degrees per second (MachPhysTurnerTracker).
            if (actor is Machine { Stats.BodyTurnRate: > 0 and var bodyRate })
                view._rigView.TurnRate = Mathf.DegToRad(bodyRate);
            if (actor is Construction building)
            {
                view._rigView.AddDoors(building.Stats.Geometry);
                // A tower's head turns at its MAX_ROTATION, degrees per second (MachPhysTurnerTracker).
                if (building.Stats.MaxRotation is > 0 and var rate)
                    view._rigView.TurnRate = Mathf.DegToRad(rate);
            }
            view.AddChild(view._rigView);
        }
        else
        {
            var body = new MeshInstance3D { Mesh = assets.MeshFor(id, Game.Look(actor.ShownRace), size), Name = "Body" };
            if (!assets.HasClassicModels)
                body.Position = new Vector3(0, size.Y / 2, 0);
            view.AddChild(body);
        }

        if (actor is Construction works)
            view.AddChimneys(works);
        view._demolition = DemolitionOf(actor);

        view.Measure(actor, view, Transform3D.Identity);
        if (actor is Construction { Size: not 1 and var grown })
            view.Scale = Vector3.One * grown;

        // Selected or pointed at, the model stands in a wireframe box, as the original marked it (MachPhysMarker).
        view._markerMaterial = new StandardMaterial3D
        {
            ShadingMode = BaseMaterial3D.ShadingModeEnum.Unshaded,
            AlbedoColor = MarkerGreen,
            DisableReceiveShadows = true,
            // Drawn after the rest and without a depth of its own: the sun's contact shadows and the shade in corners are worked out
            // from the picture's depth, and laid the box's edges on the ground as black bars (user 2026-12-29).
            Transparency = BaseMaterial3D.TransparencyEnum.Alpha,
            DepthDrawMode = BaseMaterial3D.DepthDrawModeEnum.Disabled,
            // An edge passing right by the camera (a tall building's, seen from close) would sweep across the view.
            DistanceFadeMode = BaseMaterial3D.DistanceFadeModeEnum.PixelAlpha,
            DistanceFadeMinDistance = 3,
            DistanceFadeMaxDistance = 10,
        };
        view._marker = new MeshInstance3D
        {
            Name = "Marker",
            MaterialOverride = view._markerMaterial,
            CastShadow = GeometryInstance3D.ShadowCastingSetting.Off,
            Visible = false,
        };
        view.BuildMarker();
        view.AddChild(view._marker);
        view._model = (Node?)view._rigView ?? view.GetNodeOrNull("Body");
        if (PlanetLook.PaintedShadows && assets.PaintedShadow(id, Game.Look(actor.ShownRace)) is { } plate)
        {
            view._plate = new MeshInstance3D { Mesh = plate, Name = "Shadow", MaterialOverride = PlanetLook.ShadowPlate, CastShadow = GeometryInstance3D.ShadowCastingSetting.Off };
            view.AddChild(view._plate);
            // These towers' shadows turn with their heads (MachPhysMissileEmplacement).
            view._plateTurns = actor is Construction { Stats.HardwareLevel: var level, Spec: { Type: "MISSILE_EMPLACEMENT", SubType: var kind } } && (kind == "TURRET" && level != 1 || kind == "SENTRY" && level == 3);
        }

        // At night and indoors buildings light their surroundings and machines switch on headlights.
        if (GraphicsSettings.Lighting)
        {
            if (actor is Construction)
            {
                view._lamp = new OmniLight3D
                {
                    LightColor = new Color(1, 0.75f, 0.45f),
                    OmniRange = view.Size * 1.2f + 8,
                    // Falling off gently over its reach: by the square of the distance it lit hardly more than the wall it hung on.
                    OmniAttenuation = 0.5f,
                    Position = new Vector3(0, Mathf.Max(4, size.Y * 0.8f), 0),
                    Visible = false,
                };
            }
            else
            {
                // A cone of light from the machine's eyes, where its faceplate looks (see Beam); a little warm, softly
                // edged, brightest along its middle, carrying far: by the square of the distance (Godot's usual falloff)
                // it was spent before it reached the ground.
                view._lamp = new SpotLight3D
                {
                    LightColor = HeadlampColour,
                    SpotRange = 36,
                    SpotAngle = 24,
                    SpotAngleAttenuation = 1.6f,
                    SpotAttenuation = 0.4f,
                    Visible = false,
                    // A faint beam in the haze; at full strength it washed the ground out at night.
                    LightVolumetricFogEnergy = HeadlampFog,
                };
            }
            view._lampEnergy = actor is Construction ? 3f : 12f;
            view.AddChild(view._lamp);
        }

        // Ground machines kick up dust as they go; a ship's metal deck has none.
        if (GraphicsSettings.Effects && view._followsGround && !PlanetLook.Interior)
        {
            view._dust = Effects.DustTrail();
            view._dust.Position = new Vector3(view._aft * 0.6f, 0.3f, 0);
            view.AddChild(view._dust);
        }

        return view;
    }

    /// <summary>What follows from the model under <paramref name="model"/>: its bounds, its legs, and where it meets the ground.</summary>
    private void Measure(Actor actor, Node model, Transform3D toView)
    {
        var bounds = MeshBounds(model, toView);
        if (bounds is { } modelBounds)
            _bounds = modelBounds;
        if (_rigView is not null && actor is Machine floating)
            _locomotion = LocomotionView.For(floating, _rigView);
        _followsGround = actor is Machine { Stats.Locomotion: Locomotion.Wheels or Locomotion.Tracks or Locomotion.Spider };
        // Machines on the ground press the grass down as they pass (GroundScatter).
        if (actor is Machine { Stats.Locomotion: not Locomotion.Glider })
            AddToGroup(GroundScatter.Trampling);
        // The original takes the ends from the machine's bounding box along its facing (x).
        if (_followsGround)
            (_fore, _aft) = bounds is { } b && b.End.X > 0.01f && b.Position.X < -0.01f
                ? (b.End.X, b.Position.X)
                : (actor.Radius, -actor.Radius);
    }

    /// <summary>The bounding box of every mesh under <paramref name="node"/>, in the view's own space.</summary>
    public static Aabb? MeshBounds(Node node, Transform3D toView)
    {
        Aabb? bounds = null;
        foreach (var child in node.GetChildren())
        {
            if (child is not Node3D child3D)
                continue;
            var transform = toView * child3D.Transform;
            if (child is MeshInstance3D { Mesh: { } mesh })
            {
                var box = transform * mesh.GetAabb();
                bounds = bounds is { } b ? b.Merge(box) : box;
            }
            if (MeshBounds(child, transform) is { } inner)
                bounds = bounds is { } b ? b.Merge(inner) : inner;
        }
        return bounds;
    }

    /// <summary>Whether every machine is an old one, as in the story, whose paint is worn from the start.</summary>
    public static bool Weathered { get; set; }

    /// <summary>
    /// How worn the paint is and how much of a wreck it looks (LackShader), by how long it has stood in the field and the damage
    /// it has now (<see cref="DamageLook"/>): new machines and buildings come out nearly clean, and a repair takes the damage back.
    /// </summary>
    private void WearDown(Actor actor)
    {
        // Machines and buildings alike (user 2026-12-25: "Einbauen", "Und bei Gebäuden?"); a site going up is no wreck.
        var lost = actor.MaxHitPoints > 0 && actor is not Construction { Complete: false } ? 1 - actor.HitPoints / (float)actor.MaxHitPoints : 0;
        var (age, wreck) = DamageLook.Of(LackShader.FreshAge, _served, lost, Weathered);
        // A new rig (Refit) starts over.
        if (Mathf.IsEqualApprox(age, _worn) && Mathf.IsEqualApprox(wreck, _wrecked) && _wornModel == _model)
            return;
        (_worn, _wrecked, _wornModel) = (age, wreck, _model);
        LackShader.Wear(this, age, wreck, actor.Id, actor is Construction);
    }

    private float _served, _worn = -1, _wrecked;
    private Node? _wornModel;

    /// <summary>Whether the match is a Wired run.</summary>
    public static bool Run { get; set; }

    /// <summary>
    /// How far the ground splat stretches for each metre of what it lies under. The original's 1.3/10 makes its 21 metres of
    /// mesh almost three times the building's size; round a run's huge pod that is a black lake, so there it is 1.3 times.
    /// </summary>
    public static Vector2 SplatScale(Mesh mesh) => Run ? new Vector2(1.3f / mesh.GetAabb().Size.X, 1.3f / mesh.GetAabb().Size.Z) : new Vector2(1.3f / 10, 1.3f / 10);

    public bool Selected
    {
        get => _selected;
        set
        {
            _selected = value;
            ShowMarker();
        }
    }

    /// <summary>Pointed at by the mouse while not selected: the box shows in blue.</summary>
    public bool Highlighted
    {
        get => _highlighted;
        set
        {
            _highlighted = value;
            ShowMarker();
        }
    }

    // The marker's colours (MachPhysIHealthMaterials): blue for pointed at; selected, green above 90 % of its hit
    // points, through yellow at 50 % to red at 10 % and below.
    private static readonly Color MarkerBlue = new(0, 122 / 255f, 179 / 255f), MarkerGreen = new(0, 194 / 255f, 0),
        MarkerYellow = new(238 / 255f, 215 / 255f, 6 / 255f), MarkerRed = new(224 / 255f, 0, 0);

    private static Color HealthColour(float percent) => percent switch
    {
        > 90 => MarkerGreen,
        > 50 => MarkerYellow.Lerp(MarkerGreen, (percent - 50) / 40),
        > 10 => MarkerRed.Lerp(MarkerYellow, (percent - 10) / 40),
        _ => MarkerRed,
    };

    private void ShowMarker()
    {
        if (_marker2d != GameOptions.Selection2d)
            BuildMarker();
        // The machine driven has none: from behind it (Game.Chase.cs, a skirmish's selected machine) it would stand in a box.
        _marker.Visible = (_selected || _highlighted) && !_driven;
        // The original picked one of 20 shades, each standing for a twentieth of the hit points.
        var shade = (int)(20 * Mathf.Clamp(_healthShare, 0, 1) * 100 / 100.1f);
        var colour = _selected ? HealthColour(100f * shade / 19) : MarkerBlue;
        if (_marker2d)
            _marker2dMaterial!.SetShaderParameter("colour", colour with { A = 0.7f });
        else if (_markerMaterial.AlbedoColor != colour)
            _markerMaterial.AlbedoColor = colour;
    }

    /// <summary>
    /// The marker: the edges of a box round the model, a metre out to the sides, from half a metre above its foot
    /// (or the ground, for what is sunk into it) to half a metre over its top (MachPhysMarker's 3D wireframe). The
    /// edges are thin bars, so they keep their weight on a large screen, and lines, so they never vanish far off.
    /// </summary>
    private static ArrayMesh MarkerBox(Aabb bounds)
    {
        var min = new Vector3(bounds.Position.X - 1, Mathf.Max(bounds.Position.Y, 0) + 0.5f, bounds.Position.Z - 1);
        var max = new Vector3(bounds.End.X + 1, bounds.End.Y + 0.5f, bounds.End.Z + 1);
        var corners = new Vector3[8];
        for (var i = 0; i < 8; i++)
            corners[i] = new Vector3((i & 1) == 0 ? min.X : max.X, (i & 2) == 0 ? min.Y : max.Y, (i & 4) == 0 ? min.Z : max.Z);
        // Corner pairs differing in one coordinate.
        var edges = new List<(Vector3 A, Vector3 B)>();
        for (var i = 0; i < 8; i++)
            foreach (var bit in new[] { 1, 2, 4 })
                if ((i & bit) == 0)
                    edges.Add((corners[i], corners[i | bit]));

        var mesh = new ArrayMesh();
        var lines = new SurfaceTool();
        lines.Begin(Mesh.PrimitiveType.Lines);
        foreach (var (a, b) in edges)
        {
            lines.AddVertex(a);
            lines.AddVertex(b);
        }
        lines.Commit(mesh);

        var bars = new SurfaceTool();
        bars.Begin(Mesh.PrimitiveType.Triangles);
        var half = Mathf.Clamp(Mathf.Max(max.X - min.X, max.Z - min.Z) * 0.006f, 0.03f, 0.12f);
        foreach (var (a, b) in edges)
        {
            var low = a.Min(b) - Vector3.One * half;
            var high = a.Max(b) + Vector3.One * half;
            Vector3 C(int i) => new((i & 1) == 0 ? low.X : high.X, (i & 2) == 0 ? low.Y : high.Y, (i & 4) == 0 ? low.Z : high.Z);
            // The bar's six faces, two triangles each.
            foreach (var face in new[] { (0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3) })
            {
                var (p, q, r, s) = face;
                foreach (var corner in new[] { p, q, r, p, r, s })
                    bars.AddVertex(C(corner));
            }
        }
        bars.Commit(mesh);
        return mesh;
    }

    // ---- picking ----------------------------------------------------------------------------------

    // The model's own meshes, without the marker, bars and effects around it.
    private Node? _model;

    /// <summary>
    /// How far along the ray the model is first met, or null: through the box round the whole model and then the
    /// box of each of its parts, as the original found what lies under the cursor
    /// (W4dComposite::defaultCompositeIntersectsLine, MEDIUM accuracy).
    /// </summary>
    public float? Hit(Vector3 from, Vector3 direction)
    {
        if (!Visible || _model is null || BoxHit(GlobalTransform, _bounds, from, direction) is null)
            return null;
        return PartsHit(_model, from, direction);
    }

    // Each mesh's triangles, made once for all the views that show it, for where shots strike the model.
    private static readonly System.Runtime.CompilerServices.ConditionalWeakTable<Mesh, TriangleMesh?> Triangles = new();
    private Node? _surfaceOf;
    private MeshInstance3D[] _surfaceMeshes = [];

    /// <summary>For measuring <see cref="Surface"/>: how many models' triangles were made, and how long that took in all.</summary>
    public static (int Made, double Milliseconds) TrianglesMade;

    /// <summary>
    /// Makes the triangles <see cref="Surface"/> looks through of every mesh under <paramref name="model"/>, which the first
    /// shot at each model waited for (up to 17 ms a frame).
    /// </summary>
    public static void MakeTriangles(Node model)
    {
        foreach (var mesh in model.FindChildren("*", nameof(MeshInstance3D), true, false).OfType<MeshInstance3D>())
            if (mesh is { Skin: null, Mesh: ArrayMesh shape })
                Triangles.GetValue(shape, Make);
    }

    /// <summary>
    /// Where the segment from <paramref name="from"/> to <paramref name="to"/> first meets the model's own triangles,
    /// with the face's normal turned towards <paramref name="from"/>, or null: for shots to strike the hull itself, not
    /// the box round the whole model.
    /// </summary>
    public (Vector3 Point, Vector3 Normal)? Surface(Vector3 from, Vector3 to)
    {
        if (!Visible || _model is null)
            return null;
        (Vector3 Point, Vector3 Normal)? nearest = null;
        var best = float.MaxValue;
        // The model's meshes, looked up once for each model it wears (a hero's refit gives it another).
        if (_surfaceOf != _model)
        {
            _surfaceOf = _model;
            _surfaceMeshes = _model.FindChildren("*", nameof(MeshInstance3D), true, false).OfType<MeshInstance3D>()
                .Append(_model as MeshInstance3D).OfType<MeshInstance3D>().ToArray();
        }
        foreach (var mesh in _surfaceMeshes)
        {
            if (!IsInstanceValid(mesh))
                continue;
            // A skinned mesh's triangles are not where its bones have put them.
            if (mesh.Mesh is not { } shape || mesh.Skin is not null || !mesh.IsVisibleInTree()
                || BoxHit(mesh.GlobalTransform, shape.GetAabb(), from, to - from) is not <= 1)
                continue;
            if (Triangles.GetValue(shape, Make) is not { } triangles)
                continue;
            var place = mesh.GlobalTransform;
            var inverse = place.AffineInverse();
            var hit = triangles.IntersectSegment(inverse * from, inverse * to);
            if (hit.Count == 0)
                continue;
            var point = place * hit["position"].AsVector3();
            var distance = from.DistanceSquaredTo(point);
            if (distance >= best)
                continue;
            best = distance;
            var normal = (place.Basis.Inverse().Transposed() * hit["normal"].AsVector3()).Normalized();
            nearest = (point, normal.Dot(from - point) < 0 ? -normal : normal);
        }
        return nearest;
    }

    private static TriangleMesh? Make(Mesh shape)
    {
        var started = System.Diagnostics.Stopwatch.GetTimestamp();
        var made = shape.GenerateTriangleMesh();
        TrianglesMade = (TrianglesMade.Made + 1, TrianglesMade.Milliseconds + System.Diagnostics.Stopwatch.GetElapsedTime(started).TotalMilliseconds);
        return made;
    }

    /// <summary>
    /// How far along the ray, within <paramref name="reach"/> metres, it first meets the triangles of a mesh under
    /// <paramref name="root"/>, or null: for what one stands in the box of without touching it (the bunker's ramp).
    /// </summary>
    public static float? TrianglesHit(Node root, Vector3 from, Vector3 direction, float reach)
    {
        float? nearest = null;
        var to = from + direction * reach;
        foreach (var mesh in root.FindChildren("*", nameof(MeshInstance3D), true, false).OfType<MeshInstance3D>().Append(root as MeshInstance3D).OfType<MeshInstance3D>())
        {
            if (mesh.Mesh is not { } shape || !mesh.IsVisibleInTree() || BoxHit(mesh.GlobalTransform, shape.GetAabb(), from, to - from) is not <= 1
                || Triangles.GetValue(shape, made => made.GenerateTriangleMesh()) is not { } triangles)
                continue;
            var place = mesh.GlobalTransform;
            var inverse = place.AffineInverse();
            var hit = triangles.IntersectSegment(inverse * from, inverse * to);
            if (hit.Count > 0 && from.DistanceTo(place * hit["position"].AsVector3()) is var distance && (nearest is null || distance < nearest))
                nearest = distance;
        }
        return nearest;
    }

    /// <summary>How far along the ray it first meets the box of a mesh under <paramref name="root"/>, or null.</summary>
    public static float? PartsHit(Node root, Vector3 from, Vector3 direction)
    {
        float? nearest = null;
        foreach (var mesh in root.FindChildren("*", nameof(MeshInstance3D), true, false).OfType<MeshInstance3D>().Append(root as MeshInstance3D).OfType<MeshInstance3D>())
            if (mesh.Mesh is { } shape && mesh.IsVisibleInTree() && BoxHit(mesh.GlobalTransform, shape.GetAabb(), from, direction) is { } distance
                && (nearest is null || distance < nearest))
                nearest = distance;
        return nearest;
    }

    /// <summary>Where a ray enters a box placed by <paramref name="transform"/>, in the ray's own lengths (0 from inside), or null.</summary>
    private static float? BoxHit(Transform3D transform, Aabb box, Vector3 from, Vector3 direction)
    {
        // In the box's own space the ray keeps its parameter: the transform is affine.
        var inverse = transform.AffineInverse();
        var origin = inverse * from;
        var along = inverse.Basis * direction;
        float near = 0, far = float.MaxValue;
        for (var axis = 0; axis < 3; axis++)
        {
            var (o, d, low, high) = (origin[axis], along[axis], box.Position[axis], box.End[axis]);
            if (Mathf.Abs(d) < 1e-8f)
            {
                if (o < low || o > high)
                    return null;
                continue;
            }
            var (t1, t2) = ((low - o) / d, (high - o) / d);
            if (t1 > t2)
                (t1, t2) = (t2, t1);
            near = Mathf.Max(near, t1);
            far = Mathf.Min(far, t2);
            if (near > far)
                return null;
        }
        return near;
    }

    /// <summary>The exported model id (<c>TYPE_LEVEL[_SUBTYPE][_COMBO]</c>) and a fallback size in metres.</summary>
    public static (string Id, Vector3 Size) ModelOf(Actor actor)
    {
        switch (actor)
        {
            case Machine { ModelAs: { } model } m:
                return (model, new Vector3(m.Radius * 1.6f, m.Radius * 1.4f, m.Radius * 1.6f));
            case Machine m:
            {
                var parts = new List<string> { m.Spec.Type, m.Stats.HardwareLevel.ToString() };
                if (m.Spec.SubType is not null) parts.Add(m.Spec.SubType);
                if (m.WeaponCombo is not null) parts.Add(m.WeaponCombo);
                var r = m.Radius;
                return (string.Join('_', parts), new Vector3(r * 1.6f, r * 1.4f, r * 1.6f));
            }
            case Construction c:
            {
                var parts = new List<string> { c.Spec.Type, c.Stats.HardwareLevel.ToString() };
                if (c.Spec.SubType is not null) parts.Add(c.Spec.SubType);
                if (c.WeaponCombo is not null) parts.Add(c.WeaponCombo);
                var span = c.Footprint.Max - c.Footprint.Min;
                return (string.Join('_', parts), new Vector3(span.X, 8, span.Y));
            }
            default:
                return ("", Vector3.One * 3);
        }
    }

    /// <summary>Moves the view toward the actor's latest simulated state; called after each simulation tick.</summary>
    /// <param name="aimAt">What the machine or tower is attacking, for its upper body or head to turn to.</param>
    public void Sync(Actor actor, Actor? aimAt = null)
    {
        OwnedBy = actor.Owner;
        WearDown(actor);
        StorySyncStealth(actor);
        StorySyncArmoury(actor);
        StorySyncEscape(actor);
        if (StepTick != _stepTick)
        {
            // A new tick: from where the last one had the actor, which the view reaches in this very frame when the ticks come
            // one after the other in their time (the frame before it was short of it by less than a frame); from where it is
            // drawn when ticks were skipped or come early, catching up.
            var there = _placed && StepTick == _stepTick + 1 && StepShare >= 0.3f;
            (_from, _fromYaw) = there ? (_target, _targetYaw) : (Position, _yaw);
            (_stepTick, _stepFresh) = (StepTick, true);
        }
        _target = World(actor.Position) + Vector3.Up * Lifted;
        // What flies over rocks rises before them and sinks after them, rather than climb their sides (MatchOptions.OverRock).
        if (Floor is null && actor is Machine { Stats.Locomotion: Locomotion.Glider } && HeightField.Current is { } under)
        {
            var highest = _target.Y;
            for (var i = 0; i < 8; i++)
            {
                var (dx, dz) = (MathF.Cos(i * MathF.PI / 4), MathF.Sin(i * MathF.PI / 4));
                highest = MathF.Max(highest, MathF.Max(under.At(_target.X + dx * 5, _target.Z + dz * 5), under.At(_target.X + dx * 10, _target.Z + dz * 10) - 3) + Lifted);
            }
            _target.Y = highest;
        }
        if (_placed && _from.DistanceSquaredTo(_target) > StepReach * StepReach)
            _from = _target;
        // The upper body's (or a tower head's) angle relative to the hull, in the original's sense
        // (counter-clockwise); with nothing to aim at it turns back to the front.
        var facing = actor switch
        {
            Machine m => m.Facing,
            Construction c => Mathf.DegToRad(c.Orientation),
            _ => 0,
        };
        // A silo has no target but the place its missile went.
        var aimed = actor is Construction { StrikeAt: { } strike } ? strike : aimAt?.Position;
        var toTarget = aimed is not { } point ? 0 : MathF.Atan2(point.Y - actor.Position.Y, point.X - actor.Position.X) - facing;
        _aim = Steered ?? (aimed is null ? 0 : Mathf.Wrap(toTarget, -Mathf.Pi, Mathf.Pi));
        // A crab walker (the story's Thresher) with nothing to aim at looks the way it walks, off its hull.
        if (Steered is null && aimed is null && CrabOf?.Invoke(actor.Id) is { } crab && crab != 0)
            _aim = Mathf.Wrap(-crab, -Mathf.Pi, Mathf.Pi);
        _targetYaw = actor switch
        {
            Machine m => -m.Facing,
            Construction c => -Mathf.DegToRad(c.Orientation),
            _ => 0,
        };
        if (!_placed)
        {
            Position = _target;
            _yaw = _targetYaw;
            (_from, _fromYaw) = (_target, _targetYaw);
            Stand();
            // Motion is measured from here, not from the origin.
            _lastPosition = Position;
            _lastYaw = _yaw;
            _placed = true;
            if (IsBuilding)
                PrintPads();
        }
        ShowDamage(actor);

        // Engines hum at rest and roar on the move; machines inside buildings are silent.
        if (_engine is not null)
        {
            var moving = _target.DistanceSquaredTo(_lastTarget) > 0.0001f;
            // L-7 in a story is heard by its steps alone (ActorView.Steps): neither the cabin's loop nor its legs' idle, which
            // crackled on without end even at rest (play test 2026-11-29).
            if (_inHead && (moving || Steps))
            {
                _inHead = false;
                Hum = null;
            }
            if (actor is Machine { Inside: not null, DrivenByPlayer: false } || _constructAt is not null || _inHead || Steps)
                _engine.Player.Stop();
            else
                _engine.Update(moving && !Steps);
            _lastTarget = _target;
        }

        // The marker of a selected actor takes the colour of its health, and the kind the options ask for.
        var share = actor.HitPoints / (float)Mathf.Max(1, actor.MaxHitPoints);
        if (share != _healthShare || _marker2d != GameOptions.Selection2d)
        {
            _healthShare = share;
            ShowMarker();
        }

        // Unfinished buildings stand as a pulsing green hologram, more solid as the work goes on.
        Hologram(actor is Construction { Complete: false } site ? 100 * site.Built / Mathf.Max(1, site.Stats.Cost) : null);

        Visible = (actor is not Machine { Inside: not null } || SeenInside) && FilmedAway?.Invoke(ActorId) != true && _cloak < 1;
    }

    private float _cloak;

    /// <summary>
    /// The model fades towards how far it is to be cloaked, in <see cref="CloakFade"/> seconds: 1 is gone altogether, an enemy
    /// spy nobody near sees (user 2026-12-28); an own one stays half see-through.
    /// </summary>
    public void Cloak(float goal, double delta)
    {
        if (_cloak == goal)
            return;
        var was = _cloak;
        _cloak = Mathf.MoveToward(_cloak, goal, (float)delta / CloakFade);
        if (was >= 1 != _cloak >= 1)
            Visible = _cloak < 1;
        foreach (var part in FindChildren("*", nameof(GeometryInstance3D), true, false).Cast<GeometryInstance3D>())
        {
            part.Transparency = Mathf.Min(_cloak, 0.98f);
            if ((was == 0 || _cloak == 0) && part != _marker)
                part.CastShadow = _cloak > 0 ? GeometryInstance3D.ShadowCastingSetting.Off : GeometryInstance3D.ShadowCastingSetting.On;
        }
    }

    private const float CloakFade = 0.45f;

    // A building under construction is drawn all in see-through glowing green whose opacity swings between a least
    // and a peak, and from 40 % it shows itself for some frames of each cycle (MachPhysConstruction::doPercentageComplete,
    // W4dSolidFadedAlphaPlan): ten bands of progress, each with its faded and solid frames, least and peak.
    private StandardMaterial3D? _hologram;
    private (int Faded, int Solid, float Least, float Peak) _band;
    private double _hologramTime;
    private bool _hologramShown;

    private static (int Faded, int Solid, float Least, float Peak) Band(float percent) => percent switch
    {
        < 10 => (40, 0, 0, 0.25f), < 20 => (40, 0, 0, 0.4f), < 30 => (40, 0, 0, 0.55f), < 40 => (40, 0, 0, 0.85f), < 50 => (40, 3, 0, 0.55f),
        < 60 => (40, 5, 0.1f, 1), < 70 => (40, 10, 0.2f, 1), < 80 => (40, 20, 0.3f, 1), < 90 => (30, 30, 0.4f, 1), _ => (2, 2, 0.5f, 1),
    };

    private void Hologram(float? percent)
    {
        var model = (Node?)_rigView ?? GetNodeOrNull("Body");
        if (model is null)
            return;
        if (percent is not { } done)
        {
            if (_hologram is null)
                return;
            _hologram = null;
            ShowHologram(false);
            if (_rigView is not null)
                _rigView.PadTint = Colors.White;
            return;
        }
        _band = Band(done);
        if (_hologram is not null)
            return;
        _hologram = new StandardMaterial3D
        {
            ShadingMode = BaseMaterial3D.ShadingModeEnum.Unshaded,
            AlbedoColor = new Color(0, 1, 0, 0.25f),
            Transparency = BaseMaterial3D.TransparencyEnum.Alpha,
            EmissionEnabled = GraphicsSettings.Lighting,
            Emission = new Color(0, 1, 0),
            EmissionEnergyMultiplier = 1.2f,
            CullMode = BaseMaterial3D.CullModeEnum.Disabled,
        };
        ShowHologram(true);
    }

    // Between the green and the building itself.
    private void ShowHologram(bool shown)
    {
        _hologramShown = shown;
        foreach (var mesh in Shape())
            mesh.MaterialOverride = shown ? _hologram : null;
    }

    /// <summary>A pod wears its other top from when it has the ion cannon.</summary>
    public bool IonTop
    {
        set
        {
            if (_rigView is not null && _ionTop != value)
                _rigView.IonTop = _ionTop = value;
        }
    }

    private bool _ionTop;

    /// <summary>How high above the ground the machine is, as in an arena's leap.</summary>
    public float Lifted { get; set; }

    /// <summary>A hit shakes the machine's head and body (MachPhysMachine::shake).</summary>
    public void Shake() => _rigView?.Shake();

    // Stage 7's hooks for its packages' own ActorView files (plan stufe7 §4 F item 1): each frame, and each sync with the sim.
    // Nothing until a package writes ActorView.Stealth, .Armoury or .Escape.
    partial void StoryFrameStealth(double delta);
    partial void StoryFrameSteps(double delta);
    partial void StoryFrameGlow(double delta);
    partial void StoryFrameArmoury(double delta);
    partial void StoryFrameEscape(double delta);
    partial void StorySyncStealth(Actor actor);
    partial void StorySyncArmoury(Actor actor);
    partial void StorySyncEscape(Actor actor);
    // Package S: after the lamp is put at the eyes, the Thresher's beam states (ActorView.Stealth).
    partial void StoryBeamStealth(SpotLight3D beam);

    public override void _Process(double delta)
    {
        _served += (float)delta;
        StoryFrameStealth(delta);
        StoryFrameSteps(delta);
        StoryFrameGlow(delta);
        StoryFrameArmoury(delta);
        StoryFrameEscape(delta);
        UpdateJets(delta);
        UpdateTeleport(delta);
        UpdateScan(delta);
        UpdateFlames(delta);
        if (_hologram is not null)
        {
            // Frame by frame, as the original counted them at about 30 a second: the peak, down to the least and back,
            // then the solid frames.
            _hologramTime += delta;
            var half = _band.Faded / 2f;
            var frame = (int)(_hologramTime * 30) % (_band.Faded + _band.Solid);
            if (frame < _band.Faded != _hologramShown)
                ShowHologram(frame < _band.Faded);
            _hologram.AlbedoColor = new Color(0, 1, 0, _band.Least + (_band.Peak - _band.Least) * Mathf.Abs(frame - half) / half);
            // The printed pads glow with it, green on the ground.
            if (_rigView is not null)
                _rigView.PadTint = _hologramShown ? new Color(0.3f, 1, 0.3f, _hologram.AlbedoColor.A) : Colors.White;
        }
        if (_plateTurns && _rigView is { } turning)
            _plate!.Transform = turning.TurnedAboutHead();
        // The frame a tick came in is as far into it as the game's clock was left over; from there on with the frames.
        _stepSince = _stepFresh ? StepCarry : _stepSince + (float)delta;
        _stepFresh = false;
        if (_placed && StepSpring)
        {
            var t = 1 - Mathf.Exp(-12 * (float)delta);
            Position = Position.Lerp(_target, t);
            _yaw = Mathf.LerpAngle(_yaw, _targetYaw, t);
        }
        else if (_placed)
        {
            Position = _from.Lerp(_target, StepShare);
            _yaw = Mathf.LerpAngle(_fromYaw, _targetYaw, StepShare);
        }
        LogStep((float)delta);
        Stand();
        Sway((float)delta);
        Smoke();
        var (eyes, eyeLevel) = ShowEyes();
        if (_lamp is not null)
        {
            if (!_searchlight && _lamp is SpotLight3D searching && Searchlight?.Invoke(ActorId) == true)
                MakeSearchlight(searching);
            // A machine switched off shows no lamp, whatever the sim keeps for it.
            var dark = Mathf.Max(PlanetLook.Dark, DayLamp?.Invoke(ActorId) ?? 0);
            _lamp.Visible = Visible && dark > 0.05f && (LampAllowed?.Invoke(ActorId) ?? true) && eyes != EyeLook.Off;
            _lamp.LightEnergy = dark * _lampEnergy;
            if (_lamp.Visible && !_searchlight && LampDamaged?.Invoke(ActorId) == true)
            {
                _flicker ??= new LampFlicker(ActorId);
                _lamp.LightEnergy *= DamagedLampShare * _flicker.At(Time.GetTicksMsec() / 1000.0);
            }
            if (EyesOf is not null && _lamp is SpotLight3D cone)
                HostileCone(cone, eyes == EyeLook.Hostile, eyeLevel);
            if (_lamp.Visible && _lamp is SpotLight3D beam)
            {
                Beam(beam);
                StoryBeamStealth(beam);
            }
        }
        if (_dust is not null && delta > 0)
            _dust.Emitting = Visible && new Vector2(Position.X - _lastPosition.X, Position.Z - _lastPosition.Z).Length() / (float)delta > 1.5f;

        if (_rigView is not null && delta > 0)
        {
            // Speed along the hull's facing and across it (to the model's right, its +z), from how the view itself
            // moved this frame.
            var moved = Position - _lastPosition;
            var facing = new Vector3(Mathf.Cos(-_yaw), 0, Mathf.Sin(-_yaw));
            var right = new Vector3(Mathf.Sin(_yaw), 0, Mathf.Cos(_yaw));
            var speed = new Vector3(moved.X, 0, moved.Z).Dot(facing) / (float)delta;
            var sideways = new Vector3(moved.X, 0, moved.Z).Dot(right) / (float)delta;
            var turnRate = -Mathf.AngleDifference(_lastYaw, _yaw) / (float)delta;
            // A sighted driver's upper body points where the gun sight is drawn, against the hull as it is drawn now.
            if (UpperBodySnaps)
                _aim = Mathf.Wrap(GunBearing + _yaw, -Mathf.Pi, Mathf.Pi);
            _rigView.Snaps = UpperBodySnaps;
            if (BeamBearing is { } beam)
            {
                var along = Mathf.Wrap(beam + _yaw, -Mathf.Pi, Mathf.Pi);
                (_aim, _rigView.Snaps) = (along, true);
                if (_rigView.Rig.UpperBody <= 0)
                    _rigView.GunSwing = along;
            }
            _rigView.Animate((float)delta, speed, turnRate, _maxSpeed, _aim, sideways, _fastestWalk);
            if (_locomotion is not null)
            {
                // The world time on show: running on with the frames, never past the last tick less the lag of
                // the view's chase after it, nor far behind.
                _clock = Mathf.Clamp(_clock + (float)delta, _synced - ShownLag - 0.25f, _synced - ShownLag);
                _locomotion.Animate(_clock, turnRate);
            }
        }
        _lastPosition = Position;
        _lastYaw = _yaw;
    }

    /// <summary>
    /// Sets the view's height and lean on the ground at its position and yaw. Machines on the ground do as
    /// MachPhysLocomotionMethodImpl::foreAftSurfacePosition: the ground is sampled under the front and back
    /// ends, the base height is interpolated between them, and the machine tilts along the line joining them
    /// and rolls with the average of the ground there.
    /// </summary>
    private void Stand()
    {
        var yawOnly = new Basis(Vector3.Up, _yaw).Scaled(Scale);
        if (Floor is { } floor)
            Position = Position with { Y = floor };
        if (Floor is not null || !_followsGround || HeightField.Current is not { } ground)
        {
            Basis = yawOnly;
            return;
        }
        var facing = new Vector3(Mathf.Cos(-_yaw), 0, Mathf.Sin(-_yaw));
        var fore = Position + facing * _fore;
        var aft = Position + facing * _aft;
        fore.Y = ground.At(fore.X, fore.Z);
        aft.Y = ground.At(aft.X, aft.Z);
        Position = Position with { Y = (_fore * aft.Y - _aft * fore.Y) / (_fore - _aft) };

        var along = (fore - aft).Normalized();
        var side = ground.Normal(fore.X, fore.Z).Cross(along) + ground.Normal(aft.X, aft.Z).Cross(along);
        var up = side.Cross(along).Normalized();
        if (up.Y < 0)
            up = -up;
        // The model faces +x; the basis keeps Godot's handedness (z = x × y).
        var z = along.Cross(up).Normalized();
        Basis = new Basis(along, z.Cross(along), z).Scaled(Scale);
    }

    // How the hull sways on its springs (see Sway): its speed and change of speed as last seen, and its pitch and roll
    // with the rate each changes at.
    private float _swaySpeed, _swayAccel, _pitch, _pitchRate, _roll, _rollRate;

    /// <summary>
    /// In the remake's effects a machine on wheels, tracks or spider legs rides on springs: its nose dips as it brakes and lifts as it
    /// pulls away, and it leans out of a turn, a little more the faster it goes, swinging back past level once or twice
    /// as it settles. Only the view leans; where it stands and faces is the simulation's.
    /// </summary>
    private void Sway(float delta)
    {
        if (!GraphicsSettings.Effects || !_followsGround || Floor is not null || delta <= 0)
            return;
        var facing = new Vector3(Mathf.Cos(-_yaw), 0, Mathf.Sin(-_yaw));
        var speed = new Vector3(Position.X - _lastPosition.X, 0, Position.Z - _lastPosition.Z).Dot(facing) / delta;
        _swayAccel = Mathf.Lerp(_swayAccel, (speed - _swaySpeed) / delta, 1 - Mathf.Exp(-8 * delta));
        _swaySpeed = speed;
        // Turning to its right (a positive rate), it leans to its left.
        var turnRate = -Mathf.AngleDifference(_lastYaw, _yaw) / delta;
        var pitch = Mathf.Clamp(_swayAccel * 0.01f, -0.06f, 0.06f);
        var roll = Mathf.Clamp(-turnRate * Mathf.Abs(speed) * 0.006f, -0.05f, 0.05f);
        // A spring a little short of damped: stiff enough to follow, soft enough to rock.
        const float stiffness = 60, damping = 9;
        _pitchRate += ((pitch - _pitch) * stiffness - _pitchRate * damping) * delta;
        _rollRate += ((roll - _roll) * stiffness - _rollRate * damping) * delta;
        _pitch += _pitchRate * delta;
        _roll += _rollRate * delta;
        // The model faces +x with its right along +z: the nose turns about z, the lean about x.
        Basis *= new Basis(Vector3.Back, _pitch) * new Basis(Vector3.Right, _roll);
    }

    // Hovering and gliding machines move their boots or body with each move as it begins (see LocomotionView), on
    // a clock of the world time the view shows.
    private LocomotionView? _locomotion;
    private float _clock, _synced;

    // How far the view's position runs behind the last tick it was given: half a tick between ticks, and its chase.
    private const float ShownLag = 0.06f;

    /// <summary>The machine's latest move and the world time, after each simulation tick.</summary>
    public void Moving(MachineMove? move, float time)
    {
        if (_locomotion is null)
            return;
        if (_synced == 0)
            _clock = time - ShownLag;
        _synced = time;
        _locomotion.Plan(move);
    }

    /// <summary>The machine's thrusters throw it along <paramref name="way"/> (original ground axes) from <paramref name="time"/> on.</summary>
    public void Dashed(System.Numerics.Vector2 way, float facing, float time) =>
        _locomotion?.Dash(time, way.X * MathF.Cos(facing) + way.Y * MathF.Sin(facing));

    /// <summary>Blows the machine apart into its parts under <paramref name="parent"/> (see <see cref="Debris"/>); null for one without parts.</summary>
    public Debris? Shatter(Node parent)
    {
        if (_rigView is null)
            return null;
        // Parts fly from the middle of the machine, not from its feet.
        return Debris.From(_rigView, GlobalPosition + Vector3.Up * Mathf.Max(1, Size * 0.3f), Size, parent);
    }

    /// <summary>
    /// Lays the building's pads onto the ground where it stands, printed on it (see <see cref="RigView.PrintPads"/>),
    /// and clears the grass and stones from under them as from under the building.
    /// </summary>
    private void PrintPads()
    {
        if (_rigView is null || HeightField.Current is not { } ground)
            return;
        var printed = _rigView.PrintPads(ground.At);
        if (printed.Count > 0 && GetParent()?.GetNodeOrNull<GroundScatter>("Terrain/GroundScatter") is { } scatter)
            foreach (var pad in printed)
                scatter.ClearUnder(pad.Position, pad.End);
    }

    /// <summary>Original ground coordinates (x, y) to Godot (x, ground height, y).</summary>
    public static Vector3 World(System.Numerics.Vector2 p) => new(p.X, HeightField.Current?.At(p.X, p.Y) ?? 0, p.Y);
}
