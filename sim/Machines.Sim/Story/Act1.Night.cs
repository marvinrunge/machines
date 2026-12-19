using System.Numerics;
using Machines.Sim.World;
using static Machines.Sim.Story.Then;
using static Machines.Sim.Story.When;

namespace Machines.Sim.Story;

// Act 1's night watch (user 2026-12-19, in place of the Schlepper: "ein paar Grunts patrouillieren lassen. Oder auch eine
// Reaper", option B): the survivors' scavengers drive through the debris round the pod in the dark, searchlights on, as
// the stern field's guards do by day. Two Grunt 1 go round its north side, where most of the cells lie, one round its
// south side, and a Reaper 2 with a plasma rifle goes the wide way round all of it: the one that really fights. They see
// what their lamps light and hear the cells rattle (the cells' spots are loud); seen, they hunt and fight, and one drawn
// too far from its round gives up and goes back to it. Their hits weigh half, as the hunters' in the dark do. At dawn they
// drive off towards the crater, blind, and are gone once far from the trio.
public static partial class Act1
{
    /// <summary>
    /// The night watch, each a role with its round: two Grunt 1 on the debris field's north side (set down at its first and
    /// its fourth place), a Grunt 1 on its south side, and the Reaper 2 the wide way round (the Schlepper's old round).
    /// </summary>
    public static readonly IReadOnlyList<Guard> NightPatrols =
    [
        new("night_north", new StoryUnit("AGGRESSOR", "GRUNT", 1, "R_BOLTER"), "night_north",
            ["800,2380", "680,2290", "520,2300", "420,2400", "560,2360", "740,2340"]),
        new("night_north_b", new StoryUnit("AGGRESSOR", "GRUNT", 1, "R_BOLTER"), "night_north",
            ["800,2380", "680,2290", "520,2300", "420,2400", "560,2360", "740,2340"], 3),
        new("night_south", new StoryUnit("AGGRESSOR", "GRUNT", 1, "R_BOLTER"), "night_south",
            ["400,2560", "480,2690", "700,2700", "820,2580", "700,2620", "520,2620"]),
        new("night_reaper", new StoryUnit("AGGRESSOR", "ASSASSIN", 2, "L_PLASMA_RIFLE"), "night_reaper",
            ["840,2300", "640,2270", "470,2330", "430,2520", "520,2660", "740,2660", "860,2500"]),
    ];

    /// <summary>Where the night watch drives off to at dawn, towards the crater; each is gone once far from the trio.</summary>
    public const string NightOff = "1450,2050";

    /// <summary>How far from all the trio a machine of the night watch is taken off the map as it drives away, metres.</summary>
    public const float NightGone = 220;

    /// <summary>How far beyond the furthest place of its round a machine of the night watch hunts before it gives up, metres.</summary>
    public const float NightLeash = 90;

    /// <summary>Whether a machine is one of the night watch in this run.</summary>
    public static bool IsNightPatrol(StoryRun run, int id) =>
        run.Options.Chapter == StoryOptions.Act1 && NightPatrols.Any(g => run.Director.Cast.TryGetValue(g.Role, out var ids) && ids.Contains(id));

    /// <summary>The night watch's machines of this run that are still on the map.</summary>
    public static IEnumerable<Machine> NightWatch(GameWorld world, StoryRun run) =>
        NightPatrols.SelectMany(g => run.Director.Of(world, g.Role));

    /// <summary>The night watch set down on its rounds, searchlights on (the first beat of the night).</summary>
    private static IEnumerable<StoryAction> NightWatchOut =>
        NightPatrols.SelectMany(g => (StoryAction[])[
            new Spawn(g.Role, g.Unit, [g.Places[g.From]]),
            new Lamp(g.Role, true),
            new Round(g.Role, g.Round, g.From, Now: true)]);

    /// <summary>At sunrise: the night watch blind and on its way off towards the crater.</summary>
    private static IEnumerable<StoryAction> NightWatchOff => NightPatrols.Select(g => (StoryAction)new Withdraw(g.Role, NightOff));

    /// <summary>The night watch's beats beside its setting down and its going: kept near its rounds, and taken off once gone.</summary>
    private static StoryBeat[] NightBeats =>
    [
        new("night_home", 1, new Not(new Flagged(StoryMarks.Daylight)), [new Run("the night watch keeps to its rounds", (world, _, director) =>
            KeepToRounds(world, director, NightPatrols, NightLeash))], ["night"], Repeat: true, Every: 1),
        new("night_off", 2, new Always(), [new Run("the night watch gone", (world, run, director) => NightAway(world, run, director))], ["sunrise"],
            Repeat: true, Every: 1),
    ];

    /// <summary>
    /// The night watch on its way off: each machine taken off the map once far from all the trio, or a minute and a half
    /// after the morning wherever it is.
    /// </summary>
    private static void NightAway(GameWorld world, StoryRun run, StoryDirector director)
    {
        var late = director.Fired.TryGetValue("sunrise", out var sunrise) && world.Time - sunrise >= 90;
        foreach (var machine in NightWatch(world, run).ToList())
        {
            var far = run.Seats.Select(world.HeroOf).OfType<Machine>().All(h => Vector2.Distance(h.Position, machine.Position) >= NightGone);
            if (far || late)
                world.WithdrawForStory(machine.Id);
        }
    }
}
