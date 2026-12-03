using System.Numerics;
using Machines.Import.Model;
using Machines.Sim.World;
using static Machines.Sim.Story.Then;
using static Machines.Sim.Story.When;

namespace Machines.Sim.Story;

// The way back to the pod on the crash planet (user 2026-12-01: "eine Schnelltaste für zurück zum Pod ... die Strecke ein
// bisschen sparen"): the Locator holds the key (StoryRecallCommand) and after RecallSeconds the pod's beacon fetches the trio
// and its squad back before its door. Only by day with the pod's power back, never from the pod itself, never with a foe
// within RecallFoes of the Locator, never while the stern's blueprint downloads or a beat forbids it (NoRecall: the tomb's
// ambush); a hit on the Locator breaks it off. Only to the pod, so the map keeps its distances one way.
public static partial class Act1
{
    /// <summary>How long the key is held before the pod fetches the trio, seconds; how near a foe forbids it, metres.</summary>
    public const float RecallSeconds = 4, RecallFoes = 60;

    /// <summary>A beat forbids the way back while it is set (the tomb's ambush at the canyon's mouth).</summary>
    public const string NoRecall = "no_recall";

    /// <summary>The tick the key was taken up at, plus one (0: not held), and the Locator's hit points and armour then.</summary>
    public const string RecallFrom = "recall_from", RecallHealth = "recall_health";

    /// <summary>Where the squad's recruits are set down, behind the trio before the pod's door.</summary>
    private static readonly IReadOnlyList<Vector2> RecallSquad =
        [new(590, 2462), new(626, 2462), new(572, 2470), new(644, 2470), new(608, 2455), new(560, 2480), new(656, 2480)];

    /// <summary>Why the way back to the pod is shut now, or null when it is open.</summary>
    public static string? WhyNoRecall(GameWorld world, StoryRun run)
    {
        if (!StoryOptions.OnCrashPlanet(run.Options.Chapter) || run.Over)
            return "only on the crash planet";
        if (!run.Flags.Contains(PodPower) || !run.Flags.Contains(StoryMarks.Daylight))
            return "the pod's beacon is dark";
        if (world.HeroOf(run.Locator) is not { IsDead: false } locator || run.Flags.Contains(StoryMarks.L7Down))
            return "the hero is down";
        if (Vector2.Distance(locator.Position, Pod) < 60)
            return "already at the pod";
        if (run.Flags.Contains(Downloading) || run.Flags.Contains(NoRecall))
            return "not now";
        if (world.Machines.Any(m => !m.IsDead && world.AreEnemies(run.Options.Race, m.Race) && !world.HeldByStory(m.Id)
                && Vector2.Distance(m.Position, locator.Position) <= RecallFoes))
            return "foes are near";
        return null;
    }

    /// <summary>The key taken up or let go (<see cref="StoryRecallCommand"/>): the Locator's alone.</summary>
    internal static string? Recall(GameWorld world, StoryRecallCommand command)
    {
        var run = world.Story!;
        if ((command.Issuer ?? run.Locator) != run.Locator)
            return "only the Locator calls the pod";
        if (!command.Held)
        {
            if (run.Director.Counters.Remove(RecallFrom))
                StoryEvents.Cue(world, "recall off", default);
            return null;
        }
        if (WhyNoRecall(world, run) is { } why)
            return why;
        if (run.Director.Counters.ContainsKey(RecallFrom))
            return null;
        var locator = world.HeroOf(run.Locator)!;
        run.Director.Counters[RecallFrom] = (int)world.Tick + 1;
        run.Director.Counters[RecallHealth] = (int)MathF.Ceiling(locator.HitPoints + locator.Armour);
        StoryEvents.Cue(world, "recall on", locator.Position);
        return null;
    }

    /// <summary>How far the key has been held, 0 to 1 (the HUD's ring), or null while it is not.</summary>
    public static float? RecallShare(GameWorld world, StoryRun run) =>
        run.Director.Counters.TryGetValue(RecallFrom, out var from)
            ? Math.Clamp((world.Tick + 1 - from) / (RecallSeconds * GameWorld.TicksPerSecond), 0, 1) : null;

    /// <summary>The way back watched while the key is held (acts 1 and 2, from the morning on).</summary>
    public static StoryBeat RecallBeat(int span) => new("recall", span, new Always(),
        [new Run("the way back to the pod", (world, run, _) => RecallStep(world, run))], Repeat: true, Every: 0.1f);

    private static void RecallStep(GameWorld world, StoryRun run)
    {
        if (!run.Director.Counters.TryGetValue(RecallFrom, out var from))
            return;
        var locator = world.HeroOf(run.Locator);
        var hit = locator is null || MathF.Ceiling(locator.HitPoints + locator.Armour) < run.Director.Counters.GetValueOrDefault(RecallHealth);
        if (hit || WhyNoRecall(world, run) is not null)
        {
            run.Director.Counters.Remove(RecallFrom);
            StoryEvents.Cue(world, "recall broken", locator?.Position ?? default);
            return;
        }
        if (world.Tick + 1 - from < RecallSeconds * GameWorld.TicksPerSecond)
            return;
        run.Director.Counters.Remove(RecallFrom);
        StoryEvents.Cue(world, "recall from", locator!.Position);
        for (var seat = 0; seat < run.Seats.Count && seat < MorningSpawns.Count; seat++)
        {
            if (world.HeroOf(run.Seats[seat]) is { } hero)
                world.SetHeroForStory(hero, MorningSpawns[seat].At, MorningSpawns[seat].Angle);
        }
        var place = 0;
        foreach (var recruit in world.Recruits().OrderBy(r => r.Id).ToList())
            world.SetHeroForStory(recruit, RecallSquad[place++ % RecallSquad.Count], MorningSpawns[0].Angle);
        StoryEvents.Cue(world, "recall done", MorningSpawns[0].At);
    }
}

/// <summary>
/// The Locator holds the key of the way back to the pod (acts 1 and 2 on the crash planet, <see cref="Act1.Recall"/>):
/// <paramref name="Held"/> false lets go of it, which breaks the call off.
/// </summary>
public sealed record StoryRecallCommand(Race Race, bool Held = true) : StoryCommand(Race)
{
    protected internal override string? ApplyTo(GameWorld world) => Act1.Recall(world, this);
}
