using Godot;
using Machines.Import.Model;
using Machines.Import.Scenarios;
using Machines.Net;
using Machines.Sim;
using Machines.Sim.Combat;
using Machines.Sim.Navigation;
using Machines.Sim.Presentation;
using Machines.Sim.World;
using NVector2 = System.Numerics.Vector2;

namespace Machines.Game;

/// <summary>
/// A skirmish match as the menu set it up (<see cref="MatchRequest"/>): you against the original AI scripts.
/// Runs the simulation at its fixed 20 ticks per second and turns mouse and keyboard into commands.
/// </summary>
public partial class Game : Node3D
{
    /// <summary>The start position (scenario race) the local player commands: their side, shared with every teammate.</summary>
    public static Race Player => MatchRequest.Current.Starts.PlayerSlot;

    /// <summary>The player at this computer, one of <see cref="Player"/>'s race (<see cref="MatchRequest.Me"/>).</summary>
    public static PlayerId Me => MatchRequest.Current.Me;

    /// <summary>
    /// Whether the player at this computer may order an actor (<see cref="GameWorld.MayOrder"/>): what they select, band,
    /// drive and form squadrons of. In a race of one player that is every actor of the race, as it always was; in a race of
    /// several commanders their own machines, those of an away teammate they keep, and every building of the race.
    /// </summary>
    public bool MayOrder(Actor actor) => World.MayOrder(Me, actor);

    /// <summary>Whether a Wired or battle event is about this player's own hero (its <see cref="GameEvent.Player"/>).</summary>
    private static bool Mine(GameEvent e) => e.Player == Me;

    /// <summary>
    /// The colour a race is shown in; start positions keep the scenario's race in the simulation. In a story chapter every
    /// machine wears the red race's paint, the ship's own (the Reapers, the Commander, the Thresher) as the trio's: friend
    /// and foe tell apart by the story's marks, not by the paint. Only the picture changes, the simulation keeps its races.
    /// </summary>
    public static Race Look(Race race) => MatchRequest.Current.Options.Story is not null ? Race.Red
        : MatchRequest.Current.Starts.Colours.GetValueOrDefault(race, race);

    private readonly Dictionary<int, ActorView> _views = [];

    // The holograms over found mineral sites, by site.
    private readonly Dictionary<int, Node3D> _holograms = [];

    /// <summary>
    /// A found mineral site shows a turning ore hologram in its finder's colour (MachLogMineralSite::beDiscoveredBy),
    /// seen by everyone, until its ore runs out.
    /// </summary>
    private void SyncOreHolograms()
    {
        foreach (var site in World.Sites)
        {
            var shown = site.DiscoveredBy.Count > 0 && site.Ore > 0;
            if (shown && !_holograms.ContainsKey(site.Id))
            {
                var finder = site.DiscoveredBy.Contains(Player) ? Player : site.DiscoveredBy.Min();
                Node3D hologram;
                if (_assets.RigFor("ORE_HOLOGRAPH_1", Look(finder)) is { } rig)
                {
                    var view = RigView.Create(rig);
                    view.RunsItself = true;
                    hologram = view;
                }
                else
                {
                    hologram = new MeshInstance3D { Mesh = new SphereMesh { Radius = 1.5f, Height = 3 } };
                }
                hologram.Position = ActorView.World(site.Position);
                hologram.Name = $"Ore{site.Id}";
                AddChild(hologram);
                _holograms[site.Id] = hologram;
                var hum = _audio.Loop("Hum");
                hologram.AddChild(hum.Player);
                hum.Play("SID_OREHOLO");
            }
            else if (!shown && _holograms.Remove(site.Id, out var gone))
            {
                gone.QueueFree();
            }
        }
    }
    // The wreckage on the ground, by wreck, with its fire.
    private readonly Dictionary<int, (Node3D View, GpuParticles3D Fire, GameAudio.LoopSound Crackle)> _debris = [];

    // The original's wreck without its burn mark, made once from the mesh it is made from.
    private (Mesh Source, Mesh Scrap)? _scrap;

    /// <summary>
    /// The wreck (fx/debris) without the dark patch under it, which lay under every heap (play test 2026-11-29, "die muss
    /// weg"): the original's burn mark (its blast_bt plane, keyed black on the ground) and the remade wreck's disc of ash
    /// (the piece of it that lies flat on the ground and reaches as far out as the whole heap).
    /// </summary>
    private Mesh Scrap(Mesh original)
    {
        if (_scrap is { } made && made.Source == original)
            return made.Scrap;
        if (original is not ArrayMesh mesh)
            return original;
        var scrap = new ArrayMesh();
        var bounds = mesh.GetAabb();
        var reach = new[] { bounds.Position, bounds.End }.Max(v => Mathf.Max(Mathf.Abs(v.X), Mathf.Abs(v.Z)));
        for (var s = 0; s < mesh.GetSurfaceCount(); s++)
        {
            var material = mesh.SurfaceGetMaterial(s);
            if (material?.GetMeta("texture", "").AsString() == "blast_bt.bmp")
                continue;
            var arrays = mesh.SurfaceGetArrays(s);
            if (WithoutGroundPatch(arrays, reach) is { } trimmed)
                arrays[(int)Mesh.ArrayType.Index] = trimmed;
            scrap.AddSurfaceFromArrays(mesh.SurfaceGetPrimitiveType(s), arrays);
            scrap.SurfaceSetMaterial(scrap.GetSurfaceCount() - 1, material);
        }
        _scrap = (original, scrap);
        return scrap;
    }

    /// <summary>
    /// A surface's triangles without the piece of it (the triangles joined by shared corners) that lies flat on the ground,
    /// under 30 cm high, and reaches out nine tenths of <paramref name="reach"/> or more; null when it has none.
    /// </summary>
    private static int[]? WithoutGroundPatch(Godot.Collections.Array arrays, float reach)
    {
        var vertices = arrays[(int)Mesh.ArrayType.Vertex].AsVector3Array();
        var indices = arrays[(int)Mesh.ArrayType.Index].AsInt32Array();
        if (indices.Length == 0)
            return null;
        // Corners at the same place (to the millimetre) are one, whatever their texture coordinates.
        var places = new Dictionary<(int, int, int), int>();
        var corner = vertices.Select(v => (Mathf.RoundToInt(v.X * 1000), Mathf.RoundToInt(v.Y * 1000), Mathf.RoundToInt(v.Z * 1000)))
            .Select(key => places.TryGetValue(key, out var id) ? id : places[key] = places.Count).ToArray();
        var root = Enumerable.Range(0, places.Count).ToArray();
        int Find(int x)
        {
            while (root[x] != x)
                x = root[x] = root[root[x]];
            return x;
        }
        for (var t = 0; t + 2 < indices.Length; t += 3)
            for (var k = 0; k < 2; k++)
                root[Find(corner[indices[t + k]])] = Find(corner[indices[t + k + 1]]);
        var patches = Enumerable.Range(0, indices.Length / 3).GroupBy(t => Find(corner[indices[t * 3]]));
        var flat = patches.FirstOrDefault(piece =>
        {
            var points = piece.SelectMany(t => new[] { vertices[indices[t * 3]], vertices[indices[t * 3 + 1]], vertices[indices[t * 3 + 2]] }).ToList();
            return points.Max(v => v.Y) - points.Min(v => v.Y) < 0.3f && points.Max(v => new Vector2(v.X, v.Z).Length()) >= reach * 0.9f;
        });
        if (flat is null)
            return null;
        var dropped = flat.ToHashSet();
        return Enumerable.Range(0, indices.Length / 3).Where(t => !dropped.Contains(t)).SelectMany(t => indices[(t * 3)..(t * 3 + 3)]).ToArray();
    }

    /// <summary>
    /// Wreckage shows as a heap of dark scrap over the ground it covers, as the original's debris units lay, on fire
    /// for its first minute (MachPhysDebris::startBurning) and smoking until it burns out or is gathered.
    /// </summary>
    private void SyncDebris()
    {
        foreach (var wreck in World.Debris.Where(d => !_debris.ContainsKey(d.Id)))
        {
            var heap = new Node3D { Name = $"Debris{wreck.Id}" };
            var size = wreck.Boundary.Max - wreck.Boundary.Min;
            var spread = Mathf.Clamp(Mathf.Max(size.X, size.Y) * 0.4f, 1.5f, 12);
            var random = new Random(wreck.Id);
            float Between(float low, float high) => low + (float)random.NextDouble() * (high - low);
            var metal = new StandardMaterial3D { AlbedoColor = new Color(0.17f, 0.15f, 0.14f), Metallic = 0.5f, Roughness = 0.75f };
            var charred = new StandardMaterial3D { AlbedoColor = new Color(0.07f, 0.06f, 0.06f), Roughness = 0.95f };
            // The original's own wreck (the debris exemplar, exported as fx/debris), as it lay: one unit at the
            // middle, turned at random, its own size whatever burnt there (MachPhysDebris); without it, a heap of scrap.
            if (_assets.EffectMesh("debris") is { } original)
                heap.AddChild(new MeshInstance3D
                {
                    Mesh = Scrap(original),
                    Position = ActorView.World(wreck.Position),
                    Rotation = new Vector3(0, Between(0, Mathf.Tau), 0),
                });
            for (var i = _assets.EffectMesh("debris") is null ? Math.Clamp(4 + wreck.Quantity / 25, 4, 14) : 0; i > 0; i--)
            {
                var angle = Between(0, Mathf.Tau);
                var at = wreck.Position + new System.Numerics.Vector2(MathF.Cos(angle), MathF.Sin(angle)) * Between(0, spread);
                var piece = Between(0.3f, 0.7f) * spread;
                heap.AddChild(new MeshInstance3D
                {
                    Mesh = new BoxMesh { Size = new Vector3(piece, piece * Between(0.2f, 0.5f), piece * Between(0.4f, 1)) },
                    MaterialOverride = i % 3 == 0 ? charred : metal,
                    Position = ActorView.World(at) + Vector3.Up * piece * 0.1f,
                    Rotation = new Vector3(Between(-0.5f, 0.5f), Between(0, Mathf.Tau), Between(-0.5f, 0.5f)),
                });
            }
            var middle = ActorView.World(wreck.Position);
            var fire = Effects.DamageFire(spread * 0.8f, spread);
            fire.Position = middle + Vector3.Up * 0.3f;
            fire.Emitting = World.Time - wreck.CreatedAt < GameWorld.DebrisBurnTime;
            heap.AddChild(fire);
            var smoke = Effects.Plume(4, 3, spread * 3, spread * 1.2f, new Color(0.1f, 0.1f, 0.1f, 0.7f));
            smoke.Position = middle + Vector3.Up;
            heap.AddChild(smoke);
            AddChild(heap);
            var crackle = _audio.Loop("Crackle");
            fire.AddChild(crackle.Player);
            if (fire.Emitting)
                crackle.Play("SID_FIRE");
            _debris[wreck.Id] = (heap, fire, crackle);
        }
        foreach (var (id, (view, fire, crackle)) in _debris.ToList())
        {
            if (World.FindDebris(id) is not { } wreck)
            {
                view.QueueFree();
                _debris.Remove(id);
            }
            else if (fire.Emitting && World.Time - wreck.CreatedAt >= GameWorld.DebrisBurnTime)
            {
                fire.Emitting = false;
                crackle.Play(null);
            }
        }
    }

    // The land mines on the ground, by mine.
    private readonly Dictionary<int, Node3D> _mines = [];

    /// <summary>
    /// Land mines lie where the spies left them, seen by everyone (MachPhysLandMine): the original's model when it
    /// is exported (fx/lmine), otherwise a small dark plate with a red light.
    /// </summary>
    private void SyncLandMines()
    {
        foreach (var mine in World.LandMines.Where(m => !_mines.ContainsKey(m.Id)))
        {
            Node3D view;
            if (_assets.EffectMesh("lmine") is { } mesh)
                view = new MeshInstance3D { Mesh = mesh, Name = $"Mine{mine.Id}" };
            else
            {
                view = new MeshInstance3D
                {
                    Name = $"Mine{mine.Id}",
                    Mesh = new CylinderMesh { TopRadius = 0.45f, BottomRadius = 0.55f, Height = 0.18f },
                    MaterialOverride = new StandardMaterial3D { AlbedoColor = new Color(0.12f, 0.12f, 0.11f), Metallic = 0.6f, Roughness = 0.5f },
                };
                view.AddChild(new MeshInstance3D
                {
                    Mesh = new SphereMesh { Radius = 0.08f, Height = 0.16f },
                    Position = Vector3.Up * 0.1f,
                    MaterialOverride = new StandardMaterial3D { AlbedoColor = new Color(1, 0.15f, 0.1f), EmissionEnabled = true, Emission = new Color(1, 0.1f, 0.05f), EmissionEnergyMultiplier = 2 },
                });
            }
            view.Position = ActorView.World(mine.Position) + Vector3.Up * 0.05f;
            AddChild(view);
            _mines[mine.Id] = view;
        }
        foreach (var id in _mines.Keys.Where(id => !World.LandMines.Exists(m => m.Id == id)).ToList())
        {
            _mines[id].QueueFree();
            _mines.Remove(id);
        }
    }

    /// <summary>The wreck the cursor's ray meets before anything else, if any.</summary>
    private DebrisState? DebrisAt(Vector2 screen)
    {
        if (Fog?.Blind == true)
            return null;
        var camera = GetViewport().GetCamera3D();
        var (from, direction) = (camera.ProjectRayOrigin(screen), camera.ProjectRayNormal(screen));
        var nearest = HeightField.Current?.Hit(from, direction) is { } ground ? from.DistanceTo(ground) + 1 : camera.Far;
        DebrisState? best = null;
        foreach (var (id, (view, _, _)) in _debris)
        {
            if (ActorView.PartsHit(view, from, direction) is { } distance && distance < nearest)
            {
                nearest = distance;
                best = World.FindDebris(id);
            }
        }
        return best;
    }

    private readonly List<int> _selection = [];
    private double _accumulator;

    // The tick the world should have reached by the clock, and how far behind it may fall before it gives up on
    // catching the time back (after a long wait it just carries on).
    private long _clockTick;
    private const int MaxCatchUp = 10;

    private ClassicAssets _assets = null!;
    private CameraRig _rig = null!;
    private Hud _hud = null!;
    private Effects _effects = null!;
    private SupportEffects _support = null!;

    // How much ore each machine carried at the last tick, to see transporters load and unload.
    private readonly Dictionary<int, int> _oreCarried = [];

    // Where each tracked or wheeled machine left its last tread mark.
    private readonly Dictionary<int, Vector3> _lastMark = [];

    // Actors destroyed this tick, whose views are blown apart rather than removed.
    private readonly HashSet<int> _destroyed = [];
    private readonly HashSet<int> _vaporised = [];
    private readonly HashSet<int> _swallowed = [];
    private GameAudio _audio = null!;
    private PlanetLook _planetLook = null!;
    private FirstPersonScreen _screen = null!;

    // Drag selection
    private Vector2? _dragStart;

    // Building placement
    private (string Type, string? SubType, int Level)? _placing;
    private int _placingOrientation;
    private Ghost? _ghost;

    // Area weapons going off, drawn as growing spheres
    private readonly Dictionary<Blast, MeshInstance3D> _blastViews = [];
    private readonly HashSet<Blast> _groundBlasts = [];

    // First person
    private Machine? _driven;
    private Camera3D _firstPersonCamera = null!;
    private float _lookPitch;

    public GameWorld World { get; private set; } = null!;

    /// <summary>After each tick of the world, whatever the frame rate (a film gives its orders here).</summary>
    public event Action? Ticked;

    /// <summary>The game's sounds (interface sounds included).</summary>
    public GameAudio Audio => _audio;

    /// <summary>The player's fog of war; null when watching a replay.</summary>
    public FogOfWar? Fog { get; private set; }
    public IReadOnlyList<int> Selection => _selection;
    public bool Paused { get; set; }

    /// <summary>Gives the player's command to the world (in multiplayer: to every player's world, same tick).</summary>
    public void Issue(Command command)
    {
        if (!Watching)
            _session.Queue(command);
    }

    /// <summary>
    /// Gives machines (or buildings) an order the player has finished choosing, with the original's click for it:
    /// MachGuiCommand::apply played taskmach.wav each time a command went out.
    /// </summary>
    /// <param name="answer">The report that answers it, in place of what its kind of command answers.</param>
    public void Order(Command command, string? answer = null)
    {
        if (RefusesOrders())
            return;
        Issue(ThroughCommander(command));
        if (!Watching)
        {
            _audio.PlayGui("gui/sounds/taskmach.wav");
            if (answer is not null)
                _audio.Say(answer);
            else
                Answer(command);
        }
    }

    /// <summary>The first of the machines given an order answers as its command in the original did (machgui's cmd*.cpp).</summary>
    private void Answer(Command command)
    {
        void First(IEnumerable<int> ids, string report)
        {
            if (ids.Select(World.Find<Machine>).OfType<Machine>().FirstOrDefault() is { } first && SoundTable.VoiceOf(first) is { } voice)
                _audio.Say($"VID_{voice}_{report}", speaker: first.Id);
        }
        void Plain(IReadOnlyList<int> ids, string mail)
        {
            if (ids.Count > 0)
                _audio.Say(mail);
        }
        switch (command)
        {
            case MoveCommand c: First(c.Machines, "MOVING"); break;
            case FollowCommand c: First(c.Machines, "MOVING"); break;
            case AttackMoveCommand c: First(c.Machines, "MOVING"); break;
            case AttackCommand c: First(c.Machines, "TARGET_ENEMY"); break;
            case HealCommand c: First(c.Machines, "HEAL_TARGET"); break;
            case PatrolCommand c: First(c.Machines, "TASKED"); break;
            case StandGroundCommand c: First(c.Machines, "TASKED"); break;
            case RefillLandMinesCommand c: First(c.Spies, "TASKED"); break;
            case RecycleCommand c: First(c.Machines, "RECYCLE"); break;
            case SelfDestructCommand c: First(c.Actors, "SELF_DESTRUCT"); break;
            case ConstructCommand c: Plain(c.Constructors, "VID_DOZER_MOVE_TO_SITE"); break;
            case RepairCommand c: Plain(c.Constructors, "VID_DOZER_MOVE_TO_SITE"); break;
            case CaptureCommand c: Plain(c.Constructors, "VID_DOZER_MOVE_TO_SITE"); break;
            case DeconstructCommand c: Plain(c.Constructors, "VID_DOZER_MOVE_TO_SITE"); break;
            case LocateCommand c: Plain(c.Locators, "VID_GEO_LOCATING"); break;
            case DropLandMinesCommand c: Plain(c.Spies, "VID_SPY_TASKED_LAY_MINE"); break;
            case DeployCommand c: Plain(c.Apcs, "VID_APC_MOVING_TO_DEPLOY_POINT"); break;
            case ScavengeCommand c: Plain(c.Scavengers, "VID_RESOURCE_CARRIER_SCAVENGING"); break;
            case EnterLabCommand c when c.Technicians.Select(World.Find<Machine>).Any(m => m?.IsSpy == true):
                Plain(c.Technicians, "VID_SPY_TASKED_INFLITRATE");
                break;
            case EnterLabCommand c: First(c.Technicians, "MOVING"); break;
            // A carrier already on a route only says it heard (MachGuiTransportCommand::doApply).
            case TransportCommand c when c.Carriers.Select(World.Find<Machine>).FirstOrDefault()?.Order is TransportOrder:
                First(c.Carriers, "TASKED");
                break;
            case TransportCommand c: Plain(c.Carriers, "VID_RESOURCE_CARRIER_TRANSPORTING"); break;
        }
    }

    /// <summary>
    /// While a game on this machine is paused, no orders go out: the original refused the command with clickbad.wav
    /// (MachInGameScreen::activeCommand while the sim was suspended).
    /// </summary>
    public bool RefusesOrders()
    {
        // Online, orders given while the world catches up or is not back in the match would go nowhere (P2 design §5.4).
        if (Online && HeroHeld)
        {
            _audio.PlayGui("gui/sounds/clickbad.wav");
            HeldNote("No orders until your game is back in the match");
            return true;
        }
        if (!Paused || Online || Watching)
            return false;
        _audio.PlayGui("gui/sounds/clickbad.wav");
        return true;
    }

    // When the player was last told that their game is not back in the match yet, so that clicks do not repeat it.
    private double _heldNoteAt = double.MinValue;

    /// <summary>Why the player's order or first person is refused while their world is held, once in a few seconds.</summary>
    private void HeldNote(string text)
    {
        var now = Time.GetTicksMsec() / 1000.0;
        if (now - _heldNoteAt < 4)
            return;
        _heldNoteAt = now;
        _hud.Message(Lang.T(text));
    }

    /// <summary>A replay: the player watches and cannot give orders.</summary>
    public bool Watching => MatchRequest.Current.Replay is not null;

    public bool Online => MatchRequest.Current.Network is not null;

    private LockstepSession _session = null!;
    private int _seed;
    private double _waitingFor;
    private bool _replaySaved;
    private bool _musicEnded;

    /// <summary>The track sceninfo.dat names for a scenario (its MUSIC), if any.</summary>
    private static int? ScenarioMusic(string scenario)
    {
        var catalogue = System.IO.Path.Combine(Paths.OriginalData, "sceninfo.dat");
        return File.Exists(catalogue)
            ? ScenarioCatalogueParser.Load(catalogue).AllScenarios.FirstOrDefault(s => s.Name.Equals(scenario, StringComparison.OrdinalIgnoreCase))?.Music
            : null;
    }

    public override void _Ready()
    {
        GroundBlast.Onlooker = false;
        if (PerfLog.Create() is { } perf)
            AddChild(perf);
        if (HitchLog.Create() is { } hitches)
            AddChild(hitches);
        var request = MatchRequest.Current;
        SetUpStoryLook(request);
        var data = Paths.Data;
        // A film plays the same battle each time it is recorded.
        _seed = request.Seed ?? (Cinematic.Asked is not null ? 1 : (int)(Time.GetUnixTimeFromSystem() % int.MaxValue));
        // The world is built from exactly the players the match records, in their order (a replay or save from its rows).
        World = MatchSetup.Create(data, request.Scenario, request.Planet, request.Players, _seed, request.Options);
        // A story's saved game: the world as it stood then.
        if (request.Saved is { State: not null } savedStory)
            request = PutBack(request, savedStory);
        // What the story's saves name rather than write is worked out here, behind the loading screen.
        else if (World.Story is not null)
            WorldState.Prepare(World);
        // The searches the next tick's commands need run between the ticks, on other threads, not in the tick's frame.
        World.Nav.Ahead = true;
        GiftForChecks();

        // Every match runs through lockstep: alone with one tick of input delay, or played back from a replay, in turn mode,
        // where the session waits for the world's people (a person of a match on this computer alone who is not at it is away
        // from the start); online in bundle mode, where a tick runs once the relay's bundle for it is in and nobody is waited
        // for (P2 design §4.1), the delay the relay's as its newest bundle says.
        _session = request.Replay?.Playback(World)
            ?? request.Saved?.Resume(World, request.Me)
            ?? (request.Network is { } network
                ? new LockstepSession(World, request.Me, network.InputDelay, mode: SessionMode.Bundles)
                : new LockstepSession(World, request.Me, 1, firstLocalTurn: request.ResumeFrom));
        foreach (var away in request.AwayFromStart)
            _session.Receive(new PlayerLeft(away, 0));
        if (request.Network is not null)
        {
            _session.Outgoing += NetLink.Send;
            _session.PresenceApplied += Applied;
            _session.Gap += Gapped;
            _session.Landed += Landed;
            GD.Print($"net: bundle mode, delay {_session.InputDelay}");
        }

        // A rebuild of the match goes on with the models and materials the scene before it had loaded: its warm-up then finds
        // them loaded and their pipelines built.
        _assets = request.Rebuild is not null && _rebuildAssets is { } kept ? kept : new ClassicAssets(Paths.Root);
        _rebuildAssets = null;
        ClassicGui.Use(_assets.GameFolder);
        var map = _assets.PlanetMap(request.Planet);
        var surface = World.Planet.Surface;
        HeightField.Current = _assets.PlanetHeights(request.Planet) is { } heights
            ? HeightField.FromExport(heights, surface.Width, surface.Depth)
            : World.Deck is { Grounds.Count: > 0 } uneven ? HeightField.FromDeck(uneven) : new HeightField(surface);
        // How much sky each point of the painted ground sees, in the remake's light (SkyView).
        SkyView.Bake(GraphicsSettings.Lighting && GraphicsSettings.Terrain == TerrainLook.Painted ? HeightField.Current : null);
        // The simulation stops shots at the same ground, from the same game copy. A match played together, watched
        // or carried on uses the ground it was played with (MatchInfo.Terrain): online, every player's alike or none.
        var recorded = request.Replay?.Match ?? request.Saved?.Match ?? request.Network;
        if (_assets.PlanetHeights(request.Planet) is { } ground && TerrainHeights.FromExport(ground) is var terrain
            && (recorded is null || recorded.Terrain == terrain.Fingerprint()))
            World.Terrain = terrain;
        var groundMissing = recorded?.Terrain is { } needed && World.Terrain?.Fingerprint() != needed;
        // A saved game: the world plays its recording through to where it was saved before anything is shown.
        if (request.Saved is { } saved)
        {
            while (World.Tick < saved.Ticks && _session.TryStep())
            {
            }
            _wiredCounted = World.Wired is { Phase: Machines.Sim.Survival.WiredPhase.Ended };
            if (_scriptLoaded)
                GD.Print($"hangar: caught up with the save at tick {World.Tick}, checksum {World.Checksum():x16}");
        }
        // The ground's and the grass's shaders read the weather's values (wind, wetness): they must exist first.
        Weather.EnsureGlobals();
        AddChild(BuildGround(request, map));
        if (data.LoadScenario(request.Scenario).Artefacts is { } artefacts)
            AddChild(Artefacts(_artefactSection = artefacts));
        ShowPutBack();
        AddLighting();
        // The weather follows what the camera looks at (or the camera, driving), and its own time is the match's.
        // Act 1's first night blows a sandstorm while its director keeps the flag up, dying down as the dawn runs on.
        Weather.Asked = () => World.Story?.Flags.Contains(Machines.Sim.Story.Act1.Storm) == true ? 0.7f * Machines.Sim.Story.Act1.StormLeft(World) : null;
        if (Weather.Create(request.Planet, _seed, () => World.Time, () => _driven is not null ? _firstPersonCamera.GlobalPosition : _rig.GlobalPosition,
                () => _driven is not null ? 30 : _rig.Distance) is { } weather)
            AddChild(weather);

        _effects = new Effects { Name = "Effects" };
        AddChild(_effects);
        _support = SupportEffects.Create(_assets);
        AddChild(_support);
        _audio = GameAudio.Create(_assets.GameFolder);
        _projectiles = ProjectileViews.Create(World, _assets, id => _views.GetValueOrDefault(id), _effects, _audio, BarrelOf);
        AddChild(_projectiles);

        _rig = new CameraRig { Name = "CameraRig" };
        AddChild(_rig);
        var start = data.LoadScenario(request.Scenario).Race(Player)?.Camera;
        _rig.Setup(start is null ? new Vector3(400, 0, 400) : new Vector3(start.Position.X, 0, start.Position.Y),
            new Vector2(World.Planet.Surface.Width, World.Planet.Surface.Depth));
        // In a match of the original's kind the zenith camera keeps to its heights and its view to the planet.
        _rig.Confined = World.Wired is null && World.Battle is null && Cinematic.Asked is null;
        _rig.LandBeyond = _assets.HasPlanetTiles(request.Planet) && Borderland.Around(request.Planet);
        // A scenario may start in the ground camera (MachCameras::initialise).
        if (start?.Type == "GROUND")
            UseZenithCamera(false);
        _startView = _rig.Snapshot;

        // The machine being driven sits on its own render layer, which this camera leaves out.
        _firstPersonCamera = new Camera3D { Far = 3000, Near = 0.1f, Fov = 70, Name = "FirstPersonCamera", CullMask = ~ActorView.DrivenLayer & 0xFFFFF };
        AddChild(_firstPersonCamera);

        AddChild(_audio);
        if (data.LoadScenario(request.Scenario).Artefacts is { } humming)
            ArtefactHums(humming);
        // A film gets its music afterwards (tools/cinematic/render.sh); a story has its own (StoryAudio). A battle plays the
        // remake's tracks marked for it.
        if (Cinematic.Asked is null && World.Story is null)
            Music.Match(this, ScenarioMusic(request.Scenario), battle: request.Options.IsBattle);
        SetUpStoryAudio();

        _screen = FirstPersonScreen.Create(_planetLook, _assets.Texture("models/texture4/static.bmp"));
        AddChild(_screen);
        _hud = new Hud(this, map);
        AddChild(_hud);
        SetUpRun();
        if (groundMissing)
            _hud.Message("This match was played on the classic export's ground, which this game copy lacks: it will not play out the same");
        _cursor = new ClassicCursor { Name = "Cursor" };
        AddChild(_cursor);
        MapTour.Begin(this);

        // The fog of war is the player's: a replay shows everything. Automated screenshots look anywhere, so
        // they leave it out unless MACHINES_FOG=1 asks for it.
        var screenshot = System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT") is { Length: > 0 };
        // The story has none, whatever its options say: its decks are known ground, and its HUD has the motion tracker.
        if (!Watching && Cinematic.Asked is null && World.Options.FogOfWar && World.Story is null && (!(screenshot || MapTour.Asked) || System.Environment.GetEnvironmentVariable("MACHINES_FOG") == "1"))
        {
            // The original uncovered and tested its map image, one pixel at a time.
            Fog = new FogOfWar(World, Player, map is null ? 6 : surface.Width / map.GetWidth());
            AddChild(Fog);
        }

        SyncViews();
        if (!_assets.HasClassicModels)
            _hud.Message("No classic models found (see tools/classic-export); showing simple shapes.");

        // A film hides the panel and films the match with its own camera; a match shows the film look the options ask for.
        if (Cinematic.Asked is not null)
        {
            _hud.Visible = false;
            if (_hud.Captions is { } captions)
                captions.Visible = false;
            var film = new Cinematic(World, id => _views.GetValueOrDefault(id), _projectiles.ViewOf, _rig) { Models = SceneModel, Heroes = (chassis, weapons, race) => HeroRig.Compose(_assets, race, chassis, weapons) is { } rig ? RigView.Create(rig) : null };
            Ticked += film.OnTick;
            AddChild(film);
        }
        else
        {
            _filmLook = new FilmLook();
            AddChild(_filmLook);
            _filmLook.Match();
        }

        // Everything the match may show is loaded and drawn once before it begins, so nothing stutters the first time.
        _warmup = Warmup.Create(World, _assets, _audio, _rig.Position, _screen);
        if (_warmup is not null)
            AddChild(_warmup);
        else
            HitchLog.Playing = true;
        // Its model is loaded by then.
        if (World.Options.HasDemon && World.Wired is null && World.Story is null)
            AddChild(new OwnPictures(_assets, World.Races.Keys.Select(Look), () => !Warming));
    }

    private Warmup? _warmup;

    // The loaded models and materials a scene hands to the scene that rebuilds its match (Rebuild), taken by that one.
    private static ClassicAssets? _rebuildAssets;

    /// <summary>Whether the match is still being readied (<see cref="Warmup"/>): it stands still meanwhile, behind the loading screen.</summary>
    public bool Warming => _warmup is { Done: false };

    /// <summary>Whether the match is still hidden: while it is readied and its first frames (<see cref="Warmup"/>).</summary>
    public bool Hidden => _warmup is { Shown: false };

    private FilmLook? _filmLook;
    private ProjectileViews _projectiles = null!;

    // The driver's focus so far, metres from its camera (0 until the first look), and how far it looks for something to focus on.
    private float _focusNow;
    private const float FocusReach = 800;

    /// <summary>
    /// The options' film look and depth of field on the camera in use: the strategy camera sharp around the ground it
    /// looks at, the driver's view sharp on what its crosshair rests on and blurred behind it (user 2026-12-18: "dass man
    /// immer das Ziel, was man anvisiert, scharf sieht").
    /// </summary>
    private void ShowFilmLook()
    {
        if (_filmLook is null)
            return;
        _filmLook.Visible = GameOptions.FilmLook;
        var blur = (float)GameOptions.DepthOfField;
        if (_driven is not null)
        {
            if (blur > 0)
            {
                // The point under the crosshair (a model, a wall or the ground, else far off in the air); the focus follows it
                // quickly but not in one frame, so a sweep across near and far ground does not flicker.
                var (point, _) = SightAt(GunSightAt, FocusReach);
                var wanted = Mathf.Clamp(_firstPersonCamera.GlobalPosition.DistanceTo(point), 2, FocusReach);
                _focusNow = _focusNow <= 0 ? wanted : Mathf.Lerp(_focusNow, wanted, 1 - Mathf.Exp(-10 * (float)GetProcessDeltaTime()));
            }
            FilmLook.Focus(_firstPersonCamera, _focusNow > 0 ? _focusNow : 45, blur, near: false, behind: true);
        }
        else
            FilmLook.Focus(_rig.Camera, _rig.Distance, blur);
    }

    /// <summary>Sun, sky and fog from the planet's .env file, following the game clock.</summary>
    /// <summary>
    /// The scenery and destructible objects the scenario sets on the planet (ARTEFACTS: trees, rocks, wrecks,
    /// ruins), each at its place and turned as the scenario says, standing on the ground. Each one's model is kept
    /// by its place in the list (<see cref="_artefactModels"/>), so the active ones vanish when they are destroyed.
    /// </summary>
    private Node3D Artefacts(ArtefactSection section)
    {
        if (World.Deck is not null)
            return DeckArtefacts(section);
        var root = new Node3D { Name = "Artefacts" };
        // The remake's own maps may have no models file and set the story's props instead (Props: a wreck, ruins ...).
        var models = section.ModelsPath ?? "";
        Vector3 At(Vector2 position, float z) => new(position.X, HeightField.Current?.At(position.X, position.Y) ?? z, position.Y);
        var placements = section.Placements.Select((placement, index) => (Placement: placement, Index: index)).ToList();
        if (GraphicsSettings.Scenery)
        {
            // The remake's trees and rocks stand in for the original's (Scenery); the rest keeps its model.
            var (scenery, left) = Scenery.Place(placements, p =>
                (p.Placement.TypeName, At(new Vector2(p.Placement.Position.X, p.Placement.Position.Y), p.Placement.Position.Z),
                    p.Placement.Orientation, _assets.ArtefactMesh(models, p.Placement.TypeName)));
            root.AddChild(scenery);
            // Scenery adds one model for each placement it took, in order.
            foreach (var (taken, model) in placements.Except(left).Zip(scenery.GetChildren().OfType<Node3D>()))
                _artefactModels[taken.Index] = model;
            placements = left;
        }
        foreach (var (placement, index) in placements)
        {
            // One of the original's rocks at a size of the map's own (hrock1@block on the arena): as large as what it blocks.
            if (models.Length > 0 && placement.TypeName.IndexOf('@') is > 0 and var sized && _assets.ArtefactMesh(models, placement.TypeName[..sized]) is { } rock
                && Scenery.SizeOf(section.Types.FirstOrDefault(t => t.Name == placement.TypeName)) is { } box)
            {
                var ground = At(new Vector2(placement.Position.X, placement.Position.Y), placement.Position.Z);
                root.AddChild(_artefactModels[index] = Scenery.Sized(placement.TypeName[..sized], rock,
                    ground with { Y = Mathf.Min(ground.Y, placement.Position.Z) }, placement.Orientation, box, MatchRequest.Current.Planet));
                continue;
            }
            if (models.Length == 0 || _assets.ArtefactMesh(models, placement.TypeName) is not { } mesh)
            {
                // A story prop of the artefact's name, set on the ground as a deck sets its own (Props.Artefact); or a
                // lasting effect (smoke, fire, gloom), at the height the scenario gives (Effects.MapEffect).
                var type = section.Types.FirstOrDefault(t => t.Name == placement.TypeName);
                var ground = At(new Vector2(placement.Position.X, placement.Position.Y), placement.Position.Z);
                // A prop the scenario sets below the ground there is sunk into it (a wreck, debris half in the sand).
                if (Props.Artefact(type, placement, ground with { Y = Mathf.Min(ground.Y, placement.Position.Z) }) is { } prop)
                {
                    // A relic of a seeding centuries old (name@old, act 1's graveyard) is faded and dusted.
                    if (placement.TypeName.EndsWith("@old", StringComparison.Ordinal))
                        Weathered(prop);
                    // Out on the plain a prop stands in the sand, not on it (user 2026-12-15: the crates looked pasted in).
                    if (prop.MaterialOverlay is null && placement.TypeName != "barricade")
                    {
                        prop.Position += Vector3.Down * Props.SandSink;
                        // Crates thrown out of the ship lie tipped, each its own way, and so does its wreckage.
                        if (placement.TypeName.StartsWith("crate_", StringComparison.Ordinal))
                            Props.Tip(prop, ground, 5, 16);
                        else if (Props.Wreckage(placement.TypeName, ground) is not null)
                            Props.Tip(prop, ground, 3, 10, sinkShare: 0.2f);
                        // In a hollow of its own, with a low wall of sand round it.
                        if (SandRim.Around(prop, ground.Y) is { } rim)
                            root.AddChild(rim);
                    }
                    root.AddChild(prop);
                    _artefactModels[index] = prop;
                }
                else if (Effects.MapEffect(placement.TypeName, ground with { Y = Mathf.Max(ground.Y, placement.Position.Z) }) is { } effect)
                    root.AddChild(effect);
                // An old machine of the original's lying dead, half sunk (relic@<kind>, act 1's graveyard: Game.StoryAct1.Graveyard).
                else if (Relic(placement, ground with { Y = Mathf.Min(ground.Y, placement.Position.Z) }) is { } relic)
                {
                    root.AddChild(relic);
                    _artefactModels[index] = relic;
                }
                continue;
            }
            var at = At(new Vector2(placement.Position.X, placement.Position.Y), placement.Position.Z);
            var model = new MeshInstance3D
            {
                Name = placement.TypeName,
                Mesh = mesh,
                Transform = new Transform3D(new Basis(Vector3.Up, -Mathf.DegToRad(placement.Orientation)), at),
                // The red moons' lava pools glow and creep in the remake, as the lava on the ground does.
                MaterialOverride = GraphicsSettings.Scenery && placement.TypeName.Equals("lava", StringComparison.OrdinalIgnoreCase) ? Scenery.Lava() : null,
            };
            if (PlanetLook.PaintedShadows && _assets.ArtefactShadow(models, placement.TypeName) is { } plate)
                model.AddChild(new MeshInstance3D { Mesh = plate, Name = "Shadow", MaterialOverride = PlanetLook.ShadowPlate, CastShadow = GeometryInstance3D.ShadowCastingSetting.Off });
            // The green planets' waterfall: its still see-through sheets give way to spray where the water lands, the
            // painted ground drawing the falling water and the foam itself (ClassicAssets' water).
            if (GraphicsSettings.Terrain == TerrainLook.Painted && placement.TypeName.Equals("waterfal", StringComparison.OrdinalIgnoreCase))
            {
                model.Mesh = null;
                // The scenario sets it at its own height (the water's), which the ground under it may lie below.
                model.AddChild(Scenery.WaterfallSpray(placement.Position.Z - at.Y));
            }
            root.AddChild(model);
            _artefactModels[index] = model;
        }
        return root;
    }

    // The artefacts' models by their place in the scenario's list (an artefact's id less Artefact.IdBase).
    private readonly Dictionary<int, Node3D> _artefactModels = [];
    private readonly Dictionary<int, ArtefactDamage> _artefactDamage = [];

    /// <summary>The machinery among the artefacts hums for as long as it stands (MachLogArtefacts::newPhysArtefact).</summary>
    private void ArtefactHums(ArtefactSection section)
    {
        foreach (var (index, model) in _artefactModels)
        {
            if (section.Placements[index].TypeName.ToLowerInvariant() is not ("cmain" or "tile22" or "control" or "cool1" or "power" or "contrl" or "shield" or "cdom"))
                continue;
            var hum = _audio.Loop("Hum");
            model.AddChild(hum.Player);
            hum.Play("SID_" + section.Placements[index].TypeName.ToUpperInvariant());
        }
    }

    /// <summary>What is hit and left standing shows it, once the game has its picture of it (MachPhysArtefact::damageLevel).</summary>
    private void SyncArtefacts()
    {
        foreach (var artefact in World.Artefacts)
        {
            if (artefact.HitPoints >= artefact.MaxHitPoints || artefact.IsDead || !_artefactModels.TryGetValue(artefact.Placement, out var model))
                continue;
            if (!_artefactDamage.TryGetValue(artefact.Placement, out var damage))
                _artefactDamage[artefact.Placement] = damage = ArtefactDamage.Create(model, ArtefactBox(model), _assets.EffectMesh("groundsplat"));
            damage.Show(100 * (1 - artefact.HitPoints / (float)artefact.MaxHitPoints));
        }
    }

    private static Aabb ArtefactBox(Node3D model) => model is MeshInstance3D { Mesh: { } mesh } ? mesh.GetAabb()
        : ActorView.MeshBounds(model, Transform3D.Identity) ?? new Aabb(-Vector3.One, Vector3.One * 2);

    /// <summary>
    /// An artefact blows up, in the classic look as a building without pieces of its own does
    /// (MachPhysArtefact::destroy, MachPhysObjectExplosion::explode).
    /// </summary>
    private void BlowUpArtefact(int placement, Node3D model, Vector3 at)
    {
        if (_artefactDamage.Remove(placement, out var damage))
            damage.QueueFree();
        var box = ArtefactBox(model);
        _audio.Play(SoundTable.ExplosionSound(true, box.Size.Length(), Random.Shared.Next(1, 7)), at);
        if (GraphicsSettings.Effects)
        {
            _effects.Destroyed(at, null);
            model.QueueFree();
            return;
        }
        var place = model.GlobalTransform;
        Blowup.Building(place, box, _assets, _effects);
        Blowup.Swell(model, model, _effects, glow: false);
        Blowup.Demolish(place, box, "", _assets, _effects, hot: false);
    }

    /// <summary>
    /// The standing artefact whose model the cursor's ray meets before the ground and anything else, if any: the
    /// attack command can be aimed at it, and the prompt line names it.
    /// </summary>
    private Artefact? ArtefactAt(Vector2 screen)
    {
        if (Fog?.Blind == true)
            return null;
        var camera = GetViewport().GetCamera3D();
        var (from, direction) = (camera.ProjectRayOrigin(screen), camera.ProjectRayNormal(screen));
        var nearest = HeightField.Current?.Hit(from, direction) is { } ground ? from.DistanceTo(ground) + 1 : camera.Far;
        Artefact? best = null;
        foreach (var artefact in World.Artefacts)
        {
            if (!_artefactModels.TryGetValue(artefact.Placement, out var model) || model is not VisualInstance3D shape)
                continue;
            // One put together of several models (a crate wall's crates, Props.CrateWall) has no mesh of its own, and its own
            // box is a point at its foot: it is met on all of them (play test 2026-12-12, P-16: "muss man genau auf eine
            // Stelle zielen, erst dann erscheint das Fadenkreuz-Ziel").
            var own = shape is MeshInstance3D { Mesh: null } ? ActorView.MeshBounds(shape, Transform3D.Identity) ?? shape.GetAabb() : shape.GetAabb();
            var box = shape.GlobalTransform * own;
            if (box.IntersectsSegment(from, from + direction * camera.Far) && from.DistanceTo(box.GetCenter()) < nearest)
            {
                nearest = from.DistanceTo(box.GetCenter());
                best = artefact;
            }
        }
        return best;
    }

    private void AddLighting()
    {
        // For automated checks: MACHINES_CLOCK=<seconds> moves the planet's day on by that much, "noon" to the sun's highest.
        var setting = System.Environment.GetEnvironmentVariable("MACHINES_CLOCK");
        var clock = float.TryParse(setting, System.Globalization.CultureInfo.InvariantCulture, out var c) ? c
            : setting == "noon" ? PlanetLook.Noon(World.Planet.Environment) : 0;
        var planet = MatchRequest.Current.Planet;
        _planetLook = PlanetLook.Create(World.Planet.Environment, planet, () => World.SkyTime + clock, () => _driven is not null ? 0 : _rig?.Distance ?? 160,
            satellite => _assets.PlanetSky(planet, satellite), _assets.PlanetSkyDome(planet), _assets.PlanetSkyline(planet), () => World.Time + clock);
        _planetLook.GroundMap = _assets.PlanetMap(planet);
        _planetLook.Covered = () => HangarShown is not null;
        AddChild(_planetLook);
    }

    // ---- simulation loop ------------------------------------------------------------------------

    public override void _Process(double delta)
    {
        Gamepad.Match = this;
        ReadNetwork();
        if (Warming || _reloading)
            return;
        GarbagePacer.Pace();
        TakeCarry();
        if (_session.Mode == SessionMode.Bundles)
        {
            PlayBundles(delta);
            // A rebuild taken in between: this scene does nothing more, as when it comes at the frame's start.
            if (_reloading)
                return;
            TakeCarriedSelection();
            LeaveWhenTakenOut();
        }
        else if (!Paused && (World.Winner is null ? !MatchOver : !Watching && !MatchOver))
        {
            _accumulator += Math.Min(delta, 0.25);
            while (_accumulator >= GameWorld.Dt)
            {
                // The searches the tick's commands need, made ahead on other threads (NavGrid.SearchAhead), may still be
                // going: the tick waits for them a frame or two, up to three ticks behind, rather than hold the frame up.
                if (World.Nav.AheadRunning && _accumulator < 4 * GameWorld.Dt)
                    break;
                _accumulator -= GameWorld.Dt;
                // The clock: one tick per 50 ms of real time. A world that fell behind it (waiting for a
                // player's turns) catches up a little faster, but never runs ahead of it.
                _clockTick = Math.Max(_clockTick + 1, World.Tick);
                _clockTick = Math.Min(_clockTick, World.Tick + MaxCatchUp);
                UpdateDriving();
                _session.Pump();
                var stepped = 0;
                while (stepped < 3 && World.Tick < _clockTick && TryStep())
                {
                    stepped++;
                    Stepped();
                }
                _waitingFor = stepped > 0 ? 0 : _waitingFor + GameWorld.Dt;
            }
            // Only a person of a match on this computer who is away holds it up (offline the session waits for them).
            if (_waitingFor > 1)
            {
                var names = _session.Waiting().Select(PlayerName);
                _hud.Banner(Lang.T("Waiting for {0}", string.Join(", ", names)));
            }
        }

        if (World.Winner is { } winner && Watching)
            _hud.Banner(Lang.T("{0} wins", Lang.T(Look(winner).ToString())));
        else if (MatchOver && World.Wired is null && ClassicGui.Bitmap(EndPicture) is null)
            _hud.Banner(World.Won(Player) ? "Victory" : "Defeat");
        else if (_session.Mode == SessionMode.Bundles)
            ShowBundleBanner();
        else if (_waitingFor <= 1)
            _hud.Banner(null);
        // A run ends on its own screen, and misc/defeat.bmp has its word in English.
        _hud.Picture(MatchOver && World.Wired is null ? EndPicture : Paused && !Online && _menu is null ? "misc/paused.bmp" : null);
        // Once the match is decided every sound stops; two seconds on the world stands still under the picture of how
        // it ended, and after 19 seconds won, 14 lost or 5 in training, or at Esc or Space, the statistics
        // (MachGuiCtxStatistics) come up over it (MachInGameScreen::gameState); after a campaign mission its film of
        // victory or defeat, then its debriefing.
        if (World.Winner is not null || World.Races[Player].Defeated && !Watching || World.Wired is { Phase: Machines.Sim.Survival.WiredPhase.Ended } || World.Battle is { Over: true }
            || _endedOutOfStep)
        {
            var now = Time.GetTicksMsec() / 1000.0;
            if (_decidedAt is null)
            {
                RecordCampaign();
                RecordWired();
                RecordBattle();
                foreach (var sound in FindChildren("*", nameof(AudioStreamPlayer3D), true, false).OfType<AudioStreamPlayer3D>())
                    sound.Stop();
                _audio.Hush();
            }
            _decidedAt ??= now;
            if (World.Battle is not null)
                RetryBattle(now);
            else
                RetryWired(now);
            var wait = World.Battle is not null ? BattleHold : World.Wired is not null ? WiredHold : Watching || Training ? 5 : World.Won(Player) ? 19 : 14;
            // The cursor is gone while the world stands still (MachInGameScreen::update).
            if (MatchOver && !_statisticsShown && _driven is null)
                Input.MouseMode = Input.MouseModeEnum.Hidden;
            // A chapter lost waits under its death view for the checkpoint's card (StoryHud), online as offline, Esc for the
            // menus; one won goes on to its film (Game.StoryFilm). Neither has the debriefing.
            var storyCard = World.Story is not null && !Watching;
            if (!_statisticsShown && !storyCard && (now - _decidedAt > wait || _endSkipped) && System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT") is not { Length: > 0 } && Cinematic.Asked is null)
            {
                _statisticsShown = true;
                Input.MouseMode = Input.MouseModeEnum.Visible;
                // A run has no winner, so nothing below keeps its recording.
                if (World.Wired is not null)
                    SaveReplay();
                CloseMenu();
                if (Campaign.IsCampaign(MatchRequest.Current) && !Watching)
                    ShowCampaignEnding();
                else
                    OpenMenu(statistics: Watching, debriefing: !Watching);
            }
        }
        // The tunes of victory and defeat come with the picture; a training mission ends without (MachGuiStartupScreens).
        if (!_musicEnded && MatchOver)
        {
            _musicEnded = true;
            // A story's chapter has its own sound (StoryAudio), and its end its film.
            if (!Training && World.Story is null)
                Music.End(this, World.Won(Player));
        }
        // Wired's boss waves: the remake's boss tracks play while a boss stands on the map.
        else if (!_musicEnded && Cinematic.Asked is null)
            Music.Boss(World.Wired is { Phase: Machines.Sim.Survival.WiredPhase.Wave } run && run.Bosses.Any());
        if (World.Winner is not null || World.Battle is { Over: true })
            SaveReplay();

        FollowRun(delta);
        FollowHack();
        FollowDeck(delta);
        FollowCrates();
        UpdateGhost();
        UpdateSightScript(delta);
        UpdateFirstPersonCamera();
        CutsceneIfAsked(delta);
        FollowStoryEnd(delta);
        FollowStoryExit();
        FollowStoryFilm(delta);
        FollowStealth(delta);
        FollowEraser(delta);
        FollowAct1();
        FollowTombSpider();
        FollowStoryFuse();
        FollowStoryTravel();
        FollowStorySaves(delta);
        UpdateTowerMode();
        ShowFilmLook();
        ShowInteriors();
        ShowHealing();
        ShowVirus();
        if (Fog is not null)
        {
            // A cutscene is seen and heard as from inside a machine: the fog of war does not darken it.
            Fog.Update(delta, new NVector2(_rig.Position.X, _rig.Position.Z), _driven is not null || InCutscene);
            _audio.Muted = Fog.Blind;
        }
        UpdateHover();
        UpdateBand();
        _cursor.Kind = CursorKind();
        _hud.Refresh();
        TakeScreenshotIfAsked(delta);
    }

    /// <summary>Steps the world a tick, timed as the frame's "tick" while measuring (<see cref="PerfLog"/>).</summary>
    private bool TryStep()
    {
        if (!PerfLog.On)
            return _session.TryStep();
        var start = System.Diagnostics.Stopwatch.GetTimestamp();
        var stepped = _session.TryStep();
        PerfLog.Add("tick", System.Diagnostics.Stopwatch.GetElapsedTime(start).TotalMilliseconds);
        return stepped;
    }

    /// <summary>What a tick the frame shows was: the player's refusals, the world's events and views, and the automated checks' lines.</summary>
    private void Stepped()
    {
        // Only what this person asked for is refused to them: a teammate's refusals are the teammate's.
        foreach (var rejected in World.Rejected.Where(r => r.Command.Issuer == Me))
        {
            if (rejected.Command is WiredCommand)
                WiredRefused(rejected.Command, rejected.Reason);
            else if (rejected.Command is Machines.Sim.Story.StoryRefitCommand && StoryHangarOpen)
                HangarRefuses(rejected.Reason);
            else
                _hud.Message(rejected.Reason);
        }
        ShowEvents();
        ShowRunEvents();
        ShowStoryEvents();
        SyncBlasts();
        SyncViews();
        Ticked?.Invoke();
        Counted();
    }

    /// <summary>
    /// After every tick, shown or caught up: MACHINES_CHECKSUM_AT=&lt;tick&gt;[,&lt;tick&gt;...] prints the world's checksum at
    /// those ticks; online the world's decision goes to the relay (<see cref="NoteDecision"/>), and with MACHINES_PACE=1 a line
    /// every 100 ticks says where the world stands against the relay's bundles and the clock (P2 design §5.6).
    /// </summary>
    private void Counted()
    {
        if (ChecksumTicks.Contains(World.Tick))
            GD.Print($"checksum at tick {World.Tick}: {World.Checksum():x16}");
        if (_session.Mode != SessionMode.Bundles)
            return;
        GoOutOfStepIfAsked();
        NoteDecision();
        if (Pacing && World.Tick % 100 == 0)
            GD.Print($"pace: tick {World.Tick} head {_session.NewestBundle} utc {DateTimeOffset.UtcNow.ToUnixTimeMilliseconds()} " +
                     $"lag {(_session.Lagging(Me) ? 1 : 0)} away {(_session.Away(Me, World.Tick) ? 1 : 0)}");
    }

    private static readonly HashSet<long> ChecksumTicks = [.. (System.Environment.GetEnvironmentVariable("MACHINES_CHECKSUM_AT") ?? "")
        .Split(',', StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries)
        .Select(t => long.TryParse(t, out var tick) ? tick : -1).Where(t => t >= 0)];

    private static readonly bool Pacing = System.Environment.GetEnvironmentVariable("MACHINES_PACE") == "1";

    // Online (bundle mode): whether the world's being built was told to the relay; whether a rejoin was asked for from this
    // scene (after a gap in the relay's numbering); when the last bundle came, by the frame clock; since when the world is
    // catching up.
    private bool _loadedSent, _rejoinAsked;
    private double _bundleAt;
    private double? _catchingUpSince;

    // Online: the tick at which this world decided the match for everyone (sent once as MatchDecided); the tick the relay
    // says the match was decided at by more than half of the players (MatchEnded); and whether this world reached that tick
    // without deciding it.
    private long? _decidedTick, _matchEnded;
    private bool _endedOutOfStep;

    /// <summary>
    /// Online (bundle mode, P2 design §4.3): with a long backlog of the relay's bundles in hand the frame catches up without
    /// drawing for <see cref="BundlePacer.CatchUpBudget"/> and then sends one turn; otherwise each 50 ms slot of the clock
    /// takes what arrived meanwhile, sends the drive and one turn and runs the bundles <see cref="BundlePacer.TicksForSlot"/>
    /// gives: one while one to three are in hand, more to work a few off. With none in hand the slot passes and no time is
    /// owed, so the world never runs ahead of the relay's beat. A world with a winner stands still two seconds after it, as
    /// offline; a battle's steps on.
    /// </summary>
    private void PlayBundles(double delta)
    {
        SendLoaded();
        if (World.Winner is not null && MatchOver)
            return;
        FillThrottle(delta);
        var budget = World.Winner is null ? BundlePacer.CatchUpBudget(_session.Ready(BundlePacer.LongCatchUp)) : TimeSpan.Zero;
        if (budget > TimeSpan.Zero)
        {
            CatchUp(budget);
            return;
        }
        if (_catchingUpSince is { } since)
        {
            GD.Print($"net: caught up at tick {World.Tick} after {Time.GetTicksMsec() / 1000.0 - since:0.0} s");
            _catchingUpSince = null;
        }
        _accumulator += Math.Min(delta, 0.25);
        while (_accumulator >= GameWorld.Dt)
        {
            _accumulator -= GameWorld.Dt;
            // What came in while the slots before ran: the turn's Held must count the bundles that arrived during a slow tick,
            // or it is sent as if made without a backlog and its turnaround raises everyone's delay (§2.7).
            ReadNetwork();
            if (_reloading)
                return;
            UpdateDriving();
            _session.Pump();
            for (var ticks = BundlePacer.TicksForSlot(_session.Ready(BundlePacer.CatchUpLead)); ticks > 0 && MayStep() && _session.TryStep(); ticks--)
                Stepped();
        }
    }

    /// <summary>
    /// Runs the bundles in hand for <paramref name="budget"/>, without sounds or effects, then sends one turn and draws only
    /// where they end: a world far behind the relay (rejoining, or after a long stall) works its backlog off this way.
    /// </summary>
    private void CatchUp(TimeSpan budget)
    {
        _catchingUpSince ??= Time.GetTicksMsec() / 1000.0;
        var clock = System.Diagnostics.Stopwatch.StartNew();
        while (clock.Elapsed < budget && MayStep() && _session.TryStep())
            Counted();
        _session.Pump();
        _accumulator = 0;
        SyncBlasts();
        SyncViews();
    }

    /// <summary>
    /// Online, once the warm-up is over: the relay is told this world is built (<see cref="MatchLoaded"/>), and the beat waits
    /// for nobody's world once all have said so (P2 design §2.8). Not from a scene that has asked to rejoin already: its world
    /// is about to be built anew, and that one says so.
    /// </summary>
    private void SendLoaded()
    {
        if (_loadedSent || _rejoinAsked)
            return;
        _loadedSent = true;
        _bundleAt = Time.GetTicksMsec() / 1000.0;
        NetLink.Send(new MatchLoaded());
        GD.Print($"net: loaded at tick {World.Tick}, {_session.NewestBundle + 1} bundles in hand");
    }

    /// <summary>
    /// The first time the world decides the match for everyone (a winner, a battle over, a run ended), the tick goes to the
    /// relay (<see cref="MatchDecided"/>), which ends the match once more than half of the players report the same tick. The
    /// player's own defeat decides nothing: a skirmish of three goes on without them.
    /// </summary>
    private void NoteDecision()
    {
        if (_decidedTick is not null || World.Winner is null && World.Battle is not { Over: true } && World.Wired is not { Phase: Machines.Sim.Survival.WiredPhase.Ended })
            return;
        _decidedTick = World.Tick;
        NetLink.Send(new MatchDecided(World.Tick));
        GD.Print($"net: decided at tick {World.Tick}");
    }

    /// <summary>
    /// The relay's word that the match was decided at <paramref name="tick"/> (<see cref="MatchEnded"/>): a world that decided
    /// it there counts the battle now; one that decided it elsewhere does not, and one that reaches the tick undecided had
    /// gone out of step, which it is told on its end screen (P2 design §2.8, §4.4).
    /// </summary>
    private void Ended()
    {
        if (_matchEnded is not { } tick || _endNoted)
            return;
        if (_decidedTick is { } own)
        {
            _endNoted = true;
            if (own == tick)
                RecordBattle();
            else
                GD.Print($"net: decided at {own}, the match at {tick}: not recorded");
        }
        else if (World.Tick >= tick)
        {
            (_endNoted, _endedOutOfStep) = (true, true);
            GD.Print($"net: decided at -, the match at {tick}: not recorded");
        }
    }

    // Whether the relay's end was taken: recorded, or said not to be.
    private bool _endNoted;

    /// <summary>
    /// The large line across the view online, the first that holds (P2 design §4.4, §5.4, §6.3): the end agreed where this world
    /// had not decided it; none once the world has decided the match or met the end the relay agreed; taken out of the match,
    /// and why; the line to the relay lost; the line dropped and no bundle for a second; catching up, under why where the world
    /// is rebuilt, joins late or fell behind; the others still loading; no bundle from the relay for a second; the world rebuilt
    /// or joining and not back yet; fallen too far behind, a bot or someone else playing for the player meanwhile; lagging.
    /// </summary>
    private (string Kind, string Text)? BundleBanner()
    {
        if (_endedOutOfStep && _matchEnded is { } decided)
            return ("out-of-step", Lang.T("The match was decided at tick {0}; your game had gone out of step", decided));
        if (_decidedTick is not null || _matchEnded is { } ended && World.Tick >= ended)
            return null;
        if (_takenOut is { } reason)
            return ("taken-out", Lang.T(reason));
        if (NetLink.Connection is not { Closed: false } connection)
            return ("lost", Lang.T("Connection to the relay lost"));
        var quiet = Time.GetTicksMsec() / 1000.0 - _bundleAt > 1;
        if (connection.Reconnecting && quiet)
            return ("reconnecting", Lang.T("Reconnecting to the relay…"));
        var behind = RebuildBanner() ?? LagBanner();
        if (_catchingUpSince is not null)
        {
            var line = Lang.T("Catching up: tick {0}{1}", World.Tick, Lang.T(" of {0}", _session.NewestBundle + 1));
            return behind is { } why ? ($"{why.Kind}-catching-up", why.Text + "\n" + line) : ("catching-up", line);
        }
        if (World.Tick == 0 && _session.NewestBundle < 0)
            return ("loading", Lang.T("Waiting for the others to load…"));
        return quiet ? ("relay", Lang.T("Waiting for the relay…")) : behind;
    }

    /// <summary>
    /// While this player's world, rebuilt from the relay's log (P2 design §5.4) or joining a battle late (§6.3), has not come
    /// back into the match: why, and who plays for them meanwhile.
    /// </summary>
    private (string Kind, string Text)? RebuildBanner() => !RebuildPending ? null : MatchRequest.Current.Rebuild switch
    {
        ResumeReason.Resync => ("rebuild", Lang.T("Your game went out of step: rebuilding the match ({0} of 3)", Math.Max(1, MatchRequest.Current.Resyncs))),
        ResumeReason.LateJoin => ("joining", Lang.T("A bot drives your hero until you have caught up")),
        _ => ("rejoin", Lang.T(World.Battle is not null ? "Back in the match: a bot drives your hero until you have caught up" : "Back in the match: catching up with the others")),
    };

    /// <summary>
    /// Fallen too far behind, and who plays for this player meanwhile (P2 design §2.6), as the leave that took them out said;
    /// else marked as lagging, with orders coming late. The relay's marks are read from the session, so a reload shows them still.
    /// </summary>
    private (string Kind, string Text)? LagBanner()
    {
        if (_session.Away(Me, World.Tick))
        {
            if (LastLeave(Me) is not { Why: LeaveReason.Lagged })
                return null;
            var players = World.Players;
            var race = players.Contains(Me) ? players.RaceOf(Me) : Player;
            var text = World.Battle is not null ? Lang.T("Your game fell too far behind: a bot drives your hero until it has caught up")
                : World.Wired is not null ? Lang.T("Your game fell too far behind: your hero waits until it has caught up")
                : players.KeeperOf(Me) is { } keeper ? Lang.T("Your game fell too far behind: {0} keeps your machines until it has caught up", PlayerName(keeper))
                : Lang.T("Your game fell too far behind: the computer plays {0} until it has caught up", Lang.T(Look(race).ToString()));
            return ("lag-away", text);
        }
        return _session.Lagging(Me) ? ("lagging", Lang.T("Your game is lagging: your orders arrive late")) : null;
    }

    /// <summary>The newest leave of a player the world has applied, and why they left.</summary>
    private PlayerLeft? LastLeave(PlayerId player) =>
        _session.Presence.OfType<PlayerLeft>().LastOrDefault(left => left.Player == player && left.FromTick <= World.Tick);

    /// <summary>
    /// Online, this player's world is rebuilt from the relay's log or joins late (<see cref="MatchRequest.Rebuild"/>) and has not
    /// come back into the match yet: returned, joined or no longer held (P2 design §5.4).
    /// </summary>
    private bool RebuildPending => MatchRequest.Current.Rebuild is not null && !_rebuildBack && _session.Mode == SessionMode.Bundles;

    // Whether this player came back into the match after the rebuild this scene began with.
    private bool _rebuildBack;

    /// <summary>
    /// Online: this player's hero is not theirs to drive now, or their orders would go nowhere: the world is catching up, or
    /// they are away from it (handed over, rebuilt, joining) or held (P2 design §5.4). The view looks on meanwhile.
    /// </summary>
    public bool HeroHeld => _session.Mode == SessionMode.Bundles && !Watching
        && (_catchingUpSince is not null || RebuildPending || _session.Away(Me, World.Tick));

    /// <summary>Online, whether a player lags as the world stands (the relay's marks): the team list's LAG.</summary>
    public bool Lagging(PlayerId player) => _session.Mode == SessionMode.Bundles && _session.Lagging(player);

    /// <summary>
    /// Shows the online banner (<see cref="BundleBanner"/>). For automated checks, MACHINES_BANNER_SHOTS=&lt;folder&gt;[,&lt;name&gt;]
    /// keeps a picture of each kind of banner the first time it has been drawn over the match, as &lt;name&gt;-banner-&lt;kind&gt;.png,
    /// and says so in the log.
    /// </summary>
    private void ShowBundleBanner()
    {
        TakeMomentShots();
        var banner = BundleBanner();
        _hud.Banner(banner?.Text);
        if (BannerShots is not { Length: > 0 } setting)
            return;
        // Only over the match itself, not the loading screen still fading out above it; the window's picture is of the frame
        // drawn before, so the second frame in a row with the banner has it.
        var kind = Hidden || LoadingScreen.Busy ? null : banner?.Kind;
        _bannerFrames = kind is not null && kind == _bannerKind ? _bannerFrames + 1 : 0;
        _bannerKind = kind;
        if (kind is null || _bannerFrames != 1 || !_bannersShot.Add(kind))
            return;
        var words = setting.Split(',');
        Directory.CreateDirectory(words[0]);
        var file = System.IO.Path.Combine(words[0], $"{(words.Length > 1 ? words[1] : "game")}-banner-{kind}.png");
        GetViewport().GetTexture().GetImage().SavePng(file);
        GD.Print($"net: banner {kind} at tick {World.Tick} pictured: {banner!.Value.Text}");
    }

    private static readonly string? BannerShots = System.Environment.GetEnvironmentVariable("MACHINES_BANNER_SHOTS");
    private readonly HashSet<string> _bannersShot = [];
    private string? _bannerKind;
    private int _bannerFrames;

    private double _runTime;

    /// <summary>
    /// For automated checks: MACHINES_SCREENSHOT=&lt;file.png&gt; saves the window after MACHINES_SCREENSHOT_AFTER
    /// seconds (default 4) and quits. MACHINES_SCREENSHOT_FOCUS=x,y moves the camera there first.
    /// </summary>
    private void TakeScreenshotIfAsked(double delta)
    {
        TakeDeckMapIfAsked(delta);
        ProbeFpsIfAsked(delta);
        FollowHangar();
        ScriptHangar();
        ScriptProving();
        ScriptArenaProving();
        var path = System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT");
        if (string.IsNullOrEmpty(path))
        {
            // The run's own clock goes on in a played run too: the story's fades, blinking lights and lamps go by it.
            _runTime += delta;
            return;
        }
        _rig.EdgePan = false;
        ScriptRefit();
        PlaceStoryTrioIfAsked();
        if (_runTime == 0 && System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT_FOCUS") is { } focus)
        {
            // "-,-,pitch,distance" keeps the camera where it starts.
            var parts = focus.Split(',');
            if (parts[0] != "-")
                _rig.Position = new Vector3(float.Parse(parts[0], System.Globalization.CultureInfo.InvariantCulture), 0,
                    float.Parse(parts[1], System.Globalization.CultureInfo.InvariantCulture));
            if (parts.Length >= 4)
            {
                _rig.Pitch = float.Parse(parts[2], System.Globalization.CultureInfo.InvariantCulture);
                _rig.Distance = float.Parse(parts[3], System.Globalization.CultureInfo.InvariantCulture);
                if (parts.Length >= 5)
                    _rig.Yaw = Mathf.DegToRad(float.Parse(parts[4], System.Globalization.CultureInfo.InvariantCulture));
            }
        }
        // MACHINES_SCREENSHOT_ARTEFACT=0.1: every artefact down to that share of its hit points, the camera on the nearest.
        if (_runTime == 0 && float.TryParse(System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT_ARTEFACT"), System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out var artefactShare))
        {
            foreach (var artefact in World.Artefacts)
                artefact.HitPoints = (int)(artefact.MaxHitPoints * artefactShare);
            var (camera, standing) = (new NVector2(_rig.Position.X, _rig.Position.Z), World.Artefacts.Where(a => !a.IsDead));
            if (standing.MinBy(a => NVector2.Distance(a.Position, camera)) is { } nearest)
                _rig.Position = ActorView.World(nearest.Position);
        }
        if (_runTime == 0 && System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT_BLAST") is { Length: > 0 } blastAt)
        {
            // e.g. "NUCLEAR_MISSILE,800,800": sets the weapon off there at once; "BEE_BOMB,-,-" where the camera looks.
            var parts = blastAt.Split(',');
            var weapon = World.Data.Parm.Weapons.First(w => w.TypeName == parts[0]);
            World.StartBlast(weapon, parts[1] == "-"
                ? new NVector2(_rig.Position.X, _rig.Position.Z)
                : new NVector2(float.Parse(parts[1], System.Globalization.CultureInfo.InvariantCulture),
                    float.Parse(parts[2], System.Globalization.CultureInfo.InvariantCulture)), null);
        }
        // e.g. "AGGRESSOR,ASSASSIN,2,L_PLASMA_RIFLE": puts one of those down at the camera, to drive.
        // "Blue:AGGRESSOR,GRUNT,2,L_BOLTER" puts down an enemy instead, 25 m east (straight ahead), to watch a fight;
        // several go apart with ';'. Two more numbers move it that many metres east and south: "...,L_BOLTER,-10,0".
        foreach (var spawn in _runTime == 0 ? System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT_SPAWN")?.Split(';') ?? [] : [])
        {
            var race = spawn.Split(':') is [var name, _] && Enum.TryParse<Race>(name, out var other) ? other : Player;
            var parts = spawn[(spawn.IndexOf(':') + 1)..].Split(',');
            var at = new NVector2(_rig.Position.X, _rig.Position.Z) + (race == Player ? NVector2.Zero : new NVector2(25, 0));
            if (parts.Length > 5)
                at += new NVector2(float.Parse(parts[4], System.Globalization.CultureInfo.InvariantCulture), float.Parse(parts[5], System.Globalization.CultureInfo.InvariantCulture));
            var spawned = World.AddMachine(race, at, parts[0], parts[1] is "" or "-" ? null : parts[1], int.Parse(parts[2]), parts.Length > 3 && parts[3] is not ("" or "-") ? parts[3] : null);
            // MACHINES_SCREENSHOT_KILL=1 destroys the enemies put down at once, to look at their wrecks.
            if (race != Player && System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT_KILL") == "1")
                spawned.HitPoints = 0;
            SyncViews();
        }
        // MACHINES_SCREENSHOT_HURT=0.08: every machine down to that share of its hit points.
        if (_runTime == 0 && float.TryParse(System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT_HURT"), System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out var hurtShare))
            foreach (var machine in World.Machines)
                machine.HitPoints = Math.Max(1, (int)(machine.MaxHitPoints * hurtShare));
        // MACHINES_SCREENSHOT_RESEARCHED=1: all the player may research is, to look at what a factory offers; with a weapon
        // combo instead of the 1, all but the machines that carry it, to look at them in a lab.
        if (_runTime == 0 && System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT_RESEARCHED") is { Length: > 0 } unresearched)
            World.Races[Player].Researched.UnionWith(World.Races[Player].Available.Where(k => k.WeaponCombo != unresearched));
        // e.g. "HARDWARE_LAB,CIVILIAN,1": a finished building of the player's where it fits nearest the camera, a lab with
        // something to research and the player's technicians going in.
        // several with ';', another race's as "Blue:FACTORY,MILITARY,1", moved that many metres east and south with two more numbers.
        foreach (var order in _runTime == 0 ? System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT_BUILT")?.Split(';') ?? [] : [])
        {
            var owner = order.Split(':') is [var ownerName, _] && Enum.TryParse<Race>(ownerName, out var ownerRace) ? ownerRace : Player;
            var words = order[(order.IndexOf(':') + 1)..].Split(',');
            var (builtType, sub, level, centre) = (words[0], words[1] is "" or "-" ? null : words[1], int.Parse(words[2]), new NVector2(_rig.Position.X, _rig.Position.Z));
            if (words.Length > 4)
                centre += new NVector2(float.Parse(words[3], System.Globalization.CultureInfo.InvariantCulture), float.Parse(words[4], System.Globalization.CultureInfo.InvariantCulture));
            var spot = Enumerable.Range(0, 900).Select(i => centre + new NVector2(i % 30 - 15, i / 30 - 15) * 8)
                .OrderBy(p => NVector2.Distance(p, centre)).First(p => Enumerable.Range(0, 25).All(j => World.Nav.IsFree(p + new NVector2(j % 5 - 2, j / 5 - 2) * 12, crossesWater: false)));
            var built = World.AddConstruction(owner, spot, builtType, sub, level, 0, complete: true);
            SyncViews();
            if (owner != Player)
                continue;
            if (built.IsType("HARDWARE_LAB") && World.Races[Player].Available.FirstOrDefault(k => World.WhyCannotResearch(Player, k, built) is null) is { } item)
                Issue(new ResearchCommand(Player, built.Id, item));
            // MACHINES_SCREENSHOT_QUEUE=5: a factory gets that many of the first machine it offers queued, a lab that
            // much of what it can research, to look at the queue.
            if (int.TryParse(System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT_QUEUE"), out var queued))
            {
                if (built.IsType("FACTORY") && World.Data.FactoryOffer(built.Spec.SubType!, built.Stats.HardwareLevel).FirstOrDefault() is { } offered)
                {
                    World.Races[Player].Researched.Add(offered);
                    for (var i = 0; i < queued; i++)
                        Issue(new BuildMachineCommand(Player, built.Id, offered));
                }
                else if (built.IsType("HARDWARE_LAB"))
                    foreach (var more in World.Races[Player].Available.Where(k => World.WhyCannotResearch(Player, k, built) is null).Skip(1).Take(queued))
                        Issue(new ResearchCommand(Player, built.Id, more));
            }
            if (built.IsType("HARDWARE_LAB"))
                Issue(new EnterLabCommand(Player, World.Machines.Where(m => m.Race == Player && m.Spec.Type == "TECHNICIAN").Select(m => m.Id).ToList(), built.Id));
        }
        // MACHINES_SCREENSHOT_RAZE=4,0.25,9: after 4 s every building has that share of its hit points left, after 9 s none.
        if (System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT_RAZE")?.Split(',') is [var hurtAt, var leftShare, var razeAt])
            foreach (var (when, left) in new[] { (hurtAt, leftShare), (razeAt, "0") })
                if (double.Parse(when, System.Globalization.CultureInfo.InvariantCulture) is var strikes && _runTime < strikes && _runTime + delta >= strikes)
                    foreach (var building in World.Constructions)
                        building.HitPoints = (int)(building.MaxHitPoints * float.Parse(left, System.Globalization.CultureInfo.InvariantCulture));
        // e.g. "punchA,3": every machine with that animation plays it once, 3 s in (after loading), to look at it.
        if (System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT_PLAY")?.Split(',') is [var play, var playAt]
            && double.Parse(playAt, System.Globalization.CultureInfo.InvariantCulture) is var startAt
            && _runTime < startAt && _runTime + delta >= startAt)
        {
            foreach (var view in _views.Values)
                view.Play(play);
        }
        // MACHINES_SCREENSHOT_CAMERA_IN=8: 8 s in, the ground camera goes into the player's newest building with machines
        // in it (a lab MACHINES_SCREENSHOT_BUILT put down), its eye in the interior looking across it.
        if (double.TryParse(System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT_CAMERA_IN"), System.Globalization.CultureInfo.InvariantCulture, out var inAt)
            && _runTime < inAt && _runTime + delta >= inAt
            && World.Constructions.Where(c => c.Race == Player && World.Machines.Any(m => m.Inside == c.Id)).MaxBy(c => c.Id) is { } room
            && _views.TryGetValue(room.Id, out var roomView))
        {
            UseZenithCamera(false);
            var centre = roomView.Centre;
            var ground = HeightField.Current?.At(centre.X, centre.Z) ?? 0;
            const float pitch = 20;
            var placed = Enumerable.Range(0, 12).SelectMany(d => Enumerable.Range(0, 16).Select(y => (Distance: 16f - d, Yaw: y * Mathf.Tau / 16)))
                .FirstOrDefault(c => roomView.Encloses(new Vector3(centre.X, ground, centre.Z)
                    + new Vector3(Mathf.Sin(c.Yaw), 0, Mathf.Cos(c.Yaw)) * Mathf.Cos(Mathf.DegToRad(pitch)) * c.Distance + Vector3.Up * Mathf.Sin(Mathf.DegToRad(pitch)) * c.Distance));
            // Half way out to the wall, so the eye stands well inside the room.
            _rig.Position = new Vector3(centre.X, 0, centre.Z);
            (_rig.Pitch, _rig.Distance, _rig.Yaw) = (pitch, placed.Distance / 2, placed.Yaw);
        }
        PlayScriptedInput();
        // e.g. "MINE,-,1": the player is placing that building, at MACHINES_SCREENSHOT_POINT.
        if (_runTime == 0 && System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT_GHOST")?.Split(',') is [var ghostType, var ghostSub, var ghostLevel])
            BeginPlacement(ghostType, ghostSub is "" or "-" ? null : ghostSub, int.Parse(ghostLevel));
        // MACHINES_SCREENSHOT_TRANSPORT=1: the player's carriers shuttle ore from their first mine to their first smelter or pod.
        if (_runTime == 0 && System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT_TRANSPORT") == "1"
            && World.Constructions.FirstOrDefault(c => c.Race == Player && c.IsType("MINE")) is { } shuttleMine
            && World.Constructions.FirstOrDefault(c => c.Race == Player && c.Spec.Type is "SMELTER" or "POD") is { } shuttleStore)
            Issue(new TransportCommand(Player, World.Machines.Where(m => m.Race == Player && m.Spec.Type == "RESOURCE_CARRIER").Select(m => m.Id).ToList(),
                shuttleMine.Id, shuttleStore.Id));
        // MACHINES_SCREENSHOT_MINES=1: the player's spies lay their land mines in a row east of the camera.
        if (_runTime == 0 && System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT_MINES") == "1")
            Issue(new DropLandMinesCommand(Player, World.Machines.Where(m => m.Race == Player && m.IsSpy).Select(m => m.Id).ToList(),
                Enumerable.Range(1, 4).Select(i => new NVector2(_rig.Position.X + 6 * i, _rig.Position.Z + 4)).ToList()));
        // MACHINES_SCREENSHOT_SITES=1: the player has found every mineral site.
        if (_runTime == 0 && System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT_SITES") == "1")
        {
            foreach (var site in World.Sites)
                site.DiscoveredBy.Add(Player);
            SyncOreHolograms();
        }
        if (_runTime == 0 && System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT_PLACE") is { Length: > 0 } place)
        {
            // e.g. "GARRISON,-,1": the player's constructors start that building where it fits nearest the camera.
            var parts = place.Split(',');
            var (type, sub, level) = (parts[0], parts[1] is "" or "-" ? null : parts[1], int.Parse(parts[2]));
            var constructors = World.Machines.Where(m => m.Race == Player && m.Spec.Type == "CONSTRUCTOR").Select(m => m.Id).ToList();
            var centre = new NVector2(_rig.Position.X, _rig.Position.Z);
            var spot = Enumerable.Range(0, 400).Select(i => centre + new NVector2(i % 20 - 10, i / 20 - 10) * 8)
                .OrderBy(p => NVector2.Distance(p, centre))
                .FirstOrDefault(p => World.WhyCannotPlace(Player, type, sub, level, p, 0) is null, centre);
            Issue(new PlaceConstructionCommand(Player, constructors, type, sub, level, spot, 0));
        }
        if (_runTime == 0 && System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT_SELECT") is { Length: > 0 } select)
        {
            // e.g. "CONSTRUCTOR" or "AGGRESSOR"; with MACHINES_SCREENSHOT_FIRSTPERSON=1 the first one is driven.
            // A building type (FACTORY, HARDWARE_LAB ...) selects the newest such building instead (one MACHINES_SCREENSHOT_BUILT put down).
            var machines = World.Machines.Where(m => m.Race == Player && (m.Spec.Type == select || m.Spec.SubType == select)).OrderByDescending(m => m.Id).Select(m => m.Id).ToList();
            Select(machines.Count > 0 ? machines : World.Constructions.Where(c => c.Race == Player && c.Spec.Type == select).OrderByDescending(c => c.Id).Take(1).Select(c => c.Id).ToList());
            // MACHINES_SCREENSHOT_LOCATE=x,y: the selected geo-locators look for ore there.
            if (System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT_LOCATE")?.Split(',') is [var ore, var there])
                Issue(new LocateCommand(Player, machines, new NVector2(float.Parse(ore, System.Globalization.CultureInfo.InvariantCulture), float.Parse(there, System.Globalization.CultureInfo.InvariantCulture))));
            // MACHINES_SCREENSHOT_MENU=build,2: the selected constructors' build menu, scrolled down two rows.
            if (System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT_MENU")?.Split(',') is ["build", .. var scroll])
                _hud.Panel.OpenBuildMenu(scroll.Length > 0 ? int.Parse(scroll[0]) : 0);
            // MACHINES_SCREENSHOT_SQUAD=3: the selection becomes squadron 3; MACHINES_SCREENSHOT_MENU=squads shows the bank.
            if (int.TryParse(System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT_SQUAD"), out var squad))
                FormSquadron(squad);
            if (System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT_MENU") is "squads" or "form")
                _hud.Panel.OpenSquadrons(forming: System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT_MENU") == "form");
            // MACHINES_SCREENSHOT_MENU=cover: the self-destruct button's cover is open; navm or navc: a navigator.
            if (System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT_MENU") == "cover")
                _hud.Panel.OpenSelfDestructCover();
            if (System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT_MENU") is "navm" or "navc")
                _hud.Panel.OpenNavigator(machines: System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT_MENU") == "navm");
            // MACHINES_SCREENSHOT_MENU=paused: the match stands paused.
            if (System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT_MENU") == "paused")
                Paused = true;
            // MACHINES_SCREENSHOT_MENU=menus or stats: the in-game menus, or the statistics; hotkeys: the hot keys page.
            if (System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT_MENU") is "menus" or "stats" or "hotkeys")
                OpenMenu(statistics: System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT_MENU") == "stats");
            if (System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT_MENU") == "hotkeys")
                _menu!.ShowHotkeys();
            // MACHINES_SCREENSHOT_MENU=defeat: the player's race has lost, to look at the end of a match.
            if (System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT_MENU") == "defeat")
                World.Races[Player].Defeated = true;
            if (System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT_FIRSTPERSON") == "1")
            {
                Select(_selection.Take(1).ToList());
                // MACHINES_SCREENSHOT_DOOR=12 sets it down that many metres before the door of the nearest building
                // it can go into, looking in, to drive through (with MACHINES_SCREENSHOT_KEYS=W).
                if (float.TryParse(System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT_DOOR"), System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out var before)
                    && SelectedMachines().FirstOrDefault() is { } walker
                    && World.Constructions.Where(c => World.CanEnter(walker, c)).MinBy(c => NVector2.Distance(c.Position, walker.Position)) is { } door)
                {
                    var inward = NVector2.Normalize(door.EntranceInside!.Value - door.EntranceOutside!.Value);
                    walker.Position = door.Door!.Value - inward * before;
                    walker.Facing = MathF.Atan2(inward.Y, inward.X);
                }
                // MACHINES_SCREENSHOT_STAND=x,y,towardsX,towardsY sets it down at a point of the planet, facing another:
                // to look at a place of a map from where it shows best.
                if (System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT_STAND")?.Split(',') is { Length: 4 } stand
                    && SelectedMachines().FirstOrDefault() is { } stander)
                {
                    var at = stand.Select(s => float.Parse(s, System.Globalization.CultureInfo.InvariantCulture)).ToArray();
                    stander.Position = new NVector2(at[0], at[1]);
                    stander.Facing = MathF.Atan2(at[3] - at[1], at[2] - at[0]);
                }
                EnterFirstPerson();
                // MACHINES_SCREENSHOT_GOGGLES=1 puts the night vision goggles on.
                if (System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT_GOGGLES") == "1")
                    _screen.ToggleGoggles();
                // MACHINES_SCREENSHOT_LOOK=-20 tilts the view that many degrees (down when negative); "-20,60" also
                // turns the upper body 60 degrees (to the right when positive).
                var looks = System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT_LOOK")?.Split(',') ?? [];
                if (looks.Length > 0 && float.TryParse(looks[0], System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out var look))
                    _lookPitch = Mathf.DegToRad(look);
                if (looks.Length > 1 && float.TryParse(looks[1], System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out var head))
                {
                    _headTarget = Mathf.DegToRad(head);
                    if (_driven is { } aimed)
                        _aimYaw = aimed.Facing + _headTarget;
                }
                // MACHINES_SCREENSHOT_KEYS=A,Q holds those keys down from the start, to drive for a picture.
                foreach (var name in System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT_KEYS")?.Split(',') ?? [])
                    if (System.Enum.TryParse<Key>(name, ignoreCase: true, out var held))
                        Input.ParseInputEvent(new InputEventKey { Keycode = held, PhysicalKeycode = held, Pressed = true });
            }
        }
        // MACHINES_SCREENSHOT_FIELD=1: a run or battle, which begins in the hero, goes back to the field a second in with the
        // hero selected, as Esc does (to look at the control panel); MACHINES_SCREENSHOT_MENU=menus then opens the in-game menu.
        if (System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT_FIELD") == "1" && _runTime >= 1 && _driven is { } fielded)
        {
            LeaveFirstPerson();
            Select([fielded.Id]);
            if (System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT_MENU") == "menus")
                OpenMenu(statistics: false);
        }
        // MACHINES_SCREENSHOT_MENU=briefing or debrief (with MACHINES_CAMPAIGN): a campaign mission's briefing over the
        // match after MACHINES_SCREENSHOT_AFTER less a second, or its debriefing.
        if (System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT_MENU") is "briefing" or "debrief" && _menu is null
            && _runTime >= (double.TryParse(System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT_AFTER"), System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out var menuAt) ? menuAt : 4) - 1)
        {
            var debrief = System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT_MENU") == "debrief";
            OpenMenu(statistics: false, debriefing: debrief);
            if (!debrief)
                _menu?.ShowBriefing();
        }
        // MACHINES_SCREENSHOT_MOVE=x,y,at sends the selection to (x, y) that many seconds in; "attack,at" sends it at the
        // nearest enemy instead, "build,at" to the nearest of the player's unfinished buildings, "enter,at" into the nearest
        // building that has an inside.
        if (!_moveSent && System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT_MOVE")?.Split(',') is { Length: >= 2 } move
            && double.TryParse(move[^1], System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out var moveAt)
            && _runTime >= moveAt)
        {
            _moveSent = true;
            var movers = SelectedMachines().ToList();
            var middle = movers.Count > 0 ? movers.Aggregate(NVector2.Zero, (sum, m) => sum + m.Position) / movers.Count : NVector2.Zero;
            var ids = movers.Select(m => m.Id).ToList();
            if (move[0] == "attack" && World.Actors.Where(a => !a.IsDead && World.AreEnemies(Player, a.Race)).MinBy(a => NVector2.Distance(a.Position, middle)) is { } enemy)
                Issue(new AttackCommand(Player, ids, enemy.Id));
            else if (move[0] == "build" && World.Constructions.Where(c => c.Race == Player && !c.Complete).MinBy(c => NVector2.Distance(c.Position, middle)) is { } site)
                Issue(new ConstructCommand(Player, ids, site.Id));
            else if (move[0] == "board" && World.Machines.Where(m => m.Race == Player && m.Spec.Type == "APC").MinBy(m => NVector2.Distance(m.Position, middle)) is { } apc)
                Issue(new BoardCommand(Player, ids, apc.Id));
            else if (move[0] == "enter" && World.Constructions.Where(c => c.Race == Player && c.HasInterior).MinBy(c => NVector2.Distance(c.Position, middle)) is { } lab)
                foreach (var mover in movers)
                    Issue(mover.Spec.Type == "TECHNICIAN" && lab.IsType("HARDWARE_LAB") ? new EnterLabCommand(Player, [mover.Id], lab.Id) : new EnterGarrisonCommand(Player, [mover.Id], lab.Id));
            else if (move.Length >= 3 && float.TryParse(move[0], System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out var x)
                && float.TryParse(move[1], System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out var y))
                Issue(new MoveCommand(Player, ids, new NVector2(x, y)));
        }
        // MACHINES_SCREENSHOT_CHAT=<said>|<typed> in a multiplayer match: says one to everyone, then types the other.
        if (_runTime == 0 && Online && System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT_CHAT")?.Split('|') is [var said, var typed])
            _hud.Chat.Automate(said, typed);
        // MACHINES_SCREENSHOT_MISSILES=<seconds>[,<metres off>[,<metres apart>[,<launcher>]]]: the launchers' missiles (or one launcher's, 8 the large one) one above the
        // other before the camera, that far into the match, that far off (30) and apart (3.5).
        if (System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT_MISSILES")?.Split(',') is [var missilesWhen, .. var missilesHow]
            && double.TryParse(missilesWhen, System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out var missilesAt)
            && _runTime < missilesAt && _runTime + delta >= missilesAt && GetViewport().GetCamera3D() is { } lens)
        {
            float Asked(int at, float otherwise) => missilesHow.Length > at && float.TryParse(missilesHow[at], System.Globalization.NumberStyles.Float,
                System.Globalization.CultureInfo.InvariantCulture, out var asked) ? asked : otherwise;
            var view = lens.GlobalBasis;
            _projectiles.ShowMissiles(Player, lens.GlobalPosition - view.Z * Asked(0, 30) - view.X * ProjectileViews.PosedSpeed * 1.3f, view.X, view.Y, Asked(1, 3.5f), (int)Asked(2, 0) - 1);
        }
        // MACHINES_SCREENSHOT_EXPLODE=<seconds>,<size>: something that size blows up where the camera looks, that far in.
        if (System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT_EXPLODE")?.Split(',') is [var explodeAt, var explodeSize]
            && _runTime < double.Parse(explodeAt, System.Globalization.CultureInfo.InvariantCulture)
            && _runTime + delta >= double.Parse(explodeAt, System.Globalization.CultureInfo.InvariantCulture))
            _effects.Explosion(new Vector3(_rig.Position.X, HeightField.Current?.At(_rig.Position.X, _rig.Position.Z) ?? 0, _rig.Position.Z),
                float.Parse(explodeSize, System.Globalization.CultureInfo.InvariantCulture));
        _runTime += delta;
        var after = double.TryParse(System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT_AFTER"),
            System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out var s) ? s : 4;
        if (_runTime < after)
            return;
        // MACHINES_SCREENSHOT_FRAMES=<n> keeps n frames in a row (path-0.png ...), to see what flickers; "<n>,<seconds>"
        // keeps them that far apart, to see what moves (a moon, a piece burning up in the sky).
        var sequence = System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT_FRAMES")?.Split(',') ?? [];
        if (sequence.Length > 0 && int.TryParse(sequence[0], out var frames) && frames > 1)
        {
            var apart = sequence.Length > 1 && double.TryParse(sequence[1], System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out var gap) ? gap : 0;
            if (_runTime < after + _framesKept * apart)
                return;
            GetViewport().GetTexture().GetImage().SavePng(System.IO.Path.ChangeExtension(path, null) + $"-{_framesKept}.png");
            // MACHINES_SCREENSHOT_TURN=<degrees> turns the camera by that much after each of them.
            if (float.TryParse(System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT_TURN"), System.Globalization.CultureInfo.InvariantCulture, out var turned))
                _rig.Yaw += Mathf.DegToRad(turned);
            if (++_framesKept < frames)
                return;
        }
        else
            GetViewport().GetTexture().GetImage().SavePng(path);
        SaveReplay();
        GetTree().Quit();
    }

    private int _framesKept;
    private bool _moveSent;

    private bool _viewsSynced;

    /// <summary>How many of an arena's troops are put up a tick at most (<see cref="SyncViews"/>).</summary>
    private const int TroopsShownPerTick = 2;

    // The machines in an APC, which teleport out when they leave it.
    private readonly HashSet<int> _aboard = [];

    // The constructor heroes whose views are at work on a tower.
    private readonly HashSet<int> _heroesAtWork = [];

    // How many times as high as the original's a tower of the arena's lanes and pods has its base (user 2026-12-29: two to three times).
    private const float ArenaTowerBase = 2.5f;

    private void SyncViews()
    {
        using var _ = PerfLog.Timed("SyncViews");
        // A wave of an arena's troops came all in one tick, and putting them up held that frame up for 25 ms and more: they
        // come a few a tick, within half a second. A world catching up, or built anew, puts all of them up at once.
        // The wreck every heap shares is made with the first views: the match's first loss held its frame up for 18 ms.
        if (!_viewsSynced && _assets.EffectMesh("debris") is { } wreck)
            Scrap(wreck);
        var room = World.Arena is not null && _viewsSynced && _catchingUpSince is null ? TroopsShownPerTick : int.MaxValue;
        // The tick the views go to, and how far the frame is into the next (ActorView's even step between ticks).
        ActorView.StepTick = World.Tick;
        ActorView.StepCarry = (float)Math.Clamp(_accumulator, 0, GameWorld.Dt);
        foreach (var actor in World.Actors)
        {
            // Captured or turned actors are rebuilt in their new colours.
            Race? turned = null;
            if (_views.TryGetValue(actor.Id, out var view) && view.Race != actor.Race)
            {
                turned = view.Shown;
                view.QueueFree();
                _views.Remove(actor.Id);
                _selection.Remove(actor.Id);
                view = null;
            }
            if (view is null)
            {
                if (turned is null && actor is Machine && !IsHero(actor) && --room < 0)
                    continue;
                view = ActorView.Create(actor, _assets, _audio, HeroOf(actor), IsHero(actor) ? PaintOf(actor.Owner) : null,
                    World.Arena?.Buildings.Any(b => b.Kind is Machines.Sim.Survival.ArenaKind.Tower or Machines.Sim.Survival.ArenaKind.BaseTower && b.Building.Id == actor.Id) == true ? ArenaTowerBase : 1);
                _views[actor.Id] = view;
                AddChild(view);
                view.SplatMesh = _assets.EffectMesh("groundsplat");
                view.FirePictures = _support.FirePictures;
                // A machine new to the world, from a factory or as reinforcements, teleports in; one that came while the world
                // caught up stands there (P2 design §5.4: no sounds or effects of the ticks passed over). A story's machines
                // are set on its deck by its director as if they had been there, or came through a door: none glows in
                // (the workshop's armed Grunts stood as white shapes in the Locator's lamp).
                if (_viewsSynced && turned is null && actor is Machine && _catchingUpSince is null && World.Story is null)
                    view.TeleportIn();
                // A machine turned traitor flickers between its old and new colours.
                if (turned is { } old && actor is Machine && _catchingUpSince is null)
                    view.Defect(old, actor, _assets);
                // A building clears the grass and stones from the ground it stands on.
                if (actor is Construction placed && GetNodeOrNull<GroundScatter>("Terrain/GroundScatter") is { } scatter)
                    scatter.ClearUnder(new Vector2(placed.Footprint.Min.X - 1, placed.Footprint.Min.Y - 1),
                        new Vector2(placed.Footprint.Max.X + 1, placed.Footprint.Max.Y + 1));
            }
            if (actor is Machine machine)
            {
                ShowRefit(view, machine);
                // An arena's machines grow, and leap.
                if (World.Growing)
                {
                    if (!Mathf.IsEqualApprox(view.Scale.X, machine.Size))
                        view.Scale = Vector3.One * machine.Size;
                    view.Lifted = World.LeapHeight(machine);
                    view.Leap = World.LeapShare(machine);
                }
            }
            // Upper bodies and towers' heads turn to what they attack, ordered or of their own choice, and to
            // whom they heal; one driven in first person turns where its driver looks, a sighted one's where its gun stands.
            view.Sync(actor, actor switch
            {
                Machine { Order: AttackOrder attack } => World.Find(attack.Target),
                Machine { Order: HealOrder heal } => World.Find(heal.Target),
                _ => World.AimOf(actor.Id),
            });
            if (actor is Machine)
                view.Moving(World.MoveOf(actor.Id), World.Time);
            if (actor is Machine { AutoGuns.Count: > 0 } turreted)
                view.TurnAutoGuns(turreted.AutoGuns);
            if (actor is Machine { DrivenByPlayer: true } driven)
            {
                view.UpperBodyAngle = driven.Id == _driven?.Id ? _headTarget
                    : World.HasYaw(driven.Id) ? World.HeadOf(driven.Id) : World.PlayerHeads.GetValueOrDefault(driven.Id);
                // Another player's hero without an upper body angles its guns within their arc as the world has them; the
                // driver's own as its gun sight is drawn (TurnDrawnGun).
                if (driven.Id != _driven?.Id)
                    view.GunSwing = World.GunAngleOf(driven);
            }
            else if (actor is Machine && view.GunSwing != 0)
                view.GunSwing = 0;
            // In the remake tracks and wheels leave their marks on the ground behind them.
            if (GraphicsSettings.Effects && actor is Machine { Inside: null, Stats.Locomotion: Locomotion.Tracks or Locomotion.Wheels } rolling)
            {
                var here = ActorView.World(rolling.Position);
                if (!_lastMark.TryGetValue(rolling.Id, out var last) || last.DistanceTo(here) > 4)
                    _lastMark[rolling.Id] = here;
                else if (last.DistanceTo(here) >= 1.2f)
                {
                    _effects.TreadMark((last + here) / 2, view.Yaw, view.Bounds.Size.Z * 0.9f, last.DistanceTo(here) + 0.15f);
                    _lastMark[rolling.Id] = here;
                }
            }
            if (actor is Machine { Inside: null } && _aboard.Remove(actor.Id) && _catchingUpSince is null)
                view.TeleportIn();
            // A geo locator scans the ground as it goes; a Wired hero on one plays its ring while its pulse goes out.
            if (actor is Machine { Spec.Type: "GEO_LOCATOR" } locator)
            {
                var pulsing = Pulsing(locator);
                view.Scan(locator.Order is LocateOrder || pulsing ? _assets.EffectMesh("locator") : null,
                    pulsing ? World.ScannerReach(locator) : locator.Stats.ScannerRange);
            }
            // A transporter loading or unloading ore glows with rings of light (MachPhysResourceCarrier::doLoading).
            if (actor is Machine carrier)
            {
                if (_oreCarried.TryGetValue(carrier.Id, out var carried) && carried != carrier.Ore)
                {
                    if (carrier.IsScavenger)
                        _support.Scavenge(view);
                    else
                        _support.Loading(view);
                    _audio.Play("SID_RESOURCE_PICKUP", view.Centre);
                }
                _oreCarried[carrier.Id] = carrier.Ore;
            }
            // Constructors at work reach out to the building with beams and sparks, a Wired hero to the tower it builds or
            // mends. A hero's view hears of its work while it goes on and once as it ends, so that a driver's cabin keeps its hum.
            if (actor is Machine { Spec.Type: "CONSTRUCTOR" } constructor)
            {
                var hero = HeroOf(constructor) is not null;
                var site = hero ? World.TowerWorkOf(constructor) ?? World.ArenaSiteOf(constructor) : World.WorkedOn(constructor);
                if (!hero || site is not null || _heroesAtWork.Remove(constructor.Id))
                    view.Construct(site is null ? null : ActorView.World((site.Footprint.Min + site.Footprint.Max) / 2) + Vector3.Up * 2,
                        _assets.EffectMesh("torch"), _assets.EffectMesh("sparks"), _assets.EffectMesh("groundlight"));
                if (hero && site is not null)
                    _heroesAtWork.Add(constructor.Id);
            }
            // Technicians in a lab research with their arms while it has work (MachLogHardwareLab's MachLogResearchAnimation).
            if (actor is Machine { Spec.Type: "TECHNICIAN" } technician)
                view.Working = technician.Inside is { } workplace && World.Find<Construction>(workplace) is { } lab
                    && lab.Technicians.Contains(technician.Id) && World.IsWorking(lab);
            if (actor is Construction building)
            {
                view.Working = World.IsWorking(building);
                view.IonTop = building.Weapons.Any(w => w.Spec.TypeName == "ION_ORBITAL_CANNON");
                view.Hum = building.Complete ? SoundTable.BuildingSound(building.Spec.Type, building.Spec.SubType, building.Stats.HardwareLevel, World.IsWorking(building)) : null;
                if (view.Dome(building.DomeRaised))
                    _audio.Play(building.DomeRaised ? "SID_MISSDOMEOPEN" : "SID_MISSDOMECLOSE", ActorView.World(building.Position));
                // The doors open for its own machines going through or waiting before them.
                var doorsOpen = building.EntranceOutside is { } door && World.Machines.Any(m => (m.Inside is null || m.DrivenByPlayer)
                    && (m.Doorway == building.Id || m.Race == building.Race && NVector2.DistanceSquared(m.Position, door) < 10 * 10));
                if (doorsOpen != view.DoorsOpen)
                    _audio.Play("SID_DOOR", ActorView.World(building.EntranceOutside ?? building.Position));
                view.DoorsOpen = doorsOpen;
            }
        }
        _viewsSynced = true;
        SyncOreHolograms();
        SyncDebris();
        SyncLandMines();
        if (World.Growing)
        {
            foreach (var mine in World.LandMines)
                _mines[mine.Id].Visible = World.SeesMine(mine, Me);
        }

        foreach (var id in _views.Keys.Where(id => World.Find(id) is null).ToList())
        {
            // A destroyed machine flies apart, a building swells and bursts; anything else just goes.
            if (_destroyed.Remove(id))
                _views[id].BlowUp(_effects, _assets);
            else if (_vaporised.Remove(id))
                _views[id].Vaporise();
            else if (_swallowed.Remove(id))
                _views[id].Swallow();
            _views[id].QueueFree();
            _views.Remove(id);
            _selection.Remove(id);
            if (_driven?.Id == id)
                _screen.Die(DriverLost);
        }
        // A machine changing sides, or (in a race of several commanders) given to a teammate, is no longer this player's to drive.
        if (_driven is { } lost && (lost.Race != Player || !MayOrder(lost)))
            _screen.Die(DriverLost);
        SyncArtefacts();
    }

    private void ShowEvents()
    {
        using var _ = PerfLog.Timed("ShowEvents");
        CountLaunches();
        foreach (var e in World.Events)
        {
            var at = ActorView.World(e.Position) + Vector3.Up * 2;
            switch (e.Kind)
            {
                case GameEventKind.Fired:
                    // The punch is no shot: the Gorilla swings, and its blast follows when the fists land.
                    if (e.Detail is { } fist && Blast.IsPunch(fist))
                    {
                        if (_views.TryGetValue(e.Actor, out var puncher))
                            puncher.Punch();
                        if (World.Find(e.Actor) is { } smasher && MayOrder(smasher))
                            _audio.Say("VID_NINJA_SMASH");
                    }
                    // Flying rounds are drawn in flight (ProjectileViews); the others streak to their mark. Both
                    // flash at the weapon's muzzle.
                    else if (World.Data.Parm.Weapons.FirstOrDefault(w => w.TypeName == e.Detail) is { } spec && GameWorld.Flies(spec))
                    {
                        var muzzle = MuzzleOf(e.Actor, spec, e.Gun) ?? at;
                        _effects.Shot(muzzle, muzzle, e.Detail ?? "", spec.ProjectileSpeed, spec);
                    }
                    // The electric charger strikes with lightning, and a halo runs over its victim.
                    else if (e.Detail == "ELECTRIC_CHARGE" && e.Other is { } struck && World.Find(struck) is { } shocked
                             && World.Data.Parm.Weapons.FirstOrDefault(w => w.TypeName == e.Detail) is { } charge)
                    {
                        var victimView = _views.GetValueOrDefault(struck);
                        var (muzzle, aim) = (MuzzleOf(e.Actor, charge, e.Gun) ?? at, victimView?.Centre ?? ActorView.World(shocked.Position) + Vector3.Up * 1.5f);
                        _support.Lightning(muzzle, aim, victimView);
                        _effects.ChargerFires(muzzle, aim, Blast.Extras(charge)[2]);
                        if (victimView is not null)
                            _effects.FaceplateSmoke(victimView, Blast.Extras(charge)[1]);
                    }
                    // In a Wired run a round from first person strays, and the simulation says where it went: the local
                    // driver's round sent to the sight is drawn to the picture's point, one that left along a turning gun
                    // to where the simulation ended it.
                    else if (e.Mark is { } strayed && World.Find(e.Actor) is { } straying
                             && World.Data.Parm.Weapons.FirstOrDefault(w => w.TypeName == e.Detail) is { } stray)
                    {
                        var muzzle = MuzzleOf(e.Actor, stray, e.Gun) ?? at;
                        var lifted = e.Actor == _driven?.Id && (!World.HasYaw(e.Actor) || World.OnSight(e.Actor));
                        var mark = new Vector3(strayed.X, strayed.Z, strayed.Y) + (lifted ? _sightLift : Vector3.Zero);
                        var reach = NVector2.Distance(straying.Position, new NVector2(strayed.X, strayed.Y));
                        ShotOn(muzzle, reach > stray.Range ? muzzle + (mark - muzzle) * (stray.Range / reach) : mark, e.Detail ?? "", stray.Range);
                    }
                    // Fired in first person at the point under the crosshair: to that point, as far as the weapon
                    // reaches along the line of sight (a hill in the way draws it with the Impact below).
                    else if (!IsAutoGun(e) && World.PlayerAims.TryGetValue(e.Actor, out var sight) && sight.Height is { } sightHeight
                             && World.Find(e.Actor) is { } sighting && !Blast.IsArea(e.Detail ?? "")
                             && World.Data.Parm.Weapons.FirstOrDefault(w => w.TypeName == e.Detail) is { } sighted
                             && !World.Events.Any(x => x.Kind == GameEventKind.Impact && x.Actor == e.Actor && x.Detail == e.Detail))
                    {
                        var muzzle = MuzzleOf(e.Actor, sighted, e.Gun) ?? at;
                        var mark = new Vector3(sight.Point.X, sightHeight, sight.Point.Y);
                        var reach = NVector2.Distance(sighting.Position, sight.Point);
                        Shot(muzzle, reach > sighted.Range ? muzzle + (mark - muzzle) * (sighted.Range / reach) : mark, e.Detail ?? "");
                    }
                    else if (e.Other is { } target && World.Find(target) is { } victim)
                    {
                        var weapon = World.Data.Parm.Weapons.FirstOrDefault(w => w.TypeName == e.Detail);
                        Shot(weapon is null ? at : MuzzleOf(e.Actor, weapon, e.Gun) ?? at, ActorView.World(victim.Position) + Vector3.Up * 1.5f, e.Detail ?? "");
                    }
                    // The commander's launcher has a sound of its own (MachPhysMultiLauncher::newMissile).
                    _audio.Play(e.Detail == "MULTI_LAUNCHER5" && World.Find<Machine>(e.Actor)?.IsType("ADMINISTRATOR", "COMMANDER") == true
                        ? "SID_MLAUNCH8" : SoundTable.FiringSound(e.Detail ?? ""), at);
                    break;
                case GameEventKind.Hit when e.Detail is { } weapon:
                    _hud.Panel.Hit(e.Actor);
                    // A flamethrower sets the machine it hits alight.
                    if (weapon.StartsWith("FLAME_THROWER", StringComparison.Ordinal) && World.Find<Machine>(e.Actor) is not null
                        && _views.TryGetValue(e.Actor, out var burning))
                    {
                        _support.Burn(burning);
                        burning.Crackle(15);
                    }
                    // In the classic look a bolt strikes sparks on what it hits, as does the vortex on what it does not
                    // kill; the remake's effects have the tracer's.
                    if (!GraphicsSettings.Effects && (weapon.Contains("BOLTER") || weapon == "AUTO_CANNON" || weapon == "VORTEX" && World.Find(e.Actor) is { IsDead: false })
                        && _views.TryGetValue(e.Actor, out var sparking))
                        _support.BoltSparks(sparking, weapon == "VORTEX" ? VortexCentre(sparking) : e.Other is { } from && _views.TryGetValue(from, out var shooter) ? shooter.Centre : sparking.Centre);
                    if (!GraphicsSettings.Effects)
                        ClassicVictim(e, weapon);
                    // Bolts, plasma and lightning shake the machine they hit.
                    if (SoundTable.ShakesMachine(weapon) && World.Find<Machine>(e.Actor) is not null && _views.TryGetValue(e.Actor, out var shaken))
                        shaken.Shake();
                    // The machine being driven, hit, now and then crackles in the driver's ears (one hit in twenty).
                    if (e.Actor == _driven?.Id && _screen.Hit(_driven.Stats.NightVision))
                        _audio.PlayGui("gui/sounds/machhit.wav");
                    _audio.Play(SoundTable.HitSound(weapon, Random.Shared.Next(1, 5)), at);
                    break;
                // The virus jumps from one machine to the next (not where its bolt brought it): a yellow bolt of lightning between them.
                case GameEventKind.VirusCaught when e.Other is { } source && World.Infections.TryGetValue(e.Actor, out var caught)
                                                    && source != caught.Outbreak.Carrier
                                                    && _views.TryGetValue(source, out var sourceView) && _views.TryGetValue(e.Actor, out var nextView):
                    _support.VirusJumps(sourceView.Centre, nextView.Centre);
                    _audio.Play("SID_VIRUS_JUMP", nextView.Centre);
                    break;
                case GameEventKind.Blast when e.Detail is { } weapon:
                    _audio.Play(SoundTable.BlastSound(weapon), at);
                    // The nuke and the punch shake the earth (MachPhysNuclearBomb, MachPhysPunchBlast).
                    if (weapon == "NUCLEAR_MISSILE")
                        CameraRig.Shake(at, 15, 2);
                    else if (weapon == "GORILLA_PUNCH")
                        CameraRig.Shake(at, 15, 0.6f);
                    else if (weapon == "WALKER_PUNCH")
                        CameraRig.Shake(at, 4, 0.3f);
                    break;
                case GameEventKind.Destroyed when e.Actor >= Artefact.IdBase:
                    // An artefact: its model goes in the explosion, which is as big as it was.
                    if (_artefactModels.Remove(e.Actor - Artefact.IdBase, out var standing))
                        BlowUpArtefact(e.Actor - Artefact.IdBase, standing, at);
                    break;
                case GameEventKind.ArtefactRemoved:
                    // A deck door's leaf slides into the wall, as the sim has it (GameWorld.DoorSwings, Game.Deck).
                    if (World.SwingOf(e.Actor) is { } swing && _artefactModels.Remove(e.Actor - Artefact.IdBase, out var leaf))
                    {
                        SlideDoorLeaf(swing, leaf);
                        break;
                    }
                    // Taken off whole (a crate carried away, a prop gone): its model goes without a blast.
                    // In a story a barricade's crate may be thrown aside in the same tick ("thrown", Game.Story): it waits for that.
                    if (_artefactModels.Remove(e.Actor - Artefact.IdBase, out var removed))
                    {
                        if (World.Story is not null)
                            _justRemoved[e.Actor - Artefact.IdBase] = removed;
                        else
                            removed.QueueFree();
                    }
                    break;
                case GameEventKind.Recycled:
                    _vaporised.Add(e.Actor);
                    _audio.Play("SID_RECYCLE", at);
                    break;
                case GameEventKind.Destroyed:
                    _audio.SpeakerLost(e.Actor);
                    var vaporised = e.Detail == "ION_ORBITAL_CANNON";
                    var swallowed = e.Detail == "VORTEX";
                    (vaporised ? _vaporised : swallowed ? _swallowed : _destroyed).Add(e.Actor);
                    if (!vaporised && !swallowed)
                        _effects.Destroyed(at - Vector3.Up * 2, _views.GetValueOrDefault(e.Actor));
                    if (e.Detail == "SELF_DESTRUCT" && _views.TryGetValue(e.Actor, out var charged) && !charged.IsBuilding)
                        _audio.Play("SID_MACHINE_SELF_DESTRUCT", at);
                    if (_views.TryGetValue(e.Actor, out var dead))
                    {
                        if (!vaporised && !swallowed)
                            _audio.Play(SoundTable.ExplosionSound(dead.IsBuilding, dead.Size, Random.Shared.Next(1, 7)), at);
                        // A big building blowing up shakes the earth for two seconds (MachPhysObjectExplosion).
                        if (dead.Quake is { } degrees && !vaporised && !swallowed)
                            CameraRig.Shake(at, degrees, 2);
                    }
                    break;
                // In a race of several commanders a machine is reported to the one it is built for (or who keeps it).
                case GameEventKind.MachineBuilt when World.Find<Machine>(e.Actor) is { } built && MayOrder(built):
                    // In a Wired run the squad strip shows who has come.
                    if (World.Wired is null)
                        _hud.Message(Lang.T("Machine ready: {0}", e.Detail));
                    if (SoundTable.BuiltReport(built) is { } builtReport)
                        _audio.Say(builtReport);
                    break;
                // A run's towers say they are ready by its own words (Game.Wired).
                case GameEventKind.ConstructionComplete when World.Find(e.Actor)?.Race == Player && World.Wired is null:
                    _hud.Message(Lang.T("Construction complete: {0}", e.Detail));
                    _audio.Say("VID_DOZER_BUILDING_COMPLETE");
                    break;
                case GameEventKind.ResearchComplete when World.Find(e.Actor)?.Race == Player:
                    _hud.Message(Lang.T("Research complete: {0}", e.Detail));
                    _audio.Say("VID_TECHNICIAN_RESEARCH_COMPLETE");
                    break;
                case GameEventKind.Boarded:
                    _aboard.Add(e.Actor);
                    _views.GetValueOrDefault(e.Actor)?.TeleportOut();
                    _audio.Play("SID_ENTERED_APC", at);
                    if (World.Find(e.Actor) is { } boarded && MayOrder(boarded))
                        _audio.Say("VID_APC_UNIT_BOARDED");
                    break;
                case GameEventKind.Deployed when World.Find(e.Actor) is { } apc && MayOrder(apc):
                    _hud.Message(Lang.T("APC deployed {0} machines", e.Detail));
                    _audio.Say("VID_APC_DEPLOYMENT_COMPLETE");
                    break;
                // A teammate of the race handed this player machines (GiveCommand).
                case GameEventKind.MachinesGiven when e.Player == Me && e.By is { } giver && giver != Me:
                    _hud.Message(Lang.T("{0} gave you {1} machines", PlayerName(giver), e.Detail ?? "0"));
                    _audio.PlayGui("gui/sounds/taskmach.wav");
                    break;
                // A round the ground stopped: one that flies ends in its splat as it vanishes (ProjectileViews); a
                // bolt or shell streaks into the hillside and bursts there (MachPhys::ON_TERRAIN).
                case GameEventKind.Impact when e.Detail is { } weapon:
                    if (World.Data.Parm.Weapons.FirstOrDefault(w => w.TypeName == weapon) is { } stopped && !GameWorld.Flies(stopped))
                    {
                        var ground = ActorView.World(e.Position) + Vector3.Up * 0.5f;
                        Shot(MuzzleOf(e.Actor, stopped, GunOfImpact(e)) ?? ground, ground, weapon);
                        _effects.Impact(ground);
                        _audio.Play(SoundTable.HitSound(weapon, Random.Shared.Next(1, 5)), ground);
                    }
                    break;
                // A spy has stolen a piece of research (VID_SPY_RESEARCH_DOWNLOADED).
                case GameEventKind.ResearchStolen when World.Find(e.Actor)?.Race == Player:
                    _hud.Message(Lang.T("Research stolen: {0}", e.Detail));
                    _audio.Say("VID_SPY_RESEARCH_DOWNLOADED");
                    break;
                // A spy drops a mine with a click (SID_MINE_DROP) and it arms itself (SID_LMINE_DEPLOY, MachPhysLandMine); one
                // going off throws up a blast under the machine.
                case GameEventKind.MineLaid:
                    _audio.Play("SID_MINE_DROP", at);
                    _audio.Play("SID_LMINE_DEPLOY", at);
                    break;
                case GameEventKind.MineExploded:
                {
                    var blast = ActorView.World(e.Position);
                    if (GraphicsSettings.Effects)
                        _effects.Explosion(blast, 3);
                    else
                        _effects.Impact(blast);
                    _audio.Play(SoundTable.ExplosionSound(false, 3, Random.Shared.Next(1, 7)), blast);
                    CameraRig.Shake(blast, 4, 0.4f);
                    break;
                }
                // A scavenger gathers the wreck (MachLogResourceCarrier::doLoading).
                case GameEventKind.Scavenged:
                    if (_views.TryGetValue(e.Actor, out var scavenger))
                    {
                        _support.Scavenge(scavenger);
                        _audio.Play("SID_RESOURCE_PICKUP", at);
                    }
                    break;
                case GameEventKind.SiteDiscovered when e.Detail == Player.ToString():
                    _hud.Message("Mineral site found");
                    _audio.Say("VID_GEO_MINERAL_LOCATED");
                    break;
                // In a story only the hero's near-death warning is spoken (Machines.Sim.Story.StoryReports), and not over a story line.
                case GameEventKind.VoiceMail when World.Story is not null:
                    if (Machines.Sim.Story.StoryReports.Heard(World, Me, e) && !StoryAudio.Speaking)
                        _audio.Say(e.Detail!, speaker: e.Actor, story: true);
                    break;
                case GameEventKind.VoiceMail when World.Arena is not null && !Machines.Sim.Survival.ArenaReports.Heard(World, Me, e):
                    break;
                case GameEventKind.VoiceMail when e.Other == (int)Player && e.Detail is { } mail:
                    // The mission script's mails wait their turn rather than being dropped.
                    _audio.Say(mail, queue: true, speaker: e.Actor);
                    break;
                // A change of alliance is news to the two players it is between (MachGuiDispositionChangeNotifiable).
                case GameEventKind.AllianceChanged when e.Actor == (int)Player:
                    _hud.Message(Lang.T(e.Detail == "ALLY" ? "Allied with {0}" : "No longer allied with {0}", PlayerName((Race)e.Other!.Value)));
                    break;
                case GameEventKind.AllianceChanged when e.Other == (int)Player:
                    _hud.Message(Lang.T(e.Detail == "ALLY" ? "{0} is now allied with you" : "{0} is no longer allied with you", PlayerName((Race)e.Actor)));
                    break;
                // With Broadcast Alliances on, a network game hears of the others' too, but never of computers among themselves.
                case GameEventKind.AllianceChanged when Online && World.Options.BroadcastAlliances
                                                        && (World.Races[(Race)e.Actor].Controller != Controller.Ai || World.Races[(Race)e.Other!.Value].Controller != Controller.Ai):
                    _hud.Message(Lang.T(e.Detail == "ALLY" ? "{0} is now allied with {1}" : "{0} is no longer allied with {1}", PlayerName((Race)e.Actor), PlayerName((Race)e.Other!.Value)));
                    break;
                case GameEventKind.Explosion:
                    // The mission script's explosion (MachLogExplosionAction), as big as its SIZE; a big one shakes the view.
                    var blastSize = float.TryParse(e.Detail, System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out var parsedSize) ? parsedSize : 10;
                    _effects.Destroyed(at - Vector3.Up * 2, null);
                    _audio.Play(SoundTable.ExplosionSound(true, blastSize, Random.Shared.Next(1, 7)), at);
                    if (blastSize >= 20)
                        CameraRig.Shake(at, Math.Min(15, blastSize / 4), 2);
                    break;
            }
        }
    }

    // Shots fired by each shooter's weapons so far, so that twin weapons and barrels take turns.
    private readonly Dictionary<(int, string), int> _shotsShown = [];

    // Rounds each gun of a shooter fired so far, by its mounting and weapon, so that its barrels take turns: the copies of a
    // Wired hero's battery are one gun and count as one.
    private readonly Dictionary<(int Shooter, Mounting Mounting, string Weapon), int> _gunRounds = [];

    // The rounds each of a shooter's weapons launched in this tick and not shown yet, by its place among its weapons.
    private readonly Dictionary<(int Shooter, int Gun), int> _launching = [];

    // The barrel each round in flight left by, as its flash showed it, by what the round says of itself: shooter, mounting,
    // copy and that copy's count of rounds before it (Projectile.Barrel); with the tick it left in. Its view takes it from
    // here (BarrelOf), so that a battery's rounds fly from the barrels their flashes lit.
    private readonly Dictionary<(int Shooter, Mounting Mounting, int Copy, int Shot), (int Barrel, int Tick)> _flownFrom = [];

    /// <summary>Counts the rounds that leave each weapon in this tick, before they are shown (see <see cref="MuzzleOf"/>).</summary>
    private void CountLaunches()
    {
        _launching.Clear();
        foreach (var e in World.Events)
            if (e is { Kind: GameEventKind.Fired, Gun: >= 0 } && World.Data.Parm.Weapons.FirstOrDefault(w => w.TypeName == e.Detail) is { } spec && GameWorld.Flies(spec))
                _launching[(e.Actor, e.Gun)] = _launching.GetValueOrDefault((e.Actor, e.Gun)) + 1;
        // A round its view never took (it struck before a frame was drawn) is forgotten after two seconds.
        if (_flownFrom.Count > 64)
            foreach (var old in _flownFrom.Where(f => World.Tick - f.Value.Tick > 2 * GameWorld.TicksPerSecond).Select(f => f.Key).ToList())
                _flownFrom.Remove(old);
    }

    /// <summary>The barrel a round in flight leaves by: the one its flash lit, else the one its weapon counted.</summary>
    private int BarrelOf(Projectile round) =>
        _flownFrom.Remove((round.Shooter, round.Mounting, round.Copy, round.Barrel), out var shown) ? shown.Barrel : round.Barrel;

    /// <summary>The gun of a round the ground stopped: that of the shot raised just before its impact, or -1.</summary>
    private int GunOfImpact(GameEvent impact)
    {
        var events = World.Events;
        for (var i = 1; i < events.Count; i++)
            if (ReferenceEquals(events[i], impact))
                return events[i - 1] is { Kind: GameEventKind.Fired } fired && fired.Actor == impact.Actor && fired.Detail == impact.Detail ? fired.Gun : -1;
        return -1;
    }

    /// <summary>
    /// The muzzle a shooter's weapon of this kind fires from now; that weapon recoils. A round that says which of the
    /// machine's weapons fired it (<see cref="GameEvent.Gun"/>) leaves the gun on that one's mounting, its barrels in turn
    /// over all the rounds that gun fires: every copy of a Wired hero's battery fires from the one gun the model shows.
    /// Without that, the twins of the kind and their barrels take turns.
    /// </summary>
    private Vector3? MuzzleOf(int shooter, Machines.Import.Model.WeaponSpec weapon, int gun = -1)
    {
        if (World.Find(shooter) is not { } actor || !_views.TryGetValue(shooter, out var view))
            return null;
        var all = actor switch { Machine m => m.Weapons, Construction c => c.Weapons, _ => [] };
        // The automatic guns of a hero count on after its weapons (Machine.GunAt).
        if (gun >= 0 && (actor is Machine armed ? armed.GunAt(gun) : gun < all.Count ? all[gun] : null) is { } fired && fired.Spec.TypeName == weapon.TypeName)
        {
            var round = _gunRounds.GetValueOrDefault((shooter, fired.Mounting, weapon.TypeName));
            _gunRounds[(shooter, fired.Mounting, weapon.TypeName)] = round + 1;
            // A round that flies leaves its barrel to its view: by its weapon's count of rounds, this tick's in order.
            if (_launching.GetValueOrDefault((shooter, gun)) is > 0 and var left)
            {
                _launching[(shooter, gun)] = left - 1;
                _flownFrom[(shooter, fired.Mounting, fired.Copy, fired.Shots - left)] = (round, World.Tick);
            }
            view.Fire(fired.Mounting, weapon);
            var muzzle = view.Muzzle(fired.Mounting, weapon, round);
            _roundsLogged?.Add((shooter, gun, round, muzzle - view.GlobalPosition));
            return muzzle;
        }
        var mounts = all.Where(w => w.Spec.TypeName == weapon.TypeName).ToList();
        if (mounts.Count == 0)
            return null;
        // Of a hero's guns those that can have fired, a battery once: its copies are the one gun on their mounting.
        if (HeroOf(actor) is not null)
            mounts = HeroGuns.Firing(mounts).DistinctBy(w => w.Mounting).ToList();
        var shot = _shotsShown.GetValueOrDefault((shooter, weapon.TypeName));
        _shotsShown[(shooter, weapon.TypeName)] = shot + 1;
        // The weapon the round leaves recoils with it.
        var mounting = mounts[shot % mounts.Count].Mounting;
        view.Fire(mounting, weapon);
        return view.Muzzle(mounting, weapon, shot / mounts.Count);
    }

    /// <summary>
    /// Healers in reach of a damaged machine they are ordered to heal (as the simulation heals: within 95 % of the
    /// charger's range) draw their beam from the charger to it, and it glows with the healing crosses.
    /// </summary>
    private void ShowHealing()
    {
        var healing = new List<(int, Vector3, ActorView)>();
        foreach (var healer in World.Machines)
        {
            if (healer.Order is not HealOrder heal || World.Find<Machine>(heal.Target) is not { } patient
                || healer.Weapons.FirstOrDefault(w => w.IsHealer) is not { } charger
                || patient.HitPoints >= patient.MaxHitPoints || patient.Inside is not null
                || healer.DistanceTo(patient) > charger.Spec.Range * 0.95f + 0.5f
                || !_views.TryGetValue(healer.Id, out var healerView) || !_views.TryGetValue(patient.Id, out var patientView))
                continue;
            healing.Add((healer.Id, healerView.Muzzle(charger.Mounting, charger.Spec, 0) ?? healerView.Centre, patientView));
        }
        ShowMending(healing);
        _support.ShowHealing(healing);
    }

    // The second of its infection each infected machine was last shown at, so each second's drain jolts it once.
    private readonly Dictionary<int, int> _virusSeconds = [];

    // The buzz infected machines hum with, of so many at most: more would drown the battle.
    private readonly Dictionary<int, GameAudio.LoopSound> _virusHums = [];
    private const int VirusHums = 4;

    /// <summary>
    /// The machines with the virus crackle with its arcs (SupportEffects.Virus.cs); at each second's drain, as the simulation
    /// takes it (GameWorld.UpdateVirus), the arcs leap all over one, it crackles, flickers dark and smoke comes from its
    /// faceplate. A few of them hum with the virus's buzz. One indoors or aboard a transport, where the virus takes nothing,
    /// shows none of it.
    /// </summary>
    private void ShowVirus()
    {
        var infected = new List<ActorView>();
        foreach (var (id, infection) in World.Infections)
        {
            if (World.Find<Machine>(id) is not { Inside: null, IsDead: false } || !_views.TryGetValue(id, out var view))
                continue;
            infected.Add(view);
            var second = (World.Tick - infection.Since) / GameWorld.TicksPerSecond;
            if (_virusSeconds.TryGetValue(id, out var shown) && shown != second && second > 0)
            {
                _support.VirusDrains(view);
                _effects.FaceplateSmoke(view, 0);
                _audio.Play("SID_VIRUS_HIT", view.Centre);
            }
            _virusSeconds[id] = second;
            if (!_virusHums.ContainsKey(id) && _virusHums.Count < VirusHums)
            {
                var hum = _audio.Loop("VirusHum");
                view.AddChild(hum.Player);
                hum.Play("SID_VIRUS_HUM");
                _virusHums[id] = hum;
            }
        }
        foreach (var gone in _virusSeconds.Keys.Where(id => !World.Infections.ContainsKey(id)).ToList())
            _virusSeconds.Remove(gone);
        foreach (var (id, hum) in _virusHums.Where(h => !infected.Any(v => v.ActorId == h.Key)).ToList())
        {
            if (IsInstanceValid(hum.Player))
                hum.Player.QueueFree();
            _virusHums.Remove(id);
        }
        _support.ShowVirus(infected);
    }

    /// <summary>
    /// The building the ground camera has gone into, whose interior it shows; the cursor picks only the machines in
    /// there (the original's camera in the interior domain), so technicians at work in a lab can be selected.
    /// </summary>
    private int? _cameraInside;

    /// <summary>
    /// Building interiors, and the machines in them, show only to an eye inside them: first person looking out from
    /// inside, or the ground camera gone in (MachLogCamera::checkThreshold, enterConstruction).
    /// </summary>
    private void ShowInteriors()
    {
        Vector3? eye = _driven is not null ? _firstPersonCamera.GlobalPosition : _rig.Ground && _watched is null ? _rig.Camera.GlobalPosition : null;
        var seen = new HashSet<int>();
        foreach (var (id, view) in _views)
            if (view.HasInterior && view.ShowInteriorFrom(_driven is not null || view.Visible ? eye : null, _driven?.Inside == id))
                seen.Add(id);
        _cameraInside = _driven is null && seen.Count > 0 ? seen.First() : null;
        foreach (var machine in World.Machines)
            if (_views.TryGetValue(machine.Id, out var inside))
            {
                inside.SeenInside = machine.Inside is { } building && seen.Contains(building);
                inside.Floor = inside.SeenInside && _views.TryGetValue(machine.Inside!.Value, out var around) ? around.Position.Y : null;
            }
        PlanetLook.InRoom = seen.Any(id => _views[id].LitByLamps);
        // In there the planet is a world away (the original's interior domain): no ground comes up through the floor,
        // no rain comes through the roof.
        foreach (var outside in new[] { "Terrain", "Weather" })
            if (GetNodeOrNull<Node3D>(outside) is { } planet)
                planet.Visible = seen.Count == 0;
    }

    private void SyncBlasts()
    {
        _groundBlasts.RemoveWhere(b => !World.Blasts.Contains(b));
        foreach (var blast in World.Blasts.Where(b => !_blastViews.ContainsKey(b) && !_groundBlasts.Contains(b)))
        {
            // The punch and the bee bomb tear the ground open, as the original's own effects; they burn out
            // by themselves, after the blast's damage has been done.
            var spec = World.Data.Parm.Weapons.FirstOrDefault(w => w.TypeName == blast.Weapon);
            if (GroundBlast.Create(_assets, blast, spec is null ? [] : Blast.Extras(spec)) is { } ground)
            {
                _effects.AddChild(ground);
                _groundBlasts.Add(blast);
                // The remake leaves the ground burnt where the ion cannon and the nuke struck.
                if (GraphicsSettings.Effects && blast.Weapon is "ION_ORBITAL_CANNON" or "NUCLEAR_MISSILE")
                    _effects.Scorch(ActorView.World(blast.Position), blast.Weapon == "NUCLEAR_MISSILE" ? 120 : 50);
                continue;
            }
            // The old walker's fist strikes what stands before it: no fire and no dome at its feet.
            if (blast.Weapon == "WALKER_PUNCH")
            {
                _groundBlasts.Add(blast);
                continue;
            }
            var (view, colour) = BlastDome(blast.Weapon);
            _effects.AddChild(view);
            view.GlobalPosition = ActorView.World(blast.Position);
            _blastViews[blast] = view;
            if (GraphicsSettings.Effects)
                _effects.Blast(view.GlobalPosition, blast.Radius(blast.StartTime + blast.Duration), new Color(colour.R, colour.G, colour.B));
            if (blast.Weapon is "ION_ORBITAL_CANNON" or "NUCLEAR_MISSILE")
                _hud.Message(blast.Weapon == "NUCLEAR_MISSILE" ? "Nuclear detonation" : "Ion cannon strike");
        }

        foreach (var (blast, view) in _blastViews.ToList())
        {
            if (!World.Blasts.Contains(blast))
            {
                view.QueueFree();
                _blastViews.Remove(blast);
                continue;
            }
            var radius = Mathf.Max(0.5f, blast.Radius(World.Time));
            // Domes, flattened a little: the original's spheres and rings hug the ground.
            view.Scale = new Vector3(radius, radius * 0.6f, radius);
        }
    }

    /// <summary>The dome of a blast that tears no ground open, 1 m across, in the weapon's colour.</summary>
    public static (MeshInstance3D View, Color Colour) BlastDome(string weapon)
    {
        var colour = weapon switch
        {
            "VORTEX" => new Color(0.1f, 0.05f, 0.2f, 0.75f),
            "ION_ORBITAL_CANNON" => new Color(0.55f, 0.75f, 1f, 0.45f),
            "NUCLEAR_MISSILE" => new Color(1f, 0.55f, 0.15f, 0.45f),
            "BEE_BOMB" => new Color(1f, 0.85f, 0.2f, 0.4f),
            _ => new Color(0.8f, 0.7f, 0.5f, 0.35f),
        };
        var view = new MeshInstance3D
        {
            Mesh = new SphereMesh { Radius = 1, Height = 2 },
            CastShadow = GeometryInstance3D.ShadowCastingSetting.Off,
            MaterialOverride = new StandardMaterial3D
            {
                // The remake's dome glows (added light, seen through); the classic one is a tinted shell.
                AlbedoColor = GraphicsSettings.Effects && weapon != "VORTEX" ? new Color(colour.R, colour.G, colour.B, colour.A * 0.6f) : colour,
                BlendMode = GraphicsSettings.Effects && weapon != "VORTEX" ? BaseMaterial3D.BlendModeEnum.Add : BaseMaterial3D.BlendModeEnum.Mix,
                Transparency = BaseMaterial3D.TransparencyEnum.Alpha,
                ShadingMode = BaseMaterial3D.ShadingModeEnum.Unshaded,
                CullMode = BaseMaterial3D.CullModeEnum.Disabled,
            },
        };
        return (view, colour);
    }

    /// <summary>A shot: the remake's flying bolt at the weapon's speed, or the classic short beam.</summary>
    // Where the vortex nearest a victim is, whose line to it the sparks stand on.
    private Vector3 VortexCentre(ActorView victim) =>
        World.Blasts.Where(b => b.Weapon == "VORTEX").Select(b => ActorView.World(b.Position)).OrderBy(c => c.DistanceSquaredTo(victim.Centre))
            .Cast<Vector3?>().FirstOrDefault() ?? victim.Centre;

    // What the classic look's weapons do to what they hit besides: a pulse bolt lights it up for a moment
    // (MachPhysPulseWeapon::applyVictimAnimation), and a bolt strikes sparks on an artefact as on anything else.
    private void ClassicVictim(GameEvent e, string weapon)
    {
        var artefact = e.Actor >= Artefact.IdBase ? _artefactModels.GetValueOrDefault(e.Actor - Artefact.IdBase) : null;
        if (weapon.Contains("PULSE") && artefact is not null)
            _support.LightUp(artefact, ArtefactDamage.Meshes(artefact));
        else if (weapon.Contains("PULSE") && _views.TryGetValue(e.Actor, out var victim))
            _support.LightUp(victim, victim.Shape());
        if (artefact is not null && (weapon.Contains("BOLTER") || weapon == "AUTO_CANNON"))
        {
            var (box, shooter) = (ArtefactBox(artefact), e.Other is { } from ? _views.GetValueOrDefault(from) : null);
            var centre = artefact.GlobalTransform * box.GetCenter();
            _support.BoltSparks(centre, box.Size, shooter?.Centre ?? centre);
        }
    }

    private void Shot(Vector3 from, Vector3 to, string weapon, bool fliesOff = false)
    {
        var spec = World.Data.Parm.Weapons.FirstOrDefault(w => w.TypeName == weapon);
        _effects.Shot(from, to, weapon, spec?.ProjectileSpeed ?? 80, spec, fliesOff);
        if (GraphicsSettings.Effects)
            return;
        _support.BolterFlash(from, (to - from).Normalized(), weapon, spec is null ? 0.1f : Effects.RoundLit(spec));
        if (spec is not null && weapon.StartsWith("FLAME_THROWER", StringComparison.Ordinal))
            _support.FlameBalls(from, to, spec);
    }

    /// <summary>
    /// A round that strayed to <paramref name="mark"/> (Wired's spread). The simulation ends it there, and where that is in
    /// the air with nothing about it (a round that went past what it was aimed at) it would burst on nothing, as if
    /// something unseen had stopped it: it is drawn flying on instead, into the ground ahead within its
    /// <paramref name="range"/>, or out of sight at the range. Purely for the eye; what it hurts is the simulation's.
    /// </summary>
    private void ShotOn(Vector3 muzzle, Vector3 mark, string weapon, float range)
    {
        var way = mark - muzzle;
        var length = way.Length();
        // Sprays are thrown, not streaked: they go where they were sent.
        if (length < 0.5f || weapon.StartsWith("FLAME_THROWER", StringComparison.Ordinal) || weapon == "ELECTRIC_CHARGE"
            || HeightField.Current is not { } ground || mark.Y - ground.At(mark.X, mark.Z) < 1
            || _views.Values.Any(view => view.Bounds.Grow(1).HasPoint(view.GlobalTransform.AffineInverse() * mark)))
        {
            Shot(muzzle, mark, weapon);
            return;
        }
        var direction = way / length;
        var reach = Mathf.Max(range, length);
        if (ground.Hit(mark, direction, reach - length) is { } landed)
        {
            Shot(muzzle, landed, weapon);
            _effects.Impact(landed);
        }
        else
            Shot(muzzle, muzzle + direction * reach, weapon, fliesOff: true);
    }

    // ---- input ----------------------------------------------------------------------------------

    /// <summary>
    /// Ctrl and F1 to F3 (MachPromptText::doHandleKeyEvent): the player's side takes that other side for an ally, or an
    /// ally no longer; nothing for a side that is not there. The sides count as in the chat's F1 to F3
    /// (<see cref="MatchChat.OtherSides"/>), never the player's own race, however many commanders share it.
    /// </summary>
    private void ToggleAlliance(int index)
    {
        if (MatchChat.OtherSides(World.Players).ElementAtOrDefault(index) is not { } side || !World.Races.TryGetValue(Player, out var own))
            return;
        Issue(new AllianceCommand(Player, side.Slot, !own.Allies.Contains(side.Slot)));
    }

    /// <summary>
    /// What the others are told when a player leaves (P1 design §6.3), by who looks after what they played from then on: in
    /// a battle a bot drives their hero; in a skirmish the teammate of their race with the lowest number who is still there
    /// commands their machines, and with nobody of the race left the computer plays it; a Wired run has no stand-in.
    /// </summary>
    /// <remarks>
    /// Online the world has the leave applied when this is asked (<see cref="LockstepSession.PresenceApplied"/>); one whose
    /// turns came too late for too long (P2 design §2.6) is said to lag too far behind, one whose world is being rebuilt (§5.3)
    /// to be back once it is, and anyone else, a lagging player whose line ended too, to have left (<paramref name="why"/>).
    /// </remarks>
    private string LeaveNotice(PlayerId left, LeaveReason why)
    {
        var name = PlayerName(left);
        var players = World.Players;
        var lagged = why == LeaveReason.Lagged;
        if (why == LeaveReason.Rebuilding && World.Battle is not null)
            return Lang.T("{0}'s game is being rebuilt – a bot drives their hero meanwhile", name);
        if (World.Battle is not null)
            return Lang.T(lagged ? "{0} lags too far behind – a bot drives their hero" : "{0} left – a bot drives their hero", name);
        if (World.Wired is not null)
            return Lang.T(lagged ? "{0} lags too far behind" : "{0} left the match", name);
        var race = players.Contains(left) ? players.RaceOf(left) : Player;
        var keeper = players.PlayersOf(race).Where(id => id != left && players[id].Kind == PlayerKind.Human && !players.Away(id))
            .Select(id => (PlayerId?)id).FirstOrDefault();
        return keeper == Me ? Lang.T(lagged ? "{0} lags too far behind – you command their machines" : "{0} left – you command their machines", name)
            : keeper is { } other ? Lang.T(lagged ? "{0} lags too far behind – {1} commands their machines" : "{0} left – {1} commands their machines", name, PlayerName(other))
            : Lang.T(lagged ? "{0} lags too far behind – the computer plays {1}" : "{0} left – the computer plays {1}", name, Lang.T(Look(race).ToString()));
    }

    /// <summary>The name a player of the match is shown by, as the world has it: a bot's seat joined late shows its person's.</summary>
    private string PlayerName(PlayerId player) =>
        World.Players.Contains(player) ? World.Players[player].Name : player.ToString();

    /// <summary>The name a side is shown by: online the names of everyone playing it (as the world has them), else its race's.</summary>
    private string PlayerName(Race race) =>
        Online && World.Players.PlayersOf(race).Select(id => World.Players[id].Name).ToList() is { Count: > 0 } names
            ? string.Join(" & ", names)
            : race.ToString();

    /// <summary>
    /// Hands the relay's messages to the session and takes what is the game's: the seat's key, the agreed end, being taken out
    /// of the match, a rebuild asked for, and the chat. Comings and goings are told when the world has them
    /// (<see cref="Applied"/>), not as they arrive.
    /// </summary>
    private void ReadNetwork()
    {
        if (!Online || _reloading || NetLink.Connection is not { } connection)
            return;
        var newest = _session.NewestBundle;
        while (connection.Inbox.TryRead(out var message))
        {
            _session.Receive(message);
            switch (message)
            {
                case SeatKey key:
                    NetLink.KeepSeat(key.RoomId, key.Player, key.Key);
                    break;
                case MatchEnded ended:
                    _matchEnded ??= ended.Tick;
                    GD.Print($"net: the match ended at tick {ended.Tick} (this world at {World.Tick}, decided at {_decidedTick?.ToString() ?? "-"})");
                    break;
                case LeftMatch left:
                    TakenOut(left.Reason);
                    break;
                case Refused refused when _rejoinRoom is not null && !_reloading:
                    RejoinRefused(refused);
                    break;
                // The world is rebuilt from the relay's log in a new scene, which reads everything after this from the inbox.
                case MatchResumed resumed:
                    Rebuild(resumed);
                    return;
                case Chat chat:
                    _hud.Chat.Receive(chat);
                    break;
            }
        }
        if (_session.NewestBundle != newest)
            _bundleAt = Time.GetTicksMsec() / 1000.0;
        Ended();
    }

    /// <summary>
    /// A coming or going as the world applied it, at its tick (P2 design §4.4): who left, and who looks after what they played;
    /// who is back; who joined a bot's seat late; who lags, and who is on time again. What happened before this player came back
    /// into the match is no news, nor is the player's own leave at that very tick: in a battle the relay hands the hero to a bot
    /// while the world is being rebuilt (P2 design §5.3), which is this coming back, not a leave of theirs.
    /// </summary>
    private void Applied(NetMessage change)
    {
        var resumed = MatchRequest.Current.ResumeFrom ?? 0;
        switch (change)
        {
            // This player's own leave mid-match: their turns came too late for too long, and the hero is the bot's for now.
            case PlayerLeft left when left.Player == Me:
                if (left.FromTick > resumed || MatchRequest.Current.ResumeFrom is null)
                    LostTheHero();
                break;
            case PlayerLeft left when left.FromTick >= resumed:
                _hud.Message(LeaveNotice(left.Player, left.Why));
                GD.Print($"net: notice: {LeaveNotice(left.Player, left.Why)}");
                PictureSoon($"left-{left.Player}", 1);
                break;
            // Back after a rebuild, a late join or a handover: the hero is this player's again, driven from now on.
            case PlayerReturned back when back.Player == Me && back.FromTick >= resumed:
            case PlayerJoined joined when joined.Player == Me && joined.FromTick >= resumed:
            case PlayerLagging { Lagging: false } free when free.Player == Me && free.FromTick >= resumed && RebuildPending:
                BackInTheMatch(change is PlayerJoined);
                break;
            case PlayerReturned back when back.FromTick >= resumed:
                _hud.Message(Lang.T("{0} is back", PlayerName(back.Player)));
                break;
            // The world's row is the joiner's now: the name the relay gave them (made unique), and the hero the bot drove.
            case PlayerJoined join when join.FromTick >= resumed:
                _hud.Message(Lang.T("{0} joined and takes over {1}", PlayerName(join.Player), HeroOrSeatName(join.Player)));
                GD.Print($"net: notice: {PlayerName(join.Player)} joined and takes over {HeroOrSeatName(join.Player)}");
                PictureSoon($"joined-{join.Player}", 1);
                break;
            // The mark of this tick counts from the next: what Lagging says now is how it stood before.
            case PlayerLagging lagging when lagging.Player != Me && lagging.FromTick >= resumed && lagging.Lagging != _session.Lagging(lagging.Player):
                _hud.Message(Lang.T(lagging.Lagging ? "{0} is lagging" : "{0} is on time again", PlayerName(lagging.Player)));
                GD.Print($"net: notice: {PlayerName(lagging.Player)} is {(lagging.Lagging ? "lagging" : "on time again")} at tick {lagging.FromTick}");
                if (lagging.Lagging)
                    PictureSoon($"lagging-{lagging.Player}", 1.5);
                break;
        }
    }

    /// <summary>
    /// A seat as a notice names what it plays: in a battle its hero ("3 · Torque"), in the story the Grunt, Ike or Bob, else
    /// the name its row started with.
    /// </summary>
    private string HeroOrSeatName(PlayerId player) =>
        World.Battle is { } run ? HeroLabel(run, player) : StoryGruntName(player) ?? World.Players.Rows.FirstOrDefault(r => r.Id == player)?.Name ?? player.ToString();

    /// <summary>The Grunt at a seat of the story, Ike or Bob (<see cref="StoryReadout.NameOf"/>); null for the Locator's and outside a story.</summary>
    private string? StoryGruntName(PlayerId player) => World.Story is { } story && story.Seats.IndexOf(player) > 0 ? StoryReadout.NameOf(story, player) : null;

    /// <summary>
    /// This player's turns came too late for too long and the relay handed them over (P2 design §2.6): in a battle a bot
    /// drives the hero, and the view leaves first person to look on from behind it until the world has caught up.
    /// </summary>
    private void LostTheHero()
    {
        GD.Print($"net: away from tick {World.Tick} ({LastLeave(Me)?.Why.ToString() ?? "left"})");
        PictureSoon("away", 2);
        if (World.Battle is null || Watching)
            return;
        if (_driven is not null)
            LeaveFirstPerson();
        if (World.HeroOf(Me) is { } hero)
            StartWatching(hero.Id);
    }

    /// <summary>
    /// This player is back in the match (P2 design §5.4, §6.3): rebuilt, joined late, or handed over and on time again. In a run
    /// the hero is driven again, a late joiner told which one they took over; elsewhere what was kept from before the rebuild
    /// (first person) comes back.
    /// </summary>
    private void BackInTheMatch(bool joined)
    {
        _rebuildBack = true;
        GD.Print($"net: back in the match at tick {World.Tick}{(joined ? " (joined)" : "")}");
        PictureSoon("back", 3);
        if (Watching)
            return;
        if (joined && World.Battle is { } run)
            _hud.Message(Lang.T("You take over {0}", HeroLabel(run, Me)));
        // A story's late joiner takes over a Grunt the computer played, Ike or Bob.
        else if (joined && StoryGruntName(Me) is { } grunt)
            _hud.Message(Lang.T("You take over {0}", grunt));
        if (World.Wired is not null)
        {
            if (_watched is not null)
                StopWatching();
            _runBegun = false;
            BeginRun();
            return;
        }
        if (_carriedFirstPerson is { } machine && World.Find<Machine>(machine) is { IsDead: false } && _driven is null)
        {
            Select([machine]);
            EnterFirstPerson();
        }
        _carriedFirstPerson = null;
    }

    /// <summary>
    /// A bundle broke the relay's numbering, which a working line never does: the world takes no more, and the game asks the
    /// relay to rebuild it from its log by the seat's key (P2 design §6.1).
    /// </summary>
    private void Gapped(long expected, long got)
    {
        _rejoinAsked = true;
        if (NetLink.Seat is { } held && NetLink.SeatIn(held.Room) is { } seat)
        {
            _rejoinRoom = seat.Room;
            NetLink.Send(new RejoinMatch(seat.Room, seat.Player, seat.Key));
            GD.Print($"net: bundle {got} came where {expected} was due: rejoining room {seat.Room} by key");
        }
        // Without a key (it never came, or was forgotten) there is no asking back from here: by name the relay gives back only
        // a seat whose player has left it, and this connection holds this one still. Back in the rooms the seat is left, and
        // Join there asks by name.
        else
        {
            GD.Print($"net: bundle {got} came where {expected} was due, and no seat key to rejoin with");
            TakenOut(LostPlace);
        }
    }

    // The match this scene asked to come back into by the seat's key after a gap.
    private int? _rejoinRoom;

    /// <summary>
    /// The relay refused to take this world back by the seat's key after a gap (<see cref="Gapped"/>): out for good or the
    /// match over, it says so; otherwise the key is no use any more and the place is lost, and the match is left for the rooms,
    /// where Join asks by name once this connection has left the seat (asked by name from here, the relay would refuse: the
    /// seat is still this connection's). The key goes either way (<see cref="TakenOut"/>).
    /// </summary>
    private void RejoinRefused(Refused refused)
    {
        GD.Print($"net: the rejoin by key was refused: {refused.Reason}");
        TakenOut(refused.Reason is "you were taken out of that match" or "that match is not running" ? refused.Reason : LostPlace);
    }

    /// <summary>
    /// The relay rebuilds this player's world from its log (P2 design §5.4): a rejoin after a gap or a resync after going out
    /// of step. What the player had in hand is kept (<see cref="ResyncCarry"/>), and behind the loading screen the match scene
    /// starts again from the match the relay names, its world catching up to the live bundles that follow in the inbox.
    /// </summary>
    private void Rebuild(MatchResumed resumed)
    {
        if (resumed.Key is { } key && (NetLink.Seat?.Room ?? _rejoinRoom ?? MultiplayerPage.MatchRoomId) is { } room)
            NetLink.KeepSeat(room, resumed.Player, key);
        if (resumed.Reason == ResumeReason.Resync)
            GD.Print($"net: resync {resumed.Resyncs} from tick {resumed.FromTick}");
        GD.Print($"net: rebuilt from tick {resumed.FromTick} ({resumed.Reason})");
        if (resumed.Player == Me && resumed.Reason != ResumeReason.LateJoin)
            CarryOver();
        _rebuildAssets = _assets;
        MatchRequest.Current = MatchRequest.FromMatch(resumed.Match, NetLink.ClientId, resumed.Player)
            with { Network = resumed.Match, ResumeFrom = resumed.FromTick, Rebuild = resumed.Reason, Resyncs = resumed.Resyncs };
        // This scene neither plays nor records any more, nor says its world is built: the new one does.
        (_reloading, _rejoinAsked, _replaySaved) = (true, true, true);
        var detail = Lang.T(resumed.Reason == ResumeReason.Resync ? "REBUILDING THE MATCH" : "REJOINING THE MATCH");
        if (LoadingScreen.Busy)
            GetTree().ChangeSceneToFile(LoadingScreen.MatchScene);
        else
            LoadingScreen.Show(GetTree(), LoadingScreen.MapName(MatchRequest.Current), detail);
    }

    private bool _reloading;

    /// <summary>
    /// The relay took this game out of the running match (<see cref="LeftMatch"/>), and says why: the world gets no more
    /// bundles, and after a few seconds under the reason the game goes back to the rooms, which say it again
    /// (<see cref="LeaveWhenTakenOut"/>). The seat's key stays where it may take the seat back (the world could not keep up,
    /// or the line could not carry the match) and with the game on another connection that took it; out of step too often the
    /// player is out for good: the key goes, and no recording is kept (P2 design §5.5).
    /// </summary>
    private void TakenOut(string reason)
    {
        if (reason is not (LeftMatch.CannotKeepUp or LeftMatch.SlowLine or LeftMatch.TakenOver))
            NetLink.ForgetSeat();
        if (reason == LeftMatch.OutOfStep)
            _replaySaved = true;
        _takenOut = reason;
        _takenOutAt = Time.GetTicksMsec() / 1000.0;
        GD.Print($"net: taken out of the match: {reason}");
    }

    // Lost the place in the relay's numbering with nothing to come back with.
    private const string LostPlace = "Your game lost its place in the match: join it again from the list.";

    // The line to the relay lost for good (the link gave up after its grace), as the "Connection to the relay lost" banner says.
    private const string LineLost = "Connection to the relay lost";

    private string? _takenOut;
    private double _takenOutAt;
    private double? _lineLostAt;
    private bool _leftForRooms, _leftLineLost;

    /// <summary>
    /// Taken out of the match, or with the line to the relay lost for good, the game does not stand there: five seconds under
    /// the reason, then back to the multiplayer page, which says why and, where the seat's key still takes the match back (the
    /// computer, the line or the link could not keep up), that Join does (P2 design §5.5, §6.1).
    /// </summary>
    private void LeaveWhenTakenOut()
    {
        if (_leftForRooms || _decidedTick is not null)
            return;
        var now = Time.GetTicksMsec() / 1000.0;
        if (_takenOut is null && !NetLink.Connected)
            _lineLostAt ??= now;
        var reason = _takenOut ?? (_lineLostAt is not null ? LineLost : null);
        var since = _takenOut is not null ? _takenOutAt : _lineLostAt ?? now;
        if (reason is null || now - since < 5)
            return;
        (_leftForRooms, _leftLineLost) = (true, reason == LineLost);
        // The link that gave up is let go of here, so that the page opens offline with what it is told rather than saying so itself.
        if (_leftLineLost)
            _ = NetLink.DisconnectAsync();
        var back = reason is LeftMatch.CannotKeepUp or LeftMatch.SlowLine or LineLost && NetLink.Seat is not null;
        var told = HangarText.Reason(Lang.T(reason));
        if (back)
            told = (told.EndsWith('.') ? told : told + ".") + " " + Lang.T("Join the match again from the list to play on.");
        MultiplayerPage.Tell(told);
        GD.Print($"net: back to the rooms: {reason}");
        ExitToMenus();
    }

    /// <summary>
    /// Where replays are kept: <c>replays/</c> next to the game, or for automated checks the folder of
    /// MACHINES_REPLAY_DIR=&lt;folder&gt;, so that test runs leave the player's own replays alone.
    /// </summary>
    public static string ReplayFolder => System.Environment.GetEnvironmentVariable("MACHINES_REPLAY_DIR") is { Length: > 0 } other
        ? other
        : System.IO.Path.Combine(Paths.Root, "replays");

    /// <summary>
    /// Keeps the match as a replay in <see cref="ReplayFolder"/>: the setup and every turn, which the
    /// deterministic simulation turns back into the same match.
    /// </summary>
    private void SaveReplay()
    {
        // A match gone on from a saved state has no recording of what came before it.
        if (_replaySaved || Watching || World.Tick == 0 || _putBack)
            return;
        _replaySaved = true;
        try
        {
            var folder = ReplayFolder;
            Directory.CreateDirectory(folder);
            // Online the delay changes with the relay's bundles and the world never sees it: the match is recorded with the
            // one it started with, and plays back in turn mode as it was played (P2 design §4.4).
            var match = MatchRequest.Current.ToMatchInfo(_seed, MatchRequest.Current.Network?.InputDelay ?? _session.InputDelay, World.Terrain?.Fingerprint());
            var file = System.IO.Path.Combine(folder, $"{DateTime.Now:yyyy-MM-dd_HH-mm}_{match.Scenario}{Replay.Extension}");
            new Replay(match, _session.Played, World.Tick, _session.Presence).Save(file);
            // Not in a battle, where the line stood over the victory banner; the file is written all the same.
            if (World.Battle is null)
                _hud.Message(Lang.T("Replay saved: {0}", System.IO.Path.GetFileName(file)));
        }
        catch (IOException exception)
        {
            _hud.Message(Lang.T("Replay not saved: {0}", exception.Message));
        }
    }

    // ---- the in-game menus (MachGuiCtxInGameOptions) ------------------------------------------

    /// <summary>Where saved games go, as replays that end where the game was saved.</summary>
    public static string SaveFolder => System.IO.Path.Combine(Paths.Root, "saves");

    public const string SaveExtension = ".msave";

    private InGameMenu? _menu;
    private bool _pausedBeforeMenu;

    // When the match was decided, and whether its statistics have come up.
    private double? _decidedAt;
    private bool _statisticsShown;

    // Esc or Space cut the wait for the statistics short.
    private bool _endSkipped;

    /// <summary>The game stands still two seconds after it was decided (MachInGameScreen::actualGameState).</summary>
    public bool MatchOver => _decidedAt is { } at && !Watching && Time.GetTicksMsec() / 1000.0 - at > 2;

    /// <summary>A mission of the campaign's first system (MachGuiDbScenario::isTrainingScenario).</summary>
    private static bool Training => Campaign.IsCampaign(MatchRequest.Current) && Campaign.Catalogue.Campaign.FirstOrDefault() is { } system
        && system.Planets.SelectMany(p => p.Scenarios).Any(s => s.Name.Equals(MatchRequest.Current.Scenario, StringComparison.OrdinalIgnoreCase));

    // How it ended, in the bitmap of MachWorldViewWindow::doDisplay.
    private string EndPicture => World.Won(Player) ? Training ? "misc/complete.bmp" : "misc/victory.bmp" : Training ? "misc/failed.bmp" : "misc/defeat.bmp";

    /// <summary>Opens the menus over the match (Esc, F10, the return button); a game on this machine waits meanwhile.</summary>
    public void OpenMenu() => OpenMenu(statistics: false);

    private void OpenMenu(bool statistics, bool debriefing = false)
    {
        if (_menu is not null && IsInstanceValid(_menu))
            return;
        _pausedBeforeMenu = Paused;
        if (!Online)
            Paused = true;
        var layer = new CanvasLayer { Layer = 10, Name = "Menus" };
        AddChild(layer);
        _menu = new InGameMenu(this, statistics, debriefing);
        _menu.SetAnchorsPreset(Control.LayoutPreset.FullRect);
        layer.AddChild(_menu);
        _rig.Active = false;
        // Over a run's first person (driving or down) the mouse comes free for the menus, as over the hangar.
        Input.MouseMode = Input.MouseModeEnum.Visible;
    }

    /// <summary>Back to the match from the menus.</summary>
    public void CloseMenu()
    {
        if (_menu is null || !IsInstanceValid(_menu))
            return;
        _menu.GetParent().QueueFree();
        _menu = null;
        _rig.Active = _driven is null && !_heroDown && _watched is null;
        if (_driven is not null && !_heroDown && _watched is null)
            CaptureDrivingMouse();
        else if (_heroDown || _watched is not null)
            Input.MouseMode = Input.MouseModeEnum.Captured;
        if (!Online)
            Paused = _pausedBeforeMenu;
    }

    /// <summary>Whether this match can be restarted: a game on this machine, still going on.</summary>
    public bool CanRestart => !Online && !Watching && World.Winner is null && World.Wired is not { Phase: Machines.Sim.Survival.WiredPhase.Ended } && World.Battle is null;

    /// <summary>Whether it can be saved now; a story not under a film or once the chapter is over.</summary>
    public bool CanSave => CanRestart && (World.Story is null || CanSaveStory);

    /// <summary>The match so far, saved under <paramref name="name"/>; null when it went well, otherwise why not.</summary>
    public string? SaveGame(string name)
    {
        try
        {
            Directory.CreateDirectory(SaveFolder);
            if (World.Story is not null)
            {
                var chosen = System.IO.Path.GetInvalidFileNameChars();
                SaveStory(SaveFile(new string(name.Select(c => chosen.Contains(c) ? '_' : c).ToArray())), wait: true);
                return null;
            }
            var match = MatchRequest.Current.ToMatchInfo(_seed, _session.InputDelay, World.Terrain?.Fingerprint());
            var invalid = System.IO.Path.GetInvalidFileNameChars();
            var file = System.IO.Path.Combine(SaveFolder, new string(name.Select(c => invalid.Contains(c) ? '_' : c).ToArray()) + SaveExtension);
            new Replay(match, _session.Played, World.Tick, _session.Presence).Save(file);
            return null;
        }
        catch (Exception exception) when (exception is IOException or UnauthorizedAccessException or NotSupportedException)
        {
            return exception.Message;
        }
    }

    /// <summary>Leaves this match for a saved one.</summary>
    public string? LoadGame(string path)
    {
        try
        {
            // The saved game's first person plays on.
            MatchRequest.Current = MatchRequest.ForSaved(path);
            GetTree().ChangeSceneToFile("res://scenes/Main.tscn");
            return null;
        }
        catch (Exception exception) when (exception is IOException or System.Text.Json.JsonException)
        {
            return FilesPage.Why(exception);
        }
    }

    /// <summary>The same scenario again from the start (the Restart button), from new places where they were drawn at random.</summary>
    public void Restart()
    {
        MatchRequest.Current = MatchRequest.Current.Again(new Random());
        GetTree().ChangeSceneToFile("res://scenes/Main.tscn");
    }

    /// <summary>Back to the main menu (the Exit Game button, F10 used to), keeping a replay of the match.</summary>
    public void ExitToMenus() => ExitToMenus(home: false);

    /// <summary>The same, and with <paramref name="home"/> to the main page itself rather than where the match was set up.</summary>
    public void ExitToMenus(bool home)
    {
        SaveStoryOnLeaving();
        SaveReplay();
        if (Online)
        {
            NetLink.Send(new LeaveRoom());
            // Left on purpose: the seat is not taken back by key from the multiplayer page. A seat this player's game took back
            // on another connection is that game's now, and its key (the same, in the same settings) stays for it; taken out
            // for a world or a line too slow, or gone back to the rooms with the line lost, the key takes the seat back from the
            // page.
            if (!_leftLineLost && _takenOut is not (LeftMatch.TakenOver or LeftMatch.CannotKeepUp or LeftMatch.SlowLine))
                NetLink.ForgetSeat();
        }
        // The menus open where the match was set up: the choice of mission, the skirmish setup or the rooms.
        if (!Watching && !home)
            MenuScreens.StartPage = Online ? "multiplayer" : World.Story is not null ? "story" : World.Arena is { } arena ? arena.Proving is null ? "arena" : "singleplayer" : World.Battle is not null ? "pod" : World.Proving ? "singleplayer" : World.Wired is not null ? "hangar" : Campaign.IsCampaign(MatchRequest.Current) ? "missions" : "skirmish";
        GetTree().ChangeSceneToFile("res://scenes/Menu.tscn");
    }

    /// <summary>
    /// A campaign mission played to its end goes into the campaign player's progress (MachGuiStartupScreens's
    /// contextVictory and contextDefeat): its score, and for a win the flags it set and the machines it saves.
    /// </summary>
    private void RecordCampaign()
    {
        if (!Campaign.IsCampaign(MatchRequest.Current) || Watching || Online || Campaign.Entry(MatchRequest.Current.Scenario) is not { } mission)
            return;
        var progress = CampaignProgress.Load();
        if (progress.CurrentPlayer is not { } player)
            return;
        var won = World.Won(Player);
        player.Record(mission.Name, won, World.Races[Player].Score.Gross, World.Script?.FlagsSet ?? [],
            won && mission.SaveMachines is { } race ? MissionScript.Survivors(World, race) : null);
        try
        {
            progress.Save();
        }
        catch (IOException exception)
        {
            _hud.Message(Lang.T("The campaign progress was not saved: {0}", exception.Message));
        }
    }

    /// <summary>After a campaign mission: its film of victory or defeat when it has one (WIN, LOSE), then the debriefing.</summary>
    private void ShowCampaignEnding()
    {
        var won = World.Won(Player);
        if (Campaign.Media(_assets.GameFolder, Campaign.Entry(MatchRequest.Current.Scenario)?.Media.GetValueOrDefault(won ? "WIN" : "LOSE")) is { } film)
            FilmScreen.Play(GetTree(), film, () =>
            {
                if (IsInstanceValid(this))
                    OpenMenu(statistics: false, debriefing: true);
            });
        else
            OpenMenu(statistics: false, debriefing: true);
    }

    /// <summary>The scenario's briefing text from the game copy, when there is one.</summary>
    public string? BriefingText()
    {
        var request = MatchRequest.Current;
        var catalogue = System.IO.Path.Combine(Paths.OriginalData, "sceninfo.dat");
        if (!File.Exists(catalogue))
            return null;
        var entry = ScenarioCatalogueParser.Load(catalogue).AllScenarios
            .FirstOrDefault(s => s.Name.Equals(request.Scenario, StringComparison.OrdinalIgnoreCase) && s.Planet.Equals(request.Planet, StringComparison.OrdinalIgnoreCase))
            ?? ScenarioCatalogueParser.Load(catalogue).AllScenarios
                .FirstOrDefault(s => s.Name.Equals(request.Scenario, StringComparison.OrdinalIgnoreCase));
        return entry is null ? null : _assets.MenuText(entry.Text);
    }

    // ---- cameras (MachCameras) --------------------------------------------------------------

    /// <summary>Whether the player drives a machine in first person.</summary>
    public bool InFirstPerson => _driven is not null;

    // The zenith camera's pitch and distance while the ground camera is in use.
    private (float Pitch, float Distance)? _zenith;

    /// <summary>Whether the zenith camera (looking down from high up) is in use rather than the ground camera.</summary>
    public bool ZenithCamera => _zenith is null;

    /// <summary>The height of the ground the camera looks at, under the middle of the view.</summary>
    public float ViewLevel => _rig.Position.Y;

    /// <summary>
    /// Switches between the zenith camera and the ground camera, low over the ground looking ahead
    /// (MachCameras::useGroundCamera; 2 and 0 on the number pad).
    /// </summary>
    public void ToggleCamera() => UseZenithCamera(!ZenithCamera);

    private void UseZenithCamera(bool zenith)
    {
        if (zenith == ZenithCamera)
            return;
        // A box being drawn goes with the camera it was drawn in.
        if (_banding)
            EndBand();
        if (zenith && _zenith is { } before)
        {
            (_rig.Pitch, _rig.Distance) = before;
            _zenith = null;
        }
        else if (!zenith)
        {
            _zenith = (_rig.Pitch, _rig.Distance);
            (_rig.Pitch, _rig.Distance) = (9, 28);
        }
        _rig.Ground = !zenith;
    }

    /// <summary>Where the mouse ray meets the ground, in original ground coordinates.</summary>
    public NVector2? GroundAt(Vector2 screen)
    {
        var camera = GetViewport().GetCamera3D();
        var hit = HeightField.Current?.Hit(camera.ProjectRayOrigin(screen), camera.ProjectRayNormal(screen));
        if (hit is not { } point)
            return null;
        // The hills beyond the edge (Borderland) are scenery: pointing at them means the rim before them.
        return _rig.LandBeyond
            ? new NVector2(Mathf.Clamp(point.X, 1, World.Planet.Surface.Width - 1), Mathf.Clamp(point.Z, 1, World.Planet.Surface.Depth - 1))
            : new NVector2(point.X, point.Z);
    }

    /// <summary>
    /// The actor under the cursor: the nearest whose model the cursor's ray meets, part by part, before it meets the
    /// ground (MachWorldViewWindow::dispatchCursor); failing that, a machine within a few pixels of it, so that small
    /// ones far off can still be picked. The machine being driven is looked out of, never at.
    /// </summary>
    public Actor? ActorAt(Vector2 screen)
    {
        // In the dark of the fog of war nothing can be picked (MachContinentMap::cursorInFogOfWar).
        if (Fog?.Blind == true)
            return null;
        var camera = GetViewport().GetCamera3D();
        var (from, direction) = (camera.ProjectRayOrigin(screen), camera.ProjectRayNormal(screen));
        ActorView? best = null;
        // The ground camera in a building sees only what is in there: the machines inside, nearest first.
        if (_cameraInside is { } room)
        {
            var near = camera.Far;
            foreach (var machine in World.Machines.Where(m => m.Inside == room))
                if (_views.TryGetValue(machine.Id, out var view) && view.Hit(from, direction) is { } distance && distance < near)
                {
                    near = distance;
                    best = view;
                }
            return best is null ? null : World.Find(best.ActorId);
        }
        var nearest = HeightField.Current?.Hit(from, direction) is { } ground ? from.DistanceTo(ground) : camera.Far;
        foreach (var view in _views.Values)
        {
            if (view.ActorId != _driven?.Id && view.Hit(from, direction) is { } distance && distance < nearest)
            {
                nearest = distance;
                best = view;
            }
        }
        if (best is not null)
            return World.Find(best.ActorId);

        var closest = 8f;
        foreach (var view in _views.Values)
        {
            if (!view.Visible || view.IsBuilding || view.ActorId == _driven?.Id || camera.IsPositionBehind(view.Centre))
                continue;
            var off = camera.UnprojectPosition(view.Centre).DistanceTo(screen);
            if (off < closest)
            {
                closest = off;
                best = view;
            }
        }
        return best is null ? null : World.Find(best.ActorId);
    }

    /// <summary>The found mineral site whose ore hologram the cursor's ray meets before anything else, if any.</summary>
    private MineralSiteState? SiteAt(Vector2 screen)
    {
        if (Fog?.Blind == true)
            return null;
        var camera = GetViewport().GetCamera3D();
        var (from, direction) = (camera.ProjectRayOrigin(screen), camera.ProjectRayNormal(screen));
        var nearest = HeightField.Current?.Hit(from, direction) is { } ground ? from.DistanceTo(ground) : camera.Far;
        MineralSiteState? best = null;
        foreach (var (id, hologram) in _holograms)
        {
            if (ActorView.PartsHit(hologram, from, direction) is { } distance && distance < nearest)
            {
                nearest = distance;
                best = World.Sites[id];
            }
        }
        return best;
    }

    // For automated checks: MACHINES_SCREENSHOT_POINT=x,y (screen pixels) stands in for the mouse when hovering.
    internal static readonly Vector2? PointedForScreenshot =
        System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT_POINT")?.Split(',') is [var x, var y]
            ? new Vector2(float.Parse(x, System.Globalization.CultureInfo.InvariantCulture), float.Parse(y, System.Globalization.CultureInfo.InvariantCulture))
            : null;

    // What the mouse points at in the world this frame, and the view drawn in blue for it.
    private Actor? _hovered;
    private ActorView? _highlighted;

    /// <summary>
    /// Finds what the mouse points at once a frame: the actor there gets the blue box unless it is selected
    /// (MachLog::HIGHLIGHTED), and the prompt line names it, or the ore left in a deposit (displayActorPromptText).
    /// </summary>
    private void UpdateHover()
    {
        var mouse = PointedForScreenshot ?? GetViewport().GetMousePosition();
        // A film points at nothing, wherever the mouse is; nor does the view looking on through a hero in a battle (the captured
        // mouse sits in the middle of the screen, on the hero it follows).
        var inWorld = _driven is null && _watched is null && Cinematic.Asked is null && (PointedForScreenshot is not null || GetViewport().GuiGetHoveredControl() is null);
        var onMap = _driven is null && _watched is null ? _hud.Panel.PointedOnMap : null;
        _hovered = onMap is { } map ? map.Actor : inWorld ? ActorAt(mouse) : null;
        _hoveredArtefact = inWorld && _hovered is null ? ArtefactAt(mouse) : null;
        _hoveredDebris = onMap?.Wreck ?? (inWorld && _hovered is null ? DebrisAt(mouse) : null);
        var deposit = inWorld && _hovered is null && _hoveredArtefact is null && _hoveredDebris is null ? SiteAt(mouse) : null;
        _pointed = onMap ?? new Pointed(_hovered ?? _hoveredArtefact, _hoveredDebris, inWorld ? GroundAt(mouse) : null, deposit is not null);
        var view = _hovered is not null ? _views.GetValueOrDefault(_hovered.Id) : null;
        if (view != _highlighted)
        {
            if (_highlighted is not null && IsInstanceValid(_highlighted))
                _highlighted.Highlighted = false;
            _highlighted = view;
        }
        if (view is not null)
            view.Highlighted = !view.Selected;
        _hud.Panel.Prompt = !inWorld && onMap is null ? null
            : _hovered is not null ? _hud.Panel.PromptFor(_hovered)
            : _hoveredArtefact is { } artefact ? _hud.Panel.PromptFor(artefact)
            : _hoveredDebris is { } wreck ? Lang.T("Debris   {0} BMU", wreck.Quantity)
            : deposit is { } site ? ClassicPanel.DepositPrompt(site)
            : null;
        // Pointed at with nothing selected, an actor shows in the single icon (MachInGameScreen::highlightActor).
        _hud.Panel.Highlighted = _hovered;
        _hud.Panel.CommandPrompt = _inHand is { } hand ? Lang.T(hand.Message) : _placing is not null ? PlacementPrompt() : null;
    }

    // The wreck the mouse points at this frame, when no actor is in front of it.
    private DebrisState? _hoveredDebris;

    // The artefact the mouse points at this frame, when no actor is in front of it.
    private Artefact? _hoveredArtefact;

    /// <summary>The selected scavengers (level-3 resource carriers), which gather wreckage.</summary>
    private List<int> SelectedScavengers() => SelectedMachines().Where(m => m.IsScavenger).Select(m => m.Id).ToList();

    /// <summary>Moves the strategy camera over a ground point.</summary>
    public void LookAt(NVector2 point) => _rig.Position = new Vector3(point.X, 0, point.Y);

    public void Select(List<int> ids)
    {
        _squadronSelected = null;
        foreach (var id in _selection)
            if (_views.TryGetValue(id, out var view)) view.Selected = false;
        _selection.Clear();
        _selection.AddRange(ids.Where(id => World.Find(id) is not null));
        foreach (var id in _selection)
            if (_views.TryGetValue(id, out var view)) view.Selected = true;
        // The first selected machine answers, as in the original.
        if (SelectedMachines().FirstOrDefault() is { } first && SoundTable.VoiceOf(first) is { } voice)
            _audio.Say($"VID_{voice}_SELECTED");
    }

    // ---- squadrons and initiative ---------------------------------------------------------------

    /// <summary>The selected machines become squadron <paramref name="squad"/>, whose old members are let go.</summary>
    public void FormSquadron(int squad)
    {
        Order(new FormSquadronCommand(Player, SelectedMachines().Select(m => m.Id).ToList(), squad));
        _hud.Message(Lang.T("Squadron {0} formed", squad));
        // Orders go through its commander from now on (MachGuiFormSquadronCommand: applyCommandToSquadron).
        _squadronSelected = squad;
    }

    /// <summary>
    /// The members of squadron <paramref name="squad"/> are selected (those inside an APC or a lab stay out); until
    /// the selection changes, orders go to it through its commander (MachInGameScreen::applyCommandToSquadron).
    /// </summary>
    public void SelectSquadron(int squad)
    {
        Select(World.Machines.Where(m => m.Race == Player && m.Squad == squad && InOwnSquads(m) && m.Inside is null).Select(m => m.Id).ToList());
        _squadronSelected = squad;
    }

    /// <summary>
    /// Whose squadrons the player's numbers 0 to 9 are (<see cref="GameWorld.SquadScope"/>): in a race of several commanders
    /// their own, so that each has all ten; else, null, the whole race's, as always.
    /// </summary>
    public PlayerId? SquadOwner => World.SquadScope(Player, Me);

    /// <summary>Whether a machine of the race is in the squadrons the player's numbers name.</summary>
    public bool InOwnSquads(Machine machine) => SquadOwner is not { } owner || machine.Owner == owner;

    // The squadron picked by its number or from the bank, while the selection is still just that.
    private int? _squadronSelected;

    /// <summary>
    /// An order for the selected squadron goes through its commander when it has one (MachGuiCommand::apply in the
    /// squadron context); orders that are not for machines go as they are.
    /// </summary>
    private Command ThroughCommander(Command command) =>
        _squadronSelected is { } squad && World.CommanderOf(Player, SquadOwner, squad) is not null && command is MoveCommand or AttackCommand
            or AttackMoveCommand or StopCommand or ConstructCommand or LocateCommand or PatrolCommand or HealCommand or RepairCommand
            or CaptureCommand or DeconstructCommand or RecycleCommand or StandGroundCommand or DefConCommand
            or DropLandMinesCommand or RefillLandMinesCommand or CamouflageCommand or FollowCommand or SeriesCommand
            ? new SquadronCommand(Player, squad, command)
            : command;

    /// <summary>The initiative of the selection: which of low, normal and high DefCon its machines have.</summary>
    public (bool Low, bool Normal, bool High) Initiative()
    {
        var machines = SelectedMachines().ToList();
        return (machines.Any(m => m.DefCon == DefCon.Low), machines.Any(m => m.DefCon == DefCon.Normal), machines.Any(m => m.DefCon == DefCon.High));
    }

    // From normal, the initiative steps on towards high or towards low, turning round at either end.
    private bool _initiativeToHigh = true;

    /// <summary>
    /// Steps the selection's initiative as the original's button did (MachGuiDefconCommand::doApply): a mixed
    /// selection goes all to the higher DefCon, low to normal, high to normal, normal on to high or low in turn.
    /// </summary>
    public void CycleInitiative()
    {
        var (low, normal, high) = Initiative();
        if (!low && !normal && !high)
            return;
        if (low && !normal && !high)
            _initiativeToHigh = true;
        else if (high && !normal && !low)
            _initiativeToHigh = false;
        var next = (low, normal, high) switch
        {
            (_, _, true) when low || normal => DefCon.High,
            (true, true, false) => DefCon.Normal,
            (true, false, false) => DefCon.Normal,
            (false, true, false) => _initiativeToHigh ? DefCon.High : DefCon.Low,
            _ => DefCon.Normal,
        };
        Order(new DefConCommand(Player, SelectedMachines().Select(m => m.Id).ToList(), next));
        // Its own result counts for the next step (the original's update() on the new settings).
        if (next is DefCon.Low)
            _initiativeToHigh = true;
        else if (next is DefCon.High)
            _initiativeToHigh = false;
    }

    /// <summary>The first of the ordered machines acknowledges: moving, tasked or attacking.</summary>
    private void Acknowledge(IEnumerable<Machine> machines, string report)
    {
        if (machines.FirstOrDefault() is { } first && SoundTable.VoiceOf(first) is { } voice)
            _audio.Say($"VID_{voice}_{report}");
    }

    /// <summary>The selected machines the player may order: of their race, and in a race of several commanders their own or kept ones.</summary>
    public IEnumerable<Machine> SelectedMachines() =>
        _selection.Select(World.Find<Machine>).OfType<Machine>().Where(m => m.Race == Player && MayOrder(m));

    /// <summary>
    /// Right click: the right order for each selected machine and what was clicked. It goes to the machines
    /// themselves even for a squadron: the original's default command had no admin version.
    /// </summary>
    private void OrderAt(Vector2 screen)
    {
        // With Alt held, or nothing but buildings selected, it does what the cursor shows.
        var (ctrl, alt) = (Input.IsKeyPressed(Key.Ctrl), Input.IsKeyPressed(Key.Alt));
        if (alt || !SelectedMachines().Any())
        {
            var at = PointedAt(screen);
            if (AimAt(at, ctrl, alt) is var aim && aim is not (Aim.Select or Aim.Menu or Aim.Invalid) && (!alt || aim is Aim.Move or Aim.Follow or Aim.Recycle
                or Aim.Deconstruct or Aim.Treachery or Aim.Deploy or Aim.AssemblyPoint or Aim.EnterBuilding or Aim.Attack))
            {
                Carry(aim, at, ctrl, shift: false);
                return;
            }
        }
        var squadron = _squadronSelected;
        _squadronSelected = null;
        try
        {
            DefaultOrderAt(screen);
        }
        finally
        {
            _squadronSelected = squadron;
        }
    }

    private void DefaultOrderAt(Vector2 screen)
    {
        var machines = SelectedMachines().ToList();
        if (machines.Count == 0)
            return;
        var target = ActorAt(screen);
        var ground = GroundAt(screen);
        List<int> Ids(Func<Machine, bool> which) => machines.Where(which).Select(m => m.Id).ToList();

        if (target is not null && World.AreEnemies(Player, target.Race))
        {
            // Constructors take enemy buildings over, spies slip into enemy labs to steal research; everyone armed
            // attacks. A Wired hero on either is a fighter (RoleOf).
            var capturers = target is Construction { Complete: true } ? Ids(m => RoleOf(m) == "CONSTRUCTOR") : [];
            if (capturers.Count > 0)
                Order(new CaptureCommand(Player, capturers, target.Id));
            var spies = target is Construction { Complete: true } lab && lab.IsType("HARDWARE_LAB") ? Ids(m => RoleOf(m) == "SPY_LOCATOR") : [];
            if (spies.Count > 0)
                Order(new EnterLabCommand(Player, spies, target.Id));
            Order(new AttackCommand(Player, Ids(m => m.CanFight), target.Id));
            Order(new MoveCommand(Player, Ids(m => !m.CanFight && !capturers.Contains(m.Id) && !spies.Contains(m.Id)), target.Position));
            Acknowledge(machines.Where(m => m.CanFight), "TARGET_ENEMY");
            return;
        }

        // An artefact is neutral to every race, so the armed machines attack it, as the cursor showed.
        if (target is null && ArtefactAt(screen) is { } artefact && World.CanAttack(Player, artefact) && machines.Any(m => m.CanFight))
        {
            Order(new AttackCommand(Player, Ids(m => m.CanFight), artefact.Id));
            Order(new MoveCommand(Player, Ids(m => !m.CanFight), artefact.Position));
            Acknowledge(machines.Where(m => m.CanFight), "TARGET_ENEMY");
            return;
        }

        if (target is Machine patient && patient.Race == Player && patient.HitPoints < patient.MaxHitPoints
            && machines.Any(m => m.CanHeal && m.Id != patient.Id))
        {
            Order(new HealCommand(Player, Ids(m => m.CanHeal && m.Id != patient.Id), patient.Id));
            Acknowledge(machines.Where(m => m.CanHeal), "TASKED");
            return;
        }

        if (target is Machine apc && apc.Race == Player && apc.IsType("APC") && machines.Any(m => m.Id != apc.Id && !m.IsType("APC")))
        {
            Order(new BoardCommand(Player, Ids(m => m.Id != apc.Id && !m.IsType("APC")), apc.Id));
            Acknowledge(machines, "TASKED");
            return;
        }

        if (target is Construction building && building.Race == Player)
        {
            var rest = machines.Select(m => m.Id).ToHashSet();
            if (!building.Complete)
            {
                var constructors = Ids(m => RoleOf(m) == "CONSTRUCTOR");
                Order(new ConstructCommand(Player, constructors, building.Id));
                rest.ExceptWith(constructors);
            }
            else if (building.HitPoints < building.MaxHitPoints)
            {
                var constructors = Ids(m => RoleOf(m) == "CONSTRUCTOR");
                Order(new RepairCommand(Player, constructors, building.Id));
                rest.ExceptWith(constructors);
            }
            if (building.IsType("HARDWARE_LAB"))
            {
                var technicians = Ids(m => m.Spec.Type == "TECHNICIAN");
                Order(new EnterLabCommand(Player, technicians, building.Id));
                rest.ExceptWith(technicians);
            }
            if (building.IsType("MINE"))
            {
                var store = World.Constructions.Where(c => c.Race == Player && c.Complete && c.Spec.Type is "SMELTER" or "POD")
                    .MinBy(c => NVector2.Distance(c.Position, building.Position));
                var carriers = Ids(m => m.Spec.Type == "RESOURCE_CARRIER");
                if (store is not null)
                    Order(new TransportCommand(Player, carriers, building.Id, store.Id));
                rest.ExceptWith(carriers);
            }
            // Whoever fits goes in, with a building that has a floor behind its door (MachGuiMoveCommand::applyEnterBuilding).
            var entering = machines.Where(m => rest.Contains(m.Id) && World.CanEnter(m, building)).Select(m => m.Id).ToList();
            if (entering.Count > 0)
            {
                Order(new EnterGarrisonCommand(Player, entering, building.Id));
                rest.ExceptWith(entering);
            }
            if (rest.Count > 0)
                Order(new MoveCommand(Player, rest.ToList(), building.Position));
            Acknowledge(machines, "TASKED");
            return;
        }

        // Scavengers go to gather the wreck clicked; the others drive onto it.
        if (DebrisAt(screen) is { } wreck && SelectedScavengers() is { Count: > 0 } scavengers)
        {
            Order(new ScavengeCommand(Player, scavengers, [wreck.Id]));
            if (Ids(m => !m.IsScavenger) is { Count: > 0 } helpers)
                Order(new MoveCommand(Player, helpers, wreck.Position));
            Acknowledge(machines, "TASKED");
            return;
        }

        if (ground is not { } point)
            return;
        // Ground no one can stand on (the no-entry cursor) refuses the order with the original's bad click.
        if (!World.Nav.IsFree(point, machines.Any(GameWorld.CrossesWater)))
        {
            _audio.PlayGui("gui/sounds/clickbad.wav");
            return;
        }
        var locators = Ids(m => RoleOf(m) == "GEO_LOCATOR");
        if (locators.Count > 0)
            Order(new LocateCommand(Player, locators, point));
        var others = Ids(m => RoleOf(m) != "GEO_LOCATOR");
        if (Input.IsKeyPressed(Key.Ctrl))
            Order(new AttackMoveCommand(Player, others, point));
        else
            Order(new MoveCommand(Player, others, point));
        Acknowledge(machines, "MOVING");
    }

    // ---- building placement ---------------------------------------------------------------------

    public void BeginPlacement(string type, string? subType, int level)
    {
        CancelPlacement();
        _placing = (type, subType, level);
        _placingOrientation = 0;
        _ghost = new Ghost(this, type, subType, level);
        _hud.Message("Left click to place, Space to turn, right click to cancel");
    }

    private void CancelPlacement()
    {
        _placing = null;
        _placingAt = null;
        _placingWhy = null;
        _placedAt.Clear();
        _joined.Clear();
        _ghost?.Remove();
        _ghost = null;
    }

    private void UpdateGhost()
    {
        if (_placing is not { } p || _ghost is null || GroundAt(PointedForScreenshot ?? GetViewport().GetMousePosition()) is not { } at)
            return;
        // With Ctrl held the building stays where it is and turns to face the mouse (MachGuiConstructCommand).
        if (Input.IsKeyPressed(Key.Ctrl) && _placingAt is { } held)
        {
            var away = at - held;
            if (away != NVector2.Zero)
                _placingOrientation = 90 * (Math.Abs(away.X) >= Math.Abs(away.Y) ? away.X >= 0 ? 0 : 2 : away.Y >= 0 ? 1 : 3);
            at = held;
        }
        _placingAt = at;
        // A mine goes where the mouse is, as anything else: anywhere near a found site will do (MachGuiConstructCommand
        // never moved it onto the site).
        _placingWhy = WhyNotHere(p, at);
        _ghost.Show(at, _placingOrientation, _placingWhy is null);
    }

    /// <summary>
    /// A building as it would stand, see-through, to place it by: green where it may stand, red and flashing four times a
    /// second where not, placed and turned as the building's own view will be (ActorView). Built from its rig, its pads lie
    /// printed on the ground as the building's will, once where it first stands, reaching far enough up and down to lie on
    /// the ground wherever it is taken. The constructors' placing and a constructor hero's towers (Game.Towers) both use it,
    /// the towers in tints of their own.
    /// </summary>
    private sealed class Ghost
    {
        /// <summary>The placing's tints: a light green where it may stand, a light red where not.</summary>
        public static readonly Color Allowed = new(0.3f, 1, 0.3f, 0.4f), Refused = new(1, 0.25f, 0.2f, 0.4f);

        private readonly Color _allowed, _refused;

        private readonly StandardMaterial3D _material = new()
        {
            Transparency = BaseMaterial3D.TransparencyEnum.Alpha,
            ShadingMode = BaseMaterial3D.ShadingModeEnum.Unshaded,
        };

        private readonly Node3D _model;
        private bool _printed;

        /// <param name="allowed">The tint where it may stand; the placing's if null.</param>
        /// <param name="refused">The tint where it may not; the placing's if null.</param>
        public Ghost(Game game, string type, string? subType, int level, Color? allowed = null, Color? refused = null)
        {
            (_allowed, _refused) = (allowed ?? Allowed, refused ?? Refused);
            _material.AlbedoColor = _allowed;
            var spec = game.World.Data.Parm.Construction(subType is null ? type : $"{type} {subType}");
            var (id, size) = ActorView.ModelOf(new Construction(0, Player, NVector2.Zero, spec, spec.Level(level), 0));
            _model = game._assets.RigFor(id, Look(Player)) is { } rig
                ? RigView.Create(rig)
                : new MeshInstance3D { Mesh = game._assets.MeshFor(id, Look(Player), size) };
            game.AddChild(_model);
            foreach (var mesh in _model.FindChildren("*", nameof(MeshInstance3D), true, false).OfType<MeshInstance3D>().Append(_model as MeshInstance3D).OfType<MeshInstance3D>())
            {
                mesh.MaterialOverride = _material;
                mesh.CastShadow = GeometryInstance3D.ShadowCastingSetting.Off;
            }
        }

        /// <summary>Stands at a place, turned by <paramref name="orientation"/> degrees, in the tint of whether it may.</summary>
        public void Show(NVector2 at, int orientation, bool allowed)
        {
            _model.Position = ActorView.World(at);
            _model.Rotation = new Vector3(0, -Mathf.DegToRad(orientation), 0);
            _model.Visible = allowed || (int)(Time.GetTicksMsec() / 250) % 2 == 1;
            var tint = allowed ? _allowed : _refused;
            _material.AlbedoColor = tint;
            if (_model is not RigView view)
                return;
            if (!_printed && HeightField.Current is { } ground)
            {
                view.PrintPads(ground.At, reach: 12);
                _printed = true;
            }
            view.PadTint = tint;
        }

        /// <summary>Out of sight, pads and all, until it is shown again.</summary>
        public void Hide() => _model.Visible = false;

        public void Remove() => _model.QueueFree();
    }

    // Where the building to place stands now, and why it cannot; the sites picked with Shift so far, new and joined.
    private NVector2? _placingAt;
    private string? _placingWhy;
    private readonly List<NVector2> _placedAt = [];
    private readonly List<int> _joined = [];

    /// <summary>The cursor while placing: the arrow where it may stand, no entry where not, join over the player's own unfinished site.</summary>
    private string PlacingCursor() =>
        _pointed.Actor is Construction { Complete: false } site && site.Race == Player ? "jconst" : _placingWhy is null ? "arrow" : "noentry";

    private const string TooManyUnits = "max units", InTheFog = "fog of war";

    // MachGuiConstructCommand::isValidPosition, which asks for the race's limit first and the fog last.
    private string? WhyNotHere((string Type, string? SubType, int Level) p, NVector2 at) => World.MaxUnitsExist(Player) ? TooManyUnits
        : World.WhyCannotPlace(Player, p.Type, p.SubType, p.Level, at, _placingOrientation) ?? (Fog?.Blind == true ? InTheFog : null);

    /// <summary>What the prompt line says while placing: how to, or as the original's Info lines why not here.</summary>
    private string PlacementPrompt() => _placingWhy switch
    {
        null => ClassicPanel.Text(15, "Click on location. Hold ctrl key down to change orientation."),
        TooManyUnits => ClassicPanel.Text(67, "Info : Max units already exist"),
        InTheFog => ClassicPanel.Text(61, "Info : Can't construct in Fog of War"),
        var why when why.Contains("BMU") => ClassicPanel.Text(66, "Info : 5 Bmus required to place construction"),
        var why when why.StartsWith("mine", StringComparison.Ordinal) => ClassicPanel.Text(55, "Info : Mine not on mineral site or too close to Smelter or Pod"),
        var why when why.StartsWith("smelter", StringComparison.Ordinal) => ClassicPanel.Text(56, "Info : Smelter too close to mine"),
        var why when why.Contains("obstacles") => ClassicPanel.Text(58, "Info : Obstacles"),
        var why => Lang.T(why),
    };

    /// <summary>
    /// A pick while placing: the site stands at once, or an unfinished site of the player's joins the list. With Shift
    /// more follow, each with the waypoint click; the last sets the constructors to work on them in turn with the
    /// command's own click (MachGuiConstructCommand, MachGuiCommand::apply).
    /// </summary>
    private void PlaceBuilding(Pointed at, bool shift)
    {
        if (_placing is not { } p || RefusesOrders())
            return;
        var constructors = Movers().Where(m => RoleOf(m) == "CONSTRUCTOR").Select(m => m.Id).ToList();
        PlaceConstructionCommand? placed = null;
        var spot = _placingAt ?? at.Ground;
        if (at.Actor is Construction { Complete: false } site && site.Race == Player)
            _joined.Add(site.Id);
        else if (spot is not { } ground)
            return;
        else
        {
            // Nothing can be started on less than 5 BMUs (MachGuiConstructCommand::doApply).
            if (World.Races[Player].Bmu < GameWorld.MinimumBmuToPlace)
            {
                _audio.Say("VID_POD_INSUFFICIENT_BMUS");
                return;
            }
            // A site that can't stand there gets the original's refusal click.
            if (WhyNotHere(p, ground) is not null)
            {
                _audio.PlayGui("gui/sounds/clickbad.wav");
                return;
            }
            placed = new PlaceConstructionCommand(Player, [], p.Type, p.SubType, p.Level, ground, _placingOrientation);
            if (shift)
            {
                Issue(placed);
                _placedAt.Add(ground);
            }
        }
        if (shift)
        {
            Waypoint();
            return;
        }
        // The sites picked with Shift by their places, those that have come to stand.
        var sites = World.Constructions.Where(c => c.Race == Player && !c.Complete && _placedAt.Any(point => NVector2.Distance(point, c.Position) < 1)).Select(c => c.Id);
        var steps = _joined.Concat(sites).Distinct().Select(id => (Command)new ConstructCommand(Player, [], id)).ToList();
        if (placed is not null)
            steps.Add(placed);
        Issue(steps is [PlaceConstructionCommand one] ? one with { Constructors = constructors } : new SeriesCommand(Player, constructors, steps));
        _audio.Say("VID_DOZER_MOVE_TO_SITE");
        _audio.PlayGui("gui/sounds/taskmach.wav");
        CancelPlacement();
    }

    // ---- first person ---------------------------------------------------------------------------

    public void EnterFirstPerson()
    {
        // MachGuiFirstPerson::okayToSwitchTo1stPerson: one machine of the player's, not in an APC, while the match allows it.
        if (World.Options.DisableFirstPerson)
        {
            _hud.Message("First person is switched off in this match");
            return;
        }
        // Online, a machine is not driven until the world is back in the match: a bot or nobody has it meanwhile (P2 design §5.4).
        if (Online && HeroHeld)
        {
            HeldNote(World.Battle is not null ? "A bot drives your hero until you have caught up" : "No orders until your game is back in the match");
            return;
        }
        // In a run first person is the hero's, whatever stands selected.
        if (World.Wired is not null && !Watching && !IntoTheHero())
            return;
        if (_selection.Count != 1 || SelectedMachines().FirstOrDefault() is not { } machine || machine.Inside is { } inside && World.Find<Machine>(inside) is not null)
        {
            _hud.Message("Select one of your machines to drive it (F)");
            return;
        }
        // What the mouse was doing on the field ends here in a run, where its buttons are triggers from now on.
        if (World.Wired is not null)
        {
            EndBand();
            _rightPress = null;
            _rig.Drag = Vector2I.Zero;
        }
        _firstPersonFromGround = !ZenithCamera;
        _lastRightClick = 0;
        _driven = machine;
        if (_views.TryGetValue(machine.Id, out var view))
            view.SetDriven(true);
        // A battle's opening refuses every order but driving; the hero has none to stop then.
        if (World.Battle?.InOpening(World.Time) != true)
            Issue(new StopCommand(Player, [machine.Id]));
        Issue(new DriveCommand(Player, machine.Id, Driving: true));
        _rig.Active = false;
        _firstPersonCamera.Current = true;
        _lookPitch = 0;
        _headTarget = 0;
        CaptureDrivingMouse();
        _weaponSelect = int.MaxValue;
        // A panel button keeping the focus would take Tab for moving the focus on.
        GetViewport().GuiReleaseFocus();
        _hud.FirstPerson = true;
        _screen.Enter();
        // The radar comes on, and a machine with weapons readies them (MachGuiFirstPerson).
        if (machine.Weapons.Count > 0)
            _audio.PlayGui("gui/sounds/weapchng.wav");
        _aimYaw = machine.Facing;
        ForgetGun();
        // No hint of the keys comes up: the hot keys page in the menus lists them.
    }

    // Which camera first person came from, and goes back to unless told otherwise.
    private bool _firstPersonFromGround;

    // When the right button last came up, for its double click.
    private double _lastRightClick;

    private void LeaveFirstPerson() => LeaveFirstPerson(_firstPersonFromGround);

    /// <summary>Out of first person to the given camera, over the machine (MachGuiFirstPerson::detachCamera).</summary>
    private void LeaveFirstPerson(bool ground)
    {
        if (_driven is { } machine && World.Find(machine.Id) is not null)
            Issue(new DriveCommand(Player, machine.Id, Driving: false));
        var left = _driven;
        if (_driven is { } was && _views.TryGetValue(was.Id, out var view))
        {
            view.SetDriven(false);
            view.UpperBodySnaps = false;
            view.GunSwing = 0;
        }
        _driven = null;
        ForgetGun();
        DropChaseCamera();
        _hands.LetGo();
        _headTarget = 0;
        _rightButtonTurnedHead = false;
        _rig.Active = true;
        _rig.Camera.Current = true;
        Input.MouseMode = Input.MouseModeEnum.Visible;
        _hud.FirstPerson = false;
        _screen.Leave();
        UseZenithCamera(!ground);
        if (left is not null && World.Find(left.Id) is { IsDead: false } still)
            LookAtActor(still);
    }

    private float _mouseTurn;

    // Where the driven machine's upper body is to turn, radians anticlockwise from its hull in the original's axes
    // (on screen, mirrored, positive is to the right); it gets there at its BODY_TURN_RATE.
    private float _headTarget;

    // The right button turned the upper body; letting go of it brings the upper body back to the front.
    private bool _rightButtonTurnedHead;

    // With the modern keys, where the view looks in the world, radians anticlockwise in the original's axes: the mouse
    // turns it at once, and the machine follows, its upper body keeping that heading while the hull turns under it.
    private float _aimYaw;

    /// <summary>
    /// With the modern keys the mouse turns the view at once, as in a tank game, and the machine follows it at its own
    /// rate: the upper body of a machine that has one, else the whole hull.
    /// </summary>
    private bool FreeLook => !GameOptions.ClassicDriving && _driven is not null;

    // Radians the view turns for a pixel the mouse moves: up and down, and with the modern keys sideways as well; the
    // options' F.P. Mouse Speed scales it, and the classic keys' mouse turns too.
    private static float LookPerPixel => 0.002f * GameOptions.MouseSpeed;

    /// <summary>
    /// How fast the simulation turns the driven machine's hull, radians a second (GameWorld's driving): a sighted hero
    /// without an upper body at its gun's rate.
    /// </summary>
    private float HullTurnRate(Machine machine, bool slow) => Mathf.DegToRad(HullTurnDegrees(machine, slow));

    /// <summary>The same in degrees a second, as the simulation works with it.</summary>
    private float HullTurnDegrees(Machine machine, bool slow) =>
        World.Options.OriginalMotion ? World.DrivenTurnRate(machine, slow, Sighted) : World.Data.Parm.General.FirstPersonMaxFastTurnRate;

    /// <summary>
    /// With the modern keys, how Q and E turn the hull, and A and D where the machine cannot step sideways: 1 for a
    /// full turn to the left on screen, -1 to the right.
    /// </summary>
    private static float KeyTurn(Machine machine)
    {
        var turn = (KeyMap.Held(KeyMap.Act.TurnLeft) ? 1f : 0f) - (KeyMap.Held(KeyMap.Act.TurnRight) ? 1f : 0f);
        if (!ShiftLooks)
            turn += ArrowTurn();
        if (!machine.CanStrafe && !GameOptions.ClassicKeys)
            turn += SideKeys();
        return Mathf.Clamp(turn, -1, 1);
    }

    /// <summary>The left and right arrows, on the keyboard or the number pad: they turn the machine, with Shift its upper body (MachGuiFirstPerson's keys).</summary>
    private static float ArrowTurn() =>
        (Input.IsKeyPressed(Key.Left) || Input.IsKeyPressed(Key.Kp4) ? 1f : 0f) - (Input.IsKeyPressed(Key.Right) || Input.IsKeyPressed(Key.Kp6) ? 1f : 0f);

    /// <summary>How fast the keys turn the upper body, radians a second: a tenth of that with Ctrl.</summary>
    private static float HeadKeySpeed(Machine machine) =>
        Mathf.DegToRad(machine.Stats.BodyTurnRate ?? 180) * (Input.IsKeyPressed(Key.Ctrl) ? 0.1f : 1);

    /// <summary>
    /// With the classic keys, whether the mouse and A/D turn the driven machine's upper body rather than the whole
    /// machine: with Shift or the right button held, for a machine whose upper body turns (MachGuiFirstPerson::doUpdate).
    /// The right button is a trigger while each weapon has its own.
    /// </summary>
    private bool TurningHead => GameOptions.ClassicDriving && _driven is { CanTurnUpperBody: true }
        && (ShiftLooks || !WeaponButtons && Input.IsMouseButtonPressed(MouseButton.Right));

    private static readonly bool StillForScreenshot = System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT_STILL") == "1";

    private void FirstPersonInput(InputEvent @event)
    {
        // Behind the menus (opened over a run's first person) the mouse neither looks nor turns.
        if (_screen.Lost || MenuShown is not null)
            return;
        // MACHINES_SCREENSHOT_STILL=1: the real mouse neither looks nor turns, so a picture comes out the same each run.
        if (@event is InputEventMouseMotion && StillForScreenshot)
            return;
        switch (@event)
        {
            // A run or battle going on has no way out of the hero: Esc opens the menus over it.
            case InputEventKey { Pressed: true, Echo: false, Keycode: Key.Escape } when KeptInFirstPerson:
                OpenMenu();
                break;
            case InputEventKey { Pressed: true, Echo: false } key when !KeptInFirstPerson && (key.Keycode == Key.Escape || KeyMap.Is(key, KeyMap.Act.FirstPerson) || MatchOver && key.Keycode == Key.Space):
                LeaveFirstPerson();
                break;
            case InputEventKey { Pressed: true } when MatchOver:
                break;
            // 0 and 2 on the number pad leave for the ground and the zenith camera.
            case InputEventKey { Pressed: true, Echo: false, Keycode: Key.Kp0 } when !KeptInFirstPerson:
                LeaveFirstPerson(ground: true);
                break;
            case InputEventKey { Pressed: true, Echo: false, Keycode: Key.Kp2 } when !KeptInFirstPerson:
                LeaveFirstPerson(ground: false);
                break;
            case InputEventKey { Pressed: true, Echo: false } key when KeyMap.Is(key, KeyMap.Act.Menu) && !TakenInFirstPerson(key.Keycode):
                if (!KeptInFirstPerson)
                    LeaveFirstPerson();
                OpenMenu();
                break;
            case InputEventKey { Pressed: true, Echo: false } key when KeyMap.Is(key, KeyMap.Act.Pause) && !TakenInFirstPerson(key.Keycode):
                TogglePause();
                break;
            case InputEventKey { Pressed: true, Echo: false } key when KeyMap.Is(key, KeyMap.Act.Weapons) && !WeaponButtons && !StoryMapKey(key):
                SelectNextWeapons();
                break;
            // N switches the goggles of a machine that has them.
            case InputEventKey { Pressed: true, Echo: false, Keycode: Key.N } when _driven is { Stats.NightVision: true }:
                _screen.ToggleGoggles();
                break;
            // C (the original's keypad 5) turns the upper body back to the front.
            case InputEventKey { Pressed: true, Echo: false } key when KeyMap.Is(key, KeyMap.Act.CentreView):
                _headTarget = 0;
                if (_driven is { } centred)
                    _aimYaw = centred.Facing;
                break;
            // The driven machine is seen from its faceplate or from behind (Game.Chase.cs): in a run or a battle with its key or
            // the wheel, in any other match (a skirmish) with the wheel, as F leaves first person there; a story keeps to the
            // faceplate until it lets the hero out (ChaseAllowed), F is its Hack / use, and its own key switches (Game.StoryDrone).
            case var pressed when KeptInFirstPerson && World.Story is null && ChaseAllowed && KeyMap.Is(pressed, KeyMap.Act.ChaseView):
                ToggleChase();
                break;
            case InputEventMouseButton { Pressed: true } wheel when ChaseWheel(wheel):
                break;
            case var pressed when World.Story is null && KeyMap.Is(pressed, KeyMap.Act.MouseLook):
                ToggleMouseLook();
                break;
            // With the mouse look off the mouse neither looks nor turns: the cursor is free.
            case InputEventMouseMotion when !MouseLooks:
                break;
            case InputEventMouseMotion motion when FreeLook:
                _aimYaw = Mathf.Wrap(_aimYaw + motion.Relative.X * LookPerPixel, -Mathf.Pi, Mathf.Pi);
                LookUpDown(motion);
                break;
            // The right button clicked twice within half a second leaves (MachGuiFirstPerson::doHandleRightClickEvent).
            case InputEventMouseButton { ButtonIndex: MouseButton.Right, Pressed: false } when !WeaponButtons:
                var clicked = Time.GetTicksMsec() / 1000.0;
                if (clicked - _lastRightClick < 0.5)
                {
                    LeaveFirstPerson();
                    break;
                }
                _lastRightClick = clicked;
                if (_rightButtonTurnedHead)
                {
                    _rightButtonTurnedHead = false;
                    _headTarget = 0;
                }
                break;
            case InputEventMouseMotion motion when TurningHead:
                _rightButtonTurnedHead |= Input.IsMouseButtonPressed(MouseButton.Right);
                _headTarget = Mathf.Wrap(_headTarget + motion.Relative.X * 2 * LookPerPixel, -Mathf.Pi, Mathf.Pi);
                LookUpDown(motion);
                break;
            case InputEventMouseMotion motion:
                _mouseTurn -= motion.Relative.X * 10 * LookPerPixel;
                LookUpDown(motion);
                break;
            default:
                RunInput(@event);
                break;
        }
    }

    /// <summary>
    /// Whether the mouse turns the driven machine's view (the options' Mouse look, <see cref="GameOptions.MouseLook"/>): a
    /// story always looks with it, and so does a gamepad's stick.
    /// </summary>
    private bool MouseLooks => GameOptions.MouseLook || World.Story is not null || Gamepad.InUse;

    /// <summary>
    /// With the modern keys, whether the keys turn the view and the machine follows it, its upper body at once and its hull at
    /// its rate, as for a machine without an upper body: the story's Locator (HullFollowsView), and any machine while the
    /// mouse look is off, which would otherwise leave an upper body's view where it stood.
    /// </summary>
    private bool ViewOnKeys(Machine machine) => HullFollowsView(machine) || !MouseLooks;

    /// <summary>
    /// The mouse as driving wants it: held for looking, or free with the mouse look off. Not under a screen, which keeps it
    /// until it goes (<see cref="ScreenOver"/>): an arena's shop stays open to a hero that is down, and its next body, driven
    /// at once, took the mouse away from the shop.
    /// </summary>
    private void CaptureDrivingMouse()
    {
        if (!ScreenOver)
            Input.MouseMode = MouseLooks ? Input.MouseModeEnum.Captured : Input.MouseModeEnum.Visible;
    }

    /// <summary>The mouse look's key: off, the cursor comes free and the view stays where it is; on, the mouse looks again.</summary>
    private void ToggleMouseLook()
    {
        GameOptions.MouseLook = !GameOptions.MouseLook;
        _mouseTurn = 0;
        CaptureDrivingMouse();
        _hud.Message(GameOptions.MouseLook
            ? Lang.T("Mouse look on ({0} frees the cursor)", KeyMap.Name(KeyMap.Act.MouseLook))
            : Lang.T("Mouse look off: the keys turn ({0} looks again)", KeyMap.Name(KeyMap.Act.MouseLook)));
    }

    // The mouse looks down as it comes back, up with the options' Reverse F.P. Mouse (MachGuiFirstPerson).
    private void LookUpDown(InputEventMouseMotion motion) => LookBy(motion.Relative.Y * (GameOptions.ReverseMouse ? LookPerPixel : -LookPerPixel));

    // Shift and the up arrow look down, Shift and the down arrow up, slowly with Ctrl too (MachGuiFirstPerson's
    // LOOKDOWN and LOOKUP keys); the options' Reverse Up/Down Keys swaps the arrows.
    private void LookWithKeys()
    {
        if (!ShiftLooks || Input.IsKeyPressed(Key.Up) == Input.IsKeyPressed(Key.Down) || ScreenOver)
            return;
        var step = Mathf.DegToRad(Input.IsKeyPressed(Key.Ctrl) ? 15 : 150) * (float)GetProcessDeltaTime();
        LookBy(Input.IsKeyPressed(Key.Up) != GameOptions.ReverseKeys ? -step : step);
    }

    private void LookBy(float radians)
    {
        var limits = World.Data.Parm.General;
        _lookPitch = Mathf.Clamp(_lookPitch + radians,
            -Mathf.DegToRad(limits.FirstPersonLookMaxAngle), Mathf.DegToRad(-limits.FirstPersonLookMinAngle));
        // From behind the hero the view looks down and up less far (ChaseCamera.MostDown, MostUp).
        if (ChaseShown)
            _lookPitch = Mathf.Clamp(_lookPitch, ChaseCamera.MostDown - ChaseCamera.StartPitch, ChaseCamera.MostUp - ChaseCamera.StartPitch);
    }

    // Which weapons fire in first person (MachGuiFirstPerson::doWeaponSelect): one of them by its index, or all
    // of them when it equals their number.
    private int _weaponSelect = int.MaxValue;

    /// <summary>The selected weapons as one bit each, in mounting order: all of them where each has its own trigger.</summary>
    private int SelectedWeapons(Machine machine) =>
        WeaponButtons || _weaponSelect >= machine.Weapons.Count ? -1 : 1 << _weaponSelect;

    /// <summary>Tab: the next single weapon, then all of them together (the Ninja skips its punch alone).</summary>
    private void SelectNextWeapons()
    {
        if (_driven is not { } machine || machine.Weapons.Count < 2)
            return;
        _audio.PlayGui("gui/sounds/weapchng.wav");
        var count = machine.Weapons.Count;
        _weaponSelect = _weaponSelect >= count ? 0 : _weaponSelect + 1;
        // The original's Ninja (the Gorilla) lists its punch last and never picks it alone; here the punch
        // sits between the launchers, so it is passed over wherever it is.
        if (_weaponSelect < count && Blast.IsPunch(machine.Weapons[_weaponSelect].Spec.TypeName))
            _weaponSelect++;
    }

    /// <summary>What the keys held say of going left on screen (1), right (-1) or neither, and the gamepad's stick by degrees.</summary>
    private static float SideKeys() =>
        Mathf.Clamp((KeyMap.Held(KeyMap.Act.Left) ? 1f : 0f) - (KeyMap.Held(KeyMap.Act.Right) ? 1f : 0f) - Gamepad.Move.X, -1, 1);

    /// <summary>What the keys held say of going ahead (1), back (-1) or neither, and the gamepad's stick by degrees.</summary>
    private static float ForwardKeys()
    {
        var shift = ShiftLooks;
        var moves = !GameOptions.ClassicKeys;
        return Mathf.Clamp(Gamepad.Move.Y + (moves && KeyMap.Held(KeyMap.Act.Forward) || !shift && (Input.IsKeyPressed(Key.Up) || Input.IsKeyPressed(Key.Kp8)) ? 1f : 0f)
            - (moves && KeyMap.Held(KeyMap.Act.Back) || !shift && Input.IsKeyPressed(Key.Down) ? 1f : 0f), -1, 1);
    }

    private void UpdateDriving()
    {
        if (_driven is not { } machine || _screen.Lost)
            return;
        // Behind the hangar's screen (or a run's menus) the hero stands: its keys and buttons are the screen's; so it does
        // while a cutscene plays.
        if (ScreenOver || InCutscene)
        {
            Issue(new DriveCommand(Player, machine.Id, Driving: true, Weapons: WithAutoGuns(machine, SelectedWeapons(machine)), Head: _headTarget, Yaw: SentYaw));
            if (Sighted)
                SendingGun(machine, 0);
            return;
        }
        // The arrows drive and turn whatever the moves' keys are, and the up arrow on the number pad too; the one down
        // there leaves (MachGuiFirstPerson's keys). With Shift they turn the upper body and look instead.
        var shift = ShiftLooks;
        var moves = !GameOptions.ClassicKeys;
        var forward = ForwardKeys();
        var keys = moves ? SideKeys() : -Gamepad.Move.X;
        var arrows = ArrowTurn();
        var turn = Mathf.Clamp(_mouseTurn, -1, 1);
        _mouseTurn *= 0.5f;
        var strafe = 0f;
        if (!GameOptions.ClassicDriving)
        {
            // Modern: Q and E turn; A and D step sideways where the machine can (legs, hover, flight), else turn too.
            if (machine.CanStrafe)
                strafe = keys;
            // A gamepad's stick goes where it points on the screen, however the hull stands.
            if (PadSteers(machine))
                (forward, strafe) = PadWay(machine);
            if (machine.CanTurnUpperBody && ViewOnKeys(machine))
            {
                // The story's Locator, and any machine while the mouse look is off: its head looks where the view looks at once,
                // and its legs or hull turn after it as a hull without an upper body does (user 2026-12-03: the turret's own keys felt wholly changed).
                turn = FollowTurn(machine, out _);
                _headTarget = Mathf.Wrap(_aimYaw - machine.Facing, -Mathf.Pi, Mathf.Pi);
            }
            else if (machine.CanTurnUpperBody)
            {
                // The upper body keeps the view's heading in the world while the hull turns under it.
                turn = PadSteers(machine) ? PadTurnWay(machine) : KeyTurn(machine);
                if (shift)
                    _aimYaw = Mathf.Wrap(_aimYaw - arrows * HeadKeySpeed(machine) * GameWorld.Dt, -Mathf.Pi, Mathf.Pi);
                _headTarget = Mathf.Wrap(_aimYaw - machine.Facing, -Mathf.Pi, Mathf.Pi);
            }
            else if (GunArc(machine) > 0 && KeyTurn(machine) is not 0 and var keyed)
            {
                // A sighted hero whose guns angle in their arc: the keys turn the hull itself, on the spot, and the view
                // turns with it (frame by frame), so where the guns look on the hull stays.
                turn = keyed;
            }
            else
            {
                // Without one the hull turns to where the view looks (the keys turn the view, frame by frame), as
                // fast as it can, counting the turns already on their way so as to stop there; with the guns' arc only
                // as far as brings the view back within it.
                turn = FollowTurn(machine, out var step);
                // At the tick the next turn goes for; online a drive queued again in a slot without a bundle replaces the
                // one still queued, and so does its prediction.
                if (!Sighted)
                    GunPrediction.Add(_turnsDue, new GunPrediction.Due(NextDue, -turn * step, _aimYaw));
            }
        }
        // With Shift (or the right button) held, A and D turn the upper body as the original's Shift and arrows did.
        else if (TurningHead)
            _headTarget = Mathf.Wrap(_headTarget - (keys + arrows) * HeadKeySpeed(machine) * GameWorld.Dt, -Mathf.Pi, Mathf.Pi);
        else
            turn += keys + (shift ? 0 : arrows);

        // While the left button or Space is held the weapons fire at the very point under the crosshair, as the original's
        // did (MachGuiFirstPerson, MachPhys1stPersonDriver::aimData): where the line of sight first meets a model or
        // the ground within their reach, else its end in the air, whether or not anything is there. With a trigger for
        // each weapon those held fire, and the others keep reloading; the aim goes on until a burst begun is out, however
        // short the click that began it was.
        NVector2? aimAt = null;
        float? aimHeight = null;
        var buttons = WeaponButtons;
        var selected = buttons ? HeldWeapons(machine) : SelectedWeapons(machine);
        var firing = buttons ? selected != 0 : Input.IsMouseButtonPressed(MouseButton.Left) || SpaceFires;
        // A sighted driver's gun as it will stand when this command is carried out; held triggers wait for it.
        var sent = selected;
        if (Sighted)
        {
            var gun = SendingGun(machine, Mathf.Clamp(-turn, -1, 1));
            sent = buttons ? WaitForGun(machine, selected, gun) : selected;
        }
        if ((firing || buttons && machine.Weapons.Any(w => w.RoundsLeft > 0)) && machine.CanFight)
        {
            // None of the selected weapons charged: the original's dud click, at most every 0.8 s (MachGuiFirstPerson).
            var now = Time.GetTicksMsec() / 1000.0;
            if (!firing || machine.Weapons.Where((_, i) => (selected & (1 << i)) != 0).Any(w => (w.DealsDamage || w.IsTreachery) && w.ChargePercent >= 100))
                _lastCouldFire = now;
            else if (now - _lastCouldFire > 0.8)
            {
                _audio.PlayGui("gui/sounds/nowefire.wav");
                _lastCouldFire = now;
            }
            var aim = SightPoint(machine);
            (aimAt, aimHeight) = (aim.Point, aim.Height);
            _projectiles.SightLift = (machine.Id, _sightLift.Y);
        }
        // The simulation turns left (counter-clockwise in the original's axes) for a positive turn, and steps left for a
        // positive strafe; the client shows the world with y and z swapped, which mirrors it, so on screen both go
        // right. Ctrl turns slowly (FIRST_PERSON_MAX_SLOW_TURN_RATE).
        Issue(new DriveCommand(Player, machine.Id, Driving: true, forward, Mathf.Clamp(-turn, -1, 1), aimAt, WithAutoGuns(machine, sent), _headTarget,
            -strafe, SlowHeld(), aimHeight, buttons, SentYaw, Sprint: StorySprintHeld()));
    }

    /// <summary>
    /// Where the line of sight through the screen's middle meets what the weapons reach (<see cref="SightAt"/>): the point
    /// seen and what it met, and the point a command sends the rounds to. In a run the sight on a model means what stops
    /// rounds of it (<c>GameWorld.AimInside</c>); <see cref="_sightLift"/> keeps how far the picture's point lies from that.
    /// </summary>
    private (Vector3 Seen, Actor? Met, NVector2 Point, float Height) SightPoint(Machine machine)
    {
        var (sight, met) = SightAt(GetViewport().GetVisibleRect().Size / 2, machine.Weapons.Select(w => w.Spec.Range).DefaultIfEmpty(0).Max());
        var (point, height) = (new NVector2(sight.X, sight.Z), sight.Y);
        _sightLift = Vector3.Zero;
        if (World.Wired is not null && met is not null)
        {
            (point, height) = World.AimInside(met, point, sight.Y);
            _sightLift = sight - new Vector3(point.X, height, point.Y);
        }
        return (sight, met, point, height);
    }

    /// <summary>
    /// Where the line of sight through a point of the screen first meets a model (not the driven machine's) or the
    /// ground, at most <paramref name="range"/> metres from the camera, else where it ends in the air
    /// (MachPhys1stPersonDriver::aimData); with the actor it met, if any. In the dark of the fog it meets no actor.
    /// Of the artefacts it meets, in a story, those that can be shot to pieces or are struck on their own ground only (the escape's crate walls, act 1's crates and wrecks, the bunker's door and entrance: <see cref="ShootableArtefactAt"/>).
    /// </summary>
    private (Vector3 Point, Actor? Actor) SightAt(Vector2 screen, float range)
    {
        var camera = GetViewport().GetCamera3D();
        var (from, direction) = (camera.ProjectRayOrigin(screen), camera.ProjectRayNormal(screen));
        // From behind the hero the line of sight is aimed along only from the hero on (Game.Chase.cs).
        from += direction * AimSkip(from, direction);
        var nearest = HeightField.Current?.Hit(from, direction) is { } ground ? Mathf.Min(range, from.DistanceTo(ground)) : range;
        ActorView? met = null;
        if (Fog?.Blind != true)
        {
            foreach (var view in _views.Values)
            {
                if (view.ActorId != _driven?.Id && view.Hit(from, direction) is { } distance && distance < nearest)
                    (nearest, met) = (distance, view);
            }
            if (ShootableArtefactAt(from, direction, nearest) is { } wall)
                return (from + direction * wall.Distance, wall.Wall);
        }
        return (from + direction * nearest, met is null ? null : World.Find(met.ActorId));
    }

    // When a selected weapon of the driven machine was last charged with the trigger held.
    private double _lastCouldFire;

    // How far from where a run's rounds were sent the sight really rests, on the picture of what it met.
    private Vector3 _sightLift;

    /// <summary>Where the driven machine's upper body has turned to so far, radians anticlockwise from its hull.</summary>
    private float HeadNow(Machine machine) => machine.CanTurnUpperBody && _views.TryGetValue(machine.Id, out var view) ? view.UpperBodyNow : 0;

    // How far the view has drawn back over a Grunt being put together, 0 to 1.
    private float _reviveView;
    private Vector3 _reviveAt;

    /// <summary>
    /// While the Locator holds Use on a fallen Grunt, its view draws back and up and looks down at it, eased in and out:
    /// from its own eyes it stood right against the Grunt's tipped hull, and the player saw a red slab and a tyre instead of
    /// the Grunt coming together (stage 5).
    /// </summary>
    private void DrawBackToRevive(Machine machine)
    {
        Vector3? wreck = null;
        if (World.Story is { } run && run.Crew.Holding.TryGetValue(Me.Value, out var what)
            && what.StartsWith(GameWorld.SeatTarget, StringComparison.Ordinal)
            && int.TryParse(what[GameWorld.SeatTarget.Length..], System.Globalization.NumberStyles.Integer, System.Globalization.CultureInfo.InvariantCulture, out var id)
            && World.HeroOf(new PlayerId(id)) is { } grunt && _views.TryGetValue(grunt.Id, out var gruntView))
            wreck = gruntView.Centre;
        if (wreck is { } at)
            _reviveAt = at;
        _reviveView = Mathf.MoveToward(_reviveView, wreck is null ? 0 : 1, (float)GetProcessDeltaTime() * 1.6f);
        if (_reviveView <= 0)
            return;
        var share = Mathf.SmoothStep(0, 1, _reviveView);
        var eye = _firstPersonCamera.GlobalPosition;
        var away = (eye - _reviveAt) with { Y = 0 };
        away = away.LengthSquared() > 0.01f ? away.Normalized() : -_firstPersonCamera.GlobalBasis.Z with { Y = 0 };
        var drawn = eye + away * 2.6f + Vector3.Up * 2.6f;
        _firstPersonCamera.GlobalPosition = eye.Lerp(drawn, share);
        var look = Basis.LookingAt((_reviveAt - _firstPersonCamera.GlobalPosition).Normalized(), Vector3.Up);
        _firstPersonCamera.GlobalBasis = _firstPersonCamera.GlobalBasis.Slerp(look, share);
    }

    private void UpdateFirstPersonCamera()
    {
        if (_driven is not { } machine || !_views.TryGetValue(machine.Id, out var view))
        {
            if (_chaseSpot is not null)
                DropChaseCamera();
            return;
        }
        if (!InCutscene)
        {
            LookWithKeys();
            LookWithPad(GetProcessDeltaTime());
        }
        // With the modern keys a machine without an upper body turns its view with the keys, smoothly, and the hull
        // follows it at the same rate.
        if (FreeLook && (!machine.CanTurnUpperBody || ViewOnKeys(machine)) && (!Paused || Online) && !ScreenOver && !InCutscene)
            _aimYaw = Mathf.Wrap(_aimYaw - KeyTurn(machine) * HullTurnRate(machine, SlowHeld()) * (float)GetProcessDeltaTime(),
                -Mathf.Pi, Mathf.Pi);
        // A sighted driver's gun as it will stand, and where its sight is drawn; the upper body points there at once.
        var aimsGun = Sighted;
        if (aimsGun)
            TurnDrawnGun(machine, view);
        view.UpperBodySnaps = aimsGun && machine.CanTurnUpperBody;
        // From the faceplate, as the original, turning with the upper body; the view stays level whatever the
        // machine leans or sways.
        if (machine.CanTurnUpperBody && !aimsGun)
            view.UpperBodyAngle = _headTarget;
        var head = HeadNow(machine);
        // From behind the hero (Game.Chase.cs), or from its faceplate; a story only ever from the faceplate until its hero
        // has the camera drone (ChaseShown, Game.StoryDrone.cs).
        var chased = ChaseShown;
        if (chased)
            PlaceChaseCamera(machine, view, GetProcessDeltaTime());
        else
        {
            if (_chaseSpot is not null)
                DropChaseCamera();
            _firstPersonCamera.GlobalPosition = view.Eye;
            // A sighted machine without an upper body looks from above its pivot at the eye's height, so that the view
            // does not slide sideways while the hull swings round under it.
            if (aimsGun && !machine.CanTurnUpperBody)
            {
                _firstPersonCamera.GlobalPosition = new Vector3(view.GlobalPosition.X, view.Eye.Y, view.GlobalPosition.Z);
                // The Bumblebee's pivot is deep in its body, its guns loose in the picture from there: it looks from as far
                // out as its face, but round the pivot with the view, not with the hull, so it does not slide either.
                if (World.Wired is { } wired && World.HeroOf(Me)?.Id == machine.Id && HeroDonors.LooksFromFace(wired.Heroes[Me].Loadout.Chassis.Catalogue))
                {
                    var face = (view.Eye - view.GlobalPosition) with { Y = 0 };
                    _firstPersonCamera.GlobalPosition += new Basis(Vector3.Up, (FreeLook ? -_aimYaw : view.Yaw - head) - Mathf.Pi / 2) * Vector3.Forward * face.Length();
                }
            }
            // On a ship deck a machine that noses into a wall has its faceplate in it: the view is drawn back towards the
            // pivot until it is clear of the wall, so it never looks out of the wall's inside.
            if (World.Deck is { } deck)
                _firstPersonCamera.GlobalPosition = ClearOfWalls(deck, _firstPersonCamera.GlobalPosition, view.GlobalPosition);
            // With the modern keys the view looks where the mouse turned it, not waiting for the machine to follow.
            var yaw = FreeLook ? -_aimYaw : view.Yaw - head;
            _firstPersonCamera.GlobalRotation = new Vector3(_lookPitch, yaw - Mathf.Pi / 2, 0);
            _firstPersonCamera.Basis *= CameraRig.ShakeAt(_firstPersonCamera.GlobalPosition);
            DrawBackToRevive(machine);
            // The ship lists on its way down: the view leans, the panel stays level.
            _firstPersonCamera.Basis *= Leaning();
        }
        // The machine itself in the picture, all but what the camera sits in (ActorView.SelfView); from behind, or in a
        // film, it stays out as before.
        view.ShowSelf(chased || InCutscene ? null : _firstPersonCamera.GlobalPosition);
        // A vortex or an ion strike right beside the hero seen from behind is drawn lighter, as for the battle's watch camera.
        if (chased)
            GroundBlast.Onlooker = true;
        else if (_watched is null)
            GroundBlast.Onlooker = false;

        _hud.Weapons.Plated = World.Wired is not null || GraphicsSettings.Models == ModelLook.Hd;
        _hud.Weapons.Show(machine.Weapons, SelectedWeapons(machine));
        _hud.Weapons.Held = ActHeld;
        _hud.Weapons.Waiting = act => aimsGun && _waiting.Contains(act);
        _hud.Weapons.ShowTriggers(WeaponButtons ? GunPlaces(machine) : null);
        _hud.Weapons.ShowAutoGuns(machine.AutoGuns, _autoGunsHeld);
        _hud.Weapons.ShowTool(StoryTool(machine));
        _hud.Radar.Driven = machine;
        // A sighted driver's radar turns with the view, its arrow showing where the hull goes from there.
        _hud.Radar.Head = aimsGun ? Mathf.Wrap(_aimYaw - machine.Facing, -Mathf.Pi, Mathf.Pi) : head;
        // In a run the sight opens as far as its rounds stray.
        if (World.Wired is not null)
        {
            _hud.Crosshair.Spread = World.AimSpread(machine);
            _hud.Crosshair.Outlined = _screen.Goggles;
        }

        if (aimsGun)
        {
            ShowGunSight(machine, view);
            return;
        }
        _hud.Crosshair.Single();
        // The crosshair shows what it rests on: an enemy to shoot or a friend to spare (ore and wrecks don't count).
        // It looks along the same line of sight the weapons fire along, as far as they reach.
        var reach = machine.Weapons.Select(w => w.Spec.Range).DefaultIfEmpty(0).Max();
        var (sighted, aimed) = SightAt(GetViewport().GetVisibleRect().Size / 2, reach);
        // A Wired hero hiding in its shadow gives the sight nothing to show; one a geo locator has located stands in brackets.
        if (aimed is not null && InShadow(aimed))
            aimed = null;
        _hud.Crosshair.Located = aimed is not null && LocatedFoe(aimed);
        _hud.Crosshair.Target = aimed is null ? null
            : (aimed.HitPoints / (float)Math.Max(1, aimed.MaxHitPoints), aimed.Armour / (float)Math.Max(1, aimed.MaxArmour));
        // The compass reads the heading as the original's azimuth: degrees anticlockwise from its x axis.
        _hud.Crosshair.Heading = Mathf.RadToDeg(FreeLook ? _aimYaw : machine.Facing + head);
        _hud.Crosshair.Aim = aimed is null ? Crosshair.Sight.None
            : !Foe(aimed) ? Crosshair.Sight.Friend
            : WeaponsBear(machine, view.Eye, sighted) ? Crosshair.Sight.Enemy
            : Crosshair.Sight.Miss;
    }

    /// <summary>
    /// Whether a selected weapon can tilt to the point: within 95% of its DEVIATION_ANGLES either way of where the upper
    /// body faces (MachPhys1stPersonDriver::targetPointAnglesValid); 10 degrees for a weapon without them.
    /// </summary>
    private bool WeaponsBear(Machine machine, Vector3 from, Vector3 point)
    {
        var heading = machine.Facing + HeadNow(machine);
        var ahead = new Vector3(Mathf.Cos(heading), 0, Mathf.Sin(heading));
        var to = point - from;
        var along = to.Dot(ahead);
        var across = (to - ahead * along - Vector3.Up * to.Y).Length();
        var selected = SelectedWeapons(machine);
        return machine.Weapons.Where((_, i) => (selected & (1 << i)) != 0).Any(weapon =>
        {
            var angles = weapon.Spec.Presentation.FirstOrDefault(line => line.Keyword == "DEVIATION_ANGLES")?.Args;
            float Tan(int i) => Mathf.Tan(Mathf.DegToRad(angles is { Count: > 1 } && float.TryParse(angles[i], System.Globalization.CultureInfo.InvariantCulture, out var degrees) ? degrees : 10));
            return across <= 0.95f * along * Tan(0) && Math.Abs(to.Y) <= 0.95f * along * Tan(1);
        });
    }
}
