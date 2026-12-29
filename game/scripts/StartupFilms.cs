using Godot;

namespace Machines.Game;

/// <summary>
/// What the original showed once when the game started, before the main menu (MachGuiStartupScreens): the loading
/// picture (<c>gui/menu/wait.bmp</c>) with the short film played on it after loading (<c>flics/postload.smk</c>, at
/// 32,129 of the 640×480 screen), then the intro film (<c>flics/animatic.smk</c>) on black. A click or Escape skips
/// the film playing. Under the picture's film the loading bar fills as the menus load (the original's ProgressIndicator
/// of SDLApp::clientStartup: a pale yellow bar 441 by 5 pixels at 98,362, five pixels long at the start).
/// Played straight from the player's own copy of the game; without it there is nothing to show.
/// When the remake's own trailer lies beside the game (<c>films/trailer.ogv</c>, Ogg Theora) the start shows it alone,
/// in place of all of these.
/// The main menu left alone brings the logos back, five seconds each, with the intro film after them (<see cref="Logos"/>).
/// </summary>
public partial class StartupFilms : Control
{
    private static readonly Vector2 Screen = new(640, 480);

    // The remake's looks open on a picture of their own (user 2026-12-29: "mit einem Render von unserer aktuellen Reaper mit den
    // Autocannons"): the HD Reaper before a wall of fire (tools/icon/make-start-picture.py), its guns firing for as long as the
    // original's film on its picture runs, to that film's sound. The bar lies under the title.
    private const string OwnPicture = "res://assets/start/machine.jpg", OwnFiring = "res://assets/start/firing.jpg";
    private static readonly Vector2 OwnScreen = new(2560, 1440);
    private static readonly Rect2 OwnBarPlace = new(740, 1304, 1080, 12);
    private const float BarStart = 5f / 441;

    private static bool Own => GraphicsSettings.Lighting && ResourceLoader.Exists(OwnPicture) && ResourceLoader.Exists(OwnFiring);

    private Vector2 _screen = Screen;
    private Rect2 _barPlace = BarPlace;
    private TextureRect? _firing;
    private readonly Random _bursts = new();
    private double _burst;

    private const double LogoSeconds = 5;

    private static bool _played;

    private readonly string _gameFolder;
    private readonly Action _done;
    private readonly Func<float>? _loaded;
    private readonly bool _logos;
    private Control? _frame;
    private SmackerView? _playing;
    private TextureRect? _picture;
    private VideoStreamPlayer? _trailer;
    private Action? _afterLogo;
    private double _logoLeft;
    private bool _finished;
    private Action? _whenLoaded;
    private double _loadingLeft;
    private ColorRect? _bar;
    private float _shown;

    // The original's loading bar: where it lies on the 640x480 screen, and its colour.
    private static readonly Rect2 BarPlace = new(98, 362, 441, 5);
    private static readonly Color BarColour = Color.Color8(255, 250, 142);

    // The longest the loading picture waits for the menus' loading before its film plays.
    private const double MostLoading = 8;

    private static string TrailerFile => System.IO.Path.Combine(Paths.Root, "films", "trailer.ogv");

    private StartupFilms(string gameFolder, Action done, bool logos = false, Func<float>? loaded = null)
    {
        (_gameFolder, _done, _logos, _loaded) = (gameFolder, done, logos, loaded);
        MouseFilter = MouseFilterEnum.Stop;
    }

    /// <summary>
    /// The films, the first time the menus open in this run of the game; <paramref name="done"/> follows once they
    /// have played or been skipped, and the films then leave. The loading picture stays without its film until
    /// <paramref name="loaded"/> (how far the menus have loaded what they need, 0 to 1, shown on its bar) comes to 1,
    /// eight seconds at most, as the original played it after loading. Null when they have played already or the game
    /// copy has no intro.
    /// </summary>
    public static StartupFilms? Create(string? gameFolder, Action done, Func<float>? loaded = null)
    {
        if (_played)
            return null;
        // The remake's own trailer, when it lies beside the game, is all the start shows: the menus load behind it.
        if (File.Exists(TrailerFile))
        {
            _played = true;
            return new StartupFilms(gameFolder ?? "", done) { _trailerOnly = true };
        }
        if (gameFolder is null || !File.Exists(CaseFiles.Resolve(System.IO.Path.Combine(gameFolder, "flics", "animatic.smk"))))
            return null;
        _played = true;
        return new StartupFilms(gameFolder, done, loaded: loaded);
    }

    private bool _trailerOnly;

    /// <summary>
    /// The loading picture the films open on, when the game copy has what they show; null otherwise, and the films
    /// begin with the intro on black. Null too when the trailer plays alone (<see cref="Create"/>): the start is black
    /// until it plays.
    /// </summary>
    public static string? LoadingPicture(string? gameFolder)
    {
        if (gameFolder is null || File.Exists(TrailerFile) || !File.Exists(CaseFiles.Resolve(System.IO.Path.Combine(gameFolder, "flics", "animatic.smk")))
            || !File.Exists(CaseFiles.Resolve(System.IO.Path.Combine(gameFolder, "flics", "postload.smk"))))
            return null;
        var picture = CaseFiles.Resolve(System.IO.Path.Combine(gameFolder, "gui", "menu", "wait.bmp"));
        return File.Exists(picture) ? picture : null;
    }

    /// <summary>
    /// What <see cref="FirstFrame"/> shows, by name: the boot splash is kept under it.
    /// </summary>
    public static string FirstFrameName => Own ? "boot_splash_reaper" : "boot_splash";

    /// <summary>
    /// The films' first frame, 640×480 or the remake's own 2560×1440: the loading picture with the loading bar at its start, as <see cref="LoadingFilm"/>
    /// first shows them. The boot splash shows it before the game starts (<see cref="BootSplash"/>).
    /// </summary>
    public static Image? FirstFrame(string picture)
    {
        var own = Own;
        if ((own ? GD.Load<Texture2D>(OwnPicture).GetImage() : ClassicAssets.DecodeBmp(File.ReadAllBytes(picture))) is not { } image)
            return null;
        if (image.IsCompressed())
            image.Decompress();
        image.Convert(Image.Format.Rgba8);
        var place = own ? OwnBarPlace : BarPlace;
        image.FillRect(new Rect2I((Vector2I)place.Position, new Vector2I(Mathf.RoundToInt(place.Size.X * BarStart), (int)place.Size.Y)), BarColour);
        return image;
    }

    /// <summary>The logos and the intro film, for the main menu left alone; null when the game copy has no intro.</summary>
    public static StartupFilms? Logos(string? gameFolder, Action done) =>
        gameFolder is null || !File.Exists(CaseFiles.Resolve(System.IO.Path.Combine(gameFolder, "flics", "animatic.smk"))) ? null : new StartupFilms(gameFolder, done, logos: true);

    public override void _Ready()
    {
        SetAnchorsAndOffsetsPreset(LayoutPreset.FullRect);
        var black = new ColorRect { Color = Colors.Black, MouseFilter = MouseFilterEnum.Ignore };
        AddChild(black);
        black.SetAnchorsAndOffsetsPreset(LayoutPreset.FullRect);
        Resized += Fit;
        if (_logos)
        {
            Input.MouseMode = Input.MouseModeEnum.Hidden;
            Logo("acclaim.bmp", () => Logo("charlogo.bmp", IntroFilm));
        }
        else if (_trailerOnly)
            Trailer();
        else
            LoadingFilm();
    }

    public override void _Process(double delta)
    {
        if (_bar is not null)
        {
            // The bar fills as loading goes, easing forward and never back; full once the picture's film plays. A long
            // frame moves it no further than a short one: the first frame comes long after the start, and the bar
            // eases on from where the boot splash showed it (BootSplash) rather than jumping.
            var share = _whenLoaded is null ? 1 : _loaded?.Invoke() ?? 1;
            _shown = Math.Max(_shown, Mathf.MoveToward(_shown, share, (float)Math.Min(delta, 1.0 / 30) * 2.5f));
            _bar.Size = new Vector2(Math.Min((_shown + BarStart) * _barPlace.Size.X, _barPlace.Size.X), _barPlace.Size.Y);
        }
        // The guns' fire flickers, burst by burst.
        if (_firing is not null && _whenLoaded is null && (_burst -= delta) <= 0)
        {
            _burst = 0.03 + 0.03 * _bursts.NextDouble();
            _firing.Modulate = Colors.White with { A = _firing.Modulate.A < 0.4f ? 0.75f + 0.25f * _bursts.NextSingle() : 0.1f + 0.25f * _bursts.NextSingle() };
        }
        if (_whenLoaded is not null && ((_loaded!() >= 1 && _shown >= 0.999f) || (_loadingLeft -= delta) <= 0))
        {
            var play = _whenLoaded;
            _whenLoaded = null;
            play();
        }
        if (_afterLogo is not null && (_logoLeft -= delta) <= 0)
            EndLogo();
        if (_trailer is not null && _picture!.Texture != _trailer.GetVideoTexture())
            _picture.Texture = _trailer.GetVideoTexture();
    }

    public override void _GuiInput(InputEvent @event)
    {
        if (@event is InputEventMouseButton { Pressed: true })
        {
            AcceptEvent();
            if (_afterLogo is not null)
                EndLogo();
            else if (_trailer is not null)
                Finish();
            else
                _playing?.Skip();
        }
    }

    public override void _Input(InputEvent @event)
    {
        // The films skip themselves on Escape; the logos and the trailer are shown here.
        if (_afterLogo is not null && @event.IsActionPressed("ui_cancel"))
        {
            GetViewport().SetInputAsHandled();
            EndLogo();
        }
        else if (_trailer is not null && @event.IsActionPressed("ui_cancel"))
        {
            GetViewport().SetInputAsHandled();
            Finish();
        }
    }

    /// <summary>A logo of <c>gui/menu</c> on the whole screen, over the menu tune; without the picture what follows comes at once.</summary>
    private void Logo(string name, Action next)
    {
        _frame?.QueueFree();
        _frame = null;
        _bar = null;
        if (Campaign.Media(_gameFolder, $"gui/menu/{name}") is not { } file || ClassicAssets.DecodeBmp(File.ReadAllBytes(file)) is not { } image)
        {
            next();
            return;
        }
        _frame = new Control { Size = Screen, MouseFilter = MouseFilterEnum.Ignore };
        AddChild(_frame);
        _frame.AddChild(new TextureRect
        {
            Texture = ImageTexture.CreateFromImage(image),
            Size = Screen,
            MouseFilter = MouseFilterEnum.Ignore,
        });
        Fit();
        (_afterLogo, _logoLeft) = (next, LogoSeconds);
    }

    private void EndLogo()
    {
        var next = _afterLogo!;
        _afterLogo = null;
        next();
    }

    /// <summary>The loading picture, with the film after loading played on it.</summary>
    private void LoadingFilm()
    {
        var picture = CaseFiles.Resolve(System.IO.Path.Combine(_gameFolder, "gui", "menu", "wait.bmp"));
        var film = CaseFiles.Resolve(System.IO.Path.Combine(_gameFolder, "flics", "postload.smk"));
        var own = Own;
        Texture2D? shown = !File.Exists(picture) || !File.Exists(film) ? null : own ? GD.Load<Texture2D>(OwnPicture)
            : ClassicAssets.DecodeBmp(File.ReadAllBytes(picture)) is { } image ? ImageTexture.CreateFromImage(image) : null;
        if (shown is null)
        {
            IntroFilm();
            return;
        }
        if (own)
            (_screen, _barPlace) = (OwnScreen, OwnBarPlace);
        // The original's screen or the remake's own, scaled to the window whole (see Fit).
        _frame = new Control { Size = _screen, MouseFilter = MouseFilterEnum.Ignore };
        AddChild(_frame);
        _frame.AddChild(new TextureRect
        {
            Texture = shown,
            Size = _screen,
            MouseFilter = MouseFilterEnum.Ignore,
        });
        if (own)
            _frame.AddChild(_firing = new TextureRect { Texture = GD.Load<Texture2D>(OwnFiring), Size = _screen, Modulate = Colors.Transparent, MouseFilter = MouseFilterEnum.Ignore });
        _bar = new ColorRect { Color = BarColour, Position = _barPlace.Position, Size = new Vector2(BarStart * _barPlace.Size.X, _barPlace.Size.Y), MouseFilter = MouseFilterEnum.Ignore };
        _frame.AddChild(_bar);
        Fit();
        var frame = _frame;
        void PlayFilm()
        {
            var view = Play(new SmackerView(film), IntroFilm);
            frame.AddChild(view);
            view.Position = new Vector2(32, 129);
            view.Size = view.VideoSize;
            // Over the remake's picture only its sound is wanted; a click anywhere still skips it.
            if (own)
                view.SelfModulate = Colors.Transparent;
            Fit();
        }
        // The film comes after loading, as in the original: until the menus have what they need the picture waits,
        // and the bar fills from where the boot splash left it even when they have it already.
        if (_loaded is null)
        {
            _shown = 1;
            PlayFilm();
        }
        else
            (_whenLoaded, _loadingLeft) = (PlayFilm, MostLoading);
    }

    /// <summary>The intro film, as wide as the window allows.</summary>
    private void IntroFilm()
    {
        // The loading bar goes with the picture it lies on.
        _frame?.QueueFree();
        _frame = null;
        _bar = null;
        _firing = null;
        (_screen, _barPlace) = (Screen, BarPlace);
        var view = Play(new SmackerView(CaseFiles.Resolve(System.IO.Path.Combine(_gameFolder, "flics", "animatic.smk"))), _logos ? Finish : Trailer);
        AddChild(view);
        view.SetAnchorsAndOffsetsPreset(LayoutPreset.FullRect);
        // The film has its own sound: the menus start with the menu tune, not the intro's.
        Music.IntroFilmPlayed();
        if (_logos)
            Music.Silence();
    }

    /// <summary>The remake's trailer, as wide as the window allows, when it is there.</summary>
    private void Trailer()
    {
        if (!File.Exists(TrailerFile))
        {
            Finish();
            return;
        }
        _picture = new TextureRect
        {
            ExpandMode = TextureRect.ExpandModeEnum.IgnoreSize,
            StretchMode = TextureRect.StretchModeEnum.KeepAspectCentered,
            MouseFilter = MouseFilterEnum.Ignore,
        };
        AddChild(_picture);
        _picture.SetAnchorsAndOffsetsPreset(LayoutPreset.FullRect);
        _trailer = new VideoStreamPlayer
        {
            Stream = new VideoStreamTheora { File = TrailerFile },
            Bus = GameAudio.EffectsBus,
            Visible = false,
        };
        _trailer.Finished += Finish;
        _picture.AddChild(_trailer);
        _trailer.Play();
    }

    private void Finish()
    {
        if (_finished)
            return;
        _finished = true;
        _trailer = null;
        if (_logos)
            Input.MouseMode = Input.MouseModeEnum.Visible;
        QueueFree();
        _done();
    }

    private SmackerView Play(SmackerView view, Action next)
    {
        view.Skippable = true;
        view.Finished += () =>
        {
            _playing = null;
            view.QueueFree();
            next();
        };
        _playing = view;
        return view;
    }

    /// <summary>Scales the screen (640×480, or the remake's picture) to fit the window, in the middle.</summary>
    private void Fit()
    {
        if (_frame is null || Size.X <= 0 || Size.Y <= 0)
            return;
        var scale = Mathf.Min(Size.X / _screen.X, Size.Y / _screen.Y);
        _frame.Scale = new Vector2(scale, scale);
        _frame.Position = (Size - _screen * scale) / 2;
    }
}
