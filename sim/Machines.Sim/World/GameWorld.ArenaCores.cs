using System.Numerics;
using Machines.Sim.Combat;
using Machines.Sim.Survival;

namespace Machines.Sim.World;

/// <summary>
/// What a hero is driven to by its modules and its core (<see cref="MatchOptions.Builds"/>, docs/KAMPF-PLAN.md): critical hits and
/// what goes past the armour, wherever there are heroes, and in a growing arena the six places for modules, the buying of a core
/// and what the cores do that is no ability's own (GameWorld.ArenaPowers has those).
/// </summary>
public sealed partial class GameWorld
{
    /// <summary>Whether the heroes of this arena have cores and six places for modules.</summary>
    public bool Cores => Growing && Options.Builds;

    /// <summary>What the modules of a player's hero make of its hits and abilities; nothing for one that has no hero.</summary>
    private HeroGear GearOf(PlayerId? player) => player is { } id && Wired?.Heroes.GetValueOrDefault(id) is { } state ? state.Build(Data).Gear : default;

    /// <summary>Whether a hit is one of a hero's own weapons, which its modules and its core count for: no ability's, no mine's and not the virus draining.</summary>
    private static bool IsShot(string? weapon) => weapon is not null && weapon != SkillWeapon && weapon != LandMineBlast && weapon != VirusRules.Weapon;

    /// <summary>What a critical hit makes of a shot; 1 for one that is none. Nothing is drawn for a hero without a chance of one.</summary>
    private float CritShare(Actor target, Actor? shooter, string? weapon)
    {
        if (!IsShot(weapon) || shooter is null || HeroStateOf(shooter) is not { } state)
            return 1;
        var chance = state.Build(Data).Gear.Crit;
        var critical = false;
        if (target is Machine && GrownHero(shooter) is { } hero && hero.Is("sharpshooter") && ++hero.Powers.Shots >= ArenaCores.SharpshooterEvery)
        {
            hero.Powers.Shots = 0;
            critical = true;
        }
        if (chance > 0)
            critical |= Random.NextSingle() < chance;
        if (!critical)
            return 1;
        Raise(new GameEvent(GameEventKind.WiredCritical, target.Id, target.Position, shooter.Id, weapon, Player: state.Player));
        return WiredBalance.CritDamage;
    }

    /// <summary>The points of a hit that go past the armour whatever there is of it: the original's one, and a hero's share.</summary>
    private int PastArmour(int damage, Actor? shooter, string? weapon)
    {
        if (damage <= 1 || !IsShot(weapon) || shooter is null || HeroStateOf(shooter) is not { } state || state.Build(Data).Gear.Pierce is not (> 0 and var pierce))
            return 1;
        return 1 + WholeDamage((damage - 1) * pierce);
    }

    // ---- a core -------------------------------------------------------------------------------------

    /// <returns>null if a hero can buy a core now, otherwise why not. The shop asks the same.</returns>
    public string? WhyNoCore(WiredState state, ArenaCore core)
    {
        if (!Cores || Arena!.Heroes.GetValueOrDefault(state.Player) is not { Line: { } line } hero || core.Line != line.Id)
            return "that is not for sale";
        if (hero.Is(core.Id))
            return "that is its core already";
        if (hero.Stage < ArenaCores.FromStage)
            return "from the second stage on";
        if (hero.Powers.Busy(Time) || HeroOf(state) is { } machine && AnchorPhaseOf(machine) != AnchorPhase.Free)
            return "not now";
        return Bank(state) < state.Priced(ArenaCores.Price) ? "not enough BMUs" : null;
    }

    private string? BuyCore(WiredState state, ArenaCore core)
    {
        if (WhyNoCore(state, core) is { } why)
            return why;
        Charge(state, state.Priced(ArenaCores.Price));
        SetCore(state, Arena!.Heroes[state.Player], core.Id);
        return null;
    }

    private void SetCore(WiredState state, ArenaHero hero, string? core)
    {
        hero.Core = core;
        hero.MineStock = Math.Min(hero.MineStock, hero.MineStore);
        state.Form = hero.Form = hero.Form with { Core = core };
        Wear(state, state.Loadout);
    }

    /// <summary>
    /// The share of a hit the two heroes' cores make of it: a weakened prey for an executioner, a Reaper just landed, a troop on
    /// strings, and whoever stands behind an anchored fortress.
    /// </summary>
    private float CoreShare(Actor target, Actor? shooter)
    {
        if (!Cores || target is not Machine machine)
            return 1;
        var (arena, share) = (Arena!, 1f);
        if (GrownHero(shooter) is { } dealer && dealer.Is("executioner") && machine.HitPoints < machine.MaxHitPoints * ArenaCores.ExecutionBelow)
            share *= ArenaCores.ExecutionShare;
        else if (shooter is Machine && arena.Troops.Find(t => t.Machine == shooter) is { Puppet: true })
            share *= ArenaCores.PuppetDamage;
        var struck = GrownHero(machine);
        if (struck is not null && struck.Powers.ShadeUntil > Time)
            share *= ArenaCores.ShadeShare;
        if (struck is null && arena.Troops.Find(t => t.Machine == machine) is { Puppet: true })
            share *= ArenaCores.PuppetTakes;
        foreach (var (player, hero) in arena.Heroes)
        {
            if (!hero.Is("fortress") || HeroOf(player) is not { } wall || wall == machine || AreEnemies(wall.Race, machine.Race) || AnchorPhaseOf(wall) != AnchorPhase.Anchored)
                continue;
            var to = machine.Position - wall.Position;
            if (to.Length() - machine.Radius <= ArenaCores.FortressReach && Vector2.Dot(to, Ahead(Heading(wall))) < 0)
            {
                share *= ArenaCores.FortressShare;
                break;
            }
        }
        return share;
    }

    /// <summary>What a hero's core does by itself each tick: a barrage grows while it stands and is lost when it drives.</summary>
    private void UpdateCore(ArenaHero hero, Machine machine)
    {
        if (!hero.Is("barrage"))
            return;
        var powers = hero.Powers;
        var stood = Vector2.DistanceSquared(machine.Position, powers.StoodAt) < 0.0025f;
        powers.StoodAt = machine.Position;
        powers.Stood = stood ? MathF.Min(ArenaCores.BarrageTime, powers.Stood + Dt) : 0;
        Hasten(machine, ArenaCores.BarrageHaste * powers.Stood / ArenaCores.BarrageTime);
    }

    /// <summary>A machine's guns reload faster this tick, by a share.</summary>
    private static void Hasten(Machine machine, float share)
    {
        foreach (var weapon in machine.Weapons.Concat(machine.AutoGuns.SelectMany(a => a.Weapons)))
        {
            if (weapon.Reload > 0)
                weapon.Reload -= Dt * share;
        }
    }

    /// <summary>The field of splinters a grenadier's grenade leaves: it hurts and slows who is in it.</summary>
    private void Splinter(ArenaZone field, List<Machine> victims, float time)
    {
        foreach (var victim in victims)
        {
            Strike(field.Owner, victim, ArenaCores.SplinterDamage * field.Share * time);
            Slow(victim, ArenaCores.SplinterSlow, ArenaCores.SplinterSlowTime);
        }
    }

    /// <summary>A mason's wall mends the heroes and troops of its team near it.</summary>
    private void MendAtWall(ArenaRun arena, ArenaZone wall)
    {
        if (!arena.Heroes[wall.Owner].Is("mason"))
            return;
        var across = new Vector2(-wall.Way.Y, wall.Way.X);
        var mend = arena.Heroes[wall.Owner].Gear.Strong(ArenaCores.MasonMend) * Dt;
        foreach (var machine in Battle!.Members[wall.Team].Select(HeroOf).OfType<Machine>().Concat(arena.Troops.Where(t => t.Team == wall.Team).Select(t => t.Machine)))
        {
            if (machine.IsDead || machine.Inside is not null)
                continue;
            var to = machine.Position - wall.At;
            var nearest = wall.At + across * Math.Clamp(Vector2.Dot(to, across), -wall.Radius, wall.Radius);
            if (Vector2.Distance(machine.Position, nearest) - machine.Radius <= ArenaCores.MasonReach)
                AddHitPoints(machine, machine.MaxHitPoints * mend);
        }
    }
}
