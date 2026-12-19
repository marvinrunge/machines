using Machines.Sim.Combat;
using Machines.Sim.Story;
using Machines.Sim.Survival;

namespace Machines.Sim.World;

// The story's hangar (act 1's pod, scene 3): a hero of the trio fitted out anew from the parts the trio owns (StoryParts),
// by StoryRefitCommand. Each hero wears what it is given; nothing else of Wired's hangar (no bank, shop or inventory) is
// the story's. The heroes' items are their loadouts alone: what comes off goes back to the trio's parts.
public sealed partial class GameWorld
{
    /// <summary>The seats a player may refit: their own hero, and for the Locator's player every Grunt the computer plays, in seat order.</summary>
    public IReadOnlyList<PlayerId> StoryRefitSeats(PlayerId player) => Story is not { } run ? []
        : run.Seats.Where(seat => seat == player || player == run.Locator && run.Bots.Contains(seat)).ToList();

    /// <returns>Why a refit cannot be done now as the player asks it (<see cref="StoryRefitCommand"/>); null when it can.</returns>
    public string? WhyNotStoryRefit(PlayerId player, StoryRefitCommand refit)
    {
        if (Story is not { } run || Wired is null)
            return "no story";
        if (run.Over)
            return "the chapter is over";
        var seat = run.Seats.IndexOf(refit.Seat);
        if (seat < 0 || Wired.Heroes.GetValueOrDefault(refit.Seat) is not { } state)
            return "not one of the trio";
        if (!StoryRefitSeats(player).Contains(refit.Seat))
            return "that Grunt is another player's to fit out";
        if (HeroOf(refit.Seat) is not { } hero || HeroOf(player) is not { } own)
            return "the hero is down";
        if (seat > 0 && CompanionDown(refit.Seat))
            return "the Grunt is down";
        if ((StoryOptions.OnCrashPlanet(run.Options.Chapter) ? Act1.WhyNoRefit(run, own, hero) : Workshop.WhyNoRefit(this, run, own, hero)) is { } closed)
            return closed;
        if (WhyNotWorn(state, seat, refit) is { } misworn)
            return misworn;
        // The parts: what the others wear is not there for this hero; what it wears now is.
        var free = StoryParts.Free(this, run, refit.Seat);
        foreach (var part in StoryParts.Of(refit).GroupBy(p => p, StringComparer.Ordinal))
        {
            var have = free.GetValueOrDefault(part.Key);
            if (have < part.Count())
                return StoryParts.Owned(run).ContainsKey(part.Key) ? "the others wear every one there is of that" : "the trio has none of that";
        }
        if (ChassisPrice(run, state, refit) is > 0 and var price && run.Scrap + 1e-4f < price)
            return $"too few BMU for this chassis ({price} BMU)";
        return TooHeavy(RefitLoadout(state, refit));
    }

    /// <summary>What a refit's chassis costs the trio (<see cref="StoryParts.Price"/>); nothing where BMU do not count (the prologue).</summary>
    private static int ChassisPrice(StoryRun run, WiredState state, StoryRefitCommand refit) =>
        ScrapCounts(run) ? StoryParts.Price(run, refit.Chassis, state.Loadout.Chassis.Catalogue) : 0;

    /// <summary>Why a seat's hero cannot wear what a refit names, whoever owns it: no such part, not its kind, no mounting for it.</summary>
    private static string? WhyNotWorn(WiredState state, int seat, StoryRefitCommand refit)
    {
        if (WiredCatalogue.FindChassis(refit.Chassis) is not { } chassis)
            return "no such chassis";
        if (StoryParts.WhyNotSeat(seat, chassis) is { } kind)
            return kind;
        var loadout = RefitLoadout(state, refit);
        foreach (var mounting in Enum.GetValues<Mounting>())
        {
            if (refit.On(mounting) is not { } weapon)
                continue;
            if (WiredCatalogue.FindWeapon(weapon) is null)
                return "no such weapon";
            if (loadout.WhyNotFit(new WiredItem(-100, WiredKind.Weapon, weapon), WiredSlot.Weapon(mounting)) is { } misfit)
                return misfit;
        }
        foreach (var (slotKind, slots) in new[] { (WiredKind.Module, refit.Modules), (WiredKind.Ability, refit.Abilities) })
        {
            var asked = StoryParts.Slots(slots ?? "");
            var places = slotKind == WiredKind.Module ? loadout.Modules.Count : loadout.Abilities.Count;
            for (var i = 0; i < asked.Count; i++)
            {
                if (asked[i] is not { } id)
                    continue;
                if (i >= places)
                    return slotKind == WiredKind.Module ? "this chassis has no room for another module" : "no room for another ability";
                if (slotKind == WiredKind.Module ? WiredCatalogue.FindModule(id) is null : WiredCatalogue.FindAbility(id) is null)
                    return slotKind == WiredKind.Module ? "no such module" : "no such ability";
                if (asked.Take(i).Contains(id))
                    return "one of each to a hero";
            }
        }
        return null;
    }

    private string? TooHeavy(HeroLoadout loadout) =>
        HeroBuild.Resolve(Data, loadout).LoadShare > WiredBalance.MostLoad ? "too heavy for this chassis" : null;

    /// <summary>
    /// A hero of the trio dressed as a chapter is set up (<see cref="StoryParts.Dress"/>): what it can wear, without asking
    /// for a hangar or where the parts come from. Why not, or null when it wears it.
    /// </summary>
    internal string? DressForStory(StoryRefitCommand refit)
    {
        if (Wired!.Heroes.GetValueOrDefault(refit.Seat) is not { } state)
            return "not one of the trio";
        if ((WhyNotWorn(state, Story!.Seats.IndexOf(refit.Seat), refit) ?? TooHeavy(RefitLoadout(state, refit))) is { } why)
            return why;
        PutOn(state, refit);
        return null;
    }

    /// <summary>Only what it wears is the hero's: the rest goes back to the trio's parts.</summary>
    private HeroLoadout PutOn(WiredState state, StoryRefitCommand refit)
    {
        var loadout = RefitLoadout(state, refit, real: true);
        state.Items.RemoveAll(i => !loadout.Holds(i.Id));
        Wear(state, loadout);
        return loadout;
    }

    /// <summary>A hero of the trio fitted out anew, as <see cref="WhyNotStoryRefit"/> allows.</summary>
    internal string? StoryRefit(StoryRefitCommand refit)
    {
        var player = refit.Issuer ?? Story!.Locator;
        if (WhyNotStoryRefit(player, refit) is { } why)
            return why;
        var state = Wired!.Heroes[refit.Seat];
        // A chassis put on for the first time is paid for, once for the story.
        var run = Story!;
        if (ChassisPrice(run, state, refit) is > 0 and var price)
        {
            PayStoryScrap(run, price);
            run.Salvage.Add(StoryParts.Paid(refit.Chassis));
        }
        var loadout = PutOn(state, refit);
        if (HeroOf(state) is { } hero)
        {
            OutOfDoorTooSmall(hero);
            StoryEvents.Cue(this, $"refitted {refit.Seat.Value} {loadout.Chassis.Catalogue}", hero.Position, hero.Id);
        }
        return null;
    }

    /// <summary>
    /// The loadout a refit comes to: the chassis and the weapons asked for, each of the hero's own items where it wears one of
    /// that already (with <paramref name="real"/> new items for the rest, otherwise stand-ins), its modules and abilities kept
    /// where the chassis has room for them.
    /// </summary>
    private static HeroLoadout RefitLoadout(WiredState state, StoryRefitCommand refit, bool real = false)
    {
        var worn = state.Loadout.Worn.ToList();
        // Stand-ins each of their own id, or one put on would take the last off (HeroLoadout.With).
        var standIn = 0;
        WiredItem Item(WiredKind kind, string catalogue)
        {
            if (worn.FirstOrDefault(i => i.Kind == kind && i.Catalogue == catalogue) is { } own)
            {
                worn.Remove(own);
                return own;
            }
            return real ? state.Add(kind, catalogue, 0) : new WiredItem(--standIn, kind, catalogue);
        }
        var loadout = state.Loadout.OnChassis(Item(WiredKind.Chassis, refit.Chassis));
        foreach (var mounting in Enum.GetValues<Mounting>())
            loadout = loadout.With(WiredSlot.Weapon(mounting), null);
        foreach (var mounting in Enum.GetValues<Mounting>())
        {
            if (refit.On(mounting) is { } weapon)
                loadout = loadout.With(WiredSlot.Weapon(mounting), Item(WiredKind.Weapon, weapon));
        }
        // The modules and abilities asked for, slot by slot, where the refit names them (beyond the chassis' room is refused
        // by WhyNotWorn); the rest of those slots empty.
        foreach (var (kind, slots) in new[] { (WiredKind.Module, refit.Modules), (WiredKind.Ability, refit.Abilities) })
        {
            if (slots is null)
                continue;
            var asked = StoryParts.Slots(slots);
            var count = kind == WiredKind.Module ? loadout.Modules.Count : loadout.Abilities.Count;
            for (var i = 0; i < count; i++)
                loadout = loadout.With(kind == WiredKind.Module ? WiredSlot.Module(i) : WiredSlot.Ability(i), null);
            for (var i = 0; i < Math.Min(count, asked.Count); i++)
            {
                if (asked[i] is { } id)
                    loadout = loadout.With(kind == WiredKind.Module ? WiredSlot.Module(i) : WiredSlot.Ability(i), Item(kind, id));
            }
        }
        return loadout;
    }
}
