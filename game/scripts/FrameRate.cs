using Godot;

namespace Machines.Game;

/// <summary>
/// How often the picture is drawn: as often as the screen shows it (vertical sync), or as often as the computer can; and
/// the counter in the corner that tells how often that is. Both are chosen in the graphics options and kept.
/// </summary>
public static partial class FrameRate
{
    private const string File = "user://settings.cfg";

    private static bool? _unlimited, _shown;
    private static Counter? _counter;

    /// <summary>Draws without waiting for the screen.</summary>
    public static bool Unlimited
    {
        get => _unlimited ??= Kept("unlimited");
        set
        {
            _unlimited = value;
            Keep("unlimited", value);
            DisplayServer.WindowSetVsyncMode(value ? DisplayServer.VSyncMode.Disabled : DisplayServer.VSyncMode.Enabled);
        }
    }

    /// <summary>Shows the frames per second in the corner.</summary>
    public static bool Shown
    {
        get => _shown ??= Kept("counter");
        set
        {
            _shown = value;
            Keep("counter", value);
            Apply();
        }
    }

    /// <summary>
    /// Sets both as chosen, at the start. Waiting for the screen is how the game starts anyway, so that is left as it is
    /// (a run with --disable-vsync keeps it off).
    /// </summary>
    public static void Apply()
    {
        if (Unlimited && DisplayServer.WindowGetVsyncMode() != DisplayServer.VSyncMode.Disabled)
            DisplayServer.WindowSetVsyncMode(DisplayServer.VSyncMode.Disabled);
        if (Shown && _counter is null && Engine.GetMainLoop() is SceneTree tree)
            tree.Root.CallDeferred(Node.MethodName.AddChild, _counter = new Counter());
        if (_counter is not null)
            _counter.Visible = Shown;
    }

    private static bool Kept(string key) =>
        new ConfigFile() is var config && config.Load(File) == Error.Ok && (bool)config.GetValue("display", key, false);

    private static void Keep(string key, bool value)
    {
        var config = new ConfigFile();
        config.Load(File);
        config.SetValue("display", key, value);
        config.Save(File);
    }

    /// <summary>The number in the upper right corner, new twice a second; it stays through menus and matches.</summary>
    private sealed partial class Counter : CanvasLayer
    {
        private readonly Label _label = new();
        private double _time;
        private int _frames;

        public override void _Ready()
        {
            Layer = 120;
            ProcessMode = ProcessModeEnum.Always;
            _label.MouseFilter = Control.MouseFilterEnum.Ignore;
            _label.HorizontalAlignment = HorizontalAlignment.Right;
            _label.AddThemeFontOverride("font", MenuTheme.Font);
            _label.AddThemeFontSizeOverride("font_size", 18);
            _label.AddThemeConstantOverride("outline_size", 5);
            _label.AddThemeColorOverride("font_outline_color", Colors.Black);
            _label.SetAnchorsAndOffsetsPreset(Control.LayoutPreset.TopRight);
            (_label.OffsetLeft, _label.OffsetRight, _label.OffsetTop) = (-130, -10, 4);
            AddChild(_label);
        }

        public override void _Process(double delta)
        {
            _time += delta;
            _frames++;
            if (_time < 0.5)
                return;
            _label.Text = $"{_frames / _time:0} fps";
            (_time, _frames) = (0, 0);
        }
    }
}
