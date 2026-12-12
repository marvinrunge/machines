using Godot;
using Machines.Import.Model;
using Machines.Sim.World;

namespace Machines.Game;

// A cutscene's script played by a film camera: its takes made frames, its cues set off as their moments come, and the
// scene's own models (the mothership, the falling pod) moved. Only what is seen and heard: nothing here gives an order.
public abstract partial class FilmCamera
{
    /// <summary>The part of a script being played, if any.</summary>
    protected CutscenePart? _part;

    private int _take = -1;
    private int _cue;
    private float _sceneTime;
    private readonly Dictionary<string, IReadOnlyList<CutscenePoint>> _points = [];
    private readonly Dictionary<string, SceneProp> _props = [];
    private readonly List<Node> _sounds = [];
    // The volume each bus had before a silence lowered it, by name (a chapter's buses come and go and shift the indices).
    private readonly Dictionary<string, float> _hushed = [];
    private Tween? _hush;
    private bool _silenced;
    private Ramp _fade, _glitch, _rumble;
    private bool _rumbled;
    private CameraTilt _tiltFrom, _tiltTo;
    private float _tiltStart, _tiltEase;
    private float? _duskWas, _dimWas;
    private Effects? _effects;

    // The stage a script's space takes are filmed on (made when its part has any), whether the cue or take at hand is in
    // space, and whether the match's own picture drew its world before a space take turned that off.
    private SpaceStage? _space;
    private bool _inSpace;
    private bool? _world3DWas;

    /// <summary>The camera of the space stage while a space take is on, else null.</summary>
    protected Camera3D? SpaceCamera => _space is { Showing: true } stage ? stage.Camera : null;

    /// <summary>
    /// The models of the original a scene shows by name (<c>pod</c>), in a race's colours; the story's own props come from
    /// game/assets/story/props.
    /// </summary>
    public Func<string, Node3D?>? Models { get; set; }

    /// <summary>The player's own machine, the Locator when no story seat says otherwise.</summary>
    protected int? Hero { get; set; }

    /// <summary>The film look the script fades and breaks up.</summary>
    protected abstract FilmLook? Look { get; }

    /// <summary>How far the script has faded the picture to black, 0 to 1.</summary>
    protected float ScriptFade { get; private set; }

    /// <summary>A value easing from one to another over some seconds from a moment.</summary>
    private readonly record struct Ramp(float From, float To, float Start, float Seconds)
    {
        public float At(float time) => Seconds <= 0 || time >= Start + Seconds ? To
            : Mathf.Lerp(From, To, Ease(Mathf.Clamp((time - Start) / Seconds, 0, 1)));
    }

    /// <summary>The file of a cutscene's script by its name: <c>data/planets/&lt;chapter&gt;/&lt;name&gt;.cut</c>.</summary>
    public static string? ScriptPath(string name)
    {
        var planets = System.IO.Path.Combine(Paths.Root, "data", "planets");
        return System.IO.Directory.Exists(planets)
            ? System.IO.Directory.GetFiles(planets, name + ".cut", System.IO.SearchOption.AllDirectories).Order().FirstOrDefault()
            : null;
    }

    /// <summary>The takes of a part, ready to be filmed one after the other.</summary>
    protected Shot[] Takes(CutscenePart part)
    {
        _part = part;
        _take = -1;
        _cue = 0;
        if (part.HasSpace && _space is null)
        {
            _space = new SpaceStage(part.Options);
            AddChild(_space);
        }
        return part.Takes.Select(take => new Shot(take.Name, take.Seconds, u => TakeFrame(take, u))).ToArray();
    }

    /// <summary>
    /// The space stage shown or hidden for a take: shown, it is drawn over the match's picture, and the match's world is
    /// not drawn under it.
    /// </summary>
    private void ShowSpace(bool on)
    {
        if (_space is null || _space.Showing == on)
            return;
        _space.Showing = on;
        var viewport = GetViewport();
        _world3DWas ??= viewport.Disable3D;
        viewport.Disable3D = on || _world3DWas.Value;
    }

    /// <summary>Back from space to the match's picture (the cutscene ending or skipped): the stage hidden.</summary>
    protected void LeaveSpace() => ShowSpace(false);

    /// <summary>
    /// The cut to a take: what was followed is picked up afresh, except that a cockpit cut to the same machine's cockpit
    /// keeps looking where it looked (it is one view, cut only to change where it turns).
    /// </summary>
    protected void Enter(int index)
    {
        if (_part is null)
        {
            Cut();
            return;
        }
        var was = _take >= 0 ? _part.Takes[_take] : null;
        var now = _part.Takes[index];
        Vector3? look = was is { Kind: "cockpit" } && now.Kind == "cockpit" && was.Subject == now.Subject && _followed.TryGetValue("look", out var l) ? l : null;
        _take = index;
        Cut();
        (_letGoSeen, _letGoFrom, _letGoWay) = (null, null, Vector3.Zero);
        ShowSpace(now.Space);
        if (look is { } kept)
            _followed["look"] = kept;
    }

    // ---- the takes' cameras ------------------------------------------------------------------------

    // letgo=: where what the take looks at was last seen while the camera kept up, how fast it went, and where it was
    // when the camera let it go.
    private Vector3? _letGoSeen, _letGoFrom;
    private Vector3 _letGoWay;

    private Frame TakeFrame(CutsceneTake take, float u)
    {
        _inSpace = take.Space;
        var cockpit = take.Kind == "cockpit";
        var fov = take.Number("fov", cockpit ? 62 : 45);
        // fovto=: the lens closes (or opens) to it over the take, a slow push in.
        if (take.Options.ContainsKey("fovto"))
            fov = Mathf.Lerp(fov, take.Number("fovto", fov), Ease(u));
        var blur = take.Number("blur", cockpit ? 0.5f : 1f);
        float? focus = take.Options.ContainsKey("focus") ? take.Number("focus", 20) : null;
        var rate = take.Number("rate", 2.5f);
        Vector3 eye;
        Vector3 ahead;
        switch (take.Kind)
        {
            case "cockpit":
            {
                if (Actor(take.Subject!) is not { } id || Ride(id) is not { } view)
                    return _last;
                eye = view.Eye;
                ahead = new Basis(Vector3.Up, view.Yaw - view.UpperBodyNow - Mathf.Pi / 2) * new Basis(Vector3.Right, Mathf.DegToRad(take.Number("pitch", -2))) * Vector3.Forward;
                focus ??= 25;
                break;
            }
            case "cam":
            {
                if (_world.Deck?.Cameras.FirstOrDefault(c => c.Name == take.Subject) is not { } cam)
                    return _last;
                eye = new Vector3(cam.Position.X, cam.Position.Z, cam.Position.Y);
                ahead = Along(cam.Yaw, cam.Pitch);
                break;
            }
            case "rail":
            {
                if (_world.Deck?.Rails.FirstOrDefault(r => r.Name == take.Subject) is not { Points.Count: >= 2 } rail)
                    return _last;
                (eye, ahead) = OnRail(rail.Points.Select(p => new Vector3(p.X, p.Z, p.Y)).ToList(), Ease(u));
                break;
            }
            case "fixed":
            {
                if (Point(take.Subject!) is not { } at)
                    return _last;
                // to=: the camera glides from its point to that one over the take.
                eye = take.Text("to") is { } glide && Point(glide) is { } end ? at.Lerp(end, Ease(u)) : at;
                ahead = Vector3.Forward;
                break;
            }
            case "chase":
            {
                if (!_props.TryGetValue(take.Subject!, out var prop))
                    return _last;
                // offset= beside it (x, y across, up), easing to to= over the take when given.
                var offset = CutscenePoint.Parse(take.Text("offset") ?? "0,0,0")[0];
                var beside = new Vector3(offset.X, offset.Up, offset.Y);
                if (take.Text("to") is { } toward && CutscenePoint.Parse(toward)[0] is var end)
                    beside = beside.Lerp(new Vector3(end.X, end.Up, end.Y), Ease(u));
                var at = prop.Node.GlobalPosition;
                eye = at + beside;
                ahead = (at - eye).Normalized();
                break;
            }
            default:
                return _last;
        }
        // The view turns towards what it is told to look at, smoothly, from where it looked; lookto=: what it looks at
        // moves there over the take (the camera pans, finding something).
        Vector3? looked = take.Text("look") is { } look && Point(look) is { } target ? target : null;
        if (looked is { } from && take.Text("lookto") is { } later && Point(later) is { } to)
            looked = from.Lerp(to, Ease(u));
        // letgo=: over the take's last seconds the camera no longer keeps up with what it follows: its pan slows to a
        // halt, and what it followed goes on out of the picture.
        if (looked is { } seen && take.Number("letgo", 0) is var letGo and > 0)
        {
            var into = letGo - (1 - u) * take.Seconds;
            if (into <= 0)
            {
                if (_letGoSeen is { } before && _step > 0)
                    _letGoWay = (seen - before) / _step;
                (_letGoSeen, _letGoFrom) = (seen, null);
            }
            else
            {
                _letGoFrom ??= _letGoSeen ?? seen;
                looked = _letGoFrom.Value + _letGoWay * (into - into * into / (2 * letGo));
            }
        }
        var wanted = looked is { } aim && aim.DistanceSquaredTo(eye) > 0.01f
            ? (aim - eye).Normalized()
            : ahead;
        var way = Follow("look", wanted, rate);
        if (way.LengthSquared() < 1e-6f)
            way = wanted;
        return new Frame(eye, eye + way.Normalized() * 30, fov, focus, blur);
    }

    // A direction from a yaw (degrees, 0 east, 90 north) and a pitch (degrees, up positive).
    private static Vector3 Along(float yaw, float pitch)
    {
        var (y, p) = (Mathf.DegToRad(yaw), Mathf.DegToRad(pitch));
        return new Vector3(Mathf.Cos(p) * Mathf.Cos(y), Mathf.Sin(p), Mathf.Cos(p) * Mathf.Sin(y));
    }

    // Where along a rail a share of its length lies, and the way on there.
    private static (Vector3 At, Vector3 Way) OnRail(List<Vector3> points, float share)
    {
        var lengths = points.Zip(points.Skip(1), (a, b) => a.DistanceTo(b)).ToList();
        var left = share * lengths.Sum();
        for (var i = 0; i < lengths.Count; i++)
        {
            if (left <= lengths[i] || i == lengths.Count - 1)
            {
                var way = (points[i + 1] - points[i]).Normalized();
                return (points[i].Lerp(points[i + 1], lengths[i] > 0 ? Mathf.Clamp(left / lengths[i], 0, 1) : 1), way);
            }
            left -= lengths[i];
        }
        return (points[^1], Vector3.Forward);
    }

    // ---- who and where ------------------------------------------------------------------------------

    /// <summary>
    /// A machine a script names: the Locator, Ike or Bob by their seats, or the machine of a role
    /// (<see cref="CutsceneScript.Roles"/>) nearest the camera, other than the player's, picked once a take.
    /// </summary>
    protected int? Actor(string name)
    {
        var seats = _world.Story?.Seats;
        int? Seat(int i) => seats is not null && i < seats.Count ? _world.HeroOf(seats[i])?.Id : null;
        switch (name)
        {
            case "locator":
                return Seat(0) ?? Hero;
            case "ike":
                return Seat(1);
            case "bob":
                return Seat(2);
        }
        if (!CutsceneScript.Roles.TryGetValue(name, out var role))
            return null;
        // Kept while it lives; looked for again while there is none (the Commander comes in during the take).
        var key = "role " + name;
        if (_picked.TryGetValue(key, out var picked) && picked is { } chosen && _world.FindTarget(chosen) is not null)
            return chosen;
        var hero = Hero ?? Seat(0);
        var near = _camera.GlobalPosition;
        return _picked[key] = _world.Machines
            .Where(m => !m.IsDead && m.Id != hero && m.IsType(role.Type, role.Sub) && _view(m.Id) is not null)
            .OrderBy(m => _view(m.Id)!.GlobalPosition.DistanceSquaredTo(near)).ThenBy(m => m.Id)
            .Select(m => (int?)m.Id).FirstOrDefault();
    }

    /// <summary>A point a script names (<see cref="CutscenePoint"/>), the first of its alternatives that is there.</summary>
    protected Vector3? Point(string text)
    {
        if (!_points.TryGetValue(text, out var alternatives))
            _points[text] = alternatives = CutscenePoint.Parse(text);
        foreach (var point in alternatives)
            if (Resolve(point) is { } at)
                return at;
        return null;
    }

    private Vector3? Resolve(CutscenePoint point)
    {
        var deck = _world.Deck;
        var up = new Vector3(0, point.Up, 0);
        // On a deck heights are from its floor; outside, over the ground below; in space there is nothing below.
        if (point.Name is null)
            return deck is not null || _inSpace ? new Vector3(point.X, point.Up, point.Y) : Ground(point.X, point.Y, point.Up);
        var name = point.Name;
        // A point on a prop, in the model's own frame: it moves and turns with it.
        if (point.Local)
            return _props.TryGetValue(name, out var carrier) ? carrier.Node.GlobalTransform * new Vector3(point.X, point.Y, point.Up) : null;
        if (name == "camera")
            return (_inSpace && _space is not null ? _space.Camera : _camera).GlobalPosition + up;
        if (_props.TryGetValue(name, out var prop))
            return prop.Node.GlobalPosition + up;
        if (_inSpace)
            return null;
        if (CutsceneScript.Special.Contains(name) || CutsceneScript.Roles.ContainsKey(name))
            return Actor(name) is { } id && _view(id) is { } view ? view.GlobalPosition + up : null;
        if (deck?.Markers.FirstOrDefault(m => m.Name == name) is { } marker)
            return new Vector3(marker.Position.X, point.Up, marker.Position.Y);
        if (deck?.Cameras.FirstOrDefault(c => c.Name == name) is { } cam)
            return new Vector3(cam.Position.X, cam.Position.Z + point.Up, cam.Position.Y);
        if (deck?.Zones.FirstOrDefault(z => z.Name == name) is { } zone)
            return new Vector3((zone.Min.X + zone.Max.X) / 2, point.Up, (zone.Min.Y + zone.Max.Y) / 2);
        return null;
    }

    // ---- the cues and the scene ---------------------------------------------------------------------

    /// <summary>
    /// The scene at <paramref name="time"/> seconds of the part: the cues come due, the props move, and the fade, the
    /// interference and the rumble follow their ramps. Call it each frame before the take's frame is made, so that a
    /// camera riding beside a prop sees it where it is now.
    /// </summary>
    protected void Scene(float time)
    {
        if (_part is null)
            return;
        _sceneTime = time;
        _effects ??= GetParent()?.GetNodeOrNull<Effects>("Effects");
        while (_cue < _part.Cues.Count && _part.Cues[_cue].At <= time)
        {
            // A slow frame tells the cues that came in it, and what each took (MACHINES_HITCH).
            var cue = _part.Cues[_cue++];
            var since = HitchLog.Start;
            Fire(cue);
            HitchLog.Mark($"cue {cue.Kind} line {cue.Line}{HitchLog.Took(since)}");
        }
        KeepBeat(time);
        var moving = HitchLog.Start;
        foreach (var prop in _props.Values)
            prop.Update(this, time);
        if (HitchLog.Took(moving) is { Length: > 0 } took)
            HitchLog.Mark($"props{took}");
        ScriptFade = Mathf.Clamp(_fade.At(time), 0, 1);
        if (Look is { } look)
            look.Glitch = Mathf.Clamp(_glitch.At(time), 0, 1);
        if (_rumbled)
            CameraRig.Rumble = Mathf.Max(0, _rumble.At(time));
    }

    /// <summary>Drops the cues still to come (a skip): what is already under way plays on.</summary>
    protected void DropCues()
    {
        if (_part is not null)
            _cue = _part.Cues.Count;
    }

    /// <summary>How the script leans the camera now.</summary>
    protected virtual CameraTilt TiltNow() =>
        CameraTilt.Lerp(_tiltFrom, _tiltTo, _tiltEase <= 0 ? 1 : Mathf.Clamp((_sceneTime - _tiltStart) / _tiltEase, 0, 1));

    /// <summary>The script leans the camera (and, in a match, the player's view).</summary>
    protected virtual void Tilt(CameraTilt to, float ease)
    {
        _tiltFrom = TiltNow();
        _tiltTo = to;
        _tiltStart = _sceneTime;
        _tiltEase = ease;
    }

    /// <summary>A voice line: played from the story's voice files (the player's language, else English), or not at all.</summary>
    protected virtual void Say(string id)
    {
        var path = $"res://assets/story/voice/{Lang.Code}/{id}.ogg";
        if (!ResourceLoader.Exists(path))
            path = $"res://assets/story/voice/en/{id}.ogg";
        Play(path, null, 0);
    }

    /// <summary>Words for the story (lights, doors ...): only told on the console here; a match's cutscene passes them on.</summary>
    protected virtual void Event(string words) => GD.Print($"cutscene: event {words} at {_sceneTime:0.00} s");

    private void Fire(CutsceneCue cue)
    {
        _inSpace = cue.Space && _space is not null;
        var stage = _inSpace ? _space!.Effects : _effects;
        var effects = GraphicsSettings.Effects ? stage : null;
        switch (cue.Kind)
        {
            case "line":
                Say(cue.Args[0]);
                break;
            case "sound":
                // In space every sound is heard flat: there is no listener on the stage.
                Play($"res://assets/story/sfx/{cue.Args[0]}.ogg", !_inSpace && cue.Text("at") is { } place ? Point(place) : null, cue.Number("db", 0), cue.Number("for", 0),
                    cue.Number("pitch", 1), cue.Number("from", 0));
                break;
            case "shake" when Point(cue.Args[0]) is { } at:
                CameraRig.Shake(at, cue.Number(1), cue.Number(2));
                break;
            case "rumble":
                _rumbled = true;
                _rumble = new Ramp(CameraRig.Rumble, cue.Number(0), cue.At, cue.Number("ease", 0.5f));
                break;
            case "tilt":
                Tilt(new CameraTilt(cue.Number(0), cue.Number(1), cue.Number("sway", 0), cue.Number("period", 7)), cue.Number("ease", 1));
                break;
            case "glitch":
                // At once, then fading over its seconds.
                _glitch = new Ramp(cue.Number(0), 0, cue.At, cue.Number(1));
                break;
            case "fade":
                _fade = new Ramp(ScriptFade, cue.Number(0), cue.At, cue.Number(1));
                break;
            case "explosion" when Point(cue.Args[0]) is { } at:
                if (_inSpace)
                    effects?.SpaceBlast(at, cue.Number(1));
                else
                    effects?.Explosion(at, cue.Number(1));
                break;
            case "impact" when Point(cue.Args[0]) is { } at:
                Impact(effects, at, cue.Number(1));
                break;
            case "bowshock" when _props.TryGetValue(cue.Args[0], out var shocked):
                shocked.Bowshock(cue.Number(1), cue.At, cue.Number("ease", 1), cue.Number("size", 0));
                break;
            case "sparks" when Point(cue.Args[0]) is { } at:
                effects?.SparkShower(at, cue.Text("toward") is { } toward && Point(toward) is { } aim ? aim - at : null, (int)cue.Number("amount", 40));
                break;
            case "shot" when Point(cue.Args[1]) is { } from && Point(cue.Args[2]) is { } to:
                Shoot(effects, cue.Args[0], from, to, cue.Number("speed", 90));
                break;
            case "fire" when Point(cue.Args[0]) is { } at:
                Burn(stage, at, Carrier(cue.Args[0]), cue.Number(1), cue.Number(2), cue.Number("for", 0));
                break;
            case "smoke" when Point(cue.Args[0]) is { } at:
                var plume = Smoke(stage, at, Carrier(cue.Args[0]), cue.Number(1), cue.Number("rise", 14), cue.Number("early", 0), _inSpace);
                // Smoke rising where a prop is (the pod once it is down) is that prop's and goes with it; smoke at a
                // place of the map stays (the wreck burning far off).
                if (plume is not null && _props.TryGetValue(cue.Args[0], out var smoking))
                    smoking.Left(plume);
                break;
            case "flash" when Point(cue.Args[0]) is { } at:
                Flash(at, cue.Number(1), cue.Number("light", cue.Number(1) * 2), cue.Number("for", 1.2f),
                    cue.Text("colour") is { } colour ? CutscenePoint.Parse(colour)[0] : null, cue.Number("before", 0));
                break;
            case "light" when Point(cue.Args[0]) is { } at:
                Light(at, cue.Number(1), cue.Number("above", 10), cue.Number("energy", 6), cue.Number("angle", 35),
                    cue.Text("colour") is { } tint ? CutscenePoint.Parse(tint)[0] : null);
                break;
            case "prop":
                Prop(cue);
                break;
            case "opening" when Point(cue.Args[0]) is { } hole:
                Opening(hole, cue.Number(1), cue.Number("above", 0.2f));
                break;
            case "silence":
                Silence(cue.Number(0));
                break;
            case "music" when cue.Args[0] == "off":
                MusicOff(cue.Number("fade", 4));
                break;
            case "music":
                // beat= on=: that second of the track is heard at that second of the part, so it starts as far into
                // itself as the part is short of it.
                var beat = cue.Number("beat", -1);
                var on = cue.Number("on", cue.At);
                Music(cue.Args[0], beat >= 0 ? Mathf.Max(0, beat - (on - _sceneTime)) : cue.Number("from", 0), cue.Number("fade", 2), cue.Number("db", 0));
                (_beat, _beatOn) = beat >= 0 ? (beat, on) : (0, float.NaN);
                // back=1: the story's own music comes back when the cutscene ends (a cutscene's music silences it for
                // the rest of the chapter, which is right for a chapter's last cutscene and wrong for its first).
                _musicBack = cue.Number("back", 0) > 0;
                // after=: the track plays on when the cutscene is over, into the play, at that level (dB), to its end.
                _musicAfter = cue.Text("after") is null ? null : cue.Number("after", 0);
                break;
            case "dusk" when !_inSpace && PlanetLookNode() is { } planet:
                _duskWas ??= planet.ForcedNight;
                _dimWas ??= planet.Dim;
                planet.ForcedNight = Mathf.Clamp(cue.Number(0), 0, 1);
                // dim=: the picture darker besides (PlanetLook.Dim), as the forced night's moonlight alone keeps it bright.
                planet.Dim = cue.Number("dim", 0);
                break;
            case "event":
                Event(string.Join(' ', cue.Args));
                break;
            default:
                GD.Print($"cutscene: cue {cue.Kind} at line {cue.Line} has nothing to act on");
                break;
        }
    }

    private PlanetLook? PlanetLookNode() =>
        GetParent()?.GetChildren().OfType<PlanetLook>().FirstOrDefault()
        ?? GetTree().Root.FindChildren("*", "", true, false).OfType<PlanetLook>().FirstOrDefault();

    // A sound of the scene, heard everywhere or from a point; after a silence it alone is heard.
    private void Play(string path, Vector3? at, float db, float seconds = 0, float pitch = 1, float from = 0)
    {
        if (!ResourceLoader.Exists(path) || GD.Load<AudioStream>(path) is not { } stream || GetParent() is not { } parent)
        {
            GD.Print($"cutscene: no sound {path}");
            return;
        }
        var bus = _silenced ? (StringName)"Master" : OwnSounds && AudioServer.GetBusIndex(StoryAudio.FilmBus) >= 0 ? StoryAudio.FilmBus : GameAudio.EffectsBus;
        Node player;
        if (at is { } where)
        {
            var spatial = new AudioStreamPlayer3D { Stream = stream, Bus = bus, VolumeDb = db, UnitSize = 30, MaxDistance = 0, PitchScale = pitch };
            parent.AddChild(spatial);
            spatial.GlobalPosition = where;
            spatial.Finished += spatial.QueueFree;
            spatial.Play(from);
            player = spatial;
        }
        else
        {
            var flat = new AudioStreamPlayer { Stream = stream, Bus = bus, VolumeDb = db, PitchScale = pitch };
            parent.AddChild(flat);
            flat.Finished += flat.QueueFree;
            flat.Play(from);
            player = flat;
        }
        // A loop starts somewhere in its wave (the roar of re-entry at a sixth of its loudest, off its middle), which clicked:
        // it comes in over a moment.
        if (stream is AudioStreamOggVorbis { Loop: true } or AudioStreamWav { LoopMode: not AudioStreamWav.LoopModeEnum.Disabled })
            FadeIn(player, db, 0.25f);
        _sounds.Add(player);
        // A sound that loops (the alarm, the roar of re-entry) plays for its seconds, or until the cutscene ends.
        if (seconds > 0)
            GetTree().CreateTimer(seconds).Timeout += () => Hush(player, 0.6f);
    }

    // A sound coming in from silence to its loudness over seconds, evenly in what is heard (not in decibels).
    private static Tween FadeIn(Node player, float db, float seconds)
    {
        player.Set("volume_db", -80f);
        var target = Mathf.DbToLinear(db);
        var tween = player.CreateTween();
        tween.TweenMethod(Callable.From<float>(share => player.Set("volume_db", Mathf.LinearToDb(Mathf.Max(share * target, 1e-4f)))),
            0f, 1f, seconds);
        return tween;
    }

    // The cutscene's own music (game/assets/<name>.ogg): the story's music makes way, the track starts that many seconds in
    // and comes in over its fade. A silence ends it with the rest; when the cutscene ends it fades out.
    private void Music(string name, float from, float fade, float db)
    {
        var path = $"res://assets/{name}.ogg";
        if (!ResourceLoader.Exists(path) || GD.Load<AudioStream>(path) is not { } stream || GetParent() is not { } parent)
        {
            GD.Print($"cutscene: no music {path}");
            return;
        }
        StoryAudio.MusicOut(Mathf.Max(fade, 0.3f));
        // A track an earlier cutscene left playing on makes way too.
        if (_playingOn is not null && IsInstanceValid(_playingOn))
            Hush(_playingOn, Mathf.Max(fade, 0.3f));
        _playingOn = null;
        string bus = AudioServer.GetBusIndex(StoryAudio.MusicBus) >= 0 ? StoryAudio.MusicBus : "Master";
        var music = new AudioStreamPlayer { Stream = stream, Bus = bus, VolumeDb = -80, Name = "CutsceneMusic" };
        parent.AddChild(music);
        music.Finished += music.QueueFree;
        music.Play(from);
        _musicTween?.Kill();
        _musicTween = FadeIn(music, db, fade);
        _sounds.Add(music);
        _music = music;
        (_musicSince, _musicLeaving, _musicTrim) = (_sceneTime, false, 0);
    }

    /// <summary>
    /// The cutscene's own sounds play beside the world's (StoryAudio.FilmBus), not among them: its script has taken the
    /// world out (its <c>world</c> line), and they are to be heard all the same.
    /// </summary>
    protected bool OwnSounds { get; set; }

    private const float PlayOnEase = 5;
    private AudioStreamPlayer? _music;
    private Tween? _musicTween;
    private float _musicSince, _musicTrim, _beat, _beatOn = float.NaN;
    private bool _musicLeaving, _musicBack;
    private float? _musicAfter;
    // The track a cutscene left playing on into the play (a music cue's after=), until it is over or the next
    // cutscene's music comes.
    private static AudioStreamPlayer? _playingOn;

    // `music off`: the cutscene's music goes slowly, over so many seconds, and a silence after this leaves it to go at
    // its own pace. What is heard falls with the square of the time left: a straight line in decibels is as good as
    // gone after a third of its time, a straight line in what the speaker does holds and then drops.
    private void MusicOff(float seconds)
    {
        if (_music is not { } music || !IsInstanceValid(music))
            return;
        _musicLeaving = true;
        _beatOn = float.NaN;
        music.PitchScale = 1;
        _musicTween?.Kill();
        var from = Mathf.DbToLinear(music.VolumeDb - _musicTrim);
        _musicTween = music.CreateTween();
        _musicTween.TweenMethod(Callable.From<float>(left =>
            music.VolumeDb = Mathf.LinearToDb(Mathf.Max(from * left * left, 1e-4f)) + _musicTrim), 1f, 0f, Mathf.Max(seconds, 0.05f));
        _musicTween.TweenCallback(Callable.From(music.QueueFree));
    }

    // The music held to the picture until its beat has come (beat= on=). Both run by the clock, but the picture's stops
    // for a frame that takes long (a shader built, a piece loaded) and the music's does not: more than a fortieth of a
    // second apart it is played faster or slower until they agree, by as much as brings it right by the beat and by 6 %
    // at the most (2 % while there is time); where that is not enough for more than a twelfth of a second, or they
    // are half a second apart, it is set right at once.
    private void KeepBeat(float time)
    {
        if (float.IsNaN(_beatOn) || _music is not { } music || !IsInstanceValid(music) || !music.Playing || time < _musicSince + 0.5f)
            return;
        var heard = music.GetPlaybackPosition() + (float)AudioServer.GetTimeSinceLastMix();
        var late = _beat - (_beatOn - time) - heard;
        if (time >= _beatOn)
        {
            GD.Print($"cutscene: the music's second {_beat:0.00} at {time:0.00} s, {late * 1000:+0;-0} ms behind the picture");
            music.PitchScale = 1;
            _beatOn = float.NaN;
        }
        else if (Mathf.Abs(late) > 0.5f || (Mathf.Abs(late) > 0.08f && Mathf.Abs(late) > 0.06f * (_beatOn - time)))
        {
            music.Seek(heard + late);
            music.PitchScale = 1;
        }
        else if (Mathf.Abs(late) > 0.025f)
        {
            var needed = Mathf.Abs(late) / Mathf.Max(_beatOn - time, 0.05f);
            music.PitchScale = 1 + Mathf.Sign(late) * Mathf.Clamp(needed, 0.02f, 0.06f);
        }
        else
            music.PitchScale = 1;
    }

    // The leaving music taken off the music's bus and played straight out, as loud as it was heard through its buses:
    // a silence turns every bus down, and it is to go on.
    private void Unbus(AudioStreamPlayer music)
    {
        var through = 0f;
        for (var bus = AudioServer.GetBusIndex(music.Bus); bus > 0; bus = AudioServer.GetBusIndex(AudioServer.GetBusSend(bus)))
            through += AudioServer.GetBusVolumeDb(bus);
        _musicTrim += through;
        music.VolumeDb += through;
        music.Bus = "Master";
    }

    // A sound of the scene fading out and gone.
    private void Hush(Node player, float seconds)
    {
        if (!IsInstanceValid(player) || player.GetParent() is not { } parent)
            return;
        var tween = parent.CreateTween();
        tween.TweenProperty(player, "volume_db", -60f, seconds);
        tween.TweenCallback(Callable.From(player.QueueFree));
    }

    // Every sound of the match fades out; what the script plays from now on is heard alone.
    private void Silence(float seconds)
    {
        _silenced = true;
        // The scene's own sounds (its music too) die away over the same seconds; cut off at once, they clicked.
        // Music that is already going (music off) goes on at its own pace.
        var going = _musicLeaving && _music is not null && IsInstanceValid(_music) ? _music : null;
        foreach (var sound in _sounds.Where(s => IsInstanceValid(s) && s != going))
            Hush(sound, Mathf.Max(seconds, 0.05f));
        _sounds.Clear();
        if (going is not null && going.Bus != "Master")
            Unbus(going);
        if (AudioServer.BusCount < 2)
            return;
        // Kept, so that the end of the scene can stop it (EndScene).
        _hush?.Kill();
        var tween = _hush = CreateTween().SetParallel();
        for (var bus = 1; bus < AudioServer.BusCount; bus++)
        {
            var name = AudioServer.GetBusName(bus);
            _hushed.TryAdd(name, AudioServer.GetBusVolumeDb(bus));
            tween.TweenMethod(Callable.From<float>(db =>
            {
                if (AudioServer.GetBusIndex(name) is var index and >= 0)
                    AudioServer.SetBusVolumeDb(index, db);
            }), AudioServer.GetBusVolumeDb(bus), -80f, Mathf.Max(seconds, 0.01f));
        }
    }

    // A round that only flies, from a muzzle to where it splashes.
    private void Shoot(Effects? effects, string weapon, Vector3 from, Vector3 to, float speed)
    {
        if (effects is null)
            return;
        effects.Shot(from, to, weapon, speed);
        var flight = from.DistanceTo(to) / Mathf.Max(speed, 1);
        GetTree().CreateTimer(flight).Timeout += () =>
        {
            if (IsInstanceValid(effects))
                effects.EnergySplat(to, weapon, to - from);
        };
    }

    // The prop a point lies on in its own frame (name@x,y,z), and where on it: what burns or smokes there goes with it.
    private (Node3D Node, Vector3 At)? Carrier(string text)
    {
        foreach (var point in _points.TryGetValue(text, out var known) ? known : CutscenePoint.Parse(text))
        {
            if (point is { Local: true, Name: { } name } && _props.TryGetValue(name, out var prop))
                return (prop.Node, new Vector3(point.X, point.Y, point.Up));
            if (Resolve(point) is not null)
                return null;
        }
        return null;
    }

    // Puts an emitter at a point, or on the prop the point lies on, moving with it while what it gives off stays behind.
    private static void Place(Node3D emitter, Node parent, Vector3 at, (Node3D Node, Vector3 At)? carrier)
    {
        if (carrier is var (node, local))
        {
            node.AddChild(emitter);
            emitter.Position = local;
            return;
        }
        parent.AddChild(emitter);
        emitter.GlobalPosition = at;
    }

    // Something huge strikes the ground: in space the planet's face under the point (SpaceStage.Surface), on a map the
    // ground there, with a flash, a blast and a column of smoke.
    private void Impact(Effects? effects, Vector3 at, float size)
    {
        if (_inSpace && _space is not null)
        {
            var (ground, up) = _space.Surface(at);
            effects?.PlanetImpact(ground, up, size);
            return;
        }
        Flash(at, size, size * 4, 2, null);
        effects?.Explosion(at, size);
        Smoke(_effects, at, null, size / 3, 20);
    }

    // Flames left burning (under the match's effects, so they outlast the cutscene), for so long or for good.
    private void Burn(Effects? effects, Vector3 at, (Node3D, Vector3)? carrier, float width, float height, float seconds)
    {
        if (effects is null || (_inSpace ? Effects.HullFire(width, height) : Effects.DamageFire(width, height)) is not { } fire)
            return;
        Place(fire, effects, at, carrier);
        fire.Emitting = true;
        if (seconds > 0)
            GetTree().CreateTimer(seconds).Timeout += () =>
            {
                if (IsInstanceValid(fire))
                    fire.Emitting = false;
            };
    }

    // A column of smoke left rising.
    private static Node3D? Smoke(Effects? effects, Vector3 at, (Node3D, Vector3)? carrier, float size, float rise, float early = 0, bool space = false)
    {
        if (effects is null || !GraphicsSettings.Effects)
            return null;
        // In space, filmed wisps drifting out (nothing rises there); on a map, the rising column.
        var plume = space ? Effects.SpaceSmoke(size, rise) : Effects.Plume(8, rise, size * 6, size, new Color(0.16f, 0.15f, 0.14f, 0.85f));
        // Streaming from a moving ship it spreads far behind it: drawn while any of it is in view.
        if (carrier is not null)
            plume.VisibilityAabb = new Aabb(-Vector3.One * size * 60, Vector3.One * size * 120);
        Place(plume, effects, at, carrier);
        // A column already burning when the take begins (early= seconds of it risen).
        plume.Preprocess = early;
        plume.Emitting = true;
        return plume;
    }

    // Where a flash, a lamp or a model of the scene goes: on the space stage for a space cue, else beside the camera.
    private Node StageNode => _inSpace && _space is not null ? _space.Root : this;

    // A blinding flash, swelling and fading, and the light it throws.
    private void Flash(Vector3 at, float size, float range, float seconds, CutscenePoint? rgb, float before = 0)
    {
        var colour = rgb is { } c ? new Color(c.X, c.Y, c.Up) : new Color(1, 0.85f, 0.6f);
        var flash = FxShaders.NewFlash(colour, 6, size, 6);
        flash.SetInstanceShaderParameter("energy", 6f);
        // before=: drawn so many metres nearer the camera, before what it goes off in.
        flash.SetInstanceShaderParameter("nearer", before);
        StageNode.AddChild(flash);
        flash.GlobalPosition = at;
        var light = new OmniLight3D { LightColor = colour, LightEnergy = 12, OmniRange = range, OmniAttenuation = 0.6f, ShadowEnabled = false };
        StageNode.AddChild(light);
        light.GlobalPosition = at + Vector3.Up * size * 0.2f;
        var tween = CreateTween().SetParallel();
        tween.TweenProperty(flash, "scale", Vector3.One * size * 1.8f, seconds).SetEase(Tween.EaseType.Out).SetTrans(Tween.TransitionType.Cubic);
        tween.TweenMethod(Callable.From<float>(e => flash.SetInstanceShaderParameter("energy", e)), 6f, 0f, seconds);
        tween.TweenProperty(light, "light_energy", 0f, seconds * 2.2f).SetEase(Tween.EaseType.Out).SetTrans(Tween.TransitionType.Expo);
        tween.Chain().TweenCallback(Callable.From(() =>
        {
            flash.QueueFree();
            light.QueueFree();
        }));
    }

    // A lamp over a point, shining down on it until the scene ends (it goes with the camera); without shadows, so a ceiling
    // between does not stop it: the pod bay's shaft, where pod 3 is let go, stood black in the middle of the take.
    private void Light(Vector3 at, float range, float above, float energy, float angle, CutscenePoint? rgb)
    {
        var colour = rgb is { } c ? new Color(c.X, c.Y, c.Up) : new Color(1, 0.9f, 0.78f);
        var lamp = new SpotLight3D
        {
            LightColor = colour,
            LightEnergy = 0,
            SpotRange = Mathf.Max(range, above + 1),
            SpotAngle = angle,
            SpotAttenuation = 0.6f,
            ShadowEnabled = false,
        };
        StageNode.AddChild(lamp);
        lamp.GlobalTransform = new Transform3D(Basis.LookingAt(Vector3.Down, Vector3.Forward), at + Vector3.Up * above);
        CreateTween().TweenProperty(lamp, "light_energy", energy, 0.4f);
    }

    // A model of the scene, set moving.
    private void Prop(CutsceneCue cue)
    {
        var name = cue.Args[0];
        // Its way may start where the prop it replaces is now (or on it): read before that one goes.
        var (start, end) = (Point(cue.Args[2]), Point(cue.Args[3]));
        if (_props.Remove(name, out var old))
            old.Node.QueueFree();
        if (start is not { } from || end is not { } to || SceneModel(cue.Args[1]) is not { } model)
        {
            GD.Print($"cutscene: prop {name} ({cue.Args[1]}) at line {cue.Line} is not there");
            return;
        }
        StageNode.AddChild(model);
        if (_opening is not null)
            SeenBelow(model);
        _props[name] = new SceneProp(model, from, to, cue, _inSpace ? _space!.Effects : _effects);
        // engines=: its drives lit at that strength (Effects.Engines knows where its bells are).
        if (cue.Number("engines", 0) is > 0 and var drive && GraphicsSettings.Effects)
            Effects.Engines(model, cue.Args[1], drive);
        _props[name].Update(this, cue.At);
    }

    // A model by name: the story's own props (game/assets/story/props/<name>.glb, or <folder>/<name> under
    // game/assets/story), else the original's (Models).
    private Node3D? SceneModel(string name)
    {
        var path = name.Contains('/') ? $"res://assets/story/{name}.glb" : $"res://assets/story/props/{name}.glb";
        if (ResourceLoader.Exists(path) && GD.Load<PackedScene>(path)?.Instantiate() is Node3D prop)
            return prop;
        return Models?.Invoke(name);
    }

    /// <summary>
    /// Ends what the script set going that outlives the camera: the rumble, the interference, the dusk and the silence
    /// (a match goes on after its cutscene; a film never needs this).
    /// </summary>
    protected void EndScene()
    {
        if (_rumbled)
            CameraRig.Rumble = 0;
        _rumbled = false;
        if (Look is { } look)
            look.Glitch = 0;
        if (_duskWas is { } dusk && PlanetLookNode() is { } planet)
            planet.ForcedNight = dusk;
        if (_dimWas is { } dim && PlanetLookNode() is { } dimmed)
            dimmed.Dim = dim;
        (_duskWas, _dimWas) = (null, null);
        // A silence still going would otherwise have the last word: tweens step after the nodes in a frame, so one that ends
        // with the scene set every bus to -80 dB after they were given back here, and the game's Effects bus, which outlives
        // the chapter, stayed silent until the options' slider was moved (play test 2026-12-12, A1-33: act 1 after the
        // prologue's Abwurf, whose silence ends with the film).
        _hush?.Kill();
        _hush = null;
        foreach (var (name, db) in _hushed)
            if (AudioServer.GetBusIndex(name) is var bus and >= 0)
                AudioServer.SetBusVolumeDb(bus, db);
        _hushed.Clear();
        _silenced = false;
        foreach (var prop in _props.Values)
            prop.Leave();
        _musicTween?.Kill();
        if (_music is not null && IsInstanceValid(_music) && _music.Playing && _musicAfter is { } after && !_musicLeaving)
        {
            // It plays on into the play (after=), easing to the level it has there, evenly in what is heard; the story's
            // own music, which it keeps silent, comes back when it is over (back=1).
            var on = _music;
            on.PitchScale = 1;
            _sounds.Remove(on);
            var (from, to) = (Mathf.DbToLinear(on.VolumeDb), Mathf.DbToLinear(after));
            on.CreateTween().TweenMethod(Callable.From<float>(share =>
                on.VolumeDb = Mathf.LinearToDb(Mathf.Max(Mathf.Lerp(from, to, share), 1e-4f))), 0f, 1f, PlayOnEase);
            if (_musicBack)
                on.Finished += () => StoryAudio.Cue(null);
            _playingOn = on;
            GD.Print($"cutscene: the music plays on at {after:0.#} dB, {on.Stream.GetLength() - on.GetPlaybackPosition():0} s of it left");
        }
        else
        {
            if (_music is not null && IsInstanceValid(_music))
                Hush(_music, 2f);
            if (_musicBack)
                StoryAudio.Cue(null);
        }
        (_music, _musicTween, _beatOn, _musicLeaving, _musicBack, _musicAfter) = (null, null, float.NaN, false, false, null);
        foreach (var sound in _sounds.Where(s => IsInstanceValid(s) && s is AudioStreamPlayer { Stream: AudioStreamOggVorbis { Loop: true } }
            or AudioStreamPlayer3D { Stream: AudioStreamOggVorbis { Loop: true } }))
            Hush(sound, 0.8f);
        CloseOpening();
        // The match's world drawn again, the space stage gone.
        LeaveSpace();
        if (_space is not null && IsInstanceValid(_space))
            _space.QueueFree();
        _space = null;
        _world3DWas = null;
    }

    /// <summary>A model in a livery of its own outside a film: every mesh's colours multiplied by a tint (the Löscher in his clamp).</summary>
    internal static void PaintModel(Node node, Color tint) => SceneProp.Paint(node, tint);

    /// <summary>
    /// How something standing on the ground at a place leans with it (the planet's heights 10 m either side): act 1's pod
    /// on its pad, and the film's pod that comes down there (a prop's <c>stand=1</c>). Level where there is no planet.
    /// </summary>
    internal static Basis GroundLean(Vector3 at)
    {
        if (HeightField.Current is not { } ground)
            return Basis.Identity;
        var (slopeX, slopeZ) = ((ground.At(at.X + 10, at.Z) - ground.At(at.X - 10, at.Z)) / 20, (ground.At(at.X, at.Z + 10) - ground.At(at.X, at.Z - 10)) / 20);
        return new Basis(new Quaternion(Vector3.Up, new Vector3(-slopeX, 1, -slopeZ).Normalized()));
    }

    /// <summary>A model of the scene moving from one point to another: a ship burning through the air, a pod falling.</summary>
    private sealed class SceneProp
    {
        public Node3D Node { get; }
        private readonly Vector3 _from, _to;
        private readonly float _start, _seconds, _until, _yaw, _land, _lean, _sink;

        // stand=1: it stands as the ground lies under its goal, all the way down, and falls along its own axis from as far
        // off as the cue's start is (it falls as it will lie, its trail straight behind it).
        private readonly Basis? _stand;

        // heat=: its bow (its base, which meets the air) glows, white-hot in flight and cooling to a dull red once it has
        // landed, the rest of the hull dark; the overlay that draws it, the base's middle in the model's frame, the light
        // it throws on the ground and the embers that drift about it after the landing.
        private readonly float _heat;
        private readonly ShaderMaterial? _heatSkin;
        private readonly Vector3 _bow;
        private OmniLight3D? _heatLight;
        private GpuParticles3D? _heatEmbers;

        // What a cue put into the match's own world at this prop's place (the smoke rising from it).
        private readonly List<Node> _left = [];

        public void Left(Node node) => _left.Add(node);

        /// <summary>
        /// The cutscene is over: what the prop left in the match's own world goes with it. The embers about a hull that
        /// came down and the smoke rising from it are the world's, not the prop's, and went on where it had stood:
        /// after the landing's film they drifted and stood in the pod the trio wakes in (user 2026-12-08).
        /// </summary>
        public void Leave()
        {
            foreach (var node in _left.Append(_heatEmbers).Where(n => n is not null && IsInstanceValid(n)))
                node!.QueueFree();
            _left.Clear();
            _heatEmbers = null;
        }
        private readonly string _ease;
        private readonly string? _nose;
        private readonly Effects? _effects;
        private readonly MeshInstance3D? _trail;
        private readonly float _trailWidth;
        private readonly MoteTrail? _motes;
        private readonly List<Vector3> _past = [];
        private float _sampled = float.MinValue;
        private float? _landed;

        // turn=: the yaw it turns to over its seconds; walk=: its legs walk while it moves (a machine's rig); the time it was last moved at.
        private readonly float? _turn;
        private readonly bool _walk;
        private float _movedAt = float.NaN;

        private readonly float _heatRadius;

        // The glowing shells and their light, which cool once it has landed.
        private readonly List<MeshInstance3D> _shells = [];
        private readonly OmniLight3D? _light;
        private readonly float _glow;

        // The shock before its nose (made on the first bowshock cue), its light, and how it eases from one strength to another.
        private readonly List<MeshInstance3D> _shockShells = [];
        private bool _shocked;
        private Vector3 _ahead;
        private OmniLight3D? _shockLight;
        private GpuParticles3D? _streaks, _embers;
        private float _shockFrom, _shockTo, _shockStart, _shockEase, _shockNow;

        public SceneProp(Node3D node, Vector3 from, Vector3 to, CutsceneCue cue, Effects? effects)
        {
            Node = node;
            _from = from;
            _to = to;
            _start = cue.At;
            _seconds = Mathf.Max(cue.Number(4), 0.01f);
            _until = cue.Number("until", float.MaxValue);
            _yaw = Mathf.DegToRad(cue.Number("yaw", 0));
            _land = cue.Number("land", 0);
            _lean = Mathf.DegToRad(cue.Number("lean", 0));
            _sink = cue.Number("sink", 0);
            _stand = cue.Number("stand", 0) > 0 ? GroundLean(to) : null;
            if (_stand is { } standing)
                _from = to + standing.Y.Normalized() * from.DistanceTo(to);
            _ease = cue.Text("ease") ?? "linear";
            _nose = cue.Text("nose");
            _effects = effects;
            _turn = cue.Options.ContainsKey("turn") ? Mathf.DegToRad(cue.Number("turn", 0)) : null;
            _walk = cue.Number("walk", 0) > 0;
            node.Scale = Vector3.One * cue.Number("scale", 1);
            // paint=r,g,b: its colours multiplied by that (a machine of the story in a livery of its own, the Löscher's black and red).
            if (cue.Text("paint") is { } paint && CutscenePoint.Parse(paint)[0] is var tint)
                Paint(node, new Color(tint.X, tint.Y, tint.Up));
            // eyes=r,g,b: two lights glowing at the front of a machine (its +x), high up, seen through smoke and haze.
            if (cue.Text("eyes") is { } eyes && CutscenePoint.Parse(eyes)[0] is var lit)
                Eyes(new Color(lit.X, lit.Y, lit.Up));
            if (cue.Number("glow", 0) is > 0 and var glow)
            {
                _glow = glow;
                _light = Glow(node, glow, _nose == "+x" ? 1 : -1, _shells);
            }
            if (cue.Number("heat", 0) is > 0 and var heat)
            {
                _heat = heat;
                var (box, _) = Bounds();
                _bow = new Vector3(box.GetCenter().X, box.Position.Y, box.GetCenter().Z);
                _heatSkin = new ShaderMaterial { Shader = HeatShader.Value };
                // The glow reaches up over the lower third of the hull, and as much higher as half of what the ground swallows.
                _heatSkin.SetShaderParameter("reach", box.Size.Y * 0.34f + _sink * 0.5f);
                foreach (var mesh in node.FindChildren("*", nameof(MeshInstance3D), true, false).OfType<MeshInstance3D>())
                    if (mesh.Mesh is not null && mesh.MaterialOverride is null)
                        mesh.MaterialOverlay = _heatSkin;
                _heatLight = new OmniLight3D
                {
                    LightColor = new Color(1, 0.42f, 0.14f), LightEnergy = 0, OmniRange = Mathf.Max(box.Size.X, box.Size.Z) * 1.6f, OmniAttenuation = 1.4f,
                    // Above what the ground swallows of it (sink=), or it would shine under the ground once it is down, and
                    // high enough to light the ground round it and not only graze it.
                    ShadowEnabled = false, Position = _bow + Vector3.Up * (box.Size.Y * 0.2f + _sink), Name = "HeatLight",
                };
                node.AddChild(_heatLight);
                _heatRadius = Mathf.Max(box.Size.X, box.Size.Z) * 0.5f;
            }
            if (cue.Number("trail", 0) is > 0 and var across && cue.Number("motes", 0) > 0)
            {
                // motes=1: the trail is a cloud of glowing motes in place of the band.
                _motes = new MoteTrail(across);
                node.AddChild(_motes.Node);
            }
            else if (cue.Number("trail", 0) is > 0 and var width)
            {
                _trailWidth = width;
                _trail = new MeshInstance3D { MaterialOverride = TrailMaterial.Value, CastShadow = GeometryInstance3D.ShadowCastingSetting.Off };
                _trail.SetInstanceShaderParameter("width", width);
                // Its points are the world's: the trail is not moved with the model.
                _trail.TopLevel = true;
                node.AddChild(_trail);
            }
        }

        /// <summary>A machine's eyes: two glowing dots and a faint light at the front of its bounds, high up, a little apart.</summary>
        private void Eyes(Color colour)
        {
            var (box, _) = Bounds();
            var front = new Vector3(box.End.X - box.Size.X * 0.1f, box.Position.Y + box.Size.Y * 0.7f, box.GetCenter().Z);
            foreach (var side in new[] { -1f, 1f })
            {
                var eye = new MeshInstance3D
                {
                    Name = "Eye",
                    Mesh = new QuadMesh { Size = Vector2.One * Mathf.Max(box.Size.Y * 0.09f, 0.2f) },
                    Position = front + Vector3.Back * side * box.Size.Z * 0.05f,
                    MaterialOverride = EyeMaterial.Value,
                    CastShadow = GeometryInstance3D.ShadowCastingSetting.Off,
                };
                eye.SetInstanceShaderParameter("colour", colour);
                Node.AddChild(eye);
            }
            Node.AddChild(new OmniLight3D
            {
                LightColor = colour, LightEnergy = 2.5f, OmniRange = Mathf.Max(box.Size.X, 3), ShadowEnabled = false,
                Position = front + Vector3.Right * box.Size.X * 0.15f,
            });
        }

        // A glowing dot facing the camera, a few pixels at the least far off, unfogged (as act 1's camp lights).
        private static readonly Lazy<ShaderMaterial> EyeMaterial = new(() => new ShaderMaterial
        {
            Shader = new Shader
            {
                Code = """
                    shader_type spatial;
                    render_mode unshaded, blend_add, depth_draw_never, shadows_disabled, cull_disabled, fog_disabled;
                    instance uniform vec3 colour : source_color = vec3(1.0, 0.1, 0.05);
                    void vertex() {
                        float far = length((MODELVIEW_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz);
                        MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0], INV_VIEW_MATRIX[1], INV_VIEW_MATRIX[2], MODEL_MATRIX[3]);
                        VERTEX *= clamp(far / 60.0, 1.0, 4.0);
                    }
                    void fragment() {
                        float d = length(UV - vec2(0.5)) * 2.0;
                        ALBEDO = colour * (smoothstep(1.0, 0.0, d) * 1.2 + smoothstep(0.35, 0.0, d) * 2.5);
                    }
                    """,
            },
        });

        /// <summary>Every mesh of a model with its colours multiplied by a tint, drawn over it (MaterialOverlay).</summary>
        internal static void Paint(Node node, Color tint)
        {
            var overlay = new ShaderMaterial { Shader = PaintShader.Value };
            overlay.SetShaderParameter("tint", tint);
            foreach (var mesh in node.FindChildren("*", "MeshInstance3D", true, false).OfType<MeshInstance3D>().Append(node as MeshInstance3D).OfType<MeshInstance3D>())
                mesh.MaterialOverlay = overlay;
        }

        private static readonly Lazy<Shader> PaintShader = new(() => new Shader
        {
            Code = """
                shader_type spatial;
                render_mode unshaded, blend_mul, depth_draw_never, cull_back, shadows_disabled, fog_disabled;
                uniform vec3 tint : source_color = vec3(1.0);
                void fragment() { ALBEDO = tint; }
                """,
        });

        public void Update(FilmCamera camera, float time)
        {
            Node.Visible = time < _until;
            var u = Mathf.Clamp((time - _start) / _seconds, 0, 1);
            var e = _ease switch
            {
                "in" => u * u,
                "out" => 1 - (1 - u) * (1 - u),
                "both" => Ease(u),
                _ => u,
            };
            var at = _from.Lerp(_to, e);
            var way = (_to - _from).Normalized();
            // A nose (+x or -x of the model) points along the way; anything else turns by its yaw.
            if (_nose is "+x" or "-x" && way.LengthSquared() > 0)
            {
                var x = _nose == "+x" ? way : -way;
                var z = x.Cross(Vector3.Up);
                z = z.LengthSquared() < 1e-6f ? Vector3.Back : z.Normalized();
                var y = z.Cross(x).Normalized();
                Node.Basis = new Basis(x, y, z).Scaled(Node.Scale);
            }
            // Or its bottom (-y) or top leads, a pod falling base first.
            else if (_nose is "+y" or "-y" && way.LengthSquared() > 0)
            {
                var y = _nose == "+y" ? way : -way;
                var x = Vector3.Forward.Cross(y);
                x = x.LengthSquared() < 1e-6f ? Vector3.Right : x.Normalized();
                var z = x.Cross(y).Normalized();
                Node.Basis = new Basis(x, y, z).Scaled(Node.Scale);
            }
            else
            {
                var basis = new Basis(Vector3.Up, _turn is { } turn ? Mathf.LerpAngle(_yaw, turn, e) : _yaw);
                if (_stand is { } stand)
                    basis = stand * basis;
                // lean=: upright, but its base tipped that many degrees into the way it falls (at most as far as the way
                // itself), and it strikes the ground so, slanting along its path.
                var axis = Vector3.Down.Cross(way);
                if (_stand is null && _lean > 0 && axis.LengthSquared() > 1e-6f)
                {
                    var angle = Mathf.Min(_lean, Vector3.Down.AngleTo(way));
                    basis = new Basis(axis.Normalized(), angle) * basis;
                }
                Node.Basis = basis.Scaled(Node.Scale);
            }
            if (_land > 0 && u >= 1 && _landed is null)
                Land(camera, at, time);
            if (_landed is { } landed)
            {
                // It bounces once or twice and settles, rocking.
                var t = time - landed;
                var hop = _land * 0.35f * Mathf.Exp(-t * 5) * Mathf.Abs(Mathf.Sin(t * 12));
                // sink=: it drives that many metres into the ground along its own axis at once, and hardly bounces.
                at += Vector3.Up * hop * (_sink > 0 ? 0.15f : 1);
                at -= Node.Basis.Y.Normalized() * _sink * Mathf.Min(1, t * 10);
                Node.Basis = Node.Basis.Rotated(Vector3.Right, 0.06f * Mathf.Exp(-t * 3) * Mathf.Sin(t * 9));
                Cool(Mathf.Exp(-t / 1.5f));
            }
            if (_walk && Node is RigView rig)
            {
                // Its legs keep pace with its way: walking while it moves, at rest once it stands.
                var delta = float.IsNaN(_movedAt) ? 0 : Mathf.Max(time - _movedAt, 0);
                var speed = delta > 0 && u > 0 && u < 1 ? Node.GlobalPosition.DistanceTo(at) / delta : 0;
                rig.Animate(delta, speed, 0, Mathf.Max(speed, 1), 0);
                _movedAt = time;
            }
            Node.GlobalPosition = at;
            if (_heatSkin is not null)
            {
                // White-hot while it falls; landed, it cools quickly at first and then keeps a dull glow at the bow.
                var hot = _heat * (_landed is { } since ? Mathf.Max(0.3f, Mathf.Exp(-(time - since) / 3f)) : 1);
                _heatSkin.SetShaderParameter("bow", Node.GlobalTransform * _bow);
                _heatSkin.SetShaderParameter("axis", Node.GlobalBasis.Y.Normalized());
                _heatSkin.SetShaderParameter("heat", hot);
                if (_heatLight is not null)
                    // Down, it lights the sand it threw up for as long as the film looks (its skin cools further than its light).
                    _heatLight.LightEnergy = (_landed is null ? hot * 5 : Mathf.Max(hot, 0.55f) * 14) * (0.9f + 0.1f * Mathf.Sin(time * 13));
                if (_heatEmbers is not null)
                    _heatEmbers.AmountRatio = Mathf.Clamp(hot * 1.4f, 0.25f, 1);
            }
            if (_trail is not null)
                Trail(at, time);
            _motes?.Update(at, time, _landed is not null);
            if (_shocked)
            {
                var share = _shockEase <= 0 ? 1 : Mathf.Clamp((time - _shockStart) / _shockEase, 0, 1);
                _shockNow = Mathf.Lerp(_shockFrom, _shockTo, Ease(share));
                // It meets the air the way the prop flies, whichever way the model is turned.
                var ahead = way.LengthSquared() > 0 ? way : (Node.GlobalBasis * _ahead).Normalized();
                foreach (var shell in _shockShells)
                {
                    shell.SetInstanceShaderParameter("energy", _shockNow);
                    shell.SetInstanceShaderParameter("ahead", ahead);
                    shell.Visible = _shockNow > 0.001f;
                }
                foreach (var particles in new[] { _streaks, _embers })
                    if (particles is not null)
                        particles.GlobalBasis = Basis.LookingAt(ahead, Mathf.Abs(ahead.Y) > 0.98f ? Vector3.Forward : Vector3.Up);
                if (_shockLight is not null)
                    _shockLight.LightEnergy = _shockNow * 3 * (0.85f + 0.15f * Mathf.Sin(time * 31));
                foreach (var particles in new[] { _streaks, _embers })
                    if (particles is not null)
                    {
                        particles.AmountRatio = Mathf.Clamp(_shockNow / 4, 0, 1);
                        particles.Emitting = _shockNow > 0.05f && GraphicsSettings.Effects;
                    }
            }
        }

        /// <summary>
        /// The bow shock: a skin of glowing air over the model's own shape, standing off it before the way it flies and hugging
        /// its flanks, brightest at the front, easing to <paramref name="strength"/> (0 gone) over <paramref name="ease"/> seconds
        /// from <paramref name="start"/>; <paramref name="size"/> metres the width its particles are born over, or the model's.
        /// </summary>
        public void Bowshock(float strength, float start, float ease, float size)
        {
            if (!_shocked)
            {
                _shocked = true;
                var (box, ahead) = Bounds();
                _ahead = ahead;
                var length = Mathf.Abs(ahead.Dot(box.Size));
                var across = size > 0 ? size : Mathf.Max(box.Size.X + box.Size.Y + box.Size.Z - length, 1) * 1.2f;
                var tip = box.GetCenter() + ahead * length * 0.5f;
                // A shell over every mesh of the model, pushed out along its normals (far before the front, close on the
                // flanks): the shock takes the hull's own shape.
                foreach (var mesh in Node.FindChildren("*", nameof(MeshInstance3D), true, false).OfType<MeshInstance3D>().ToList())
                {
                    if (mesh.Mesh is null || mesh.MaterialOverride is not null)
                        continue;
                    var shell = new MeshInstance3D { Mesh = mesh.Mesh, MaterialOverride = ShockMaterial.Value, CastShadow = GeometryInstance3D.ShadowCastingSetting.Off, Name = "Bowshock", Visible = false };
                    shell.SetInstanceShaderParameter("inflate", length * 0.025f);
                    mesh.AddChild(shell);
                    _shockShells.Add(shell);
                }
                var facing = Basis.LookingAt(ahead, Mathf.Abs(ahead.Y) > 0.98f ? Vector3.Forward : Vector3.Up);
                // The air it tears: fine streaks swept back along the hull, embers left behind.
                (_streaks, _embers) = Effects.ShockParticles(across, length);
                foreach (var particles in new[] { _streaks, _embers })
                {
                    particles.AmountRatio = 0;
                    particles.Emitting = false;
                    Node.AddChild(particles);
                    particles.Transform = new Transform3D(facing, tip - ahead * length * 0.05f);
                }
                _shockLight = new OmniLight3D { LightColor = new Color(1, 0.6f, 0.3f), OmniRange = length * 2.5f, OmniAttenuation = 1.4f, ShadowEnabled = false };
                Node.AddChild(_shockLight);
                _shockLight.Position = tip + ahead * length * 0.1f;
            }
            _shockFrom = _shockNow;
            _shockTo = strength;
            _shockStart = start;
            _shockEase = ease;
        }

        // The model's box in its own frame, and the way its nose points in it.
        private (Aabb Box, Vector3 Ahead) Bounds()
        {
            var ahead = _nose switch
            {
                "+x" => Vector3.Right,
                "-x" => Vector3.Left,
                "+y" => Vector3.Up,
                "-y" => Vector3.Down,
                _ => Vector3.Forward,
            };
            var inverse = Node.GlobalTransform.AffineInverse();
            Aabb? box = null;
            foreach (var mesh in Node.FindChildren("*", nameof(MeshInstance3D), true, false).OfType<MeshInstance3D>())
            {
                if (mesh.Mesh is null || mesh.MaterialOverride is not null)
                    continue;
                var local = (inverse * mesh.GlobalTransform) * mesh.GetAabb();
                box = box is { } b ? b.Merge(local) : local;
            }
            return (box ?? new Aabb(-Vector3.One, Vector3.One * 2), ahead);
        }

        private void Land(FilmCamera camera, Vector3 at, float time)
        {
            _landed = time;
            if (GraphicsSettings.Effects && _effects is not null)
            {
                // A hull as wide as a house throws nothing up out of its middle (user 2026-12-07: the sand started inside
                // the pod and came out through its walls): fire, sand and dust go up in a ring round it.
                var (box, _) = Bounds();
                var around = Mathf.Max(box.Size.X, box.Size.Z) * 0.5f * Node.Scale.X;
                if (around < 3)
                    around = 0;
                if (camera is not null)
                    GD.Print($"cutscene: a prop lands, {around:0.0} m from its middle to its wall");
                if (around > 0)
                    _effects.RimBlast(at, _land, around);
                else
                    _effects.Explosion(at, _land);
                _effects.KickUp(at, new Vector2(_land * 3, _land * 3));
                // The ground's sand: shot up over the strike and coming down again, and a cloud of it rolling out low
                // all round, as dark as the night is.
                var sand = new Color(0.62f, 0.47f, 0.32f);
                _effects.SandFountain(at, _land * 14, sand, around);
                _effects.DustBurst(at, _land * 12, (sand * Mathf.Lerp(1, 0.45f, PlanetLook.Night)) with { A = 1 }, around);
            }
            _effects?.Scorch(at, _land * 2);
            // What the heat left: embers drifting about the glowing bow, for as long as the film shows it.
            if (_heatSkin is not null && GraphicsSettings.Effects && _effects is not null)
            {
                _heatEmbers = Effects.HeatEmbers(_heatRadius);
                _effects.AddChild(_heatEmbers);
                _heatEmbers.GlobalPosition = at + Vector3.Up * 0.5f;
                _heatEmbers.Emitting = true;
            }
            // Not in the warm-up's rehearsal (FilmCamera.Rehearsal.cs), which has no camera and nothing to shake.
            if (camera is not null)
                CameraRig.Shake(at, 4 + _land, 0.9f);
        }

        // The trail: where the model has been, newest first, as a band that widens and cools to smoke.
        private void Trail(Vector3 at, float time)
        {
            // Down, the trail draws itself in from its far end and is gone in a moment (it stood on as a white pole).
            if (_landed is not null)
            {
                for (var i = 0; i < 3 && _past.Count > 0; i++)
                    _past.RemoveAt(_past.Count - 1);
                _trail!.Visible = _past.Count >= 2;
                if (!_trail.Visible)
                    return;
            }
            else if (time - _sampled >= 0.08f)
            {
                _sampled = time;
                _past.Insert(0, at);
                if (_past.Count > 90)
                    _past.RemoveAt(_past.Count - 1);
            }
            else if (_past.Count > 0)
                _past[0] = at;
            if (_past.Count < 2 || _past[0].DistanceSquaredTo(_past[^1]) < 1)
                return;
            _trail!.Mesh = FxShaders.RibbonMesh(_past);
            _trail.ExtraCullMargin = _trailWidth * 4;
        }

        // The glow at that share of its heat.
        private void Cool(float share)
        {
            foreach (var shell in _shells)
                shell.SetInstanceShaderParameter("energy", _glow * share);
            if (_light is not null)
                _light.LightEnergy = _glow * 2 * share;
        }

        // A shell of fire round every mesh of the model, brightest where it meets the air, and its light.
        private static OmniLight3D Glow(Node3D model, float energy, float nose, List<MeshInstance3D> shells)
        {
            foreach (var mesh in model.FindChildren("*", nameof(MeshInstance3D), true, false).OfType<MeshInstance3D>().ToList())
            {
                if (mesh.Mesh is null)
                    continue;
                var shell = new MeshInstance3D { Mesh = mesh.Mesh, MaterialOverride = GlowMaterial.Value, CastShadow = GeometryInstance3D.ShadowCastingSetting.Off };
                shell.SetInstanceShaderParameter("energy", energy);
                shell.SetInstanceShaderParameter("nose", nose);
                mesh.AddChild(shell);
                shells.Add(shell);
            }
            var light = new OmniLight3D { LightColor = new Color(1, 0.55f, 0.25f), LightEnergy = energy * 2, OmniRange = 4000, OmniAttenuation = 1.2f, ShadowEnabled = false };
            model.AddChild(light);
            return light;
        }
    }

    /// <summary>
    /// A hull hot from the air it fell through (a prop's <c>heat=</c>), drawn over its own colours: only towards its bow,
    /// from white-hot at the very base through orange to a dull red where it ends, <c>reach</c> metres up the hull; its
    /// plates cool unevenly, and it flickers a little. <c>heat</c> 1 in flight, less as it cools.
    /// </summary>
    internal static readonly Lazy<Shader> HeatShader = new(() => new Shader
    {
        Code = """
            shader_type spatial;
            render_mode unshaded, blend_add, cull_back, depth_draw_never, shadows_disabled, fog_disabled;

            uniform vec3 bow = vec3(0.0);
            uniform vec3 axis = vec3(0.0, 1.0, 0.0);
            uniform float reach = 10.0;
            uniform float heat = 1.0;
            varying vec3 from_bow;

            float hash(vec3 p) {
                p = fract(p * vec3(0.1031, 0.1030, 0.0973));
                p += dot(p, p.yxz + 33.33);
                return fract((p.x + p.y) * p.z);
            }

            float noise(vec3 p) {
                vec3 i = floor(p);
                vec3 f = fract(p);
                f = f * f * (3.0 - 2.0 * f);
                return mix(mix(mix(hash(i), hash(i + vec3(1.0, 0.0, 0.0)), f.x), mix(hash(i + vec3(0.0, 1.0, 0.0)), hash(i + vec3(1.0, 1.0, 0.0)), f.x), f.y),
                    mix(mix(hash(i + vec3(0.0, 0.0, 1.0)), hash(i + vec3(1.0, 0.0, 1.0)), f.x), mix(hash(i + vec3(0.0, 1.0, 1.0)), hash(i + vec3(1.0, 1.0, 1.0)), f.x), f.y), f.z);
            }

            void vertex() {
                from_bow = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz - bow;
            }

            void fragment() {
                float up = dot(from_bow, normalize(axis)) / max(reach, 0.01);
                float low = clamp(1.0 - up, 0.0, 1.0);
                // Plates and seams hold the heat unevenly.
                float mottle = 0.7 + 0.6 * noise(from_bow * 0.55) * (0.6 + 0.4 * noise(from_bow * 2.3));
                float t = clamp(low * low * mottle * heat, 0.0, 1.0);
                float flicker = 0.93 + 0.07 * sin(TIME * 9.0 + from_bow.x * 1.9 + from_bow.z * 1.3);
                vec3 glow = mix(vec3(0.7, 0.06, 0.01), vec3(1.0, 0.36, 0.06), smoothstep(0.12, 0.5, t));
                glow = mix(glow, vec3(1.0, 0.84, 0.55), smoothstep(0.6, 1.0, t));
                ALBEDO = glow * smoothstep(0.015, 0.2, t) * (0.25 + 2.9 * t * t) * flicker;
            }
            """,
    });

    /// <summary>
    /// Re-entry: the hull's skin glowing orange-white, brightest at its edges as seen and on the side that meets the air
    /// (its nose, the model's -x or +x as the prop is flown), flickering; drawn over the hull, pushed out a little.
    /// </summary>
    private static readonly Lazy<ShaderMaterial> GlowMaterial = new(() => new ShaderMaterial
    {
        Shader = new Shader
        {
            Code = """
                shader_type spatial;
                render_mode unshaded, blend_add, cull_back, depth_draw_never, shadows_disabled, fog_disabled;

                instance uniform float energy = 2.0;
                instance uniform float nose = -1.0;
                varying vec3 local;

                void vertex() {
                    local = VERTEX;
                    VERTEX += NORMAL * 1.5;
                }

                void fragment() {
                    float edge = 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0);
                    vec3 world_normal = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
                    vec3 ahead = normalize((MODEL_MATRIX * vec4(nose, 0.0, 0.0, 0.0)).xyz);
                    float front = clamp(dot(world_normal, ahead), 0.0, 1.0);
                    float flicker = 0.7 + 0.3 * sin(local.x * 0.05 + TIME * 11.0) * sin(local.y * 0.09 - TIME * 7.0);
                    vec3 hot = mix(vec3(1.0, 0.42, 0.12), vec3(1.0, 0.9, 0.7), front);
                    ALBEDO = hot * (pow(edge, 3.0) * 0.8 + pow(front, 4.0) * 0.9 + 0.02) * energy * flicker;
                }
                """,
        },
    });

    /// <summary>
    /// The bow shock (<see cref="SceneProp.Bowshock"/>): the hull's own meshes pushed out along their normals, far before the
    /// way it flies and close along its flanks, white-hot at the front turning orange towards the flanks, brightest where seen
    /// edge-on, fine bands of glowing air running back over it and thinning to nothing towards the back; flickering.
    /// </summary>
    private static readonly Lazy<ShaderMaterial> ShockMaterial = new(() => new ShaderMaterial
    {
        Shader = new Shader
        {
            Code = """
                shader_type spatial;
                render_mode unshaded, blend_add, cull_back, depth_draw_never, shadows_disabled, fog_disabled;

                instance uniform float energy = 0.0;
                // The way it flies (world), and how far the skin stands off the hull on its flanks (metres).
                instance uniform vec3 ahead = vec3(0.0, -1.0, 0.0);
                instance uniform float inflate = 1.0;
                varying float front;
                varying float along;
                varying vec3 world;

                void vertex() {
                    vec3 turned = (MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz;
                    float stretch = max(length(turned), 1e-4);
                    vec3 way = normalize(ahead);
                    front = dot(turned / stretch, way);
                    // Far before the front (the shock stands off where the air is met), close along the flanks.
                    float off = inflate * (0.4 + 2.6 * pow(max(front, 0.0), 1.5));
                    VERTEX += NORMAL * off / stretch;
                    world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
                    along = dot(world - MODEL_MATRIX[3].xyz, way) / max(inflate, 0.01);
                }

                void fragment() {
                    float edge = 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0);
                    float lead = max(front, 0.0);
                    // Along the flanks it thins to nothing towards the back of the hull.
                    float body = smoothstep(-0.6, 0.15, front);
                    float flicker = 0.78 + 0.22 * sin(TIME * 23.0 + world.x * 0.3) * sin(TIME * 17.0 - world.y * 0.27);
                    // Fine bands of glowing air running back over it.
                    float streaks = 0.5 + 0.5 * sin(along * 1.7 + TIME * 34.0 + sin(world.z * 0.21 + world.x * 0.17) * 3.0);
                    vec3 hot = mix(vec3(1.0, 0.36, 0.08), vec3(1.0, 0.92, 0.8), pow(lead, 3.0));
                    float glow = pow(edge, 2.2) * 0.75 * mix(streaks, 1.0, pow(lead, 4.0)) + pow(lead, 3.0) * 0.55;
                    ALBEDO = hot * glow * body * energy * flicker;
                }
                """,
        },
    });

    /// <summary>
    /// A trail of glowing motes (a prop's <c>trail=</c> with <c>motes=1</c>; user 2026-12-07: the trail as many particles
    /// that dissolve more and more, where the band read as one straight stroke). They are shed along the head's way,
    /// evenly between one frame and the next, as wide as the hull; each drifts outward and slows, cools from white
    /// through orange to a dull red, swells a little and goes out: half of them within about half a second, two in five
    /// after two, a quarter after five and one in ten after ten, those slower to cool and fade (user 2026-12-08: longer,
    /// fewer and fewer towards its end but not all gone), so the trail is dense and bright at the head, thins and widens within the first hundred metres (all a
    /// long lens shows of it) and runs on far behind in ever fewer single sparks. They are kept here, those alight
    /// only, and drawn as one MultiMesh (their ways are a formula of their age, nothing is simulated), at most
    /// <see cref="Most"/> of them. Once the head is down no more are shed and those in the air go out three times as fast.
    /// </summary>
    private sealed class MoteTrail
    {
        // Some 9000 are alight at once as the head flies; room for twice that.
        private const int Most = 20000;
        private const float PerSecond = 3600, Drag = 1.6f;

        private struct Mote
        {
            public Vector3 At, Way;
            public float Born, Life, Size, Bright;
        }

        public MultiMeshInstance3D Node { get; }

        private readonly Mote[] _motes = new Mote[Most];
        private readonly float[] _buffer = new float[Most * 16];
        private readonly MultiMesh _mesh;
        private readonly Random _random = new(11);
        private readonly float _scale;
        private int _held;
        private Vector3? _was;
        private float _wasTime, _owed;

        public MoteTrail(float width)
        {
            _scale = width / 14f;
            _mesh = new MultiMesh
            {
                TransformFormat = MultiMesh.TransformFormatEnum.Transform3D, UseColors = true, Mesh = MoteQuad.Value,
                InstanceCount = Most, VisibleInstanceCount = 0,
            };
            // Its motes are the world's: the trail is not moved with the model.
            Node = new MultiMeshInstance3D
            {
                Multimesh = _mesh, TopLevel = true, CastShadow = GeometryInstance3D.ShadowCastingSetting.Off, Name = "Motes",
            };
        }

        public void Update(Vector3 at, float time, bool down)
        {
            if (_was is not { } was)
            {
                (_was, _wasTime) = (at, time);
                return;
            }
            var dt = time - _wasTime;
            if (dt <= 0)
                return;
            var way = (at - was) / dt;
            if (!down && way.LengthSquared() > 1)
                Shed(was, at, _wasTime, time, way);
            else if (down)
                // Down: what is in the air goes out three times as fast (it stood on over the hull as a pillar of light).
                for (var i = 0; i < _held; i++)
                    _motes[i].Born -= dt * 2;
            (_was, _wasTime) = (at, time);
            Draw(time);
        }

        // New motes between where the head was and where it is, each at its own moment of the frame.
        private void Shed(Vector3 from, Vector3 to, float since, float now, Vector3 way)
        {
            var along = way.Normalized();
            var side = along.Cross(Mathf.Abs(along.Y) < 0.9f ? Vector3.Up : Vector3.Right).Normalized();
            var up = along.Cross(side);
            _owed += PerSecond * (now - since);
            var count = (int)_owed;
            _owed -= count;
            for (var i = 0; i < count; i++)
            {
                var share = (i + (float)_random.NextDouble()) / count;
                var angle = (float)_random.NextDouble() * Mathf.Tau;
                var out_ = side * Mathf.Cos(angle) + up * Mathf.Sin(angle);
                var far = Mathf.Sqrt((float)_random.NextDouble());
                var small = (float)_random.NextDouble();
                var long_ = (float)_random.NextDouble();
                if (_held == Most)
                    break;
                var mote = new Mote
                {
                    At = from.Lerp(to, share) + out_ * (far * 5 * _scale),
                    // A little of the head's way, which the air takes from them, and outward, the outer ones faster.
                    Way = way * (0.02f + 0.05f * (float)_random.NextDouble())
                        + out_ * ((4 + 20 * (float)_random.NextDouble()) * (0.4f + far) * _scale)
                        + new Vector3((float)_random.NextDouble() - 0.5f, (float)_random.NextDouble() - 0.5f, (float)_random.NextDouble() - 0.5f) * (6 * _scale),
                    Born = Mathf.Lerp(since, now, share),
                    Life = 0.15f + 16f * long_ * long_ * long_ * long_,
                    Size = (0.1f + 0.5f * small * small * small) * _scale,   // user 2026-12-08: "kleinere partikel"
                    Bright = 0.45f + 0.55f * (float)_random.NextDouble(),
                };
                _motes[_held] = mote;
                _held++;
            }
        }

        // Every mote still alight, where its age has taken it, into the MultiMesh's buffer.
        private void Draw(float time)
        {
            var shown = 0;
            var (low, high) = (new Vector3(float.MaxValue, float.MaxValue, float.MaxValue), new Vector3(float.MinValue, float.MinValue, float.MinValue));
            for (var i = 0; i < _held; i++)
            {
                ref var mote = ref _motes[i];
                var age = time - mote.Born;
                // One gone out leaves its place to the last.
                while (age >= mote.Life && i < _held)
                {
                    _motes[i] = _motes[--_held];
                    age = time - mote.Born;
                }
                if (i >= _held)
                    break;
                if (age < 0)
                    continue;
                var h = age / mote.Life;
                // The long-lived, which make the far trail, cool more slowly and glimmer on until near their end.
                var lasting = Mathf.Clamp((mote.Life - 0.5f) / 4, 0, 1);
                var cooled = h * Mathf.Lerp(1, 0.55f, lasting);
                var at = mote.At + mote.Way * ((1 - Mathf.Exp(-Drag * age)) / Drag);
                var size = mote.Size * (0.8f + 0.8f * h);
                // White-hot for a moment, orange, a dull red, out.
                var colour = cooled < 0.07f
                    ? new Vector3(3.2f, 2.5f, 1.6f).Lerp(new Vector3(2.3f, 0.95f, 0.26f), cooled / 0.07f)
                    : new Vector3(2.3f, 0.95f, 0.26f).Lerp(new Vector3(0.8f, 0.14f, 0.03f), Mathf.Min((cooled - 0.07f) / 0.55f, 1));
                colour *= mote.Bright * Mathf.Pow(1 - h, Mathf.Lerp(1.4f, 0.45f, lasting));
                var o = shown++ * 16;
                (_buffer[o], _buffer[o + 1], _buffer[o + 2], _buffer[o + 3]) = (size, 0, 0, at.X);
                (_buffer[o + 4], _buffer[o + 5], _buffer[o + 6], _buffer[o + 7]) = (0, size, 0, at.Y);
                (_buffer[o + 8], _buffer[o + 9], _buffer[o + 10], _buffer[o + 11]) = (0, 0, size, at.Z);
                (_buffer[o + 12], _buffer[o + 13], _buffer[o + 14], _buffer[o + 15]) = (colour.X, colour.Y, colour.Z, 1);
                low = low.Min(at);
                high = high.Max(at);
            }
            _mesh.VisibleInstanceCount = shown;
            Node.Visible = shown > 0;
            if (shown == 0)
                return;
            _mesh.Buffer = _buffer;
            Node.CustomAabb = new Aabb(low, high - low).Grow(8 * _scale);
        }
    }

    // The quad a mote of a trail is drawn with: a round dot turned to the camera, its light added. Far off, where it
    // would be less than two pixels across and flicker or vanish, it is drawn two pixels across and as much dimmer, so
    // the trail seen from kilometres away is a fine line of the same light.
    private static readonly Lazy<QuadMesh> MoteQuad = new(() => new QuadMesh
    {
        Size = Vector2.One,
        Material = new ShaderMaterial
        {
            Shader = new Shader
            {
                Code = """
                    shader_type spatial;
                    render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
                    varying float dim;

                    void vertex() {
                        float size = max(length(MODEL_MATRIX[1].xyz), 0.0001);
                        vec3 origin = MODEL_MATRIX[3].xyz;
                        float far = distance(origin, CAMERA_POSITION_WORLD);
                        float pixel = 2.0 * far / (abs(PROJECTION_MATRIX[1][1]) * VIEWPORT_SIZE.y);
                        float drawn = max(size, 2.0 * pixel);
                        dim = (size * size) / (drawn * drawn) * smoothstep(4.0, 10.0, far);
                        vec3 world = origin + (INV_VIEW_MATRIX[0].xyz * VERTEX.x + INV_VIEW_MATRIX[1].xyz * VERTEX.y) * drawn;
                        POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(world, 1.0);
                    }

                    void fragment() {
                        float d = length(UV * 2.0 - 1.0);
                        ALBEDO = COLOR.rgb * smoothstep(1.0, 0.55, d) * dim;
                    }
                    """,
            },
        },
    });

    /// <summary>
    /// A trail through the air, built of the points where its head has been (<see cref="FxShaders.RibbonMesh"/>): white-hot
    /// at the head, cooling through orange to grey smoke and widening as it goes, broken into soft billows with ragged edges,
    /// fading at its end.
    /// </summary>
    internal static readonly Lazy<ShaderMaterial> TrailMaterial = new(() => WithNoise(new ShaderMaterial
    {
        Shader = new Shader
        {
            Code = """
                shader_type spatial;
                render_mode unshaded, blend_mix, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;

                instance uniform float width = 100.0;
                uniform sampler2D noise : repeat_enable, filter_linear_mipmap;

                void vertex() {
                    // NORMAL carries the line's direction there, UV.y which side of it the vertex lies.
                    vec3 world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
                    vec3 along = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
                    vec3 side = cross(along, normalize(CAMERA_POSITION_WORLD - world));
                    side = length(side) > 0.001 ? normalize(side) : vec3(0.0, 1.0, 0.0);
                    world += side * (UV.y * 2.0 - 1.0) * width * (0.3 + 1.1 * UV.x) * 0.5;
                    POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(world, 1.0);
                }

                void fragment() {
                    float a = abs(UV.y * 2.0 - 1.0);
                    float along = UV.x;
                    // Two layers of drifting noise break it into billows, ragged at its edges, not a hard band.
                    float n1 = texture(noise, vec2(along * 5.0 - TIME * 0.12, UV.y * 0.9 + along * 1.7)).r;
                    float n2 = texture(noise, vec2(along * 14.0 - TIME * 0.35, UV.y * 1.9 - along * 3.0)).r;
                    float puff = n1 * 0.65 + n2 * 0.35;
                    float edge = clamp(a + (puff - 0.5) * 0.7, 0.0, 1.0);
                    float soft = pow(1.0 - smoothstep(0.0, 1.0, edge), 1.6);
                    // It grows out of the hull, not from a hard point, and thins away behind.
                    float head = smoothstep(0.0, 0.02, along);
                    vec3 fire = mix(vec3(2.6, 2.0, 1.3), vec3(1.6, 0.6, 0.18), smoothstep(0.0, 0.05, along));
                    vec3 smoke = vec3(0.17, 0.16, 0.15) * (0.75 + 0.5 * n2);
                    ALBEDO = mix(fire, smoke, smoothstep(0.03, 0.2, along));
                    float body = soft * smoothstep(0.2, 0.7, puff + (1.0 - a) * 0.35);
                    ALPHA = clamp(body * pow(1.0 - along, 1.7) * head * 0.7, 0.0, 1.0);
                }
                """,
        },
    }));

    // The trail's billows: soft seamless noise, made once in code.
    private static ShaderMaterial WithNoise(ShaderMaterial material)
    {
        material.SetShaderParameter("noise", new NoiseTexture2D
        {
            Width = 256,
            Height = 256,
            Seamless = true,
            GenerateMipmaps = true,
            Noise = new FastNoiseLite { NoiseType = FastNoiseLite.NoiseTypeEnum.SimplexSmooth, Frequency = 0.012f, FractalOctaves = 4 },
        });
        return material;
    }
}
