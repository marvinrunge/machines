using System.Numerics;
using Machines.Sim.World;
using static Machines.Sim.Story.Then;
using static Machines.Sim.Story.When;

namespace Machines.Sim.Story;

// Section 2 crosses the Thresher's way twice on purpose (user 2026-12-04: L-7 straight along the waypoints was through in a
// minute and a half and never met him; tests ThresherTrace): the switch room's panel is dead, its fuse burnt, and a new one
// lies in the store (R5) by door F, the west side his ring passes; and door H's panel is coupled to his guard post, so it
// can be hacked only once he stands there, and the valves' lure is needed to get him away.
public static partial class Prologue
{
    /// <summary>The spare fuse in the store, by door F (his ring's west side), and the switch room's panel where it goes.</summary>
    public const string FuseAt = "146,114", FuseSlotAt = "207,117";

    /// <summary>The fuse's spot, and the slot's.</summary>
    public const string FuseSpot = "fuse", FuseSlot = "fuse_slot";

    /// <summary>The fuse carried (taken in the store), and put in (the switch room's panel lives).</summary>
    public const string FuseCarried = "fuse_carried", FuseIn = "fuse_in";

    /// <summary>The section's new lines (tools/voice/lines.json).</summary>
    public static class FuseLines
    {
        public const string NoFuse = "P_L7_NO_FUSE", Fuse = "P_L7_FUSE", Coupled = "P_L7_H_COUPLED", Posted = "P_L7_H_POSTED";
    }

    /// <summary>How loud the relay's bang in the store is: heard from both decks (StorySight.LureHeard times this).</summary>
    public const float FuseBang = 12;

    /// <summary>How long Use is held to take the fuse and to put it in.</summary>
    public const float FuseSeconds = 1.5f;

    private static StoryBeat[] FuseBeats =>
    [
        // From the section's start to the switch room's hack: its panel locked, the fuse in the store.
        new("fuse_ready", 2, new InSection(2), [new Run("the fuse in the store", (world, run, _) =>
        {
            run.Hacks.Locked.Add("hack_s");
            run.Field.Spots[FuseSpot] = new StorySpot(Where(world, FuseAt), FuseSeconds);
        })]),
        // In the switch room without it: L-7 finds the panel dead.
        new("fuse_missing", 2, new AllOf(new InZone("R7"), new Not(new Flagged(FuseCarried)), new Not(new Flagged(FuseIn))),
            [new Say(FuseLines.NoFuse, StoryAudience.Inner, 0), new Objective("Fetch a fuse from the store", FuseAt),
                // The dead panel's relay bangs in the store's fuse box by door F: he hears it from anywhere and comes to look,
                // right where the spare lies (the trace found him far off otherwise).
                new Lure("lure_f", FuseBang)], After: ["fuse_ready"]),
        new("fuse_taken", 2, new Flagged(StoryMarks.Done(FuseSpot)), [new Flag(FuseCarried), new Say(FuseLines.Fuse, StoryAudience.Inner, 0),
            new Spot(FuseSlot, Where(FuseSlotAt), FuseSeconds), new Objective("Put the fuse into the switch room's panel", FuseSlotAt), new Cue("fuse taken", FuseAt)],
            After: ["fuse_ready"]),
        new("fuse_in", 2, new Flagged(StoryMarks.Done(FuseSlot)), [new Flag(FuseCarried, false), new Flag(FuseIn),
            new Run("the panel lives", (_, run, _) => run.Hacks.Locked.Remove("hack_s")),
            new Objective("Open the service passage for the Grunts", "hack_s"), new Cue("fuse in", FuseSlotAt)], After: ["fuse_taken"]),

        // Door H: its panel locked until he stands at his post before it.
        new("h_locked", 5, new InSection(2), [new Run("door H coupled to his post", (_, run, _) => run.Hacks.Locked.Add("hack_h"))]),
        new("h_coupled", 5, new AllOf(new Near("hack_h", 10), new Check("door H locked", (_, run) => run.Hacks.Locked.Contains("hack_h"))),
            [new Say(FuseLines.Coupled, StoryAudience.Inner, 0)], After: ["h_locked"]),
        // Twenty seconds at the locked panel and he has not come (the Grunts not all in the Nordgang, so no guard beat): he
        // is sent to his post all the same, so the door never stays locked for good.
        new("h_call", 5, new AllOf(new Since("h_coupled", 20), new Check("door H still locked", (_, run) => run.Hacks.Locked.Contains("hack_h"))),
            [new Guard(ThresherRole, "guard_h")], After: ["h_coupled"]),
        new("h_posted", 5, new CastAt(ThresherRole, "guard_h", 5), [new Run("door H free", (_, run, _) => run.Hacks.Locked.Remove("hack_h")),
            new Say(FuseLines.Posted, StoryAudience.Inner, 0)], After: ["h_locked"]),
    ];

    private static Vector2 Where(string place) => ParsePlace(place);

    private static Vector2 Where(GameWorld world, string place) => StoryMarks.Locate(world.Deck, place) ?? ParsePlace(place);

    private static Vector2 ParsePlace(string place)
    {
        var parts = place.Split(',');
        return new Vector2(float.Parse(parts[0], System.Globalization.CultureInfo.InvariantCulture), float.Parse(parts[1], System.Globalization.CultureInfo.InvariantCulture));
    }
}
