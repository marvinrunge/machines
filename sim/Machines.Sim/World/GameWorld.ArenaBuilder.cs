using System.Numerics;
using Machines.Import.Model;
using Machines.Sim.Combat;
using Machines.Sim.Survival;

namespace Machines.Sim.World;

/// <summary>
/// What the two helpers of a growing arena bring along (user 2026-12-28): the turrets, the wall and the red alert of the
/// builder's line, and the healing gun of the tactician's second variant.
/// </summary>
public sealed partial class GameWorld
{
    public static readonly ArenaWorks TurretWorks = new("MISSILE_EMPLACEMENT", "TURRET", 2, "LR_BOLTER_X2", 0, 0, 0, ArenaPower.TurretRange, 0, 0);

    /// <summary>The turret of a hero's a building is, or null.</summary>
    public ArenaTurret? TurretOf(Construction building) => Growing ? Arena!.Turrets.Find(t => t.Building == building) : null;

    // ---- turrets ------------------------------------------------------------------------------------

    /// <summary>
    /// The nearest place to a point a turret can stand on: even ground with room to drive round it on every side, so that it
    /// never closes a way, off the cores and clear of every machine. Null when there is none close by.
    /// </summary>
    private Vector2? TurretSpot(Vector2 at)
    {
        var spec = Data.Parm.Construction($"{TurretWorks.Type} {TurretWorks.SubType}");
        bool Fits(Vector2 place)
        {
            if (!Nav.OnPlanet(place))
                return false;
            var probe = new Construction(0, Race.Red, place, spec, spec.Level(TurretWorks.Level), 0);
            var room = new Vector2(ArenaPower.TurretRoom);
            return Nav.IsAreaFree((probe.Footprint.Min - room, probe.Footprint.Max + room))
                && Arena!.Buildings.All(b => b.Kind != ArenaKind.Core || b.Down || probe.DistanceFrom(b.Building.Position) > ArenaPower.TurretFromCore)
                && !Machines.Any(m => !m.IsDead && m.Inside is null && m.Stats.Locomotion != Locomotion.Glider && probe.DistanceFrom(m.Position) < m.Radius);
        }
        if (Fits(at))
            return at;
        const int round = 12;
        for (var ring = 1; ring <= 4; ring++)
        {
            for (var i = 0; i < round; i++)
            {
                var angle = MathF.PI * 2 * i / round;
                var place = at + new Vector2(DetMath.Cos(angle), DetMath.Sin(angle)) * (ring * 2.5f);
                if (Fits(place))
                    return place;
            }
        }
        return null;
    }

    /// <summary>A turret stands at once, as strong as its builder's stage and level; beyond the most the oldest goes.</summary>
    private void SetUpTurret(ArenaRun arena, WiredState state, ArenaHero hero, int team, Vector2 at, Vector2 way)
    {
        var most = hero.Has("turret2") ? ArenaPower.TurretsMore : ArenaPower.Turrets;
        while (arena.Turrets.Count(t => t.Owner == state.Player) >= most)
            TakeDown(arena, arena.Turrets.First(t => t.Owner == state.Player));
        var strong = (hero.Has("turret3") ? ArenaPower.TurretStrong : 1) * SkillShare(hero);
        var bot = Battle!.Bots.Contains(state.Player) ? ArenaBalance.BotDamage(arena.Options.Bots) : 1;
        var gun = Data.Parm.Weapon("BOLTER");
        // Two guns that together deal what a turret is to.
        var damage = gun.Damage * ArenaPower.TurretFire * strong * ArenaBalance.Damage(hero.Level) * bot / (2 * HeroBuild.DamageRate(gun));
        var turn = (int)MathF.Round(DetMath.Atan2(way.Y, way.X) / (MathF.PI / 2)) * 90;
        var works = TurretWorks with
        {
            HitPoints = (int)MathF.Round(ArenaPower.TurretHitPoints * strong), Armour = (int)MathF.Round(ArenaPower.TurretArmour * strong), Damage = damage,
        };
        var building = AddArenaWorks(state.Race, works, new ArenaPlace(at.X, at.Y, (turn + 360) % 360));
        building.GiveTo(state.Player);
        arena.Turrets.Add(new ArenaTurret(building, state.Player, team, Time, Time + ArenaPower.TurretTime));
        Raise(new GameEvent(GameEventKind.WiredTowerPlaced, building.Id, building.Position, Detail: "bolter2", Player: state.Player));
    }

    private void UpdateTurrets(ArenaRun arena)
    {
        foreach (var turret in arena.Turrets.ToList())
        {
            if (turret.Building.IsDead)
            {
                arena.Turrets.Remove(turret);
                if (turret.Building.LastHitByPlayer is { } by && arena.Heroes.ContainsKey(by) && Battle!.TeamOf(by) != turret.Team)
                    Reward(by, ArenaPower.TurretCredits, ArenaPower.TurretXp, turret.Building.Position);
            }
            else if (Came(turret.Until))
                TakeDown(arena, turret);
        }
    }

    /// <summary>A turret whose time is up is gone without a wreck.</summary>
    private void TakeDown(ArenaRun arena, ArenaTurret turret)
    {
        arena.Turrets.Remove(turret);
        var building = turret.Building;
        if (!_actors.Remove(building.Id))
            return;
        _hitPointCarry.Remove(building.Id);
        _turretTargets.Remove(building.Id);
        _turretOrders.Remove(building.Id);
        Nav.SetBuilding(building.Footprint, present: false);
        Raise(new GameEvent(GameEventKind.WiredTowerScrapped, building.Id, building.Position, Detail: "0"));
    }

    /// <summary>What a hero's turret fires at: what it already does while it can, else the nearest enemy machine.</summary>
    private Actor? TurretMark(Construction turret)
    {
        if (Battle!.InOpening(Time) || Battle.Over)
            return null;
        var reach = MaximumWeaponRange(turret) * FiringRangeShare;
        if (_turretTargets.TryGetValue(turret.Id, out var id) && Find<Machine>(id) is { IsDead: false, Inside: null } kept && AreEnemies(turret.Race, kept.Race)
            && turret.DistanceTo(kept) <= reach && !Shadowed(turret, kept) && ClearShot(turret, kept))
            return kept;
        return (Tick + turret.Id) % 5 == 0 ? NearestEnemy(turret, reach, clearShot: true, accept: a => a is Machine) : null;
    }

    // ---- the wall -----------------------------------------------------------------------------------

    /// <summary>Where on its way a shot of a race meets an energy wall of its enemies, as a share of it; null when none is in between.</summary>
    private float? WallBetween(Race race, Vector2 from, Vector2 to)
    {
        float? first = null;
        foreach (var zone in Arena!.Zones)
        {
            if (zone.Kind != "wall" || !AreEnemies(race, Players.RaceOf(zone.Owner)))
                continue;
            var (before, after) = (Vector2.Dot(from - zone.At, zone.Way), Vector2.Dot(to - zone.At, zone.Way));
            if (before > 0 == after > 0)
                continue;
            var share = before / (before - after);
            var aside = Vector2.Lerp(from, to, share) - zone.At;
            if (MathF.Abs(aside.X * zone.Way.Y - aside.Y * zone.Way.X) <= zone.Radius && (first is null || share < first))
                first = share;
        }
        return first;
    }

    // ---- the red alert ------------------------------------------------------------------------------

    /// <summary>The towers, turrets and troops of a team in an alert reload faster and are repaired.</summary>
    private void Alert(ArenaRun arena, ArenaZone zone)
    {
        void Rouse(Actor actor, List<WeaponMount> weapons, float mend)
        {
            if (actor.IsDead || Vector2.Distance(actor.Position, zone.At) - actor.Radius > zone.Radius)
                return;
            foreach (var weapon in weapons.Where(w => w.Reload > 0))
                weapon.Reload -= Dt * ArenaPower.AlarmHaste;
            AddHitPoints(actor, actor.MaxHitPoints * mend * Dt);
        }
        foreach (var building in arena.Buildings)
        {
            if (building.Team == zone.Team && !building.Down && building.Building.Weapons.Count > 0)
                Rouse(building.Building, building.Building.Weapons, ArenaPower.AlarmMendTower);
        }
        foreach (var turret in arena.Turrets)
        {
            if (turret.Team == zone.Team)
                Rouse(turret.Building, turret.Building.Weapons, ArenaPower.AlarmMend);
        }
        foreach (var troop in arena.Troops)
        {
            if (troop.Team == zone.Team)
                Rouse(troop.Machine, troop.Machine.Weapons, ArenaPower.AlarmMend);
        }
    }

    // ---- the healing gun ----------------------------------------------------------------------------

    /// <summary>
    /// The healing gun mends one ally as long as its trigger is held: the one nearest the sight, one that needs it before one that
    /// does not, and keeps to it while the sight stays about there. The computer's hero mends by itself whoever is worst off.
    /// </summary>
    private void UpdateHealingGun(BattleRun battle, ArenaHero hero, Machine machine)
    {
        var powers = hero.Powers;
        var held = powers.Mending;
        powers.Mending = 0;
        var slot = machine.Weapons.FindIndex(w => w.IsHealer);
        if (slot < 0 || battle.InOpening(Time) || battle.Over || machine.Inside is not null || ArenaHoldsFire(machine))
            return;
        if (Patient() is not { } patient)
            return;
        powers.Mending = patient.Id;
        EndInfection(patient, healed: true);
        var rate = ArenaPower.HealRate[hero.Stage] * ArenaBalance.Toughness(hero.Level) * (1 + ArenaPower.HealPerMk * (hero.WeaponMk - 1));
        if (HeroStateOf(patient) is { } struck && Time - struck.LastHitAt < ArenaPower.WorkshopHit)
            rate *= ArenaPower.HealHit;
        if (patient.HitPoints < patient.MaxHitPoints)
            AddHitPoints(patient, rate * Dt);
        else if (patient.Armour < patient.MaxArmour)
            patient.ArmourRegen += rate * Dt;

        Machine? Patient()
        {
            var way = Vector2.Zero;
            if (machine.DrivenByPlayer)
            {
                if ((PlayerWeapons.GetValueOrDefault(machine.Id) & (1 << slot)) == 0 || !PlayerAims.TryGetValue(machine.Id, out var aim))
                    return null;
                way = aim.Item1 - machine.Position;
                if (way.LengthSquared() < 0.01f)
                    return null;
                way = Vector2.Normalize(way);
            }
            Machine? best = null;
            var rank = (Whole: 2, Worth: 0f);
            foreach (var ally in Machines)
            {
                if (ally == machine || ally.IsDead || ally.Inside is not null || AreEnemies(machine.Race, ally.Race) || machine.DistanceTo(ally) > ArenaPower.HealReach)
                    continue;
                var whole = ally.HitPoints >= ally.MaxHitPoints && ally.Armour >= ally.MaxArmour && !IsInfected(ally);
                var to = ally.Position - machine.Position;
                var cos = to.LengthSquared() > 0.01f ? Vector2.Dot(Vector2.Normalize(to), way) : 1;
                if (machine.DrivenByPlayer ? cos < (ally.Id == held ? ArenaPower.HealKeepCos : ArenaPower.HealCos) : whole)
                    continue;
                // The nearest the sight for a person; for a bot a hero before a troop, then whoever has least left.
                var worth = machine.DrivenByPlayer ? ally.Id == held ? -2 : -cos : ally.HitPoints / (float)ally.MaxHitPoints + (HeroStateOf(ally) is null ? 1 : 0);
                if ((whole ? 1 : 0, worth).CompareTo(rank) < 0 && OpenGround(machine, ally))
                    (best, rank) = (ally, (whole ? 1 : 0, worth));
            }
            return best;
        }
    }
}
