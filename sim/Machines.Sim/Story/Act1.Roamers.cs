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
    /// plateau, and a Grunt 1 before the top of the way into the crater.
    /// </summary>
    public static readonly IReadOnlyList<Guard> Roamers =
    [
        new("roam_grave", new StoryUnit("AGGRESSOR", "GRUNT", 1, "R_BOLTER"), "roam_grave", ["1400,1750", "1500,1500", "1300,1350", "1250,1650"]),
        new("roam_plain", new StoryUnit("AGGRESSOR", "GRUNT", 1, "R_BOLTER"), "roam_plain", ["1700,2250", "2000,2350", "2200,2200", "1950,2050"]),
        new("roam_mast", new StoryUnit("AGGRESSOR", "GRUNT", 2, "L_BOLTER"), "roam_mast", ["2550,1750", "2700,1700", "2650,1550", "2520,1600"]),
        new("roam_rim", new StoryUnit("AGGRESSOR", "GRUNT", 1, "R_BOLTER"), "roam_rim", ["2000,1550", "2150,1500", "2100,1650"]),
    ];

    /// <summary>The roles set down with a second machine beside the first: the plain's pair.</summary>
    private static readonly IReadOnlySet<string> RoamPairs = new HashSet<string>(StringComparer.Ordinal) { "roam_plain" };

    /// <summary>How far from the middle of its round a roamer hunts or searches before it gives up and goes back to it, metres.</summary>
    public const float RoamLeash = 170;

    /// <summary>The middle of a round's places.</summary>
    public static Vector2 RoundMiddle(Guard roamer) =>
        roamer.Places.Select(Place).Aggregate(Vector2.Zero, (sum, at) => sum + at) / roamer.Places.Count;

    /// <summary>A place as the rounds write it ("x,y").</summary>
    public static Vector2 Place(string place)
    {
        var parts = place.Split(',');
        return new(float.Parse(parts[0], System.Globalization.CultureInfo.InvariantCulture), float.Parse(parts[1], System.Globalization.CultureInfo.InvariantCulture));
    }

    /// <summary>Where a roamer's machines are set down: at its round's first place, and a pair's second six metres beside it.</summary>
    private static IReadOnlyList<string> RoamSpawns(Guard roamer)
    {
        var first = Place(roamer.Places[0]);
        return RoamPairs.Contains(roamer.Role)
            ? [roamer.Places[0], FormattableString.Invariant($"{first.X + 6},{first.Y}")]
            : [roamer.Places[0]];
    }

    /// <summary>The roamers' beats: set down on their rounds with the morning, and kept near them.</summary>
    private static StoryBeat[] RoamerBeats =>
    [
        new("roamers", Open, new Always(), [
            .. Roamers.SelectMany(r => (StoryAction[])[new Spawn(r.Role, r.Unit, RoamSpawns(r)), new Round(r.Role, r.Round, 0, Now: true)]),
        ], ["explore"]),
        new("roamers_home", Open, new Always(), [new Run("the roamers keep to their rounds", (world, run, director) => RoamersHome(world, director))],
            ["roamers"], Repeat: true, Every: 1),
    ];

    /// <summary>A roamer that hunted or searched too far from its round gives up: calm again, back on its round.</summary>
    private static void RoamersHome(GameWorld world, StoryDirector director)
    {
        foreach (var roamer in Roamers)
        {
            var middle = RoundMiddle(roamer);
            foreach (var machine in director.Of(world, roamer.Role).ToList())
            {
                if (Vector2.Distance(machine.Position, middle) <= RoamLeash || machine.Order is not (AttackOrder or SearchOrder))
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
