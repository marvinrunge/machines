using System.Numerics;
using Machines.Import.Model;
using Machines.Sim.Combat;
using Machines.Sim.Survival;

namespace Machines.Sim.World;

/// <summary>
/// The arena's machines nobody plays: the troops that march down the lanes in waves, and the neutral boss in the middle. They
/// obey the arena alone: no order of a player, no call for help and no fear of their own moves them.
/// </summary>
public sealed partial class GameWorld
{
    /// <summary>How often a troop looks about, in ticks; each at its own turn.</summary>
    private const int TroopLook = 6;

    /// <summary>How near a troop looks for an enemy: troops and buildings, and heroes only from nearer by.</summary>
    private const float TroopSight = 48, TroopHeroSight = 34;

    /// <summary>How near a point of the lane is near enough to go on to the next.</summary>
    private const float TroopArrived = 16;

    /// <summary>Seconds a troop may stand about before it is sent again, and before it is set down further on its way.</summary>
    private const float TroopRestless = 5, TroopLost = 20;

    /// <summary>Whether a machine belongs to the arena and not to a player: a troop or the boss.</summary>
    private bool IsArenaMachine(Machine machine) => Arena is not null && (machine.Owner == ArenaRun.Nobody || machine == Arena.BossMachine);

    private void UpdateTroops(ArenaRun arena)
    {
        for (var i = 0; i < arena.Troops.Count; i++)
        {
            if (!arena.Troops[i].Machine.IsDead)
                continue;
            TroopFell(arena, arena.Troops[i]);
            arena.Troops.RemoveAt(i--);
        }
        if (Time >= arena.NextWave)
        {
            arena.NextWave += ArenaBalance.WaveEvery;
            arena.Wave++;
            for (var lane = 0; lane < arena.Map.Lanes.Count; lane++)
            {
                for (var team = 0; team < 2; team++)
                    SendWave(arena, team, lane);
            }
            Raise(new GameEvent(GameEventKind.ArenaWave, 0, Vector2.Zero, arena.Wave));
        }
        foreach (var troop in arena.Troops)
        {
            if ((Tick + troop.Machine.Id) % TroopLook != 0)
                continue;
            if (arena.Proving is { } proving)
                DriveLooseTroop(proving, troop);
            else
                DriveTroop(arena, troop);
        }
    }

    /// <summary>
    /// A wave of a team's down a lane: three riflemen and two heavies, every third wave a gunner on legs as well; with the
    /// enemy's gate of the lane fallen a breaker too and all of them stronger, as after the boss' fall.
    /// </summary>
    private void SendWave(ArenaRun arena, int team, int lane)
    {
        if (arena.Troops.Count(t => t.Team == team) >= ArenaBalance.MostTroops)
            return;
        var broken = arena.Gate(1 - team, lane).Down;
        var kinds = new List<ArenaTroopKind> { ArenaCatalogue.Heavy, ArenaCatalogue.Rifleman, ArenaCatalogue.Rifleman, ArenaCatalogue.Rifleman, ArenaCatalogue.Heavy };
        if (arena.Wave % 3 == 0)
            kinds.Add(ArenaCatalogue.Gunner);
        if (broken)
            kinds.Insert(0, ArenaCatalogue.Breaker);
        var strength = ArenaBalance.TroopStrength(Battle!.Elapsed / 60) + (broken ? ArenaBalance.GateShare : 0) + (arena.Boosted(team, Time) ? ArenaBalance.BossShare : 0);
        var race = Battle.Teams[team][0];
        var (from, to) = (arena.WayOf(lane, team, 0), arena.WayOf(lane, team, 1));
        var ahead = Vector2.Normalize(to - from);
        for (var i = 0; i < kinds.Count; i++)
        {
            var kind = kinds[i];
            // Two abreast, the first pair furthest ahead.
            var side = kinds.Count == 1 ? 0 : (i % 2 == 0 ? 1 : -1) * 3.5f;
            var spot = from - ahead * (i / 2 * 7) + new Vector2(-ahead.Y, ahead.X) * side;
            var machine = AddArenaMachine(race, spot, kind, strength, ArenaBalance.TroopSpeed);
            machine.Facing = DetMath.Atan2(ahead.Y, ahead.X);
            arena.Troops.Add(new ArenaTroop(machine, kind, team, lane, side, kind.Damage * strength) { StirredAt = Time });
        }
    }

    /// <summary>A machine of the arena's own, nobody's to order, with its kind's toughness and a pace of the arena's.</summary>
    private Machine AddArenaMachine(Race race, Vector2 position, ArenaTroopKind kind, float strength, float? speed)
    {
        var spec = Data.Parm.Machine($"{kind.Type} {kind.SubType}");
        var level = spec.Level(kind.Level);
        var pace = speed / level.Speed ?? 1;
        var stats = level with
        {
            HitPoints = (int)MathF.Round(level.HitPoints * kind.Toughness * strength),
            Armour = (int)MathF.Round(level.Armour * kind.Toughness * strength),
            Speed = level.Speed * pace,
            TaskSpeed = level.TaskSpeed * pace,
        };
        var machine = new Machine(_nextId++, race, FreeSpotNear(position, MathF.Max(1, level.LowClearance)), spec, stats, kind.Combo) { DefCon = DefCon.High };
        machine.GiveTo(ArenaRun.Nobody);
        foreach (var (mounting, weapon) in WeaponCombos.Split(kind.Combo))
        {
            var real = Data.Parm.Weapon(weapon);
            machine.Weapons.Add(new WeaponMount(mounting, real with { Range = ArenaBalance.Range(real.Range) }));
        }
        _actors.Add(machine.Id, machine);
        return machine;
    }

    /// <summary>
    /// A troop's look about: it fights the nearest troop or open building near its lane, a hero only when there is neither and
    /// it is close, and otherwise marches on to the next point of its lane. One that hangs is sent anew, then set down further on.
    /// </summary>
    private void DriveTroop(ArenaRun arena, ArenaTroop troop)
    {
        var machine = troop.Machine;
        var durability = machine.HitPoints + machine.Armour;
        if (Vector2.DistanceSquared(machine.Position, troop.Place) > 4 || durability < troop.Durability)
            (troop.Place, troop.StirredAt) = (machine.Position, Time);
        troop.Durability = durability;

        while (troop.Step < arena.Steps(troop.Lane) - 1 && Passed(arena, troop))
            troop.Step++;

        var mark = machine.Order is AttackOrder { Target: var id } && FindTarget(id) is { IsDead: false } target && WorthATroop(arena, troop, target) ? target : null;
        // What cannot shoot back is left for a troop that has come near.
        if (mark is null or Construction || HeroStateOf(mark) is not null)
        {
            mark = NearestEnemy(machine, TroopSight, accept: a => a is Machine && HeroStateOf(a) is null && WorthATroop(arena, troop, a))
                ?? mark
                ?? NearestEnemy(machine, TroopSight, accept: a => a is Construction)
                ?? NearestEnemy(machine, TroopHeroSight, accept: a => HeroStateOf(a) is not null && WorthATroop(arena, troop, a));
        }
        if (mark is not null && !(mark is Machine && Time - troop.StirredAt > TroopRestless && machine.Weapons.TrueForAll(w => w.Reload <= 0)))
        {
            if (machine.Weapons.Exists(w => w.Reload > 0))
                troop.StirredAt = Time;
            if (machine.Order is not AttackOrder attack || attack.Target != mark.Id)
                Send(machine, new AttackOrder(mark.Id), mark.Position);
            if (Time - troop.StirredAt <= TroopLost)
                return;
        }
        var goal = LanePoint(arena, troop);
        if (Time - troop.StirredAt > TroopLost)
        {
            StartAfresh(machine);
            machine.Position = FreeSpotNear(goal, MathF.Max(1, machine.Stats.LowClearance));
            (troop.Place, troop.StirredAt) = (machine.Position, Time);
            Raise(new GameEvent(GameEventKind.WiredFoePulled, machine.Id, machine.Position));
        }
        if (machine.Order is not MoveOrder move || Vector2.DistanceSquared(move.Target, goal) > 1 || machine.Path.Count == 0)
            Send(machine, new MoveOrder(goal), goal);
    }

    /// <summary>Whether an enemy lies near enough to a troop's lane to go for it.</summary>
    private static bool WorthATroop(ArenaRun arena, ArenaTroop troop, Actor target)
    {
        if (target is Construction)
            return arena.Find(target.Id) is { } building && arena.Open(building);
        if (Vector2.Distance(target.Position, troop.Machine.Position) > TroopSight * 1.4f)
            return false;
        var (from, to) = (arena.WayOf(troop.Lane, troop.Team, troop.Step - 1), arena.WayOf(troop.Lane, troop.Team, troop.Step));
        var along = to - from;
        var t = Math.Clamp(Vector2.Dot(target.Position - from, along) / MathF.Max(1, along.LengthSquared()), -0.3f, 1.3f);
        return Vector2.Distance(target.Position, from + along * t) <= ArenaBalance.TroopLeash;
    }

    /// <summary>Whether a troop has come to the point of the lane it goes for, or past it.</summary>
    private static bool Passed(ArenaRun arena, ArenaTroop troop)
    {
        var (here, next) = (arena.WayOf(troop.Lane, troop.Team, troop.Step), arena.WayOf(troop.Lane, troop.Team, troop.Step + 1));
        var position = troop.Machine.Position;
        return Vector2.Distance(position, here) <= TroopArrived || Vector2.Dot(position - here, Vector2.Normalize(next - here)) > 0 && Vector2.Distance(position, here) < 60;
    }

    /// <summary>Where a troop goes at the point of the lane it is bound for: beside the way by its own share, or on it where there is no room.</summary>
    private Vector2 LanePoint(ArenaRun arena, ArenaTroop troop)
    {
        // Past the end of its lane it goes for what it can hurt in the base.
        var here = arena.WayOf(troop.Lane, troop.Team, troop.Step);
        if (troop.Step == arena.Steps(troop.Lane) - 1 && Vector2.Distance(troop.Machine.Position, here) <= TroopArrived && arena.Front(troop.Team, troop.Lane) is { } front)
            return Nav.NearestFreePoint(front.Building.Position, false) ?? here;
        var before = arena.WayOf(troop.Lane, troop.Team, troop.Step - 1);
        var way = here - before;
        if (way.LengthSquared() < 1)
            return here;
        way = Vector2.Normalize(way);
        var beside = here + new Vector2(-way.Y, way.X) * troop.Side;
        return Nav.IsFree(beside, crossesWater: false) ? beside : here;
    }

    /// <summary>A troop fell: whoever dealt the last hit has its credits, every enemy hero near a share, and all of them learn alike.</summary>
    private void TroopFell(ArenaRun arena, ArenaTroop troop)
    {
        if (troop.Spent)
            return;
        var battle = Battle!;
        var (position, enemies) = (troop.Machine.Position, 1 - troop.Team);
        var last = troop.Machine.LastHitByPlayer is { } by && arena.Heroes.ContainsKey(by) && battle.TeamOf(by) == enemies ? by : (PlayerId?)null;
        var near = battle.Members[enemies].Where(p => p == last || HeroOf(p) is { } hero && Vector2.Distance(hero.Position, position) <= ArenaBalance.Near).ToList();
        if (near.Count == 0)
            return;
        // Two that share a lane learn more between them than one alone, but less each.
        var xp = troop.Kind.Xp * (1 + 0.3f * (near.Count - 1)) / near.Count;
        foreach (var player in near)
        {
            if (player == last)
                arena.Heroes[player].Troops++;
            Reward(player, player == last ? troop.Kind.Credits : troop.Kind.Credits * ArenaBalance.NearShare, xp, position);
        }
    }

    // ---- the boss ----------------------------------------------------------------------------------

    /// <summary>How near a hero may come to the boss before it wakes, and how long it stays angry after a hit.</summary>
    private const float BossWakes = 26, BossAngry = 6;

    /// <summary>
    /// The neutral machine in the middle: it stands at its lair until a hero comes close or something hits it, fights the
    /// nearest within its leash, and goes back and mends when left alone. The team that brings it down is stronger for a while.
    /// </summary>
    private void UpdateBoss(ArenaRun arena)
    {
        var lair = arena.Map.Boss;
        if (arena.BossMachine is { IsDead: true } fallen)
        {
            var team = fallen.LastHitBy is { } by ? Battle!.TeamOf(by) : -1;
            Raise(new GameEvent(GameEventKind.ArenaBossFell, fallen.Id, fallen.Position, team >= 0 ? team : null,
                By: fallen.LastHitByPlayer is { } last && arena.Heroes.ContainsKey(last) ? last : null));
            (arena.BossMachine, arena.Boss) = (null, null);
            arena.BossAt = Time + ArenaBalance.BossAgain;
            if (team < 0)
                return;
            arena.BoostUntil[team] = Time + ArenaBalance.BossBoost;
            foreach (var player in Battle!.Members[team])
                Reward(player, ArenaCatalogue.Boss.Credits, ArenaCatalogue.Boss.Xp, fallen.Position);
            return;
        }
        if (arena.BossMachine is not { } boss)
        {
            if (Time < arena.BossAt)
                return;
            var strength = 1 + ArenaBalance.BossGrowth * arena.BossCame++;
            boss = arena.BossMachine = AddArenaMachine(arena.Map.Neutral, lair.Position, ArenaCatalogue.Boss, strength, null);
            boss.Facing = lair.Turn * MathF.PI / 180;
            arena.Boss = boss.Id;
            arena.BossHitAt = float.NegativeInfinity;
            Raise(new GameEvent(GameEventKind.ArenaBossCame, boss.Id, boss.Position));
        }
        if (Tick % 10 != 0)
            return;
        var angry = Time - arena.BossHitAt <= BossAngry;
        var quarry = NearestEnemy(boss, angry ? lair.Leash * 1.5f : BossWakes,
            accept: a => a is Machine && Vector2.Distance(a.Position, lair.Position) <= lair.Leash);
        if (quarry is not null)
        {
            if (boss.Order is not AttackOrder attack || FindTarget(attack.Target) is not Machine { IsDead: false, Inside: null } held
                || Vector2.Distance(held.Position, lair.Position) > lair.Leash)
                Send(boss, new AttackOrder(quarry.Id), quarry.Position);
            return;
        }
        var home = Vector2.Distance(boss.Position, lair.Position) <= 4;
        if (!home && boss.Order is not MoveOrder)
            Send(boss, new MoveOrder(lair.Position), lair.Position);
        else if (home && boss.Order is not IdleOrder)
            StartAfresh(boss);
        if (!angry)
        {
            AddHitPoints(boss, boss.MaxHitPoints * ArenaBalance.BossMend * 10 * Dt);
            boss.Armour = Math.Min(boss.MaxArmour, boss.Armour + (int)MathF.Ceiling(boss.MaxArmour * ArenaBalance.BossMend * 10 * Dt));
        }
    }
}
