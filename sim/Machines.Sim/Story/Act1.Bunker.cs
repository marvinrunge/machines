using System.Numerics;
using Machines.Sim.World;
using static Machines.Sim.Story.Then;
using static Machines.Sim.Story.When;

namespace Machines.Sim.Story;

// The old bunker's entrance on the graveyard (docs/STORY.md, Akt 1 im Detail, "Der Bunker"; its inside is Bunker.cs): its
// door is shot open (the scenario's bunker_door@grave, user 2026-12-15), behind it stands a small lift cabin the trio drives
// into (user 2026-12-16: "ein kleiner Raum, der aussieht wie ein Aufzug ... wo man sich dann reinstellen kann"), and Use in
// there takes it down. Come up again (StoryOptions.Entry "bunker") the trio stands before the entrance, its door still open.
public static partial class Act1
{
    /// <summary>The entrance (its scenario place); the cabin's middle behind its doorway; before its ramp, where the trio comes out.</summary>
    public static readonly Vector2 BunkerEntrance = new(1094, 1420), BunkerCabin = new(1094, 1417), BunkerOutside = new(1094, 1436);

    /// <summary>The entry act 1 is started with, come up from the bunker (<see cref="StoryOptions.Entry"/>).</summary>
    public const string BunkerEntry = "bunker";

    /// <summary>The door's artefact type in the scenario; the lift's spot; the door shot open (kept).</summary>
    public const string BunkerDoor = "bunker_door@grave", LiftSpot = "bunker_lift", BunkerOpen = "bunker:open";

    /// <summary>L-7 at the shut door, and at the cabin behind it.</summary>
    public const string BunkerShutLine = "A1_L7_BUNKER_SHUT", BunkerLiftLine = "A1_L7_BUNKER_LIFT";

    private static IEnumerable<StoryBeat> BunkerBeats =>
    [
        // Shot open before: the door is gone from the start, the lift waits.
        new("bunker_was_open", Open, new Kept(BunkerOpen), [new Run("the bunker's door gone", (world, run, _) =>
        {
            foreach (var door in world.Artefacts.Where(a => a.Type.Name == BunkerDoor).ToList())
                world.RemoveArtefact(door.Id);
            LiftWaits(run);
        })], ["explore"]),
        new("bunker_shut", Open, new AllOf(new Near(At(BunkerOutside), 18), new Not(new Kept(BunkerOpen))),
            [new Say(BunkerShutLine, StoryAudience.Inner, 0)], ["explore"]),
        new("bunker_shot_open", Open, new AllOf(new BunkerDoorGone(), new Not(new Kept(BunkerOpen))),
            [new Keep(BunkerOpen, BunkerEntrance), new Run("the lift", (_, run, _) => LiftWaits(run)), new Say(BunkerLiftLine, StoryAudience.Inner, 0)], ["explore"]),
        new("bunker_down", Open, new Flagged(StoryMarks.Done(LiftSpot)), [new Travel(StoryOptions.Bunker, 0)], ["explore"]),
    ];

    private static void LiftWaits(StoryRun run) => run.Field.Spots[LiftSpot] = new StorySpot(BunkerCabin, 1);

    /// <summary>Come up from the bunker: the trio before its entrance, its back to it.</summary>
    private static void OutOfTheBunker(GameWorld world, StoryRun run)
    {
        Vector2[] offsets = [new(0, 0), new(-8, 6), new(8, 6)];
        for (var seat = 0; seat < run.Seats.Count && seat < offsets.Length; seat++)
        {
            if (world.HeroOf(run.Seats[seat]) is { } hero)
                world.SetHeroForStory(hero, BunkerOutside + offsets[seat], 90);
        }
    }

    /// <summary>The bunker's door shot to pieces (or taken off).</summary>
    public sealed record BunkerDoorGone : StoryTrigger
    {
        internal override bool Holds(GameWorld world, StoryRun run, StoryDirector director) =>
            !world.Artefacts.Any(a => a.Type.Name == BunkerDoor && !a.IsDead);
    }
}
