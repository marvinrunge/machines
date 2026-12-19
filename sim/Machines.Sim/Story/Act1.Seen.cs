using System.Numerics;
using Machines.Sim.World;
using static Machines.Sim.Story.Then;
using static Machines.Sim.Story.When;

namespace Machines.Sim.Story;

// What the trio has come upon (user 2026-12-19: the quest log must not give the act away; the player should grow curious
// of the graveyard, the mast and the workshop by himself). A side goal and each of its steps are named in the log only once
// the Locator came near what it is about, or holds something of it (StoryLog; the principle is written down in the skill
// .claude/skills/quest-log). What was come upon is noted as marks in StoryRun.Salvage without a cue, as act 1's foes beaten
// are (Act1.Beaten.cs): they go along down into the bunker and up again and are in the saved games, but are no finds.
public static partial class Act1
{
    /// <summary>The kind of the marks of places come upon: <c>seen:&lt;name&gt;</c>.</summary>
    public const string SeenKind = "seen:";

    /// <summary>The mark of a place come upon.</summary>
    public static string SeenMark(string name) => SeenKind + name;

    /// <summary>Whether the Locator has come upon a place (<see cref="Sights"/>).</summary>
    public static bool HasSeen(StoryRun run, string name) => run.Salvage.Contains(SeenMark(name));

    /// <summary>The places that are come upon: a name, where, and how near the Locator must come, metres.</summary>
    public static IReadOnlyList<(string Name, Vector2 At, float Near)> Sights => SightsOnce.Value;

    // Made when first asked for: the other parts' lists of places are set by then, whatever order the files are in.
    private static readonly Lazy<IReadOnlyList<(string Name, Vector2 At, float Near)>> SightsOnce = new(() =>
    [
        ("graveyard", GraveyardMiddle, 0),
        ("grave_computer", GraveComputer, 30),
        ("grave_locator", OldLocator, 30),
        .. GraveWrecks.Select(w => ("grave_core", w.At, 25f)),
        ("mast", Mast, 70),
        ("workshop", Workshop, WorkshopReach),
        ("drone", Drone, 20),
        .. SternFinds!.Select(f => (f.Name, f.At, 30f)),
    ]);

    /// <summary>The beat that notes what the Locator comes upon, from the morning on.</summary>
    private static StoryBeat[] SeenBeats =>
    [
        new("come_upon", Open, new Always(), [new Run("what the Locator comes upon", (world, run, _) => NoteSeen(world, run))],
            ["explore"], Repeat: true, Every: 1),
    ];

    private static void NoteSeen(GameWorld world, StoryRun run)
    {
        if (world.HeroOf(run.Locator) is not { IsDead: false } hero)
            return;
        foreach (var (name, at, near) in Sights)
        {
            var close = name == "graveyard" ? InGraveyard(hero.Position) : Vector2.Distance(hero.Position, at) <= near;
            if (close)
                run.Salvage.Add(SeenMark(name));
        }
    }
}
