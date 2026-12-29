using System.Numerics;
using Machines.Sim.Survival;

namespace Machines.Sim.World;

public sealed partial class GameWorld
{
    /// <summary>How close a machine must be to a building's edge to work on it, load or unload.</summary>
    public const float InteractionDistance = 6f;

    /// <summary>
    /// Whether a machine is close enough to work on a building. The grid blocks up to one cell around a
    /// footprint, so the nearest free spot can be a cell further out; that still counts.
    /// </summary>
    /// <summary>The building a constructor is at work on (building or repairing it, and standing at it), if any.</summary>
    public Construction? WorkedOn(Machine machine) => machine.Order switch
    {
        ConstructOrder construct when Find<Construction>(construct.Construction) is { Complete: false } site && InReach(machine, site) => site,
        RepairOrder repair when Find<Construction>(repair.Building) is { } damaged && InReach(machine, damaged) => damaged,
        _ => null,
    };

    private bool InReach(Machine machine, Construction building) =>
        building.DistanceFrom(machine.Position) <= InteractionDistance + machine.Radius + Nav.CellSize * 1.5f;

    private readonly Dictionary<int, (Vector2 Position, float Since)> _progress = [];

    /// <summary>Seconds between route updates while chasing a moving target.</summary>
    private const float RepathInterval = 1.5f;

    private readonly Dictionary<int, float> _nextRepath = [];

    /// <summary>
    /// First-person controls per machine: forward speed and turn rate (-1..1, positive = left), sideways speed (-1..1,
    /// positive = left) and whether it turns at the slow rate.
    /// </summary>
    public Dictionary<int, (float Forward, float Turn, float Strafe, bool Slow)> DriveInput { get; } = [];

    private void Drive(Machine machine)
    {
        DriveInput.TryGetValue(machine.Id, out var input);
        // Anchored tracks go neither forward nor sideways; the hull still turns.
        if (Wired is not null && Rooted(machine))
            input = (0, input.Turn, 0, input.Slow);
        if (Options.OriginalMotion)
        {
            DriveAsTheOriginal(machine, input);
            return;
        }
        // The original's first-person turn rate (degrees per second) from GENERAL_DATA.
        var turnRate = Data.Parm.General.FirstPersonMaxFastTurnRate * MathF.PI / 180;
        machine.Facing += input.Turn * turnRate * Dt;
        var direction = new Vector2(DetMath.Cos(machine.Facing), DetMath.Sin(machine.Facing));
        var step = direction * (input.Forward * machine.Stats.Speed * StoryPace(machine) * Dt);
        if (step == Vector2.Zero)
            return;
        SlideOn(machine, step);
    }

    /// <summary>
    /// Moves a driven machine by a step; blocked ahead, it slides along the obstacle as far as the way is open, on
    /// whichever of the grid's axes still lets it on (MachLog1stPersonMachineHandler::nextPositionOk slid along the
    /// polygon's edge). False when it cannot move at all.
    /// </summary>
    private bool SlideOn(Machine machine, Vector2 step)
    {
        var (along, across) = MathF.Abs(step.X) >= MathF.Abs(step.Y)
            ? (new Vector2(step.X, 0), new Vector2(0, step.Y))
            : (new Vector2(0, step.Y), new Vector2(step.X, 0));
        foreach (var move in (ReadOnlySpan<Vector2>)[step, along, across])
        {
            if (CanDriveTo(machine, machine.Position + move))
            {
                machine.Position += move;
                return true;
            }
        }
        return false;
    }

    /// <summary>
    /// Whether a machine driven in first person may go on to <paramref name="next"/>: onto open ground on the planet,
    /// through a building's door and over the floor behind it, or, while it stands on blocked ground (beside a
    /// building, or set down on rock), anywhere nearer to open ground.
    /// </summary>
    private bool CanDriveTo(Machine machine, Vector2 next)
    {
        var water = MobilityOf(machine);
        if (!Nav.OnPlanet(next) || LeafInWay(machine, machine.Position, next) || RailInWay(machine, machine.Position, next))
            return false;
        if (Nav.IsFree(next, water) || WayInAt(machine, next) is not null)
            return true;
        // Within a building the walls hold it.
        if (WayInAt(machine, machine.Position) is not null)
            return false;
        return !Nav.IsFree(machine.Position, water) && Nav.NearestFreePoint(machine.Position, water) is { } open
            && Vector2.DistanceSquared(next, open) < Vector2.DistanceSquared(machine.Position, open);
    }

    private void UpdateMachine(Machine machine)
    {
        // A gorilla busy punching stands still and waits.
        if (Busy(machine))
        {
            if (Options.OriginalMotion)
                Settle(machine);
            return;
        }
        // An anchored Colossus without a driver keeps its orders for later and only turns to what it fights.
        if (Wired is not null && !machine.DrivenByPlayer && Rooted(machine))
        {
            HoldRooted(machine);
            if (Options.OriginalMotion)
                Settle(machine);
            return;
        }
        if (!Options.OriginalMotion)
        {
            UpdateOrder(machine);
            NextInSeries(machine);
            return;
        }
        StepClear(machine);
        // One asked to make way steps aside first, then goes on with its order.
        if (!StepAside(machine))
            UpdateOrder(machine);
        NextInSeries(machine);
        Settle(machine);
    }

    private void UpdateOrder(Machine machine)
    {
        if (machine.DrivenByPlayer)
        {
            Drive(machine);
            CrossThreshold(machine);
            if (machine.Order is AttackOrder)
                machine.Order = Order.Idle;
            return;
        }
        // A seeker of the story that noticed something stops and turns to it, or stands sweeping at a point of its round (GameWorld.StorySight).
        if (Story is not null && StoryHolds(machine))
            return;

        switch (machine.Order)
        {
            case SearchOrder search:
                UpdateSearch(machine, search);
                break;

            case MoveOrder:
                if (!FollowPath(machine))
                    machine.Order = Order.Idle;
                break;

            case StandGroundOrder:
                // It fires from where it stands (UpdateCombat) and goes nowhere. A Wired hero that aims with its hull
                // turns it to what it fires at, as it waits for its gun.
                if (Wired is not null && !machine.CanTurnUpperBody && IsWiredHero(machine) && FiringAt(machine) is { } foe)
                    Face(machine, foe.Position);
                break;

            case DropMinesOrder drop:
                UpdateDropMines(machine, drop);
                break;

            case RefillMinesOrder refill:
                UpdateRefillMines(machine, refill);
                break;

            case EvadeOrder evade:
                UpdateEvade(machine, evade);
                break;

            case AttackMoveOrder attackMove:
                if (!FollowPath(machine))
                    machine.Order = Order.Idle;
                else if (NearestEnemy(machine, ScannerReach(machine)) is { } enemy)
                    Send(machine, new AttackOrder(enemy.Id, attackMove.Target), enemy.Position);
                break;

            case AttackOrder attack:
                UpdateAttack(machine, attack);
                break;

            case FollowOrder follow:
                UpdateFollow(machine, follow);
                break;

            case ConstructOrder construct:
                UpdateConstruct(machine, construct);
                break;

            case LocateOrder locate:
                UpdateLocate(machine, locate);
                break;

            case TransportOrder transport:
                UpdateTransport(machine, transport);
                break;

            case EnterLabOrder enter:
                UpdateEnterLab(machine, enter);
                break;

            case PatrolOrder patrol:
                if (!FollowPath(machine))
                {
                    if (Story is not null && StoryDwells(machine, patrol))
                        break;
                    var next = (patrol.Next + 1) % patrol.Points.Count;
                    Send(machine, patrol with { Next = next }, patrol.Points[next]);
                }
                else if (machine.CanFight && NearestEnemy(machine, ScannerReach(machine)) is { } enemy)
                {
                    // The fight is part of the patrol, which goes on after it (MachLogPatrolOperation's sub-operation);
                    // an administrator sets its idle squadron on the enemy too.
                    Send(machine, new AttackOrder(enemy.Id, Back: new Interrupted(patrol, patrol.Points[patrol.Next], Chases: false)), enemy.Position);
                    if (machine.Spec.Type == "ADMINISTRATOR" && machine.Squad is { } squad)
                        foreach (var fighter in SquadMembers(machine.Race, SquadScope(machine.Race, machine.Owner), squad).Where(m => m.CanFight && m.Order is IdleOrder && !m.IsDead).ToList())
                            Send(fighter, new AttackOrder(enemy.Id), enemy.Position);
                }
                break;

            case ReturnOrder going:
                UpdateReturn(machine, going);
                break;

            case HealOrder heal:
                UpdateHeal(machine, heal);
                break;

            case RepairOrder repair:
                UpdateRepair(machine, repair);
                break;

            case CaptureOrder capture:
                UpdateCapture(machine, capture);
                break;

            case DeconstructOrder deconstruct:
                UpdateDeconstruct(machine, deconstruct);
                break;

            case RecycleOrder recycle:
                UpdateRecycle(machine, recycle);
                break;

            case EnterGarrisonOrder garrison:
                UpdateEnterGarrison(machine, garrison);
                break;

            case BoardOrder board:
                UpdateBoard(machine, board);
                break;

            case DeployOrder deploy:
                UpdateDeploy(machine, deploy);
                break;

            case IdleOrder when _rearTo.Remove(machine.Id, out var rear):
                Face(machine, machine.Position * 2 - rear, MathF.PI - ApcEntryAngle - 0.05f);
                break;

            case IdleOrder when machine.CanHeal && !machine.DrivenByPlayer:
                SeekPatients(machine);
                break;

            case ScavengeOrder scavenge:
                UpdateScavenge(machine, scavenge);
                break;

        }
    }

    /// <summary>Moves along the planned path; false once there is nothing left to walk.</summary>
    private bool FollowPath(Machine machine)
    {
        if (machine.DrivenByPlayer)
            return true;
        if (machine.PathIndex >= machine.Path.Count)
            return false;

        if (Options.OriginalMotion)
        {
            machine.PathIndex = Travel(machine, machine.Path, machine.PathIndex, Way.Order);
            if (machine.Path.Count == 0)
                return false;
        }
        else
        {
            var target = machine.Path[machine.PathIndex];
            var step = machine.Stats.Speed * Dt;
            if (Wired is not null)
                step *= WiredChips.Pace(this, machine);
            var offset = target - machine.Position;
            var distance = offset.Length();

            // A deck door's leaf still sliding open in the way: it waits before it (GameWorld.Deck).
            if (LeafInWay(machine, machine.Position, distance <= step ? target : machine.Position + offset / distance * step))
                return true;
            if (distance <= step)
            {
                machine.Position = target;
                machine.PathIndex++;
            }
            else
            {
                var direction = offset / distance;
                machine.Position += direction * step;
                machine.Facing = DetMath.Atan2(direction.Y, direction.X);
            }
        }

        // Plan again when the waypoint itself got blocked (usually by a new building), or when the machine
        // has made no headway for a few seconds.
        if (machine.PathIndex < machine.Path.Count && !Nav.IsFree(machine.Path[machine.PathIndex], MobilityOf(machine)) || Stuck(machine))
        {
            var goal = machine.Path[^1];
            machine.Path.Clear();
            machine.PathIndex = 0;
            machine.Path.AddRange(Nav.FindPath(machine.Position, goal, MobilityOf(machine)));
            return machine.Path.Count > 0;
        }
        return true;
    }

    private bool Stuck(Machine machine)
    {
        if (!_progress.TryGetValue(machine.Id, out var last) || Vector2.DistanceSquared(last.Position, machine.Position) > 4)
        {
            _progress[machine.Id] = (machine.Position, Time);
            return false;
        }
        // With the original's motion a machine also waits for others in its way, and tries again; only a long wait
        // (two machines each waiting for the other) has it look for a new way.
        if (Time - last.Since < (Options.OriginalMotion ? StuckWaiting : 3))
            return false;
        _progress[machine.Id] = (machine.Position, Time);
        return true;
    }

    private void Approach(Machine machine, Vector2 goal)
    {
        _nextRepath.TryGetValue(machine.Id, out var due);
        if (machine.PathIndex >= machine.Path.Count || Time >= due)
        {
            machine.Path.Clear();
            machine.PathIndex = 0;
            machine.Path.AddRange(Nav.FindPath(machine.Position, goal, MobilityOf(machine)));
            _nextRepath[machine.Id] = Time + RepathInterval;
        }
        FollowPath(machine);
    }

    private void Face(Machine machine, Vector2 point, float within = FaceWithin)
    {
        if (Options.OriginalMotion)
        {
            TurnToFace(machine, point, within);
            return;
        }
        var d = point - machine.Position;
        if (d.LengthSquared() > 0.01f)
            machine.Facing = DetMath.Atan2(d.Y, d.X);
    }

    // ---- fighting -------------------------------------------------------------------------------

    /// <summary>
    /// The end of an attack, its target gone or given up: ready at once for the next target
    /// (MachLogAttackOperation::beNotified). On an attack-move, the next enemy in sight is taken on at once, as the move
    /// would the next tick: when a target falls, everyone who shot at it would otherwise plan the way on to its own
    /// place, only to drop it again. One that broke off something for the fight takes that up again.
    /// </summary>
    private void EndAttack(Machine machine, AttackOrder attack)
    {
        machine.Alert.NoChecksBefore = Time;
        if (attack.Back is { } back)
            TakeUpAgain(machine, back);
        else if (attack.Then is { } then && NearestEnemy(machine, ScannerReach(machine)) is { } next)
            Send(machine, new AttackOrder(next.Id, then), next.Position);
        else if (attack.Then is { } on)
            Send(machine, new AttackMoveOrder(on), on);
        else
            machine.Order = Order.Idle;
    }

    private void UpdateAttack(Machine machine, AttackOrder attack)
    {
        var target = FindTarget(attack.Target);
        if (target is null || target.IsDead || !CanAttack(machine.Race, target) || !CanFireAt(machine, target) || Indoors(target)
            || Wired is not null && Shadowed(machine, target))
        {
            EndAttack(machine, attack);
            return;
        }

        if (ChaseOver(machine, attack, target))
        {
            TakeUpAgain(machine, attack.Back!);
            return;
        }

        var range = machine.Weapons.Where(w => w.DealsDamage || w.IsTreachery).Select(w => w.Spec.Range).DefaultIfEmpty(0).Min();
        // The story's Thresher chasing one of the trio closes in by his own rule (GameWorld.StoryChase).
        if (StoryCloses(machine, target, range))
            return;
        // In range but behind cover, or too high or low for its weapons to tilt to, it moves closer (MachLogAttackOperation's
        // MOVE_CLOSER; friendly cover comes to the same, as the disposition set for that goes to a variable of its own).
        if (machine.DistanceTo(target) <= range * FiringRangeShare && ClearShot(machine, target)
            && machine.Weapons.Any(w => w.FiresAt(target) && WithinTilt(machine, w, target)))
        {
            machine.Path.Clear();
            machine.PathIndex = 0;
            // A machine that turns its upper body aims with that and leaves its hull as it stands; the others turn
            // to face the target (MachLogAttackOperation's TURN_TO_FACE is for "non torso-twisty" machines).
            if (!machine.CanTurnUpperBody)
                Face(machine, target.Position);
        }
        else if (!machine.DrivenByPlayer)
        {
            // A Wired hero fighting by itself gives up a target it can neither shoot from here nor find a place to shoot
            // from (one standing inside a building's footprint), rather than stand by it for good.
            if (Options.OriginalMotion)
            {
                if (!MoveCloserToAttack(machine, target) && Wired is not null && IsWiredHero(machine))
                    EndAttack(machine, attack);
            }
            else
                Approach(machine, target.Position);
        }
    }

    /// <summary>
    /// It keeps two clearances off the machine it follows, on the line between them, and stands when that is close
    /// enough (MachLogMachineMotionSequencer with no follow offset); with the machine gone, the order ends, unless it
    /// is a Wired escort that waits for its hero.
    /// </summary>
    private void UpdateFollow(Machine machine, FollowOrder follow)
    {
        if (Find<Machine>(follow.Target) is not { IsDead: false, Inside: null } leader)
        {
            if (Wired is not null && WaitsForHero(machine, follow))
            {
                machine.Path.Clear();
                machine.PathIndex = 0;
            }
            else
                machine.Order = Order.Idle;
            return;
        }
        if (Story is not null && StoryFollow(machine, follow, leader))
            return;
        var gap = 2 * (machine.Stats.HighClearance + leader.Stats.HighClearance);
        var way = leader.Position - machine.Position;
        var distance = way.Length();
        if (distance > gap)
            Approach(machine, leader.Position - way / distance * gap);
        else
        {
            machine.Path.Clear();
            machine.PathIndex = 0;
        }
    }

    // ---- working --------------------------------------------------------------------------------

    private void UpdateConstruct(Machine machine, ConstructOrder construct)
    {
        var site = Find<Construction>(construct.Construction);
        if (site is null || site.Complete)
        {
            machine.Order = Order.Idle;
            return;
        }

        if (Options.OriginalMotion)
        {
            if (!AtBuildPoint(machine, site))
                return;
        }
        else if (!InReach(machine, site))
        {
            Approach(machine, ClosestPointOutside(site, machine.Position));
            return;
        }

        Face(machine, site.Position, FaceBuildingWithin);
        // The original's rate: RATE_CONSTRUCTION BMUs per minute, paid from the bank as the work goes on.
        var rate = (machine.Stats.ConstructionRate ?? 100) / 60f * Dt;
        var wanted = MathF.Min(rate, site.Stats.Cost - site.Built);
        var paid = SpendBmu(machine.Race, wanted);
        site.AddConstruction(paid);
        if (site.Complete)
        {
            site.MakeComplete();
            Races[site.Race].Score.ConstructionsBuilt++;
            Raise(new GameEvent(GameEventKind.ConstructionComplete, site.Id, site.Position, machine.Id, site.TypeName));
            if (site.Weapons.Any(w => w.Spec.TypeName == "NUCLEAR_MISSILE")
                && Constructions.Count(c => c.Race == site.Race && c.Complete && c.Weapons.Any(w => w.Spec.TypeName == "NUCLEAR_MISSILE")) == 1)
                WarnOfSuperweapon(site.Race, "VID_POD_ENEMY_NUKE_ONLINE");
            machine.Order = Order.Idle;
            ReportAwaitingJob(machine);
        }
    }

    private void UpdateEnterLab(Machine technician, EnterLabOrder enter)
    {
        var lab = Find<Construction>(enter.Lab);
        if (lab is null || !lab.Complete)
        {
            technician.Order = Order.Idle;
            return;
        }

        // Only its own race's stations hold a machine up; a spy slips into another race's lab however full it is.
        if (lab.Race == technician.Race && !HasFreeBay(lab))
        {
            technician.Order = Order.Idle;
            return;
        }
        if (!ThroughDoor(technician, lab))
            return;

        technician.Doorway = null;
        technician.Inside = lab.Id;
        technician.Position = BayFor(technician, lab);
        technician.Order = Order.Idle;
        // A spy in another race's lab waits there, downloading, until it is ordered out.
        (technician.IsSpy && lab.Race != technician.Race ? lab.Garrisoned : lab.Technicians).Add(technician.Id);
    }

    /// <summary>How many technicians fit in a lab: its <c>STATION ... RESEARCH</c> places in parmdata.</summary>
    public static int ResearchStations(Construction lab) =>
        Math.Max(1, lab.Stats.Geometry.Count(g => g.Keyword == "STATION" && g.Args[^1] == "RESEARCH"));

    /// <summary>
    /// The deposits a locator sent to <paramref name="target"/> drives over on the way (MachLogLocateOperation): those
    /// its race has not found within scanner range of the straight way there (or of where it stands, when it is
    /// there already) on ground it can reach, in the planet's order of sites.
    /// </summary>
    private List<int> SitesOnTheWay(Machine locator, Vector2 target)
    {
        var range = locator.Stats.ScannerRange;
        var water = MobilityOf(locator);
        return Sites.Where(s => !s.DiscoveredBy.Contains(locator.Race) && Nav.IsFree(s.Position, water)
                && DistanceToSegment(s.Position, locator.Position, target) < range)
            .Select(s => s.Id)
            .ToList();
    }

    private static float DistanceToSegment(Vector2 point, Vector2 from, Vector2 to)
    {
        var along = to - from;
        var length = along.LengthSquared();
        var t = length < 1e-4f ? 0 : Math.Clamp(Vector2.Dot(point - from, along) / length, 0, 1);
        return Vector2.Distance(point, from + along * t);
    }

    /// <summary>
    /// A locator drives onto each deposit on its list and finds it only there, within a metre of it, then goes on to
    /// its destination (MachLogLocateOperation::doUpdate); a deposit it cannot reach is passed over.
    /// </summary>
    private void UpdateLocate(Machine locator, LocateOrder locate)
    {
        var next = locate.Sites.FirstOrDefault(id => !Sites[id].DiscoveredBy.Contains(locator.Race), -1);
        if (next >= 0 && Vector2.DistanceSquared(locator.Position, Sites[next].Position) < 1)
        {
            DiscoverSite(Sites[next], locator);
            next = -1;
        }
        if (next < 0 && locate.Sites.Count > 0 || next >= 0 && !FollowPath(locator))
        {
            // On to the next deposit (passing over one it could not get to), or to the destination.
            var rest = locate.Sites.Where(id => id != next && !Sites[id].DiscoveredBy.Contains(locator.Race)).ToList();
            Send(locator, locate with { Sites = rest }, rest.Count > 0 ? Sites[rest[0]].Position : locate.Target);
            return;
        }
        if (next < 0 && !FollowPath(locator))
        {
            locator.Order = Order.Idle;
            SendVoiceMail(locator.Race, "VID_GEO_SEARCH_COMPLETE", locator.Id);
        }
    }

    private void DiscoverSite(MineralSiteState site, Machine locator)
    {
        site.DiscoveredBy.Add(locator.Race);
        Raise(new GameEvent(GameEventKind.SiteDiscovered, locator.Id, site.Position, site.Id, locator.Race.ToString()));
    }

    /// <summary>A point just outside a building, on the side facing the machine.</summary>
    private Vector2 ClosestPointOutside(Construction building, Vector2 from)
    {
        var (min, max) = building.Footprint;
        var clamped = Vector2.Clamp(from, min, max);
        var direction = clamped == from ? Vector2.Normalize(from - building.Position + new Vector2(0.01f, 0)) : Vector2.Normalize(from - clamped);
        return clamped + direction * (InteractionDistance * 0.5f);
    }
}
