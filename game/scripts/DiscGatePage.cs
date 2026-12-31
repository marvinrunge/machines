using Godot;

namespace Machines.Game;

/// <summary>
/// The page a packaged game opens on until the Machines CD is there and its assets are current (<see cref="DiscGate"/>,
/// <see cref="AssetDownload"/>): what to do, in the player's language, Try again and Quit. It looks for CD 1 every two
/// seconds, so putting it in or mounting its disc image goes on by itself; then it asks the server whether the assets
/// changed and, at the first start or after an update, downloads them with a bar (MB done of all, speed, files left)
/// and opens them with the CD; then <paramref name="passed"/> starts the menus. Without internet a complete set plays
/// as it is; where a download fails half way, the page says why (no internet, the server, a full disk) with Try again,
/// and Play without update where the assets there are still complete.
/// MACHINES_MENU_SCREENSHOT=&lt;png&gt;,cd saves it; MACHINES_MENU_SCREENSHOT=&lt;png&gt;,cd-download shows it with a made-up
/// download under way, MACHINES_MENU_SCREENSHOT=&lt;png&gt;,cd-look with the question which look to download.
/// </summary>
public partial class DiscGatePage(Action passed, bool sample = false, bool asking = false) : MenuPage(null)
{
    private Label _status = null!;
    private ChipButton _again = null!, _without = null!, _update = null!;
    private Control _bar = null!;
    private bool _busy, _stopped;
    private float _share;
    private string _caption = "";

    /// <summary>Opens the update of the game itself, offered here too: assets newer than the game need it (<see cref="Updates"/>).</summary>
    public Action? Update { get; init; }

    public override void _Process(double delta)
    {
        base._Process(delta);
        // Not while the assets are coming: they would be downloaded by two pages at once.
        _update.Visible = Update is not null && Updates.Offer is not null && !(_busy && _again.Disabled);
    }

    protected override void Build()
    {
        var page = Column(Gap);
        AddChild(page);
        var language = new ChipChoice(Lang.Names, Array.IndexOf(Lang.Codes, Lang.Code)) { CustomMinimumSize = new Vector2(300, 64) };
        language.ItemSelected += i =>
        {
            Lang.Code = Lang.Codes[i];
            Stage.Show(new DiscGatePage(passed, sample, asking) { Update = Update });
        };
        language.SizeFlagsVertical = SizeFlags.ShrinkCenter;
        page.AddChild(Line(Gap, Heading("Machines CD"), Spring(), language));

        var words = new ChipPanel { Padding = 28, SizeFlagsHorizontal = SizeFlags.ExpandFill };
        words.AddChild(Column(16,
            MenuTheme.Paragraph("Machines Remake starts with your Machines CD: put CD 1 in the drive, or mount a disc image of it (.iso).", 24, MenuTheme.Text),
            MenuTheme.Paragraph("On Windows a double click on the .iso mounts it as a drive. On Linux open it with the desktop's disc image mounter, or mount it with mount -o loop.", 24, MenuTheme.Text),
            MenuTheme.Paragraph("The game goes on by itself once the CD is found. Nothing is copied from it: the first start downloads the remake's assets, locked, and opens them with the CD; later starts download only what an update changed. After that the CD only has to be there.", 24, MenuTheme.Text)));
        page.AddChild(words);
        _status = MenuTheme.Paragraph(Lang.T("Looking for the CD…"), 24, MenuTheme.Bright);
        page.AddChild(_status);
        _bar = new LedBar(1100) { Source = () => _share, Caption = () => _caption, Leds = 40, CaptionColour = MenuTheme.Text };
        _bar.Visible = false;
        page.AddChild(_bar);
        page.AddChild(Spring(across: false));

        _again = Button("Try again", () =>
        {
            _stopped = false;
            _without!.Visible = false;
            Look();
        });
        _without = Button("Play without update", () =>
        {
            _stopped = true;
            passed();
        });
        _without.Visible = false;
        var quit = Button("Quit", () => GetTree().Quit());
        _update = Button("Update the game", () => Update?.Invoke());
        _update.Visible = false;
        _update.CustomMinimumSize = _again.CustomMinimumSize = _without.CustomMinimumSize = quit.CustomMinimumSize = new Vector2(360, 76);
        page.AddChild(Line(Gap, _again, _without, _update, quit));
        Focus(_again);
        SwitchOn();

        if (sample)
        {
            // For the screenshot: a download under way, as it looks.
            _stopped = true;
            _again.Disabled = true;
            if (asking)
            {
                Ask([(Machines.Game.Look.Classic, (696L << 20, 696L << 20)), (Machines.Game.Look.Overhauled, (2475L << 20, 2475L << 20)), (Machines.Game.Look.Hd, (3737L << 20, 3737L << 20))]);
                return;
            }
            _status.Text = Lang.T("Downloading the remake's assets (first start).");
            Shown(new AssetDownload.Progress(1_288_490_189, 2_952_790_016, 8_214, 14.2 * 1048576));
            return;
        }
        var watch = new Godot.Timer { WaitTime = 2, Autostart = true };
        watch.Timeout += () =>
        {
            if (!_stopped)
                Look();
        };
        AddChild(watch);
        Look();
    }

    /// <summary>
    /// Looks for CD 1 off the main thread; with it asks the server for the list, and downloads and opens what is not
    /// there as it lists it.
    /// </summary>
    private void Look()
    {
        if (_busy)
            return;
        _busy = true;
        var root = Paths.Root;
        Task.Run(async () =>
        {
            var variant = AssetDownload.Variant(root)!;
            var found = DiscGate.Find(GameDisc.Drives(), DiscGate.KnownCheck(root));
            if (found.Key is null)
            {
                Show(Lang.T(found.OtherDisc
                    ? "The CD found is not the Machines CD 1 this version was made with."
                    : "No Machines CD 1 found yet."), done: true);
                return;
            }
            // From here on not again by itself: a full disk stays full, and the server is asked once a press.
            _stopped = true;
            Defer(() => _again.Disabled = true);
            try
            {
                Show(Lang.T("Asking the server whether the assets changed…"), done: false);
                var source = AssetDownload.Source(AssetDownload.Address);
                var status = await AssetDownload.Check(root, variant, source);
                if (status.Remote.Check != AssetPack.Check(found.Key))
                    throw new AssetDownload.DownloadException(AssetDownload.Failure.WrongDisc, "This CD does not open the assets.");
                if (!status.Online && !status.Plan.Nothing)
                    throw new AssetDownload.DownloadException(AssetDownload.Failure.Offline, "The server is not reached.");
                if (status.Asks)
                {
                    var sizes = new[] { Machines.Game.Look.Classic, Machines.Game.Look.Overhauled, Machines.Game.Look.Hd }
                        .Select(look => (look, status.Size(root, GraphicsSettings.DownloadOf(look)))).ToArray();
                    Defer(() =>
                    {
                        _busy = false;
                        Ask(sizes);
                    });
                    return;
                }
                if (!status.Current)
                {
                    if (!status.Plan.Nothing)
                        Show(Lang.T(status.State.Complete is null && status.Plan.Kept == 0
                            ? "Downloading the remake's assets (first start)."
                            : "Downloading what the update changed."), done: false);
                    var before = status.State.Complete is null && status.Plan.Kept == 0 ? 0 : status.State.Looks ?? 0;
                    await AssetDownload.Update(root, status, found.Key, source, progress => Defer(() => Shown(progress)));
                    // A look that just came is the one the player wants to see.
                    var fresh = (status.Looks ?? 0) & ~before;
                    Defer(() => GraphicsSettings.DownloadChanged((fresh & AssetDownload.HdLook) != 0 ? Machines.Game.Look.Hd
                        : (fresh & AssetDownload.OverhauledLook) != 0 ? Machines.Game.Look.Overhauled
                        : fresh != 0 ? Machines.Game.Look.Classic : null));
                }
            }
            catch (Exception exception) when (exception is AssetDownload.DownloadException or IOException or UnauthorizedAccessException or InvalidDataException)
            {
                var playable = AssetDownload.Playable(root, variant);
                Defer(() =>
                {
                    _again.Disabled = false;
                    _without.Visible = playable;
                    _bar.Visible = _bar.Visible && exception is AssetDownload.DownloadException { Kind: AssetDownload.Failure.Offline or AssetDownload.Failure.Server or AssetDownload.Failure.Changed };
                });
                Show(Why(exception, playable), done: true);
                return;
            }
            Defer(passed);
        });
    }

    /// <summary>
    /// Asks once which look to download, with what each takes. In mind first is the one most of whose files are there
    /// already, else the overhauled one.
    /// </summary>
    private void Ask((Look Look, (long Left, long All) Size)[] looks)
    {
        _status.Text = Lang.T("Which look do you want to download? Another one can be added later in the graphics options.");
        string[] names = ["Original", "Overhauled", "HD"];
        string[] notes =
        [
            "The game as it looked in 1999.",
            "The original's models sharpened, with new light, weather and effects.",
            "Every machine and building built anew, for stronger graphics cards.",
        ];
        _choice?.QueueFree();
        var choice = _choice = Column(12);
        ChipButton? first = null;
        var suited = looks.Skip(1).Where(l => l.Size.Left < l.Size.All / 2).Select(l => (Look?)l.Look).LastOrDefault() ?? Machines.Game.Look.Hd;
        for (var i = 0; i < looks.Length; i++)
        {
            var (look, size) = looks[i];
            var button = Button($"{Lang.T(names[i])} ({Bytes(size.Left)})", () =>
            {
                AssetDownload.Choose(Paths.Root, GraphicsSettings.DownloadOf(look));
                choice.QueueFree();
                _choice = null;
                _status.Text = "";
                Look();
            });
            button.CustomMinimumSize = new Vector2(460, 76);
            var note = MenuTheme.Paragraph(Lang.T(notes[i]), 24, MenuTheme.Text);
            note.SizeFlagsVertical = SizeFlags.ShrinkCenter;
            choice.AddChild(Line(Gap, button, note));
            if (look == suited || first is null)
                first = button;
        }
        _status.AddSibling(choice);
        Focus(first!);
    }

    private Control? _choice;

    /// <summary>What the page says when the download stopped.</summary>
    private static string Why(Exception exception, bool playable)
    {
        var what = exception switch
        {
            AssetDownload.DownloadException { Kind: AssetDownload.Failure.Offline } => Lang.T("The download server is not reached: is this computer online? The remake's assets are downloaded at the first start and after updates."),
            AssetDownload.DownloadException { Kind: AssetDownload.Failure.Server } => Lang.T("The download server answered with an error ({0}). Try again in a while.", exception.Message),
            AssetDownload.DownloadException { Kind: AssetDownload.Failure.Changed } => Lang.T("The assets on the server changed while downloading. Try again."),
            AssetDownload.DownloadException { Kind: AssetDownload.Failure.Disk, Room: var (needed, free) } when needed > 0 =>
                Lang.T("Not enough room on the disk: the assets need {0}, {1} are free. Make room and try again.", Bytes(needed), Bytes(free)),
            AssetDownload.DownloadException { Kind: AssetDownload.Failure.Disk } => Lang.T("The disk is full. Make room and try again."),
            AssetDownload.DownloadException { Kind: AssetDownload.Failure.WrongDisc } => Lang.T("The CD found is not the Machines CD 1 this version was made with."),
            AssetDownload.DownloadException { Kind: AssetDownload.Failure.Outdated } => Lang.T("The assets on the server are for a newer version of the game: update the game, here or from the website."),
            _ => Lang.T("Downloading the remake's assets failed: {0}", exception.Message),
        };
        return playable ? $"{what} {Lang.T("The assets of the last time are complete: Play without update starts with them.")}" : what;
    }

    internal static string Bytes(long bytes) => bytes >= 1L << 30 ? $"{bytes / (double)(1L << 30):F1} GB" : $"{bytes / (double)(1L << 20):F0} MB";

    /// <summary>The bar and its caption: MB done of all, the speed, the files left.</summary>
    private void Shown(AssetDownload.Progress progress)
    {
        if (!IsInstanceValid(this))
            return;
        _bar.Visible = true;
        _share = progress.Total > 0 ? (float)((double)progress.Done / progress.Total) : 1;
        var speed = progress.Speed > 0 ? $" · {progress.Speed / 1048576:F1} MB/s" : "";
        _caption = Lang.T("{0} of {1} MB{2} · {3} files left", $"{progress.Done / 1048576.0:N0}", $"{progress.Total / 1048576.0:N0}", speed, $"{progress.FilesLeft:N0}");
    }

    private void Defer(Action action) => Callable.From(() =>
    {
        if (IsInstanceValid(this))
            action();
    }).CallDeferred();

    private void Show(string text, bool done) => Callable.From(() =>
    {
        if (!IsInstanceValid(this))
            return;
        _status.Text = text;
        if (done)
            _busy = false;
    }).CallDeferred();
}
