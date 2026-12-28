using Godot;
using Machines.Sim.Survival;

namespace Machines.Game;

/// <summary>
/// The hero's paint, in the hangar's column of values (user 2026-12-23: "hauptsache bei wired und schlacht kann man die
/// farben ändern"): the four things a machine is painted with, each in its race's colour or one of the palette, seen at once
/// on the turntable. The race's own colours stay the lamps' over it. In a battle the main colour is the team's, so that friend
/// and foe stay apart, and is not offered. Only the HD look mixes its paint, so only there does the page show it.
/// </summary>
public partial class HangarPaint(HangarDesk desk, Action changed) : VBoxContainer
{
    private const int Across = 6;

    private static readonly string[] Palette =
    [
        "#741006", "#9c2f28", "#b8501c", "#e99422", "#c0982c", "#e3d25a",
        "#204511", "#4d7a2a", "#6f7a3a", "#1f6b5c", "#2c8a9a", "#7fc4d8",
        "#2f4271", "#1d3fa0", "#4a2f7a", "#7a3f8e", "#b04a7a", "#e0a0b4",
        "#4a2f1c", "#7a5a3a", "#b89a6c", "#1e1e20", "#5c5f64", "#e8e6e0",
    ];

    // The lights: bright, or they do not read as light.
    private static readonly string[] Lights =
    [
        "#ff2a1a", "#ff6a1a", "#ff9400", "#ffc16c", "#ffde2e", "#fff2b0",
        "#a8ff2e", "#3cff4a", "#6fa659", "#2effb0", "#2ee6ff", "#76c2ff",
        "#2a7bff", "#4a3cff", "#9a4aff", "#e04aff", "#ff4ab8", "#ffffff",
    ];

    private readonly List<(int Coat, PaintChip Chip)> _coats = [];
    private readonly List<PaintChip> _colours = [];
    private GridContainer _grid = null!;
    private ChipChoice _pattern = null!;
    private int _coat;

    public override void _Ready()
    {
        AddThemeConstantOverride("separation", 10);
        _coat = desk.TeamColour ? 1 : 0;
        foreach (var (coat, name) in new[] { (0, "Main colour"), (1, "Second colour"), (2, "Metal colour"), (3, "Lights") })
        {
            if (coat == 0 && desk.TeamColour)
                continue;
            var chip = new PaintChip { Text = Lang.T(name), CustomMinimumSize = new Vector2(0, 40), SizeFlagsHorizontal = SizeFlags.ExpandFill };
            chip.Pressed += () =>
            {
                _coat = coat;
                ShowPalette();
                ShowChosen();
            };
            _coats.Add((coat, chip));
            AddChild(chip);
        }
        if (desk.TeamColour)
        {
            var team = MenuTheme.Label(Lang.T("The main colour is your team's."), 16, MenuTheme.Dim, HorizontalAlignment.Left);
            team.AutowrapMode = TextServer.AutowrapMode.WordSmart;
            AddChild(team);
        }
        // Its tones come out of the main colour, so a pattern goes with the team's too.
        _pattern = new ChipChoice(HeroPaint.Patterns, desk.Paint?.Camo ?? 0) { CustomMinimumSize = new Vector2(0, 40), SizeFlagsHorizontal = SizeFlags.ExpandFill };
        _pattern.ItemSelected += i =>
        {
            desk.Paint = HeroPaint.Kept((desk.Paint ?? new HeroPaint()) with { Camo = i });
            changed();
        };
        AddChild(_pattern);
        _grid = new GridContainer { Columns = Across };
        _grid.AddThemeConstantOverride("h_separation", 6);
        _grid.AddThemeConstantOverride("v_separation", 6);
        AddChild(_grid);
        AddChild(MenuPage.Button("Race's colour", () => Choose(null), 44, 18));
        ShowPalette();
        ShowChosen();
    }

    /// <summary>The colours as they are now, after a race's lamp too.</summary>
    public void ShowChosen()
    {
        _pattern.Selected = desk.Paint?.Camo ?? 0;
        foreach (var (coat, chip) in _coats)
        {
            chip.Colour = Of(desk.Paint, coat) is { } own ? Color.FromHtml(own) : RaceColour(coat);
            chip.On = coat == _coat;
            chip.QueueRedraw();
        }
        foreach (var chip in _colours)
        {
            chip.On = Of(desk.Paint, _coat) == "#" + chip.Colour.ToHtml(false);
            chip.QueueRedraw();
        }
    }

    private Color RaceColour(int coat)
    {
        var scheme = LackShader.Presets[desk.Look];
        if (coat == 3)
            return scheme.Energy ?? UnitIcons.Amber;
        var c = (coat == 0 ? scheme.Main : coat == 1 ? scheme.Second : scheme.Metal).Base;
        return new Color(c.X, c.Y, c.Z);
    }

    private void ShowPalette()
    {
        foreach (var chip in _colours)
            chip.QueueFree();
        _colours.Clear();
        foreach (var html in _coat == 3 ? Lights : Palette)
        {
            var chip = new PaintChip { Colour = Color.FromHtml(html), CustomMinimumSize = new Vector2(40, 34), SizeFlagsHorizontal = SizeFlags.ExpandFill };
            chip.Pressed += () => Choose(html);
            _colours.Add(chip);
            _grid.AddChild(chip);
        }
    }

    private void Choose(string? html)
    {
        var paint = desk.Paint ?? new HeroPaint();
        desk.Paint = HeroPaint.Kept(_coat switch
        {
            0 => paint with { Main = html },
            1 => paint with { Second = html },
            2 => paint with { Metal = html },
            _ => paint with { Energy = html },
        });
        ShowChosen();
        changed();
    }

    private static string? Of(HeroPaint? paint, int coat) => coat switch
    {
        0 => paint?.Main,
        1 => paint?.Second,
        2 => paint?.Metal,
        _ => paint?.Energy,
    };
}

/// <summary>A colour to click: a field of it alone, or with a name before it.</summary>
public partial class PaintChip : Control
{
    private bool _over;

    public Color Colour { get; set; }

    public string? Text { get; init; }

    public bool On { get; set; }

    public event Action? Pressed;

    public override void _Ready()
    {
        MouseDefaultCursorShape = CursorShape.PointingHand;
        MouseEntered += () => Point(true);
        MouseExited += () => Point(false);
    }

    private void Point(bool over)
    {
        _over = over;
        QueueRedraw();
    }

    public override void _GuiInput(InputEvent @event)
    {
        if (@event is not InputEventMouseButton { ButtonIndex: MouseButton.Left, Pressed: true })
            return;
        MenuSounds.Gui("listclik.wav");
        Pressed?.Invoke();
        AcceptEvent();
    }

    public override void _Draw()
    {
        var edge = On ? MenuTheme.Bright : _over ? MenuTheme.Dim.Lightened(0.3f) : MenuTheme.Edge;
        var field = new Rect2(Vector2.Zero, Size).Grow(-1);
        if (Text is { } text)
        {
            DrawRect(field, new Color(MenuTheme.Well, On ? 0.95f : 0.5f));
            DrawRect(field, edge, false, On ? 2 : 1);
            var font = GetThemeFont("font", "Label");
            DrawString(font, new Vector2(12, Size.Y / 2 + 7), text, HorizontalAlignment.Left, Size.X - 90, 19, On ? MenuTheme.Bright : Colors.White);
            field = new Rect2(Size.X - 66, 8, 56, Size.Y - 16);
            edge = MenuTheme.Edge;
        }
        DrawRect(field, Colour);
        DrawRect(field, edge, false, On && Text is null ? 3 : 1);
    }
}
