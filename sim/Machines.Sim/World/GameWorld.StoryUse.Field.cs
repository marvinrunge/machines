using System.Numerics;
using Machines.Sim.Story;

namespace Machines.Sim.World;

// The Use targets of open ground (act 1): the director's spots (StoryField), "spot:<name>". Only the Locator does them,
// holding Use within reach and standing still for the spot's seconds; a spot that needs a Grunt waits for one standing by,
// one that costs BMU for the trio's stock to hold them (paid when it is done), and one that uses up a kept find (a core) for
// one to be at hand.
public sealed partial class GameWorld
{
    /// <summary>Adds the spots the Locator could use from where it stands.</summary>
    private void StoryUseTargetsField(StoryRun run, int seat, Machine hero, List<StoryUseOption> near)
    {
        if (seat != 0)
            return;
        foreach (var (name, spot) in run.Field.Spots)
        {
            var d = Vector2.Distance(spot.At, hero.Position);
            if (d <= StoryField.Reach + hero.Radius)
                near.Add(new(StoryField.Target + name, StoryUseKind.Device, d, spot.At));
        }
    }

    /// <summary>Uses a spot; <see cref="NotMine"/> for a target that is none, null when the hold begins, else why not.</summary>
    private string? StoryUseField(StoryRun run, PlayerId player, int seat, Machine hero, string target)
    {
        if (!target.StartsWith(StoryField.Target, StringComparison.Ordinal))
            return NotMine;
        if (seat != 0)
            return "only the Locator does that";
        if (WhyNotField(run, hero, target) is { } why)
            return why;
        if (!run.Crew.Holding.TryGetValue(player.Value, out var before) || before != target)
            run.Field.Held[player.Value] = 0;
        run.Crew.Holding[player.Value] = target;
        HoldStill(hero.Id);
        return null;
    }

    /// <summary>Why the Locator cannot hold Use on a spot from where it stands; null when it can.</summary>
    private string? WhyNotField(StoryRun run, Machine hero, string target)
    {
        if (!run.Field.Spots.TryGetValue(target[StoryField.Target.Length..], out var spot))
            return "nothing there";
        if (Vector2.Distance(spot.At, hero.Position) > StoryField.Reach + hero.Radius)
            return "too far away";
        if (spot.NeedsGrunt && !GruntBy(run, spot.At))
            return "a Grunt must lend a hand";
        if (spot.Bmu > run.Scrap)
            return "Not enough BMU";
        if (spot.Uses is { } kind && !StoryUses.Unused(run, kind).Any())
            return "nothing to use for it";
        return null;
    }

    /// <summary>Whether a Grunt of the trio stands by a place, up and awake.</summary>
    private bool GruntBy(StoryRun run, Vector2 at) =>
        run.Seats.Skip(1).Any(g => !CompanionDown(g) && !CompanionDormant(g) && HeroOf(g) is { } grunt
            && Vector2.Distance(grunt.Position, at) <= StoryField.GruntReach + grunt.Radius);

    /// <summary>
    /// A tick of a hold on a spot (UpdateHolds): null when the target is no spot; false when the hold ends (out of reach,
    /// the Grunt gone, done); true while it goes on. Done, the spot is gone, its flag set, the view told (cue
    /// <c>spot &lt;name&gt;</c>) and, if it was loud, the hunters lured to it.
    /// </summary>
    private bool? StoryHoldField(StoryRun run, PlayerId holder, Machine hero, string what)
    {
        if (!what.StartsWith(StoryField.Target, StringComparison.Ordinal))
            return null;
        if (WhyNotField(run, hero, what) is not null)
        {
            run.Field.Held.Remove(holder.Value);
            return false;
        }
        HoldStill(hero.Id);
        var name = what[StoryField.Target.Length..];
        var spot = run.Field.Spots[name];
        var ticks = run.Field.Held[holder.Value] = run.Field.Held.GetValueOrDefault(holder.Value) + 1;
        if (ticks < (int)MathF.Ceiling(spot.Seconds * TicksPerSecond))
            return true;
        run.Field.Spots.Remove(name);
        run.Field.Held.Remove(holder.Value);
        run.Scrap -= spot.Bmu;
        if (spot.Uses is { } uses && StoryUses.Unused(run, uses).FirstOrDefault() is { } find)
            StoryEvents.Cue(this, $"kept {StoryUses.Use(run, find)}", spot.At);
        run.Flags.Add(StoryMarks.Done(name));
        StoryEvents.Cue(this, $"spot {name}", spot.At);
        if (spot.Loud)
            StoryLure(spot.At, 1, StoryField.Target + name);
        return false;
    }

    /// <summary>How far a hold on a spot has come (0 to 1), for the HUD; null when the holder holds none.</summary>
    public float? StoryFieldProgress(PlayerId holder)
    {
        if (Story is not { } run || !run.Crew.Holding.TryGetValue(holder.Value, out var what)
            || !what.StartsWith(StoryField.Target, StringComparison.Ordinal)
            || !run.Field.Spots.TryGetValue(what[StoryField.Target.Length..], out var spot))
            return null;
        return Math.Clamp(run.Field.Held.GetValueOrDefault(holder.Value) / (spot.Seconds * TicksPerSecond), 0, 1);
    }
}
