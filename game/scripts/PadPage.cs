using Godot;

namespace Machines.Game;

/// <summary>
/// The gamepad's page, opened from the options: how fast the right stick looks and whether up and down are turned round, and what
/// every button does in each kind of match (<see cref="PadMap"/>). A click on a button's name waits for the new one, pressed alone or
/// with the left shoulder held; the action that had it takes the old one. Esc keeps the old.
/// </summary>
public partial class PadPage(Action back, PadMap.Set set = PadMap.Set.Run) : MenuPage(back)
{
    private const string Hint = "Click a button to change it.";

    private readonly Action _back = back;
    private readonly Dictionary<KeyMap.Act, ChipButton> _buttons = [];
    private Label _status = null!;
    private bool _waiting;

    private static string SetName(PadMap.Set set) => set switch
    {
        PadMap.Set.Run => "Wired",
        PadMap.Set.Battle => "Battle and arena",
        PadMap.Set.Story => "Story",
        _ => "First person",
    };

    protected override void Build()
    {
        var page = Column(Gap);
        AddChild(page);
        page.AddChild(Heading("Controller"));
        var stage = Stage;

        var sets = Enum.GetValues<PadMap.Set>().Where(each => each != PadMap.Set.Story || StoryGate.Open).ToArray();
        var which = new ChipChoice(sets.Select(SetName), Array.IndexOf(sets, set));
        which.ItemSelected += i => stage.Show(new PadPage(_back, sets[i]));
        which.CustomMinimumSize = new Vector2(360, 64);
        var speed = new HSlider { MinValue = GameOptions.PadSpeedLowest, MaxValue = GameOptions.PadSpeedHighest, Step = 0.05, Value = GameOptions.PadSpeed, CustomMinimumSize = new Vector2(320, 40), SizeFlagsVertical = SizeFlags.ShrinkCenter };
        speed.ValueChanged += value => GameOptions.PadSpeed = (float)value;
        var invert = new ChipChoice(["Off", "On"], GameOptions.PadInvert ? 1 : 0);
        invert.ItemSelected += i => GameOptions.PadInvert = i == 1;
        page.AddChild(Line(Gap, which, Setting("Look speed", speed, 0), Setting("Reverse up/down", invert, 0)));

        var chip = new ChipPanel { Padding = 26, SizeFlagsVertical = SizeFlags.ExpandFill };
        var grid = new GridContainer { Columns = 4 };
        grid.AddThemeConstantOverride("h_separation", 24);
        grid.AddThemeConstantOverride("v_separation", 8);
        foreach (var act in PadMap.Acts(set))
        {
            var name = MenuTheme.Label(KeyMap.Title(act), 22, MenuTheme.Text);
            name.SizeFlagsHorizontal = SizeFlags.ExpandFill;
            name.SizeFlagsVertical = SizeFlags.ShrinkCenter;
            var button = Button("", () => Wait(act), 52, 22);
            button.CustomMinimumSize = new Vector2(230, 52);
            _buttons[act] = button;
            grid.AddChild(name);
            grid.AddChild(button);
        }
        chip.AddChild(Column(18, grid, MenuTheme.Paragraph(Lang.T(set == PadMap.Set.Story
                ? "Left stick: move, pressed in: sprint. Right stick: look, pressed in: creep. Start: menus."
                : "Left stick: move. Right stick: look. Start: menus.")
            + " " + Lang.T("In the menus the left stick moves the cursor, the cross jumps from button to button, A clicks, B goes back and the right stick scrolls. {0} held gives a button a second use.",
                PadMap.ButtonName(PadMap.Layer)), 20, MenuTheme.Dim)));
        page.AddChild(chip);

        _status = MenuTheme.Label(Hint, 24, MenuTheme.Bright);
        page.AddChild(_status);
        var backButton = Button("Back", Back);
        var defaults = Button("Defaults", () =>
        {
            Stop();
            PadMap.Reset(set);
            Refresh();
            _status.Text = Lang.T("Every button is back on its first.");
        });
        backButton.CustomMinimumSize = defaults.CustomMinimumSize = new Vector2(400, 76);
        page.AddChild(Line(Gap, backButton, defaults));
        Refresh();
        SwitchOn();
        Focus(which);
    }

    private void Wait(KeyMap.Act act)
    {
        Refresh();
        _waiting = true;
        _buttons[act].Text = "?";
        _status.Text = Lang.T("Press the controller's button for {0}, Esc keeps {1}.", KeyMap.Title(act), PadMap.ChordOf(set, act)!.Value.ToString());
        Gamepad.Capture = chord => Take(act, chord);
    }

    private void Take(KeyMap.Act act, PadMap.Chord chord)
    {
        _waiting = false;
        if (PadMap.Refuses(set, chord))
            _status.Text = Lang.T("{0} keeps its own use; pick another key.", PadMap.ButtonName(chord.Button));
        else
        {
            var old = PadMap.ChordOf(set, act)!.Value;
            _status.Text = PadMap.Change(set, act, chord) is { } swapped
                ? Lang.T("{0} is now on {1}; {2} took {3}.", KeyMap.Title(act), chord.ToString(), KeyMap.Title(swapped), old.ToString())
                : Lang.T("{0} is now on {1}.", KeyMap.Title(act), chord.ToString());
        }
        Refresh();
    }

    private void Stop()
    {
        _waiting = false;
        Gamepad.Capture = null;
    }

    public override void _Input(InputEvent @event)
    {
        if (!_waiting || @event is not InputEventKey { Pressed: true, Keycode: Key.Escape })
            return;
        GetViewport().SetInputAsHandled();
        Stop();
        _status.Text = Lang.T(Hint);
        Refresh();
    }

    public override void _ExitTree()
    {
        if (_waiting)
            Stop();
    }

    private void Refresh()
    {
        foreach (var (act, button) in _buttons)
            button.Text = PadMap.ChordOf(set, act)!.Value.ToString();
    }
}
