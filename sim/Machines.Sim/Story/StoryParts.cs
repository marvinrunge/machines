using Machines.Import.Model;
using Machines.Sim.Survival;
using Machines.Sim.World;

namespace Machines.Sim.Story;

/// <summary>
/// The parts the trio owns in a story chapter, shared by all three: the chassis each seat came with
/// (<see cref="StorySeats.Chassis"/>), the chapter's own stock (act 1's pod: <see cref="Act1.PodStock"/>) and what the story
/// kept (<see cref="StoryRun.Salvage"/>), each a <c>kind:id</c> (<c>chassis:grunt2</c>, <c>weapon:ELECTRIC_CHARGE</c>), so
/// many of each. What a hero wears is taken from it: a part worn by one is not there for another, and a part taken off is
/// there again. Nothing of it is kept apart from the heroes' loadouts, so it needs no place of its own in the checksum.
/// <para>A find the story keeps is named for where it was found, after an <c>@</c> (<c>weapon:BOLTER@grave_bolter_a</c>, a
/// Bolter from a wreck in act 1's graveyard): so two alike are two parts in the kept set, and a find kept once is not kept
/// again when the chapter is played anew. Other kinds of find (<c>lore:</c>, a data fragment) are kept the same way and
/// worn by nobody.</para>
/// </summary>
public static class StoryParts
{
    public const string ChassisKind = "chassis:", WeaponKind = "weapon:";

    /// <summary>
    /// A module and an ability as parts (Wired's, <see cref="WiredCatalogue.Modules"/> and <see cref="WiredCatalogue.Abilities"/>):
    /// none is bought in a story, every one is found (user 2026-12-19: "Alle Module und Fähigkeiten soll man finden müssen"),
    /// and each goes into its chassis' module slots or the hero's two ability slots as in Wired.
    /// </summary>
    public const string ModuleKind = "module:", AbilityKind = "ability:";

    /// <summary>A chassis as a part.</summary>
    public static string Chassis(string id) => ChassisKind + id;

    /// <summary>A weapon as a part.</summary>
    public static string Weapon(string id) => WeaponKind + id;

    /// <summary>A module as a part.</summary>
    public static string Module(string id) => ModuleKind + id;

    /// <summary>An ability as a part.</summary>
    public static string Ability(string id) => AbilityKind + id;

    /// <summary>A part of a kind of item, by its catalogue id; null for a kind the story does not keep (chips).</summary>
    public static string? Part(WiredKind kind, string catalogue) => kind switch
    {
        WiredKind.Chassis => Chassis(catalogue),
        WiredKind.Weapon => Weapon(catalogue),
        WiredKind.Module => Module(catalogue),
        WiredKind.Ability => Ability(catalogue),
        _ => null,
    };

    /// <summary>The kind of part a find is (<c>module:</c>, ...) and its catalogue id, or null for any other find.</summary>
    public static (WiredKind Kind, string Id)? Item(string find)
    {
        var part = Plain(find);
        foreach (var (prefix, kind) in new[] { (ChassisKind, WiredKind.Chassis), (WeaponKind, WiredKind.Weapon), (ModuleKind, WiredKind.Module), (AbilityKind, WiredKind.Ability) })
        {
            if (part.StartsWith(prefix, StringComparison.Ordinal))
                return (kind, part[prefix.Length..]);
        }
        return null;
    }

    /// <summary>A list of slots as a refit and an outfit carry it: each slot's catalogue id, an empty one blank, joined by commas.</summary>
    public static string Slots(IEnumerable<WiredItem?> slots) => string.Join(',', slots.Select(i => i?.Catalogue ?? ""));

    /// <summary>A list of slots as <see cref="Slots(IEnumerable{WiredItem})"/> wrote it, a blank one null.</summary>
    public static IReadOnlyList<string?> Slots(string slots) =>
        slots.Length == 0 ? [] : slots.Split(',').Select(s => s.Length == 0 ? null : s).ToList();

    /// <summary>The part a kept find is: its name without the place it was found (<c>weapon:BOLTER@grave_bolter_a</c> is a Bolter).</summary>
    public static string Plain(string find) => find.IndexOf('@') is > 0 and var at ? find[..at] : find;

    /// <summary>The chapter's own stock of parts: act 1's pod's, which its levels below ground and act 2 still have; none elsewhere.</summary>
    public static IReadOnlyList<string> Stock(string chapter) =>
        StoryOptions.OnCrashPlanet(chapter) || chapter is StoryOptions.Tomb or StoryOptions.Bunker ? Act1.PodStock : [];

    /// <summary>
    /// What a hero wears as the options carry it (<see cref="StoryOptions.Outfits"/>): <c>chassis|left|right|top|modules|abilities</c>,
    /// an empty mounting blank, the modules and abilities each a list of its slots (<see cref="Slots(IEnumerable{WiredItem})"/>).
    /// One from before the modules has the first four alone.
    /// </summary>
    public static string Outfit(HeroLoadout loadout) =>
        string.Join('|', Enum.GetValues<Combat.Mounting>().Select(m => loadout.Weapon(m)?.Catalogue ?? "").Prepend(loadout.Chassis.Catalogue)
            .Append(Slots(loadout.Modules)).Append(Slots(loadout.Abilities)));

    /// <summary>What the trio wears now, in seat order; empty for a seat without a hero's state.</summary>
    public static IReadOnlyList<string> Outfits(GameWorld world, StoryRun run) =>
        run.Seats.Select(seat => world.Wired?.Heroes.GetValueOrDefault(seat) is { } state ? Outfit(state.Loadout) : "").ToList();

    /// <summary>
    /// The trio dressed for a chapter from act 1's morning on: each as it came in (<see cref="StoryOptions.Outfits"/>); a seat
    /// that brings nothing, or what it cannot wear, as the first night left it: the Locator with its prologue Bolter, a Grunt
    /// on the pod's Grunt 2 chassis with a light weapon the story kept. No hangar is asked for, as there is none below ground.
    /// </summary>
    internal static void Dress(GameWorld world, StoryRun run)
    {
        var came = run.Options.Outfits;
        for (var i = 0; i < run.Seats.Count; i++)
        {
            var seat = run.Seats[i];
            if (i < came.Count && came[i].Split('|') is [var chassis, var left, var right, var top, .. var rest]
                && world.DressForStory(new StoryRefitCommand(run.Options.Race, seat, chassis, None(left), None(right), None(top),
                    rest.Length > 0 ? rest[0] : null, rest.Length > 1 ? rest[1] : null)) is null)
                continue;
            if (i == 0)
                world.MountBolter(seat);
            else
                world.DressForStory(new StoryRefitCommand(run.Options.Race, seat, "grunt2", Left: Act1.KeptWeapon(world, run)));
        }
        static string? None(string id) => id.Length == 0 ? null : id;
    }

    /// <summary>How many of each part the trio owns.</summary>
    public static SortedDictionary<string, int> Owned(StoryRun run)
    {
        var owned = new SortedDictionary<string, int>(StringComparer.Ordinal);
        foreach (var part in StorySeats.Chassis.Take(run.Seats.Count).Select(Chassis).Concat(Stock(run.Options.Chapter)).Concat(run.Salvage.Select(Plain)))
            owned[part] = owned.GetValueOrDefault(part) + 1;
        return owned;
    }

    /// <summary>The parts a loadout wears: its chassis, every weapon on it (a battery's copies each), its modules and abilities.</summary>
    public static IEnumerable<string> Of(HeroLoadout loadout) =>
        loadout.Worn.Select(i => Part(i.Kind, i.Catalogue)).OfType<string>();

    /// <summary>The parts a refit asks a hero to wear (its modules and abilities only where it names them).</summary>
    public static IEnumerable<string> Of(StoryRefitCommand refit) =>
        new[] { Chassis(refit.Chassis) }.Concat(new[] { refit.Left, refit.Right, refit.Top }.OfType<string>().Select(Weapon))
            .Concat(Slots(refit.Modules ?? "").OfType<string>().Select(Module))
            .Concat(Slots(refit.Abilities ?? "").OfType<string>().Select(Ability));

    /// <summary>How many of each part is worn by the trio, the seat <paramref name="but"/> left out.</summary>
    public static SortedDictionary<string, int> Worn(GameWorld world, StoryRun run, PlayerId? but = null)
    {
        var worn = new SortedDictionary<string, int>(StringComparer.Ordinal);
        foreach (var seat in run.Seats)
        {
            if (seat == but || world.Wired?.Heroes.GetValueOrDefault(seat) is not { } state)
                continue;
            foreach (var part in Of(state.Loadout))
                worn[part] = worn.GetValueOrDefault(part) + 1;
        }
        return worn;
    }

    /// <summary>What the trio owns and nobody wears, with how many of each (the seat <paramref name="but"/>'s own counted as free).</summary>
    public static SortedDictionary<string, int> Free(GameWorld world, StoryRun run, PlayerId? but = null)
    {
        var free = Owned(run);
        foreach (var (part, count) in Worn(world, run, but))
        {
            if (free.TryGetValue(part, out var have))
                free[part] = have - count;
        }
        foreach (var part in free.Where(p => p.Value <= 0).Select(p => p.Key).ToList())
            free.Remove(part);
        return free;
    }

    /// <summary>
    /// A chassis the trio has paid for (user 2026-12-19: "BMU ersetzt Erfahrung", half Wired's prices): a silent mark in
    /// <see cref="StoryRun.Salvage"/>, kept as the finds are, so that it is paid once for the whole story.
    /// </summary>
    public const string PaidKind = "paid:";

    public static string Paid(string chassis) => PaidKind + chassis;

    /// <summary>What a chassis costs in a story, against Wired's price (<see cref="WiredChassis.Price"/>): half.</summary>
    public const int PriceShare = 2;

    /// <summary>
    /// What putting a hero on a chassis costs, BMU, the first time: half its Wired price; nothing for one the trio came
    /// with (<see cref="StorySeats.Chassis"/>), one of the chapter's own stock (act 1's pod's two Grunt 2, which the first
    /// night asks for), one paid for already, or the one the hero is on now.
    /// </summary>
    public static int Price(StoryRun run, string chassis, string? wearing = null)
    {
        if (chassis == wearing || run.Salvage.Contains(Paid(chassis)) || StorySeats.Chassis.Contains(chassis)
            || Stock(run.Options.Chapter).Contains(Chassis(chassis)))
            return 0;
        return (WiredCatalogue.FindChassis(chassis)?.Price ?? 0) / PriceShare;
    }

    /// <summary>Whether a chassis is one a seat may wear: the Locator a locator's (it stays L-7), a Grunt any other.</summary>
    public static string? WhyNotSeat(int seat, WiredChassis chassis) =>
        seat == 0 ? chassis.Type == "GEO_LOCATOR" ? null : "the Locator stays a locator"
        : chassis.Type is "GEO_LOCATOR" or "SPY_LOCATOR" ? "a Grunt is no locator" : null;
}

/// <summary>
/// A hero of the trio is fitted out anew from the parts the trio owns (<see cref="StoryParts"/>): its chassis and the weapon
/// on each mounting, by catalogue id (null leaves the mounting empty); its modules and its abilities each a list of slots
/// (<see cref="StoryParts.Slots(string)"/>, a blank slot empty), or null to keep what it wears where the chassis has room. Where the chapter has a hangar for it (act 1: the
/// pod's, once its power is back and its console used, the hero and the one who refits it in the pod). The Locator's
/// player refits its own hero and every Grunt the computer plays; a Grunt's person their own.
/// </summary>
public sealed record StoryRefitCommand(Race Race, PlayerId Seat, string Chassis, string? Left = null, string? Right = null, string? Top = null,
    string? Modules = null, string? Abilities = null)
    : StoryCommand(Race)
{
    protected internal override string? ApplyTo(GameWorld world) => world.StoryRefit(this);

    /// <summary>The weapon asked for on a mounting.</summary>
    public string? On(Combat.Mounting mounting) => mounting switch
    {
        Combat.Mounting.Left => Left,
        Combat.Mounting.Right => Right,
        _ => Top,
    };
}
