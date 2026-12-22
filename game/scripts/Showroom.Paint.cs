using System.Globalization;
using Godot;
using Machines.Import.Model;

namespace Machines.Game;

/// <summary>
/// The showroom's paint shop (user 2026-12-22: the colours and the wear of the HD machines adjustable): L opens it beside the
/// machine in front. The four races are presets, the main colour, the second colour and the metal may be picked freely, a slider
/// ages the machine from fresh out of the factory to long in use. It works on the HD look of machines painted by
/// <see cref="LackShader"/>; the others say so. Nothing is saved.
/// For checks: MACHINES_SHOWROOM_PAINT=&lt;race&gt;,&lt;main&gt;,&lt;second&gt;,&lt;metal&gt;,&lt;age&gt; (Red…Yellow, html colours or - for the race's,
/// 0 to 1) paints the row of the picture so.
/// </summary>
public partial class Showroom
{
    private PanelContainer? _paintPanel;
    private Label _paintNote = null!;
    private Label _ageLabel = null!;
    private HSlider _ageSlider = null!;
    private readonly Button[] _raceButtons = new Button[4];
    private readonly ColorPickerButton[] _coatButtons = new ColorPickerButton[3];
    private Race _paintRace = Race.Red;
    private readonly Color?[] _own = new Color?[3];
    private float _age = 1;

    private void TogglePaint()
    {
        if (_paintPanel is null)
            BuildPaint();
        else
            _paintPanel.Visible = !_paintPanel.Visible;
        if (_paintPanel!.Visible)
        {
            CloseUp(HdLook, false);
            ShowPaint();
        }
    }

    private void BuildPaint()
    {
        var layer = new CanvasLayer();
        AddChild(layer);
        _paintPanel = new PanelContainer { AnchorLeft = 1, AnchorRight = 1, OffsetLeft = -330, OffsetRight = -16, OffsetTop = 16 };
        layer.AddChild(_paintPanel);
        var margin = new MarginContainer();
        foreach (var side in new[] { "margin_left", "margin_right", "margin_top", "margin_bottom" })
            margin.AddThemeConstantOverride(side, 12);
        _paintPanel.AddChild(margin);
        var box = new VBoxContainer();
        box.AddThemeConstantOverride("separation", 10);
        margin.AddChild(box);
        box.AddChild(new Label { Text = "Lackierung (HD)" });

        var races = new HBoxContainer();
        box.AddChild(races);
        var names = new[] { "Rot", "Blau", "Grün", "Gelb" };
        for (var i = 0; i < 4; i++)
        {
            var race = (Race)i;
            _raceButtons[i] = new Button { Text = names[i], ToggleMode = true, FocusMode = Control.FocusModeEnum.None, SizeFlagsHorizontal = Control.SizeFlags.ExpandFill };
            // A race is a preset: it takes the freely picked colours back.
            _raceButtons[i].Pressed += () =>
            {
                Array.Clear(_own);
                _paintRace = race;
                ApplyPaint();
            };
            races.AddChild(_raceButtons[i]);
        }

        var coats = new[] { "Hauptfarbe", "Sekundärfarbe", "Metall" };
        for (var i = 0; i < 3; i++)
        {
            var at = i;
            var line = new HBoxContainer();
            box.AddChild(line);
            line.AddChild(new Label { Text = coats[i], CustomMinimumSize = new Vector2(130, 0) });
            _coatButtons[i] = new ColorPickerButton { FocusMode = Control.FocusModeEnum.None, EditAlpha = false, CustomMinimumSize = new Vector2(70, 32), SizeFlagsHorizontal = Control.SizeFlags.ExpandFill };
            _coatButtons[i].ColorChanged += colour =>
            {
                _own[at] = colour;
                ApplyPaint();
            };
            line.AddChild(_coatButtons[i]);
            var back = new Button { Text = "Rasse", FocusMode = Control.FocusModeEnum.None };
            back.Pressed += () =>
            {
                _own[at] = null;
                ApplyPaint();
            };
            line.AddChild(back);
        }

        _ageLabel = new Label();
        box.AddChild(_ageLabel);
        _ageSlider = new HSlider { MinValue = 0, MaxValue = 1, Step = 0.01, Value = _age, FocusMode = Control.FocusModeEnum.None };
        _ageSlider.ValueChanged += value =>
        {
            _age = (float)value;
            ApplyPaint();
        };
        box.AddChild(_ageSlider);
        _paintNote = new Label { AutowrapMode = TextServer.AutowrapMode.WordSmart };
        box.AddChild(_paintNote);
    }

    /// <summary>Puts the shop's choice on the HD look of the machine in front.</summary>
    private void ApplyPaint()
    {
        if (CurrentRow is not { } row || row.Views[HdLook] is not { } view)
            return;
        // Another race's machine is built anew: its material, and the parts still painted by hand, are that race's.
        if (row.Race != _paintRace && !_editing && _assets[HdLook].RigFor(row.Id, _paintRace) is { } rig)
        {
            var next = RigView.Create(rig);
            AddChild(next);
            next.Transform = view.Transform;
            view.QueueFree();
            (row.Views[HdLook], row.Rigs[HdLook], row.Race) = (next, rig, _paintRace);
            row.Faces[HdLook] = rig.Faceplate >= 0 ? next.FindChild($"Part{rig.Faceplate}", true, false) as Node3D : null;
            view = next;
        }
        row.Painted = LackShader.Paint(view, _own[0], _own[1], _own[2], _age);
        ShowPaint();
    }

    private void ShowPaint()
    {
        if (_paintPanel is null || CurrentRow is not { } row)
            return;
        var scheme = LackShader.Presets[_paintRace];
        for (var i = 0; i < 4; i++)
            _raceButtons[i].SetPressedNoSignal(i == (int)_paintRace);
        var coats = new[] { scheme.Main, scheme.Second, scheme.Metal };
        for (var i = 0; i < 3; i++)
            _coatButtons[i].Color = _own[i] ?? new Color(coats[i].Base.X, coats[i].Base.Y, coats[i].Base.Z);
        _ageSlider.SetValueNoSignal(_age);
        _ageLabel.Text = $"Abnutzung {_age * 100:0} %";
        _paintNote.Text = row.Views[HdLook] is null ? "Von dieser Maschine gibt es kein HD-Modell."
            : LackShader.Paints(row.Views[HdLook]!) ? "" : "Diese Maschine hat noch keinen einstellbaren Lack; nur die Rassen wirken.";
    }

    // Another machine in front: the shop shows and paints that one.
    private void PaintMoved()
    {
        if (_paintPanel is { Visible: true })
            ApplyPaint();
    }

    private void PaintForShot()
    {
        if (System.Environment.GetEnvironmentVariable("MACHINES_SHOWROOM_PAINT") is not { Length: > 0 } wanted)
            return;
        var words = wanted.Split(',');
        _paintRace = Enum.Parse<Race>(words[0], true);
        for (var i = 0; i < 3 && i + 1 < words.Length; i++)
            _own[i] = words[i + 1] is "-" or "" ? null : Color.FromHtml(words[i + 1]);
        if (words.Length > 4)
            _age = float.Parse(words[4], CultureInfo.InvariantCulture);
        ApplyPaint();
        GD.Print($"showroom paint: {wanted}, {CurrentRow?.Painted ?? 0} meshes");
        if (System.Environment.GetEnvironmentVariable("MACHINES_SHOWROOM_PAINT_OPEN") == "1")
            TogglePaint();
    }
}
