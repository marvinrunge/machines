using System.Numerics;

namespace Machines.Sim.World;

/// <summary>
/// Many machines of one side in one place (<see cref="MatchOptions.Crowds"/>), which the original's motion let stand and wait
/// for each other for minutes: one sent to a place already taken stands beside it at once, and one its own side has held up
/// for a moment goes through its machines until it is clear of them. Not in the remake's own modes, which keep to the bodies.
/// </summary>
public sealed partial class GameWorld
{
    // How long one of its own side holds a machine up before it goes through, and how long one on the very same move, or stepping
    // aside from its goal, which mostly clears the way by itself: a group on the march keeps apart.
    private const float PassAfter = 0.8f, PassMateAfter = 4.5f;

    // After this long a machine held up in the same place is held up anew.
    private const float JamForgotten = 6;

    // So many of its side at rest round a goal are a crowd; a single one makes way instead, as in the original.
    private const int CrowdCount = 3;

    // How deep round a goal that is taken it looks for room, metres.
    private const float CrowdDepth = 80;

    // How long a machine stands in another before it steps clear, ticks.
    private const int ClearAfter = TicksPerSecond / 4;

    private bool Crowds => Options.Crowds && Options.OriginalMotion && Wired is null && Battle is null && Story is null;

    /// <summary>Whether a machine goes through another: its own side's, but none driven in first person.</summary>
    private bool PassesThrough(Machine machine, Machine other) =>
        Crowds && other.Race == machine.Race && !other.DrivenByPlayer && !machine.DrivenByPlayer
        && _motion.TryGetValue(machine.Id, out var motion) && motion.Passing
        && (motion.PassesMates || IsResting(other) || !SameMove(other, machine));

    /// <summary>A machine that has got clear of its own side's stops for them again.</summary>
    private void EndPassing(Machine machine, Motion motion)
    {
        if (Vector2.Distance(machine.Position, motion.PassFrom) > machine.Radius && Overlapped(machine, resting: false) is null)
            motion.Passing = false;
    }

    /// <summary>One of its own side's machines a machine stands in, nearest first; with <paramref name="resting"/> only one at rest.</summary>
    private Machine? Overlapped(Machine machine, bool resting)
    {
        Machine? nearest = null;
        var best = float.MaxValue;
        foreach (var actor in FiledNear(machine.Position, machine.Radius + _machineReach))
        {
            if (actor is not Machine other || other == machine || other.IsDead || other.Inside is not null || other.Race != machine.Race
                || Flies(other) != Flies(machine) || resting && !IsResting(other))
                continue;
            var apart = Vector2.DistanceSquared(machine.Position, other.Position);
            var clearance = machine.Radius + other.Radius - 0.01f;
            if (apart < clearance * clearance && (apart < best || apart == best && other.Id < nearest!.Id))
                (best, nearest) = (apart, other);
        }
        return nearest;
    }

    /// <summary>
    /// What a machine does when its step runs into another: as the original (<see cref="HeldUp"/>), but held up by its own side
    /// it does not wait longer than <see cref="PassAfter"/> or <see cref="PassMateAfter"/>, and sent to a place where a
    /// crowd of them stands it takes the nearest free one.
    /// </summary>
    private int CrowdHeldUp(Machine machine, Motion motion, Machine blocker, List<Vector2> path, int index, Way way)
    {
        if (!Crowds || blocker.Race != machine.Race || blocker.DrivenByPlayer)
            return HeldUp(machine, motion, blocker, path, index, way);
        if (motion.JamSince < 0 || Vector2.Distance(machine.Position, motion.JamAt) > machine.Radius || Time - motion.JamSince > JamForgotten)
            (motion.JamAt, motion.JamSince) = (machine.Position, Time);
        if (way == Way.Order && machine.Order is MoveOrder or AttackMoveOrder && Vector2.Distance(machine.Position, path[^1]) < CrowdDepth && CrowdRound(machine, path[^1]) is { Taken: true, Count: >= CrowdCount }
            && FreeSpace(path[^1], machine.Position - path[^1], 0, machine.Radius, out var space, CrowdDepth, asker: machine))
        {
            AnnounceStop(machine, motion);
            StopDead(motion);
            motion.MovedTick = Tick;
            path[^1] = space;
            motion.OffWay = true;
            return index;
        }
        var mate = !IsResting(blocker) && SameMove(blocker, machine) 
            || _aside.ContainsKey(blocker.Id) && Vector2.Distance(machine.Position, path[^1]) < 4 * machine.Radius && CrowdRound(machine, path[^1]).Count < CrowdCount;
        var patience = mate ? PassMateAfter : PassAfter;
        if (Time - motion.JamSince >= patience)
        {
            AnnounceStop(machine, motion);
            StopDead(motion);
            motion.MovedTick = Tick;
            (motion.Passing, motion.PassesMates, motion.PassFrom, motion.JamSince) = (true, mate, machine.Position, -1);
            return index;
        }
        var next = HeldUp(machine, motion, blocker, path, index, way);
        motion.WaitUntil = MathF.Min(motion.WaitUntil, motion.JamSince + patience);
        return next;
    }

    /// <summary>How many of its own side's machines stand at rest round a place, and whether one stands where the machine would.</summary>
    private (bool Taken, int Count) CrowdRound(Machine machine, Vector2 place)
    {
        var (taken, count) = (false, 0);
        foreach (var actor in FiledNear(place, 4 * machine.Radius + _machineReach))
        {
            if (actor is not Machine other || other == machine || other.IsDead || other.Inside is not null || other.Race != machine.Race
                || Flies(other) != Flies(machine) || !IsResting(other))
                continue;
            var apart = Vector2.Distance(other.Position, place);
            taken |= apart < machine.Radius + other.Radius;
            if (apart < 4 * machine.Radius)
                count++;
        }
        return (taken, count);
    }

    /// <summary>
    /// A machine that came to a stop while it went through others (it is there, it fights, it was told to stop) steps out of
    /// the one it stands in, to the nearest free place, before it goes on with its order.
    /// </summary>
    private void StepClear(Machine machine)
    {
        if (!Crowds || machine.DrivenByPlayer || machine.Inside is not null || machine.Doorway is not null || !_motion.TryGetValue(machine.Id, out var motion)
            || !motion.Passing || Tick - motion.MovedTick < ClearAfter || _aside.ContainsKey(machine.Id))
            return;
        if (Overlapped(machine, resting: false) is not { } other)
            motion.Passing = false;
        else if ((IsResting(other) || Tick - MotionOf(other).MovedTick >= ClearAfter) && FreeSpace(machine.Position, machine.Position - other.Position, 0, machine.Radius, out var space, CrowdDepth, asker: machine))
            _aside[machine.Id] = [space];
    }
}
