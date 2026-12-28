using Godot;
using Machines.Import.Model;

namespace Machines.Game;

/// <summary>
/// A hall with every machine to walk through with a free camera, without a map to load (user 2026-12-04: "want to go
/// through a complete scene with each model and control a camera through it"): run res://scenes/Showroom.tscn
/// (tools/showroom.ps1). Each machine of <see cref="Studio.LineupExports"/> has a row, its looks side by side: original,
/// overhauled and HD (columns), built as the game builds them (<see cref="ClassicAssets.RigFor"/>, <see cref="RigView"/>),
/// in red, idling as they do in the game. The rows come in a few at a time, so the hall opens at once.
///
/// Right mouse button held: look round. WASD: fly, Space/E up, Q/Ctrl down, Shift faster, the wheel sets the speed.
/// N / P (or PageDown / PageUp): the next or the previous machine; 1, 2, 3: close up to its original, overhauled or HD
/// look; T: turn them all slowly round; F: the eyes' close up (the faceplate) of the look in front; Esc: quit.
/// L: the paint shop: the HD look's race, colours and wear (Showroom.Paint).
/// G: the part editor for a built HD model (Showroom.Editor: move the eye box or the weapons and save them).
/// M: the next motion for all machines (user 2026-12-19: "alle Animationen in einer Testszene"): rest, driving forwards
/// and backwards on the spot, turning left and right, building (a constructor's arms) and firing with the upper body
/// swinging; B: the machine in front plays its next named plan once (the original's own animations), its name shown.
/// MACHINES_SHOWROOM_BUILDINGS=1 makes it the building hall: every building, each kind at each level, instead of the machines.
/// MACHINES_SHOWROOM=&lt;text&gt; keeps only the machines whose name or id contains it (e.g. GRUNT).
/// For checks: MACHINES_SCREENSHOT=&lt;png&gt; saves a picture once all are in and quits, with
/// MACHINES_SHOWROOM_AT=&lt;row&gt;[,1|2|3|f1|f2|f3[,&lt;degrees&gt;]] the view (a row from 1, then a look's close up or its eyes',
/// then the machines turned by so many degrees). MACHINES_SHOWROOM_EDIT=&lt;part&gt;,&lt;ahead&gt;,&lt;up&gt;,&lt;left&gt;[,save] moves a part of
/// that row's HD look in metres first (and writes it, see Showroom.Editor).
/// </summary>
public partial class Showroom : Node3D
{
    private static readonly (string Name, ModelLook Look)[] Looks =
        [("Original", ModelLook.Original), ("Overhauled", ModelLook.Overhauled), ("HD", ModelLook.Hd)];

    // The looks' columns apart: 10 m for the machines, 32 m in the building hall.
    private static float Column = 10;
    private const float RowGap = 9;

    private sealed class Row
    {
        public required string Label { get; init; }
        public required string Id { get; init; }
        public readonly Rig?[] Rigs = new Rig?[Looks.Length];
        public float Z;
        public float Size;
        public readonly RigView?[] Views = new RigView?[Looks.Length];
        public readonly Node3D?[] Faces = new Node3D?[Looks.Length];
        // The race its HD look is shown in, and how many of its meshes the paint shop painted (Showroom.Paint).
        public Race Race = Race.Red;
        public int Painted;
    }

    private readonly List<(Studio.Export Export, string Label)> _pending = [];
    private readonly List<Row> _rows = [];
    private ClassicAssets[] _assets = [];
    private Camera3D _camera = null!;
    private Label _hud = null!;
    private float _yaw, _pitch = -0.25f, _speed = 12;
    private int _current = -1;
    private float _nextZ;
    private bool _turning = System.Environment.GetEnvironmentVariable("MACHINES_SHOWROOM_SPIN") is { Length: > 0 };
    private float _turn;

    // The motion all machines play (M) and the named plan the machine in front played last (B).
    private static readonly string[] Motions = ["rest", "driving", "backwards", "turning left", "turning right", "building", "firing"];
    private int _motion;
    private float _motionTime, _nextRound;
    private int _plan = -1;
    private string _planShown = "";

    public override void _Ready()
    {
        // The HD look is offered outside the editor only with this (GraphicsSettings.HdModels).
        System.Environment.SetEnvironmentVariable("MACHINES_HD_MODELS", "1");
        _assets = Looks.Select(l => new ClassicAssets(Paths.Root, l.Look)).ToArray();
        var only = System.Environment.GetEnvironmentVariable("MACHINES_SHOWROOM");
        var buildings = System.Environment.GetEnvironmentVariable("MACHINES_SHOWROOM_BUILDINGS") == "1";
        if (buildings)
            Column = 32;
        _pending.AddRange(Studio.LineupExports(buildings).Where(e => only is not { Length: > 0 }
            || e.Label.Contains(only, StringComparison.OrdinalIgnoreCase) || e.Export.Id.Contains(only, StringComparison.OrdinalIgnoreCase)));
        // For checks: MACHINES_SHOWROOM_MOTION=<n> starts with that motion (0 rest … 6 firing).
        if (int.TryParse(System.Environment.GetEnvironmentVariable("MACHINES_SHOWROOM_MOTION"), out var motion))
            _motion = Math.Clamp(motion, 0, Motions.Length - 1);
        BuildHall(this);
        _camera = new Camera3D { Fov = 60, Near = 0.05f, Far = 2000, Current = true };
        AddChild(_camera);
        _camera.Position = new Vector3(Column, 6, 22);
        ApplyLook();
        var layer = new CanvasLayer();
        AddChild(layer);
        _hud = new Label { Position = new Vector2(16, 12) };
        _hud.AddThemeFontSizeOverride("font_size", 18);
        _hud.AddThemeColorOverride("font_color", Colors.White);
        _hud.AddThemeColorOverride("font_outline_color", Colors.Black);
        _hud.AddThemeConstantOverride("outline_size", 6);
        layer.AddChild(_hud);
    }

    /// <summary>A bright hall: a pale sky all round, a sun with shadows, a floor, the looks' names over their columns.</summary>
    internal static void BuildHall(Node into)
    {
        var sky = new Sky
        {
            SkyMaterial = new ProceduralSkyMaterial
            {
                SkyTopColor = new Color(0.55f, 0.65f, 0.8f),
                SkyHorizonColor = new Color(0.85f, 0.85f, 0.85f),
                GroundHorizonColor = new Color(0.6f, 0.6f, 0.6f),
                GroundBottomColor = new Color(0.3f, 0.3f, 0.3f),
            },
        };
        into.AddChild(new WorldEnvironment
        {
            Environment = new Godot.Environment
            {
                BackgroundMode = Godot.Environment.BGMode.Sky,
                Sky = sky,
                AmbientLightSource = Godot.Environment.AmbientSource.Sky,
                AmbientLightEnergy = 0.8f,
                ReflectedLightSource = Godot.Environment.ReflectionSource.Sky,
                TonemapMode = Godot.Environment.ToneMapper.Agx,
                AdjustmentEnabled = true,
                AdjustmentSaturation = 1.1f,
                AdjustmentContrast = 1.1f,
                GlowEnabled = true,
                GlowIntensity = 0.6f,
                GlowHdrThreshold = 1.1f,
                SsaoEnabled = true,
                SsaoRadius = 1.2f,
                SsaoIntensity = 1.6f,
            },
        });
        var sun = new DirectionalLight3D
        {
            LightEnergy = 1.5f,
            ShadowEnabled = true,
            DirectionalShadowMaxDistance = 120,
            RotationDegrees = new Vector3(-50, 30, 0),
        };
        into.AddChild(sun);
        var floor = new MeshInstance3D
        {
            Mesh = new PlaneMesh { Size = new Vector2(20000, 20000) },
            MaterialOverride = new StandardMaterial3D { AlbedoColor = new Color(0.34f, 0.35f, 0.37f), Roughness = 0.9f },
            Position = new Vector3(0, -0.01f, 0),
        };
        into.AddChild(floor);
    }

    public override void _Process(double delta)
    {
        var dt = (float)delta;
        // A machine a frame, all its looks: the hall stays responsive while it fills.
        if (_pending.Count > 0)
        {
            AddRow(_pending[0].Export, _pending[0].Label);
            _pending.RemoveAt(0);
            if (_current < 0 && _rows.Count > 0)
                Jump(0);
        }
        if (_pending.Count == 0 && Shot is { } shot && _shotFrames++ is var frames && frames >= 0)
        {
            if (frames == 0)
                AimShot();
            else if (frames == ShotFrame)
            {
                GetViewport().GetTexture().GetImage().SavePng(shot);
                GetTree().Quit();
            }
        }
        if (_turning)
            _turn += dt * SpinRate;
        _motionTime += dt;
        var (speed, turnRate, aim) = Motions[_motion] switch
        {
            "driving" => (1f, 0f, 0f),
            "backwards" => (-1f, 0f, 0f),
            "turning left" => (0f, 1.2f, 0f),
            "turning right" => (0f, -1.2f, 0f),
            "firing" => (0f, 0f, FixedAim ?? 0.6f * Mathf.Sin(_motionTime * 0.8f)),
            _ => (0f, 0f, 0f),
        };
        var round = Motions[_motion] == "firing" && _motionTime >= _nextRound;
        if (round)
            _nextRound = _motionTime + 0.6f;
        foreach (var row in _rows)
            foreach (var view in row.Views.OfType<RigView>())
            {
                view.Constructing = Motions[_motion] == "building";
                if (round)
                    foreach (var side in new[] { "left", "right", "top" })
                        view.Fire(side, 0.08f, 0.05f, 0.2f, 0.6f, turn: false);
                view.Animate(dt, speed, turnRate, 1, aim);
                if (_turning)
                    view.Rotation = new Vector3(0, Facing + _turn, 0);
            }
        ShowEdits();
        Fly(dt);
        var at = _rows.Count == 0 ? "" : $"{_current + 1}/{_rows.Count + _pending.Count}: {_rows[Math.Clamp(_current, 0, _rows.Count - 1)].Label}";
        _hud.Text = $"{at}{(_pending.Count > 0 ? $"   (loading, {_pending.Count} to go)" : "")}\n"
            + "RMB look · WASD fly · Space/Q up/down · Shift fast · wheel speed " + _speed.ToString("0") + " m/s\n"
            + "N/P next/previous · 1/2/3 original/overhauled/HD · F eyes · T turn · L Lackierung · Esc quit\n"
            + $"M motion: {Motions[_motion]} · B next plan{(_planShown.Length > 0 ? ": " + _planShown : "")}"
            + EditorHud();
    }

    // For checks: MACHINES_SHOWROOM_AIM=<degrees> holds the upper body turned so far while firing, instead of swinging
    // (user 2026-12-20: is the Knights' turning upper body still clean in HD?).
    private static readonly float? FixedAim = float.TryParse(System.Environment.GetEnvironmentVariable("MACHINES_SHOWROOM_AIM"),
        System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out var aimDegrees)
        ? Mathf.DegToRad(aimDegrees) : null;

    // For checks: MACHINES_SHOWROOM_SPIN=<radians a second> turns the machines from the start, as T does (0.4), so their
    // flaps fly out; MACHINES_SHOWROOM_SHOT_FRAME=<n> takes the picture n frames in (20) once they have settled.
    private static readonly float SpinRate = float.TryParse(System.Environment.GetEnvironmentVariable("MACHINES_SHOWROOM_SPIN"),
        System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out var spin) ? spin : 0.4f;
    private static readonly int ShotFrame = int.TryParse(System.Environment.GetEnvironmentVariable("MACHINES_SHOWROOM_SHOT_FRAME"), out var frame)
        ? Math.Max(frame, 21) : 20;

    private static readonly string? Shot = System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT") is { Length: > 0 } s ? s : null;
    private int _shotFrames;

    private void AimShot()
    {
        var at = (System.Environment.GetEnvironmentVariable("MACHINES_SHOWROOM_AT") ?? "1").Split(',');
        Jump(int.Parse(at[0]) - 1);
        PaintForShot();
        if (at.Length > 1 && at[1].Length > 0)
            CloseUp(int.Parse(at[1].TrimStart('f', 'F')) - 1, at[1].StartsWith('f') || at[1].StartsWith('F'));
        // A third value turns the machines by so many degrees from their pose, to look at a side.
        if (at.Length > 2 && float.TryParse(at[2], System.Globalization.CultureInfo.InvariantCulture, out var degrees))
            foreach (var view in _rows.SelectMany(r => r.Views).OfType<RigView>())
                view.Rotation = new Vector3(0, Facing + Mathf.DegToRad(degrees), 0);
        EditForShot();
    }

    /// <summary>The machines face the aisle's start (+z), turned a little to show their left side.</summary>
    private const float Facing = -Mathf.Pi / 2 + 0.45f;

    private void AddRow(Studio.Export export, string label)
    {
        var row = new Row { Label = label, Id = export.Id };
        var size = 2f;
        for (var k = 0; k < Looks.Length; k++)
        {
            if (_assets[k].RigFor(export.Id, Race.Red) is not { } rig)
                continue;
            var view = RigView.Create(rig);
            AddChild(view);
            view.Rotation = new Vector3(0, Facing, 0);
            row.Views[k] = view;
            row.Rigs[k] = rig;
            var box = Bounds(view);
            size = Mathf.Max(size, Mathf.Max(box.Size.X, box.Size.Z));
            if (rig.Faceplate >= 0 && view.FindChild($"Part{rig.Faceplate}", true, false) is Node3D face)
                row.Faces[k] = face;
        }
        row.Size = size;
        // Far enough from the next row that the camera of Jump stands between them, the row ahead out of its picture.
        row.Z = _nextZ - size / 2;
        _nextZ -= size + Mathf.Max(RowGap, ViewDistance(size) + 4);
        for (var k = 0; k < Looks.Length; k++)
            if (row.Views[k] is { } view)
            {
                // Each stands on the floor at its column, its middle over the spot.
                var box = Bounds(view);
                view.Position += new Vector3(k * Column - box.GetCenter().X, -box.Position.Y, row.Z - box.GetCenter().Z);
                // The look's name over it.
                AddChild(new Label3D
                {
                    Text = Looks[k].Name, FontSize = 40, PixelSize = 0.01f, OutlineSize = 10,
                    Position = new Vector3(k * Column, box.Size.Y + 0.5f, row.Z), Billboard = BaseMaterial3D.BillboardModeEnum.Enabled,
                });
            }
        AddChild(new Label3D
        {
            Text = label, FontSize = 96, PixelSize = 0.01f, Position = new Vector3(Column, 0.05f, row.Z + size / 2 + 1.5f),
            RotationDegrees = new Vector3(-90, 0, 0), OutlineSize = 16,
        });
        _rows.Add(row);
    }

    /// <summary>Where a machine's meshes lie in the world.</summary>
    internal static Aabb Bounds(Node3D view)
    {
        Aabb? box = null;
        foreach (var mesh in view.FindChildren("*", "MeshInstance3D", true, false).OfType<MeshInstance3D>())
        {
            if (!mesh.IsVisibleInTree() || mesh.Mesh is null)
                continue;
            var b = mesh.GlobalTransform * mesh.Mesh.GetAabb();
            box = box is { } a ? a.Merge(b) : b;
        }
        return box ?? new Aabb(view.GlobalPosition, Vector3.One);
    }

    private static float ViewDistance(float size) => (2 * Column + size) * 0.6f + size * 0.5f;

    private void Jump(int index)
    {
        if (_rows.Count == 0)
            return;
        _current = Math.Clamp(index, 0, _rows.Count - 1);
        var row = _rows[_current];
        // All three looks across the picture, from a little above.
        var target = new Vector3(Column, row.Size * 0.3f, row.Z);
        var distance = ViewDistance(row.Size);
        Look(target + new Vector3(0, distance * 0.3f, distance), target);
    }

    /// <summary>The camera in front of one look of the current machine: all of it, or its eye box.</summary>
    private void CloseUp(int look, bool face)
    {
        if (_rows.Count == 0 || _rows[Math.Clamp(_current, 0, _rows.Count - 1)] is not { } row || row.Views[look] is not { } view)
            return;
        var eyes = face ? row.Faces[look] : null;
        var box = Bounds(eyes ?? view);
        var target = box.GetCenter();
        var distance = eyes is not null ? Mathf.Max(box.Size.Length() * 2.2f, 1.6f) : Mathf.Max(box.Size.Length() * 1.1f, 3);
        // From ahead of the machine (its +x), a little to its left and above.
        var ahead = (view.GlobalBasis * new Vector3(1, 0, 0.35f)).Normalized();
        Look(target + ahead * distance + Vector3.Up * distance * 0.3f, target);
    }

    private void Look(Vector3 from, Vector3 at)
    {
        _camera.Position = from;
        var d = (at - from).Normalized();
        _yaw = Mathf.Atan2(-d.X, -d.Z);
        _pitch = Mathf.Asin(d.Y);
        ApplyLook();
    }

    private void ApplyLook() => _camera.Rotation = new Vector3(_pitch, _yaw, 0);

    private void Fly(float dt)
    {
        var move = Vector3.Zero;
        if (Input.IsKeyPressed(Key.W)) move += Vector3.Forward;
        if (Input.IsKeyPressed(Key.S)) move += Vector3.Back;
        if (Input.IsKeyPressed(Key.A)) move += Vector3.Left;
        if (Input.IsKeyPressed(Key.D)) move += Vector3.Right;
        var up = (Input.IsKeyPressed(Key.Space) || Input.IsKeyPressed(Key.E) ? 1 : 0) - (Input.IsKeyPressed(Key.Q) || (!_editing && Input.IsKeyPressed(Key.Ctrl)) ? 1 : 0);
        var speed = _speed * (Input.IsKeyPressed(Key.Shift) ? 4 : 1);
        var flat = new Basis(Vector3.Up, _yaw) * new Basis(Vector3.Right, _pitch);
        _camera.Position += (flat * move.Normalized() + Vector3.Up * up) * speed * dt;
    }

    public override void _UnhandledInput(InputEvent e)
    {
        switch (e)
        {
            case InputEventMouseButton { ButtonIndex: MouseButton.Right } b:
                Input.MouseMode = b.Pressed ? Input.MouseModeEnum.Captured : Input.MouseModeEnum.Visible;
                break;
            case InputEventMouseButton { ButtonIndex: MouseButton.WheelUp, Pressed: true }:
                _speed = Mathf.Min(_speed * 1.25f, 400);
                break;
            case InputEventMouseButton { ButtonIndex: MouseButton.WheelDown, Pressed: true }:
                _speed = Mathf.Max(_speed / 1.25f, 0.5f);
                break;
            case InputEventMouseMotion m when Input.MouseMode == Input.MouseModeEnum.Captured:
                _yaw -= m.Relative.X * 0.003f;
                _pitch = Mathf.Clamp(_pitch - m.Relative.Y * 0.003f, -1.5f, 1.5f);
                ApplyLook();
                break;
            case InputEventKey { Pressed: true } edit when EditKey(edit):
                break;
            case InputEventKey { Pressed: true, Echo: false } k:
                switch (k.Keycode)
                {
                    case Key.G: ToggleEditor(); break;
                    case Key.L: TogglePaint(); break;
                    case Key.M:
                        _motion = (_motion + 1) % Motions.Length;
                        _motionTime = _nextRound = 0;
                        break;
                    case Key.B: NextPlan(); break;
                    case Key.N or Key.Pagedown: Jump(_current + 1); PaintMoved(); break;
                    case Key.P or Key.Pageup: Jump(_current - 1); PaintMoved(); break;
                    case Key.Key1: CloseUp(0, false); break;
                    case Key.Key2: CloseUp(1, false); break;
                    case Key.Key3: CloseUp(2, false); break;
                    case Key.F: CloseUp(NearestLook(), true); break;
                    case Key.T:
                        _turning = !_turning;
                        if (!_turning)
                            foreach (var view in _rows.SelectMany(r => r.Views).OfType<RigView>())
                                view.Rotation = new Vector3(0, Facing, 0);
                        _turn = 0;
                        break;
                    case Key.Escape: GetTree().Quit(); break;
                }
                break;
        }
    }

    /// <summary>
    /// The machine in front plays its next named plan once in all its looks: the names of all its looks' rigs in turn,
    /// each look playing it where it has it.
    /// </summary>
    private void NextPlan()
    {
        if (_rows.Count == 0)
            return;
        var row = _rows[Math.Clamp(_current, 0, _rows.Count - 1)];
        var names = row.Views.OfType<RigView>().SelectMany(v => v.Rig.Animations.Keys).Distinct().Order().ToList();
        if (names.Count == 0)
        {
            _planShown = "(none)";
            return;
        }
        _plan = (_plan + 1) % names.Count;
        var played = row.Views.OfType<RigView>().Count(v => v.Play(names[_plan]));
        _planShown = $"{names[_plan]} ({_plan + 1}/{names.Count}, {played} of the looks)";
    }

    /// <summary>The look whose column the camera is nearest.</summary>
    private int NearestLook() => Math.Clamp((int)Mathf.Round(_camera.Position.X / Column), 0, Looks.Length - 1);
}
