using Godot;

namespace Machines.Game;

/// <summary>
/// The page a packaged game opens on while the Machines CD is not there (<see cref="DiscGate"/>): what to do, in the
/// player's language, Try again and Quit. It looks for CD 1 every two seconds, so putting it in or mounting its disc
/// image goes on by itself; the first time (or after an update brought a new pack) the CD then opens the asset pack,
/// with its progress shown, and <paramref name="passed"/> starts the menus.
/// MACHINES_MENU_SCREENSHOT=&lt;png&gt;,cd saves it.
/// </summary>
public partial class DiscGatePage(Action passed) : MenuPage(null)
{
    private Label _status = null!;
    private ChipButton _again = null!;
    private bool _busy, _stopped;

    protected override void Build()
    {
        var page = Column(Gap);
        AddChild(page);
        var language = new ChipChoice(Lang.Names, Array.IndexOf(Lang.Codes, Lang.Code)) { CustomMinimumSize = new Vector2(300, 64) };
        language.ItemSelected += i =>
        {
            Lang.Code = Lang.Codes[i];
            Stage.Show(new DiscGatePage(passed));
        };
        language.SizeFlagsVertical = SizeFlags.ShrinkCenter;
        page.AddChild(Line(Gap, Heading("Machines CD"), Spring(), language));

        var words = new ChipPanel { Padding = 28, SizeFlagsHorizontal = SizeFlags.ExpandFill };
        words.AddChild(Column(16,
            MenuTheme.Paragraph("Machines Remake starts with your Machines CD: put CD 1 in the drive, or mount a disc image of it (.iso).", 24, MenuTheme.Text),
            MenuTheme.Paragraph("On Windows a double click on the .iso mounts it as a drive. On Linux open it with the desktop's disc image mounter, or mount it with mount -o loop.", 24, MenuTheme.Text),
            MenuTheme.Paragraph("The game goes on by itself once the CD is found. Nothing is copied from it: the first start unlocks the remake's assets that came with this download, which takes a few minutes. After that the CD only has to be there.", 24, MenuTheme.Text)));
        page.AddChild(words);
        _status = MenuTheme.Paragraph(Lang.T("Looking for the CD…"), 24, MenuTheme.Bright);
        page.AddChild(_status);
        page.AddChild(Spring(across: false));

        _again = Button("Try again", () =>
        {
            _stopped = false;
            Look();
        });
        var quit = Button("Quit", () => GetTree().Quit());
        _again.CustomMinimumSize = quit.CustomMinimumSize = new Vector2(360, 76);
        page.AddChild(Line(Gap, _again, quit));
        Focus(_again);
        SwitchOn();

        var watch = new Godot.Timer { WaitTime = 2, Autostart = true };
        watch.Timeout += () =>
        {
            if (!_stopped)
                Look();
        };
        AddChild(watch);
        Look();
    }

    /// <summary>Looks for CD 1 off the main thread, and opens the pack with it where it has to.</summary>
    private void Look()
    {
        if (_busy)
            return;
        _busy = true;
        var root = Paths.Root;
        Task.Run(() =>
        {
            var found = DiscGate.Find(root, GameDisc.Drives());
            if (found.Key is null)
            {
                Show(Lang.T(found.OtherDisc
                    ? "The CD found is not the Machines CD 1 this version was made with."
                    : "No Machines CD 1 found yet."), done: true);
                return;
            }
            if (!DiscGate.Unpacked(root))
            {
                Callable.From(() => _again.Disabled = true).CallDeferred();
                try
                {
                    DiscGate.Unlock(root, found.Key, (done, total) => Show(Lang.T("Unlocking the remake's assets: {0} of {1}", done, total), done: false));
                }
                catch (Exception exception) when (exception is IOException or UnauthorizedAccessException or InvalidDataException)
                {
                    // Not again by itself (a full disk stays full): Try again does.
                    _stopped = true;
                    Callable.From(() => _again.Disabled = false).CallDeferred();
                    Show(Lang.T("Unlocking the remake's assets failed: {0}", exception.Message), done: true);
                    return;
                }
            }
            Callable.From(passed).CallDeferred();
        });
    }

    private void Show(string text, bool done) => Callable.From(() =>
    {
        if (!IsInstanceValid(this))
            return;
        _status.Text = text;
        if (done)
            _busy = false;
    }).CallDeferred();
}
