using Godot;
using Machines.Import.Model;
using Machines.Sim;
using Machines.Sim.Survival;
using Machines.Sim.World;

namespace Machines.Game;

/// <summary>A panel of one of the two proving grounds, which says why the world refused a choice.</summary>
internal interface IProvingPanel
{
    void Refuse(string why);
}

/// <summary>
/// The panel of the arena's proving ground (user 2026-12-28), over the match with the hero in view between its two halves: on the
/// left the machine to drive, its weapons, level and upgrades, on the right who is set down before it, the troops, the bosses and
/// the rules. Each choice goes to the world at once as a command, and the panel shows what the world made of it.
/// </summary>
public partial class ArenaProvingPanel(Game game, ClassicAssets assets) : Control, IProvingPanel
{
    private const float LeftWidth = 600, RightWidth = 500, NameWidth = 170;

    // What was last chosen stays for the next time the panel opens.
    private static int _foeLine = 1, _foeVariant, _foeStage = 2, _count, _behaviour, _side;

    private Theme _theme = null!;
    private Control _stage = null!, _halves = null!;
    private OptionButton _lines = null!;
    private ChipChoice _weapons = null!, _machine = null!, _level = null!, _mark = null!, _free = null!, _shield = null!, _foeWeapons = null!, _foeMachine = null!;
    private readonly ChipChoice[] _upgrades = new ChipChoice[2];
    private readonly Control[] _upgradeRows = new Control[2];
    private readonly Label[] _upgradeTexts = new Label[2];
    private ArenaSkillRows _skills = null!;
    private Label _answer = null!, _standing = null!;
    private ChipButton _setDown = null!;
    private ArenaHero? _shown;

    private ArenaHero Hero => game.World.ArenaHeroOf(Game.Me)!;
    private ArenaProving Rules => game.World.Arena!.Proving!;

    public override void _Ready()
    {
        SetAnchorsAndOffsetsPreset(LayoutPreset.FullRect);
        MouseFilter = MouseFilterEnum.Stop;
        Theme = _theme = MenuTheme.Build();
        MenuSounds.Attach(this, assets.GameFolder);
        AddChild(_stage = new Control { MouseFilter = MouseFilterEnum.Ignore });
        var line = MenuPage.Line(0, Own(), MenuPage.Spring(), Others());
        line.MouseFilter = MouseFilterEnum.Ignore;
        line.SetAnchorsAndOffsetsPreset(LayoutPreset.FullRect, margin: 24);
        _stage.AddChild(_halves = line);
        line.MinimumSizeChanged += () => Callable.From(Fit).CallDeferred();
        Resized += Fit;
        Fit();
    }

    /// <summary>Laid out as the other proving ground's panel is: for the menus' design height, and smaller where the window would not hold it.</summary>
    private void Fit()
    {
        if (Size.Y <= 0)
            return;
        var scale = Mathf.Min(Size.Y / MenuStage.DesignHeight * Mathf.Min(MenuTheme.UiScale, 1), Size.X / (LeftWidth + RightWidth + 200));
        scale = Mathf.Min(scale, Size.Y / (_halves.GetCombinedMinimumSize().Y + 48));
        (_stage.Scale, _stage.Size) = (new Vector2(scale, scale), Size / scale);
        MenuTheme.FitPopups(_theme, scale);
        MenuTheme.FitFont(scale);
    }

    private Control Own()
    {
        _lines = Lines(i => Wear(ArenaLines.All[i], ArenaLines.All[i].Variants[0], Hero.Level));
        _weapons = Chips(i => Wear(Hero.Line!, Hero.Line!.Variants[i], Hero.Level));
        _machine = Chips(i => Wear(Hero.Line!, Hero.Variant!, ArenaLines.From[i]));
        _level = Chips(i => Wear(Hero.Line!, Hero.Variant!, i + 1));
        _level.SetItems(Enumerable.Range(1, ArenaBalance.MostLevel).Select(l => l.ToString()), 0);
        _mark = Chips(_ => Wear(Hero.Line!, Hero.Variant!, Hero.Level));
        _mark.SetItems(Enumerable.Range(1, WiredBalance.MostMk).Select(mk => $"Mk {mk}"), 0);
        var column = MenuPage.Column(10,
            MenuTheme.Label(Lang.T("Your machine").ToUpperInvariant(), 28, MenuTheme.Bright),
            MenuPage.Setting(Lang.T("Line"), _lines, NameWidth),
            MenuPage.Setting(Lang.T("Machine"), _machine, NameWidth),
            MenuPage.Setting(Lang.T("Hero level"), _level, NameWidth),
            MenuPage.Setting(Lang.T("Weapons"), _weapons, NameWidth),
            MenuPage.Setting(Lang.T("Grade"), _mark, NameWidth));
        for (var i = 0; i < 2; i++)
        {
            _upgrades[i] = Chips(_ => Wear(Hero.Line!, Hero.Variant!, Hero.Level));
            _upgradeTexts[i] = MenuTheme.Paragraph("", 15, MenuTheme.Dim);
            _upgradeTexts[i].AutoTranslateMode = AutoTranslateModeEnum.Disabled;
            column.AddChild(_upgradeRows[i] = MenuPage.Column(2, MenuPage.Setting(Lang.T("Upgrade {0}", i + 1), _upgrades[i], NameWidth), _upgradeTexts[i]));
        }
        column.AddChild(_skills = new ArenaSkillRows());
        column.AddChild(MenuPage.Button("Shop: modules and abilities", () => game.OpenShopFromProving(), 46, 19));
        column.AddChild(_answer = MenuTheme.Paragraph("", 19, new Color(1, 0.55f, 0.35f)));
        return ProvingPanel.Half(LeftWidth, column);
    }

    private Control Others()
    {
        var line = ProvingPanel.Drop(ArenaLines.All.Select(l => Lang.T(l.Name)), _foeLine, i => (_foeLine, _foeVariant) = (i, 0));
        line.ItemSelected += _ => ShowFoe();
        _foeWeapons = Chips(i => _foeVariant = i);
        _foeMachine = Chips(i => _foeStage = i);
        ShowFoe();
        var side = Chips(i => _side = i, [Lang.T("Enemies"), Lang.T("Allies")], _side);
        var count = Chips(i => _count = i, ["1", "2", "3"], _count);
        var behaviour = Chips(i => _behaviour = i, [Lang.T("Standing still"), Lang.T("Fighting")], _behaviour);
        _free = Chips(i => game.Ask(new ArenaProvingRulesCommand(Game.Player, i == 1, Rules.Shield)), [Lang.T("Off"), Lang.T("On")], Rules.Free ? 1 : 0);
        _shield = Chips(i => game.Ask(new ArenaProvingRulesCommand(Game.Player, Rules.Free, i == 1)), [Lang.T("Off"), Lang.T("On")], Rules.Shield ? 1 : 0);
        _standing = MenuTheme.Label("", 19, MenuTheme.Dim);
        var bosses = MenuPage.Line(8);
        foreach (var kind in ArenaBosses.All)
        {
            var call = MenuPage.Button(kind.Name, () =>
            {
                game.Ask(new ArenaProvingBossCommand(Game.Player, kind.Id));
                game.CloseHangar();
            }, 46, 19);
            call.SizeFlagsHorizontal = SizeFlags.ExpandFill;
            bosses.AddChild(call);
        }
        return ProvingPanel.Half(RightWidth, MenuPage.Column(10,
            MenuTheme.Label(Lang.T("On the field").ToUpperInvariant(), 28, MenuTheme.Bright),
            MenuPage.Setting(Lang.T("Line"), line, NameWidth),
            MenuPage.Setting(Lang.T("Machine"), _foeMachine, NameWidth),
            MenuPage.Setting(Lang.T("Weapons"), _foeWeapons, NameWidth),
            MenuPage.Setting(Lang.T("Side"), side, NameWidth),
            MenuPage.Setting(Lang.T("How many"), count, NameWidth),
            MenuPage.Setting(Lang.T("Behaviour"), behaviour, NameWidth),
            _setDown = MenuPage.Button("Set down before me", SetDown, 56, 22),
            MenuPage.Button("Five enemy troops", () => Try(new ArenaProvingTroopsCommand(Game.Player, _behaviour == 0)), 46, 19),
            MenuPage.Setting(Lang.T("Call a boss"), bosses, NameWidth),
            MenuPage.Button("Remove all", () => Try(new ArenaProvingClearCommand(Game.Player)), 46, 19),
            _standing,
            MenuPage.Setting(Lang.T("No waiting"), _free, NameWidth),
            MenuPage.Setting(Lang.T("Invulnerable"), _shield, NameWidth),
            MenuPage.Button("Back to the field", game.CloseHangar, 64, 24)));
    }

    private static OptionButton Lines(Action<int> chosen) => ProvingPanel.Drop(ArenaLines.All.Select(l => $"{Lang.T(l.Name)}: {ArenaDesk.Role(l)}"), 0, chosen);

    private static ChipChoice Chips(Action<int> chosen, IEnumerable<string>? items = null, int selected = 0)
    {
        var chips = new ChipChoice(items ?? [""], selected) { FontSize = 20, CustomMinimumSize = new Vector2(0, 42), SizeFlagsHorizontal = SizeFlags.ExpandFill };
        chips.ItemSelected += chosen;
        return chips;
    }

    private void ShowFoe()
    {
        var line = ArenaLines.All[_foeLine];
        _foeVariant = Math.Min(_foeVariant, line.Variants.Count - 1);
        _foeWeapons.SetItems(line.Variants.Select(v => Lang.T(v.Name)), _foeVariant);
        _foeMachine.SetItems(line.Stages.Select(s => HangarText.Name(s.Chassis)), _foeStage);
    }

    private void SetDown()
    {
        var line = ArenaLines.All[_foeLine];
        Try(new ArenaProvingGuestsCommand(Game.Player, line.Id, line.Variants[_foeVariant].Id, ArenaLines.From[_foeStage], _count + 1, _behaviour == 0, _side == 1));
    }

    private void Wear(ArenaLine line, ArenaVariant variant, int level) => Try(new ArenaProvingHeroCommand(Game.Player, line.Id, variant.Id, level, _mark.Selected + 1,
        line == Hero.Line ? _upgrades[0].Selected : 0, line == Hero.Line ? _upgrades[1].Selected : 0));

    private void Try(Command command)
    {
        _answer.Text = "";
        // Shown anew whatever the world answers, so that a refused choice does not stay in its list.
        _shown = null;
        game.Ask(command);
    }

    /// <summary>The world said no.</summary>
    public void Refuse(string why)
    {
        _answer.Text = HangarText.Reason(why);
        _shown = null;
    }

    public override void _Process(double delta)
    {
        if (game.World.Arena is not { } arena)
            return;
        var there = Standing(game.World);
        _standing.Text = Lang.T("{0} on the field", there);
        (_free.Selected, _shield.Selected) = (Rules.Free ? 1 : 0, Rules.Shield ? 1 : 0);
        if (_shown != Hero)
            ShowHero(_shown = Hero);
    }

    /// <summary>How many machines beside the player's are on the ground.</summary>
    internal static int Standing(GameWorld world) => world.Battle!.Members.SelectMany(m => m).Count(p => p != Game.Me && world.HeroOf(p) is not null)
        + world.Arena!.Troops.Count(t => !t.Machine.IsDead) + (world.Arena.Boss is null ? 0 : 1);

    private void ShowHero(ArenaHero hero)
    {
        var (line, variant) = (hero.Line!, hero.Variant!);
        _lines.Selected = ArenaLines.All.ToList().IndexOf(line);
        _weapons.SetItems(line.Variants.Select(v => Lang.T(v.Name)), line.Variants.ToList().IndexOf(variant));
        _machine.SetItems(line.Stages.Select(s => HangarText.Name(s.Chassis)), hero.Stage);
        _level.Selected = hero.Level - 1;
        _mark.Selected = hero.WeaponMk - 1;
        for (var i = 0; i < 2; i++)
        {
            var pair = line.Upgrades[i];
            // One not come to yet keeps what was chosen for it, for when the machine grows.
            var chosen = Math.Max(0, i < hero.Stage ? hero.Choices[i] : Math.Min(1, _upgrades[i].Selected));
            _upgrades[i].SetItems(pair.Select(u => Lang.T(u.Name)), chosen);
            _upgradeTexts[i].Text = Lang.T(pair[chosen].About);
            _upgradeRows[i].Visible = i < hero.Stage;
        }
        _skills.Show(line, variant);
    }

    /// <summary>For automated checks: the mouse takes the next weapons, the next machine and sets one down.</summary>
    internal async Task ClickThrough()
    {
        foreach (var (control, share) in new (Control, float)[] { (_weapons, 0.95f), (_machine, 0.95f), (_setDown, 0.5f) })
        {
            var at = control.GetGlobalTransformWithCanvas() * (control.Size * new Vector2(share, 0.5f));
            GetViewport().PushInput(new InputEventMouseMotion { Position = at, GlobalPosition = at });
            foreach (var pressed in new[] { true, false })
                GetViewport().PushInput(new InputEventMouseButton { ButtonIndex = MouseButton.Left, Pressed = pressed, Position = at, GlobalPosition = at });
            await ToSignal(GetTree().CreateTimer(0.6), SceneTreeTimer.SignalName.Timeout);
            GD.Print($"arena proving: clicked, {Hero.Machine.Chassis} {Hero.Variant!.Id} level {Hero.Level}, {Standing(game.World)} on the field, answer '{_answer.Text}'");
        }
    }

    // Keys stay here while it is open; Esc and the key that opened it close it.
    public override void _UnhandledInput(InputEvent @event)
    {
        if (@event is not InputEventKey key)
            return;
        if (key is { Pressed: true, Echo: false } && (key.Keycode == Key.Escape || KeyMap.Is(key, KeyMap.Act.Hangar)))
            game.CloseHangar();
        GetViewport().SetInputAsHandled();
    }
}

public partial class Game
{
    /// <summary>Into the arena's proving ground, from the menu: the arena's map and what the player drove there last. Nothing done there is kept.</summary>
    public static void StartArenaProving(SceneTree tree)
    {
        if (!TestGate.Open)
            return;
        MatchRequest.Current = ArenaPage.ProvingRequest();
        LoadingScreen.Show(tree, Lang.T("Arena proving ground"), Lang.T("Every machine at once, nothing counts"));
    }

    /// <summary>The arena's shop in place of the panel; its own way out leads back to the field.</summary>
    internal void OpenShopFromProving()
    {
        CloseHangar();
        OpenHangar(shop: true);
    }

    /// <summary>
    /// For automated checks, on the arena's proving ground (MACHINES_ARENA=&lt;map&gt;,proving): MACHINES_ARENA_PROVING=&lt;folder&gt; opens the panel,
    /// clicks through it, tries abilities on targets, sets enemies down to fight, calls both bosses, opens the shop, takes a picture of each and ends.
    /// With "cores" after the folder it only fits a Grunt with modules and a core in the shop and throws its grenade.
    /// </summary>
    private async void ScriptArenaProving()
    {
        if (_provingScripted || World.Arena?.Proving is null || Watching || System.Environment.GetEnvironmentVariable("MACHINES_ARENA_PROVING") is not { Length: > 0 } folder)
            return;
        var fits = folder.EndsWith(",cores");
        folder = folder.Split(',')[0];
        _provingScripted = true;
        System.IO.Directory.CreateDirectory(folder);
        Ticked += () =>
        {
            foreach (var refused in World.Rejected)
                GD.Print($"arena proving: {refused.Command.GetType().Name} refused: {refused.Reason}");
        };
        async Task Picture(string name)
        {
            await ToSignal(RenderingServer.Singleton, RenderingServer.SignalName.FramePostDraw);
            GetViewport().GetTexture().GetImage().SavePng(System.IO.Path.Combine(folder, name + ".png"));
            var hero = World.HeroOf(Me);
            GD.Print($"arena proving: {name}: {World.ArenaHeroOf(Me)!.Machine.Chassis}, driven {_driven is not null}, life {hero?.HitPoints}/{hero?.MaxHitPoints}, "
                + $"{ArenaProvingPanel.Standing(World)} on the field, boss {World.Arena!.Fight?.Kind.Id}, panel {ProvingOpen}, hangar {HangarOpen}");
        }
        async Task Skill(int slot, float ahead)
        {
            if (World.HeroOf(Me) is { } hero)
                Issue(new ArenaSkillCommand(Player, slot, hero.Position + ahead * new System.Numerics.Vector2(MathF.Cos(hero.Facing), MathF.Sin(hero.Facing))));
            await Seconds(1);
        }
        await Seconds(3);
        if (fits)
        {
            Issue(new ArenaProvingHeroCommand(Player, "grunt", "bolter", 9, 3, 0, 0));
            await Seconds(1);
            PressHangarKey();
            await Seconds(0.5);
            OpenShopFromProving();
            await Seconds(1);
            foreach (var (id, at) in new[] { "optics", "capacitor", "projector", "penetrator", "fuelcell", "battleplate" }.Select((id, at) => (id, at)))
                Issue(new WiredBuyCommand(Player, id, WiredSlot.Module(at)));
            Issue(new WiredBuyCommand(Player, "grenadier"));
            await Seconds(1.5);
            await Picture("11-bestueckt");
            ((HangarPage)HangarShown!).ShowShelf(HangarShelf.Cores);
            await Seconds(1);
            await Picture("12-kerne");
            CloseHangar();
            Issue(new ArenaProvingGuestsCommand(Player, "reaper", "plasma", 9, 3, Still: true));
            await Seconds(1.5);
            await Skill(0, 20);
            await Seconds(0.6);
            await Picture("13-splitter");
            GD.Print($"arena proving: core {World.ArenaHeroOf(Me)!.Core}, gear {World.ArenaHeroOf(Me)!.Gear}, zones {string.Join(",", World.Arena!.Zones.Select(z => z.Kind))}");
            GetTree().Quit();
            return;
        }
        await Picture("01-start");
        PressHangarKey();
        await Seconds(0.8);
        await Picture("02-panel");
        await ((ArenaProvingPanel)_proving!).ClickThrough();
        await Picture("03-geklickt");
        PressHangarKey();
        await Seconds(0.5);
        Issue(new ArenaProvingClearCommand(Player));
        Issue(new ArenaProvingHeroCommand(Player, "knight", "plasma", 9, 3, 0, 0));
        await Seconds(1);
        Issue(new ArenaProvingGuestsCommand(Player, "reaper", "plasma", 9, 3, Still: true));
        await Seconds(1.5);
        await Picture("04-ziele");
        await Skill(1, 20);
        await Skill(2, 20);
        await Picture("05-strahl");
        await Seconds(3);
        await Skill(0, 20);
        await Skill(0, 20);
        await Picture("06-zweimal-brand");
        Issue(new ArenaProvingClearCommand(Player));
        await Seconds(1);
        Issue(new ArenaProvingGuestsCommand(Player, "grunt", "bolter", 9, 3, Still: false));
        Issue(new ArenaProvingTroopsCommand(Player, Still: false));
        await Seconds(8);
        await Picture("07-kampf");
        Issue(new ArenaProvingClearCommand(Player));
        await Seconds(1);
        foreach (var boss in ArenaBosses.All)
        {
            Issue(new ArenaProvingBossCommand(Player, boss.Id));
            await Seconds(4);
            await Picture("08-" + boss.Id);
            Issue(new ArenaProvingClearCommand(Player));
            await Seconds(1.5);
        }
        PressHangarKey();
        await Seconds(0.5);
        OpenShopFromProving();
        await Seconds(1.5);
        await Picture("09-laden");
        CloseHangar();
        await Seconds(0.5);
        await Picture("10-zurueck");
        GetTree().Quit();
    }
}
