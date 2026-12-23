using Godot;
using Machines.Import.Model;

namespace Machines.Game;

/// <summary>
/// The scene the races' colours are set in (user 2026-12-23: "die Rassenfarben einmal voreinstellen", the original of any
/// machine in all colours and the HD model with it): run res://scenes/RaceColours.tscn (tools/race-colours.ps1). One
/// machine stands in all four races, its original on the step behind, its HD look before it. The panel picks the machine
/// and a race's main colour, second colour, metal and energy, and how much the coloured parts shine; the HD machines follow at once. Saved, the colours hold for
/// every machine <see cref="LackShader"/> paints, from the next start on (<see cref="LackShader.PickedFile"/>).
///
/// Drag with the left mouse button: turn the machines and tilt the view; the wheel: nearer and further; 1 to 4: that race
/// alone; 0: all four; Page up / down: another machine; Ctrl+S: save; Esc: quit.
/// For checks: MACHINES_SCREENSHOT=&lt;png&gt; saves a picture and quits; MACHINES_COLOURS=&lt;text of the machine's id&gt;[,&lt;race&gt;[,&lt;main&gt;,&lt;second&gt;,&lt;metal&gt;,&lt;energy&gt;]]
/// sets the scene up (html colours, - for the standard), MACHINES_COLOURS_ALONE=1 shows that race alone, MACHINES_COLOURS_GLOSS=&lt;0..1&gt; sets the shine, MACHINES_COLOURS_SAVE=1 saves too.
/// </summary>
public partial class RaceColours : Node3D
{
    private const float PanelWidth = 380, Fov = 35;
    private static readonly string[] RaceNames = ["Rot", "Blau", "Grün", "Gelb"], CoatNames = ["Hauptfarbe", "Sekundärfarbe", "Metall", "Energie"];

    private readonly List<(string Id, string Label)> _machines = [];
    private readonly Color?[,] _picked = new Color?[4, 4];
    private readonly Node3D?[] _hd = new Node3D?[4];
    private readonly List<(int Race, bool Hd, Node3D Turn, RigView View)> _stands = [];
    private MeshInstance3D? _block;
    private ClassicAssets _original = null!, _remade = null!;
    private Node3D _stage = null!;
    private Camera3D _camera = null!;
    private OptionButton _machineList = null!;
    private ColorPicker _picker = null!;
    private Label _note = null!, _ageLabel = null!, _glossLabel = null!, _help = null!;
    private CheckButton _aloneButton = null!;
    private readonly Button[] _raceButtons = new Button[4], _coatButtons = new Button[4];
    private readonly ColorRect[] _swatches = new ColorRect[4];
    private int _machine, _race, _coat, _frames;
    private bool _alone, _unsaved;
    private float _age = 1, _gloss, _turn = -Mathf.Pi / 2 + 0.45f, _tilt = 0.2f, _zoom = 1;
    // What the camera has to show: the columns apart, the step's height and depth, the machines' heights.
    private float _column = 1, _step = 1, _back = 1, _front = 1, _rear = 1;

    public override void _Ready()
    {
        System.Environment.SetEnvironmentVariable("MACHINES_HD_MODELS", "1");
        _original = new ClassicAssets(Paths.Root, ModelLook.Original);
        _remade = new ClassicAssets(Paths.Root, ModelLook.Hd);
        // Only what has the paint that can be set, and an original to hold it against.
        foreach (var buildings in new[] { false, true })
            foreach (var (export, label) in Studio.LineupExports(buildings))
                if (_original.ModelFile(export.Id, Race.Red) is { } old && File.Exists(old) && _remade.ModelFile(export.Id, Race.Red) is { } path && File.Exists(path)
                    && File.ReadAllText(path).Contains("\"lack\":", StringComparison.Ordinal))
                    _machines.Add((export.Id, label));
        foreach (var (race, own) in LackShader.ReadPicked())
            (_picked[(int)race, 0], _picked[(int)race, 1], _picked[(int)race, 2], _picked[(int)race, 3]) = (own.Main, own.Second, own.Metal, own.Energy);
        _gloss = float.TryParse(System.Environment.GetEnvironmentVariable("MACHINES_COLOURS_GLOSS"), System.Globalization.CultureInfo.InvariantCulture, out var shine) ? shine : LackShader.ReadGloss();
        Showroom.BuildHall(this);
        _stage = new Node3D();
        AddChild(_stage);
        _camera = new Camera3D { Fov = Fov, Near = 0.05f, Far = 2000, Current = true };
        AddChild(_camera);
        BuildPanel();

        var asked = (System.Environment.GetEnvironmentVariable("MACHINES_COLOURS") ?? "").Split(',');
        var first = _machines.FindIndex(m => m.Id.Contains(asked[0].Length > 0 ? asked[0] : "5_COMMANDER", StringComparison.OrdinalIgnoreCase));
        if (asked.Length > 1)
            _race = (int)Enum.Parse<Race>(asked[1], true);
        for (var i = 0; i < 4 && i + 2 < asked.Length; i++)
            _picked[_race, i] = asked[i + 2] is "-" or "" ? null : Color.FromHtml(asked[i + 2]);
        _alone = System.Environment.GetEnvironmentVariable("MACHINES_COLOURS_ALONE") == "1";
        _aloneButton.SetPressedNoSignal(_alone);
        if (_machines.Count == 0)
            _note.Text = "Kein HD-Modell mit einstellbarem Lack gefunden.";
        else
            ShowMachine(Math.Max(first, 0));
        if (System.Environment.GetEnvironmentVariable("MACHINES_COLOURS_SAVE") == "1")
            Save();
    }

    private void ShowMachine(int index)
    {
        if (_machines.Count == 0)
            return;
        _machine = (index + _machines.Count) % _machines.Count;
        _machineList.Select(_machine);
        foreach (var child in _stage.GetChildren())
            child.QueueFree();
        _stands.Clear();
        Array.Clear(_hd);
        var id = _machines[_machine].Id;
        var stands = new List<(int Race, bool Hd, Node3D Turn, Aabb Box)>();
        foreach (var hd in new[] { true, false })
            for (var race = 0; race < 4; race++)
            {
                if ((hd ? _remade : _original).RigFor(id, (Race)race) is not { } rig)
                    continue;
                var turn = new Node3D();
                _stage.AddChild(turn);
                var view = RigView.Create(rig);
                turn.AddChild(view);
                var box = Showroom.Bounds(view);
                // It turns round its own middle and stands on the ground.
                view.Position -= new Vector3(box.GetCenter().X, box.Position.Y, box.GetCenter().Z);
                stands.Add((race, hd, turn, box));
                _stands.Add((race, hd, turn, view));
                if (hd)
                    _hd[race] = turn;
            }
        if (stands.Count == 0)
            return;
        var wide = stands.Max(s => new Vector2(s.Box.Size.X, s.Box.Size.Z).Length());
        _front = stands.Where(s => s.Hd).Select(s => s.Box.Size.Y).DefaultIfEmpty(1).Max();
        _rear = stands.Where(s => !s.Hd).Select(s => s.Box.Size.Y).DefaultIfEmpty(0).Max();
        (_column, _back, _step) = (wide * 1.02f, wide * 1.05f, _front * 1.05f);
        _block = new MeshInstance3D
        {
            Mesh = new BoxMesh { Size = new Vector3(_column * 4.4f, _step, wide * 1.1f) },
            MaterialOverride = new StandardMaterial3D { AlbedoColor = new Color(0.36f, 0.37f, 0.39f), Roughness = 0.95f },
            Position = new Vector3(0, _step / 2, -_back),
        };
        _stage.AddChild(_block);
        Arrange();
        _zoom = 1;
        ApplyColours();
    }

    /// <summary>All four races, the originals on the step behind; or one race alone, its original left of its HD look.</summary>
    private void Arrange()
    {
        foreach (var (race, hd, turn, _) in _stands)
        {
            turn.Visible = !_alone || race == _race;
            turn.Position = _alone ? new Vector3(hd ? _column / 2 : -_column / 2, 0, 0)
                : new Vector3((race - 1.5f) * _column, hd ? 0 : _step, hd ? 0 : -_back);
        }
        if (_block is not null)
            _block.Visible = !_alone;
        _help.Text = (_alone ? "Links: Original · Rechts: HD" : "Hinten: Original · Vorn: HD")
            + "\nLinke Maustaste ziehen: drehen · Mausrad: näher · 1–4: eine Rasse · 0: alle · Strg+S: speichern";
    }

    private LackShader.Picked Picked(int race) => new(_picked[race, 0], _picked[race, 1], _picked[race, 2], _picked[race, 3]);

    private LackShader.Scheme Scheme(int race) => Picked(race).Over(LackShader.Defaults[(Race)race]);

    private Color Shown(int race, int coat)
    {
        var scheme = Scheme(race);
        if (coat == 3)
            return scheme.Energy ?? Showroom.Amber;
        var c = (coat switch { 0 => scheme.Main, 1 => scheme.Second, _ => scheme.Metal }).Base;
        return new Color(c.X, c.Y, c.Z);
    }

    private void ApplyColours()
    {
        for (var race = 0; race < 4; race++)
            if (_hd[race] is { } machine)
            {
                LackShader.Recolour(machine, Scheme(race), _gloss);
                LackShader.Paint(machine, null, null, null, _age);
            }
        ShowPanel();
    }

    private void BuildPanel()
    {
        var layer = new CanvasLayer();
        AddChild(layer);
        _help = new Label { Position = new Vector2(16, 12) };
        _help.AddThemeColorOverride("font_outline_color", Colors.Black);
        _help.AddThemeConstantOverride("outline_size", 6);
        layer.AddChild(_help);
        var panel = new PanelContainer { AnchorLeft = 1, AnchorRight = 1, AnchorBottom = 1, OffsetLeft = -PanelWidth };
        layer.AddChild(panel);
        var margin = new MarginContainer();
        foreach (var side in new[] { "margin_left", "margin_right", "margin_top", "margin_bottom" })
            margin.AddThemeConstantOverride(side, 12);
        panel.AddChild(margin);
        var scroll = new ScrollContainer { HorizontalScrollMode = ScrollContainer.ScrollMode.Disabled };
        margin.AddChild(scroll);
        var box = new VBoxContainer { SizeFlagsHorizontal = Control.SizeFlags.ExpandFill };
        box.AddThemeConstantOverride("separation", 8);
        scroll.AddChild(box);

        var machines = new HBoxContainer();
        box.AddChild(machines);
        machines.AddChild(Press("<", () => ShowMachine(_machine - 1), false));
        _machineList = new OptionButton { FocusMode = Control.FocusModeEnum.None, SizeFlagsHorizontal = Control.SizeFlags.ExpandFill, ClipText = true };
        foreach (var (_, label) in _machines)
            _machineList.AddItem(label);
        _machineList.ItemSelected += i => ShowMachine((int)i);
        machines.AddChild(_machineList);
        machines.AddChild(Press(">", () => ShowMachine(_machine + 1), false));

        var races = new HBoxContainer();
        box.AddChild(races);
        for (var i = 0; i < 4; i++)
        {
            var race = i;
            _raceButtons[i] = Press(RaceNames[i], () =>
            {
                _race = race;
                Arrange();
                ShowPanel();
            });
            _raceButtons[i].ToggleMode = true;
            races.AddChild(_raceButtons[i]);
        }
        _aloneButton = new CheckButton { Text = "Nur diese Rasse groß zeigen", FocusMode = Control.FocusModeEnum.None };
        _aloneButton.Toggled += on =>
        {
            _alone = on;
            Arrange();
        };
        box.AddChild(_aloneButton);

        for (var i = 0; i < 4; i++)
        {
            var coat = i;
            var line = new HBoxContainer();
            box.AddChild(line);
            _swatches[i] = new ColorRect { CustomMinimumSize = new Vector2(44, 30) };
            line.AddChild(_swatches[i]);
            _coatButtons[i] = Press(CoatNames[i], () =>
            {
                _coat = coat;
                ShowPanel();
            });
            _coatButtons[i].ToggleMode = true;
            line.AddChild(_coatButtons[i]);
            line.AddChild(Press("Standard", () =>
            {
                _coat = coat;
                Pick(null);
            }, false));
        }
        _picker = new ColorPicker { EditAlpha = false, PresetsVisible = false, ColorModesVisible = false, SamplerVisible = false };
        _picker.ColorChanged += colour => Pick(colour);
        box.AddChild(_picker);

        _glossLabel = new Label();
        box.AddChild(_glossLabel);
        var gloss = new HSlider { MinValue = 0, MaxValue = 1, Step = 0.01, Value = _gloss, FocusMode = Control.FocusModeEnum.None };
        gloss.ValueChanged += value =>
        {
            _gloss = (float)value;
            _unsaved = true;
            ApplyColours();
        };
        box.AddChild(gloss);

        _ageLabel = new Label();
        box.AddChild(_ageLabel);
        var age = new HSlider { MinValue = 0, MaxValue = 1, Step = 0.01, Value = _age, FocusMode = Control.FocusModeEnum.None };
        age.ValueChanged += value =>
        {
            _age = (float)value;
            ApplyColours();
        };
        box.AddChild(age);
        box.AddChild(Press("Farben und Glanz speichern", Save));
        _note = new Label { AutowrapMode = TextServer.AutowrapMode.WordSmart };
        box.AddChild(_note);

        static Button Press(string text, Action does, bool wide = true)
        {
            var button = new Button { Text = text, FocusMode = Control.FocusModeEnum.None, SizeFlagsHorizontal = wide ? Control.SizeFlags.ExpandFill : Control.SizeFlags.Fill };
            button.Pressed += does;
            return button;
        }
    }

    private void Pick(Color? colour)
    {
        _picked[_race, _coat] = colour;
        _unsaved = true;
        ApplyColours();
    }

    private void Save()
    {
        try
        {
            LackShader.WritePicked(Enumerable.Range(0, 4).ToDictionary(r => (Race)r, Picked), _gloss);
            _unsaved = false;
            _note.Text = "Gespeichert. Gilt ab dem nächsten Spielstart für alle HD-Maschinen mit einstellbarem Lack.";
        }
        catch (Exception e) when (e is IOException or UnauthorizedAccessException)
        {
            _note.Text = "Nicht gespeichert: " + e.Message;
        }
    }

    private void ShowPanel()
    {
        for (var i = 0; i < 4; i++)
        {
            _raceButtons[i].SetPressedNoSignal(i == _race);
            _coatButtons[i].SetPressedNoSignal(i == _coat);
            _swatches[i].Color = Shown(_race, i);
        }
        // Set back only where it differs, or the picker would lose its hue on greys while it is being dragged.
        if (!_picker.Color.IsEqualApprox(Shown(_race, _coat)))
            _picker.Color = Shown(_race, _coat);
        _glossLabel.Text = $"Glanz der Farbflächen {_gloss * 100:0} % (alle Rassen)";
        _ageLabel.Text = $"Abnutzung {_age * 100:0} % (nur zum Ansehen)";
        _note.Text = _unsaved ? "Noch nicht gespeichert." : "";
    }

    public override void _Process(double delta)
    {
        foreach (var (_, _, turn, view) in _stands)
        {
            turn.Rotation = new Vector3(0, _turn, 0);
            view.Animate((float)delta, 0, 0, 1, 0);
        }
        // The free part of the picture, left of the panel, holds four machines or one.
        var size = GetViewport().GetVisibleRect().Size;
        var half = Mathf.Tan(Mathf.DegToRad(Fov / 2));
        var (wide, high, deep) = _alone ? (_column * 2.1f, Mathf.Max(_front, _rear) * 1.15f, 0f) : (_column * 4.3f, _step + _rear * 1.15f, _back);
        var distance = (Mathf.Max(high * 1.1f / 2 / half, wide / 2 / (half * Mathf.Max(size.X - PanelWidth, 100) / size.Y)) + _column * 0.4f) / _zoom;
        var target = new Vector3(0, high * 0.46f, -deep / 2);
        _camera.Position = target + new Vector3(0, Mathf.Sin(_tilt), Mathf.Cos(_tilt)) * distance;
        _camera.LookAt(target);
        _camera.HOffset = PanelWidth / size.Y * distance * half;

        if (System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT") is { Length: > 0 } shot && ++_frames == 30)
        {
            GetViewport().GetTexture().GetImage().SavePng(shot);
            GD.Print($"race colours: {_machines.Count} machines, {_machines.ElementAtOrDefault(_machine).Id}");
            GetTree().Quit();
        }
    }

    public override void _UnhandledInput(InputEvent e)
    {
        switch (e)
        {
            case InputEventMouseMotion m when m.ButtonMask.HasFlag(MouseButtonMask.Left):
                _turn += m.Relative.X * 0.01f;
                _tilt = Mathf.Clamp(_tilt + m.Relative.Y * 0.005f, 0.02f, 1.3f);
                break;
            case InputEventMouseButton { ButtonIndex: MouseButton.WheelUp, Pressed: true }:
                _zoom = Mathf.Min(_zoom * 1.12f, 6);
                break;
            case InputEventMouseButton { ButtonIndex: MouseButton.WheelDown, Pressed: true }:
                _zoom = Mathf.Max(_zoom / 1.12f, 0.4f);
                break;
            case InputEventKey { Pressed: true, Echo: false } k:
                if (k.Keycode is >= Key.Key0 and <= Key.Key4)
                {
                    _alone = k.Keycode != Key.Key0;
                    _race = _alone ? (int)(k.Keycode - Key.Key1) : _race;
                    _aloneButton.SetPressedNoSignal(_alone);
                    Arrange();
                    ShowPanel();
                }
                else if (k.Keycode is Key.Pagedown or Key.Pageup)
                    ShowMachine(_machine + (k.Keycode == Key.Pagedown ? 1 : -1));
                else if (k is { Keycode: Key.S, CtrlPressed: true })
                    Save();
                else if (k.Keycode == Key.Escape)
                    GetTree().Quit();
                break;
        }
    }
}
