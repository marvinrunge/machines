using System.Globalization;
using Godot;

namespace Machines.Game;

/// <summary>
/// The gamepad, on a computer and on a phone, for the whole game (an autoload). While a machine is driven its buttons press the
/// keys of the actions they lie on (<see cref="PadMap"/>), so that whatever hears a key hears the pad; the sticks move and look
/// by degrees (<see cref="Move"/>, <see cref="Look"/>). Everywhere else the pad has a cursor of its own: the left stick moves
/// it, the cross jumps to the next button that way, A clicks, B is Esc, X the right button, the right stick turns the wheel. Over
/// the ground the right stick scrolls the map, the shoulders turn it and the triggers zoom. A hack's board reads the pad itself
/// (<see cref="HackHost"/>). The mouse or the keyboard, touched, lead again at once.
/// MACHINES_PAD_SCRIPT plays a pad for automated checks: steps of seconds and what the pad does then, parted by semicolons, e.g.
/// <c>5 lx=0.5;8 a+;8.1 a-;9 shot=C:/out.png;10 to=960,540;12 quit</c>.
/// </summary>
public partial class Gamepad : CanvasLayer
{
    /// <summary>What the pad works on.</summary>
    public enum Place
    {
        /// <summary>A screen with buttons: the cursor.</summary>
        Screen,

        /// <summary>A film or a cutscene: only going on.</summary>
        Film,

        /// <summary>A machine is driven, or its hero is down or looks on.</summary>
        Drive,

        /// <summary>The map from above.</summary>
        Ground,

        /// <summary>A hack's board, which reads the pad itself.</summary>
        Hack,
    }

    // Marks the events made here, so that they are not taken for the real mouse and keyboard: a mouse's by its device; a key's by a
    // note on it, as the engine's own actions (ui_cancel) hear only the devices they know.
    private const int Made = 7711;
    private const string MadeKey = "pad";

    private const float DeadZone = 0.16f, TriggerOn = 0.4f, TriggerOff = 0.25f, CursorSpeed = 1100, WheelEvery = 0.07f;

    /// <summary>The match running, which says what is driven; it names itself every frame.</summary>
    public static Game? Match { get; set; }

    /// <summary>Whether the pad was used last, rather than the mouse or the keyboard.</summary>
    public static bool InUse { get; private set; }

    /// <summary>Whether the pad last used is a PlayStation's.</summary>
    public static bool Sony { get; private set; }

    /// <summary>The next button goes here rather than to the game, once (<see cref="PadPage"/>).</summary>
    public static Action<PadMap.Chord>? Capture { get; set; }

    private static int _device;
    private static Vector2 _move, _look;

    /// <summary>The left stick while a machine is driven: x to the right, y ahead, each from -1 to 1.</summary>
    public static Vector2 Move => InUse && Here == Place.Drive ? _move : Vector2.Zero;

    /// <summary>The right stick while a machine is driven or the map shown: x to the right, y up.</summary>
    public static Vector2 Look => InUse && (Here == Place.Drive || Here == Place.Ground) ? _look : Vector2.Zero;

    /// <summary>The map from above, turned by the shoulders: 1 as Turn left, -1 as Turn right.</summary>
    public static float GroundTurn => InUse && Here == Place.Ground
        ? (Input.IsJoyButtonPressed(_device, JoyButton.LeftShoulder) ? 1 : 0) - (Input.IsJoyButtonPressed(_device, JoyButton.RightShoulder) ? 1 : 0) : 0;

    /// <summary>Where the pad is now.</summary>
    public static Place Here => Running?.PadPlace ?? Place.Screen;

    private static Game? Running => Match is { } match && IsInstanceValid(match) && match.IsInsideTree() ? match : null;

    /// <summary>The name of the button an action lies on, while the pad is the one used and the match has the action on it.</summary>
    public static string? NameOf(KeyMap.Act act) => InUse && Running is { } game && PadMap.ChordOf(game.PadSet, act) is { } chord ? chord.ToString() : null;

    // What each button held is pressing: the event that lets it go.
    private readonly Dictionary<int, (InputEvent Release, Place Place)> _held = [];
    private readonly HashSet<int> _down = [];
    private Vector2 _cursor = new(-1, -1);
    private bool _hid;
    private double _wheelWait, _rest;
    private Pointer _pointer = null!;

    public override void _Ready()
    {
        Layer = 128;
        ProcessMode = ProcessModeEnum.Always;
        ProcessPriority = -100;
        _pointer = new Pointer { Visible = false, MouseFilter = Control.MouseFilterEnum.Ignore };
        AddChild(_pointer);
        // A phone's Back is Esc: it goes back a page or opens the menus rather than end the game.
        GetTree().QuitOnGoBack = false;
        ReadScript();
    }

    public override void _Notification(int what)
    {
        if (what != NotificationWMGoBackRequest)
            return;
        Send(Event(Key.Escape, true));
        Send(Event(Key.Escape, false));
    }

    // ---- what the pad says ------------------------------------------------------------------------------

    public override void _Input(InputEvent @event)
    {
        switch (@event)
        {
            case InputEventJoypadButton button:
                Used(button.Device);
                Button((int)button.ButtonIndex, button.Pressed);
                Swallow(button);
                break;
            case InputEventJoypadMotion motion:
                if (Mathf.Abs(motion.AxisValue) > 0.3f)
                    Used(motion.Device);
                if (motion.Axis is JoyAxis.TriggerLeft or JoyAxis.TriggerRight)
                {
                    var trigger = motion.Axis == JoyAxis.TriggerLeft ? PadMap.LeftTrigger : PadMap.RightTrigger;
                    if (motion.AxisValue > TriggerOn && !_down.Contains(trigger))
                        Button(trigger, true);
                    else if (motion.AxisValue < TriggerOff && _down.Contains(trigger))
                        Button(trigger, false);
                }
                // The engine would move the focus by it.
                GetViewport().SetInputAsHandled();
                break;
            case InputEventMouseMotion mouse:
                if (mouse.Device != Made && mouse.Relative.LengthSquared() > 4)
                    Unused();
                break;
            case InputEventMouseButton { Pressed: true } or InputEventKey { Pressed: true }:
                if (@event.Device != Made && !@event.HasMeta(MadeKey))
                    Unused();
                break;
            case InputEventScreenTouch { Pressed: true }:
                Unused();
                break;
        }
    }

    // A hack reads the pad itself, and a story the sticks' clicks (sprint and creep).
    private void Swallow(InputEventJoypadButton button)
    {
        if (Here == Place.Hack || Here == Place.Drive && Running is { PadSet: PadMap.Set.Story } && button.ButtonIndex is JoyButton.LeftStick or JoyButton.RightStick)
            return;
        GetViewport().SetInputAsHandled();
    }

    private static void Used(int device)
    {
        if (!InUse || _device != device)
        {
            var name = Input.GetJoyName(device).ToLowerInvariant();
            Sony = name.Contains("ps3") || name.Contains("ps4") || name.Contains("ps5") || name.Contains("dualshock") || name.Contains("dualsense") || name.Contains("playstation");
        }
        _device = device;
        InUse = true;
    }

    private void Unused()
    {
        if (!InUse)
            return;
        InUse = false;
        _move = _look = Vector2.Zero;
        LetGo();
        ShowMouse();
    }

    private void Button(int button, bool pressed)
    {
        if (!pressed)
        {
            _down.Remove(button);
            if (_held.Remove(button, out var held))
                Send(held.Release);
            return;
        }
        if (!_down.Add(button))
            return;
        if (Capture is { } capture)
        {
            // The layer's button waits for the one it goes with.
            if (button == PadMap.Layer)
                return;
            Capture = null;
            capture(new PadMap.Chord(button, _down.Contains(PadMap.Layer)));
            return;
        }
        switch (Here)
        {
            case Place.Drive: DriveButton(button); break;
            case Place.Film: FilmButton(button); break;
            case Place.Hack: break;
            default: CursorButton(button, Here); break;
        }
    }

    private void DriveButton(int button)
    {
        if (button == (int)JoyButton.Start)
        {
            Hold(button, Key.Escape);
            return;
        }
        if (Running is not { } game || button == PadMap.Layer)
            return;
        // A constructor's towers are gone through with the wheel; in a skirmish it moves the view behind the machine and back.
        if ((game.TowersShown || game.PadSet == PadMap.Set.Drive) && button is >= (int)JoyButton.DpadUp and <= (int)JoyButton.DpadRight)
        {
            Wheel(button is (int)JoyButton.DpadDown or (int)JoyButton.DpadRight ? MouseButton.WheelDown : MouseButton.WheelUp);
            return;
        }
        if (PadMap.ActOf(game.PadSet, button, _down.Contains(PadMap.Layer)) is { } act)
            Hold(button, KeyMap.Of(act));
    }

    private void FilmButton(int button)
    {
        if (button == (int)JoyButton.A)
            Hold(button, Key.Enter);
        else if (button is (int)JoyButton.B or (int)JoyButton.Start)
            Hold(button, Key.Escape);
    }

    private void CursorButton(int button, Place place)
    {
        var popup = place == Place.Screen ? OpenPopup() : null;
        switch (button)
        {
            case (int)JoyButton.A: Hold(button, popup is null ? KeyMap.Mouse(MouseButton.Left) : Key.Enter); break;
            case (int)JoyButton.X: Hold(button, KeyMap.Mouse(MouseButton.Right)); break;
            case (int)JoyButton.B or (int)JoyButton.Start: Hold(button, Key.Escape); break;
            case (int)JoyButton.Y: Hold(button, place == Place.Ground ? KeyMap.Of(KeyMap.Act.FirstPerson) : Key.Enter); break;
            case (int)JoyButton.Back when Running is { HangarOpen: true }: Hold(button, KeyMap.Of(KeyMap.Act.Hangar)); break;
            case (int)JoyButton.DpadUp: Step(Vector2.Up, popup); break;
            case (int)JoyButton.DpadDown: Step(Vector2.Down, popup); break;
            case (int)JoyButton.DpadLeft: Step(Vector2.Left, popup); break;
            case (int)JoyButton.DpadRight: Step(Vector2.Right, popup); break;
        }
    }

    // ---- what it sends -----------------------------------------------------------------------------------

    /// <summary>Presses a key or a mouse button of the map until the pad's button comes up.</summary>
    private void Hold(int button, Key key)
    {
        if (key == Key.None)
            return;
        Send(Event(key, true));
        _held[button] = (Event(key, false), Here);
    }

    private InputEvent Event(Key key, bool pressed) => KeyMap.IsMouse(key)
        ? Click(KeyMap.ButtonOf(key), pressed)
        : Marked(new InputEventKey { Keycode = key, PhysicalKeycode = key, Pressed = pressed });

    private static InputEventKey Marked(InputEventKey key)
    {
        key.SetMeta(MadeKey, true);
        return key;
    }

    private InputEventMouseButton Click(MouseButton button, bool pressed) =>
        new() { Device = Made, ButtonIndex = button, Pressed = pressed, Factor = 1, ButtonMask = pressed ? Mask(button) : 0, Position = OnWindow, GlobalPosition = OnWindow };

    private static MouseButtonMask Mask(MouseButton button) => button switch
    {
        MouseButton.Left => MouseButtonMask.Left,
        MouseButton.Right => MouseButtonMask.Right,
        MouseButton.Middle => MouseButtonMask.Middle,
        _ => 0,
    };

    private void Wheel(MouseButton way)
    {
        Send(Click(way, true));
        Send(Click(way, false));
    }

    private static void Send(InputEvent @event) => Input.ParseInputEvent(@event);

    // The cursor in the window's own pixels, as the system's events have it; driving, the middle, where a held mouse is.
    private Vector2 OnWindow => GetTree().Root.GetFinalTransform() * (Here == Place.Drive || _cursor.X < 0 ? Screen / 2 : _cursor);

    private Vector2 Screen => GetTree().Root.GetVisibleRect().Size;

    private void LetGo()
    {
        foreach (var (release, _) in _held.Values)
            Send(release);
        _held.Clear();
    }

    // ---- every frame ----------------------------------------------------------------------------------------

    public override void _Process(double delta)
    {
        PlayScript(delta);
        if (InUse && _script.Count == 0 && !_scripted && !Input.GetConnectedJoypads().Contains(_device))
            Unused();
        if (!InUse)
            return;
        var place = Here;
        _move = Stick(JoyAxis.LeftX, JoyAxis.LeftY, 1.2f);
        _look = Stick(JoyAxis.RightX, JoyAxis.RightY, 1.9f);
        // What was held for another place is let go: a trigger held as the hangar opens is no longer one.
        foreach (var (button, held) in _held.Where(each => each.Value.Place != place).ToList())
        {
            _held.Remove(button);
            Send(held.Release);
        }
        if (place is Place.Screen or Place.Ground)
        {
            FollowFocus(place);
            MoveCursor(_move, (float)delta);
            HideMouse();
        }
        else
            ShowMouse();
        if (place == Place.Screen)
            Scroll(_look.Y, delta);
        else if (place == Place.Ground)
            Scroll((_down.Contains(PadMap.RightTrigger) ? 1 : 0) - (_down.Contains(PadMap.LeftTrigger) ? 1 : 0), delta);
    }

    // A stick with its middle quiet, its edge at 1, and gentle near the middle. Up is positive.
    private static Vector2 Stick(JoyAxis x, JoyAxis y, float curve)
    {
        var raw = new Vector2(Input.GetJoyAxis(_device, x), -Input.GetJoyAxis(_device, y));
        var far = raw.Length();
        return far <= DeadZone ? Vector2.Zero : raw / far * Mathf.Pow(Mathf.Min(1, (far - DeadZone) / (0.95f - DeadZone)), curve);
    }

    private void Scroll(float way, double delta)
    {
        _wheelWait -= delta * Mathf.Abs(way);
        if (Mathf.Abs(way) < 0.1f || _wheelWait > 0)
            return;
        _wheelWait = WheelEvery;
        Wheel(way > 0 ? MouseButton.WheelUp : MouseButton.WheelDown);
    }

    // The button a page or a message begins with, which it puts the focus on as it comes up: the cursor goes there, and back
    // with the focus once a message is gone.
    private Control? _focus;

    private void FollowFocus(Place place)
    {
        var focus = place == Place.Screen ? GetTree().Root.GuiGetFocusOwner() : null;
        if (focus == _focus || _held.ContainsKey((int)JoyButton.A))
            return;
        _focus = focus;
        if (focus is null || !focus.IsVisibleInTree() || !Pressable(focus))
            return;
        var shown = Shown(focus, new Rect2(Vector2.Zero, Screen));
        if (shown.HasArea() && !shown.HasPoint(_cursor))
            PutCursor(shown.GetCenter());
    }

    private void MoveCursor(Vector2 stick, float delta)
    {
        // Now and then where it stands as well: a page that came up under it lights the button there.
        _rest += delta;
        if (_cursor.X < 0)
            PutCursor(Screen / 2);
        else if (stick != Vector2.Zero)
            PutCursor(_cursor + new Vector2(stick.X, -stick.Y) * CursorSpeed * (Screen.Y / 1080) * delta);
        else if (_rest > 0.3)
            PutCursor(_cursor);
    }

    private void PutCursor(Vector2 at)
    {
        var before = _cursor;
        _rest = 0;
        _cursor = at.Clamp(Vector2.Zero, Screen - Vector2.One);
        _pointer.Position = _cursor;
        Send(new InputEventMouseMotion
        {
            Device = Made, Position = OnWindow, GlobalPosition = OnWindow, ButtonMask = _held.ContainsKey((int)JoyButton.A) ? MouseButtonMask.Left : 0,
            Relative = GetTree().Root.GetFinalTransform().BasisXform(before.X < 0 ? Vector2.Zero : _cursor - before),
        });
    }

    // The system's cursor stands still somewhere: it hides while the pad's own is shown, and comes back with the mouse. Whoever
    // hides the cursor for a reason of their own (a film) keeps both away.
    private void HideMouse()
    {
        if (Input.MouseMode == Input.MouseModeEnum.Visible)
        {
            Input.MouseMode = Input.MouseModeEnum.Hidden;
            _hid = true;
        }
        _pointer.Visible = _hid;
        _pointer.Scale = Vector2.One * (Screen.Y / 1080);
    }

    private void ShowMouse()
    {
        _pointer.Visible = false;
        if (_hid && Input.MouseMode == Input.MouseModeEnum.Hidden)
            Input.MouseMode = Input.MouseModeEnum.Visible;
        _hid = false;
    }

    // ---- the cross in the menus --------------------------------------------------------------------------------

    /// <summary>A list dropped open, which takes keys and no cursor (on a computer it is a window of its own).</summary>
    private PopupMenu? OpenPopup() => GetTree().Root.FindChildren("*", nameof(PopupMenu), true, false).OfType<PopupMenu>().FirstOrDefault(popup => popup.Visible);

    private void Step(Vector2 way, PopupMenu? popup)
    {
        if (popup is not null)
        {
            var key = way == Vector2.Up ? Key.Up : way == Vector2.Down ? Key.Down : way == Vector2.Left ? Key.Left : Key.Right;
            Send(Event(key, true));
            Send(Event(key, false));
            return;
        }
        // On a slider left and right set it.
        if (way.Y == 0 && GetTree().Root.GuiGetHoveredControl() is HSlider { Editable: true } slider)
        {
            slider.Value += way.X * Math.Max(slider.Step, (slider.MaxValue - slider.MinValue) / 20);
            return;
        }
        if (Next(_cursor.X < 0 ? Screen / 2 : _cursor, way) is { } next)
            PutCursor(next);
        else if (way.X == 0)
            Wheel(way == Vector2.Up ? MouseButton.WheelUp : MouseButton.WheelDown);
    }

    /// <summary>The middle of the nearest button that way: near across counts more than near along.</summary>
    private Vector2? Next(Vector2 from, Vector2 way)
    {
        Vector2? best = null;
        var least = float.MaxValue;
        var root = GetTree().Root;
        var hovered = root.GuiGetHoveredControl();
        var screen = new Rect2(Vector2.Zero, Screen);
        var controls = root.FindChildren("*", nameof(Control), true, false).OfType<Control>().ToList();
        // A message keeps what lies behind it out of reach.
        var message = controls.LastOrDefault(control => control is MenuMessage && control.IsVisibleInTree());
        foreach (var control in controls)
        {
            if (message is not null && !message.IsAncestorOf(control))
                continue;
            if (control == hovered || !control.IsVisibleInTree() || !Pressable(control) || control.GetViewport() != root)
                continue;
            var place = Shown(control, screen);
            if (place.Size.X < 4 || place.Size.Y < 4)
                continue;
            var off = place.GetCenter() - from;
            var (along, aside) = (off.Dot(way), Mathf.Abs(way.X == 0 ? off.X : off.Y));
            if (along < 6)
                continue;
            // Across only what lies beyond the button's own width: a wide one straight above is straight above.
            var cost = along + Mathf.Max(0, aside - (way.X == 0 ? place.Size.X : place.Size.Y) / 2) * 3 + aside * 0.2f;
            if (cost < least)
                (least, best) = (cost, place.GetCenter());
        }
        return best;
    }

    private static bool Pressable(Control control) => control.MouseFilter != Control.MouseFilterEnum.Ignore && control switch
    {
        BaseButton button => !button.Disabled,
        Slider or LineEdit => true,
        _ => control.MouseDefaultCursorShape == Control.CursorShape.PointingHand,
    };

    // The part of a control on the screen, cut by what scrolls it.
    private static Rect2 Shown(Control control, Rect2 screen)
    {
        var place = (control.GetGlobalTransformWithCanvas() * new Rect2(Vector2.Zero, control.Size)).Intersection(screen);
        for (var parent = control.GetParent(); parent is Control outer; parent = parent.GetParent())
        {
            if (outer is ScrollContainer || outer.ClipContents)
                place = place.Intersection(outer.GetGlobalTransformWithCanvas() * new Rect2(Vector2.Zero, outer.Size));
        }
        return place;
    }

    /// <summary>The pad's cursor: a pointer in the menus' green.</summary>
    private partial class Pointer : Control
    {
        private static readonly Vector2[] Shape = [new(0, 0), new(0, 30), new(7.5f, 23.5f), new(12.5f, 34.5f), new(17.5f, 32), new(12.5f, 21.5f), new(22, 21)];

        public override void _Draw()
        {
            DrawColoredPolygon(Shape, MenuTheme.Glow);
            DrawPolyline([.. Shape, Shape[0]], new Color(0, 0, 0, 0.85f), 2.4f, true);
        }
    }

    // ---- a pad played by a script, for automated checks -----------------------------------------------------------

    private readonly Queue<(double At, string What)> _script = [];
    private bool _scripted;
    private double _time;

    private void ReadScript()
    {
        if (System.Environment.GetEnvironmentVariable("MACHINES_PAD_SCRIPT") is not { Length: > 0 } script)
            return;
        _scripted = true;
        foreach (var step in script.Split(';', StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries))
        {
            var parts = step.Split(' ', 2);
            _script.Enqueue((double.Parse(parts[0], CultureInfo.InvariantCulture), parts[1]));
        }
    }

    // The clock stands still behind the loading screen, whose length nobody knows.
    private void PlayScript(double delta)
    {
        if (!_scripted || Running is { Hidden: true })
            return;
        _time += delta;
        while (_script.TryPeek(out var step) && step.At <= _time)
        {
            _script.Dequeue();
            if (step.What == "quit")
                GetTree().Quit();
            else if (step.What.StartsWith("shot="))
                GetViewport().GetTexture().GetImage().SavePng(step.What[5..]);
            else if (step.What.StartsWith("to="))
                PutCursor(new Vector2(float.Parse(step.What[3..].Split(',')[0], CultureInfo.InvariantCulture), float.Parse(step.What.Split(',')[1], CultureInfo.InvariantCulture)));
            else if (step.What.Contains('='))
                Send(new InputEventJoypadMotion { Axis = Axis(step.What[..step.What.IndexOf('=')]), AxisValue = float.Parse(step.What[(step.What.IndexOf('=') + 1)..], CultureInfo.InvariantCulture) });
            else
                Send(new InputEventJoypadButton { ButtonIndex = Enum.Parse<JoyButton>(step.What[..^1], true), Pressed = step.What.EndsWith('+') });
            GD.Print($"pad: {_time:0.0} {step.What}: at {Here}, cursor {_cursor}, on {GetTree().Root.GuiGetHoveredControl()?.GetType().Name} {Running?.PadState}");
        }
    }

    private static JoyAxis Axis(string name) => name switch
    {
        "lx" => JoyAxis.LeftX,
        "ly" => JoyAxis.LeftY,
        "rx" => JoyAxis.RightX,
        "ry" => JoyAxis.RightY,
        "lt" => JoyAxis.TriggerLeft,
        _ => JoyAxis.TriggerRight,
    };
}
