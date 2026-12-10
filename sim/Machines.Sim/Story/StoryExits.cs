using System.Numerics;
using Machines.Import.Model;

namespace Machines.Sim.Story;

/// <summary>Where an exit of a deck leads: the chapter (its deck), and the way in there (<see cref="StoryOptions.Entry"/>; empty for its start).</summary>
public readonly record struct StoryExit(string Chapter, string Entry);

/// <summary>
/// The exits of a deck: its zones tagged <c>to=&lt;chapter&gt;</c>, with <c>at=&lt;entry&gt;</c> for the way in there (the
/// deck's markers <c>arrive_&lt;entry&gt;_l7</c>, <c>_ike</c>, <c>_bob</c>; without it the chapter's spawns). The Locator
/// stepping into one while the exits are open (<see cref="StoryMarks.ExitsOpen"/>) ends the chapter there
/// (<see cref="StoryEnding.Left"/>, GameWorld.LeaveByExit), and the game starts the next from <see cref="StoryRun.Exit"/>.
/// So the decks of an act hang together and can be walked from one to the next before any of them has a script.
/// </summary>
public static class StoryExits
{
    /// <summary>Where a zone leads, if it is an exit.</summary>
    public static StoryExit? Of(DeckZone zone) => zone.Tag("to") is { Length: > 0 } chapter ? new StoryExit(chapter, zone.Tag("at") ?? "") : null;

    /// <summary>The exit a point of the deck lies in (the first in the deck's order), or null.</summary>
    public static StoryExit? At(Deck deck, Vector2 point)
    {
        foreach (var zone in deck.Zones)
        {
            if (Of(zone) is { } exit && zone.Contains(point))
                return exit;
        }
        return null;
    }

    /// <summary>
    /// The options the story goes on with from <paramref name="options"/> through <paramref name="exit"/>: the same names, sides and difficulty, the next
    /// chapter from its start, come in by the exit's way.
    /// </summary>
    public static StoryOptions Next(StoryOptions options, StoryExit exit) =>
        options with { Chapter = exit.Chapter, Checkpoint = 0, Entry = exit.Entry };
}
