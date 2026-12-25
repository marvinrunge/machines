using Godot;
using Machines.Sim.Story;

namespace Machines.Game;

// Act 1's view (Machines.Sim.Story.Act1): the pod the trio comes to in, the game's own Pod leaning on its pad, dark with
// its door open until its power comes back; the cells lying in the debris; the hangar's console, which opens the pod's
// hangar (StoryDesk) once the power is back; and the act's cues (a cell taken, the night watch coming, the pod's
// power, a hero refitted), each heard where it happens, some seen.
public partial class Game
{
    // The cells lying in the debris, by their spot's name, while they lie there.
    private readonly Dictionary<string, Node3D> _act1Cells = [];

    // The pod, its lamps (dark until its power comes back), and when its power came back (the run's seconds; -1 before).
    private RigView? _act1Pod;
    private readonly List<Light3D> _act1PodLamps = [];
    private double _act1PowerAt = -1;
    private int _act1DoorStep;

    // The hangar's console in the pod, its display and its screen's light (both dark until the power comes back).
    private Node3D? _act1Console;
    private MeshInstance3D? _act1ConsoleScreen;
    private OmniLight3D? _act1ConsoleLight;

    /// <summary>The pod's lamps' brightness with its power on, each.</summary>
    private const float PodLampEnergy = 2.4f;

    /// <summary>After its power comes back (seconds): the door starts to shut, then opens again (Act1.PowerSeconds later the hangar's console is asked for).</summary>
    private const double PodDoorShuts = 1.2, PodDoorOpens = 5.0;

    /// <summary>
    /// For pictures: MACHINES_SCREENSHOT_POD_POWER=&lt;seconds&gt; shows the pod's power coming back that long into the run
    /// (lamps and door only; the sim's part goes on as it is).
    /// </summary>
    private static readonly double PowerShownAt =
        double.TryParse(System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT_POD_POWER"),
            System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out var at) ? at : double.MaxValue;

    /// <summary>For pictures: MACHINES_SCREENSHOT_PULSE=&lt;seconds&gt; sends out the Locator's scanner pulse that far into the run.</summary>
    private static readonly double PulseShownAt =
        double.TryParse(System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT_PULSE"),
            System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out var pulse) ? pulse : double.MaxValue;

    private bool _pulseShown;

    /// <summary>
    /// The pod, once, and its power each frame: with the power back its lamps flicker on and its door shuts and opens
    /// again. Each power cell left to take lies where its spot is: a junction box of the ship's, glowing green at its seams
    /// with a faint light about it, so it shows in the dark; taken, it is gone.
    /// </summary>
    private void FollowAct1()
    {
        // Act 2 is played on the same ground, the pod and the camp as act 1 left them (Game.StoryAct2 adds its own).
        if (World.Story is not { } story || !StoryOptions.OnCrashPlanet(story.Options.Chapter))
            return;
        _act1Pod ??= Act1Pod();
        if (story.Options.Chapter == StoryOptions.Act2)
            FollowAct2(story);
        _act1Console ??= Act1Console();
        if (!_pulseShown && _runTime >= PulseShownAt)
        {
            _pulseShown = true;
            UseSpecial();
        }
        FollowAct1Landing(story);
        FollowAct1Crater();
        _act1Rockfall ??= Act1Rockfall();
        ShootSkyfall();
        FollowAct1Graveyard(story);
        FollowAct1Wreck(story);
        FollowAct1Modules(story);
        FollowAct1Camp(story);
        ShootAct1Hangar(story);
        ShootAct1Use(story);
        // No building of the sim stands behind it, so its parts (its door leaves) are moved here.
        _act1Pod?.Animate((float)GetProcessDeltaTime(), 0, 0, 0, 0);
        // Inside, the original's own interior of the Pod (its domain: walls with their arches, the grilles, the mast of
        // screens under the roof), as from inside any building of the game; the world shows through its open door.
        if (_act1Pod is { } podView)
            podView.ShowInterior = _driven is not null && podView.InInterior(_firstPersonCamera.GlobalPosition);
        FollowAct1Power(story.Flags.Contains(Act1.PodPower) || _runTime >= PowerShownAt);
        FollowStoryDrone(story);
        foreach (var (name, node) in _act1Cells.ToList())
        {
            if (story.Field.Spots.ContainsKey(name))
                continue;
            node.QueueFree();
            _act1Cells.Remove(name);
        }
        foreach (var (name, spot) in story.Field.Spots)
        {
            if (Act1.Cells.All(c => c.Name != name) || _act1Cells.ContainsKey(name) || Props.Get("junction_box") is not { } model)
                continue;
            var cell = new Node3D { Name = "Cell_" + name, Position = ActorView.World(spot.At) };
            cell.AddChild(new MeshInstance3D
            {
                Mesh = model.Mesh,
                Transform = Props.Place(model, Vector3.Zero, 30, Vector3.One * 1.3f),
            });
            cell.AddChild(new OmniLight3D
            {
                LightColor = new Color(0.35f, 1f, 0.45f),
                LightEnergy = 1.2f,
                OmniRange = 5,
                ShadowEnabled = false,
                Position = Vector3.Up * 1.2f,
            });
            AddChild(cell);
            _act1Cells[name] = cell;
        }
    }

    /// <summary>
    /// The pod: the HD Pod of the prologue's bay (<see cref="SceneModel"/>), turned as Act1.PodFacing has it and leaning
    /// with its pad (the ground under it, tools/planet-maker/wrackoede.py), its door standing open; its lamps inside and
    /// over its door, dark.
    /// </summary>
    private RigView? Act1Pod()
    {
        if (SceneModel("pod") is not RigView pod)
            return null;
        pod.Name = "Act1Pod";
        pod.AddDoors(World.Data.Parm.Construction("POD").Level(1).Geometry);
        pod.DoorsAt(open: true);
        pod.OpenInteriorEntrance();
        var at = ActorView.World(Act1.Pod);
        // Leaning as its pad lies, as the landing's film sets its pod down (a prop's stand=1).
        var lean = FilmCamera.GroundLean(at);
        var up = lean.Y;
        pod.Transform = new Transform3D(lean * new Basis(Vector3.Up, -Mathf.DegToRad(Act1.PodFacing)), at);
        AddChild(pod);
        if (PodFloor() is { } floor)
            pod.AddChild(floor);
        GetNodeOrNull<GroundScatter>("Terrain/GroundScatter")?.ClearUnder(new Vector2(Act1.Pod.X - 15, Act1.Pod.Y - 15),
            new Vector2(Act1.Pod.X + 15, Act1.Pod.Y + 15));
        // Lamps in the pod's own frame (its door is +x): two under its roof, one over the door outside.
        foreach (var (spot, range) in new[] { (new Vector3(-4, 7, -5), 16f), (new Vector3(-4, 7, 6), 16f), (new Vector3(17, 9, 0), 14f) })
        {
            var lamp = new OmniLight3D
            {
                LightColor = new Color(1f, 0.9f, 0.72f), LightEnergy = 0, OmniRange = range, OmniAttenuation = 1.4f,
                ShadowEnabled = false, Position = spot, Name = "PodLamp",
            };
            pod.AddChild(lamp);
            _act1PodLamps.Add(lamp);
        }
        GD.Print($"act 1: pod at {at}, leaning {Mathf.RadToDeg(up.AngleTo(Vector3.Up)):0.0} degrees");
        return pod;
    }

    /// <summary>
    /// For pictures of the pod's hangar: MACHINES_SCREENSHOT_STORY_HANGAR=l7|ike|bob|both (with MACHINES_STORY=akt1,2 and
    /// MACHINES_SCREENSHOT_STORY at the console, e.g. 603,2514,180,-6) has the Locator use the console as soon as it is
    /// asked for, then puts that hero on the hangar's bench; a Grunt is fitted out with the pod's Grunt 2 there, by the
    /// desk as a click would (<c>both</c>: Ike, a second later Bob, a second after that Done, and five seconds later the
    /// night ends). From checkpoint 3, with MACHINES_STORY_SALVAGE giving the graveyard's finds, <c>bolter</c> puts an old
    /// Bolter on Ike, <c>old</c> Bob onto the old Grunt with an old Bolter and closes the hangar four seconds after, so a
    /// later picture shows him on it beside the Locator; <c>module</c> puts the first module found into Ike's module slot with
    /// the modules' shelf shown; <c>ability</c> the first ability found into
    /// the Locator's first slot, and Done; <c>look</c> only puts Ike on the bench as he
    /// came (MACHINES_STORY_OUTFITS). Each step is printed (<c>act 1 hangar: ...</c>).
    /// </summary>
    private void ShootAct1Hangar(StoryRun story)
    {
        if (Act1HangarShot is not { } who || story.Locator != Me || Watching)
            return;
        if (_act1HangarStep == 0 && World.StoryUseTarget(Me) == StoryField.Target + Act1.HangarSpot)
        {
            Issue(new StoryUseCommand(Player, StoryField.Target + Act1.HangarSpot));
            _storyUseHeld = true;
            _act1HangarStep = 1;
            GD.Print($"act 1 hangar: the console used at {_runTime:0.0}");
        }
        else if (_act1HangarStep == 1 && StoryHangarOpen)
        {
            _act1HangarStep = 2;
            _act1HangarAt = _runTime;
            Bench(who switch { "ike" or "both" or "bolter" or "module" or "look" => 1, "bob" or "old" => 2, _ => 0 });
        }
        else if (_act1HangarStep == 2 && who == "ability" && StoryHangarOpen && _runTime - _act1HangarAt >= 1)
        {
            // An ability found into the Locator's first ability slot, then Done: the HUD shows it beside the hero's plates.
            _act1HangarStep = 9;
            var desk = _storyHangar!.Desk;
            var why = desk.Goods(Machines.Sim.Survival.WiredKind.Ability).FirstOrDefault() is { } ability
                ? desk.Put(ability, Machines.Sim.Survival.WiredSlot.Ability(0)) ?? $"{ability.Item.Catalogue} put in" : "no ability";
            GD.Print($"act 1 hangar: at {_runTime:0.0}, an ability on {desk.Name(desk.Seat)}: {why}");
        }
        else if (_act1HangarStep == 9 && StoryHangarOpen && _runTime - _act1HangarAt >= 2)
        {
            _act1HangarStep = 10;
            CloseHangar();
        }
        else if (_act1HangarStep == 2 && who == "module" && StoryHangarOpen && _runTime - _act1HangarAt >= 1)
        {
            // A module found (MACHINES_STORY_SALVAGE) into Ike's module slot, as a drag would, the modules' shelf shown.
            _act1HangarStep = 8;
            var desk = _storyHangar!.Desk;
            _storyHangar.Page.ShowShelf(HangarShelf.Modules);
            var why = desk.Goods(Machines.Sim.Survival.WiredKind.Module).FirstOrDefault() is { } module
                ? desk.Put(module, Machines.Sim.Survival.WiredSlot.Module(0)) ?? $"{module.Item.Catalogue} put in" : "no module";
            GD.Print($"act 1 hangar: at {_runTime:0.0}, a module on {desk.Name(desk.Seat)}: {why}");
        }
        else if (_act1HangarStep == 2 && who == "old" && StoryHangarOpen && _runTime - _act1HangarAt >= 1)
        {
            _act1HangarStep = 6;
            var desk = _storyHangar!.Desk;
            var why = desk.Goods(Machines.Sim.Survival.WiredKind.Chassis).FirstOrDefault(g => g.Item.Catalogue == Act1.OldChassis && g.Locked is null) is { } old
                ? desk.Wear(old) ?? "on the old Grunt" : "no old Grunt";
            GD.Print($"act 1 hangar: at {_runTime:0.0}, {desk.Name(desk.Seat)}: {why}");
        }
        else if ((_act1HangarStep == 2 && who == "bolter" || _act1HangarStep == 6) && StoryHangarOpen && _runTime - _act1HangarAt >= (who == "old" ? 2 : 1))
        {
            // An old Bolter from the graveyard (MACHINES_STORY_SALVAGE) onto the hero's free mounting, as a drag would.
            _act1HangarStep = 5;
            var desk = _storyHangar!.Desk;
            var why = desk.Goods(Machines.Sim.Survival.WiredKind.Weapon).FirstOrDefault(g => g.Item.Catalogue == Act1.OldBolter) is { } bolter
                ? Enum.GetValues<Machines.Sim.Combat.Mounting>().Select(m => Machines.Sim.Survival.WiredSlot.Weapon(m))
                    .Where(slot => desk.Loadout.ChassisEntry.Slot((Machines.Sim.Combat.Mounting)slot.Index) is not null)
                    .Select(slot => desk.Put(bolter, slot)).FirstOrDefault() ?? "a Bolter put on"
                : "no Bolter";
            GD.Print($"act 1 hangar: at {_runTime:0.0}, the Bolter on {desk.Name(desk.Seat)}: {why}");
        }
        else if (_act1HangarStep == 5 && who == "old" && StoryHangarOpen && _runTime - _act1HangarAt >= 5)
        {
            // Done, as its button would: Bob is seen on the old Grunt beside the Locator.
            _act1HangarStep = 7;
            CloseHangar();
            GD.Print($"act 1 hangar: closed at {_runTime:0.0}, Bob on {World.Wired!.Heroes[story.Seats[2]].Loadout.Chassis.Catalogue}");
        }
        else if (_act1HangarStep == 2 && who == "both" && StoryHangarOpen && _runTime - _act1HangarAt >= 1)
        {
            _act1HangarStep = 3;
            Bench(2);
        }
        else if (_act1HangarStep == 3 && StoryHangarOpen && _runTime - _act1HangarAt >= 2)
        {
            // Done, as its button would: the Grunts are seen on their new chassis.
            _act1HangarStep = 4;
            CloseHangar();
            GD.Print($"act 1 hangar: closed at {_runTime:0.0}, Ike on {World.Wired!.Heroes[story.Seats[1]].Loadout.Chassis.Catalogue}, " +
                     $"Bob on {World.Wired.Heroes[story.Seats[2]].Loadout.Chassis.Catalogue}");
        }
        if (_act1HangarStep >= 2 && story.Over && !_act1HangarOver)
        {
            _act1HangarOver = true;
            GD.Print($"act 1 hangar: the part ended at {_runTime:0.0} ({story.Ending}), hangar open {StoryHangarOpen}");
        }

        void Bench(int at)
        {
            var seat = story.Seats[Math.Clamp(at, 0, story.Seats.Count - 1)];
            _storyHangar!.Switch(seat);
            var desk = _storyHangar.Desk;
            var why = seat == story.Locator ? "the Locator's own" : who == "look" ? "as it came" : desk.Goods(Machines.Sim.Survival.WiredKind.Chassis)
                .FirstOrDefault(g => g.Item.Catalogue == "grunt2" && g.Locked is null) is { } grunt2 ? desk.Wear(grunt2) ?? "fitted with grunt2" : "no grunt2";
            GD.Print($"act 1 hangar: at {_runTime:0.0}, {desk.Name(seat)} on the bench: {why}");
        }
    }

    private double _act1HangarAt;
    private bool _act1HangarOver;

    private static readonly string? Act1HangarShot = System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT_STORY_HANGAR") is { Length: > 0 } who
        ? who.ToLowerInvariant() : null;

    private int _act1HangarStep;

    /// <summary>
    /// The pod's hangar console (Act1.Console): the bay's clamp terminal, on the pod's floor at its west side, its screen
    /// turned to the middle, with a faint light of its own that comes on with the pod's power, as its display's picture does
    /// (play test 2026-12-12, A1-14: the console showed its picture in the dead pod).
    /// </summary>
    private Node3D? Act1Console()
    {
        if (Props.Get("clamp_terminal") is not { } model)
            return null;
        var console = new Node3D { Name = "Act1Console", Position = ActorView.World(Act1.Console) + Vector3.Up * 0.04f };
        console.AddChild(_act1ConsoleScreen = new MeshInstance3D { Mesh = model.Mesh, Transform = Props.Place(model, Vector3.Zero, 0, Vector3.One) });
        _act1ConsoleScreen.SetInstanceShaderParameter(Props.ScreenPower, 0f);
        console.AddChild(_act1ConsoleLight = new OmniLight3D
        {
            LightColor = new Color(0.45f, 0.9f, 1f), LightEnergy = 0, OmniRange = 4, ShadowEnabled = false,
            Position = new Vector3(0.8f, 1.5f, 0),
        });
        AddChild(console);
        return console;
    }

    /// <summary>
    /// The pod's own floor in place of the sand its pad runs through: the prologue's deck plating (kit_floor's material, a
    /// plate every 2 m as on the mothership) over the inside of the shell, and black-amber bands across its door and the
    /// open arch at its back. In the pod's frame (its door +x), so it leans with the pod and its pad and hides with it; it
    /// reaches into the shell's walls (the pod-1-fortress shell is about 2 m thick at the ground, its inner face some 11.5 to
    /// 12.5 m from the middle) and no further, so none of it shows outside but in those openings. The ground's stones are
    /// cleared from under it (GroundScatter.ClearUnder), as a building clears them.
    /// </summary>
    private static Node3D? PodFloor()
    {
        if (Props.Get("kit_floor") is not { } kit || kit.Mesh.SurfaceGetMaterial(0) is not Material plating)
            return null;
        var floor = new Node3D { Name = "PodFloor" };
        floor.AddChild(new MeshInstance3D
        {
            Name = "Plating",
            Mesh = FlatMesh(RoundedRect(PodFloorMin, PodFloorMax, 5f), DeckLayout.Module, plating),
            Position = Vector3.Up * PodFloorLift,
            CastShadow = GeometryInstance3D.ShadowCastingSetting.Off,
        });
        foreach (var band in PodThresholds)
            floor.AddChild(new MeshInstance3D
            {
                Name = "Threshold",
                Mesh = FlatMesh([band.Position, new Vector2(band.End.X, band.Position.Y), band.End, new Vector2(band.Position.X, band.End.Y)],
                    1f, new ShaderMaterial { Shader = ThresholdShader.Value }),
                Position = Vector3.Up * (PodFloorLift + 0.01f),
                CastShadow = GeometryInstance3D.ShadowCastingSetting.Off,
            });
        return floor;
    }

    /// <summary>The floor's extent in the pod's frame (x, z; its door +x), halfway into the shell's walls.</summary>
    private static readonly Vector2 PodFloorMin = new(-13.6f, -12.4f), PodFloorMax = new(12.2f, 13f);

    /// <summary>
    /// The bands across the shell's two openings at the ground, from inside out to its outer face: the doorway (under the
    /// door's leaves) and the open arch at its back.
    /// </summary>
    private static readonly Rect2[] PodThresholds =
        [new(10.4f, -3.3f, 2.9f, 7.4f), new(-15.3f, -3.2f, 2.7f, 7f)];

    /// <summary>How high the floor lies over the pad (metres): enough that no sand flickers through, too little to see the machines float.</summary>
    private const float PodFloorLift = 0.04f;

    /// <summary>A rectangle with its corners rounded by <paramref name="radius"/>, its points going round from +x towards +z.</summary>
    private static List<Vector2> RoundedRect(Vector2 min, Vector2 max, float radius)
    {
        var points = new List<Vector2>();
        foreach (var (corner, from) in new[]
                 {
                     (new Vector2(max.X - radius, max.Y - radius), 0f), (new Vector2(min.X + radius, max.Y - radius), 90f),
                     (new Vector2(min.X + radius, min.Y + radius), 180f), (new Vector2(max.X - radius, min.Y + radius), 270f),
                 })
            for (var step = 0; step <= 8; step++)
            {
                var angle = Mathf.DegToRad(from + step * 90f / 8);
                points.Add(corner + radius * new Vector2(Mathf.Cos(angle), Mathf.Sin(angle)));
            }
        return points;
    }

    /// <summary>
    /// A flat convex polygon (x, z) at y 0 facing up (its points going round from +x towards +z), a fan from its middle, its UVs one per <paramref name="tile"/> metres
    /// with tangents for the material's normal map.
    /// </summary>
    private static ArrayMesh FlatMesh(List<Vector2> outline, float tile, Material material)
    {
        var middle = outline.Aggregate(Vector2.Zero, (sum, p) => sum + p) / outline.Count;
        var tool = new SurfaceTool();
        tool.Begin(Mesh.PrimitiveType.Triangles);
        void Point(Vector2 p)
        {
            tool.SetNormal(Vector3.Up);
            tool.SetUV(p / tile);
            tool.AddVertex(new Vector3(p.X, 0, p.Y));
        }
        for (var i = 0; i < outline.Count; i++)
        {
            Point(middle);
            Point(outline[i]);
            Point(outline[(i + 1) % outline.Count]);
        }
        tool.GenerateTangents();
        tool.SetMaterial(material);
        return tool.Commit();
    }

    /// <summary>The doorway's band: diagonal black and amber stripes as along the prologue's lanes (DeckView.Escape), UV in metres.</summary>
    private static readonly Lazy<Shader> ThresholdShader = new(() => new Shader
    {
        Code = """
            shader_type spatial;
            render_mode shadows_disabled;
            void fragment() {
                float s = step(0.5, fract((UV.x + UV.y) / 0.9));
                vec3 amber = vec3(0.95, 0.6, 0.08);
                ALBEDO = mix(vec3(0.03), amber, s);
                EMISSION = amber * s * 0.12;
                ROUGHNESS = 0.8;
            }
            """,
    });

    // The landing (data/planets/wrackoede/landung.cut): asked for by the act's first beat, played once the match shows; while
    // it plays the pod it brings down and the trio inside are not yet there; it ends black, and the trio comes to out of it.
    private bool _act1LandingAsked, _act1Filming;
    private ColorRect? _act1Black;
    private double _act1WokeAt = -1;

    /// <summary>How long the black takes to lift as the trio comes to in the pod after the landing, seconds.</summary>
    private const double WakeSeconds = 3.5;

    /// <summary>
    /// The landing played once the match shows (pictures that set the trio down, MACHINES_SCREENSHOT_STORY, go without it);
    /// while it plays the pod and the trio are hidden; after it the black lifts slowly over the dark pod.
    /// </summary>
    private void FollowAct1Landing(StoryRun story)
    {
        if (_act1LandingAsked && !InCutscene && !Hidden && _runTime > 0.5)
        {
            _act1LandingAsked = false;
            if (string.IsNullOrEmpty(System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT_STORY")))
            {
                GD.Print($"act 1: the landing plays at {_runTime:0.0}");
                PlayCutscene("landung", _ => Act1WakeUp());
            }
        }
        if (InCutscene != _act1Filming)
        {
            _act1Filming = InCutscene;
            // The trio is out of the picture while a film plays (its views keep it so each frame): the landing's pod has
            // not brought them down yet, and at the crater's rim the film looks out from where they stand.
            ActorView.FilmedAway = _act1Filming && World.Story is { } filmed
                ? id => filmed.Seats.Any(seat => World.HeroOf(seat)?.Id == id)
                : null;
            if (_act1Pod is { } pod)
                pod.Visible = !_act1Filming;
            // Nor is what stands in the pod: its console.
            if (_act1Console is { } console)
                console.Visible = !_act1Filming;
            foreach (var seat in story.Seats)
                if (World.HeroOf(seat) is { } hero && _views.TryGetValue(hero.Id, out var view))
                    view.Visible = !_act1Filming;
        }
        if (_act1Black is not { } black)
            return;
        var share = (_runTime - _act1WokeAt) / WakeSeconds;
        if (share >= 1)
        {
            black.GetParent().QueueFree();
            _act1Black = null;
            return;
        }
        // Slow at first, as eyes opening.
        black.Color = new Color(0, 0, 0, 1 - (float)(share * share));
    }

    /// <summary>The landing over, black: the film's fade gives way to a black of the act's own, which lifts over the pod.</summary>
    private void Act1WakeUp()
    {
        if (_filmLook is { } look)
            look.Fade = 0;
        _act1WokeAt = _runTime;
        _act1Black = new ColorRect { Color = Colors.Black, MouseFilter = Control.MouseFilterEnum.Ignore, Name = "Act1Black" };
        _act1Black.SetAnchorsPreset(Control.LayoutPreset.FullRect);
        // Over the world, under the panel (layer 1): the HUD is there as the trio comes to.
        var layer = new CanvasLayer { Layer = 0, Name = "Act1BlackLayer" };
        layer.AddChild(_act1Black);
        AddChild(layer);
        if (_sceneScripted)
            GD.Print("scene: act 1's landing is over, the trio comes to in the pod");
    }

    /// <summary>The pod's power: dark, or back since the moment it came, its lamps flickering on and its door shut and opened again.</summary>
    private void FollowAct1Power(bool powered)
    {
        if (!powered)
        {
            _act1PowerAt = -1;
            if (_act1Pod is { } dark)
                dark.InteriorDark = true;
            _act1ConsoleScreen?.SetInstanceShaderParameter(Props.ScreenPower, 0f);
            return;
        }
        if (_act1PowerAt < 0)
        {
            // From checkpoint 2 on, and in a saved game with it, the power was back before the match began: the lamps burn steady
            // and the door stands open.
            var before = _putBack && _runTime < 1 || World.Story is { Options.Checkpoint: >= 2 } or { Options.Chapter: StoryOptions.Act2 };
            _act1PowerAt = before ? _runTime - 100 : _runTime;
            _act1DoorStep = before ? 2 : 0;
        }
        var since = _runTime - _act1PowerAt;
        // Flickering for a second, then steady.
        var energy = since >= 1.1 ? PodLampEnergy : (int)(since * 14) % 3 == 0 ? 0 : PodLampEnergy * (float)(0.4 + 0.6 * since);
        foreach (var lamp in _act1PodLamps)
            lamp.LightEnergy = energy;
        if (_act1ConsoleLight is { } screen)
            screen.LightEnergy = energy / PodLampEnergy * 0.9f;
        // The display comes on with the lamps, flickering as they do.
        _act1ConsoleScreen?.SetInstanceShaderParameter(Props.ScreenPower, energy / PodLampEnergy);
        if (_act1Pod is not { } pod)
            return;
        pod.InteriorDark = energy == 0;
        var door = ActorView.World(Act1.Door);
        if (_act1DoorStep == 0 && since >= PodDoorShuts)
        {
            pod.DoorsOpen = false;
            GD.Print($"act 1: pod door shuts at {_runTime:0.0}");
            _audio.Play("SID_DOOR", door);
            _act1DoorStep = 1;
        }
        else if (_act1DoorStep == 1 && since >= PodDoorOpens)
        {
            pod.DoorsOpen = true;
            GD.Print($"act 1: pod door opens again at {_runTime:0.0}");
            _audio.Play("SID_DOOR", door);
            _act1DoorStep = 2;
        }
    }

    private bool StoryCueAct1(string[] words, Vector3 at)
    {
        if (World.Story is not { } run || !StoryOptions.OnCrashPlanet(run.Options.Chapter))
            return false;
        if (run.Options.Chapter == StoryOptions.Act2 && StoryCueAct2(words, at))
            return true;
        if (StoryCueAct1Day(words, at) || StoryCueAct1Wreck(words, at) || StoryCueAct1Finale(words, at) || StoryCueSkyfall(words, at))
            return true;
        switch (words)
        {
            case ["storm", "on"]:
                return true;
            case ["landing"]:
                _act1LandingAsked = true;
                return true;
            case ["spot", Act1.HangarSpot]:
                // The console wakes; the hangar opens on the Locator's screen with the cue "hangar".
                StoryAudio.Play("console_chirp", at);
                return true;
            case ["hangar"]:
                if (World.Story is { } story && story.Locator == Me && !Watching)
                    OpenStoryHangar();
                return true;
            case ["refitted", _, _]:
                StoryAudio.Play("mount_clunk", at);
                StoryAudio.Play("loc_servo", at);
                return true;
            case ["fitted"]:
                return true;
            case ["spot", var name] when name != Act1.PowerSpot:
                // The cell wrenched out of the debris: the clatter the night watch hears.
                StoryAudio.Play("strip_snap", at);
                StoryAudio.Play("pipe_far_clang", at);
                return true;
            case ["spot", _]:
                // The cells put in at the pod's back.
                StoryAudio.Play("pod_clamps", at);
                return true;
            case ["night", "watch"]:
                StoryAudio.Play("sting_dread");
                return true;
            case ["pod", "power"]:
                StoryAudio.Play("restart_whine", ActorView.World(Act1.Pod));
                StoryAudio.Play("lift_hum", ActorView.World(Act1.Pod));
                return true;
        }
        return false;
    }
}
