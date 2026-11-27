using System.Globalization;
using System.Numerics;
using Machines.Sim.World;
using static Machines.Sim.Story.Then;
using static Machines.Sim.Story.When;

namespace Machines.Sim.Story;

/// <summary>
/// Act 1, "Gestrandet" (docs/STORY.md, Akt 1 im Detail), its first two scenes as the director's script, on the crash planet
/// (data/planets/wrackoede, scenario data/maps/akt1.scn), on open ground with no deck:
/// <list type="number">
/// <item><b>Aufprall</b>: night, a sandstorm, the pod lying in the sand. Bob broke in the landing (he lies downed); the
/// Locator puts him together. The pod's hatch is stuck: the Locator levers it open with a Grunt lending a hand.</item>
/// <item><b>Die erste Nacht</b>: the pod has hardly any power. Three power cells lie in the crash's debris round it; the
/// Locator takes them, each with a clatter that carries. The <b>Schlepper</b> crawls through the dark: a Behemoth that
/// lost its tracks, blind, hunting by ear, slow, and nothing puts him down. He grabs a Grunt (it lies downed until the
/// Locator puts it together) and he grabs the Locator (the night starts again from its checkpoint). With the three cells
/// back at the pod's hatch, the pod hums: the act's part so far is done.</item>
/// </list>
/// Seats: 0 the Locator, 1 Ike, 2 Bob. Places are metres on the planet (x east, y as the map runs).
/// </summary>
public static class Act1
{
    // ---- the places -------------------------------------------------------------------------------------------------

    /// <summary>The pod's middle (the map's plan: 200, 825), and the hatch on its south side.</summary>
    public static readonly Vector2 Pod = new(608, 2508), Hatch = new(608, 2521);

    /// <summary>Where the trio comes to after the landing, thrown out of the pod south of its hatch, and which way each looks.</summary>
    public static readonly IReadOnlyList<(Vector2 At, float Angle)> Spawns =
    [
        (new(612, 2542), -96),
        (new(596, 2546), -80),
        (new(624, 2551), -110),
    ];

    /// <summary>The three power cells in the debris (StoryField spots), and their names.</summary>
    public static readonly IReadOnlyList<(string Name, Vector2 At)> Cells =
    [
        ("cell_a", new(705, 2425)),
        ("cell_b", new(512, 2392)),
        ("cell_c", new(772, 2548)),
    ];

    /// <summary>The hatch's spot.</summary>
    public const string HatchSpot = "hatch";

    /// <summary>Where the Schlepper comes from, and the round he drags himself along round the debris field.</summary>
    public static readonly Vector2 SchlepperFrom = new(860, 2290);

    public const string RoundName = "schlepper";

    public static readonly IReadOnlyList<string> RoundPlaces =
        ["840,2300", "640,2270", "470,2330", "430,2520", "520,2660", "740,2660", "860,2500"];

    // ---- the cast ---------------------------------------------------------------------------------------------------

    /// <summary>The Schlepper: a Behemoth 5 (docs/STORY.md, Besetzung), no weapons.</summary>
    public static readonly StoryUnit Schlepper = new("CONSTRUCTOR", "BEHEMOTH", 5, null);

    public const string SchlepperRole = "schlepper";

    /// <summary>How near the Schlepper must come to a hero to grab it, metres between their middles.</summary>
    public const float Grab = 7;

    /// <summary>The flag the view reads to blow a sandstorm (Weather) while it is set.</summary>
    public const string Storm = "storm";

    /// <summary>Whether a machine is the Schlepper of this run.</summary>
    public static bool IsSchlepper(StoryRun run, int id) =>
        run.Options.Chapter == StoryOptions.Act1 && run.Director.Cast.TryGetValue(SchlepperRole, out var ids) && ids.Contains(id);

    private static string At(Vector2 p) => string.Create(CultureInfo.InvariantCulture, $"{p.X:0.#},{p.Y:0.#}");

    // ---- the script -------------------------------------------------------------------------------------------------

    /// <summary>The act's beats, in order.</summary>
    public static readonly IReadOnlyList<StoryBeat> Script =
    [
        // Scene 1, "Aufprall".
        new("dark", 0, new Always(), [new Run("night and storm", (world, run, _) => Night(world, run)), new Cue("storm on")]),
        new("start", 0, new Always(), [new Objective("Put Bob back together", At(Spawns[2].At))], ["dark"]),
        new("bob_up", 0, new AllUp(), [
            new Objective("Lever the pod's hatch open, a Grunt lending a hand", At(Hatch)),
            new Spot(HatchSpot, Hatch, 4, NeedsGrunt: true),
        ], ["start"]),
        new("hatch", 0, new Flagged(StoryMarks.Done(HatchSpot)), [new Cue("pod hatch"), new Checkpoint(1)], ["bob_up"]),

        // Scene 2, "Die erste Nacht".
        new("night", 1, new Flagged(StoryMarks.Done(HatchSpot)), [
            new Run("cells", (world, run, _) =>
            {
                foreach (var (name, at) in Cells)
                    run.Field.Spots[name] = new StorySpot(at, 3, Loud: true);
            }),
            new Spawn(SchlepperRole, Schlepper, [At(SchlepperFrom)]),
            new Lamp(SchlepperRole, false),
            new Round(SchlepperRole, RoundName, Now: true),
            new CellsObjective(),
            new Cue("schlepper"),
        ], ["dark"]),
        new("cell_1", 1, new CellsTaken(1), [new CellsObjective()], ["night"]),
        new("cell_2", 1, new CellsTaken(2), [new CellsObjective()], ["cell_1"]),
        new("cells", 1, new CellsTaken(3), [new Objective("Bring the cells to the pod's hatch", At(Hatch))], ["cell_2"]),
        new("power", 1, new Near(At(Hatch), 10), [new Cue("pod power"), new End(StoryEnding.Escaped)], ["cells"]),

        // The Schlepper's grab: a Grunt lies downed (the Locator puts it together), the Locator is lost.
        new("grab_l7", 1, new SchlepperNear(0), [new Cue("schlepper grab"), new End(StoryEnding.LocatorLost)], ["night"]),
        new("grab_ike", 1, new SchlepperNear(1), [new Cue("schlepper grab"), new KnockSeat(1)], ["night"], Repeat: true, Every: 4),
        new("grab_bob", 1, new SchlepperNear(2), [new Cue("schlepper grab"), new KnockSeat(2)], ["night"], Repeat: true, Every: 4),
    ];

    /// <summary>The world as the act has it at a checkpoint: night and storm always; Bob broken at the start, the hatch open after it.</summary>
    internal static void SetUp(GameWorld world, StoryRun run, int checkpoint)
    {
        Night(world, run);
        if (checkpoint == 0)
        {
            if (world.HeroOf(run.Seats[2]) is { } bob)
                world.KnockDownForStory(bob.Id);
            return;
        }
        run.Flags.Add(StoryMarks.Done(HatchSpot));
        run.Director.SkipTo(checkpoint);
    }

    /// <summary>
    /// The first night's hour, held: midnight on the crash planet (its sun lowest, 12 degrees under the horizon; its moon
    /// highest), in the game seconds its orbits count from (data/planets/wrackoede/wrackoede.env: the sun's day 2400 s,
    /// starting at 1781 of it).
    /// </summary>
    public const float Midnight = 2400 - 1781;

    private static void Night(GameWorld world, StoryRun run)
    {
        world.HeldHour = Midnight;
        run.Flags.Add(StoryMarks.Stealth);
        run.Flags.Add(Storm);
    }

    // ---- the act's own triggers and actions -------------------------------------------------------------------------

    /// <summary>At least so many of the cells taken.</summary>
    public sealed record CellsTaken(int Count) : StoryTrigger
    {
        internal override bool Holds(GameWorld world, StoryRun run, StoryDirector director) =>
            Cells.Count(c => run.Flags.Contains(StoryMarks.Done(c.Name))) >= Count;
    }

    /// <summary>The Schlepper within grabbing reach of a seat's hero, up and standing.</summary>
    public sealed record SchlepperNear(int Seat) : StoryTrigger
    {
        internal override bool Holds(GameWorld world, StoryRun run, StoryDirector director)
        {
            if (Seat >= run.Seats.Count || world.HeroOf(run.Seats[Seat]) is not { } hero
                || Seat > 0 && run.Flags.Contains(StoryMarks.Down(run.Seats[Seat])))
                return false;
            return director.Of(world, SchlepperRole).Any(m => Vector2.Distance(m.Position, hero.Position) <= Grab + hero.Radius);
        }
    }

    /// <summary>The objective of the cells: how many are taken, pointing at the nearest left to the Locator.</summary>
    public sealed record CellsObjective : StoryAction
    {
        internal override void Do(GameWorld world, StoryRun run, StoryDirector director)
        {
            var taken = Cells.Count(c => run.Flags.Contains(StoryMarks.Done(c.Name)));
            var from = world.HeroOf(run.Locator)?.Position ?? Pod;
            var next = Cells.Where(c => !run.Flags.Contains(StoryMarks.Done(c.Name))).OrderBy(c => Vector2.Distance(c.At, from))
                .Select(c => At(c.At)).FirstOrDefault();
            new Objective($"Find the power cells in the debris ({taken}/{Cells.Count})", next).Do(world, run, director);
        }
    }

    /// <summary>A Grunt of the trio knocked down where it stands.</summary>
    public sealed record KnockSeat(int Seat) : StoryAction
    {
        internal override void Do(GameWorld world, StoryRun run, StoryDirector director)
        {
            if (Seat < run.Seats.Count && world.HeroOf(run.Seats[Seat]) is { } grunt)
                world.KnockDownForStory(grunt.Id);
        }
    }
}

public static partial class Then
{
    /// <summary>A spot to use on open ground (<see cref="StoryField"/>): its name, place, seconds of Use, whether a Grunt must stand by.</summary>
    public sealed record Spot(string Name, Vector2 At, float Seconds, bool NeedsGrunt = false, bool Loud = false) : StoryAction
    {
        internal override void Do(GameWorld world, StoryRun run, StoryDirector director) =>
            run.Field.Spots[Name] = new StorySpot(At, Seconds, NeedsGrunt, Loud);
    }
}
