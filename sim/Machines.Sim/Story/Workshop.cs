using System.Numerics;
using Machines.Sim.World;
using static Machines.Sim.Story.Then;
using static Machines.Sim.Story.When;

namespace Machines.Sim.Story;

/// <summary>
/// A workshop in an enclosed level (user 2026-12-18: "in dem Bunker und auch in der Grabkammer jeweils eine Werkstatt …, damit
/// man sich da ausrüsten kann"): the prologue armoury's repair station (the deck's marker <see cref="Spot"/>, tagged
/// <c>repair</c>, which the view dresses as that piece) is the machine that puts the parts on. Using it opens the hangar on
/// the Locator's screen, as the pod's console does in act 1; refits are allowed while the hero and the one being fitted stand
/// within <see cref="Reach"/> of it. A level without the marker has no workshop.
/// </summary>
public static class Workshop
{
    /// <summary>The marker and the spot to use.</summary>
    public const string Spot = "workshop";

    /// <summary>How long the station is used before the hangar opens, seconds.</summary>
    public const float Seconds = 1;

    /// <summary>How near the station the hero and whoever is fitted out must stand, metres.</summary>
    public const float Reach = 14;

    /// <summary>Where the level's workshop stands, if it has one.</summary>
    public static Vector2? Where(GameWorld world, StoryRun run) =>
        run.Options.Chapter is StoryOptions.Tomb or StoryOptions.Bunker && world.Deck?.Markers.FirstOrDefault(m => m.Name == Spot) is { } marker
            ? marker.Position : null;

    /// <summary>Whether a machine stands at the level's workshop.</summary>
    public static bool At(GameWorld world, StoryRun run, Vector2 at) =>
        Where(world, run) is { } station && Vector2.Distance(station, at) <= Reach;

    /// <summary>Why the workshop fits nobody out now, or null.</summary>
    internal static string? WhyNoRefit(GameWorld world, StoryRun run, Machine own, Machine hero) =>
        Where(world, run) is null ? "there is no hangar here"
        : !At(world, run, own.Position) || !At(world, run, hero.Position) ? "only at the workshop" : null;

    /// <summary>The station to use, where the level has one.</summary>
    public static void Offer(GameWorld world, StoryRun run)
    {
        if (Where(world, run) is { } station)
            run.Field.Spots[Spot] = new StorySpot(station, Seconds);
    }

    /// <summary>
    /// Each use of the station opens the hangar (the view's cue "hangar") and leaves the station there to use again. It
    /// repeats, so a start again inside never counts it as fired.
    /// </summary>
    public static StoryBeat Beat(IReadOnlyList<string>? after = null) => new("workshop_used", 0,
        new Flagged(StoryMarks.Done(Spot)), [
            new Flag(StoryMarks.Done(Spot), false),
            new Run("the workshop again", (world, run, _) => Offer(world, run)),
            new Cue("hangar"),
        ], after, Repeat: true);
}
