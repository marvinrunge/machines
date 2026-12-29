using System.Numerics;
using Machines.Sim.Survival;
using Machines.Sim.World;

namespace Machines.Sim.Ai;

/// <summary>
/// How a bot plays a line of a growing arena: it chooses between its upgrades as soon as it may, and uses each of its three
/// abilities where it does something: what hurts on whoever is near enough, what shields when it is under fire. The easy ones look
/// less often and spare their great ability for heroes in reach like everyone else.
/// </summary>
public sealed partial class BattleBot
{
    /// <summary>The seconds a bot stays locked down or free before it thinks again.</summary>
    private const float AnchorHolds = 5;

    private float _anchorAt = float.NegativeInfinity;

    private void UseSkills(BattleRun run, ArenaRun arena, WiredState state, Machine hero, int team, List<Machine> foes)
    {
        var mine = arena.Heroes[player];
        if (mine.ChoiceDue is var stage and > 0)
            Issue(new ArenaChoiceCommand(side, stage, (player.Value * 7 + stage * 3 + arena.Map.Lanes.Count) % 5 % 2));
        var hit = world.Time - state.LastHitAt < 1.2f;
        var health = hero.HitPoints / (float)hero.MaxHitPoints;
        var troops = arena.Troops.Where(t => t.Team != team && !t.Machine.IsDead).Select(t => t.Machine).ToList();
        var near = Nearest(foes, hero.Position, ArenaSight);
        var distance = near is null ? float.MaxValue : hero.DistanceTo(near);
        for (var slot = 2; slot >= 0; slot--)
        {
            if (world.WhyNoSkill(state, slot) is not null)
                continue;
            // One made ready waits for the next shot; another use would let it go.
            if (mine.Powers.Armed == slot)
                continue;
            if (mine.Skill(slot) is var skill && Aim(skill) is { } at)
            {
                Issue(new ArenaSkillCommand(side, slot, at));
                // One a look: each may carry it off or stop it.
                return;
            }
        }

        Vector2? Aim(ArenaSkill skill)
        {
            switch (skill.Id)
            {
                case "grenade":
                    return Crowd(skill, 3);
                case "ion":
                    return Crowd(skill, 5);
                case "carpet":
                    return Crowd(skill, 5);
                case "takeover":
                    var circle = troops.Where(t => Vector2.Distance(t.Position, hero.Position) <= skill.Reach)
                        .Select(t => (t.Position, Count: troops.Count(o => Vector2.Distance(o.Position, t.Position) <= skill.Width))).OrderByDescending(c => c.Count).FirstOrDefault();
                    return circle.Count >= 3 ? circle.Position : null;
                case "plate":
                case "mantle":
                    return hit && (distance < 60 || health < 0.6f) ? hero.Position : null;
                case "charge":
                    return near is not null && distance < 22 && health > 0.35f && !IntoTower(near) ? near.Position : null;
                case "step":
                    if (_homeward && hit && hero.PathIndex < hero.Path.Count)
                        return hero.Path[hero.PathIndex];
                    if (near is null || distance > 50 || !hit)
                        return null;
                    var way = near.Position - hero.Position;
                    var aside = new Vector2(-way.Y, way.X) * ((world.Tick / 40 + player.Value) % 2 == 0 ? 1 : -1);
                    return hero.Position + aside;
                case "blade":
                    var reach = mine.Has("blade2") ? ArenaPower.BladeLonger : skill.Reach;
                    return near is not null && distance < reach - 1 ? near.Position
                        : troops.Count(t => hero.DistanceTo(t) < reach - 1) >= 2 ? Nearest(troops, hero.Position, reach + 10)?.Position : null;
                case "leap":
                    return near is not null && distance is > 6 and < 38 && near.HitPoints < near.MaxHitPoints * 0.5f && health > 0.4f && !IntoTower(near) ? near.Position : null;
                case "burn":
                    return near is not null && distance < 9 ? near.Position
                        : troops.Count(t => hero.DistanceTo(t) < 9) >= 3 ? Nearest(troops, hero.Position, 30)?.Position : null;
                case "overload":
                    return near is not null && distance < 55 && health > 0.3f ? hero.Position : null;
                case "beam":
                    return near is not null && distance < 32 && health > 0.3f ? near.Position : null;
                case "recoil":
                    return near is not null && distance < 10 ? near.Position : null;
                case "anchor":
                    return Anchors(skill) ? hero.Position : null;
                case "jam":
                    return near is not null && distance < 40 ? near.Position : null;
                case "workshop":
                    return !world.AtHome(state, hero) && run.Members[team].Any(m => world.HeroOf(m) is { Inside: null } mate
                        && hero.DistanceTo(mate) < skill.Width - 1 && mate.HitPoints < mate.MaxHitPoints * 0.72f) ? hero.Position : null;
                case "turret":
                    var mark = near ?? Nearest(troops, hero.Position, 60);
                    return mark is null || _homeward || hero.DistanceTo(mark) > 60 ? null : hero.Position + Vector2.Normalize(mark.Position - hero.Position + new Vector2(0.01f, 0)) * 9;
                case "wall":
                    return hit && near is not null && distance < 60 ? near.Position : null;
                case "alarm":
                    return (near is not null && distance < 60 || troops.Count(t => hero.DistanceTo(t) < 55) >= 3)
                        && (arena.Turrets.Exists(t => t.Team == team && Vector2.Distance(t.Building.Position, hero.Position) < skill.Width)
                            || arena.Buildings.Exists(b => b.Team == team && !b.Down && b.Building.Weapons.Count > 0 && Vector2.Distance(b.Building.Position, hero.Position) < skill.Width)
                            || arena.Troops.Count(t => t.Team == team && !t.Machine.IsDead && hero.DistanceTo(t.Machine) < skill.Width) >= 4) ? hero.Position : null;
                case "mines":
                    var foe = near ?? Nearest(troops, hero.Position, 50);
                    return foe is not null && world.LandMines.All(m => m.Owner != player || Vector2.Distance(m.Position, hero.Position) > 5) ? foe.Position : null;
                case "smoke":
                    return hit && health < 0.55f ? hero.Position : null;
                default:
                    return null;
            }
        }

        // Whether a leap or an assault would end under a tower with nobody else for it to shoot at.
        bool IntoTower(Machine foe) => InTowerReach(arena, team, foe.Position) is { } tower && !Covered(arena, team, tower);

        // The place among the enemies in reach where most would be hit, if it is worth it: a hero counts for three troops.
        Vector2? Crowd(ArenaSkill skill, int least)
        {
            Vector2? best = null;
            var most = least - 1;
            foreach (var at in foes.Concat(troops).Where(m => Vector2.Distance(m.Position, hero.Position) <= skill.Reach).Select(m => m.Position))
            {
                var count = 3 * foes.Count(f => Vector2.Distance(f.Position, at) - f.Radius <= skill.Width) + troops.Count(t => Vector2.Distance(t.Position, at) - t.Radius <= skill.Width);
                if (count > most)
                    (best, most) = (at, count);
            }
            return best;
        }

        // Down while it shoots from where nobody can get at it, free again as soon as one comes near or nothing is in reach.
        bool Anchors(ArenaSkill _)
        {
            var phase = world.AnchorPhaseOf(hero);
            if (world.Time - _anchorAt < AnchorHolds && (phase == AnchorPhase.Free || distance > 45))
                return false;
            var range = hero.Weapons.Where(w => w.DealsDamage).Select(w => w.Spec.Range).DefaultIfEmpty(0).Min() * GameWorld.FiringRangeShare;
            var busy = !_homeward && distance > 55 && hero.Order is AttackOrder attack && world.FindTarget(attack.Target) is { } target && hero.DistanceTo(target) <= range - 2;
            var wants = phase == AnchorPhase.Free ? busy : phase == AnchorPhase.Anchored && !busy;
            if (wants)
                _anchorAt = world.Time;
            return wants;
        }
    }
}
