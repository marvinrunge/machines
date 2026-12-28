using System.Numerics;
using Machines.Import.Model;
using Machines.Sim.Presentation;

namespace Machines.Sim.World;

/// <summary>
/// Healing, repair, capture, deconstruction, recycling, garrisons, self-destruct and treachery, with the
/// original's rates (machlog: charger, oprepair, opcaptur, opdecons, oprecycl, garrison, actor, trechorb).
/// </summary>
public sealed partial class GameWorld
{
    /// <summary>MachGuiSelfDestructCommand: the charge goes off 5 seconds after the order.</summary>
    public const float SelfDestructDelay = 5f;

    // MachLogStatsImpl defaults (stats.ini does not change them).
    public const float FriendlyDeconstructMultiplier = 3f;
    public const float EnemyDeconstructMultiplier = 1f;
    public const float EnemyCaptureMultiplier = 2f;
    public const float RecycleRefund = 0.5f;
    public const float CancelRefund = 0.75f;

    /// <summary>A building is taken over once its hit points drop below this share (opcaptur.cpp).</summary>
    public const float CaptureRatio = 1f / 3f;

    /// <summary>Hit point fractions that did not yet add up to a whole point.</summary>
    private readonly Dictionary<int, float> _hitPointCarry = [];

    private static bool IsConstructor(Machine machine) => machine.Spec.Type == "CONSTRUCTOR";

    /// <summary>Sends the machines among <paramref name="ids"/> that the command may order and that are <paramref name="able"/> to work on a target.</summary>
    private string? OrderWork(Command command, IReadOnlyList<int> ids, int targetId, Func<Machine, bool> able, string noneAble,
        Func<Actor, string?> whyNotTarget, Func<int, Order> order)
    {
        var target = Find(targetId);
        if (target is null || target.IsDead)
            return "nothing there";
        if (whyNotTarget(target) is { } why)
            return why;
        var workers = Own<Machine>(command, ids).Where(able).Where(m => m.Id != targetId).ToList();
        if (workers.Count == 0)
            return noneAble;
        foreach (var worker in workers)
            Send(worker, order(target.Id), target is Construction building ? ClosestPointOutside(building, worker.Position) : target.Position);
        return null;
    }

    private string? Recycle(RecycleCommand recycle)
    {
        // The waves are a Wired run's only source of BMUs, and what the hero bought stays bought.
        if (Wired is not null)
            return "nothing is recycled in a run";
        var machines = Own<Machine>(recycle, recycle.Machines).ToList();
        if (machines.Count == 0)
            return "nothing selected";
        foreach (var machine in machines)
        {
            var smelter = recycle.Smelter is { } id
                ? Find<Construction>(id)
                : Constructions.Where(c => c.Race == recycle.Race && c.Complete && c.Spec.Type is "SMELTER" or "POD")
                    .MinBy(c => Vector2.DistanceSquared(c.Position, machine.Position));
            if (smelter is null || !smelter.Complete || smelter.Spec.Type is not ("SMELTER" or "POD"))
                return "recycling needs a finished smelter or pod";
            Send(machine, new RecycleOrder(smelter.Id), ClosestPointOutside(smelter, machine.Position));
        }
        return null;
    }

    /// <summary>What recycling a machine pays back: half of what its factory charged (machineOriginalCost).</summary>
    public int RecycleValue(Machine machine)
    {
        var item = Data.ResearchTree.Find(new ResearchKey(machine.Spec.Type, machine.Spec.SubType, machine.Stats.HardwareLevel, machine.WeaponCombo));
        var price = item is null ? machine.Cost : ResearchTree.FactoryPrice(item, Data.Parm);
        return (int)(price * RecycleRefund);
    }

    // ---- per-tick behaviour ---------------------------------------------------------------------

    private void UpdateSupport()
    {
        foreach (var actor in Actors.Where(a => a.SelfDestructAt is { } at && at <= Time && !a.IsDead).ToList())
        {
            actor.SelfDestructAt = null;
            LastShot(actor);
            // Its own doing (MachActor::update hits it with itself): nobody scores, and a smelter loses no stores.
            (actor.LastHitBy, actor.LastHitByPlayer) = (actor.Race, actor.Owner);
            actor.HitPoints = 0;
            actor.SelfDestructed = true;
        }

        // Garrisons repair everyone inside at their REPAIR_RATE hit points per minute.
        foreach (var garrison in Constructions.Where(c => c.IsType("GARRISON") && c.Garrisoned.Count > 0))
        {
            garrison.Garrisoned.RemoveAll(id => Find<Machine>(id) is null);
            foreach (var machine in garrison.Garrisoned.Select(Find<Machine>).OfType<Machine>())
            {
                // Those of its race and its allies (MachLogGarrison::healAll).
                if (!AreEnemies(garrison.Race, machine.Race))
                    AddHitPoints(machine, (garrison.Stats.RepairRate ?? 0) / 60f * Dt);
                // A spy of its own gets a full load of land mines (MachLogGarrison::update); a bunker only shelters.
                if (garrison.Spec.SubType is null && machine.IsSpy && machine.Race == garrison.Race)
                    machine.Mines = machine.Stats.MineCapacity ?? 0;
            }
        }
    }

    private void UpdateHeal(Machine healer, HealOrder heal)
    {
        var target = Find<Machine>(heal.Target);
        var charger = healer.Weapons.FirstOrDefault(w => w.IsHealer);
        if (target is null || target.IsDead || target.Inside is not null || charger is null
            || target.HitPoints >= target.MaxHitPoints && !IsInfected(target))
        {
            healer.Order = Order.Idle;
            return;
        }

        if (healer.DistanceTo(target) > charger.Spec.Range * 0.95f)
        {
            if (Options.OriginalMotion)
                MoveCloserToHeal(healer, target, charger.Spec.Range);
            else
                Approach(healer, target.Position);
            return;
        }
        healer.Path.Clear();
        healer.PathIndex = 0;
        // As in an attack, a healer that turns its upper body aims with that (MachLogHealOperation).
        if (!healer.CanTurnUpperBody)
            Face(healer, target.Position);
        // Its beam ends the virus at once.
        EndInfection(target, healed: true);
        // MachLogSuperCharger: DAMAGE hit points per second while the beam holds.
        AddHitPoints(target, charger.Spec.Damage * Dt);
        if (target.HitPoints >= target.MaxHitPoints && SoundTable.VoiceOf(healer) is { } voice)
            SendVoiceMail(healer.Race, $"VID_{voice}_HEALING_COMPLETE", healer.Id);
    }

    /// <summary>Idle healers look after damaged machines nearby, as the original's administrators did.</summary>
    private void SeekPatients(Machine healer)
    {
        if (Tick % 10 != healer.Id % 10)
            return;
        var patient = Machines
            .Where(m => m.Race == healer.Race && m.Id != healer.Id && m.Inside is null && (m.HitPoints < m.MaxHitPoints || IsInfected(m)) && !m.IsDead)
            .Where(m => healer.DistanceTo(m) <= healer.Stats.ScannerRange)
            .MinBy(m => healer.DistanceTo(m));
        if (patient is not null)
            Send(healer, new HealOrder(patient.Id), patient.Position);
    }

    private bool AtBuilding(Machine machine, Construction building)
    {
        if (Options.OriginalMotion)
            return AtBuildPoint(machine, building);
        if (InReach(machine, building))
        {
            machine.Path.Clear();
            machine.PathIndex = 0;
            Face(machine, building.Position, FaceBuildingWithin);
            return true;
        }
        Approach(machine, ClosestPointOutside(building, machine.Position));
        return false;
    }

    private void UpdateRepair(Machine constructor, RepairOrder repair)
    {
        var building = Find<Construction>(repair.Building);
        if (building is null || building.HitPoints >= building.MaxHitPoints)
        {
            constructor.Order = Order.Idle;
            return;
        }
        if (!AtBuilding(constructor, building))
            return;

        Mend(constructor, building);
        if (building.HitPoints >= building.MaxHitPoints)
            ReportJobDone(constructor, "VID_DOZER_BUILDING_REPAIRED");
    }

    /// <summary>
    /// A tick of a constructor's repair (oprepair.cpp): CONSTRUCTION_RATE BMUs per minute from the bank, turned into hit
    /// points in proportion to the building's cost. A Wired hero mends its towers <paramref name="speed"/> times as fast,
    /// and its bank is drawn on as the hangar charges: the pod's warnings of a low bank are the original's, not Wired's. A
    /// hero of a race of several heroes, and its escorts, draw on that hero's own bank (<see cref="Bank(WiredState)"/>).
    /// </summary>
    private void Mend(Machine constructor, Construction building, float speed = 1)
    {
        var wanted = (constructor.Stats.ConstructionRate ?? 0) / 60f * speed * Dt;
        float bmu;
        if (Wired is null)
            bmu = SpendBmu(constructor.Race, wanted);
        else if (Wired.Heroes.GetValueOrDefault(constructor.Owner) is { OwnBank: true } own)
        {
            bmu = MathF.Min(wanted, own.Bank);
            own.Bank -= bmu;
        }
        else
        {
            var bank = Races[constructor.Race];
            bmu = MathF.Min(wanted, bank.Bmu);
            bank.Bmu -= bmu;
        }
        AddHitPoints(building, HitPointValue(building, bmu));
    }

    private void UpdateCapture(Machine constructor, CaptureOrder capture)
    {
        var building = Find<Construction>(capture.Building);
        if (building is null || building.Race == constructor.Race)
        {
            constructor.Order = Order.Idle;
            return;
        }
        if (!AtBuilding(constructor, building))
            return;

        var bmu = (constructor.Stats.ConstructionRate ?? 0) * EnemyCaptureMultiplier / 60f * Dt;
        // Never wears the building down past what capturing needs (0.3 of its hit points).
        var floor = 0.3f * building.MaxHitPoints;
        var removed = MathF.Min(HitPointValue(building, bmu), MathF.Max(0, building.HitPoints - floor));
        AddHitPoints(building, -removed);
        if (building.HitPoints < building.MaxHitPoints * CaptureRatio)
        {
            // A captured factory stops, and its new owner gets back three quarters of what the machine it was
            // building had cost so far (MachLogCaptureOperation, MachLogFactory::cancelAllProduction).
            var refund = Options.OriginalCapture && building.ProductionQueue.Count > 0 ? building.ProductionSpent * CancelRefund : 0;
            TakeOver(building, constructor.Race);
            // It is the capturer's (the race's first player's in a race of one).
            building.GiveTo(constructor.Owner);
            if (refund > 0)
                AddBmu(constructor.Race, refund);
            constructor.Order = Order.Idle;
            ReportJobDone(constructor, "VID_DOZER_BUILDING_CAPTURED");
        }
    }

    private void UpdateDeconstruct(Machine constructor, DeconstructOrder deconstruct)
    {
        var building = Find<Construction>(deconstruct.Building);
        if (building is null || building.IsDead)
        {
            constructor.Order = Order.Idle;
            return;
        }
        if (!AtBuilding(constructor, building))
            return;

        var own = building.Race == constructor.Race;
        var bmu = (constructor.Stats.ConstructionRate ?? 0) * (own ? FriendlyDeconstructMultiplier : EnemyDeconstructMultiplier) / 60f * Dt;
        var hitPoints = HitPointValue(building, bmu);
        // opdecons.cpp: whatever comes off is cashed in at the recycle refund.
        if (hitPoints > building.HitPoints)
        {
            bmu *= building.HitPoints / hitPoints;
            hitPoints = building.HitPoints;
        }
        // The original blames whoever takes it down, its owner too (opdecons.cpp): a smelter or pod demolished by its
        // own race loses no stores (see LoseStores).
        if (!own || Options.OriginalBank)
            (building.LastHitBy, building.LastHitByPlayer) = (constructor.Race, constructor.Owner);
        AddHitPoints(building, -hitPoints);
        AddBmu(constructor.Race, bmu * RecycleRefund);
        if (building.IsDead)
        {
            constructor.Order = Order.Idle;
            ReportJobDone(constructor, "VID_DOZER_BUILDING_DECONSTRUCTED");
        }
    }

    private void UpdateRecycle(Machine machine, RecycleOrder recycle)
    {
        var smelter = Find<Construction>(recycle.Smelter);
        if (smelter is null || !smelter.Complete)
        {
            machine.Order = Order.Idle;
            return;
        }
        if (!AtBuilding(machine, smelter))
            return;

        // What it is worth goes to the race of the smelter, whoever's that is (MachLogRecycleOperation::doUpdate).
        AddBmu(smelter.Race, RecycleValue(machine));
        if (smelter.IsType("SMELTER"))
            smelter.OreDroppedTick = Tick;
        Raise(new GameEvent(GameEventKind.Recycled, machine.Id, machine.Position, smelter.Id, machine.Spec.TypeName));
        RemoveQuietly(machine);
    }

    private void UpdateEnterGarrison(Machine machine, EnterGarrisonOrder enter)
    {
        var garrison = Find<Construction>(enter.Garrison);
        if (garrison is null || !CanEnter(machine, garrison))
        {
            machine.Order = Order.Idle;
            return;
        }
        if (garrison.Race == machine.Race && !HasFreeBay(garrison))
        {
            machine.Order = Order.Idle;
            return;
        }
        if (!ThroughDoor(machine, garrison))
            return;

        machine.Order = Order.Idle;
        machine.Doorway = null;
        machine.Inside = garrison.Id;
        machine.Position = BayFor(machine, garrison);
        garrison.Garrisoned.Add(machine.Id);
    }

    /// <summary>How many machines fit in a garrison: its <c>STATION ... PARK</c> places in parmdata.</summary>
    public static int GarrisonStations(Construction garrison) =>
        Math.Max(1, garrison.Stats.Geometry.Count(g => g.Keyword == "STATION" && g.Args[^1] == "PARK"));

    /// <summary>Brings a garrisoned machine, a spy in an enemy lab or a technician in its own (<see cref="MatchOptions.LeaveLabs"/>) out by the door; does nothing for anyone else.</summary>
    private void LeaveGarrison(Machine machine)
    {
        if (machine.Inside is not { } id || Find<Construction>(id) is not { } garrison
            || !garrison.Garrisoned.Remove(machine.Id) && !(Options.LeaveLabs && garrison.Technicians.Remove(machine.Id)))
            return;
        machine.Inside = null;
        machine.Stealing = null;
        machine.Position = DoorOf(garrison, machine);
    }

    /// <summary>
    /// Brings a machine into a building through its door, as the original's entrances did: up to the point before
    /// the door, then straight through it to the point inside. True once it is in; for a building without an
    /// entrance, once it stands at it.
    /// </summary>
    private bool ThroughDoor(Machine machine, Construction building)
    {
        if (building.EntranceOutside is not { } outside || building.EntranceInside is not { } inside)
            return AtBuilding(machine, building);
        if (machine.Doorway != building.Id)
        {
            if (Vector2.DistanceSquared(machine.Position, outside) > 2 * 2)
            {
                Approach(machine, outside);
                return false;
            }
            machine.Doorway = building.Id;
            machine.Path.Clear();
            machine.PathIndex = 0;
        }
        return StepTowards(machine, inside);
    }

    /// <summary>Walks straight at a point, through a door and all; true on arrival.</summary>
    private bool StepTowards(Machine machine, Vector2 point)
    {
        if (Options.OriginalMotion)
        {
            _straightWay.Clear();
            _straightWay.Add(point);
            return Travel(machine, _straightWay, 0, Way.Straight) >= 1;
        }
        var offset = point - machine.Position;
        var distance = offset.Length();
        var step = machine.Stats.Speed * Dt;
        if (distance <= step)
        {
            machine.Position = point;
            return true;
        }
        machine.Facing = DetMath.Atan2(offset.Y, offset.X);
        machine.Position += offset / distance * step;
        return false;
    }

    /// <summary>
    /// Where a machine comes out of a building: the point before its door, or else a free spot outside on its
    /// entrance side (the original doors face +x before rotation).
    /// </summary>
    private Vector2 DoorOf(Construction building, Machine machine)
    {
        if (building.EntranceOutside is { } outside && Nav.IsFree(outside, MobilityOf(machine)))
            return outside;
        var angle = building.Orientation * MathF.PI / 180;
        var outward = new Vector2(DetMath.Cos(angle), DetMath.Sin(angle));
        var far = building.Position + outward * (building.Radius + 20);
        for (var ring = 0; ring < 6; ring++)
        {
            var candidate = ClosestPointOutside(building, far) + outward * (ring * Nav.CellSize);
            if (Nav.IsFree(candidate, MobilityOf(machine)))
                return candidate;
        }
        return ClosestPointOutside(building, far);
    }

    /// <summary>
    /// A building changes sides: a smelter or pod takes its share of the bank along, production and research stop,
    /// and whoever was inside comes out. It is the new race's first player's unless given to another right after.
    /// </summary>
    private void TakeOver(Construction building, Race race)
    {
        var stores = Options.OriginalCapture ? StoresLost(building) : 0;
        building.Race = race;
        if (stores > 0)
            AddBmu(race, stores);
        if (Options.OriginalCapture)
            DropFromRoutes(building);
        // Nobody goes on repairing an opponent's base (MachLogRepairOperation::clientSpecificNotification).
        foreach (var constructor in Machines.Where(m => m.Order is RepairOrder repair && repair.Building == building.Id && AreEnemies(m.Race, race)))
            constructor.Order = Order.Idle;
        building.DisplayAs = null;
        building.ProductionQueue.Clear();
        building.ProductionOwners.Clear();
        building.ProductionSpent = 0;
        building.ResearchQueue.Clear();
        foreach (var machine in building.Technicians.Concat(building.Garrisoned).Select(Find<Machine>).OfType<Machine>().ToList())
        {
            machine.Inside = null;
            machine.Position = DoorOf(building, machine);
        }
        building.Technicians.Clear();
        building.Garrisoned.Clear();
        _turretTargets.Remove(building.Id);
        Raise(new GameEvent(GameEventKind.RaceChanged, building.Id, building.Position, Detail: race.ToString()));
    }

    /// <summary>
    /// The BMUs a smelter or pod takes along when it changes sides (MachLogSmelter/MachLogPod::assignToDifferentRace):
    /// its race's bank shrinks by the share of storage lost (MachLogRaces::reduceCapacityWithPenalty), and the
    /// building carries what was lost, at most its own capacity.
    /// </summary>
    private float StoresLost(Construction building)
    {
        if (building.Spec.Type is not ("SMELTER" or "POD") || !Races.TryGetValue(building.Race, out var losing))
            return 0;
        var lost = building.Stats.Capacity ?? 0;
        var capacity = BmuCapacity(building.Race);
        if (lost <= 0 || capacity <= 0)
            return 0;
        var before = losing.Bmu;
        losing.Bmu *= 1 - MathF.Min(1, (float)lost / capacity);
        return MathF.Min(before - losing.Bmu, lost);
    }

    /// <summary>
    /// A finished smelter or pod is destroyed and its race loses the storage (MachLogSmelter/MachLogPod::beHit): brought
    /// down by an enemy, the bank shrinks by the share of storage lost, as when it is captured; by the race's own hand
    /// (demolition, self-destruct, its own fire) the BMUs move to the other stores and only what no longer fits is lost
    /// (MachLogRaces::reduceCapacityNoPenalty).
    /// </summary>
    private void LoseStores(Construction building)
    {
        if (!building.Complete || building.Spec.Type is not ("SMELTER" or "POD") || !Races.TryGetValue(building.Race, out var losing))
            return;
        if (building.LastHitBy != building.Race)
            StoresLost(building);
        else
            losing.Bmu = MathF.Min(losing.Bmu, BmuCapacity(building.Race) - (building.Stats.Capacity ?? 0));
    }

    /// <summary>
    /// MachLogTreacheryOrb: a machine hit by the orb defects to the shooter's race. It is the new race's first player's
    /// unless given to another right after, and no driver of its old race drives it any more.
    /// </summary>
    private void Defect(Machine machine, Race race)
    {
        LeaveGarrison(machine);
        if (machine.ShownRace != race && SoundTable.VoiceOf(machine) is { } voice)
            SendVoiceMail(race, $"VID_{voice}_CHANGED_RACE", machine.Id);
        // Back with the race it was built for it regains its squadron (MachLogMachine::assignToDifferentRace).
        if (race == machine.BuiltFor)
            (machine.Squad, machine.OldSquad) = (machine.OldSquad, null);
        else
            (machine.Squad, machine.OldSquad) = (null, machine.Squad);
        // Healers of its old side let it go (MachLogHealOperation::beNotified).
        foreach (var healer in Machines.Where(m => m.Order is HealOrder heal && heal.Target == machine.Id && m.Race != race))
            healer.Order = Order.Idle;
        machine.Race = race;
        machine.Driver = null;
        machine.DisplayAs = null;
        machine.SelfDestructAt = null;
        machine.Order = Order.Idle;
        machine.Path.Clear();
        machine.PathIndex = 0;
        // In a run it leaves its driver's hands, or the player would go on driving what now belongs to the other side.
        if (Wired is not null)
        {
            machine.DrivenByPlayer = false;
            ForgetDriver(machine);
        }
        Raise(new GameEvent(GameEventKind.RaceChanged, machine.Id, machine.Position, Detail: race.ToString()));
    }

    /// <summary>Hit points for this many BMUs of the building (MachLogConstruction::hitPointValueOfBMUs).</summary>
    private static float HitPointValue(Construction building, float bmu) =>
        building.Stats.Cost <= 0 ? 0 : bmu / building.Stats.Cost * building.MaxHitPoints;

    /// <summary>Adds (or removes) hit points, keeping fractions until they make a whole point.</summary>
    internal void AddHitPoints(Actor actor, float amount)
    {
        _hitPointCarry.TryGetValue(actor.Id, out var carry);
        carry += amount;
        var whole = (int)carry;
        _hitPointCarry[actor.Id] = carry - whole;
        actor.HitPoints = Math.Clamp(actor.HitPoints + whole, 0, actor.MaxHitPoints);
    }
}
