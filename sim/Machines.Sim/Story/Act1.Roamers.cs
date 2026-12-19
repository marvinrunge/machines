using System.Numerics;
using Machines.Sim.World;
using static Machines.Sim.Story.Then;
using static Machines.Sim.Story.When;

namespace Machines.Sim.Story;

// Act 1's roamers: by day, from the morning on, scavengers of the survivors drive their rounds over the open ground between
// the pod, the graveyard, the radio mast and the way down into the crater, armed with Bolters as the stern field's guards are
// but without searchlights. Every fighting machine of the ship's watches for the trio by itself (GameWorld.StoryWatch); by day
// on open ground it sees as far as its scanner reaches (StoryMarks.Daylight). Seen, they hunt and fight; one drawn too far
// from its round gives up and goes back to it. They catch nobody: the Locator downed is lost as by any other harm.
public static partial class Act1
{
    /// <summary>
    /// The roamers, each a role with its machines (one per place it is set down at) and its round: an old Grunt 1 over the
    /// graveyard's east side, two Grunt 1 on the plain between the graveyard and the mast's ramp, a Grunt 2 on the mast's
    /// plateau, a Grunt 1 before the top of the way into the crater, and a second pair of Grunt 1 over the graveyard's west
    /// side and its middle, where the trio comes onto it from the pod (play test 2026-12-12, A1-39: "Es könnten mehr Grunts
    /// über den Friedhof fahren"). New roles go at the end: the tests and the tomb's charges count on the order.
    /// </summary>
    public static readonly IReadOnlyList<Guard> Roamers =
    [
        new("roam_grave", new StoryUnit("AGGRESSOR", "GRUNT", 1, "R_BOLTER"), "roam_grave", ["1400,1750", "1500,1500", "1300,1350", "1250,1650"]),
        new("roam_plain", new StoryUnit("AGGRESSOR", "GRUNT", 2, "L_BOLTER"), "roam_plain", ["1700,2250", "2000,2350", "2200,2200", "1950,2050"]),
        new("roam_mast", new StoryUnit("AGGRESSOR", "GRUNT", 2, "L_BOLTER"), "roam_mast", ["2550,1750", "2700,1700", "2650,1550", "2520,1600"]),
        new("roam_rim", new StoryUnit("AGGRESSOR", "GRUNT", 1, "R_BOLTER"), "roam_rim", ["2000,1550", "2150,1500", "2100,1650"]),
        new("roam_grave_w", new StoryUnit("AGGRESSOR", "GRUNT", 1, "R_BOLTER"), "roam_grave_w", ["820,1700", "780,1500", "950,1400", "1000,1620"]),
    ];

    /// <summary>How many machines each role sets down, six metres apart (one where a role is not named).</summary>
    private static readonly IReadOnlyDictionary<string, int> RoamCount = new Dictionary<string, int>(StringComparer.Ordinal)
    {
        ["roam_grave"] = 2, ["roam_plain"] = 2, ["roam_mast"] = 2, ["roam_rim"] = 2, ["roam_grave_w"] = 2,
    };

    /// <summary>How far beyond the furthest place of its round a roamer hunts or searches before it gives up, metres.</summary>
    public const float RoamLeash = 120;

    /// <summary>
    /// How far from the middle of its round a roamer hunts or searches before it gives up and goes back to it: its round's
    /// furthest place and <see cref="RoamLeash"/> beyond. (Counted from the middle alone, the places at the round's ends lay
    /// beyond it: a roamer that saw the trio there was sent back each second and never drove nor fired.)
    /// </summary>
    public static float RoamReach(Guard roamer, float leash = RoamLeash)
    {
        var middle = RoundMiddle(roamer);
        return roamer.Places.Max(p => Vector2.Distance(Place(p), middle)) + leash;
    }

    /// <summary>The middle of a round's places.</summary>
    public static Vector2 RoundMiddle(Guard roamer) =>
        roamer.Places.Select(Place).Aggregate(Vector2.Zero, (sum, at) => sum + at) / roamer.Places.Count;

    /// <summary>A place as the rounds write it ("x,y").</summary>
    public static Vector2 Place(string place)
    {
        var parts = place.Split(',');
        return new(float.Parse(parts[0], System.Globalization.CultureInfo.InvariantCulture), float.Parse(parts[1], System.Globalization.CultureInfo.InvariantCulture));
    }

    /// <summary>How far apart a group's machines are set down along their round, metres.</summary>
    private const float RoamGap = 22;

    /// <summary>
    /// Where a roamer's machines are set down: the first at its round's first place, each further one <see cref="RoamGap"/>
    /// further back along the way in from its last place, so the group drives its round in a column and comes together where
    /// one of it is called (set down at one place they jammed one another at the first waypoint and never left it).
    /// </summary>
    private static IReadOnlyList<string> RoamSpawns(Guard roamer)
    {
        var (first, last) = (Place(roamer.Places[0]), Place(roamer.Places[^1]));
        var back = Vector2.Normalize(last - first);
        return
        [
            .. Enumerable.Range(0, RoamCount.GetValueOrDefault(roamer.Role, 1)).Select(i => first + back * RoamGap * i)
                .Select(at => FormattableString.Invariant($"{at.X:0.#},{at.Y:0.#}")),
        ];
    }

    /// <summary>
    /// The roamers' hits on the trio count whole (<see cref="StorySeeker.Harm"/>): they fight in the open by day, where the
    /// trio can see them coming and shoot back, not as the ship's hunters in the dark, whose hits weigh half.
    /// </summary>
    public const float RoamHarm = 1;

    /// <summary>The roamers' beats: set down on their rounds with the morning, and kept near them.</summary>
    private static StoryBeat[] RoamerBeats =>
    [
        new("roamers", Open, new Always(), [
            .. Roamers.SelectMany(r => (StoryAction[])[
                // Those beaten before a visit below stay beaten (Act1.Beaten.cs).
                new Run("roamers set down", (world, run, director) => new Spawn(r.Role, r.Unit, NotBeaten(run, r.Role, RoamSpawns(r))).Do(world, run, director)),
                new Round(r.Role, r.Round, Now: true)]),
            new Run("the roamers' hits count whole", (world, _, director) =>
            {
                foreach (var machine in Roamers.SelectMany(r => director.Of(world, r.Role)))
                    world.StoryWatch(machine).Harm = RoamHarm;
            }),
        ], ["explore"]),
        new("roamers_home", Open, new Always(), [new Run("the roamers keep to their rounds", (world, _, director) => KeepToRounds(world, director, Roamers, RoamLeash))],
            ["roamers"], Repeat: true, Every: 1),
    ];

    /// <summary>
    /// A roamer (or one of the night watch) that hunted or searched too far from its round gives up: calm again, back on
    /// its round. Too far is its round's furthest place and <paramref name="leash"/> beyond, from the round's middle.
    /// </summary>
    private static void KeepToRounds(GameWorld world, StoryDirector director, IReadOnlyList<Guard> guards, float leash)
    {
        foreach (var roamer in guards)
        {
            var (middle, reach) = (RoundMiddle(roamer), RoamReach(roamer, leash));
            foreach (var machine in director.Of(world, roamer.Role).ToList())
            {
                if (Vector2.Distance(machine.Position, middle) <= reach || machine.Order is not (AttackOrder or SearchOrder))
                    continue;
                if (world.StorySeekerOf(machine.Id) is { } eyes)
                {
                    eyes.Suspicion = 0;
                    eyes.Quarry = 0;
                    eyes.Wary = false;
                    eyes.SightSince.Clear();
                }
                world.StoryRound(machine, roamer.Round);
            }
        }
    }
}
