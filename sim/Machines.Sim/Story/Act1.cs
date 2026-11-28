using System.Globalization;
using System.Numerics;
using Machines.Import.Model;
using Machines.Sim.World;
using static Machines.Sim.Story.Then;
using static Machines.Sim.Story.When;

namespace Machines.Sim.Story;

/// <summary>
/// Act 1, "Gestrandet" (docs/STORY.md, Akt 1 im Detail), its first two scenes as the director's script, on the crash planet
/// (data/planets/wrackoede, scenario data/maps/akt1.scn), on open ground with no deck:
/// <list type="number">
/// <item><b>Aufprall</b>: night, a sandstorm. The trio comes to in the pod, which lies leaning in the sand, dark: its power
/// is gone, its door stands open. Bob broke in the landing (he lies downed); the Locator puts him together, and the trio
/// goes out.</item>
/// <item><b>Die erste Nacht</b>: three power cells lie in the crash's debris round the pod; the Locator takes them, each
/// with a clatter that carries. The <b>Schlepper</b> crawls through the dark: a Behemoth that lost its tracks, blind,
/// hunting by ear, slow, and nothing puts him down. He grabs a Grunt (it lies downed until the Locator puts it together)
/// and he grabs the Locator (the night starts again from its checkpoint). With the three cells put in at the back of the
/// pod, its power comes back: its lights come on, its door shuts and opens again, and the act's part so far is done.</item>
/// </list>
/// Seats: 0 the Locator, 1 Ike, 2 Bob. Places are metres on the planet (x east, y as the map runs, north up the map).
/// </summary>
public static class Act1
{
    // ---- the pod ----------------------------------------------------------------------------------------------------

    /// <summary>
    /// The pod's middle (the map's plan: 200, 825): the game's Pod (POD 1), as the escape pods of the prologue's bay are.
    /// It lies on a pad of the ground that leans as it came to rest (tools/planet-maker/wrackoede.py, POD_ROLL), which the
    /// view sets it on. On a corner of the nav grid's 4 m cells, so its walls lie on their lines.
    /// </summary>
    public static readonly Vector2 Pod = new(608, 2508);

    /// <summary>Which way the pod is turned, as a building's orientation: its door (the Pod's +x) to the north, towards the debris.</summary>
    public const int PodFacing = 270;

    /// <summary>The pod's door, and the point before it outside.</summary>
    public static readonly Vector2 Door = Pod + new Vector2(0, -14.6f), DoorOutside = Pod + new Vector2(0, -22.6f);

    /// <summary>
    /// The pod's walls as the nav grid holds them, metres off its middle: the ring of 4 m cells round its floor (24 m
    /// square), with the door's two cells open to the north. The Pod's own floor is 26 by 27 m and its walls under a
    /// metre and a half thick, so a machine's middle stops about where its side meets them, inside and out.
    /// </summary>
    public static readonly IReadOnlyList<(Vector2 Min, Vector2 Max)> PodWalls =
    [
        (new(-16, -16), new(-4, -12)),
        (new(4, -16), new(16, -12)),
        (new(-16, 12), new(16, 16)),
        (new(-16, -12), new(-12, 12)),
        (new(12, -12), new(16, 12)),
    ];

    /// <summary>The walls' artefacts: their places in no scenario's list, clear of every map's.</summary>
    private const int WallPlacement = 1 << 20;

    /// <summary>The walls' artefact type: in the way and in the way of sight, never seen (the view draws the Pod), never put down.</summary>
    public static readonly ArtefactType PodWall = new("pod_wall", true, 0, 1_000_000, 1000, null, 9, []);

    /// <summary>Whether a point lies within the pod's walls.</summary>
    public static bool InPod(Vector2 at) => MathF.Abs(at.X - Pod.X) < 14 && MathF.Abs(at.Y - Pod.Y) < 14;

    // ---- the places -------------------------------------------------------------------------------------------------

    /// <summary>Where the trio comes to after the landing, in the pod, and which way each looks (the door is to the north, -90).</summary>
    public static readonly IReadOnlyList<(Vector2 At, float Angle)> Spawns =
    [
        (Pod + new Vector2(0, 4), -90),
        (Pod + new Vector2(-7, -3), -60),
        (Pod + new Vector2(7, 6), -150),
    ];

    /// <summary>The three power cells in the debris (StoryField spots), and their names.</summary>
    public static readonly IReadOnlyList<(string Name, Vector2 At)> Cells =
    [
        ("cell_a", new(705, 2425)),
        ("cell_b", new(512, 2392)),
        ("cell_c", new(772, 2548)),
    ];

    /// <summary>The pod's power bay at its back, where the cells go in, and its spot's name.</summary>
    public static readonly Vector2 PowerBay = Pod + new Vector2(0, 9);

    public const string PowerSpot = "power";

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

    // ---- the flags the view reads -----------------------------------------------------------------------------------

    /// <summary>A sandstorm blows (Weather) while it is set.</summary>
    public const string Storm = "storm";

    /// <summary>The trio has gone out of the pod (the first checkpoint's).</summary>
    public const string Out = "out_of_pod";

    /// <summary>The pod has its power back: its lights burn, its door works.</summary>
    public const string PodPower = "pod_power";

    /// <summary>How long the pod's power coming back is watched before the act's part ends: its door shut and open again.</summary>
    public const float PowerSeconds = 9;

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
        // The pod's landing (data/planets/wrackoede/landung.cut), the prologue's drop come down: the view plays it, the
        // trio comes to in the pod after it. Only from the act's start: a checkpoint skips it.
        new("landing", 0, new Always(), [new Cue("landing")], ["dark"]),
        new("start", 0, new Always(), [new Objective("Put Bob back together", At(Spawns[2].At))], ["dark"]),
        new("bob_up", 0, new AllUp(), [new Objective("Get out of the pod", At(DoorOutside))], ["start"]),
        new("out", 0, new LocatorOut(), [new Flag(Out), new Checkpoint(1)], ["bob_up"]),

        // Scene 2, "Die erste Nacht".
        new("night", 1, new Flagged(Out), [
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
        new("cells", 1, new CellsTaken(3), [
            new Objective("Put the cells into the pod", At(PowerBay)),
            new Spot(PowerSpot, PowerBay, 3),
        ], ["cell_2"]),
        new("power", 1, new Flagged(StoryMarks.Done(PowerSpot)), [new Flag(PodPower), new Cue("pod power")], ["cells"]),
        new("lit", 1, new Since("power", PowerSeconds), [new End(StoryEnding.Escaped)], ["power"]),

        // The Schlepper's grab, while the pod is dark: a Grunt lies downed (the Locator puts it together), the Locator is lost.
        new("grab_l7", 1, new SchlepperNear(0), [new Cue("schlepper grab"), new End(StoryEnding.LocatorLost)], ["night"]),
        new("grab_ike", 1, new SchlepperNear(1), [new Cue("schlepper grab"), new KnockSeat(1)], ["night"], Repeat: true, Every: 4),
        new("grab_bob", 1, new SchlepperNear(2), [new Cue("schlepper grab"), new KnockSeat(2)], ["night"], Repeat: true, Every: 4),
    ];

    /// <summary>
    /// The world as the act has it at a checkpoint: the pod's walls, night and storm always; Bob broken at the start, the
    /// trio out of the pod after it (it starts in it again, from where it went out).
    /// </summary>
    internal static void SetUp(GameWorld world, StoryRun run, int checkpoint)
    {
        Walls(world);
        Night(world, run);
        if (checkpoint == 0)
        {
            if (world.HeroOf(run.Seats[2]) is { } bob)
                world.KnockDownForStory(bob.Id);
            return;
        }
        run.Flags.Add(Out);
        run.Director.SkipTo(checkpoint);
    }

    /// <summary>The pod's walls set on the map, once (<see cref="PodWalls"/>).</summary>
    private static void Walls(GameWorld world)
    {
        if (world.Artefacts.Any(a => a.Type.Name == PodWall.Name))
            return;
        for (var i = 0; i < PodWalls.Count; i++)
        {
            var (min, max) = (Pod + PodWalls[i].Min, Pod + PodWalls[i].Max);
            world.AddArtefact(WallPlacement + i, (min + max) / 2, PodWall, -1, [min, new(max.X, min.Y), max, new(min.X, max.Y)]);
        }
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

    /// <summary>The Locator out of the pod's door, a few metres on.</summary>
    public sealed record LocatorOut : StoryTrigger
    {
        internal override bool Holds(GameWorld world, StoryRun run, StoryDirector director) =>
            world.HeroOf(run.Locator) is { } locator && !InPod(locator.Position) && Vector2.Distance(locator.Position, Pod) > 20;
    }

    /// <summary>At least so many of the cells taken.</summary>
    public sealed record CellsTaken(int Count) : StoryTrigger
    {
        internal override bool Holds(GameWorld world, StoryRun run, StoryDirector director) =>
            Cells.Count(c => run.Flags.Contains(StoryMarks.Done(c.Name))) >= Count;
    }

    /// <summary>The Schlepper within grabbing reach of a seat's hero, up and standing, while the pod is still dark.</summary>
    public sealed record SchlepperNear(int Seat) : StoryTrigger
    {
        internal override bool Holds(GameWorld world, StoryRun run, StoryDirector director)
        {
            if (run.Flags.Contains(PodPower) || Seat >= run.Seats.Count || world.HeroOf(run.Seats[Seat]) is not { } hero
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
