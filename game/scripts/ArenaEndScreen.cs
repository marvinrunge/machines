using Godot;
using Machines.Sim.Survival;
using Machines.Sim.World;

namespace Machines.Game;

/// <summary>How the match stands, at the foot of the arena's shop: it goes on while one shops.</summary>
public partial class ArenaShopState(Game game) : Control
{
    private HudInk? _ink;

    public override void _Ready()
    {
        CustomMinimumSize = new Vector2(560, 62);
        MouseFilter = MouseFilterEnum.Ignore;
    }

    public override void _Process(double delta) => QueueRedraw();

    public override void _Draw()
    {
        if (ArenaReadout.Of(game.World, Game.Me) is not { } now)
            return;
        var ink = _ink ??= new HudInk(this);
        var x = 8f;
        void Figure(string title, string text, Color colour, float width)
        {
            ink.Say(new Vector2(x, 20), title.Caps(), 14, MenuTheme.Dim);
            ink.Say(new Vector2(x, 50), text, 26, colour);
            x += width;
        }
        Figure(Lang.T("Level {0}", now.Level), now.TopLevel ? Lang.T("Highest level") : $"{Mathf.FloorToInt(now.Towards * 100)} %", HudInk.Gold, 190);
        Figure(Lang.T("Kills"), $"{now.Ours.Kills} : {now.Theirs.Kills}", MenuTheme.Text, 130);
        Figure(Lang.T("Time"), ArenaReadout.Clock(now.Elapsed), MenuTheme.Text, 130);
        Figure(Lang.T("Your core"), now.Ours.Core.Open ? $"{Mathf.CeilToInt(now.Ours.Core.Left * 100)} %" : Lang.T("Shielded"), now.Ours.Core.Struck ? HudInk.Danger : MenuTheme.Glow, 190);
        Figure(Lang.T("Enemy core"), now.Theirs.Core.Open ? $"{Mathf.CeilToInt(now.Theirs.Core.Left * 100)} %" : Lang.T("Shielded"), MenuTheme.Text, 190);
        if (game.World.HeroOf(Game.Me) is null && game.World.Wired?.Heroes.GetValueOrDefault(Game.Me)?.RespawnAt is { } back)
            Figure(Lang.T("Hero down"), Lang.T("Back in {0} s", Mathf.CeilToInt(MathF.Max(0, back - game.World.Time))), HudInk.Warning, 220);
    }
}

/// <summary>
/// How an arena ended, on the parts of the battle's end screen (<see cref="BattleEndScreen"/>): won or lost and why, the hero as
/// it stood at the end, its own figures and every hero's of both teams, and the way on. Nothing here goes into any account.
/// Arena is the remake's own addition.
/// </summary>
public partial class ArenaEndScreen(Game game, ClassicAssets assets) : MenuPage(null)
{
    private const double HandsOff = 1, Beat = 0.12;

    private static readonly float[] BoardStops = [0.27f, 0.45f, 0.53f, 0.68f, 0.77f, 0.89f, 1];

    private readonly List<EndRow> _rows = [];
    private readonly List<(double Wait, Action Step)> _show = [];
    private HangarScreen _screen = null!;
    private EndFigure _kills = null!, _assists = null!, _troops = null!, _damage = null!;
    private EndStamp _stamp = null!;
    private EndFanfare _fanfare = null!;
    private ChipButton _first = null!;
    private WiredState _state = null!;
    private ArenaHero _hero = null!;
    private BattleTally _tally = null!;
    private BattleOutcome _outcome;
    private double _wait, _settle = HandsOff;
    private int _next;
    private bool _framed;
    private PlayerId _player;

    /// <summary>The screen that is up, for automated checks.</summary>
    public static ArenaEndScreen? Current { get; private set; }

    /// <summary>The show is over and the buttons wait.</summary>
    public bool Done { get; private set; }

    public override void _EnterTree() => Current = this;

    public override void _ExitTree()
    {
        if (Current == this)
            Current = null;
    }

    protected override void Build()
    {
        var world = game.World;
        var run = world.Battle!;
        _player = run.Tally.ContainsKey(Game.Me) ? Game.Me : run.Tally.Keys.First();
        _state = world.Wired!.Heroes[_player];
        _hero = world.Arena!.Heroes[_player];
        _tally = run.Tally[_player];
        _outcome = run.Won(_player) ? BattleOutcome.Won : run.Lost(_player) ? BattleOutcome.Lost : BattleOutcome.Draw;
        foreach (var (side, value) in new[] { ("left", 30), ("right", 30), ("top", 24), ("bottom", 24) })
            AddThemeConstantOverride($"margin_{side}", value);
        var column = Column(12);
        AddChild(column);
        column.AddChild(BuildHead(run));
        var row = Line(14);
        row.SizeFlagsVertical = SizeFlags.ExpandFill;
        column.AddChild(row);
        row.AddChild(BuildHero(Stage.Size.X < 1700 ? 372 : 500, run));
        row.AddChild(BuildMiddle(run));
        column.AddChild(BuildFoot());
        AddChild(_fanfare = new EndFanfare());
        SwitchOn();
        PlanShow();
    }

    private static string Number(long figure) => WiredReport.Figure(figure, Lang.Code == "de");

    private Color Accent => _outcome switch { BattleOutcome.Won => MenuTheme.Bright, BattleOutcome.Lost => HangarPage.Red, _ => MenuTheme.Text };

    private Control BuildHead(BattleRun run)
    {
        var chip = new ChipPanel { Padding = 6 };
        var row = Line(24);
        row.AddChild(MenuTheme.Label(BattleEndScreen.Head(_outcome).ToUpperInvariant(), 40, Accent));
        row.AddChild(MenuTheme.Label(BattleEndScreen.Why(_outcome, run.Result!.Reason), 25, MenuTheme.Text));
        row.AddChild(Spring());
        var time = ArenaReadout.Of(game.World, _player)?.Elapsed ?? 0;
        var where = MenuTheme.Label($"{ArenaPage.MapName(MatchRequest.Current.Scenario)}   ·   {Lang.T("Bots: {0}", ArenaPage.BotsName(game.World.Arena!.Options.Bots))}   ·   {ArenaReadout.Clock(time)}",
            25, MenuTheme.Text, HorizontalAlignment.Right);
        where.AutoTranslateMode = AutoTranslateModeEnum.Disabled;
        row.AddChild(where);
        chip.AddChild(row);
        return chip;
    }

    private Control BuildHero(float width, BattleRun run)
    {
        var column = Column(10);
        column.CustomMinimumSize = new Vector2(width, 0);
        var chip = new ChipPanel { Padding = 4, SizeFlagsVertical = SizeFlags.ExpandFill };
        var layers = new Control();
        chip.AddChild(layers);
        _screen = new HangarScreen(assets) { Classic = !GraphicsSettings.Effects };
        _screen.SetAnchorsAndOffsetsPreset(LayoutPreset.FullRect);
        layers.AddChild(_screen);
        column.AddChild(chip);
        var plate = new ChipPanel { Padding = 8 };
        var loadout = _state.Loadout;
        var name = MenuTheme.Label(BattleReadout.HeroName(run, _player), 30, MenuTheme.Bright, HorizontalAlignment.Center);
        var chassis = MenuTheme.Label($"{HangarText.Name(loadout.Chassis.Catalogue)}   ·   {Lang.T("Level {0}", _hero.Level)}", 22, MenuTheme.Text, HorizontalAlignment.Center);
        var weapons = MenuTheme.Paragraph(string.Join("  ·  ", HangarText.Guns(loadout)), 17, MenuTheme.Dim.Lightened(0.35f));
        weapons.HorizontalAlignment = HorizontalAlignment.Center;
        foreach (var label in new[] { name, chassis, weapons })
            label.AutoTranslateMode = AutoTranslateModeEnum.Disabled;
        plate.AddChild(Column(0, name, chassis, weapons));
        column.AddChild(plate);
        return column;
    }

    /// <summary>The player's own figures large, and every hero of both teams under them.</summary>
    private Control BuildMiddle(BattleRun run)
    {
        var column = Column(10);
        column.SizeFlagsHorizontal = SizeFlags.ExpandFill;
        var top = new ChipPanel { Padding = 8 };
        var figures = Line(16);
        EndFigure Figure(string title, float share)
        {
            var figure = new EndFigure(title, 68) { SizeFlagsHorizontal = SizeFlags.ExpandFill, SizeFlagsStretchRatio = share };
            figures.AddChild(figure);
            return figure;
        }
        _kills = Figure("Kills", 1);
        _assists = Figure("Assists", 1);
        _troops = Figure("Troops", 1);
        _damage = Figure("Damage to buildings", 1.7f);
        top.AddChild(figures);
        top.AddChild(_stamp = new EndStamp { Place = new Vector2(0.9f, 0.5f) });
        column.AddChild(top);

        var board = new ChipPanel { Padding = 12, SizeFlagsVertical = SizeFlags.ExpandFill };
        var inner = Column(2);
        inner.SizeFlagsHorizontal = SizeFlags.ExpandFill;
        var own = run.TeamOf(_player);
        void Add(string[] cells, bool heading, Color last)
        {
            var row = new EndRow { Cells = cells, Stops = BoardStops, FontSize = heading ? 18 : 21, Heading = heading, Last = last };
            _rows.Add(row);
            inner.AddChild(row);
        }
        foreach (var team in new[] { own, 1 - own })
        {
            Add([Lang.T(team == own ? "Your team" : "Enemy team"), Lang.T("Machine"), Lang.T("Hero level"), Lang.T("Kills / deaths / assists"), Lang.T("Troops"), Lang.T("Buildings"), Lang.T("Credits")],
                true, MenuTheme.Text);
            foreach (var player in run.Members[team])
            {
                var tally = run.Tally.GetValueOrDefault(player) ?? new BattleTally();
                var hero = game.World.Arena!.Heroes[player];
                Add([BattleReadout.Label(BattleReadout.NumberOf(game.World, player), BattleReadout.HeroName(run, player)), HangarText.Name(hero.Machine.Chassis), hero.Level.ToString(),
                    $"{tally.Kills} / {tally.Deaths} / {hero.Assists}", hero.Troops.ToString(), hero.Buildings.ToString(), Number((long)hero.Earned)], false, player == _player ? MenuTheme.Bright : MenuTheme.Text);
            }
            inner.AddChild(new Control { CustomMinimumSize = new Vector2(0, 14), MouseFilter = MouseFilterEnum.Ignore });
        }
        board.AddChild(inner);
        column.AddChild(board);
        return column;
    }

    private Control BuildFoot()
    {
        var chip = new ChipPanel { Padding = 6 };
        var row = Line(14);
        ChipButton Wide(string text, Action pressed)
        {
            var button = Button(text, pressed, 76, 32);
            button.SizeFlagsHorizontal = SizeFlags.ExpandFill;
            row.AddChild(button);
            return button;
        }
        ChipButton? first = null;
        if (game.Online)
            first = Wide("Room", BackToRoom);
        else if (!game.Watching)
        {
            first = Wide("Again", Again);
            Wide("Arena", () => game.ExitToMenus());
        }
        var leave = Wide("Menu", () => game.ExitToMenus(home: true));
        _first = first ?? leave;
        chip.AddChild(row);
        return chip;
    }

    private void Again() => LoadingScreen.Show(game.GetTree(), ArenaPage.Title,
        ArenaPage.Detail(MatchRequest.Current.Scenario, game.World.Arena!.Options.Bots).ToUpperInvariant(), game.BattleAgain);

    private void BackToRoom()
    {
        MultiplayerPage.BackToRoom();
        game.ExitToMenus();
    }

    public override void Back()
    {
        if (game.Watching)
            game.ExitToMenus(home: true);
        else if (game.Online)
            BackToRoom();
        else
            game.ExitToMenus();
    }

    // ---- the show ---------------------------------------------------------------------------------

    private void PlanShow()
    {
        void Roll(EndFigure figure, long value) => _show.Add((0.3, () =>
        {
            figure.To(value, 0.5);
            MenuSounds.Gui("listclik.wav");
        }));
        _show.Add((0.5, () => MenuSounds.Gui("stats.wav")));
        Roll(_kills, _tally.Kills);
        Roll(_assists, _hero.Assists);
        Roll(_troops, _hero.Troops);
        Roll(_damage, _hero.BuildingDamage);
        foreach (var row in _rows)
            _show.Add((Beat, row.Arrive));
        _show.Add((0.4, Stamp));
    }

    private void Stamp()
    {
        if (_outcome != BattleOutcome.Won)
            return;
        _stamp.Land(BattleEndScreen.Head(_outcome).ToUpperInvariant(), MenuTheme.Bright, 34);
        _fanfare.Flash(MenuTheme.Bright, 0.4f);
        _fanfare.Burst(_kills.GetGlobalTransform() * (_kills.Size / 2), MenuTheme.Bright, 80, 700);
        MenuSounds.Gui("taskmach.wav");
        _screen.Fire(_state.Build(Paths.Data).Weapons);
    }

    private void Finish()
    {
        Done = true;
        Focus(_first);
    }

    /// <summary>A press cuts the show short: all of it stands at once.</summary>
    public override void _Input(InputEvent @event)
    {
        var press = @event is InputEventMouseButton { Pressed: true, ButtonIndex: MouseButton.Left or MouseButton.Right or MouseButton.Middle }
            or InputEventKey { Pressed: true, Echo: false } or InputEventJoypadButton { Pressed: true };
        if (!press || Done && _settle <= 0)
            return;
        if (_settle <= 0)
        {
            while (_next < _show.Count)
                _show[_next++].Step();
            foreach (var figure in new[] { _kills, _assists, _troops, _damage })
                figure.Land();
            foreach (var row in _rows)
                row.Land();
            _settle = 0.5;
            Finish();
        }
        GetViewport().SetInputAsHandled();
    }

    public override void _Process(double delta)
    {
        _settle = Math.Max(0, _settle - delta);
        if (!_framed && _screen.Size.X >= 1)
        {
            _framed = true;
            _screen.Paint = game.PaintOf(_player);
            _screen.Present(HeroRig.Compose(assets, Game.Look(_state.Race), _state.Loadout));
            _screen.KeepOff([]);
        }
        if (Done)
            return;
        _wait -= delta;
        while (!Done && _wait <= 0)
        {
            if (_next >= _show.Count)
            {
                Finish();
                break;
            }
            var (wait, step) = _show[_next++];
            step();
            _wait += wait;
        }
    }
}
