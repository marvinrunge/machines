using System.Numerics;
using Machines.Import.Model;
using Machines.Sim.Combat;
using Machines.Sim.Survival;

namespace Machines.Sim.World;

/// <summary>
/// What a Wired hero can do besides shooting, the remake's own addition: the abilities in its two slots and the dash of its
/// thrusters or of its chassis. They go through the same blasts, orbs, sprays and mines as the machines that carry those
/// weapons do, so that they look, sound and hurt alike, friends too. A machine turned by an ability goes back after a while (GameWorld.WiredWaves counts it).
/// </summary>
public sealed partial class GameWorld
{
    /// <returns>null if the ability in a slot can be used at a point now, otherwise why not. The HUD asks the same.</returns>
    public string? WhyNoAbility(WiredState state, int slot, Vector2 aim)
    {
        if (slot < 0 || slot >= state.Loadout.Abilities.Count)
            return "no such ability slot";
        if (state.Loadout.Abilities[slot] is not { } item || WiredCatalogue.FindAbility(item.Catalogue) is not { } ability)
            return "no ability in this slot";
        if (HeroOf(state) is not { } hero)
            return "the hero is down";
        if (hero.Inside is not null)
            return "not from inside the pod";
        if (Battle is { } battle)
        {
            if (battle.InOpening(Time))
                return "the battle has not begun yet";
            if (battle.Over)
                return "the battle is over";
            if (BattleCatalogue.NotOffered.Contains(ability.Id))
                return "that cannot turn a hero";
        }
        if (state.AbilitySecondsLeft(slot, Time) > 0 || state.AbilityWavesLeft(slot, Wired!.Wave) > 0)
            return "that is not ready yet";
        if (ability.Id is "vortex" or "treachery" && Vector2.Distance(hero.Position, aim) > ability.Reach)
            return "that is out of reach";
        if (ability.Id == "treachery" && Aimed(state, aim) is null)
            return "nothing there to turn";
        if (ability.Id == "minefield" && !RoomForMines(state, WiredBalance.MinesLaid))
            return "too many mines on the ground";
        return null;
    }

    /// <summary>The enemy machine a treachery aimed at a point goes for: the nearest to the point, unless that is a boss.</summary>
    private Machine? Aimed(WiredState state, Vector2 aim)
    {
        var target = Machines.Where(m => !m.IsDead && m.Inside is null && AreEnemies(state.Race, m.Race)
                && Vector2.Distance(m.Position, aim) - m.Radius <= WiredBalance.TreacheryAim)
            .OrderBy(m => Vector2.DistanceSquared(m.Position, aim)).ThenBy(m => m.Id).FirstOrDefault();
        return target is null || IsWiredBoss(target) ? null : target;
    }

    private string? UseAbility(WiredState state, int slot, Vector2 aim)
    {
        if (WhyNoAbility(state, slot, aim) is { } why)
            return why;
        var hero = HeroOf(state)!;
        var item = state.Loadout.Abilities[slot]!;
        var ability = WiredCatalogue.FindAbility(item.Catalogue)!;
        var gear = state.Build(Data).Gear;
        switch (ability.Id)
        {
            case "vortex":
                FireAbilityBlast(hero, ability, VortexPoint(hero, Data.Parm.Weapon(ability.Based!), aim), gear);
                break;
            case "ionstrike":
                FireAbilityBlast(hero, ability, aim, gear);
                break;
            case "treachery":
                ThrowOrb(hero, ability, Aimed(state, aim)!);
                break;
            case "discharge":
                Discharge(hero, ability, gear);
                break;
            case "supercharge":
                Supercharge(state, hero, ability, gear);
                break;
            case "minefield":
                LayMinefield(hero, aim);
                break;
        }
        // What hurts gives the hero away: a Phantom's shadow starts over.
        if (ability.Id is "vortex" or "discharge" or "ionstrike")
            Reveal(state);
        // A battle, the story and the proving ground have no waves to count a cooldown in.
        if ((Borrowed || Proving) && ability.Id == "ionstrike")
            state.AbilityReadyAt[item.Id] = Time + gear.Soon(BattleBalance.IonCooldown);
        else if (ability.CooldownWaves > 0)
            state.AbilityReadyWave[item.Id] = Wired!.Wave + ability.CooldownWaves;
        else
            state.AbilityReadyAt[item.Id] = Time + gear.Soon(ability.Cooldown);
        Raise(new GameEvent(GameEventKind.WiredAbilityUsed, hero.Id, aim, slot, ability.Id));
        return null;
    }

    /// <summary>The real blast of the weapon behind an ability. Unlike the Eradicator's vortex this leaves the hero free to move.</summary>
    private void FireAbilityBlast(Machine hero, WiredAbility ability, Vector2 point, HeroGear gear)
    {
        var weapon = Data.Parm.Weapon(ability.Based!);
        Raise(new GameEvent(GameEventKind.Fired, hero.Id, hero.Position, null, weapon.TypeName));
        StartBlast(weapon, point, hero.Race, owner: hero.Owner, gear: gear);
    }

    /// <summary>A real orb from a mount that exists for this one round, aimed where the target will be. It can miss, as any orb can.</summary>
    private void ThrowOrb(Machine hero, WiredAbility ability, Machine target)
    {
        var orb = new WeaponMount(Mounting.Top, Data.Parm.Weapon(ability.Based!));
        var mark = Predicted(target, Vector2.Distance(hero.Position, target.Position) / MathF.Max(1, orb.Spec.ProjectileSpeed));
        Raise(new GameEvent(GameEventKind.Fired, hero.Id, hero.Position, target.Id, orb.Spec.TypeName));
        Launch(hero, orb, new Vector2(mark.X, mark.Y), mark.Z);
    }

    // The discharge's lightning, made at its first use with each strength and reach: it is told apart from an electric charger's by being one of these.
    private readonly Dictionary<(float Reach, float Damage), WeaponSpec> _discharges = [];

    /// <summary>What a round's hits count for in a run's statistics: its weapon, or none for the discharge, which is an ability.</summary>
    private string? WeaponOf(WeaponSpec weapon) => _discharges.Values.Any(d => ReferenceEquals(d, weapon)) ? null : weapon.TypeName;

    /// <summary>
    /// Arcs of the electric charger's lightning run out from the hero, as far as the ability reaches, and strike what they
    /// meet. They look for the enemies in reach first, as one could slip between arcs that keep to their places, and the
    /// others spread out all round.
    /// </summary>
    private void Discharge(Machine hero, WiredAbility ability, HeroGear gear)
    {
        var (reach, damage) = (gear.Wide(ability.Reach), gear.Strong(WiredBalance.DischargeDamage));
        if (!_discharges.TryGetValue((reach, damage), out var charge))
            _discharges[(reach, damage)] = charge = Data.Parm.Weapon(ability.Based!) with { Range = reach, Damage = damage };
        Raise(new GameEvent(GameEventKind.Fired, hero.Id, hero.Position, null, charge.TypeName));
        var inReach = FiledNear(hero.Position, reach + _spatialReach).OfType<Machine>()
            .Where(m => !m.IsDead && m.Inside is null && AreEnemies(hero.Race, m.Race) && m.DistanceTo(hero) <= reach)
            .OrderBy(m => Vector2.DistanceSquared(m.Position, hero.Position)).ThenBy(m => m.Id).Take(WiredBalance.DischargeArcs).ToList();
        foreach (var enemy in inReach)
            Spray(hero, charge, AimPoint(enemy));
        var middle = AimPoint(hero);
        for (var arc = inReach.Count; arc < WiredBalance.DischargeArcs; arc++)
        {
            var angle = MathF.Tau * arc / WiredBalance.DischargeArcs;
            Spray(hero, charge, middle + new Vector3(DetMath.Cos(angle), DetMath.Sin(angle), 0) * reach);
        }
    }

    /// <summary>The hero and the escorts near it get a share of their hit points back at once.</summary>
    private void Supercharge(WiredState state, Machine hero, WiredAbility ability, HeroGear gear)
    {
        Raise(new GameEvent(GameEventKind.Fired, hero.Id, hero.Position, null, ability.Based));
        // In the story the others of the trio are mended with the escorts (they are heroes of their own, not an escort).
        var trio = Story is { } run ? run.Seats.Select(HeroOf).OfType<Machine>().Where(m => m.Id != hero.Id && !m.IsDead) : [];
        foreach (var machine in Escorts(state).Concat(trio).Where(e => e.Inside is null && e.DistanceTo(hero) <= gear.Wide(ability.Reach)).Append(hero).Distinct())
            AddHitPoints(machine, machine.MaxHitPoints * gear.Strong(WiredBalance.SuperchargeHeal));
    }

    /// <summary>A row of real mines across the way to the aim point, in front of the hero. A mine that would lie on blocked ground moves to the nearest free one.</summary>
    private void LayMinefield(Machine hero, Vector2 aim)
    {
        var way = aim - hero.Position;
        var ahead = way.LengthSquared() > 1e-4f ? Vector2.Normalize(way) : new Vector2(DetMath.Cos(hero.Facing), DetMath.Sin(hero.Facing));
        var across = new Vector2(-ahead.Y, ahead.X);
        for (var i = 0; i < WiredBalance.MinesLaid; i++)
        {
            var place = hero.Position + ahead * WiredBalance.MinesAhead + across * ((i - (WiredBalance.MinesLaid - 1) / 2f) * WiredBalance.MineGap);
            var mine = new LandMineState(_nextMineId++, hero.Race, OnFreeGround(place), hero.Owner);
            LandMines.Add(mine);
            Raise(new GameEvent(GameEventKind.MineLaid, hero.Id, mine.Position, mine.Id));
        }
    }

    // ---- the dash ---------------------------------------------------------------------------------

    /// <returns>
    /// null if the hero can dash now, otherwise why not. The HUD asks the same. A chassis with a dash of its own (Old Iron,
    /// the Hornet) always has one, so only a hero with neither hears of thrusters.
    /// </returns>
    public string? WhyNoDash(WiredState state)
    {
        if (HeroOf(state) is not { } hero)
            return "the hero is down";
        if (hero.Inside is not null)
            return "not from inside the pod";
        if (Battle is { } battle && battle.InOpening(Time))
            return "the battle has not begun yet";
        if (state.Build(Data).DashCooldown is null)
            return "the hero has no thrusters";
        if (AnchorPhaseOf(hero) != AnchorPhase.Free)
            return "the Colossus is anchored";
        return Time < state.DashReadyAt ? "that is not ready yet" : null;
    }

    private string? Dash(WiredState state, Vector2 direction)
    {
        if (WhyNoDash(state) is { } why)
            return why;
        var hero = HeroOf(state)!;
        state.DashWay = direction.LengthSquared() > 1e-4f ? Vector2.Normalize(direction) : new Vector2(DetMath.Cos(hero.Facing), DetMath.Sin(hero.Facing));
        state.DashReadyAt = Time + state.Build(Data).DashCooldown!.Value;
        state.DashUntil = Time + WiredBalance.DashTime;
        // Old Iron rams whatever this dash meets, each once.
        if ((BodySpecial(hero) & ChassisSpecial.Plough) != 0)
            BodyOf(hero).Rammed.Clear();
        // Driven, it simply goes on from where it lands; on orders its run would pull it back onto the way it was on.
        if (!hero.DrivenByPlayer)
            StartAfresh(hero);
        Raise(new GameEvent(GameEventKind.WiredDashed, hero.Id, hero.Position));
        return null;
    }

    /// <summary>
    /// While a dash lasts the thrusters throw the hero along, sliding along what is in the way, and an Old Iron rams what
    /// it meets. Tracks that lock hold it where it stands.
    /// </summary>
    private void UpdateDash(WiredState state, Machine hero)
    {
        if (Time >= state.DashUntil || Rooted(hero))
            return;
        SlideOn(hero, state.DashWay * (WiredBalance.DashSpeed * Dt));
        if ((BodySpecial(hero) & ChassisSpecial.Plough) != 0)
            Ram(hero, BodyOf(hero), state.DashWay);
    }
}
