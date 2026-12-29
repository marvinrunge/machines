using System.Numerics;
using Machines.Import.Model;
using Machines.Sim.Survival;
using Machines.Sim.Story;

namespace Machines.Sim.World;

/// <summary>
/// How machines drive with <see cref="MatchOptions.OriginalMotion"/>, after the original's motion sequencer
/// (MachLogMachineMotionSequencer, MachPhysMachine, PhysRampAcceleration). A machine at rest first turns on the spot
/// to its way, ramped up to its ROTATION_SPEED; then it speeds up at its ACCELERATION to its SPEED and slows to a
/// stop at the next rest point: the goal, a corner sharper than 45° or the sixth stretch of way. Through a gentler
/// corner it drives on at speed, turning over its last two metres before it. Where the original booked every stretch
/// in space and time, the remake checks each tick's step against the other machines, and a machine that would run
/// into one stops dead and reacts as the original did: it swerves, asks the other to make way, steps aside, picks
/// another place or waits.
/// </summary>
public sealed partial class GameWorld
{
    // A corner sharper than this is a rest point (MachLogMachineMotionSequencer's handbrakeTurnLimit).
    private const float SharpCorner = 45 * MathF.PI / 180;

    // At a gentler corner the machine turns to the new way over its last metres before it (START_ROTATION_DISTANCE).
    private const float StartRotationDistance = 2;

    // A run between rest points is at most this many stretches of way (MachLogMessageBroker::maximumMotionChunks).
    private const int MostChunks = 6;

    // Touching counts as running into: clearances are tested with this to spare.
    private const float Touch = 1e-4f;

    // A machine held up by another tries again after this long (MachLogMachineMotionSequencer::initiateMove).
    private const float BlockedRetry = 2;

    // The player's machines first try again this much later (MachLogMachineMotionSequencer::reserveChunk).
    private const float PlayerRetry = 0.5f;

    // How soon one stopped before a deck door's leaf still sliding open tries again, seconds.
    private const float LeafRetry = 0.2f;

    // How long a machine makes no headway before it plans a new way (the remake's 3 s are too short among waiting machines).
    private const float StuckWaiting = 10;

    // The time a machine asked to make way is given before the asker tries again.
    private const float MakeWayWait = 1.5f;

    // How far ahead a machine looks for one driven in first person (MachLog1stPersonHandler::preventImpendingCollisions).
    private const float DrivenLookAhead = 0.5f;

    // A machine facing a target or a building turns to it once it is further off than this.
    private const float FaceWithin = 0.05f;

    // A worker faces the building it works on to within this (MachLogLabourOperation).
    private const float FaceBuildingWithin = 0.3f;

    /// <summary>
    /// PhysRampAcceleration: from a starting speed up to a top speed at a rate, on at the top speed and down to a stop
    /// at the same rate, over a given length. A stretch too short to stop on from the starting speed doubles the rate
    /// until it is long enough, as the original did.
    /// </summary>
    private readonly struct Ramp
    {
        private readonly float _start, _peak, _rate, _up, _cruise, _upLength, _cruiseLength;

        public float Length { get; }
        public float Duration { get; }

        public Ramp(float length, float start, float top, float rate)
        {
            Length = MathF.Max(0, length);
            top = MathF.Max(top, 1e-3f);
            _start = Math.Clamp(start, 0, top);
            if (rate <= 0 || Length == 0)
            {
                // Without an acceleration it goes at its top speed at once.
                _peak = top;
                _cruiseLength = Length;
                _cruise = Length / top;
                Duration = _cruise;
                return;
            }
            while (_start * _start / (2 * rate) > Length)
                rate *= 2;
            _rate = rate;
            _peak = MathF.Max(_start, MathF.Min(top, MathF.Sqrt(rate * Length + _start * _start / 2)));
            _up = (_peak - _start) / rate;
            _upLength = (_peak * _peak - _start * _start) / (2 * rate);
            _cruiseLength = MathF.Max(0, Length - _upLength - _peak * _peak / (2 * rate));
            _cruise = _cruiseLength / _peak;
            Duration = _up + _cruise + _peak / rate;
        }

        /// <summary>The way covered after <paramref name="t"/> seconds.</summary>
        public float Covered(float t)
        {
            if (t <= 0)
                return 0;
            if (t >= Duration)
                return Length;
            if (t < _up)
                return _start * t + _rate * t * t / 2;
            t -= _up;
            if (t < _cruise)
                return _upLength + _peak * t;
            t -= _cruise;
            return MathF.Min(Length, _upLength + _cruiseLength + _peak * t - _rate * t * t / 2);
        }

        /// <summary>The speed after <paramref name="t"/> seconds.</summary>
        public float SpeedAt(float t)
        {
            if (t >= Duration)
                return 0;
            if (t < _up)
                return _start + _rate * MathF.Max(0, t);
            return t < _up + _cruise ? _peak : MathF.Max(0, _peak - _rate * (t - _up - _cruise));
        }

        /// <summary>The time it has covered <paramref name="way"/> after (the inverse of <see cref="Covered"/>).</summary>
        public float TimeAt(float way)
        {
            if (way <= 0)
                return 0;
            if (way >= Length)
                return Duration;
            if (_rate <= 0)
                return way / _peak;
            if (way < _upLength)
                return (MathF.Sqrt(_start * _start + 2 * _rate * way) - _start) / _rate;
            way -= _upLength;
            if (way < _cruiseLength)
                return _up + way / _peak;
            way -= _cruiseLength;
            return _up + _cruise + (_peak - MathF.Sqrt(MathF.Max(0, _peak * _peak - 2 * _rate * way))) / _rate;
        }

        /// <summary>
        /// The share of the time from <paramref name="from"/> to <paramref name="to"/> it speeds up, and the share it
        /// slows down.
        /// </summary>
        public (float SpeedingUp, float SlowingDown) Phases(float from, float to) =>
            (MathF.Max(0, MathF.Min(to, _up) - from), MathF.Max(0, to - MathF.Max(from, _up + _cruise)));
    }

    /// <summary>How a machine is moving: its run of way between rest points and its turn on the spot.</summary>
    private sealed class Motion
    {
        public float Speed;
        // Sideways, driven in first person (positive to the left).
        public float Side;
        public bool Driving;
        public Ramp Run;
        public float RunStart, RunCovered;
        public Vector2 RunGoal;
        // How far along the run each of its straight chunks ends.
        public float[] ChunkEnds = [];
        public bool Turning;
        public Ramp Turn;
        public float TurnStart, TurnFrom, TurnBy, TurnTo;
        // The last tick it drove or turned; a machine that did neither is at rest.
        public long MovedTick = -1;
        public float WaitUntil;
        // Times it was held up by a moving machine since it last got going, and the share of its speed it tries.
        public int Tries;
        public float SpeedShare = 1;
        // The share of its top speed its run was planned at (a story's hero walking or sprinting, StoryDrive); 1 for all others.
        public float Pace = 1;
        // Moved off its way (stepping sideways or aside, a new goal): it plans the way again if it cannot see on.
        public bool OffWay;
        // Times it stepped sideways for its goal, and that goal.
        public int Sidesteps;
        // Which machine held it up last, and since when (a story's hunter shoulders it aside after ShoveAfter).
        public int HeldBy;
        public float HeldSince;
        public Vector2 SidestepGoal;
        // In a crowd (GameWorld.Crowds): where it was held up and since when, and whether it now goes through its own side's
        // machines, those on the same move too, and from where.
        public Vector2 JamAt;
        public float JamSince = -1;
        public bool Passing;
        public bool PassesMates;
        public Vector2 PassFrom;
        // A crab walker's hull against the way it walks (a multiple of a quarter turn; see Crabs): 0 for every other machine.
        public float Crab;
    }

    // Stepping sideways for a goal that stays taken would go on for ever: after this many it looks for space near by.
    private const int MostSidesteps = 2;

    private readonly Dictionary<int, Motion> _motion = [];

    private Motion MotionOf(Machine machine)
    {
        if (!_motion.TryGetValue(machine.Id, out var motion))
            _motion[machine.Id] = motion = new Motion();
        return motion;
    }

    private readonly Dictionary<int, MachineMove> _moves = [];

    /// <summary>The last move a machine began, for its view to animate; null before its first.</summary>
    public MachineMove? MoveOf(int machine) => _moves.GetValueOrDefault(machine);

    // A run as the original told the physical machine of it: one move per straight chunk (MachLogMachineMotionSequencer
    // reserves a chunk for each point of the way), each speeding up and slowing down where the run's ramp does.
    private void AnnounceRun(Machine machine, Motion motion)
    {
        var chunks = new MoveChunk[motion.ChunkEnds.Length];
        var from = 0f;
        for (var i = 0; i < chunks.Length; i++)
        {
            var to = i == chunks.Length - 1 ? motion.Run.Duration : motion.Run.TimeAt(motion.ChunkEnds[i]);
            var (up, down) = motion.Run.Phases(from, to);
            chunks[i] = new MoveChunk(from, to, up, down);
            from = to;
        }
        _moves[machine.Id] = new MachineMove(MoveKind.Run, motion.RunStart, motion.Run.Duration, Chunks: chunks);
    }

    // A machine stopped in the middle of a move (MachLogMachineMotionSequencer::stopDead).
    private void AnnounceStop(Machine machine, Motion motion)
    {
        if (motion.Driving && motion.Speed > 0 || motion.Turning && motion.TurnStart >= 0)
            _moves[machine.Id] = new MachineMove(MoveKind.StopDead, Time);
    }

    /// <summary>How a machine's way may be changed when another is in it.</summary>
    private enum Way
    {
        /// <summary>Its order's path: it may swerve, step sideways or pick another place.</summary>
        Order,
        /// <summary>Straight at a door or a pad: it only asks the other to make way, or waits.</summary>
        Straight,
        /// <summary>Making way for another: it gives up when held up.</summary>
        Aside,
    }

    // Machines asked to make way: the point each steps aside to before it goes on with its order (moveOutOfWay).
    private readonly Dictionary<int, List<Vector2>> _aside = [];

    // The one-point way of a machine walking straight at a door or a pad.
    private readonly List<Vector2> _straightWay = [];

    /// <summary>
    /// Whether a machine stands at rest: neither moving nor about to, with a way to go and nothing to wait for (the
    /// original's resting obstacle).
    /// </summary>
    private bool IsResting(Machine machine) =>
        !IsMoving(machine) && !(machine.PathIndex < machine.Path.Count && !machine.DrivenByPlayer
            && (!_motion.TryGetValue(machine.Id, out var motion) || Time >= motion.WaitUntil));

    /// <summary>Whether a machine drove or turned during the last tick (or this one, once it has).</summary>
    private bool IsMoving(Machine machine) =>
        machine.DrivenByPlayer
            ? DriveInput.TryGetValue(machine.Id, out var input) && (input.Forward != 0 || input.Turn != 0 || input.Strafe != 0)
                || _motion.TryGetValue(machine.Id, out var driven) && (driven.Speed != 0 || driven.Side != 0)
            : _motion.TryGetValue(machine.Id, out var motion) && motion.MovedTick >= Tick - 1 && (motion.Driving || motion.Turning);

    /// <summary>
    /// Drives a machine one tick along a way from <paramref name="index"/>; returns the index of the next point it is
    /// heading for, the way's length once it is through.
    /// </summary>
    private int Travel(Machine machine, List<Vector2> path, int index, Way way)
    {
        var motion = MotionOf(machine);
        // Points it stands on already count as reached.
        while (index < path.Count && Vector2.DistanceSquared(machine.Position, path[index]) < 1e-6f)
            index++;
        if (index >= path.Count)
            return index;
        if (Time < motion.WaitUntil)
            return index;

        var end = motion.Driving ? path.IndexOf(motion.RunGoal, index) : -1;
        // A story's hero that set off walking and now sprints (or the other way) plans its run again from where it is.
        // So does a machine an arena's ability slows.
        if (end >= 0 && !motion.Turning && (Story is not null || Growing) && motion.Pace != StoryPace(machine))
            end = -1;
        if (end < 0)
        {
            if (!PlanRun(machine, motion, path, ref index, way))
                return index;
            end = path.IndexOf(motion.RunGoal, index);
        }
        if (motion.Turning)
        {
            // Turning on the spot counts as headway: it is not stuck.
            _progress[machine.Id] = (machine.Position, Time);
            if (TurnOnTheSpot(machine, motion))
            {
                motion.RunStart = Time + Dt;
                AnnounceRun(machine, motion);
            }
            return index;
        }
        motion.MovedTick = Tick;

        // Along the way by what the ramp covers this tick.
        var t = Time + Dt - motion.RunStart;
        var covered = motion.Run.Covered(t);
        var left = covered - motion.RunCovered;
        var position = machine.Position;
        var next = index;
        while (left > 1e-6f && next <= end)
        {
            var offset = path[next] - position;
            var length = offset.Length();
            if (length <= left)
            {
                position = path[next];
                left -= length;
                next++;
            }
            else
            {
                position += offset * (left / length);
                left = 0;
            }
        }
        if (t >= motion.Run.Duration)
        {
            position = path[end];
            next = end + 1;
        }

        // A deck door's leaf still sliding open in the way, or a container sliding on its rail in the escape's hold: it stops before
        // it and tries again a moment later (GameWorld.Deck, GameWorld.StoryHazards).
        if (LeafInWay(machine, machine.Position, position) || RailInWay(machine, machine.Position, position))
        {
            AnnounceStop(machine, motion);
            StopDead(motion);
            motion.MovedTick = Tick;
            motion.WaitUntil = Time + LeafRetry;
            return index;
        }
        if (motion.Passing)
            EndPassing(machine, motion);
        if (Blocker(machine, machine.Position, position) is { } blocker)
            return CrowdHeldUp(machine, motion, blocker, path, index, way);

        // It faces along its way, and over the last metres before a gentle corner turns to the next stretch.
        var heading = position != machine.Position
            ? DetMath.Atan2(position.Y - machine.Position.Y, position.X - machine.Position.X)
            : machine.Facing;
        if (next <= end)
        {
            var ahead = path[next] - position;
            if (ahead.LengthSquared() > 1e-6f)
                heading = DetMath.Atan2(ahead.Y, ahead.X);
            if (next < end && ahead.Length() < StartRotationDistance)
            {
                var after = path[next + 1] - path[next];
                var turnTo = DetMath.Atan2(after.Y, after.X);
                heading += AngleBetween(heading, turnTo) * (1 - ahead.Length() / StartRotationDistance);
            }
        }
        machine.Position = position;
        machine.Facing = heading + motion.Crab;
        motion.RunCovered = covered;
        motion.Speed = motion.Run.SpeedAt(t);
        if (next > end)
        {
            // At a rest point.
            motion.Driving = false;
            motion.Speed = 0;
            motion.Tries = 0;
            motion.SpeedShare = 1;
        }
        return next;
    }

    /// <summary>
    /// Plans the run from where the machine is to its next rest point; a machine at rest that faces elsewhere turns to
    /// its way first. Before it sets off, a machine resting in the way is swerved round (trySwerveMove), or driven up
    /// to (tryNearerPoint). False when it cannot set off this tick.
    /// </summary>
    private bool PlanRun(Machine machine, Motion motion, List<Vector2> path, ref int index, Way way)
    {
        var water = MobilityOf(machine);
        // A machine moved off its way (stepping sideways or aside, a new goal) plans it again when it cannot see the
        // next point (MachLogMachineMotionSequencer's movedOffPath).
        var offWay = motion.OffWay;
        motion.OffWay = false;
        if (offWay && way == Way.Order && ReferenceEquals(path, machine.Path) && Nav.IsFree(machine.Position, water)
            && !Nav.LineOfSight(machine.Position, path[index], water))
        {
            var goal = path[^1];
            path.Clear();
            path.AddRange(Nav.FindPath(machine.Position, goal, water));
            index = 0;
            machine.PathIndex = 0;
            if (path.Count == 0)
                return false;
        }

        if (way == Way.Order && motion.Speed == 0 && RestingBlocker(machine, machine.Position, path[index]) is { } resting)
        {
            if (Swerve(machine, machine.Position, path[index], resting, 0) is { } swerve)
                path.Insert(index, swerve);
            else if (NearerPoint(machine, machine.Position, path[index], resting) is { } nearer)
                path.Insert(index, nearer);
        }

        var from = machine.Position;
        var first = path[index] - from;
        var heading = DetMath.Atan2(first.Y, first.X);
        var start = motion.Speed;
        // A new way that turns sharply off the one it was on: it stops and turns.
        if (start > 0 && MathF.Abs(AngleBetween(machine.Facing - motion.Crab, heading)) > SharpCorner)
            start = 0;
        // A crab walker setting off takes the front of its four nearest the way, so it turns an eighth at most.
        if (start == 0)
            motion.Crab = Crabs(machine) ? CrabFor(machine.Facing, heading) : 0;

        var end = index;
        var length = first.Length();
        List<float> chunkEnds = [length];
        for (var k = index; k < path.Count - 1 && k - index + 1 < MostChunks; k++)
        {
            var inbound = path[k] - (k == index ? from : path[k - 1]);
            var outbound = path[k + 1] - path[k];
            if (MathF.Abs(AngleBetween(DetMath.Atan2(inbound.Y, inbound.X), DetMath.Atan2(outbound.Y, outbound.X))) > SharpCorner)
                break;
            length += outbound.Length();
            chunkEnds.Add(length);
            end = k + 1;
        }

        var top = machine.Stats.Speed * motion.SpeedShare * (machine.Order is LocateOrder ? 0.5f : 1);
        if (Wired is not null)
            top *= WiredChips.Pace(this, machine);
        // A story's hero the computer drives walks or sprints as a person's does (StoryDrive); a new pace plans the run again.
        var pace = motion.Pace = StoryPace(machine);
        motion.Run = new Ramp(length, start, top * pace, (StoryRate(machine) ?? machine.Stats.Acceleration) * pace);
        motion.ChunkEnds = [.. chunkEnds];
        motion.Driving = true;
        motion.RunGoal = path[end];
        motion.RunStart = Time;
        motion.RunCovered = 0;
        motion.Speed = start;
        motion.Turning = false;
        if (start == 0)
            StartTurn(machine, motion, heading + motion.Crab, machine.Stats.RotationSpeed * StoryTurnPace(machine));
        // A run that first turns on the spot is told of once it has turned.
        if (!motion.Turning)
            AnnounceRun(machine, motion);
        return true;
    }

    /// <summary>
    /// Starts a turn on the spot to a heading (MachPhysMachine::turn): ramped at ROTATION_ACCELERATION up to
    /// <paramref name="topRate"/> degrees a second, its ROTATION_SPEED but where <see cref="TurnTop"/> says less.
    /// </summary>
    private static void StartTurn(Machine machine, Motion motion, float heading, float topRate)
    {
        var by = AngleBetween(machine.Facing, heading);
        var top = topRate * MathF.PI / 180;
        if (MathF.Abs(by) < 1e-4f || top <= 0)
        {
            machine.Facing = heading;
            motion.Turning = false;
            return;
        }
        motion.Turning = true;
        motion.Turn = new Ramp(MathF.Abs(by), 0, top, machine.Stats.RotationAcceleration * MathF.PI / 180);
        motion.TurnFrom = machine.Facing;
        motion.TurnBy = by;
        motion.TurnTo = heading;
        motion.TurnStart = -1;
    }

    /// <summary>One tick of a turn on the spot; true once it faces the new heading.</summary>
    private bool TurnOnTheSpot(Machine machine, Motion motion)
    {
        motion.MovedTick = Tick;
        if (motion.TurnStart < 0)
        {
            motion.TurnStart = Time;
            _moves[machine.Id] = new MachineMove(MoveKind.Turn, Time, motion.Turn.Duration, motion.TurnBy);
        }
        var t = Time + Dt - motion.TurnStart;
        if (t >= motion.Turn.Duration)
        {
            machine.Facing = motion.TurnTo;
            motion.Turning = false;
            return true;
        }
        machine.Facing = motion.TurnFrom + MathF.Sign(motion.TurnBy) * motion.Turn.Covered(t);
        return false;
    }

    /// <summary>
    /// How fast a machine turns on the spot to face something, degrees a second: its ROTATION_SPEED, but a Wired hero
    /// without an upper body, which aims with its hull, no faster than a driver could aim it (<see cref="HeroBuild.HullAimRate"/>).
    /// </summary>
    private float TurnTop(Machine machine) =>
        HeroStateOf(machine) is { } state && !machine.CanTurnUpperBody
            ? MathF.Min(machine.Stats.RotationSpeed, state.Build(Data).HullAimRate)
            : machine.Stats.RotationSpeed;

    /// <summary>Turns a standing machine to face a point, at its own turning speed (MachLogTurnAnimation).</summary>
    private void TurnToFace(Machine machine, Vector2 point, float within)
    {
        var offset = point - machine.Position;
        if (offset.LengthSquared() <= 0.01f)
            return;
        var heading = DetMath.Atan2(offset.Y, offset.X);
        var motion = MotionOf(machine);
        // A crab walker turns the hull to the front of its four nearest the point; its head looks the rest of the way.
        motion.Crab = Crabs(machine) ? CrabFor(machine.Facing, heading) : 0;
        heading += motion.Crab;
        if (motion.Driving)
            AnnounceStop(machine, motion);
        motion.Driving = false;
        motion.Speed = 0;
        if (motion.Turning && MathF.Abs(AngleBetween(motion.TurnTo, heading)) > within)
            motion.Turning = false;
        if (!motion.Turning)
        {
            if (MathF.Abs(AngleBetween(machine.Facing, heading)) <= within)
                return;
            StartTurn(machine, motion, heading, TurnTop(machine));
            if (!motion.Turning)
                return;
        }
        TurnOnTheSpot(machine, motion);
    }

    /// <summary>A machine that neither drove nor turned this tick is at rest.</summary>
    private void Settle(Machine machine)
    {
        if (_motion.TryGetValue(machine.Id, out var motion) && motion.MovedTick != Tick)
        {
            AnnounceStop(machine, motion);
            motion.Speed = 0;
            motion.Side = 0;
            motion.Driving = false;
            motion.Turning = false;
        }
    }

    /// <summary>Stops at once, with no way to slow down (MachLogMachineMotionSequencer::stopDead).</summary>
    private static void StopDead(Motion motion)
    {
        motion.Speed = 0;
        motion.Side = 0;
        motion.Driving = false;
        motion.Turning = false;
    }

    // ---- other machines in the way ---------------------------------------------------------------

    /// <summary>
    /// The machine a step from <paramref name="from"/> to <paramref name="to"/> runs into, nearest first and the lower
    /// id on a tie. Machines it already overlaps where it stands are passed over, so those can drive apart
    /// (PhysConfigSpace2d's intersecting ids); one driven in first person is seen half a second ahead. With
    /// <paramref name="bodies"/> (a machine driven in first person, <see cref="BodiesBlock"/>) two stop where their fitted
    /// bodies would meet; otherwise where their circles would, which the motion sequencer's places, formations and ways
    /// round one another are measured in, and where the circles already overlap but the bodies do not (one driven in first
    /// person stopped there) where the bodies would. In a story every machine stops where the bodies would meet.
    /// </summary>
    private Machine? Blocker(Machine machine, Vector2 from, Vector2 to, bool restingOnly = false, bool bodies = false)
    {
        Machine? nearest = null;
        var best = float.MaxValue;
        var step = to - from;
        var stepLength = step.Length();
        var ahead = stepLength > 1e-6f ? step / stepLength * (MotionOf(machine).Speed * DrivenLookAhead) : Vector2.Zero;
        // A body may reach further from its middle than its circle (GameWorld.Bodies).
        foreach (var actor in FiledNear(from, stepLength + ReachOf(machine) + _machineReach + ahead.Length()))
        {
            if (actor is not Machine other || other == machine || other.IsDead || other.Inside is not null)
                continue;
            // A downed Grunt of the story lies flat: it stands in nobody's way (GameWorld.Companions).
            if (Story is not null && StoryLies(other))
                continue;
            // What flies passes over what drives, and the other way round: only machines on the same level meet.
            if (Flies(other) != Flies(machine))
                continue;
            var already = Vector2.DistanceSquared(from, other.Position);
            if (restingOnly && !IsResting(other))
                continue;
            if (PassesThrough(machine, other))
                continue;
            var end = other.DrivenByPlayer && !(Story is not null && FollowsInStory(machine, other)) ? to + ahead : to;
            // In fitted bodies, where their bodies would meet, not their circles (GameWorld.Bodies); in a story so for
            // every machine, on an order or not (GameWorld.StoryBodies).
            if ((bodies || Story is not null) && BodiesMeet(machine, other, from, end) is { } meets)
            {
                if (!meets)
                    continue;
            }
            else
            {
                var clearance = machine.Radius + other.Radius + Touch;
                if (already < clearance * clearance)
                {
                    // Their circles overlap. In fitted bodies one driven in first person may have stopped closer than the
                    // circles, where the bodies meet: one passing it on an order must not drive through it, so it stops
                    // where the bodies would meet, and only one whose body it already overlaps is passed over.
                    if (!FittedBodies || BodiesMeet(machine, other, from, end) is not true)
                        continue;
                }
                else if (DistanceToSegment(other.Position, from, end) >= clearance)
                    continue;
            }
            if (already < best || already == best && other.Id < nearest!.Id)
            {
                best = already;
                nearest = other;
            }
        }
        return nearest;
    }

    private Machine? RestingBlocker(Machine machine, Vector2 from, Vector2 to) => Blocker(machine, from, to, restingOnly: true);

    /// <summary>Whether a machine flies (the gliders: the Boss line and the geo locator's glider) rather than drives.</summary>
    private static bool Flies(Machine machine) => machine.Stats.Locomotion == Locomotion.Glider;

    /// <summary>
    /// What a machine does when its step runs into another (MachLogMachineMotionSequencer::initiateMove): it stops
    /// dead, then by turns tries again a little later (the player's machines, against a moving one), arrives (almost
    /// there), has the other make way, steps sideways, picks another place near its goal or waits two seconds.
    /// Returns the index of the point it heads for next.
    /// </summary>
    private int HeldUp(Machine machine, Motion motion, Machine blocker, List<Vector2> path, int index, Way way)
    {
        AnnounceStop(machine, motion);
        StopDead(motion);
        motion.MovedTick = Tick;
        if (way == Way.Aside)
            return path.Count;
        var resting = IsResting(blocker);
        // A story's unkillable hunter (the Thresher) on his round, held up for a while, shoulders a machine standing still in its way aside: a computer's Grunt
        // frozen on his round (or kept unseen by the offscreen grace) once stopped him for good, as it makes way for nobody.
        if (motion.HeldBy != blocker.Id)
            (motion.HeldBy, motion.HeldSince) = (blocker.Id, Time);
        if (Story is not null && way == Way.Order && machine.Order is PatrolOrder && resting && !blocker.DrivenByPlayer && StorySeekerOf(machine.Id) is { Unkillable: true }
            && Time - motion.HeldSince >= ShoveAfter && Shove(machine, blocker, path[index]))
        {
            motion.WaitUntil = Time + Dt;
            return index;
        }
        // One driven in first person is never asked to make way: the other stops and waits. In a battle a hero at the wheel
        // may stand for minutes (a player holding the pod's door), so one held up by it goes round it, or, when it stands on
        // the goal itself, takes a place near the goal as with any machine resting there. So in a story: the Locator stands
        // at the wheel the whole chapter, and its Grunts go round it (GameWorld.Companions).
        var roundTheWheel = blocker.DrivenByPlayer && (Battle is not null || Story is not null) && resting && way == Way.Order;
        if (roundTheWheel && RoundTheWheel(machine, path[index], blocker) is { } round)
        {
            path.InsertRange(index, round);
            return index;
        }
        if (blocker.DrivenByPlayer && !(roundTheWheel && index == path.Count - 1))
        {
            motion.WaitUntil = Time + PlayerRetry;
            return index;
        }
        // The player's machines try once more half a second later, then at four fifths of their speed.
        if (!resting && Races[machine.Race].Controller == Controller.Player && motion.Tries < 2)
        {
            if (motion.Tries == 0)
                motion.WaitUntil = Time + PlayerRetry;
            else
                motion.SpeedShare = SlowerShare;
            motion.Tries++;
            return index;
        }

        var toward = path[index];
        if (motion.SidestepGoal != path[^1])
            (motion.SidestepGoal, motion.Sidesteps) = (path[^1], 0);
        // Almost there: it has arrived, whoever is in the way.
        if (way == Way.Order && index == path.Count - 1 && Vector2.Distance(machine.Position, toward) < MathF.Max(0.01f, machine.Stats.Speed * Dt))
            return path.Count;
        if (way == Way.Order && index == path.Count - 1 && resting && !SameMove(blocker, machine))
        {
            if (blocker.Race == machine.Race && MakeWay(blocker, machine.Position, toward, machine.Radius))
            {
                motion.WaitUntil = Time + MakeWayWait;
                return index;
            }
            if (motion.Sidesteps < MostSidesteps && StepSideways(machine, path, index))
            {
                motion.Sidesteps++;
                return index;
            }
            // Somewhere else near its goal, or it stops where it is (findSpace).
            if (!FreeSpace(toward, toward - machine.Position, 0, machine.Radius, out var space, asker: machine))
                return path.Count;
            path[^1] = space;
            motion.OffWay = true;
            return index;
        }

        if (resting && MakeWay(blocker, machine.Position, toward, machine.Radius))
        {
            motion.WaitUntil = Time + MakeWayWait;
            return index;
        }
        if (!SameMove(blocker, machine) && way == Way.Order && motion.Sidesteps < MostSidesteps && StepSideways(machine, path, index))
        {
            motion.Sidesteps++;
            return index;
        }
        motion.WaitUntil = Time + BlockedRetry;
        return index;
    }

    /// <summary>
    /// Pushes <paramref name="blocker"/> a step out of the way of <paramref name="machine"/> going to <paramref name="toward"/>:
    /// across that way to the side it already leans to, else the other side, else ahead; only onto ground with room for it.
    /// False when no step is free.
    /// </summary>
    private bool Shove(Machine machine, Machine blocker, Vector2 toward)
    {
        var way = toward - machine.Position;
        if (way.LengthSquared() < 1e-6f)
            return false;
        way = Vector2.Normalize(way);
        var normal = new Vector2(way.Y, -way.X);
        var side = Vector2.Dot(blocker.Position - machine.Position, normal) >= 0 ? 1 : -1;
        var step = MathF.Max(ShoulderStep, machine.Stats.Speed * Dt);
        var mobility = MobilityOf(blocker);
        foreach (var push in new[] { normal * side, -normal * side, way })
        {
            var to = blocker.Position + push * step;
            if (Nav.OnPlanet(to) && Nav.IsFree(to, mobility))
            {
                blocker.Position = to;
                return true;
            }
        }
        return false;
    }

    /// <summary>How long a story's hunter waits before a machine standing in its way before he shoulders it aside, seconds.</summary>
    private const float ShoveAfter = 3;

    /// <summary>The least a shove moves a machine a tick, metres.</summary>
    private const float ShoulderStep = 0.2f;

    // The share of its speed a player's machine tries when a moving machine is in the way (speedProportion).
    /// <summary>
    /// Whether the blocker drives on under the same command (the same CommandId): one of the same group that will
    /// clear the way. One that has got where it was going, or waits itself, counts as any other.
    /// </summary>
    private bool SameMove(Machine blocker, Machine machine) =>
        blocker.CommandId == machine.CommandId && blocker.PathIndex < blocker.Path.Count && IsMoving(blocker);

    private const float SlowerShare = 0.8f;

    /// <summary>
    /// Asks a standing machine to make way for one going from <paramref name="from"/> to <paramref name="to"/>
    /// (MachLogMachineMotionSequencer::moveOutOfWay): it steps twice the larger clearance across the other's way, to
    /// its own side first, else across and ahead or behind, else straight ahead. False when it cannot.
    /// </summary>
    private bool MakeWay(Machine machine, Vector2 from, Vector2 to, float askerClearance)
    {
        if (!IsResting(machine) || machine.DrivenByPlayer || machine.Inside is not null || machine.Doorway is not null
            || _aside.ContainsKey(machine.Id) || Story is not null && StoryStill(machine))
            return false;
        var direction = to - from;
        if (direction.LengthSquared() < 1e-12f)
            direction = machine.Position - from;
        if (direction.LengthSquared() < 1e-12f)
            return false;
        direction = Vector2.Normalize(direction);
        var normal = new Vector2(direction.Y, -direction.X);
        var side = Vector2.Dot(machine.Position - from, normal) >= 0 ? 1 : -1;
        var distance = 2 * MathF.Max(machine.Radius, askerClearance);
        var along = direction * distance;
        var across = normal * (distance * side);
        var position = machine.Position;
        foreach (var point in (ReadOnlySpan<Vector2>)[position + across, position - across, position + across + along,
                     position - across + along, position + across - along, position - across - along, position + along])
        {
            if (CanMoveTo(machine, position, point))
            {
                _aside[machine.Id] = [point];
                return true;
            }
        }
        return false;
    }

    /// <summary>
    /// Steps sideways off the way to let the other by (tryMoveSideways, findAvoidancePoint): twice its clearance
    /// ahead and to the right, ahead and to the left, right, left, the way a little shaken at random.
    /// </summary>
    private bool StepSideways(Machine machine, List<Vector2> path, int index)
    {
        var position = machine.Position;
        var direction = path[index] - position;
        do
        {
            direction += new Vector2((float)(Random.NextDouble() * 2 - 1), (float)(Random.NextDouble() * 2 - 1));
        } while (direction == Vector2.Zero);
        var along = Vector2.Normalize(direction) * (machine.Radius * 2);
        var normal = new Vector2(along.Y, -along.X);
        foreach (var point in (ReadOnlySpan<Vector2>)[position + along + normal, position + along - normal, position + normal, position - normal])
        {
            if (CanMoveTo(machine, position, point))
            {
                path.Insert(index, point);
                MotionOf(machine).OffWay = true;
                return true;
            }
        }
        return false;
    }

    /// <summary>
    /// A way round a machine resting in the way (MachLogMachineMotionSequencer::trySwerveMove): across from where it
    /// would touch, one and a half times both clearances to the right, else the left, if the machine can get there
    /// and on from there; up to three swerves deep.
    /// </summary>
    private Vector2? Swerve(Machine machine, Vector2 from, Vector2 to, Machine resting, int depth)
    {
        if (depth >= 3)
            return null;
        var water = MobilityOf(machine);
        var travel = to - from;
        if (travel.LengthSquared() < 1e-6f)
            return null;
        var direction = Vector2.Normalize(travel);
        // The original kept 5 m from anything that was not one of its own race's machines.
        var obstructing = resting.Race == machine.Race ? resting.Radius : 5;
        var normal = new Vector2(direction.Y, -direction.X) * (1.5f * (obstructing + machine.Radius));
        var hit = ContactPoint(from, direction, resting.Position, machine.Radius + resting.Radius);
        foreach (var point in (ReadOnlySpan<Vector2>)[hit + normal, hit - normal])
        {
            if (!Nav.OnPlanet(point) || !Nav.IsFree(point, water) || !Nav.LineOfSight(from, point, water) || !Nav.LineOfSight(point, to, water))
                continue;
            if (RestingBlocker(machine, point, to) is not null)
                continue;
            if (RestingBlocker(machine, from, point) is { } next)
            {
                if (Swerve(machine, from, point, next, depth + 1) is null)
                    continue;
            }
            return point;
        }
        return null;
    }

    /// <summary>
    /// Short of a machine resting in the way, when it is further off than three clearances: a point two clearances
    /// before it (MachLogMachineMotionSequencer::tryNearerPoint).
    /// </summary>
    private static Vector2? NearerPoint(Machine machine, Vector2 from, Vector2 to, Machine resting)
    {
        var travel = to - from;
        if (travel.LengthSquared() < 1e-6f)
            return null;
        var direction = Vector2.Normalize(travel);
        var hit = ContactPoint(from, direction, resting.Position, machine.Radius + resting.Radius);
        var clearance = machine.Radius;
        return Vector2.Distance(from, hit) > 3 * clearance ? hit - direction * (2 * clearance) : null;
    }

    /// <summary>Where a machine going from <paramref name="from"/> along <paramref name="direction"/> first touches a circle.</summary>
    private static Vector2 ContactPoint(Vector2 from, Vector2 direction, Vector2 centre, float radius)
    {
        var along = Vector2.Dot(centre - from, direction);
        var square = radius * radius - (Vector2.DistanceSquared(centre, from) - along * along);
        return from + direction * MathF.Max(0, along - MathF.Sqrt(MathF.Max(0, square)));
    }

    /// <summary>Whether a machine can drive straight to a point: open ground in sight, and nobody in the way.</summary>
    private bool CanMoveTo(Machine machine, Vector2 from, Vector2 to)
    {
        var water = MobilityOf(machine);
        return Nav.OnPlanet(to) && Nav.IsFree(to, water) && Nav.LineOfSight(from, to, water) && Blocker(machine, from, to) is null
            && !LeafInWay(machine, from, to) && !RailInWay(machine, from, to);
    }

    /// <summary>A machine asked to make way steps aside before it goes on with its order; true while it does.</summary>
    private bool StepAside(Machine machine)
    {
        if (!_aside.TryGetValue(machine.Id, out var aside))
            return false;
        // Held by the story since it was asked (put to sleep, held for the pod): it stays.
        if (Story is not null && StoryStill(machine))
        {
            _aside.Remove(machine.Id);
            return false;
        }
        if (machine.DrivenByPlayer || Travel(machine, aside, 0, Way.Aside) >= aside.Count)
        {
            _aside.Remove(machine.Id);
            MotionOf(machine).OffWay = true;
        }
        return true;
    }

    // ---- groups ----------------------------------------------------------------------------------

    /// <summary>
    /// Moves the corners of a group member's way to its own place in the group (MachLogMachineMotionSequencer::
    /// calculateGroupMovePortalPoint). Its offset from the clump's centroid is kept as an angle and a distance from its
    /// first way (MachLogMachineMotionSequencerData::calculateOffset); at each corner the group's centre stands off the
    /// corner by the clump's radius if there is room, and the member's place is the offset turned with the mean of the
    /// way in and the way out. A place that is blocked, or out of sight of the points either side, leaves the corner
    /// as it was. The last point, the member's own place round the target, stays.
    /// </summary>
    private void KeepPlace(Machine machine, List<Vector2> path, Vector2 offset, float radius)
    {
        if (path.Count < 2)
            return;
        var water = MobilityOf(machine);
        var first = path[0] - machine.Position;
        if (first.LengthSquared() < 1e-6f)
            return;
        var angle = offset.LengthSquared() < 1e-12f ? 0 : DetMath.Atan2(first.X * offset.Y - first.Y * offset.X, Vector2.Dot(first, offset));
        var distance = offset.Length();
        var previous = machine.Position;
        for (var k = 0; k < path.Count - 1; k++)
        {
            var corner = path[k];
            var next = path[k + 1];
            var inbound = Normal(corner - previous);
            var outbound = Normal(next - corner);
            // The group's centre stands off the corner, out from the turn, by the clump's radius if it fits there.
            var centre = corner;
            var outward = inbound - outbound;
            if (radius > 0 && outward.LengthSquared() > 1e-6f)
            {
                var standOff = corner + Vector2.Normalize(outward) * radius;
                if (SpaceFree(standOff, radius, water) && Nav.LineOfSight(previous, standOff, water) && Nav.LineOfSight(standOff, next, water))
                    centre = standOff;
            }
            var mean = Normal(Normal(centre - previous) + Normal(next - centre));
            var (sin, cos) = (DetMath.Sin(angle), DetMath.Cos(angle));
            var place = centre + new Vector2(mean.X * cos - mean.Y * sin, mean.X * sin + mean.Y * cos) * distance;
            if (SpaceFree(place, machine.Radius, water) && Nav.LineOfSight(previous, place, water) && Nav.LineOfSight(place, next, water))
                path[k] = place;
            previous = path[k];
        }

        static Vector2 Normal(Vector2 v) => v.LengthSquared() > 1e-12f ? Vector2.Normalize(v) : Vector2.Zero;
    }

    /// <summary>Whether a circle is open ground: its middle and eight points round its edge.</summary>
    private bool SpaceFree(Vector2 centre, float radius, Navigation.Mobility water)
    {
        if (!Nav.OnPlanet(centre) || !Nav.IsFree(centre, water))
            return false;
        for (var i = 0; i < 8; i++)
        {
            var edge = centre + new Vector2(DetMath.Cos(i * MathF.PI / 4), DetMath.Sin(i * MathF.PI / 4)) * radius;
            if (!Nav.OnPlanet(edge) || !Nav.IsFree(edge, water with { Size = 0 }))
                return false;
        }
        return true;
    }

    // ---- first person ----------------------------------------------------------------------------

    // Steeper than this (the sine of the slope ahead), a driven machine goes a fifth slower uphill and a fifth faster
    // downhill (MachPhys1stPersonMachineDriver::nextPosition).
    private const float SteepSlope = 0.1f;

    /// <summary>
    /// How fast a driven hull turns, degrees a second: at its ROTATION_SPEED, capped at the first-person rate (the slow
    /// one with Ctrl). A Wired hero's build has its say in that cap. A sighted Wired hero without an upper body
    /// (<paramref name="hasYaw"/>, not slow) aims with its hull and turns it at its gun's rate,
    /// <see cref="HeroBuild.HullAimRate"/>. Pure: the client asks it to foresee the turns.
    /// </summary>
    public float DrivenTurnRate(Machine machine, bool slow, bool hasYaw = false)
    {
        var general = Data.Parm.General;
        var limit = slow ? general.FirstPersonMaxSlowTurnRate : general.FirstPersonMaxFastTurnRate;
        if (HeroStateOf(machine) is not { } state)
            return MathF.Min(machine.Stats.RotationSpeed, limit);
        var build = state.Build(Data);
        // A story's hero turns at a share of its rate (StoryDrive.Turn), walking or sprinting alike, so the client foresees it.
        return (hasYaw && !slow && !machine.CanTurnUpperBody ? build.HullAimRate : build.DrivenTurnRate(limit)) * StoryTurnPace(machine);
    }

    /// <summary>
    /// The turn of a driven hull in one tick, radians, for a <paramref name="turn"/> input of −1 to 1 at
    /// <paramref name="rate"/> degrees a second: the sum the driving does, so that the client foresees it to the bit.
    /// </summary>
    public static float HullTurnOf(float turn, float rate) => turn * (rate * MathF.PI / 180) * Dt;

    /// <summary>
    /// First-person driving as the original's driver did it (MachPhys1stPersonMachineDriver::nextPosition): it turns at
    /// its ROTATION_SPEED, capped at the first-person rate (the slow one with Ctrl; a sighted Wired hero that aims with its
    /// hull at its gun's rate, <see cref="DrivenTurnRate"/>); it speeds up and slows down at its
    /// ACCELERATION, coasts to a halt when let go, goes a quarter of its SPEED in reverse, and a fifth slower up a slope
    /// steeper than one in ten (a fifth faster down). Sideways, on legs, hover or glider, it does the same at full
    /// speed (the remake's addition; both at once go no faster than one). Running into another machine it stops dead.
    /// </summary>
    private void DriveAsTheOriginal(Machine machine, (float Forward, float Turn, float Strafe, bool Slow) input)
    {
        var motion = MotionOf(machine);
        // Its parts take the posture of how it is driven, when that changes (updateLocomotionAnimations).
        var state = input.Forward > 0 ? MoveKind.Forwards : input.Forward < 0 ? MoveKind.Backwards : MoveKind.Halted;
        if (MoveOf(machine.Id)?.Kind != state)
            _moves[machine.Id] = new MachineMove(state, Time);
        // A command's yaw counts for its own turn: commands are carried out before the machines move.
        machine.Facing += HullTurnOf(input.Turn, DrivenTurnRate(machine, input.Slow, HasYaw(machine.Id)));

        var ahead = new Vector2(DetMath.Cos(machine.Facing), DetMath.Sin(machine.Facing));
        var left = new Vector2(-ahead.Y, ahead.X);
        var share = MathF.Max(1, MathF.Sqrt(input.Forward * input.Forward + input.Strafe * input.Strafe));
        // A story's hero walks, or sprints (StoryDrive); every other machine goes at its pace of 1, as ever.
        // Off the sprint (or in an overheated drive's stutter) it slows to its lower pace at its whole rate, not at once.
        var pace = StoryPace(machine);
        var ease = pace < 1;
        var rate = StoryRate(machine);
        var forward = DrivenRamp(ref motion.Speed, input.Forward / share, Slope(machine, ahead), machine.Stats, reverse: ReverseShare(machine), pace, ease, rate);
        var sideways = DrivenRamp(ref motion.Side, input.Strafe / share, Slope(machine, left), machine.Stats, reverse: 1, pace, ease, rate);
        if (input.Turn != 0 || motion.Speed != 0 || motion.Side != 0)
            motion.MovedTick = Tick;

        var step = ahead * forward + left * sideways;
        if (step == Vector2.Zero)
            return;
        if (Blocker(machine, machine.Position, machine.Position + step, bodies: BodiesBlock(machine)) is { } blocker)
        {
            // In a battle a team-mate the computer drives, standing in the way of a player at the wheel (a guard at its
            // post on the way out of the pod), makes way as a resting machine of its own side does for one on an order.
            if (Battle is not null && blocker.Race != machine.Race && !AreEnemies(machine.Race, blocker.Race))
                MakeWay(blocker, machine.Position, machine.Position + Vector2.Normalize(step) * (4 * (machine.Radius + blocker.Radius)), machine.Radius);
            // In a story a Grunt the computer drives makes way for the Locator likewise (one that followed it into a bay
            // stands between it and the door), half a metre further than touching, or it stands on the Locator's way's edge.
            else if (Story is not null && MakesWayInStory(blocker))
                MakeWay(blocker, machine.Position, machine.Position + Vector2.Normalize(step) * (4 * (machine.Radius + blocker.Radius)), machine.Radius + 0.5f);
            StopDead(motion);
        }
        else if (!SlideOn(machine, step))
            StopDead(motion);
    }

    /// <summary>
    /// One tick of a driven machine's speed along one direction (PhysRampAcceleration::distanceAtTime): towards the
    /// speed the input asks for at its ACCELERATION; returns the way covered. A story's hero goes at a <paramref name="pace"/>
    /// of its top speed and acceleration (StoryDrive), and with <paramref name="ease"/> coming off its sprint (or in an
    /// overheated drive's stutter) it slows down at its whole rate rather than at once; its <paramref name="rate"/> stands
    /// for its ACCELERATION. Without them
    /// everything is as it ever was.
    /// </summary>
    private static float DrivenRamp(ref float speed, float input, float slope, MachineLevel stats, float reverse, float pace = 1, bool ease = false,
        float? rate = null)
    {
        var gradient = slope > SteepSlope ? (input > 0 ? 0.8f : 1.2f) : slope < -SteepSlope ? (input > 0 ? 1.2f : 0.8f) : 1;
        var acceleration = (rate ?? stats.Acceleration) * pace;
        var top = stats.Speed * pace * gradient * MathF.Abs(input);
        if (input < 0)
        {
            acceleration = -acceleration;
            top *= -reverse;
        }
        else if (ease && input > 0 && speed > top)
        {
            // Off the sprint: down to the slower pace at its whole rate.
            acceleration = -(rate ?? stats.Acceleration);
        }
        else if (input == 0)
        {
            // Let go, it comes to rest.
            if (speed > 0)
                acceleration = -acceleration;
            top = 0;
        }
        if (acceleration == 0)
        {
            speed = top;
            return top * Dt;
        }
        var reaching = (top - speed) / acceleration;
        float distance, end;
        if (reaching > Dt)
        {
            distance = (speed + acceleration * Dt / 2) * Dt;
            end = speed + acceleration * Dt;
        }
        else
        {
            end = top;
            distance = Dt * top - reaching * (top - speed) / 2;
        }
        speed = MathF.Abs(end) < 1e-6f ? 0 : end;
        return distance;
    }

    /// <summary>
    /// The sine of the ground's slope along a direction under a machine, uphill positive; 0 without the ground, and on a ship
    /// deck, whose floor is flat and whose "ground" is only its walls.
    /// </summary>
    private float Slope(Machine machine, Vector2 direction)
    {
        if (Terrain is not { } ground || Nav.Fine)
            return 0;
        var reach = machine.Radius;
        var rise = ground.At(machine.Position + direction * reach) - ground.At(machine.Position - direction * reach);
        return rise / MathF.Sqrt(rise * rise + 4 * reach * reach);
    }

    /// <summary>
    /// Whether a machine walks as a crab (the user's wish after the first play test): a story's Thresher (Wired's AGGRESSOR 4
    /// ASSASSIN), whose four legs stand alike all round, sets off in any way with the front of its four nearest it, so it
    /// turns an eighth of a turn at most; its head turns the rest, so its eyes and beam still look the way it walks.
    /// </summary>
    private bool Crabs(Machine machine) =>
        Story is not null && machine.IsType("AGGRESSOR", "ASSASSIN") && machine.Stats.HardwareLevel == 4 || StepsAnyWay(machine);

    /// <summary>
    /// Whether a machine's legs carry it any way alike without its hull turning first: the arena's Reapers, whichever drives
    /// them (user 2026-12-28: "sich der Unterkörper nicht erst drehen müssen").
    /// </summary>
    public bool StepsAnyWay(Machine machine) => Growing && machine.IsType("AGGRESSOR", "ASSASSIN") && HeroStateOf(machine) is not null;

    /// <summary>How fast a driven machine goes backwards, as a share of its speed.</summary>
    public float ReverseShare(Machine machine) => StepsAnyWay(machine) ? 0.75f : 0.25f;

    /// <summary>The quarter turns a crab walker's hull stands off a heading, the nearest to how it faces now (−π to π).</summary>
    private static float CrabFor(float facing, float heading) =>
        MathF.Round(AngleBetween(heading, facing) / (MathF.PI / 2)) * (MathF.PI / 2);

    /// <summary>How far a crab walker's hull stands off the way it walks or looks, radians (0 for every other machine).</summary>
    public float CrabOf(int machine) => _motion.TryGetValue(machine, out var motion) ? motion.Crab : 0;

    /// <summary>The signed turn from one heading to another, the short way round.</summary>
    private static float AngleBetween(float from, float to)
    {
        var by = (to - from) % MathF.Tau;
        if (by > MathF.PI)
            by -= MathF.Tau;
        else if (by <= -MathF.PI)
            by += MathF.Tau;
        return by;
    }
}
