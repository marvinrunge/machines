using System.Numerics;
using Machines.Import.Model;
using Machines.Sim.Story;

namespace Machines.Sim.World;

// Act 2's squad (StorySquad): the recruits the Locator hacked free of the hull's clamps, machines of the trio's race the
// computer drives. They follow the Locator in a line (each the one before it, the first the Locator), fighting what comes
// near on the way as any machine at a low DefCon does and going on after; told to wait they hold where each stood; told to
// attack they go for that machine and follow again once it has fallen. The Grunts' own keys give the orders
// (StoryOrderCommand, through OrderCompanions); Bob and Ike keep theirs as before. A recruit destroyed is gone for good: the
// story keeps it lost. Only in a story with a squad: nothing here runs in any other match.
public sealed partial class GameWorld
{
    /// <summary>How often the recruits look at their order, ticks (half a second).</summary>
    public const int SquadThinkTicks = 10;

    /// <summary>How far from the Locator a following recruit may fight on its own before it comes back to the line, metres.</summary>
    public const float SquadLeash = 45;

    /// <summary>How near the place it was told to hold a recruit stands its ground, metres.</summary>
    private const float HoldSlack = 3;

    /// <summary>
    /// A following recruit sprints once it is this far beyond its place behind the one before it, and until it is this near
    /// it again, metres (user 2026-12-06: "die Grunts als Begleiter sollen nicht zurückfallen, sondern auch sprinten können").
    /// It sprints as the computer's Grunts do behind a sprinting Locator (<see cref="StoryDrive.KeepUpMargin"/>), and as
    /// theirs its drive does not heat.
    /// </summary>
    public const float SquadCatchUpFrom = 8, SquadCatchUpTo = 2;

    /// <summary>How long nobody must have hurt a recruit that mends itself (<see cref="Recruit.SelfMend"/>) before it does, seconds.</summary>
    public const float SquadMendAfter = 8;

    /// <summary>
    /// A recruit that mends itself gives way with less than this share of its hit points and armour left, and fights
    /// again with this share; meanwhile it stands this far behind the nearest of the trio's Grunts, away from the nearest enemy.
    /// </summary>
    public const float SquadFallBackBelow = 0.55f, SquadFightAgainFrom = 0.8f, SquadFallBackBehind = 12;

    /// <summary>The squad's recruits that stand, in id order.</summary>
    public IEnumerable<Machine> Recruits() =>
        Story is { } run ? run.Squad.Recruits.Keys.Select(Find<Machine>).OfType<Machine>().Where(m => !m.IsDead).ToList() : [];

    /// <summary>The recruit a machine is, or null.</summary>
    public Recruit? RecruitOf(int id) => Story?.Squad.Recruits.GetValueOrDefault(id);

    /// <summary>
    /// A recruit set down for the squad (freed from its clamp, or kept from before): a machine of the trio's race, at a low
    /// DefCon so that it fights what it meets, its lamp off by day, following the Locator.
    /// </summary>
    internal Machine AddRecruit(string kept, StoryUnit unit, Vector2 at, float degrees, bool exact)
    {
        var run = Story!;
        var machine = SpawnForStory(run.Options.Race, at, unit, exact);
        machine.Facing = degrees * MathF.PI / 180;
        machine.DefCon = DefCon.Low;
        SetStoryLamp(machine.Id, false);
        run.Squad.Recruits[machine.Id] = new Recruit(kept);
        ThinkSquad(run);
        return machine;
    }

    /// <summary>
    /// An order of the Locator's to all (<see cref="OrderCompanions"/>) for the recruits: follow; wait, which holds each where
    /// it stands; attack, at a machine of the ship's that stands and may be fired at. A distraction is the Grunts' alone. How
    /// many recruits took it.
    /// </summary>
    private int OrderSquad(StoryRun run, StoryOrderCommand command)
    {
        if (run.Squad.Recruits.Count == 0 || command.Order == CompanionOrder.Distract)
            return 0;
        if (command.Order == CompanionOrder.Attack
            && (FindTarget(command.Target) is not { IsDead: false } target || !AreEnemies(run.Options.Race, target.Race) || StoryInert(target)))
            return 0;
        var taken = 0;
        foreach (var (id, recruit) in run.Squad.Recruits)
        {
            if (Find<Machine>(id) is not { IsDead: false } machine)
                continue;
            recruit.Order = command.Order;
            recruit.Point = machine.Position;
            recruit.Target = command.Order == CompanionOrder.Attack ? command.Target : 0;
            taken++;
        }
        if (taken == 0)
            return 0;
        ThinkSquad(run);
        StoryEvents.Cue(this, $"squad {command.Order.ToString().ToLowerInvariant()}", HeroOf(run.Locator)?.Position ?? default);
        return taken;
    }

    /// <summary>A tick of the squad: every <see cref="SquadThinkTicks"/> the recruits look at their orders.</summary>
    private void UpdateSquad()
    {
        var run = Story!;
        if (run.Squad.Recruits.Count == 0 || Tick % SquadThinkTicks != 0)
            return;
        ThinkSquad(run);
    }

    /// <summary>
    /// The recruits at their orders, in id order: one fallen is lost for good; one attacking goes on at its target (and
    /// follows again once that has fallen); one holding goes back to its place and stands its ground there; one following
    /// keeps behind the one before it (the first behind the last of the trio's Grunts that follow the Locator, or behind
    /// the Locator itself), sprinting where it has fallen behind, but while it fights near the Locator it fights on.
    /// </summary>
    private void ThinkSquad(StoryRun run)
    {
        var locator = HeroOf(run.Locator);
        // The line begins behind the trio's Grunts that follow the Locator too and are with it (the one of them furthest
        // from it, as they queue by how near they are: StoryFollow): after the Locator itself the first recruit wanted the
        // very spot behind it that the nearer Grunt keeps to, and the two shoved each other off it by turns. A Grunt left
        // far behind is not waited for: the line begins before it.
        var ahead = locator;
        if (locator is not null)
        {
            ahead = run.Seats.Where(seat => seat != run.Locator && !CompanionDown(seat)).Select(HeroOf).OfType<Machine>()
                .Where(grunt => grunt.Inside is null && grunt.Order is FollowOrder { Target: var after } && after == locator.Id
                    && Vector2.Distance(grunt.Position, locator.Position) <= SquadLeash)
                .OrderByDescending(grunt => Vector2.DistanceSquared(grunt.Position, locator.Position)).ThenBy(grunt => grunt.Id).FirstOrDefault() ?? locator;
        }
        foreach (var (id, recruit) in run.Squad.Recruits.ToList())
        {
            if (Find<Machine>(id) is not { IsDead: false } machine)
            {
                LoseRecruit(run, id, recruit);
                continue;
            }
            // One that mends itself does while nobody has hurt it for a while (its armour grows back by itself as any
            // machine's does, its hit points otherwise never).
            var whole = machine.HitPoints + machine.Armour;
            if (whole < recruit.Whole)
                recruit.HurtAt = Time;
            else if (recruit.SelfMend > 0 && machine.HitPoints < machine.MaxHitPoints && Time - recruit.HurtAt >= SquadMendAfter)
                AddHitPoints(machine, machine.MaxHitPoints * recruit.SelfMend * SquadThinkTicks * Dt);
            recruit.Whole = machine.HitPoints + machine.Armour;
            // Badly hurt, one that mends itself gives way until it is whole enough again: it no longer goes at what it
            // sees (a high DefCon shoots only what it can from where it stands), see below.
            if (recruit.SelfMend > 0)
            {
                var left = recruit.Whole / (float)Math.Max(1, machine.MaxHitPoints + machine.Stats.Armour);
                recruit.FallingBack = left < (recruit.FallingBack ? SquadFightAgainFrom : SquadFallBackBelow);
                machine.DefCon = recruit.FallingBack ? DefCon.High : DefCon.Low;
            }
            // Only one that follows sprints: whatever else it does it goes at its own pace.
            var wasCatchingUp = recruit.CatchingUp;
            (recruit.CatchingUp, recruit.KeepUp) = (false, 1);
            if (recruit.Order == CompanionOrder.Attack)
            {
                if (FindTarget(recruit.Target) is { IsDead: false } target && !StoryInert(target))
                {
                    // Through the hull's wall it goes round by the break first.
                    if (Act2.WallBetween(this, machine, target))
                    {
                        if (machine.Order is not MoveOrder)
                            SendForStory(machine, new MoveOrder(Act2.Break), Act2.Break);
                    }
                    else if (machine.Order is not AttackOrder attack || attack.Target != recruit.Target)
                        SendForStory(machine, new AttackOrder(recruit.Target), target.Position);
                    continue;
                }
                (recruit.Order, recruit.Target) = (CompanionOrder.Follow, 0);
            }
            if (recruit.Order == CompanionOrder.Wait)
            {
                if (Vector2.Distance(machine.Position, recruit.Point) > HoldSlack)
                {
                    if (machine.Order is not MoveOrder move || Vector2.DistanceSquared(move.Target, recruit.Point) > 0.25f)
                        SendForStory(machine, new MoveOrder(recruit.Point), recruit.Point);
                }
                else if (machine.Order is not StandGroundOrder)
                    SendForStory(machine, new StandGroundOrder(), null);
                continue;
            }
            if (ahead is null)
            {
                if (machine.Order is not StandGroundOrder)
                    SendForStory(machine, new StandGroundOrder(), null);
                continue;
            }
            // Giving way: behind the nearest of the trio's Grunts from the nearest enemy (behind the Locator when neither
            // stands near: it should not draw what hurt it onto the Locator), at a sprint, and there it stands its ground.
            // With no enemy about it keeps its place in the line.
            if (recruit.FallingBack && locator is not null && NearestEnemy(machine, MaximumEngagementDistance) is { } threat)
            {
                var cover = run.Seats.Where(seat => seat != run.Locator && !CompanionDown(seat)).Select(HeroOf).OfType<Machine>()
                    .Where(grunt => grunt.Inside is null && Vector2.Distance(grunt.Position, machine.Position) <= SquadLeash)
                    .OrderBy(grunt => Vector2.DistanceSquared(grunt.Position, machine.Position)).ThenBy(grunt => grunt.Id).FirstOrDefault() ?? locator;
                var away = cover.Position - threat.Position;
                var spot = cover.Position + (away.LengthSquared() > 1 ? Vector2.Normalize(away) : Vector2.UnitX) * SquadFallBackBehind;
                if (Vector2.Distance(machine.Position, spot) > HoldSlack)
                {
                    if (machine.Order is not MoveOrder back || Vector2.DistanceSquared(back.Target, spot) > 16)
                        SendForStory(machine, new MoveOrder(spot), spot);
                    if (machine.Stats.Speed > 0)
                        recruit.KeepUp = MathF.Max(1, locator.Stats.Speed * StoryDrive.KeepUpMargin / machine.Stats.Speed);
                }
                else if (machine.Order is not StandGroundOrder)
                    SendForStory(machine, new StandGroundOrder(), null);
                continue;
            }
            // It fights on its own near the Locator, but not one it cannot reach through the hull's wall.
            var fighting = machine.Order is AttackOrder own && locator is not null && Vector2.Distance(machine.Position, locator.Position) <= SquadLeash
                && !(FindTarget(own.Target) is { } foe && Act2.WallBetween(this, machine, foe));
            if (!fighting && (machine.Order is not FollowOrder follow || follow.Target != ahead.Id))
                SendForStory(machine, new FollowOrder(ahead.Id), ahead.Position);
            if (!fighting && locator is not null && machine.Stats.Speed > 0)
            {
                var beyond = Vector2.Distance(machine.Position, ahead.Position) - 2 * (machine.Stats.HighClearance + ahead.Stats.HighClearance);
                recruit.CatchingUp = beyond > SquadCatchUpFrom || wasCatchingUp && beyond > SquadCatchUpTo;
                if (recruit.CatchingUp)
                    recruit.KeepUp = MathF.Max(1, locator.Stats.Speed * StoryDrive.KeepUpMargin / machine.Stats.Speed);
            }
            ahead = machine;
        }
    }

    /// <summary>A recruit fallen: off the squad, and the story keeps it lost (<c>lost:&lt;clamp&gt;</c>) instead of kept; the view hears both.</summary>
    private void LoseRecruit(StoryRun run, int id, Recruit recruit)
    {
        run.Squad.Recruits.Remove(id);
        var at = Find<Machine>(id)?.Position ?? Act2.ClampOf(recruit.Clamp)?.At ?? default;
        run.Salvage.Remove(recruit.Kept);
        var lost = StorySquad.LostKind + recruit.Clamp;
        run.Salvage.Add(lost);
        StoryEvents.Cue(this, $"lost {recruit.Kept}", at, id);
        StoryEvents.Cue(this, $"kept {lost}", at);
    }
}
