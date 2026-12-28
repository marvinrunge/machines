using System.Numerics;
using Machines.Sim.Combat;
using Machines.Sim.Survival;
using Machines.Sim.World;

namespace Machines.Sim.Ai;

/// <summary>
/// How a bot fights a boss of a growing arena: it drives out of the ground an attack is marked on, stays in the circle, where its
/// rounds count, and spreads about the boss: the Gorilla is held by one from the front and shot by the others from behind.
/// </summary>
public sealed partial class BattleBot
{
    /// <summary>How near the edge of a mark still is too near, and how far a hero keeps from a boss.</summary>
    private const float MarkMargin = 1.5f, BossKeeps = 27;

    /// <summary>
    /// Out of the ground a boss' attack is marked on, the shortest way that ends on none: true while it is at that. A blow that
    /// is about to land and lies too deep is dashed out of. An easy bot looks half as often, and so is caught now and then.
    /// </summary>
    private bool LeaveMarks(ArenaRun arena, WiredState state, Machine hero)
    {
        var marks = arena.Zones.Where(z => z.Team < 0 && z.From <= world.Time && z.Until > world.Time).ToList();
        if (marks.Count == 0 || !marks.Exists(z => GameWorld.Covers(z, hero.Position, MarkMargin)))
            return false;
        Vector2? best = null;
        for (var ring = 1; ring <= 7 && best is null; ring++)
        {
            var rank = float.MaxValue;
            for (var i = 0; i < 16; i++)
            {
                var way = new Vector2(DetMath.Cos(i * MathF.Tau / 16), DetMath.Sin(i * MathF.Tau / 16));
                var at = hero.Position + way * (ring * 4);
                if (marks.Exists(z => GameWorld.Covers(z, at, MarkMargin)) || !world.Nav.IsFree(at, crossesWater: false))
                    continue;
                // Of several as near, the one that needs the least turning and lies nearest to the lair.
                var turn = 1 - Vector2.Dot(way, new Vector2(DetMath.Cos(hero.Facing), DetMath.Sin(hero.Facing)));
                var score = turn * 3 + Vector2.Distance(at, arena.Map.Boss.Position) * 0.1f;
                if (score < rank)
                    (best, rank) = (at, score);
            }
        }
        if (best is not { } goal)
            return false;
        if (world.AnchorPhaseOf(hero) != AnchorPhase.Free && !Free(hero))
            return true;
        if (hero.Order is not MoveOrder move || marks.Exists(z => GameWorld.Covers(z, move.Target, MarkMargin * 0.5f)))
            Issue(new MoveCommand(side, [hero.Id], goal));
        var soon = marks.Where(z => GameWorld.Covers(z, hero.Position) && z.StrikeAt > world.Time).Select(z => z.StrikeAt - world.Time).DefaultIfEmpty(9).Min();
        if (Vector2.Distance(goal, hero.Position) > soon * hero.Stats.Speed * 0.7f && world.WhyNoDash(state) is null)
            Issue(new WiredDashCommand(side, Vector2.Normalize(goal - hero.Position)));
        return true;
    }

    /// <summary>Shoots a boss from its place in the circle: before it for the one it is after, behind it or beside it for the others.</summary>
    private void FightBoss(ArenaRun arena, Machine hero, Machine boss)
    {
        var lair = arena.Map.Boss;
        var from = hero.Position - boss.Position;
        from = from.LengthSquared() > 1 ? Vector2.Normalize(from) : Vector2.UnitX;
        var ahead = new Vector2(DetMath.Cos(boss.Facing), DetMath.Sin(boss.Facing));
        var held = Vector2.Dot(from, ahead);
        // The nearest of those before it holds it; whoever is not that one goes round to its back.
        var faces = arena.Heroes.Keys.Select(p => world.HeroOf(p)).OfType<Machine>().Where(m => m.Inside is null && Vector2.Distance(m.Position, lair.Position) <= lair.Leash)
            .OrderByDescending(m => Vector2.Dot(m.Position - boss.Position, ahead) > 0).ThenBy(m => Vector2.DistanceSquared(m.Position, boss.Position)).ThenBy(m => m.Id).FirstOrDefault();
        var range = hero.Weapons.Where(w => w.DealsDamage).Select(w => w.Spec.Range).DefaultIfEmpty(40).Min() * GameWorld.FiringRangeShare;
        var keeps = MathF.Min(BossKeeps, range - 3);
        var place = boss.Position + from * keeps;
        if (arena.Fight?.Kind.Id == ArenaBosses.Gorilla && faces != hero && held > -0.6f)
        {
            // Round it in steps, never through it, the side it already is on.
            var round = from.X * -ahead.Y + from.Y * ahead.X >= 0 ? 1 : -1;
            var angle = DetMath.Atan2(from.Y, from.X) + round * 1f;
            place = boss.Position + new Vector2(DetMath.Cos(angle), DetMath.Sin(angle)) * keeps;
        }
        if (Vector2.Distance(place, lair.Position) > lair.Leash - 6)
            place = lair.Position + Vector2.Normalize(place - lair.Position) * (lair.Leash - 6);
        place = world.Nav.NearestFreePoint(place, crossesWater: false) ?? place;
        var inside = Vector2.Distance(hero.Position, lair.Position) <= lair.Leash - 3;
        var distance = hero.DistanceTo(boss);
        if (Vector2.Distance(place, hero.Position) > 9 && (!inside || distance > range - 2 || distance < 16 || held > -0.6f && faces != hero && arena.Fight?.Kind.Id == ArenaBosses.Gorilla))
        {
            if (Free(hero) && (hero.Order is not MoveOrder move || Vector2.Distance(move.Target, place) > 7))
                Issue(new MoveCommand(side, [hero.Id], place));
            return;
        }
        if (inside && distance <= range && (hero.Order is not AttackOrder attack || attack.Target != boss.Id))
            Issue(new AttackCommand(side, [hero.Id], boss.Id));
    }
}
