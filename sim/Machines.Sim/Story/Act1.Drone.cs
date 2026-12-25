using System.Numerics;
using Machines.Sim.World;
using static Machines.Sim.Story.Then;
using static Machines.Sim.Story.When;

namespace Machines.Sim.Story;

// The camera drone (play test 2026-12-12, A1-38: "Third person sollte möglich sein, sobald man auf dem Planeten gestrandet
// ist. Man findet eine kleine fliegende Drohne, und das ist die Third-Person-Kamera"; decision E3: found on the first
// morning near the pod). It lies in the crash's debris before the pod's door from the morning on, a small flying camera of
// the ship's; the Locator takes it by looking at it and holding Use, and from then on the trio may be seen from behind and
// above on the crash planet's open ground (StoryMarks.ThirdPerson, the story's one switch for that view): the drone flies
// behind its hero. The night stays in first person, as the prologue does. Taken, it is one of the story's finds
// (StoryRun.Salvage, the host's save), so a checkpoint started again, act 2 and the way through the tomb all have it.
public static partial class Act1
{
    /// <summary>
    /// Where the drone lies, metres: in the debris north-east of the pod's door, some 60 m from where the trio stands in
    /// the morning (<see cref="MorningSpawns"/>) and a little to the right of where it looks then, towards the cell that
    /// lay nearest the pod at night (<see cref="Cells"/>' first). Clear of act 2's sites round the pod (Act2.Sites) and of
    /// the places the way back sets the trio down at (Act1.Recall).
    /// </summary>
    public static readonly Vector2 Drone = new(652, 2440);

    /// <summary>The drone's spot's name, and how long Use is held to take it, seconds.</summary>
    public const string DroneSpot = "camera_drone";

    public const float DroneSeconds = 1.5f;

    /// <summary>The drone as the story keeps it, once taken (StoryRun.Salvage: worn by nobody).</summary>
    public const string DroneKept = "tool:camera_drone";

    /// <summary>L-7 as it takes the drone (text only).</summary>
    public const string DroneLine = "A1_L7_DRONE";

    /// <summary>Whether the trio has the drone.</summary>
    public static bool HasDrone(StoryRun run) => run.Salvage.Contains(DroneKept);

    /// <summary>
    /// Whether the drone flies behind a hero standing at <paramref name="at"/>, so that it may be seen from behind: the
    /// story has let its heroes out of the faceplate (<see cref="StoryMarks.ThirdPerson"/>, the drone taken, on the crash
    /// planet), and the hero is not within the pod's walls, where there is no room behind it (the drone waits outside).
    /// </summary>
    public static bool DroneFlies(StoryRun run, Vector2 at) => StoryMarks.ThirdPersonUnlocked(run) && !InPod(at);

    /// <summary>
    /// A chapter's start: with the drone among what the story kept, a chapter on the crash planet's open ground lets its
    /// heroes be seen from behind. Not on a deck (the prologue, which keeps nothing anyway, and the tomb): between walls and
    /// under a ceiling there is no place for it to fly, and it is carried along.
    /// </summary>
    internal static void DroneCarried(StoryRun run)
    {
        if (HasDrone(run) && StoryOptions.OnCrashPlanet(run.Options.Chapter))
            run.Flags.Add(StoryMarks.ThirdPerson);
    }

    /// <summary>
    /// The drone's two beats, for a chapter on the crash planet by day (act 1 from its morning, act 2 throughout). Both
    /// repeat, so no checkpoint counts them as fired: taken, it is kept, the view from behind is let (L-7 says what it is,
    /// and the HUD names the key: the view's hint "drone"); and while it is neither kept nor lying there, its spot is put
    /// down. The first holds only in the tick the spot is done, the second never once the drone is kept.
    /// </summary>
    public static StoryBeat[] DroneBeats(int span, string after) =>
    [
        new("drone", span, Taking(DroneSpot, DroneKept), [
            new Keep(DroneKept, Drone),
            new Flag(StoryMarks.ThirdPerson),
            new Say(DroneLine, StoryAudience.Inner, 0),
            new Cue("hint drone"),
        ], [after], Repeat: true),
        new("drone_lies", span, new Check("the drone lies in the debris still", (_, run) =>
                !HasDrone(run) && !run.Field.Spots.ContainsKey(DroneSpot) && !run.Flags.Contains(StoryMarks.Done(DroneSpot))),
            [new Spot(DroneSpot, Drone, DroneSeconds)], [after], Repeat: true, Every: 1),
    ];
}
