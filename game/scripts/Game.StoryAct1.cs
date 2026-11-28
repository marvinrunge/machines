using Godot;
using Machines.Sim.Story;

namespace Machines.Game;

// Act 1's view (Machines.Sim.Story.Act1): the pod the trio comes to in, the game's own Pod leaning on its pad, dark with
// its door open until its power comes back; the cells lying in the debris; and the act's cues (a cell taken, the Schlepper
// coming and grabbing, the pod's power), each heard where it happens, some seen.
public partial class Game
{
    // The cells lying in the debris, by their spot's name, while they lie there.
    private readonly Dictionary<string, Node3D> _act1Cells = [];

    // The pod, its lamps (dark until its power comes back), and when its power came back (the run's seconds; -1 before).
    private RigView? _act1Pod;
    private readonly List<Light3D> _act1PodLamps = [];
    private double _act1PowerAt = -1;
    private int _act1DoorStep;

    /// <summary>The pod's lamps' brightness with its power on, each.</summary>
    private const float PodLampEnergy = 2.4f;

    /// <summary>After its power comes back (seconds): the door starts to shut, then opens again (Act1.PowerSeconds ends the part).</summary>
    private const double PodDoorShuts = 1.2, PodDoorOpens = 5.0;

    /// <summary>
    /// For pictures: MACHINES_SCREENSHOT_POD_POWER=&lt;seconds&gt; shows the pod's power coming back that long into the run
    /// (lamps and door only; the sim's part goes on as it is).
    /// </summary>
    private static readonly double PowerShownAt =
        double.TryParse(System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT_POD_POWER"),
            System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out var at) ? at : double.MaxValue;

    /// <summary>
    /// The pod, once, and its power each frame: with the power back its lamps flicker on and its door shuts and opens
    /// again. Each power cell left to take lies where its spot is: a junction box of the ship's, glowing green at its seams
    /// with a faint light about it, so it shows in the dark; taken, it is gone.
    /// </summary>
    private void FollowAct1()
    {
        if (World.Story is not { } story || story.Options.Chapter != StoryOptions.Act1)
            return;
        _act1Pod ??= Act1Pod();
        FollowAct1Landing(story);
        // No building of the sim stands behind it, so its parts (its door leaves) are moved here.
        _act1Pod?.Animate((float)GetProcessDeltaTime(), 0, 0, 0, 0);
        FollowAct1Power(story.Flags.Contains(Act1.PodPower) || _runTime >= PowerShownAt);
        foreach (var (name, node) in _act1Cells.ToList())
        {
            if (story.Field.Spots.ContainsKey(name))
                continue;
            node.QueueFree();
            _act1Cells.Remove(name);
        }
        foreach (var (name, spot) in story.Field.Spots)
        {
            if (name == Act1.PowerSpot || _act1Cells.ContainsKey(name) || Props.Get("junction_box") is not { } model)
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
        var at = ActorView.World(Act1.Pod);
        float H(float dx, float dy) => HeightField.Current?.At(Act1.Pod.X + dx, Act1.Pod.Y + dy) ?? at.Y;
        var (slopeX, slopeZ) = ((H(10, 0) - H(-10, 0)) / 20, (H(0, 10) - H(0, -10)) / 20);
        var up = new Vector3(-slopeX, 1, -slopeZ).Normalized();
        var lean = new Basis(new Quaternion(Vector3.Up, up));
        pod.Transform = new Transform3D(lean * new Basis(Vector3.Up, -Mathf.DegToRad(Act1.PodFacing)), at);
        AddChild(pod);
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
                PlayCutscene("landung", _ => Act1WakeUp());
        }
        if (InCutscene != _act1Filming)
        {
            _act1Filming = InCutscene;
            if (_act1Pod is { } pod)
                pod.Visible = !_act1Filming;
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
            return;
        }
        if (_act1PowerAt < 0)
        {
            _act1PowerAt = _runTime;
            _act1DoorStep = 0;
        }
        var since = _runTime - _act1PowerAt;
        // Flickering for a second, then steady.
        var energy = since >= 1.1 ? PodLampEnergy : (int)(since * 14) % 3 == 0 ? 0 : PodLampEnergy * (float)(0.4 + 0.6 * since);
        foreach (var lamp in _act1PodLamps)
            lamp.LightEnergy = energy;
        if (_act1Pod is not { } pod)
            return;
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
        if (World.Story?.Options.Chapter != StoryOptions.Act1)
            return false;
        switch (words)
        {
            case ["storm", "on"]:
                return true;
            case ["landing"]:
                _act1LandingAsked = true;
                return true;
            case ["spot", var name] when name != Act1.PowerSpot:
                // The cell wrenched out of the debris: the clatter the Schlepper hears.
                StoryAudio.Play("strip_snap", at);
                StoryAudio.Play("pipe_far_clang", at);
                return true;
            case ["spot", _]:
                // The cells put in at the pod's back.
                StoryAudio.Play("pod_clamps", at);
                return true;
            case ["schlepper"]:
                StoryAudio.Play("sting_dread");
                return true;
            case ["schlepper", "grab"]:
                StoryAudio.Play("container_scrape", at);
                StoryAudio.Play("metal_groan_big", at);
                return true;
            case ["pod", "power"]:
                StoryAudio.Play("restart_whine", ActorView.World(Act1.Pod));
                StoryAudio.Play("lift_hum", ActorView.World(Act1.Pod));
                return true;
        }
        return false;
    }
}
