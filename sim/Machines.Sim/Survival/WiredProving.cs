using Machines.Import.Model;
using Machines.Sim.Combat;

namespace Machines.Sim.Survival;

/// <summary>What there is on the proving ground (GameWorld.WiredProving): the machines to set down, and an outfit for each chassis to begin with.</summary>
public static class WiredProving
{
    public const int MostMk = 3;

    /// <summary>The most machines of the other side on the ground at once.</summary>
    public const int MostFoes = 40;

    /// <summary>How far before the hero machines are set down, in metres: those that stand still within every gun's reach, the others with a way to come.</summary>
    public const float StillAhead = 40, FightingAhead = 90;

    /// <summary>How far apart they stand, in metres.</summary>
    public const float Apart = 12;

    /// <summary>
    /// The machines that can be set down, with the weapons the waves bring them with: those of the tiers, Wired's own among
    /// them, and the bosses, here without a boss's strength.
    /// </summary>
    public static readonly IReadOnlyList<ResearchKey> Foes =
    [
        .. WiredCatalogue.Tiers.SelectMany(t => t.Combos.Select(combo => new ResearchKey(t.Type, t.SubType, t.Level, combo)))
            .Concat(WiredDirector.Bosses.Concat(WiredDirector.SecondLap).Select(b => b.Machine)).Distinct(),
    ];

    /// <summary>The machines to be had there: the catalogue's, then the ones the story alone has (the old Grunt, L-7's spider).</summary>
    public static readonly IReadOnlyList<WiredChassis> Machines = [.. WiredCatalogue.Chassis, .. WiredCatalogue.StoryChassis];

    /// <summary>
    /// The outfit a chassis comes with until the player changes it: the best weapons it carries without overload, as
    /// batteries, then modules and abilities (<see cref="BattleBots.Loadout(WiredChassis, int)"/> at the top tier).
    /// </summary>
    public static IReadOnlyList<WiredStartItem> Outfit(WiredChassis chassis) =>
        [.. BattleBots.Loadout(chassis, BattleCatalogue.MostTier).Select(i => chassis.Id == "walker_proto" && i.Slot == WiredSlot.Weapon(Mounting.Left)
            // The old walker's own launcher is the Warlord's (user 2026-12-24).
            ? new WiredStartItem("MULTI_LAUNCHER5", i.Slot)
            : new WiredStartItem(i.Catalogue, i.Slot, i.Count))];
}
