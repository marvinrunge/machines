using Machines.Import.Model;
using Machines.Sim;
using Machines.Sim.Combat;
using Machines.Sim.Survival;
using Machines.Sim.World;

namespace Machines.Game;

/// <summary>
/// The arena's desks on the hangar's screen: the machine to choose before the match (<see cref="ArenaDraftDesk"/>) and the shop at
/// the own core during it (<see cref="ArenaShopDesk"/>). What a loadout comes to is the arena's own sum, not Wired's
/// (<see cref="ArenaForm"/>). Arena is the remake's own addition.
/// </summary>
public abstract class ArenaDesk : HangarDesk
{
    protected abstract WiredState State { get; }

    public override HeroLoadout Loadout => State.Loadout;

    public override bool HasTree => false;

    public override string PriceText(int amount) => Lang.T("{0} Cr", amount);

    public override string BankText => PriceText(Bank);

    public override HeroBuild Build(HeroLoadout loadout) => State.Resolve(Data, loadout);

    /// <summary>What the hero is as the arena has it, on a chassis the desk shows.</summary>
    protected abstract ArenaMachine? Machine(string chassis);

    /// <summary>The arena's machines carry and supply what the arena says, not the tree of Wired.</summary>
    public override string Facts(WiredChassis chassis) =>
        HangarText.Plate(Machine(chassis.Id) is { } machine ? chassis with { Load = machine.Load, Power = machine.Power, Modules = Places ?? chassis.Modules } : chassis);

    /// <summary>The places for modules, where the arena gives every machine as many; null where they are its chassis'.</summary>
    protected virtual int? Places => null;

    /// <summary>A hero of a line has one place for an ability it buys: its own three have their keys.</summary>
    protected static bool OneAbility(WiredSlot slot) => slot.Kind != WiredSlotKind.Ability || slot.Index == 0;

    public override IEnumerable<HangarGood> Tree() => [];

    public override bool Reached(string chassis) => false;

    /// <summary>What a machine of the arena is good at, in the player's language (de.po has it under the context arena).</summary>
    public static string Role(ArenaLine line) => Godot.TranslationServer.Translate(line.Role, "arena");

    /// <summary>An ability in a line: its name and how long it waits; the anchor, which has no wait, by its name alone.</summary>
    public static string Named(ArenaSkill skill) => skill.Wait > 0 ? $"{Lang.T(skill.Name)}  ·  {(int)skill.Wait} s" : Lang.T(skill.Name);
}

/// <summary>
/// The line for the next arena on the hangar's turntable: seven to choose from, each with its weapons to choose, and a look at what
/// it grows into. Its paint is the player's to change.
/// </summary>
public sealed class ArenaDraftDesk(GameData data, ClassicAssets assets) : ArenaDesk
{
    private const string Later = "its weapons are its line's";

    private int _stage;
    private WiredState _state = Draft(data, ArenaSettings.Line, ArenaSettings.Variant, 0);

    protected override WiredState State => _state;

    protected override int? Places => ArenaCores.ModulePlaces;

    public override HeroLoadout Loadout => Placed(State.Loadout);

    private static HeroLoadout Placed(HeroLoadout loadout) => loadout.OnChassis(loadout.Chassis, ArenaCores.ModulePlaces);

    protected override ArenaMachine? Machine(string chassis) => Row(chassis) is var (line, stage) ? ArenaLines.Machine(line, Armed(line), stage) : null;

    /// <summary>The stage of the line on show; the match always begins with the first.</summary>
    public int Stage
    {
        get => _stage;
        set
        {
            _stage = value;
            Redraft();
        }
    }

    /// <summary>What the line is armed with.</summary>
    public ArenaVariant Variant
    {
        get => ArenaSettings.Variant;
        set
        {
            ArenaSettings.Variant = value;
            Redraft();
        }
    }

    private void Redraft() => _state = Draft(data, ArenaSettings.Line, ArenaSettings.Variant, _stage);

    private static ArenaVariant Armed(ArenaLine line) => line == ArenaSettings.Line ? ArenaSettings.Variant : line.Variants[0];

    /// <summary>Which line's which stage a chassis is.</summary>
    private static (ArenaLine Line, int Stage)? Row(string chassis) =>
        ArenaLines.Of(chassis) is { } line ? (line, line.Stages.Select(s => s.Chassis).ToList().IndexOf(chassis)) : null;

    public override GameData Data => data;

    public override ClassicAssets Assets => assets;

    public override Race Look => ArenaSettings.Colour;

    public override HeroPaint? Paint
    {
        get => ArenaSettings.Paint;
        set => ArenaSettings.Paint = value;
    }

    public override bool Paints => true;

    public override bool TeamColour => true;

    public override int Bank => 0;

    public override string BankText => "";

    public override string Title => "Machines";

    public override string Hint => "The weapons stay for the whole match.";

    public override bool HasSlot(WiredSlot slot, WiredChassis chassis) => OneAbility(slot);

    public override IReadOnlyList<HangarShelf> Shelves => [HangarShelf.Chassis];

    public override HangarShelf FirstShelf => HangarShelf.Chassis;

    /// <summary>A hero's state at a stage of its line, as the match sets it down there.</summary>
    private static WiredState Draft(GameData data, ArenaLine line, ArenaVariant variant, int stage) =>
        WiredState.ForBattle(data, Race.Red, new BattleHero(Race.Red, "", line.Stages[stage].Chassis,
            [.. variant.Kits[stage].Select(k => new BattleItem(k.Weapon, WiredSlot.Weapon(k.Mounting), 1, k.Copies))]), 1);

    public override HeroBuild Build(HeroLoadout loadout)
    {
        var (line, stage) = Row(loadout.Chassis.Catalogue) ?? (ArenaSettings.Line, _stage);
        return new ArenaForm(ArenaLines.Machine(line, Armed(line), stage), ArenaLines.From[stage]).Resolve(data, loadout);
    }

    public override IEnumerable<HangarGood> Goods(WiredKind kind) => kind != WiredKind.Chassis ? [] : ArenaLines.All.Select((line, at) =>
    {
        var worn = line == ArenaSettings.Line;
        return new HangarGood(worn && _stage == 0 ? Loadout.Chassis : new WiredItem(-100 - at, WiredKind.Chassis, line.Chassis)) { Step = worn ? ChassisStep.Worn : ChassisStep.Owned };
    });

    public override string? Pointing(HangarGood good, bool onTree) => ArenaLines.Of(good.Item.Catalogue) is { } line ? Lang.T(line.About) : null;

    public override string? WhyNot(HangarGood good, WiredSlot slot, bool replace = false) => Later;

    public override string? WhyNotWear(HangarGood chassis) => null;

    /// <summary>One click chooses: a machine only shown would leave the way in starting on another.</summary>
    public override bool WearsAtOnce => true;

    public override string? Put(HangarGood good, WiredSlot slot, bool replace = false) => Later;

    public override string? TakeOff(WiredItem item) => Later;

    public override int? CopyPrice(WiredSlot slot) => null;

    public override string? WhyNoCopy(WiredSlot slot) => Later;

    public override string? BuyCopy(WiredSlot slot) => Later;

    public override string? Wear(HangarGood chassis)
    {
        ArenaSettings.Machine = chassis.Item.Catalogue;
        _stage = 0;
        Redraft();
        return null;
    }

    /// <summary>On another machine: its own weapons, whatever the last one had.</summary>
    public override HeroLoadout Trying(HangarGood chassis) => ArenaLines.Of(chassis.Item.Catalogue) is { } line ? Placed(Draft(data, line, Armed(line), 0).Loadout) : Loadout;

    public override bool IsSpare(HangarGood good) => false;

    public override string? GiveBack(HangarGood good) => Free;
}

/// <summary>
/// The shop at the hero's own core, over the match, which goes on behind it: every weapon, module and ability of the arena that
/// goes onto its machine, bought straight into the best slot for it, the next Mk of what it wears, and what it took off to be
/// sold. The commands are Wired's, and what is said no to is said in the sim's words.
/// </summary>
public sealed class ArenaShopDesk(Game game, ClassicAssets assets) : ArenaDesk
{
    protected override WiredState State => game.World.Wired!.Heroes[Game.Me];

    private ArenaHero? Hero => World.ArenaHeroOf(Game.Me);

    /// <summary>The line the hero grows along; null in an arena without growth, whose shop sells weapons.</summary>
    public ArenaLine? Line => Hero?.Line;

    private const string Lines = "its weapons are its line's";

    protected override int? Places => World.Cores ? ArenaCores.ModulePlaces : null;

    protected override ArenaMachine? Machine(string chassis) => Hero?.Machine;

    private GameWorld World => game.World;

    public override GameData Data => World.Data;

    public override ClassicAssets Assets => assets;

    public override Race Look => Game.Look(Game.Player);

    public override HeroPaint? Paint => game.PaintOf(Game.Me);

    public override int Bank => (int)World.Bank(State);

    public override string Title => "Shop";

    public override string Hint => "Right click takes off, or sells a spare.";

    public override IReadOnlyList<HangarShelf> Shelves => Line is null
        ? [HangarShelf.Weapons, HangarShelf.Modules, HangarShelf.Abilities, HangarShelf.Upgrades]
        : World.Cores ? [HangarShelf.Modules, HangarShelf.Cores, HangarShelf.Abilities, HangarShelf.Upgrades]
        : [HangarShelf.Upgrades, HangarShelf.Modules, HangarShelf.Abilities];

    public override HangarShelf FirstShelf => Shelves[0];

    public override bool HasSlot(WiredSlot slot, WiredChassis chassis) => Line is null || OneAbility(slot);

    /// <summary>The bank is left out: it grows all the time, and the page follows it by itself.</summary>
    public override int Stamp
    {
        get
        {
            var hash = new HashCode();
            foreach (var item in State.Items)
                hash.Add(item);
            hash.Add(State.Form?.Level ?? 0);
            hash.Add(Hero?.Stage ?? 0);
            hash.Add(Hero?.Core);
            return hash.ToHashCode();
        }
    }

    public override IEnumerable<HangarGood> Goods(WiredKind kind)
    {
        var chassis = Loadout.ChassisEntry;
        var spares = State.Inventory.Where(i => i.Kind == kind).Select(i => new HangarGood(i) { Deal = HangarDeal.Sell, Amount = State.SellValue(i) });
        var sold = kind switch
        {
            WiredKind.Weapon => WiredCatalogue.Weapons.Where(w => chassis.Slots.Any(s => s.Fixed is null && WiredCatalogue.WhyNotFit(chassis, s.Mounting, w) is null)).Select(w => w.Id),
            WiredKind.Module => WiredCatalogue.Modules.Select(m => m.Id),
            WiredKind.Ability => WiredCatalogue.Abilities.Select(a => a.Id),
            _ => [],
        };
        return spares.Concat(sold.Where(id => Line is { } line ? ArenaCatalogue.Sells(id, line, World.Options.Builds) : ArenaCatalogue.Sells(id)).OrderBy(WiredCatalogue.Price).ThenBy(id => id, StringComparer.Ordinal)
            .Select((id, at) => new HangarGood(new WiredItem(-1 - at - 1000 * (int)kind, kind, id), State.Priced(WiredCatalogue.Price(id))) { Deal = HangarDeal.Buy }));
    }

    /// <summary>The three cores of its line: bought off their strip, the one it has marked as such.</summary>
    public override IEnumerable<HangarGood> Cores() => Line is not { } line ? [] : ArenaCores.Of(line).Select((core, at) =>
    {
        var item = new WiredItem(-9000 - at, WiredKind.Module, core.Id);
        return World.WhyNoCore(State, core) is { } why && why is "that is its core already" or "from the second stage on"
            ? new HangarGood(item, Locked: World.WhyNoCore(State, core)) { Stays = true }
            : new HangarGood(item, State.Priced(ArenaCores.Price)) { Deal = HangarDeal.Buy, Stays = true };
    });

    /// <summary>What it wears that has Mks; the weapons of a line go up all together, so that one card stands for them.</summary>
    public override IEnumerable<HangarGood> Upgrades() => State.Items.Where(i => i.Kind is WiredKind.Weapon or WiredKind.Module && Loadout.Holds(i.Id))
        .Where((item, _) => Line is null || item.Kind != WiredKind.Weapon || item.Id == State.Items.First(i => i.Kind == WiredKind.Weapon && Loadout.Holds(i.Id)).Id)
        .Select(i => State.UpgradePrice(i) is { } price
            ? new HangarGood(i) { Deal = HangarDeal.Upgrade, Amount = price, Stays = true }
            : new HangarGood(i, Locked: "that has no higher Mk") { Stays = true });

    public override (string None, string How)? Empty(HangarShelf shelf) => ("Nothing here yet.", "What the hero owns can go up a Mk here.");

    /// <summary>The arena pays in credits, where the sim speaks of Wired's BMUs.</summary>
    public static string? Said(string? why) => why == "not enough BMUs" ? "not enough credits" : why;

    public override string? WhyNot(HangarGood good, WiredSlot slot, bool replace = false)
    {
        if (Line is not null && good.Item.Kind == WiredKind.Weapon)
            return Lines;
        if (Loadout.WhyNotFit(good.Item, slot) is { } misfit)
            return misfit;
        var (join, lowest) = Joining(good, slot, replace);
        if (join == SlotJoin.Full)
            return Loadout.WhyNotAdd(good.Item, slot);
        if (good.Price is not null && World.WhyCannotBuy(State, good.Item.Catalogue) is { } dear)
            return Said(dear);
        if (lowest is not null && State.WhyNotWear(Data, Loadout.Without(lowest.Id)) is { } off)
            return off;
        return State.WhyNotWear(Data, Trying(good, slot, replace));
    }

    public override string? WhyNotWear(HangarGood chassis) => Line is null ? "the machine stays the same for the whole match" : "it changes by itself at levels 5 and 9";

    public override string? Put(HangarGood good, WiredSlot slot, bool replace = false)
    {
        if (WhyNot(good, slot, replace) is { } why)
            return why;
        var (join, lowest) = Joining(good, slot, replace);
        var add = join is SlotJoin.Add or SlotJoin.Swap;
        if (lowest is not null)
            game.Issue(new WiredUnequipCommand(Game.Player, lowest.Id));
        game.Issue(good.Price is not null ? new WiredBuyCommand(Game.Player, good.Item.Catalogue, slot, add) : new WiredEquipCommand(Game.Player, good.Item.Id, slot, add));
        return null;
    }

    public override int? CopyPrice(WiredSlot slot) => Line is null && HasRoom(slot) ? State.Priced(WiredCatalogue.Price(CopyWeapon(slot)!)) : null;

    public override string? WhyNoCopy(WiredSlot slot)
    {
        if (Line is not null)
            return Lines;
        if (CopyWeapon(slot) is not { } weapon)
            return NoWeapon;
        var copy = Copy(weapon);
        return Said(World.WhyCannotBuy(State, weapon, slot)) ?? Loadout.WhyNotAdd(copy, slot) ?? State.WhyNotWear(Data, Loadout.Adding(slot, copy));
    }

    public override string? BuyCopy(WiredSlot slot)
    {
        if (WhyNoCopy(slot) is { } why)
            return why;
        game.Issue(new WiredBuyCommand(Game.Player, CopyWeapon(slot)!, slot, Add: true));
        return null;
    }

    public override string? TakeOff(WiredItem item)
    {
        if (Line is not null && item.Kind == WiredKind.Weapon)
            return Lines;
        game.Issue(new WiredUnequipCommand(Game.Player, item.Id));
        return null;
    }

    public override string? Wear(HangarGood chassis) => WhyNotWear(chassis);

    public override bool IsSpare(HangarGood good) => State.Item(good.Item.Id) is not null && !Loadout.Holds(good.Item.Id);

    public override string? GiveBack(HangarGood good) => good.Deal == HangarDeal.Sell ? Deal(good) : Free;

    /// <summary>
    /// A buy goes straight onto the hero, into the best slot that takes it (<see cref="HangarDesk.BestSlot"/>): there is no time
    /// here to carry goods about. What sat there lies among the spares and can be sold.
    /// </summary>
    public override string? Deal(HangarGood good)
    {
        if (good.Deal == HangarDeal.Buy)
        {
            if (Said(World.WhyCannotBuy(State, good.Item.Catalogue)) is { } dear)
                return dear;
            if (ArenaCores.Find(good.Item.Catalogue) is { } core)
            {
                game.Issue(new WiredBuyCommand(Game.Player, core.Id));
                return null;
            }
            return BestSlot(good) is { } slot ? Put(good, slot) : WhyNoSlot(good);
        }
        if (good.Deal == HangarDeal.Upgrade)
        {
            if (Said(World.WhyNoUpgrade(State, good.Item)) is { } last)
                return last;
            game.Issue(new WiredUpgradeCommand(Game.Player, good.Item.Id));
            return null;
        }
        if (Loadout.Holds(good.Item.Id))
            return "take it off first";
        game.Issue(new WiredSellCommand(Game.Player, good.Item.Id));
        return null;
    }
}
