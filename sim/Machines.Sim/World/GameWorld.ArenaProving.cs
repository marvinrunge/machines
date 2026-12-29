using System.Numerics;
using Machines.Import.Model;
using Machines.Sim.Combat;
using Machines.Sim.Survival;

namespace Machines.Sim.World;

/// <summary>
/// The arena's proving ground (<see cref="ArenaOptions.Proving"/>, user 2026-12-28): a growing arena without waves, clock, end or
/// growing. The player is any machine of any line at once, its abilities ready as soon as they are over and nothing hurting it
/// while that is wished for; the other seats stand empty until their heroes are set down as targets or to fight, and troops and
/// either boss come when they are called. All of it goes through commands, so a recording of it plays back.
/// </summary>
public sealed partial class GameWorld
{
    /// <summary>How far before the lair a hero is set when it calls a boss: outside of where that wakes.</summary>
    private const float BeforeTheBoss = 34;

    /// <summary>Whether a player's seat on the proving ground is one whose hero comes only when it is set down.</summary>
    private bool IsGuest(PlayerId player) => Arena?.Proving is not null && Players.ById.Any(row => row.Id == player && row.Kind == PlayerKind.Bot);

    /// <summary>The player begins in the middle, on open ground.</summary>
    private void OpenArenaProving(BattleRun battle, ArenaRun arena)
    {
        foreach (var player in arena.Heroes.Keys.Where(p => !IsGuest(p)).ToList())
        {
            if (HeroOf(player) is { } hero)
                BeforeBoss(battle, arena, hero);
        }
    }

    /// <summary>A tick of it, before the arena's own.</summary>
    private void UpdateArenaProving(ArenaRun arena, ArenaProving proving)
    {
        arena.NextWave = float.PositiveInfinity;
        if (arena.BossMachine is not null)
            proving.Called = null;
        else if (proving.Called is null)
            arena.BossAt = float.PositiveInfinity;
        foreach (var (player, hero) in arena.Heroes)
        {
            if (IsGuest(player))
                continue;
            var state = Wired!.Heroes[player];
            SetBank(state, ProvingBank);
            state.InvulnerableUntil = proving.Shield ? float.MaxValue : 0;
            if (!proving.Free)
                continue;
            Array.Clear(hero.ReadyAt);
            hero.MineStock = hero.MineStore;
            hero.RecallReadyAt = 0;
            state.AbilityReadyAt.Clear();
            state.AbilityReadyWave.Clear();
        }
        proving.Still.RemoveWhere(id => Find<Machine>(id) is null or { IsDead: true });
        foreach (var id in proving.Still)
        {
            // It has nothing to fire, but it would still run from what hits it.
            if (Find<Machine>(id) is { Order: not IdleOrder } still)
                StartAfresh(still);
        }
    }

    private string? ApplyArenaProving(WiredState state, ArenaProvingCommand command)
    {
        if (Arena is not { Proving: { } proving } arena)
            return "this is not the proving ground";
        switch (command)
        {
            case ArenaProvingRulesCommand rules:
                (proving.Free, proving.Shield) = (rules.Free, rules.Shield);
                return null;
            case ArenaProvingHeroCommand hero:
                return TryOn(arena, state, hero);
            case ArenaProvingGuestsCommand guests:
                return SetDownGuests(arena, proving, state, guests);
            case ArenaProvingTroopsCommand troops:
                return SetDownTroops(arena, proving, state, troops.Still);
            case ArenaProvingBossCommand boss:
                if (ArenaBosses.All.FirstOrDefault(b => b.Id == boss.Boss) is not { } kind)
                    return "no such machine";
                if (arena.BossMachine is not null || proving.Called is not null)
                    return "there is a boss on the ground already";
                if (HeroOf(state) is not { } caller)
                    return "the hero is down";
                (proving.Called, arena.BossAt, arena.BossTold, arena.BossCame) = (kind, Time, true, 0);
                BeforeBoss(Battle!, arena, caller);
                return null;
            case ArenaProvingClearCommand:
                foreach (var machine in Machines.Where(m => !m.IsDead && (IsGuest(m.Owner) || IsArenaMachine(m))))
                    (machine.HitPoints, machine.LastHitBy, machine.LastHitByPlayer) = (0, null, null);
                return null;
            default:
                return $"unknown command {command.GetType().Name}";
        }
    }

    /// <summary>The hero is another machine where it stands: its line's, its variant's and its level's, with the choices named and all else ready.</summary>
    private string? TryOn(ArenaRun arena, WiredState state, ArenaProvingHeroCommand asked)
    {
        if (WhyNoForm(asked.Line, asked.Variant, asked.Level) is { } why)
            return why;
        if (asked.WeaponMk is < 1 or > WiredBalance.MostMk || asked.First is < -1 or > 1 || asked.Second is < -1 or > 1)
            return "nothing to choose";
        var machine = HeroOf(state);
        if (machine is not null && arena.Heroes[state.Player].Powers.Moving(Time))
            return "not now";
        if (machine is not null)
            CutLoose(machine);
        state.DashUntil = 0;
        Become(arena, state, asked.Line, asked.Variant, asked.Level, asked.WeaponMk, machine);
        var hero = arena.Heroes[state.Player];
        for (var stage = 1; stage <= hero.Stage; stage++)
            hero.Choices[stage - 1] = stage == 1 ? asked.First : asked.Second;
        if (machine is not null)
            (machine.HitPoints, machine.Armour) = (machine.MaxHitPoints, machine.MaxArmour);
        return null;
    }

    private static string? WhyNoForm(string line, string variant, int level) =>
        ArenaLines.Find(line) is not { } found || !found.Variants.Any(v => v.Id == variant) || level is < 1 or > ArenaBalance.MostLevel ? "no such machine" : null;

    private void Become(ArenaRun arena, WiredState state, string line, string variant, int level, int mk, Machine? machine)
    {
        var grown = ArenaLines.Find(line)!;
        var armed = grown.Variant(variant);
        // On another stage or variant of its line it keeps the core it has.
        var core = arena.Heroes.GetValueOrDefault(state.Player)?.Core is { } worn && ArenaCores.Find(worn)!.Line == line && ArenaLines.StageAt(level) >= ArenaCores.FromStage ? worn : null;
        var hero = arena.Heroes[state.Player] = new ArenaHero(ArenaLines.Machine(grown, armed, 0), grown, armed) { Level = level, WeaponMk = mk, Core = core };
        Change(state, hero, ArenaLines.StageAt(level), machine);
    }

    /// <summary>Heroes of the empty seats of a team are set down before the player's, side by side: enemies looking at it, mates the way it looks.</summary>
    private string? SetDownGuests(ArenaRun arena, ArenaProving proving, WiredState state, ArenaProvingGuestsCommand asked)
    {
        if (WhyNoForm(asked.Line, asked.Variant, asked.Level) is { } why)
            return why;
        if (HeroOf(state) is not { } hero)
            return "the hero is down";
        var own = Battle!.TeamOf(state.Player);
        var seats = Battle.Members[asked.Mates ? own : 1 - own].Where(p => IsGuest(p) && HeroOf(p) is null).Take(Math.Max(0, asked.Count)).ToList();
        if (asked.Count < 1 || seats.Count < asked.Count)
            return "there are enough machines on the ground";
        for (var i = 0; i < seats.Count; i++)
        {
            var guest = Wired!.Heroes[seats[i]];
            Become(arena, guest, asked.Line, asked.Variant, asked.Level, 1, null);
            var build = guest.Build(Data);
            var machine = AddHero(guest.Race, SpotBefore(hero, asked.Still || asked.Mates, i, seats.Count, 14, Machine.RadiusOf(build.Stats)), build, guest.Player);
            machine.Size = guest.Form!.Machine.Size;
            machine.Facing = hero.Facing + (asked.Mates ? 0 : MathF.PI);
            (guest.Hero, guest.RespawnAt, guest.InvulnerableUntil) = (machine.Id, null, 0);
            if (asked.Still)
            {
                RemoveBot(guest.Player);
                proving.Still.Add(machine.Id);
            }
            else
            {
                AddBot(guest.Player);
                machine.DefCon = DefCon.High;
            }
        }
        return null;
    }

    /// <summary>A wave's five troops of the other team.</summary>
    private string? SetDownTroops(ArenaRun arena, ArenaProving proving, WiredState state, bool still)
    {
        if (HeroOf(state) is not { } hero)
            return "the hero is down";
        var team = 1 - Battle!.TeamOf(state.Player);
        if (arena.Troops.Count >= ArenaProving.MostTroops)
            return "there are enough machines on the ground";
        ArenaTroopKind[] kinds = [ArenaCatalogue.Rifleman, ArenaCatalogue.Heavy, ArenaCatalogue.Rifleman, ArenaCatalogue.Heavy, ArenaCatalogue.Rifleman];
        for (var i = 0; i < kinds.Length; i++)
        {
            var machine = AddArenaMachine(Battle.Teams[team][0], SpotBefore(hero, still, i, kinds.Length, 6, 2), kinds[i], 1, ArenaBalance.TroopSpeed);
            machine.Facing = hero.Facing + MathF.PI;
            arena.Troops.Add(new ArenaTroop(machine, kinds[i], team, 0, 0, kinds[i].Damage) { StirredAt = Time });
            if (still)
                proving.Still.Add(machine.Id);
        }
        return null;
    }

    private Vector2 SpotBefore(Machine hero, bool near, int place, int count, float apart, float room)
    {
        var ahead = Ahead(hero.Facing);
        var aside = (place - (count - 1) / 2f) * apart;
        return FreeSpotNear(hero.Position + ahead * (near ? WiredProving.StillAhead : WiredProving.FightingAhead) + new Vector2(-ahead.Y, ahead.X) * aside, MathF.Max(1, room));
    }

    /// <summary>A troop here has no lane to march down: it goes for the nearest enemy there is.</summary>
    private void DriveLooseTroop(ArenaProving proving, ArenaTroop troop)
    {
        var machine = troop.Machine;
        if (proving.Still.Contains(machine.Id)
            || machine.Order is AttackOrder { Target: var id } && FindTarget(id) is Machine { IsDead: false } held && AreEnemies(machine.Race, held.Race))
            return;
        if (NearestEnemy(machine, 200, accept: a => a is Machine) is { } mark)
            Send(machine, new AttackOrder(mark.Id), mark.Position);
    }

    /// <summary>A hero stands on its own side of the boss' lair, looking at it.</summary>
    private void BeforeBoss(BattleRun battle, ArenaRun arena, Machine hero)
    {
        var lair = arena.Map.Boss.Position;
        var back = Vector2.Normalize(arena.Core(battle.TeamOf(hero.Owner)).Building.Position - lair);
        PutAt(hero, FreeSpotFor(lair + back * BeforeTheBoss, hero.Radius, MobilityOf(hero), hero), DetMath.Atan2(-back.Y, -back.X));
    }

    /// <summary>A machine is somewhere else all at once; the wheel stays its driver's, only its way and the fight it was in are over.</summary>
    private void PutAt(Machine machine, Vector2 position, float facing)
    {
        machine.Order = Order.Idle;
        machine.Path.Clear();
        machine.PathIndex = 0;
        _motion.Remove(machine.Id);
        (machine.Position, machine.Facing) = (position, facing);
    }
}
