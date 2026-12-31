using Godot;
using Machines.Import.Model;
using Machines.Sim;
using Machines.Sim.Combat;
using Machines.Sim.Survival;
using Machines.Sim.World;

namespace Machines.Game;

/// <summary>
/// The panel of the proving ground (user 2026-12-23), over the match with the hero in view between its two halves: on the
/// left the machine to drive and what is on it, on the right the machines to set down before it. Each choice goes to the
/// world at once as a command, and the panel shows what the world made of it.
/// </summary>
public partial class ProvingPanel(Game game, ClassicAssets assets) : Control, IProvingPanel
{
    private const float LeftWidth = 640, RightWidth = 480, NameWidth = 140;
    private static readonly int[] Counts = [1, 3, 5, 10];

    // What was last chosen stays for the next time the panel opens.
    private static int _foe, _count, _behaviour;

    private Theme _theme = null!;
    private Control _stage = null!, _halves = null!;
    private OptionButton _machines = null!;
    private VBoxContainer _slots = null!;
    private Label _load = null!, _answer = null!, _standing = null!;
    private ChipChoice _mark = null!, _shield = null!;
    private ChipButton _setDown = null!;
    private HeroLoadout? _shown;

    private WiredState State => game.World.Wired!.Heroes[Game.Me];

    public override void _Ready()
    {
        SetAnchorsAndOffsetsPreset(LayoutPreset.FullRect);
        MouseFilter = MouseFilterEnum.Stop;
        Theme = _theme = MenuTheme.Build();
        MenuSounds.Attach(this, assets.GameFolder);
        AddChild(_stage = new Control { MouseFilter = MouseFilterEnum.Ignore });
        var line = MenuPage.Line(0, Outfit(), MenuPage.Spring(), Foes());
        line.MouseFilter = MouseFilterEnum.Ignore;
        line.SetAnchorsAndOffsetsPreset(LayoutPreset.FullRect, margin: 24);
        _stage.AddChild(_halves = line);
        // A machine with more slots makes its half taller.
        line.MinimumSizeChanged += () => Callable.From(Fit).CallDeferred();
        Resized += Fit;
        Fit();
    }

    /// <summary>Laid out for a window as high as the menus' design height, and scaled to the real one, smaller where its width would not hold both halves.</summary>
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

    internal static ChipPanel Half(float width, VBoxContainer column)
    {
        var chip = new ChipPanel { Padding = 18, CustomMinimumSize = new Vector2(width, 0), SizeFlagsVertical = SizeFlags.ShrinkBegin };
        chip.AddChild(column);
        return chip;
    }

    private Control Outfit()
    {
        _machines = Drop(WiredProving.Machines.Select(c => HangarText.Name(c.Id)), 0, i =>
            Wear(WiredProving.Machines[i].Id, WiredProving.Outfit(WiredProving.Machines[i])));
        _mark = new ChipChoice(Enumerable.Range(1, WiredProving.MostMk).Select(mk => $"Mk {mk}"));
        _mark.ItemSelected += _ => Wear(State.Loadout.Chassis.Catalogue, Worn(State.Loadout));
        _slots = MenuPage.Column(8);
        _load = MenuTheme.Label("", 19, MenuTheme.Dim);
        _answer = MenuTheme.Paragraph("", 19, new Color(1, 0.55f, 0.35f));
        return Half(LeftWidth, MenuPage.Column(12,
            MenuTheme.Label(Lang.T("Your machine").ToUpperInvariant(), 28, MenuTheme.Bright),
            MenuPage.Setting(Lang.T("Machine"), _machines, NameWidth),
            MenuPage.Setting(Lang.T("Grade"), _mark, NameWidth),
            _slots, _load, _answer));
    }

    private Control Foes()
    {
        _foe = Math.Min(_foe, WiredProving.Foes.Count - 1);
        var machine = Drop(WiredProving.Foes.Select(k => $"{HangarText.Machine(k)}: {string.Join(", ", HangarText.Weapons(k))}"), _foe, i => _foe = i);
        var count = new ChipChoice(Counts.Select(c => c.ToString()), _count);
        count.ItemSelected += i => _count = i;
        var behaviour = new ChipChoice([Lang.T("Standing still"), Lang.T("Fighting")], _behaviour);
        behaviour.ItemSelected += i => _behaviour = i;
        _shield = new ChipChoice([Lang.T("Off"), Lang.T("On")], Shielded ? 1 : 0);
        _shield.ItemSelected += i => game.Ask(new WiredProvingShieldCommand(Game.Player, i == 1));
        _standing = MenuTheme.Label("", 19, MenuTheme.Dim);
        return Half(RightWidth, MenuPage.Column(12,
            MenuTheme.Label(Lang.T("Enemies").ToUpperInvariant(), 28, MenuTheme.Bright),
            machine,
            MenuPage.Setting(Lang.T("How many"), count, NameWidth),
            MenuPage.Setting(Lang.T("Behaviour"), behaviour, NameWidth),
            _setDown = MenuPage.Button("Set down before me", () => game.Ask(new WiredProvingFoesCommand(Game.Player, WiredProving.Foes[_foe], Counts[_count], _behaviour == 0)), 56, 22),
            MenuPage.Button("Remove all", () => game.Ask(new WiredProvingClearCommand(Game.Player)), 46, 19),
            _standing,
            MenuPage.Setting(Lang.T("Invulnerable"), _shield, NameWidth),
            MenuPage.Button("Back to the field", game.CloseHangar, 64, 24)));
    }

    private bool Shielded => game.World.Time < State.InvulnerableUntil;

    /// <summary>A list that opens on a click, with one of its entries chosen.</summary>
    internal static OptionButton Drop(IEnumerable<string> entries, int selected, Action<int> chosen)
    {
        var drop = new OptionButton { ClipText = true, FitToLongestItem = false, CustomMinimumSize = new Vector2(0, 42), SizeFlagsHorizontal = SizeFlags.ExpandFill, Alignment = HorizontalAlignment.Left };
        drop.AddThemeFontSizeOverride("font_size", 20);
        foreach (var entry in entries)
            drop.AddItem(entry);
        drop.Selected = selected;
        drop.ItemSelected += index => chosen((int)index);
        return drop;
    }

    /// <summary>What a loadout wears, as an outfit asks for it.</summary>
    private static List<WiredStartItem> Worn(HeroLoadout loadout)
    {
        var chassis = loadout.ChassisEntry;
        var worn = new List<WiredStartItem>();
        foreach (var slot in chassis.Slots.Where(s => s.Fixed is null))
        {
            if (loadout.Weapon(slot.Mounting) is { } weapon)
                worn.Add(new WiredStartItem(weapon.Catalogue, WiredSlot.Weapon(slot.Mounting), loadout.Battery(slot.Mounting).Count));
        }
        worn.AddRange(loadout.Modules.Select((m, i) => m is null ? null : new WiredStartItem(m.Catalogue, WiredSlot.Module(i))).OfType<WiredStartItem>());
        worn.AddRange(loadout.Abilities.Select((a, i) => a is null ? null : new WiredStartItem(a.Catalogue, WiredSlot.Ability(i))).OfType<WiredStartItem>());
        return worn;
    }

    private void Wear(string chassis, IReadOnlyList<WiredStartItem> items)
    {
        _answer.Text = "";
        // Shown anew whatever the world answers, so that a refused choice does not stay in its list.
        _shown = null;
        game.Ask(new WiredProvingOutfitCommand(Game.Player, chassis, items, _mark.Selected + 1));
    }

    /// <summary>The same outfit with one slot holding something else, or nothing.</summary>
    private void Put(WiredSlot slot, string? catalogue, int count = 1)
    {
        var items = Worn(State.Loadout).Where(i => i.Slot != slot).ToList();
        if (catalogue is not null)
            items.Add(new WiredStartItem(catalogue, slot, count));
        Wear(State.Loadout.Chassis.Catalogue, items);
    }

    /// <summary>The world said no.</summary>
    public void Refuse(string why)
    {
        _answer.Text = HangarText.Reason(why);
        _shown = null;
    }

    public override void _Process(double delta)
    {
        if (game.World.Wired is not { } run)
            return;
        _standing.Text = Lang.T("{0} on the field", run.EnemiesLeft);
        if (_shown != State.Loadout)
            ShowOutfit(_shown = State.Loadout);
    }

    private void ShowOutfit(HeroLoadout loadout)
    {
        var chassis = loadout.ChassisEntry;
        if (loadout.Weapons.OfType<WiredItem>().Concat(loadout.Modules.OfType<WiredItem>()).ToList() is { Count: > 0 } graded)
            _mark.Selected = graded.Max(i => i.Mk) - 1;
        _machines.Selected = WiredProving.Machines.ToList().FindIndex(c => c.Id == chassis.Id);
        foreach (var old in _slots.GetChildren())
        {
            _slots.RemoveChild(old);
            old.QueueFree();
        }
        foreach (var slot in chassis.Slots)
        {
            var name = HangarText.Side(slot.Mounting);
            if (slot.Fixed is { } part)
                _slots.AddChild(MenuPage.Setting(name, MenuTheme.Label(HangarText.Name(part), 20, MenuTheme.Dim), NameWidth));
            else
                _slots.AddChild(MenuPage.Setting(name, Weapon(chassis, slot, loadout), NameWidth));
        }
        for (var i = 0; i < chassis.Modules; i++)
            _slots.AddChild(MenuPage.Setting(Lang.T("Module {0}", i + 1), Goods(WiredSlot.Module(i), WiredCatalogue.Modules.Select(m => m.Id).ToList(), loadout), NameWidth));
        for (var i = 0; i < WiredBalance.AbilitySlots; i++)
            _slots.AddChild(MenuPage.Setting(Lang.T("Ability {0}", i + 1), Goods(WiredSlot.Ability(i), WiredCatalogue.Abilities.Select(a => a.Id).ToList(), loadout), NameWidth));
        var build = HeroBuild.Resolve(game.World.Data, loadout);
        _load.Text = $"{HangarText.Word("Load")} {build.Load} / {build.LoadCapacity}   ·   {Lang.T("Power")} {build.PowerDraw} / {build.PowerSupply}";
    }

    /// <summary>A slot's weapon and, where the slot carries a battery of it, how many.</summary>
    private Control Weapon(WiredChassis chassis, ChassisSlot slot, HeroLoadout loadout)
    {
        var at = WiredSlot.Weapon(slot.Mounting);
        var fitting = WiredCatalogue.Weapons.Where(w => WiredCatalogue.WhyNotFit(chassis, slot.Mounting, w) is null).Select(w => w.Id).ToList();
        var drop = Goods(at, fitting, loadout);
        if (loadout.Weapon(slot.Mounting) is not { } worn || WiredCatalogue.Copies(chassis, at, worn.Catalogue, int.MaxValue) is not (> 1 and var most))
            return drop;
        var copies = new ChipChoice(Enumerable.Range(1, most).Select(n => $"x{n}"), loadout.Battery(slot.Mounting).Count - 1) { CustomMinimumSize = new Vector2(110, 42), FontSize = 20 };
        copies.ItemSelected += i => Put(at, worn.Catalogue, i + 1);
        return MenuPage.Line(8, drop, copies);
    }

    private OptionButton Goods(WiredSlot slot, List<string> goods, HeroLoadout loadout) =>
        Drop([Lang.T("Empty"), .. goods.Select(HangarText.Name)], loadout.At(slot) is { } worn ? goods.IndexOf(worn.Catalogue) + 1 : 0,
            i => Put(slot, i == 0 ? null : goods[i - 1]));

    /// <summary>For automated checks: the mouse sets foes down, raises the grade and opens the list of machines.</summary>
    internal async Task ClickThrough()
    {
        foreach (var (control, share) in new (Control, float)[] { (_setDown, 0.5f), (_mark, 0.95f), (_shield, 0.95f), (_machines, 0.5f) })
        {
            var at = control.GetGlobalTransformWithCanvas() * (control.Size * new Vector2(share, 0.5f));
            GetViewport().PushInput(new InputEventMouseMotion { Position = at, GlobalPosition = at });
            foreach (var pressed in new[] { true, false })
                GetViewport().PushInput(new InputEventMouseButton { ButtonIndex = MouseButton.Left, Pressed = pressed, Position = at, GlobalPosition = at });
            await ToSignal(GetTree().CreateTimer(0.4), SceneTreeTimer.SignalName.Timeout);
            GD.Print($"proving: clicked, {game.World.Wired!.Foes.Count} foes, shield {Shielded}, {game.RunReport[..120]} grade {State.Loadout.Weapons.OfType<WiredItem>().FirstOrDefault()?.Mk}, list open {_machines.GetPopup().Visible}");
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
    /// <summary>Where the proving ground lies: open, even ground.</summary>
    private const string ProvingArena = "m_desert";

    private Control? _proving;
    private bool _provingScripted;

    /// <summary>Whether the proving ground's panel is up.</summary>
    public bool ProvingOpen => _proving is not null && IsInstanceValid(_proving);

    /// <summary>The panel's commands.</summary>
    internal void Ask(Command command) => Issue(command);

    /// <summary>
    /// Into the proving ground, from the menu: the hero in the name and colours the player gave it last. The profile is only
    /// read; nothing done there is written to it.
    /// </summary>
    public static void StartProving(SceneTree tree)
    {
        if (!TestGate.Open)
            return;
        var last = WiredProfile.Load().LastHero;
        var slots = Paths.Data.LoadScenario(ProvingArena).Races.Select(r => r.Race).ToList();
        var starts = StartPositions.Assign(slots, slots.Count, last?.Colour ?? Race.Red, random: false, new Random());
        var options = new WiredOptions { Arena = ProvingArena, Proving = true, HeroName = last?.Name ?? "" };
        if (last is not null)
            options = options with { Paint = last.Paint };
        MatchRequest.Current = new MatchRequest(ProvingArena, ProvingArena, starts, new MatchOptions { Wired = options, FogOfWar = false });
        LoadingScreen.Show(tree, Lang.T("Proving ground"), Lang.T("Everything free, nothing counts"));
    }

    /// <summary>Puts the panel up over the match, which goes on behind it.</summary>
    private void OpenProving()
    {
        if (HangarOpen || Watching || MatchOver)
            return;
        if (Paused)
        {
            RunRefused(HangarText.Reason("not while the game is paused"));
            return;
        }
        EndBand();
        _rightPress = null;
        _rig.Drag = Vector2I.Zero;
        var layer = new CanvasLayer { Layer = 10, Name = "Proving" };
        AddChild(layer);
        layer.AddChild(_proving = World.Arena is not null ? new ArenaProvingPanel(this, _assets) : new ProvingPanel(this, _assets));
        _rig.Active = false;
        Input.MouseMode = Input.MouseModeEnum.Visible;
    }

    /// <summary>
    /// For automated checks, on the proving ground (MACHINES_PROVING=1 with MACHINES_MAP): MACHINES_PROVING_SCRIPT=
    /// &lt;chassis&gt;,&lt;mk&gt;[,&lt;part of a foe's combo or type&gt;,&lt;count&gt;,still|fight][,shield][,open][,click][,close][,away][,bare][,build][,punch][,missile][,shelter][,front] puts the hero into the machine in its own
    /// outfit, gets into it (without its weapons: bare), raises every tower it can around it (build), punches or fires its left weapon, sends two Grunts into the bunker (shelter), looks at it all from ahead (front), sets the foes down and opens the panel by its key.
    /// </summary>
    private async void ScriptProving()
    {
        if (_provingScripted || !World.Proving || Watching || System.Environment.GetEnvironmentVariable("MACHINES_PROVING_SCRIPT") is not { Length: > 0 } script)
            return;
        _provingScripted = true;
        var words = script.Split(',');
        Ticked += () =>
        {
            foreach (var refused in World.Rejected)
                GD.PrintErr($"proving: {refused.Command.GetType().Name} refused: {refused.Reason}");
        };
        await Seconds(2);
        if (World.HeroOf(Me) is not { } hero)
            return;
        // Away from the pod, whose wall brings the chase camera in.
        if (words.Contains("away"))
            hero.Position += new System.Numerics.Vector2(MathF.Cos(hero.Facing), MathF.Sin(hero.Facing)) * 45;
        Select([hero.Id]);
        EnterFirstPerson();
        if (words.Contains("shield"))
            Issue(new WiredProvingShieldCommand(Player, true));
        var outfit = WiredProving.Outfit(WiredCatalogue.FindChassis(words[0])!);
        if (words.Contains("bare"))
            outfit = [.. outfit.Where(i => WiredCatalogue.FindWeapon(i.Catalogue) is null)];
        Issue(new WiredProvingOutfitCommand(Player, words[0], outfit, int.Parse(words[1])));
        await Seconds(0.5);
        if (words.Length > 4 && words[4] is "still" or "fight")
            Issue(new WiredProvingFoesCommand(Player, WiredProving.Foes.First(k => $"{k.Type} {k.SubType} {k.HardwareLevel} {k.WeaponCombo}".Contains(words[2])), int.Parse(words[3]), words[4] == "still"));
        await Seconds(1);
        if (words.Contains("open"))
            PressHangarKey();
        await Seconds(0.5);
        if (words.Contains("click") && ProvingOpen)
            await ((ProvingPanel)_proving!).ClickThrough();
        if (words.Contains("close"))
        {
            PressHangarKey();
            await Seconds(0.3);
            await StillDrives();
        }
        if (words.Contains("build"))
            foreach (var tower in World.TowersFor(World.Wired!.Heroes[Me].Build(World.Data).Chassis))
            {
                var here = World.HeroOf(Me)!;
                var turn = (int)(here.Facing * 180 / MathF.PI);
                var spot = Enumerable.Range(0, 120).Select(i => (Reach: 15 + i / 24 * 1.5f, Way: here.Facing + (i % 24 + 1) / 2 * (i % 2 * 2 - 1) * MathF.Tau / 24))
                    .Select(p => here.Position + p.Reach * new System.Numerics.Vector2(MathF.Cos(p.Way), MathF.Sin(p.Way)))
                    .Cast<System.Numerics.Vector2?>().FirstOrDefault(p => World.WhyNoTower(World.Wired!.Heroes[Me], tower.Id, p!.Value, turn) is null);
                GD.Print($"proving: {tower.Id} at {spot - here.Position}");
                if (spot is { } site)
                    Issue(new WiredTowerCommand(Player, tower.Id, site, turn));
                await Seconds(0.5);
            }
        if (words.Contains("front") && World.HeroOf(Me) is { } model)
        {
            var ahead = ActorView.World(model.Position + 46 * new System.Numerics.Vector2(MathF.Cos(model.Facing - 0.35f), MathF.Sin(model.Facing - 0.35f)));
            var camera = new Camera3D { Fov = 50 };
            AddChild(camera);
            camera.LookAtFromPosition(ahead + Vector3.Up * 20, ActorView.World(model.Position) + Vector3.Up * 3);
            Ticked += () => camera.MakeCurrent();
            GetTree().ProcessFrame += camera.MakeCurrent;
        }
        if (words.Contains("shelter"))
        {
            while (World.Constructions.FirstOrDefault(c => c.IsType(WiredTower.ShelterType, WiredTower.Bunker)) is not { Complete: true })
                await Seconds(0.5);
            var bunker = World.Constructions.First(c => c.IsType(WiredTower.ShelterType, WiredTower.Bunker));
            var way = System.Numerics.Vector2.Normalize(bunker.EntranceOutside!.Value - bunker.Position);
            var grunts = Enumerable.Range(1, 2).Select(i => World.AddMachine(Player, bunker.EntranceOutside.Value + way * 7 * i, "AGGRESSOR", "GRUNT", 1, "R_BOLTER").Id).ToList();
            Issue(new EnterGarrisonCommand(Player, grunts, bunker.Id));
            for (var i = 0; i < 12; i++)
            {
                await Seconds(1);
                // Pictures of its own while they are in the doorway.
                if (i is 2 or 3 or 4 && System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT") is { Length: > 0 } picture)
                    GetViewport().GetTexture().GetImage().SavePng(picture.Replace(".png", $"-{i}.png"));
                GD.Print($"proving: {string.Join(", ", grunts.Select(id => World.Find<Machine>(id) is { } g ? $"{g.Inside} {g.Position - bunker.Position}" : "gone"))}");
            }
        }
        if (words.Contains("punch"))
            _hands.Press(Mounting.Top, Time.GetTicksMsec() / 1000.0);
        if (words.Contains("missile"))
            _hands.Press(Mounting.Left, Time.GetTicksMsec() / 1000.0);
        GD.Print($"proving: {RunReport}, panel {ProvingOpen}, shield {World.Time < World.Wired!.Heroes[Me].InvulnerableUntil}");
    }
}
