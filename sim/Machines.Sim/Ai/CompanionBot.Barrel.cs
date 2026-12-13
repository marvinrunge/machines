using System.Numerics;
using Machines.Sim.Story;
using Machines.Sim.World;

namespace Machines.Sim.Ai;

// The armoury's barrels (play test 2026-12-12, P-14; StoryBarrels, GameWorld.StoryBarrels): a computer's Grunt the Locator
// ordered to carry one runs to the store, takes the barrel it was given, carries it at a carrier's pace to where the Locator
// pointed (or into Old Iron's way to the Locator), sets it down, backs off out of its blast and takes up its last order again.
public sealed partial class CompanionBot
{
    /// <summary>How far from a barrel it set down a Grunt backs off (m): the blast's reach and a little.</summary>
    private const float BackOff = StoryBarrels.Radius + 4;

    /// <summary>
    /// How long it backs off at most (s), and how far from Old Iron's middle, toward the Locator, a barrel with no place
    /// pointed at goes (m): out of his blade's reach, no further than a short charge, and where there is that much room
    /// <see cref="FromLocator"/> m short of the Locator, which should not stand in the blast it called for.
    /// </summary>
    private const float BackOffSeconds = 8, InHisWayNearest = 9, InHisWayFurthest = 14, FromLocator = 9;

    private void Barrel(StoryRun run, Companion companion, Machine grunt)
    {
        var boss = world.BarrelsLive(run) ? world.Find<Machine>(run.Waves.Boss) : null;
        switch (companion.Step)
        {
            case CompanionStep.ToPile:
            {
                // Old Iron is down: nothing to fetch a barrel for.
                if (boss is null)
                    break;
                var barrel = world.StoreBarrels().FirstOrDefault(b => b.Id == companion.Crate);
                if (world.Tick >= companion.StepUntil)
                    break;
                if (barrel is null)
                {
                    // Its barrel is gone (shot, or a person's Grunt took it): the next one, if there is one.
                    if (world.FreeBarrel(run, seat, grunt) is not { } other)
                        break;
                    companion.Crate = other.Id;
                    world.CompanionMove(grunt, Beside(other, grunt));
                    return;
                }
                if (Vector2.Distance(barrel.Position, grunt.Position) > barrel.Radius + grunt.Radius + There)
                {
                    world.CompanionMove(grunt, Beside(barrel, grunt));
                    return;
                }
                companion.Carrying = world.TakeCrate(barrel.Id);
                companion.Crate = null;
                companion.Step = CompanionStep.ToSlot;
                companion.StepUntil = world.Tick + GameWorld.BarrelTripSeconds * GameWorld.TicksPerSecond;
                StoryEvents.Cue(world, "barrel taken", grunt.Position);
                world.CompanionMove(grunt, Goal(run, companion, boss));
                return;
            }
            case CompanionStep.ToSlot:
            {
                // It went off in its arms, or Old Iron is down (the job's end sets it down).
                if (companion.Carrying is not { } carried || boss is null)
                    break;
                var goal = Goal(run, companion, boss);
                // In his way a few metres either side do as well, and the Locator may stand right there.
                var there = Vector2.Distance(grunt.Position, goal) <= (companion.Place == StoryBarrels.AtBoss ? 2 * There : There);
                // As near as its way goes counts as there; a way cut short (it stepped out of a charge) is taken up again.
                if (!there && world.Tick < companion.StepUntil && (!GameWorld.Arrived(grunt) || world.CompanionReaches(grunt, goal, There)))
                {
                    world.CompanionMove(grunt, goal);
                    return;
                }
                if (world.BarrelSpot(grunt, carried, goal) is not { } spot)
                {
                    if (world.Tick >= companion.StepUntil)
                        break;
                    world.CompanionMove(grunt, goal);
                    return;
                }
                world.SetCrate(carried, spot);
                companion.Carrying = null;
                StoryEvents.Cue(world, "barrel set", spot);
                companion.Step = CompanionStep.Fleeing;
                companion.StepUntil = world.Tick + (int)(BackOffSeconds * GameWorld.TicksPerSecond);
                companion.Back = Away(grunt, spot, boss) ?? companion.Back;
                world.CompanionMove(grunt, companion.Back);
                return;
            }
            case CompanionStep.Fleeing:
                if (Vector2.Distance(grunt.Position, companion.Back) > There && !GameWorld.Arrived(grunt) && world.Tick < companion.StepUntil)
                {
                    world.CompanionMove(grunt, companion.Back);
                    return;
                }
                break;
        }
        // Done, or given up: a barrel still in its arms is set down (GameWorld.EndJob), and it is back at its last order.
        world.AssignCompanion(seat, CompanionTask.None);
        world.CarryOut(run, companion, grunt);
    }

    /// <summary>
    /// Where the barrel's carrier is headed: the point the Locator gave, or (<see cref="StoryBarrels.AtBoss"/>) into Old
    /// Iron's way to the Locator, where his next charge at it runs into the barrel.
    /// </summary>
    private Vector2 Goal(StoryRun run, Companion companion, Machine boss)
    {
        if (companion.Place != StoryBarrels.AtBoss)
            return companion.Point;
        var way = (world.HeroOf(run.Locator)?.Position ?? boss.Position + Vector2.UnitY) - boss.Position;
        var length = way.Length();
        return length < 1e-3f ? boss.Position + Vector2.UnitY * InHisWayNearest
            : boss.Position + way / length * Math.Clamp(length - FromLocator, InHisWayNearest, InHisWayFurthest);
    }

    /// <summary>
    /// Where a Grunt backs off to from the barrel it set down: of the places <see cref="BackOff"/> m from the barrel it can
    /// drive to in a straight line, the one furthest from Old Iron (the first on a tie); null when it is hemmed in.
    /// </summary>
    private Vector2? Away(Machine grunt, Vector2 barrel, Machine boss)
    {
        var mobility = GameWorld.MobilityOf(grunt);
        Vector2? best = null;
        var furthest = -1f;
        for (var k = 0; k < 16; k++)
        {
            var angle = k * MathF.PI / 8;
            var p = barrel + BackOff * new Vector2(DetMath.Cos(angle), DetMath.Sin(angle));
            if (!world.Nav.OnPlanet(p) || !world.Nav.IsFree(p, mobility) || !world.Nav.LineOfSight(grunt.Position, p, mobility))
                continue;
            var off = Vector2.Distance(p, boss.Position);
            if (off > furthest)
                (best, furthest) = (p, off);
        }
        return best;
    }
}
