using System.Numerics;
using Machines.Import.Model;
using Machines.Sim.Combat;
using Machines.Sim.Survival;

namespace Machines.Sim.World;

/// <summary>
/// The proving ground (user 2026-12-23: "das Testgelände bauen"): a run of Wired without waves, clock, shop or end
/// (<see cref="WiredOptions.Proving"/>). The hero changes into any chassis with any weapons, modules and abilities where it
/// stands and for nothing, and machines to fight, or to shoot at, are set down before it as they are asked for. All of it
/// goes through commands, so a recording of it plays back.
/// </summary>
public sealed partial class GameWorld
{
    /// <summary>Whether this run is the proving ground.</summary>
    public bool Proving => Wired is { Options.Proving: true };

    /// <summary>What the bank is kept at there, for the towers of the constructors.</summary>
    private const float ProvingBank = 100000;

    /// <summary>A tick of the proving ground, in place of the countdown: the bank is full, the fallen are counted, the still stand still and the others fight.</summary>
    private void UpdateProving(WiredRun run)
    {
        foreach (var state in run.Heroes.Values)
            SetBank(state, ProvingBank);
        CountFoes(run);
        foreach (var foe in run.Foes)
        {
            // It has no weapon, but it would still run from what hits it.
            if (foe.Still && foe.Machine.Order is not IdleOrder)
                StartAfresh(foe.Machine);
        }
        if (Time < run.NextReview)
            return;
        run.NextReview = Time + WiredBalance.OrdersEvery;
        // While the hero is down they march on the pod; once it is back they turn on it.
        var quarry = Quarry(run);
        GiveOrders(run, run.Foes.Where(f => !f.Still && (f.Machine.Order is IdleOrder or ReturnOrder || quarry is not null && (f.Machine.Order is AttackMoveOrder || f.Machine.Order is AttackOrder attack && attack.Target != quarry.Id))).ToList());
    }

    /// <summary>What a proving ground makes of a command: its own ones, and no hangar and no wave.</summary>
    /// <returns>Whether the command is dealt with here, and why it was refused if it was.</returns>
    private (bool Mine, string? Why) ApplyProving(WiredState state, WiredCommand command) => command switch
    {
        ArenaProvingCommand arena => (true, ApplyArenaProving(state, arena)),
        WiredProvingCommand when !Proving => (true, "this is not the proving ground"),
        WiredProvingOutfitCommand outfit => (true, Outfit(state, outfit)),
        WiredProvingFoesCommand foes => (true, SetDownFoes(state, foes)),
        WiredProvingClearCommand => (true, ClearFoes()),
        WiredProvingShieldCommand shield => (true, Shield(state, shield.On)),
        WiredHangarCommand { Open: true } or WiredReadyCommand when Proving => (true, "there is no hangar on the proving ground"),
        _ => (false, null),
    };

    /// <summary>
    /// Puts the hero into another machine, with all that is asked for on it at once or nothing changed. What a slot takes and
    /// how much a chassis carries counts as it does in the hangar, or what is tried here would not be what is played.
    /// </summary>
    private string? Outfit(WiredState state, WiredProvingOutfitCommand outfit)
    {
        if (WiredProving.Machines.FirstOrDefault(c => c.Id == outfit.Chassis) is not { } chassis)
            return "no such chassis";
        if (outfit.Mk is < 1 or > WiredProving.MostMk || outfit.Items.Count > chassis.Slots.Count + chassis.Modules + WiredBalance.AbilitySlots)
            return "no such item";
        var before = state.Items.ToList();
        state.Items.Clear();
        if (Dress(state, chassis, outfit, out var loadout) is { } why)
        {
            state.Items.Clear();
            state.Items.AddRange(before);
            return why;
        }
        var hero = HeroOf(state);
        if (hero is not null)
            CutLoose(hero);
        state.DashUntil = 0;
        state.AbilityReadyAt.Clear();
        state.AbilityReadyWave.Clear();
        Wear(state, loadout);
        if (hero is null)
            return null;
        (hero.HitPoints, hero.Armour) = (hero.MaxHitPoints, hero.MaxArmour);
        RefillMines(state);
        OutOfDoorTooSmall(hero);
        return null;
    }

    private string? Dress(WiredState state, WiredChassis chassis, WiredProvingOutfitCommand outfit, out HeroLoadout loadout)
    {
        loadout = HeroLoadout.Bare(state.Add(WiredKind.Chassis, chassis.Id, 0));
        foreach (var entry in outfit.Items)
        {
            if (entry.Slot is not { } slot || WiredCatalogue.KindOf(entry.Catalogue) is not { } kind || kind is not (WiredKind.Weapon or WiredKind.Module or WiredKind.Ability))
                return "no such item";
            var mk = kind switch
            {
                WiredKind.Weapon => outfit.Mk,
                WiredKind.Module => Math.Min(outfit.Mk, WiredCatalogue.FindModule(entry.Catalogue)!.Prices.Count),
                _ => 1,
            };
            var item = state.Add(kind, entry.Catalogue, 0, mk);
            if (loadout.WhyNotFit(item, slot) is { } why)
                return why;
            loadout = loadout.With(slot, item);
            for (var copy = 1; copy < WiredCatalogue.Copies(chassis, slot, entry.Catalogue, entry.Count); copy++)
                loadout = loadout.Adding(slot, state.Add(kind, entry.Catalogue, 0, mk));
        }
        return HeroBuild.Resolve(Data, loadout).LoadShare > WiredBalance.MostLoad ? "too heavy for this chassis" : null;
    }

    /// <summary>Sets machines down before the hero, side by side and looking at it.</summary>
    private string? SetDownFoes(WiredState state, WiredProvingFoesCommand foes)
    {
        var run = Wired!;
        if (!WiredProving.Foes.Contains(foes.Machine))
            return "no such machine";
        if (foes.Count < 1 || run.Foes.Count + foes.Count > WiredProving.MostFoes)
            return "there are enough machines on the ground";
        if (HeroOf(state) is not { } hero)
            return "the hero is down";
        var ahead = new Vector2(DetMath.Cos(hero.Facing), DetMath.Sin(hero.Facing));
        var middle = hero.Position + ahead * (foes.Still ? WiredProving.StillAhead : WiredProving.FightingAhead);
        for (var i = 0; i < foes.Count; i++)
        {
            var aside = (i - (foes.Count - 1) / 2f) * WiredProving.Apart;
            var foe = AddFoe(run, new WiredFoePlan(foes.Machine), middle + new Vector2(-ahead.Y, ahead.X) * aside, hunts: true);
            foe.Machine.Facing = hero.Facing + MathF.PI;
            foe.Still = foes.Still;
            // Without its weapons it neither fires nor picks a fight; the machine shows them all the same.
            if (foes.Still)
                foe.Machine.Refit(foe.Machine.Spec, foe.Machine.Stats, foe.Machine.WeaponCombo, []);
        }
        // They go for the hero with the next look.
        run.NextReview = Time;
        return null;
    }

    /// <summary>All that was set down falls with the next tick, to nobody's credit.</summary>
    private string? ClearFoes()
    {
        foreach (var machine in Machines.Where(m => m.Race == Wired!.Enemy && !m.IsDead))
            (machine.HitPoints, machine.LastHitBy, machine.LastHitByPlayer) = (0, null, null);
        return null;
    }

    private string? Shield(WiredState state, bool on)
    {
        state.InvulnerableUntil = on ? float.MaxValue : 0;
        return null;
    }
}
