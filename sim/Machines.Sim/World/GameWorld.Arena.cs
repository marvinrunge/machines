using System.Numerics;
using Machines.Import.Model;
using Machines.Sim.Combat;
using Machines.Sim.Survival;

namespace Machines.Sim.World;

/// <summary>
/// Arena (user 2026-12-24: "Arena-Modus 3 gegen 3"): a battle (<see cref="Battle"/>) of three against three with two lanes down
/// which troops march, towers and a gate on each, two points and a neutral boss between them, and a core at either end whose
/// fall decides it. Heroes grow and shop within the match. What it shares with a battle is there: the seats, the bots' frame,
/// the opening, the end; the heroes and their shop are Wired's. Nothing here runs without <see cref="Arena"/>. Troops and the
/// boss are in GameWorld.ArenaTroops.cs, the rules in renders/concepts/arena/spec.md.
/// </summary>
public sealed partial class GameWorld
{
    /// <summary>The arena, in an arena; null in every other match, battles included.</summary>
    public ArenaRun? Arena { get; private set; }

    /// <summary>The hero a player has in the arena, with its level and what it did.</summary>
    public ArenaHero? ArenaHeroOf(PlayerId player) => Arena?.Heroes.GetValueOrDefault(player);

    // ---- the start ---------------------------------------------------------------------------------

    /// <summary>
    /// Sets the arena's buildings down as its map has them (<see cref="ArenaMap.Load"/>), before the heroes are; the cores are
    /// the teams' pods. The boss' race joins the match, an enemy of both and nobody's.
    /// </summary>
    internal void StartArena(BattleRun battle, ArenaMap map)
    {
        var arena = Arena = new ArenaRun(map, battle.Options.Arena!);
        Races[map.Neutral] = new RaceState(map.Neutral, Controller.Ai);
        BuildingPlans[map.Neutral] = [];
        for (var team = 0; team < 2; team++)
        {
            var home = map.Base(team);
            battle.Pods[team] = Put(ArenaKind.Core, team, -1, 0, home.Core).Id;
            for (var i = 0; i < home.Towers.Count; i++)
                Put(ArenaKind.BaseTower, team, -1, i, home.Towers[i]);
            for (var lane = 0; lane < map.Lanes.Count; lane++)
            {
                var side = team == 0 ? map.Lanes[lane].A : map.Lanes[lane].B;
                Put(ArenaKind.Gate, team, lane, 0, side.Gate);
                for (var i = 0; i < side.Towers.Count; i++)
                    Put(ArenaKind.Tower, team, lane, i, side.Towers[i]);
            }
        }
        arena.NextWave = battle.OpeningEnds + ArenaBalance.FirstWave;
        arena.BossAt = battle.OpeningEnds + (arena.Options.Boss is null ? ArenaBalance.BossFirst : ArenaCatalogue.TriedBossAfter);

        ArenaBuilding Put(ArenaKind kind, int team, int lane, int place, ArenaPlace at)
        {
            var works = ArenaCatalogue.Works(kind, place);
            var built = new ArenaBuilding(AddArenaWorks(battle.Teams[team][0], works, at, kind is ArenaKind.Tower or ArenaKind.BaseTower ? arena.Options.TurretSize : 1), kind, team, lane, place, works);
            arena.Buildings.Add(built);
            return built;
        }
    }

    /// <summary>One of the arena's buildings: the original's in shape and place, with the arena's strength, and a tower's weapons tuned.</summary>
    private Construction AddArenaWorks(Race race, ArenaWorks works, ArenaPlace at, float size = 1, bool complete = true)
    {
        var spec = Data.Parm.Construction(works.SubType is null ? works.Type : $"{works.Type} {works.SubType}");
        var stats = spec.Level(works.Level) with { HitPoints = works.HitPoints, Armour = works.Armour };
        var building = new Construction(_nextId++, race, at.Position, spec, stats, at.Turn, size) { WeaponCombo = works.Combo };
        if (complete)
            building.MakeComplete();
        if (works.Combo is { } combo)
        {
            foreach (var (mounting, weapon) in WeaponCombos.Split(combo))
                building.Weapons.Add(new WeaponMount(mounting, Data.Parm.Weapon(weapon) with { Damage = works.Damage, Range = works.Range }));
        }
        _actors.Add(building.Id, building);
        Nav.SetBuilding(building.Footprint, present: true);
        return building;
    }

    /// <summary>A hero of the arena gets its form, its purse and its bank; every hero has its own.</summary>
    private void EnterArena(WiredState state, BattleHero hero)
    {
        var line = Growing ? ArenaLines.Starting(hero.Chassis)! : null;
        var variant = line?.Variant(hero.Variant);
        var entered = line is null ? new ArenaHero(ArenaCatalogue.Machine(hero.Chassis)!) : new ArenaHero(ArenaLines.Machine(line, variant!, 0), line, variant);
        Arena!.Heroes[state.Player] = entered;
        if (Arena.Options.Level > 1)
            (entered.Level, entered.Form) = (Arena.Options.Level, new ArenaForm(entered.Machine, Arena.Options.Level));
        state.Form = entered.Form;
        if (Cores)
            state.Loadout = state.Loadout.OnChassis(state.Loadout.Chassis, ArenaCores.ModulePlaces);
        (state.OwnBank, state.Bank) = (true, ArenaBalance.StartCredits);
    }

    // ---- a tick ------------------------------------------------------------------------------------

    /// <summary>A tick of the arena once its opening is over.</summary>
    private void UpdateArena(BattleRun battle, ArenaRun arena)
    {
        if (arena.Proving is { } proving)
            UpdateArenaProving(arena, proving);
        NoteFallenBuildings(battle, arena);
        UpdateTroops(arena);
        if (Growing)
            UpdateBossFight(arena);
        else
            UpdateBoss(arena);
        UpdatePoints(battle, arena);
        if (Growing)
        {
            UpdateZones(arena);
            UpdateTurrets(arena);
        }
        foreach (var (player, hero) in arena.Heroes)
            UpdateArenaHero(battle, arena, player, hero);
        foreach (var building in arena.Buildings)
        {
            if (building is { Kind: ArenaKind.Core, Down: false } && Time - building.LastHitAt > ArenaBalance.CoreQuiet)
                AddHitPoints(building.Building, building.Building.MaxHitPoints * ArenaBalance.CoreMend * Dt);
        }
    }

    private void UpdateArenaHero(BattleRun battle, ArenaRun arena, PlayerId player, ArenaHero hero)
    {
        var state = Wired!.Heroes[player];
        var team = battle.TeamOf(player);
        var share = battle.Bots.Contains(player) ? ArenaBalance.BotIncome(arena.Options.Bots) : 1;
        Pay(state, hero, (ArenaBalance.Income + ArenaBalance.IncomePerPoint * arena.PointsOf(team)) * share * Dt);
        if (Growing)
            FillMines(hero);
        if (HeroOf(state) is not { } machine)
        {
            hero.RecallAt = null;
            if (Growing)
            {
                hero.Powers.End();
                UpdateStage(state, hero, null);
            }
            return;
        }
        if (Growing)
        {
            UpdatePowers(state, hero, machine);
            UpdateHealingGun(battle, hero, machine);
            UpdateCore(hero, machine);
            UpdateStage(state, hero, machine);
        }
        Learn(state, hero, ArenaBalance.XpIncome * Dt);
        if (AtHome(state, machine))
        {
            AddHitPoints(machine, machine.MaxHitPoints * ArenaBalance.Mend * Dt);
            if (machine.Armour < machine.MaxArmour)
                machine.ArmourRegen += machine.MaxArmour * ArenaBalance.Mend * Dt;
        }
        UpdateRecall(state, hero, machine);
    }

    /// <summary>Whether a hero stands at its own core, where it mends and shops.</summary>
    public bool AtHome(WiredState state, Machine hero) =>
        Arena is { } arena && WiredPod(state) is { } core
        && hero.DistanceTo(core) <= arena.Map.Base(Battle!.TeamOf(state.Player)).ShopRadius - core.Radius;

    private static void Pay(WiredState state, ArenaHero hero, float credits)
    {
        state.Bank += credits;
        hero.Earned += credits;
    }

    /// <summary>XP for a hero, and the levels they come to: its machine grows where it stands, by as much as it gains.</summary>
    private void Learn(WiredState state, ArenaHero hero, float xp)
    {
        if (hero.XpNeeded == 0 || Arena!.Proving is not null)
            return;
        hero.Xp += xp;
        while (hero.XpNeeded is > 0 and var needed && hero.Xp >= needed)
        {
            hero.Xp -= needed;
            hero.Level++;
            state.Form = hero.Form = new ArenaForm(hero.Machine, hero.Level) { Core = hero.Core };
            var machine = HeroOf(state);
            machine?.Grow(state.Build(Data).Stats);
            Raise(new GameEvent(GameEventKind.ArenaLevelUp, machine?.Id ?? 0, machine?.Position ?? Vector2.Zero, Detail: hero.Level.ToString(), Player: state.Player));
        }
        if (hero.XpNeeded == 0)
            hero.Xp = 0;
    }

    /// <summary>Credits for a deed, with the word of it for the player's screen.</summary>
    private void Reward(PlayerId player, float credits, float xp, Vector2 where)
    {
        var (state, hero) = (Wired!.Heroes[player], Arena!.Heroes[player]);
        if (Arena.Proving is not null)
            return;
        if (Battle!.Bots.Contains(player))
            credits *= ArenaBalance.BotIncome(Arena.Options.Bots);
        Pay(state, hero, credits);
        Learn(state, hero, xp);
        if ((int)credits > 0)
            Raise(new GameEvent(GameEventKind.ArenaPaid, state.Hero ?? 0, where, Detail: ((int)credits).ToString(), Player: player));
    }

    // ---- the way home ------------------------------------------------------------------------------

    /// <returns>null if a hero can be called back to its core now, otherwise why not.</returns>
    public string? WhyNoRecall(WiredState state)
    {
        if (Arena is not { } arena || arena.Heroes.GetValueOrDefault(state.Player) is not { } hero)
            return "only in the arena";
        if (Battle is { Over: true })
            return "the battle is over";
        if (HeroOf(state) is not { } machine)
            return "the hero is down";
        if (AtHome(state, machine))
            return "the hero is at its core";
        return Time < hero.RecallReadyAt ? "that is not ready yet" : null;
    }

    private string? Recall(WiredState state, bool on)
    {
        if (Arena?.Heroes.GetValueOrDefault(state.Player) is not { } hero)
            return "only in the arena";
        if (!on)
        {
            hero.RecallAt = null;
            return null;
        }
        if (hero.RecallAt is not null)
            return null;
        if (WhyNoRecall(state) is { } why)
            return why;
        var machine = HeroOf(state)!;
        hero.RecallAt = Time + ArenaBalance.RecallTime;
        hero.RecallFrom = machine.Position;
        Raise(new GameEvent(GameEventKind.ArenaRecall, machine.Id, machine.Position, Detail: "start", Player: state.Player));
        return null;
    }

    /// <summary>A hero on its way home stands still, unharmed and silent until the time is up, then stands at its core.</summary>
    private void UpdateRecall(WiredState state, ArenaHero hero, Machine machine)
    {
        if (hero.RecallAt is not { } at)
            return;
        var since = at - ArenaBalance.RecallTime;
        if (state.LastHitAt > since || state.LastShotAt > since + 0.5f || Vector2.DistanceSquared(machine.Position, hero.RecallFrom) > 4)
        {
            hero.RecallAt = null;
            Raise(new GameEvent(GameEventKind.ArenaRecall, machine.Id, machine.Position, Detail: "broken", Player: state.Player));
            return;
        }
        if (Time < at || WiredPod(state) is not { } core)
            return;
        hero.RecallAt = null;
        hero.RecallReadyAt = Time + ArenaBalance.RecallWait;
        var from = machine.Position;
        PutAt(machine, BattleSpot(core, machine.Radius, BattlePod(1 - Battle!.TeamOf(state.Player))?.Position, out var facing), facing);
        Raise(new GameEvent(GameEventKind.ArenaRecall, machine.Id, from, Detail: "home", Player: state.Player));
    }

    // ---- the points ---------------------------------------------------------------------------------

    /// <summary>Heroes of one team alone in a point's circle take it, first out of the other team's hands; heroes of both hold it as it is.</summary>
    private void UpdatePoints(BattleRun battle, ArenaRun arena)
    {
        for (var index = 0; index < arena.Points.Count; index++)
        {
            var point = arena.Points[index];
            var inside = new int[2];
            for (var team = 0; team < 2; team++)
            {
                foreach (var player in battle.Members[team])
                {
                    if (HeroOf(player) is { Inside: null } hero && Vector2.Distance(hero.Position, point.Place.Position) <= point.Place.Radius)
                        inside[team]++;
                }
            }
            point.Contested = inside[0] > 0 && inside[1] > 0;
            if (point.Contested)
                continue;
            var taker = inside[0] > 0 ? 0 : inside[1] > 0 ? 1 : -1;
            // Left alone it goes back to whose it is.
            var goal = taker >= 0 ? taker == 0 ? -1f : 1f : point.Owner < 0 ? 0 : point.Owner == 0 ? -1f : 1f;
            var step = Dt / ArenaBalance.CaptureTime * (taker < 0 ? 0.5f : 1 + ArenaBalance.CaptureFurther * (inside[taker] - 1));
            var before = point.Held;
            point.Held = before < goal ? MathF.Min(goal, before + step) : MathF.Max(goal, before - step);
            point.Taking = taker >= 0 && point.Owner != taker ? taker : -1;
            if (point.Owner >= 0 && taker >= 0 && taker != point.Owner && (point.Owner == 0 ? point.Held >= 0 : point.Held <= 0))
            {
                Raise(new GameEvent(GameEventKind.ArenaPointLost, 0, point.Place.Position, point.Owner, index.ToString()));
                point.Owner = -1;
            }
            if (taker < 0 || point.Owner == taker || point.Held != goal)
                continue;
            point.Owner = taker;
            point.Taking = -1;
            Raise(new GameEvent(GameEventKind.ArenaPointTaken, 0, point.Place.Position, taker, index.ToString()));
            foreach (var player in battle.Members[taker])
            {
                if (HeroOf(player) is { Inside: null } hero && Vector2.Distance(hero.Position, point.Place.Position) <= point.Place.Radius)
                {
                    arena.Heroes[player].Points++;
                    Reward(player, 40, 50, point.Place.Position);
                }
            }
        }
    }

    // ---- buildings ----------------------------------------------------------------------------------

    /// <summary>A building that fell pays the other team, all of it the same, and whoever stood near learns from it.</summary>
    private void NoteFallenBuildings(BattleRun battle, ArenaRun arena)
    {
        foreach (var building in arena.Buildings)
        {
            if (building.Down || !building.Building.IsDead)
                continue;
            building.Down = true;
            var winners = 1 - building.Team;
            Raise(new GameEvent(GameEventKind.ArenaBuildingFell, building.Id, building.Building.Position, building.Team, $"{building.Kind}:{building.Lane}",
                By: building.Building.LastHitByPlayer is { } last && arena.Heroes.ContainsKey(last) ? last : null));
            if (building.Building.LastHitByPlayer is { } by && battle.TeamOf(by) == winners)
                arena.Heroes[by].Buildings++;
            foreach (var player in battle.Members[winners])
                Reward(player, building.Works.Credits, building.Works.Xp, building.Building.Position);
        }
    }

    /// <summary>Whether a battle leaves a building alone: always, but for the arena's own while they can be hurt (<see cref="ArenaRun.Open"/>).</summary>
    private bool BattleSpares(Construction building) =>
        Battle is not null && !(Arena?.Find(building.Id) is { } works && Arena.Open(works) && !(Arena.Proving is not null && works.Kind == ArenaKind.Core))
        && TurretOf(building) is null;

    /// <summary>
    /// What a hit of the arena's comes to: a hero's by its level, its team's points and the boss' fall, and less on a building
    /// without troops beside it; a troop's by its own share; a tower's more for each it has hit the same hero with.
    /// </summary>
    private float ArenaShare(Actor target, Actor? shooter, string? weapon)
    {
        var (battle, arena) = (Battle!, Arena!);
        var share = 1f;
        if (HeroStateOf(shooter) is { } state && arena.Heroes.GetValueOrDefault(state.Player) is { } hero)
        {
            var team = battle.TeamOf(state.Player);
            share *= ArenaBalance.Damage(hero.Level) * arena.DamageOf(team, Time);
            if (battle.Bots.Contains(state.Player))
                share *= ArenaBalance.BotDamage(arena.Options.Bots);
            if (target is Construction building && TurretOf(building) is null)
            {
                if (!arena.Troops.Exists(t => t.Team == team && !t.Machine.IsDead && t.Machine.DistanceTo(building) <= ArenaBalance.GuardReach))
                    share *= ArenaBalance.WithoutTroops;
                // The great abilities are for machines: an ion strike would else take a gate by itself.
                if (weapon is "ION_ORBITAL_CANNON" or "VORTEX")
                    share *= 0.1f;
            }
        }
        else if (shooter is Machine machine)
        {
            if (arena.Troops.Find(t => t.Machine == machine) is { } troop)
                share *= troop.Damage;
            else if (machine == arena.BossMachine && !Growing)
                share *= ArenaCatalogue.Boss.Damage;
        }
        else if (shooter is Construction tower && arena.Find(tower.Id) is { } works && HeroStateOf(target) is not null)
        {
            works.Heat = works.HeatTarget == target.Id ? works.Heat + 1 : 0;
            works.HeatTarget = target.Id;
            share *= 1 + MathF.Min(ArenaBalance.MostTowerHeat, works.Heat * ArenaBalance.TowerHeat);
        }
        if (target is Construction old && arena.Find(old.Id) is not null)
            share *= ArenaBalance.Wear(battle.Elapsed / 60);
        return share;
    }

    /// <summary>
    /// A hit landed in the arena: on a hero it counts towards its fall for whoever dealt it, and has the towers near turn on
    /// them; on a building its team is told now and then; the boss remembers it was provoked.
    /// </summary>
    private void ArenaStruck(Actor target, int lost, Race? by, PlayerId? hitter)
    {
        var (battle, arena) = (Battle!, Arena!);
        if (battle.Over || by is not { } race || !AreEnemies(race, target.Race))
        {
            if (!battle.Over && target is Machine { IsDead: true } alone && HeroStateOf(alone) is { } fallen)
                HeroFell(battle, arena, fallen, alone, by);
            return;
        }
        var dealer = hitter is { } player && arena.Heroes.ContainsKey(player) && Players.RaceOf(player) == race ? player : (PlayerId?)null;
        if (target == arena.BossMachine)
        {
            arena.BossHitAt = Time;
            if (Growing && dealer is { } fighter)
                BossHurt(arena, arena.BossMachine, lost, fighter);
        }
        if (arena.Find(target.Id) is { } building)
        {
            building.LastHitAt = Time;
            if (dealer is { } attacker)
                arena.Heroes[attacker].BuildingDamage += lost;
            if (Time - building.ToldAt > 15 && !target.IsDead)
            {
                building.ToldAt = Time;
                Raise(new GameEvent(GameEventKind.ArenaUnderAttack, target.Id, target.Position, building.Team, $"{building.Kind}:{building.Lane}"));
            }
        }
        if (target is not Machine hero || HeroStateOf(hero) is not { } state)
            return;
        if (dealer is { } enemy)
        {
            battle.Tally[enemy].Damage += lost;
            arena.Heroes[state.Player].HitBy[enemy] = Time;
            (arena.Heroes[enemy].AngeredAt, arena.Heroes[enemy].AngeredWhere) = (Time, hero.Position);
        }
        if (hero.IsDead)
            HeroFell(battle, arena, state, hero, by);
    }

    /// <summary>
    /// A hero fell: the kill is the enemy hero's that hit it last within <see cref="ArenaBalance.AssistTime"/>, whoever dealt
    /// the last blow (a tower or a troop may), and the others that did in that time assisted.
    /// </summary>
    private void HeroFell(BattleRun battle, ArenaRun arena, WiredState state, Machine hero, Race? by)
    {
        var fallen = arena.Heroes[state.Player];
        var recent = fallen.HitBy.Where(h => Time - h.Value <= ArenaBalance.AssistTime).OrderByDescending(h => h.Value).ThenBy(h => h.Key).Select(h => h.Key).ToList();
        fallen.HitBy.Clear();
        var killer = recent.Count > 0 ? recent[0] : (PlayerId?)null;
        var (credits, xp) = (ArenaBalance.KillCredits + ArenaBalance.KillCreditsPerLevel * (fallen.Level - 1), ArenaBalance.KillXp + ArenaBalance.KillXpPerLevel * (fallen.Level - 1));
        if (killer is { } last)
        {
            battle.Tally[last].Killed.Add(hero.Spec.TypeName);
            if (Growing)
                ReadyLeap(arena.Heroes[last]);
            Reward(last, credits, xp, hero.Position);
            foreach (var helper in recent.Skip(1))
            {
                arena.Heroes[helper].Assists++;
                Reward(helper, credits * ArenaBalance.AssistShare, xp * ArenaBalance.AssistShare, hero.Position);
            }
            // Whoever of the team stood by learns from it too.
            foreach (var mate in battle.Members[battle.TeamOf(last)])
            {
                if (!recent.Contains(mate) && HeroOf(mate) is { } near && Vector2.Distance(near.Position, hero.Position) <= ArenaBalance.Near)
                    Learn(Wired!.Heroes[mate], arena.Heroes[mate], xp * ArenaBalance.AssistShare);
            }
        }
        Raise(new GameEvent(GameEventKind.BattleHeroKilled, hero.Id, hero.Position, killer is null ? null : (int?)by, hero.Race.ToString(), Player: state.Player, By: killer));
    }

    // ---- the towers' choice ------------------------------------------------------------------------

    /// <summary>
    /// What a tower of the arena fires at: an enemy hero that has just hit one of its own heroes in its reach before all else;
    /// then what it already fires at; then the nearest troop, and a hero only when there is none.
    /// </summary>
    private Actor? ArenaMark(Construction tower)
    {
        var (battle, arena) = (Battle!, Arena!);
        if (TurretOf(tower) is not null)
            return TurretMark(tower);
        // On the proving ground a tower would shoot down what was set up beside it.
        if (battle.InOpening(Time) || battle.Over || arena.Proving is not null || arena.Find(tower.Id) is not { } works)
            return null;
        var reach = MaximumWeaponRange(tower) * FiringRangeShare;
        bool Shootable(Machine machine) => !machine.IsDead && machine.Inside is null && tower.DistanceTo(machine) <= reach && !Shadowed(tower, machine);
        var current = _turretTargets.TryGetValue(tower.Id, out var id) && Find<Machine>(id) is { } kept && AreEnemies(tower.Race, kept.Race) && Shootable(kept) ? kept : null;
        foreach (var player in battle.Members[1 - works.Team])
        {
            var enemy = arena.Heroes[player];
            if (Time - enemy.AngeredAt <= ArenaBalance.TowerAnger && Vector2.Distance(enemy.AngeredWhere, tower.Position) <= reach
                && HeroOf(player) is { } angering && Shootable(angering))
                return angering;
        }
        // Another look for a better one only now and then; the target it has stays its target.
        if (current is not null && (HeroStateOf(current) is null || (Tick + tower.Id) % 10 != 0))
            return current;
        if (current is null && (Tick + tower.Id) % 5 != 0)
            return null;
        return NearestEnemy(tower, reach, clearShot: true, accept: a => a is Machine && HeroStateOf(a) is null)
            ?? current
            ?? NearestEnemy(tower, reach, clearShot: true, accept: a => a is Machine);
    }

    // ---- the end -----------------------------------------------------------------------------------

    /// <summary>The arena ends with a core; when its time is up the team with more left standing has it, then the one with the stronger core, then the one with more kills.</summary>
    private void CheckArenaEnd(BattleRun battle, ArenaRun arena)
    {
        if (arena.Proving is not null)
            return;
        var down = new[] { arena.Core(0).Building.IsDead, arena.Core(1).Building.IsDead };
        if (down[0] || down[1])
        {
            NoteFallenBuildings(battle, arena);
            EndBattle(battle, down[0] && down[1] ? null : down[0] ? 1 : 0, BattleEnd.Core);
            return;
        }
        if (battle.InOpening(Time) || battle.Elapsed < battle.Options.TimeLimit)
            return;
        (int, float, int) Standing(int team) => (arena.Buildings.Count(b => b.Team == team && !b.Down), MathF.Round(arena.Core(team).Left, 2),
            battle.Members[team].Sum(p => battle.Tally[p].Kills));
        var order = Standing(0).CompareTo(Standing(1));
        EndBattle(battle, order == 0 ? null : order > 0 ? 0 : 1, BattleEnd.Time);
    }

    /// <returns>null if the arena takes a command for a hero, otherwise why not: it has the shop at the core, abilities, the dash and the way home.</returns>
    private string? WhyNotInArena(WiredState state, WiredCommand command) => command switch
    {
        ArenaProvingCommand => null,
        ArenaSkillCommand or ArenaChoiceCommand => Growing ? null : "not in this arena",
        // A line has its own weapons and one place for an ability bought; what its chassis can do is among its abilities.
        WiredSpecialCommand when Growing => "that is among its abilities",
        WiredAbilityCommand when Growing && HeroOf(state) is { } jammed && (Silenced(jammed) || ArenaHoldsFire(jammed)) => "not now",
        WiredSellCommand { Item: var sold } when Growing && state.Item(sold)?.Kind == WiredKind.Weapon => "its weapons are its line's",
        WiredEquipCommand { Slot: var onto } when Growing && !ForLine(onto) => "its weapons are its line's",
        WiredBuyCommand { Slot: { } onto } when Growing && !ForLine(onto) => "its weapons are its line's",
        WiredUnequipCommand { Item: var off } when Growing && state.Item(off)?.Kind == WiredKind.Weapon => "its weapons are its line's",
        WiredAbilityCommand or WiredDashCommand or WiredSpecialCommand or WiredRecallCommand or WiredHangarCommand => null,
        WiredBuyCommand or WiredSellCommand or WiredEquipCommand or WiredUnequipCommand or WiredUpgradeCommand => WhyNoHangar(state),
        _ => "not in the arena",
    };

    /// <summary>Whether a hero of a line may put something it buys on a slot: any module's, and the first for abilities.</summary>
    private static bool ForLine(WiredSlot slot) => slot.Kind == WiredSlotKind.Module || slot is { Kind: WiredSlotKind.Ability, Index: 0 };
}
