using Godot;

namespace Machines.Game;

/// <summary>
/// The update of the game (<see cref="Updates"/>): what is new, how much it downloads, and Update. It downloads with a
/// bar, which goes on when the player leaves the page; where they stay, the game restarts by itself once all is there,
/// else the main menu offers it. MACHINES_MENU_SCREENSHOT=&lt;png&gt;,update (or update-loading) shows it with a made-up version.
/// </summary>
public partial class UpdatePage(Action back) : MenuPage(back)
{
    private Label _status = null!;
    private ChipButton _go = null!, _leave = null!;
    private Control _bar = null!;
    private Updates.State? _shown;
    private bool _pressed;
    private double _restart = 3;

    protected override void Build()
    {
        var page = Column(Gap);
        AddChild(page);
        page.AddChild(Heading("Update"));
        if (Updates.Offer is not { } offer)
        {
            page.AddChild(Button("Back", Back));
            return;
        }
        var title = MenuTheme.Label(Lang.T("Version {0} is here. You have {1}.", offer.Release.Version, offer.Installed.Version), 30, MenuTheme.Bright);
        title.AutoTranslateMode = AutoTranslateModeEnum.Disabled;
        page.AddChild(title);

        var words = new ChipPanel { Padding = 26, SizeFlagsHorizontal = SizeFlags.ExpandFill, SizeFlagsVertical = SizeFlags.ExpandFill };
        var scroll = new ScrollContainer { HorizontalScrollMode = ScrollContainer.ScrollMode.Disabled };
        var lines = Column(12);
        lines.SizeFlagsHorizontal = SizeFlags.ExpandFill;
        foreach (var line in offer.Release.Notes.Split('\n', StringSplitOptions.RemoveEmptyEntries))
        {
            var text = MenuTheme.Paragraph(line, line.StartsWith("- ") ? 23 : 27, line.StartsWith("- ") ? MenuTheme.Text : MenuTheme.Bright);
            text.AutoTranslateMode = AutoTranslateModeEnum.Disabled;
            lines.AddChild(text);
        }
        scroll.AddChild(lines);
        words.AddChild(scroll);
        page.AddChild(words);

        _status = MenuTheme.Paragraph("", 24, MenuTheme.Bright);
        _status.AutoTranslateMode = AutoTranslateModeEnum.Disabled;
        page.AddChild(_status);
        _bar = new LedBar(1100) { Source = () => Share, Caption = Caption, Leds = 40, CaptionColour = MenuTheme.Text, Visible = false };
        page.AddChild(_bar);

        _go = Button("Update", Go, 84, 30);
        _leave = Button("Later", Back, 84, 30);
        _go.CustomMinimumSize = _leave.CustomMinimumSize = new Vector2(420, 84);
        page.AddChild(Line(Gap, _go, _leave));
        SwitchOn();
        Focus(_go);
        Follow();
    }

    private static float Share => Updates.Progress is { Total: > 0 } progress ? (float)((double)progress.Done / progress.Total) : 0;

    private static string Caption() => Updates.Progress is { Total: > 0 } progress
        ? Lang.T("{0} of {1} MB{2}", $"{progress.Done / 1048576.0:N0}", $"{progress.Total / 1048576.0:N0}", progress.Speed > 0 ? $" · {progress.Speed / 1048576:F1} MB/s" : "")
        : Lang.T("Looking through the files that are there…");

    private void Go()
    {
        _pressed = true;
        if (Updates.Now == Updates.State.Ready)
            Restart();
        else
            Updates.Load();
    }

    private void Restart()
    {
        _pressed = false;
        if (Updates.Restart(GetTree()) is { } error)
            _status.Text = error;
        else
            _go.Disabled = _leave.Disabled = true;
    }

    public override void _Process(double delta)
    {
        base._Process(delta);
        if (Updates.Offer is null)
            return;
        Follow();
        if (Updates.Now == Updates.State.Ready && _pressed && (_restart -= delta) <= 0)
            Restart();
    }

    private void Follow()
    {
        if (_shown == Updates.Now)
            return;
        _shown = Updates.Now;
        _bar.Visible = _shown == Updates.State.Loading;
        _go.Disabled = _shown == Updates.State.Loading;
        _go.Text = _shown == Updates.State.Ready ? "Restart now" : "Update";
        _leave.Text = _shown == Updates.State.Loading ? "Back" : "Later";
        _status.Text = _shown switch
        {
            Updates.State.Loading => Lang.T("The update is downloading. You can go on playing meanwhile."),
            Updates.State.Ready => Lang.T("The update is ready. The game closes, exchanges its files and starts again; saved games and settings stay."),
            _ => Updates.Failure ?? Lang.T("About {0} to download. Your saved games, settings and assets stay.", DiscGatePage.Bytes(Math.Max(Updates.Offer!.Bytes, 1L << 20))),
        };
    }
}
