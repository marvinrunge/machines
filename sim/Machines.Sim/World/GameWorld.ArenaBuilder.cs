using System.Numerics;
using Machines.Import.Model;
using Machines.Sim.Combat;
using Machines.Sim.Survival;

namespace Machines.Sim.World;

/// <summary>
/// What the two helpers of a growing arena bring along (user 2026-12-28): the turrets it builds, the wall and the red alert of the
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
    private Vector2? TurretSpot(Vector2 at, float size)
    {
        var spec = Data.Parm.Construction($"{TurretWorks.Type} {TurretWorks.SubType}");
        bool Fits(Vector2 place)
        {
            if (!Nav.OnPlanet(place))
                return false;
            var probe = new Construction(0, Race.Red, place, spec, spec.Level(TurretWorks.Level), 0, size);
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

    /// <summary>How long a hero's turrets take to build.</summary>
    private static float TurretBuildOf(ArenaHero hero) => hero.Is("foreman") ? ArenaPower.TurretBuild * ArenaCores.ForemanBuild : ArenaPower.TurretBuild;

    /// <summary>How big a hero's turrets stand: with each stage of its own bigger.</summary>
    private static float TurretSizeOf(ArenaHero hero) => 1 + hero.Stage * ArenaPower.TurretGrows;

    /// <summary>
    /// A turret is begun, to be as strong as its builder's stage and level; beyond the most the oldest goes. Its builder works on
    /// it from close by until it stands (user 2026-12-29: "so ähnlich bauen wie im Spiel").
    /// </summary>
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
        var building = AddArenaWorks(state.Race, works, new ArenaPlace(at.X, at.Y, (turn + 360) % 360), TurretSizeOf(hero), complete: false);
        building.GiveTo(state.Player);
        hero.Powers.Site = building.Id;
        arena.Turrets.Add(new ArenaTurret(building, state.Player, team, Time, Time + TurretBuildOf(hero),
            Time + TurretBuildOf(hero) + hero.Gear.Long(ArenaPower.TurretTime) * (hero.Is("foreman") ? ArenaCores.ForemanTime : 1)));
        Raise(new GameEvent(GameEventKind.WiredTowerPlaced, building.Id, building.Position, Detail: "bolter2", Player: state.Player));
    }

    /// <summary>The building a hero of the builder's line works on now, or null.</summary>
    public Construction? ArenaSiteOf(Machine machine) => GrownHero(machine) is { Powers.Site: not 0 and var site } ? Find<Construction>(site) : null;

    /// <summary>The turret rises while its builder is near it and at work; one it leaves, or is kept from, is lost, and half the wait with it.</summary>
    private void UpdateSite(ArenaHero hero, Machine machine)
    {
        var arena = Arena!;
        if (arena.Turrets.Find(t => t.Building.Id == hero.Powers.Site) is not { Building.IsDead: false } turret)
        {
            hero.Powers.Site = 0;
            return;
        }
        if (Stunned(hero, machine) || Silenced(machine) || turret.Building.DistanceFrom(machine.Position) > ArenaPower.TurretLeash)
        {
            hero.Powers.Site = 0;
            hero.ReadyAt[0] = MathF.Min(hero.ReadyAt[0], Time + hero.Skill(0).Wait / 2);
            TakeDown(arena, turret);
            Raise(new GameEvent(GameEventKind.ArenaSkillLanded, machine.Id, turret.Building.Position, null, "turret lost", Player: turret.Owner));
            return;
        }
        turret.Building.AddConstruction(turret.Building.Stats.Cost * Dt / TurretBuildOf(hero));
        if (!Came(turret.Built))
            return;
        if (!turret.Building.Complete)
            turret.Building.AddConstruction(turret.Building.Stats.Cost);
        hero.Powers.Site = 0;
        Raise(new GameEvent(GameEventKind.ArenaSkillLanded, machine.Id, turret.Building.Position, turret.Building.Id, "turret", Player: turret.Owner));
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
            // One whose builder fell over it is lost as well.
            else if (Came(turret.Until) || !turret.Building.Complete && arena.Heroes[turret.Owner].Powers.Site != turret.Building.Id)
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

    /// <summary>A wall rises: it closes the ground it stands on, and whatever stood there is put beside it.</summary>
    private void Raise(ArenaZone wall)
    {
        wall.Left = wall.Whole = ArenaPower.WallHitPoints * wall.Share;
        var across = new Vector2(-wall.Way.Y, wall.Way.X);
        foreach (var machine in Machines.Where(m => !m.IsDead && m.Inside is null && m.Stats.Locomotion != Locomotion.Glider).ToList())
        {
            var to = machine.Position - wall.At;
            var (along, aside) = (Vector2.Dot(to, wall.Way), MathF.Abs(Vector2.Dot(to, across)));
            var room = wall.Length / 2 + machine.Radius + 1;
            if (aside < wall.Radius + machine.Radius && MathF.Abs(along) < room && !Rooted(machine))
                Shove(machine, wall.Way * ((along >= 0 ? room : -room) - along));
        }
        var steps = (int)MathF.Ceiling(wall.Radius);
        for (var i = -steps; i <= steps; i++)
        {
            var place = wall.At + across * (wall.Radius * i / steps);
            if (!Nav.OnPlanet(place) || wall.Closed.Exists(c => Nav.Cell(c) == Nav.Cell(place)))
                continue;
            wall.Closed.Add(place);
            Nav.SetBuilding((place, place), present: true);
        }
        foreach (var machine in Machines.Where(m => !m.IsDead && m.Inside is null && Vector2.Distance(m.Position, wall.At) < wall.Radius + 12).ToList())
        {
            if (!Nav.IsFree(machine.Position, MobilityOf(machine)))
                machine.Position = FreeSpotFor(machine.Position, machine.Radius, MobilityOf(machine), machine);
        }
    }

    /// <summary>A wall that goes frees its ground.</summary>
    private void Lower(ArenaZone wall)
    {
        foreach (var place in wall.Closed)
            Nav.SetBuilding((place, place), present: false);
        wall.Closed.Clear();
    }

    /// <summary>The enemy's shots wear a wall down; its own side's only stop at it.</summary>
    private void BatterWall(ArenaZone wall, Race by, float damage)
    {
        if (wall.Left <= 0 || !AreEnemies(by, Players.RaceOf(wall.Owner)))
            return;
        wall.Left -= damage;
        if (wall.Left > 0)
            return;
        wall.Until = Time;
        Raise(new GameEvent(GameEventKind.ArenaSkillLanded, 0, wall.At, wall.Id, "wall down", Player: wall.Owner));
    }

    /// <summary>Where on its way a shot meets a builder's wall, as a share of it, and which; null when none is in between.</summary>
    private (float Share, ArenaZone Wall)? WallBetween(Vector2 from, Vector2 to)
    {
        (float Share, ArenaZone Wall)? first = null;
        foreach (var zone in Arena!.Zones)
        {
            if (zone.Kind != "wall" || Came(zone.Until))
                continue;
            var (before, after) = (Vector2.Dot(from - zone.At, zone.Way), Vector2.Dot(to - zone.At, zone.Way));
            if (before > 0 == after > 0)
                continue;
            var share = before / (before - after);
            var aside = Vector2.Lerp(from, to, share) - zone.At;
            if (MathF.Abs(aside.X * zone.Way.Y - aside.Y * zone.Way.X) <= zone.Radius && (first is null || share < first.Value.Share))
                first = (share, zone);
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
        if (!arena.Heroes[zone.Owner].Is("siren"))
            return;
        foreach (var ally in Battle!.Members[zone.Team].Select(HeroOf).OfType<Machine>())
        {
            if (Vector2.Distance(ally.Position, zone.At) - ally.Radius <= zone.Radius)
                Hasten(ally, ArenaCores.SirenHaste);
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
        var rate = hero.Gear.Strong(ArenaPower.HealRate[hero.Stage]) * ArenaBalance.Toughness(hero.Level) * (1 + ArenaPower.HealPerMk * (hero.WeaponMk - 1));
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
