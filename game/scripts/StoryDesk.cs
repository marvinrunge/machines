using Godot;
using Machines.Import.Model;
using Machines.Sim;
using Machines.Sim.Combat;
using Machines.Sim.Story;
using Machines.Sim.Survival;
using Machines.Sim.World;

namespace Machines.Game;

/// <summary>
/// The story's hangar (act 1's pod, scene 3) on the hangar's screen: one hero of the trio at a time (<see cref="Seat"/>, the
/// bar's buttons switch between L-7, Ike and Bob as far as this player may fit them out), its chassis and weapons taken from
/// the parts the trio owns (<see cref="StoryParts"/>: the pod's stock and what the story kept), its modules and abilities
/// too, each found out there (none is bought). No shop or research: the shelves hold what nobody wears; a chassis put on for
/// the first time costs BMU (<see cref="StoryParts.Price"/>). Everything done here is a <see cref="StoryRefitCommand"/> for the whole
/// hero, which the world checks (<see cref="GameWorld.WhyNotStoryRefit"/>) and the screen sees land by the loadout changing.
/// </summary>
public sealed class StoryDesk(Game game, ClassicAssets assets) : HangarDesk
{
    private GameWorld World => game.World;

    /// <summary>The hero on the bench: the player's own at first.</summary>
    public PlayerId Seat { get; set; } = Game.Me;

    /// <summary>The heroes this player may fit out, in seat order.</summary>
    public IReadOnlyList<PlayerId> Seats => World.StoryRefitSeats(Game.Me);

    private WiredState State => World.Wired!.Heroes[Seat];

    public override GameData Data => World.Data;

    public override ClassicAssets Assets => assets;

    public override Race Look => Game.Look(Game.Player);

    public override HeroLoadout Loadout => State.Loadout;

    /// <summary>The trio's BMU, which pay for a chassis put on for the first time (<see cref="StoryParts.Price"/>).</summary>
    public override int Bank => World.Story is { } run && GameWorld.ScrapCounts(run) ? (int)run.Scrap : 0;

    public override string BankText => World.Story is { } run && GameWorld.ScrapCounts(run) ? $"{Bank} BMU" : "";

    public override string Title => "Pod";

    public override string Hint => "Right click takes off.";

    public override IReadOnlyList<HangarShelf> Shelves => [HangarShelf.Chassis, HangarShelf.Weapons, HangarShelf.Modules, HangarShelf.Abilities];

    public override HangarShelf FirstShelf => HangarShelf.Chassis;

    public override bool HasTree => false;

    /// <summary>The heroes wear chassis, weapons, modules and abilities here: no chips.</summary>
    public override bool HasSlot(WiredSlot slot, WiredChassis chassis) => slot.Kind != WiredSlotKind.Chip;

    public override (string None, string How)? Empty(HangarShelf shelf) => shelf switch
    {
        HangarShelf.Weapons => ("No weapons in the pod.", "What the trio finds out there and takes off waits here."),
        HangarShelf.Modules => ("No modules found yet.", "Modules are not bought: the trio finds them out there."),
        HangarShelf.Abilities => ("No abilities found yet.", "Abilities are not bought: the trio finds them out there."),
        _ => ("No other chassis.", "What the trio finds out there and takes off waits here."),
    };

    // Another hero's refit changes what lies on the shelves, and so do the bench's hero and the trio's BMU.
    public override int Stamp
    {
        get
        {
            var hash = new HashCode();
            hash.Add(Seat);
            if (World.Story is { } run)
            {
                foreach (var (part, count) in StoryParts.Free(World, run))
                    hash.Add((part, count));
                // The BMU, which say what a chassis costs and whether there is enough.
                hash.Add((int)run.Scrap);
            }
            return hash.ToHashCode();
        }
    }

    /// <summary>What nobody of the trio wears, a card for each one there is; chassis the hero cannot wear say why.</summary>
    public override IEnumerable<HangarGood> Goods(WiredKind kind)
    {
        if (World.Story is not { } run || StoryParts.Part(kind, "") is not { } prefix)
            return [];
        var seat = run.Seats.IndexOf(Seat);
        var goods = new List<HangarGood>();
        foreach (var (part, count) in StoryParts.Free(World, run).Where(p => p.Key.StartsWith(prefix, StringComparison.Ordinal)))
        {
            var id = part[prefix.Length..];
            if (WiredCatalogue.KindOf(id) != kind)
                continue;
            var locked = kind == WiredKind.Chassis ? StoryParts.WhyNotSeat(seat, WiredCatalogue.FindChassis(id)!) : null;
            // A chassis not paid for yet shows what putting it on costs.
            int? price = kind == WiredKind.Chassis && GameWorld.ScrapCounts(run) && StoryParts.Price(run, id, Loadout.Chassis.Catalogue) is > 0 and var cost ? cost : null;
            for (var i = 0; i < count; i++)
                goods.Add(new HangarGood(new WiredItem(-1000 - goods.Count, kind, id), price, Locked: locked is null ? null : HangarText.Reason(locked)));
        }
        return goods.OrderBy(g => g.Locked is null ? 0 : 1);
    }

    public override IEnumerable<HangarGood> Tree() => [];

    public override bool Reached(string chassis) => false;

    /// <summary>
    /// The hero as the bench has it: its chassis, the weapon on each mounting (Left, Right, Top), what is in each module and
    /// ability slot.
    /// </summary>
    private sealed record Hero(string Chassis, string?[] Weapons, string?[] Modules, string?[] Abilities);

    private Hero Now() => new(Loadout.Chassis.Catalogue, Enum.GetValues<Mounting>().Select(m => Loadout.Weapon(m)?.Catalogue).ToArray(),
        Loadout.Modules.Select(m => m?.Catalogue).ToArray(), Loadout.Abilities.Select(a => a?.Catalogue).ToArray());

    private StoryRefitCommand Command(Hero hero) =>
        new(Game.Player, Seat, hero.Chassis, hero.Weapons[(int)Mounting.Left], hero.Weapons[(int)Mounting.Right], hero.Weapons[(int)Mounting.Top],
            string.Join(',', hero.Modules.Select(m => m ?? "")), string.Join(',', hero.Abilities.Select(a => a ?? "")));

    private string? Why(Hero hero) => World.WhyNotStoryRefit(Game.Me, Command(hero));

    private string? Send(Hero hero)
    {
        if (Why(hero) is { } why)
            return why;
        game.Issue(Command(hero));
        return null;
    }

    /// <summary>The places of a kind of slot on the bench's hero.</summary>
    private static string?[]? Places(Hero hero, WiredSlotKind kind) => kind switch
    {
        WiredSlotKind.Weapon => hero.Weapons,
        WiredSlotKind.Module => hero.Modules,
        WiredSlotKind.Ability => hero.Abilities,
        _ => null,
    };

    /// <summary>The hero with a good on a slot: one worn elsewhere on the hero moves there.</summary>
    private Hero? With(HangarGood good, WiredSlot slot)
    {
        if (good.Item.Kind != slot.Takes)
            return null;
        var hero = Now();
        if (Places(hero, slot.Kind) is not { } places || slot.Index >= places.Length)
            return null;
        if (Loadout.SlotOf(good.Item.Id) is { } from && from.Kind == slot.Kind)
            places[from.Index] = null;
        places[slot.Index] = good.Item.Catalogue;
        return hero;
    }

    /// <summary>
    /// The hero on another chassis: each weapon stays on its mounting or finds another that takes it, the modules as far as
    /// it has slots for them (HeroLoadout.OnChassis).
    /// </summary>
    private Hero On(string chassis)
    {
        var probe = Loadout.OnChassis(new WiredItem(-1, WiredKind.Chassis, chassis));
        return new(chassis, Enum.GetValues<Mounting>().Select(m => probe.Weapon(m)?.Catalogue).ToArray(),
            probe.Modules.Select(m => m?.Catalogue).ToArray(), probe.Abilities.Select(a => a?.Catalogue).ToArray());
    }

    public override string? WhyNot(HangarGood good, WiredSlot slot, bool replace = false)
    {
        if (good.Locked is { } locked)
            return locked;
        if (Loadout.WhyNotFit(good.Item, slot) is { } misfit)
            return misfit;
        if (Loadout.At(slot) is { } there && there.Catalogue == good.Item.Catalogue)
            return "the hero wears that already";
        return With(good, slot) is { } hero ? Why(hero) : "that does not go into this slot";
    }

    public override string? WhyNotWear(HangarGood chassis) => chassis.Locked ?? (chassis.Item.Catalogue == Loadout.Chassis.Catalogue
        ? "the hero is on that chassis" : Why(On(chassis.Item.Catalogue)));

    public override string? Put(HangarGood good, WiredSlot slot, bool replace = false) =>
        WhyNot(good, slot, replace) ?? Send(With(good, slot)!);

    public override string? TakeOff(WiredItem item)
    {
        var hero = Now();
        if (Loadout.SlotOf(item.Id) is not { } slot || Places(hero, slot.Kind) is not { } places)
            return "that is not on the hero";
        places[slot.Index] = null;
        return Send(hero);
    }

    /// <summary>A mounting carries one weapon here: the pod has no batteries.</summary>
    public override int? CopyPrice(WiredSlot slot) => null;

    public override string? WhyNoCopy(WiredSlot slot) => "one weapon to a mounting here";

    public override string? BuyCopy(WiredSlot slot) => WhyNoCopy(slot);

    public override string? Wear(HangarGood chassis) => WhyNotWear(chassis) ?? Send(On(chassis.Item.Catalogue));

    public override bool IsSpare(HangarGood good) => false;

    public override string? GiveBack(HangarGood good) => "that stays in the pod";

    /// <summary>A hero's name as the trio calls it: L-7, Ike and Bob (<see cref="StoryReadout.NameOf"/>).</summary>
    public string Name(PlayerId seat) => World.Story is { } run && run.Seats.IndexOf(seat) > 0 ? StoryReadout.NameOf(run, seat) : StoryReadout.LocatorName;
}

/// <summary>
/// The story's hangar over the match (<see cref="StoryDesk"/>): the hangar's screen on a stage of its own, the world going
/// on behind it, and at its foot the heroes to switch between and Done. It goes when the chapter ends.
/// </summary>
public partial class StoryHangarHost(Game game, ClassicAssets assets) : Control
{
    private HangarPage _page = null!;
    private StoryDesk _desk = null!;
    private Label _bench = null!;
    private readonly Dictionary<PlayerId, ChipButton> _seats = [];

    public StoryDesk Desk => _desk;

    public HangarPage Page => _page;

    public override void _Ready()
    {
        SetAnchorsAndOffsetsPreset(LayoutPreset.FullRect);
        MouseFilter = MouseFilterEnum.Stop;
        var stage = new MenuStage();
        AddChild(stage);
        MenuSounds.Attach(this, assets.GameFolder);
        _desk = new StoryDesk(game, assets);
        stage.Show(_page = new HangarPage(_desk, game.CloseHangar, null, Bar));
        ShowSeat();
    }

    /// <summary>The foot: whom the bench has, a button for each hero this player may fit out, and Done.</summary>
    private Control Bar(HangarPage page)
    {
        var chip = new ChipPanel { Padding = 8 };
        var row = MenuPage.Line(22);
        _bench = MenuTheme.Label("", 30, MenuTheme.Bright);
        _bench.SizeFlagsHorizontal = SizeFlags.ExpandFill;
        _bench.SizeFlagsVertical = SizeFlags.ShrinkCenter;
        row.AddChild(_bench);
        foreach (var seat in _desk.Seats)
        {
            var button = MenuPage.Button(_desk.Name(seat), () => Switch(seat), 60, 24);
            button.Text = _desk.Name(seat).ToUpperInvariant();
            button.CustomMinimumSize = new Vector2(190, 60);
            button.SizeFlagsVertical = SizeFlags.ShrinkCenter;
            row.AddChild(_seats[seat] = button);
        }
        var done = MenuPage.Button("Done", page.Back, 60, 24);
        done.CustomMinimumSize = new Vector2(220, 60);
        done.SizeFlagsVertical = SizeFlags.ShrinkCenter;
        row.AddChild(done);
        chip.AddChild(row);
        return chip;
    }

    /// <summary>Another hero onto the bench: the screen fills anew from its loadout.</summary>
    public void Switch(PlayerId seat)
    {
        if (!_desk.Seats.Contains(seat) || seat == _desk.Seat)
            return;
        _desk.Seat = seat;
        MenuSounds.Gui("listclik.wav");
        ShowSeat();
    }

    private void ShowSeat()
    {
        _bench.Text = Lang.T("Fitting out: {0}", _desk.Name(_desk.Seat));
        foreach (var (seat, button) in _seats)
            button.Disabled = seat == _desk.Seat;
    }

    /// <summary>The world said no.</summary>
    public void Refuse(string why) => _page.Refuse(why);

    // Keys stay here while it is open, as they do over a run: Esc goes back by the stage, and the hangar's own key closes it too.
    public override void _UnhandledInput(InputEvent @event)
    {
        if (@event is not InputEventKey key)
            return;
        if (key is { Pressed: true, Echo: false } && KeyMap.Is(key, KeyMap.Act.Hangar))
            _page.Back();
        GetViewport().SetInputAsHandled();
    }
}
