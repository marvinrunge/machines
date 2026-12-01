using System.Numerics;
using Machines.Sim.World;
using static Machines.Sim.Story.Then;
using static Machines.Sim.Story.When;

namespace Machines.Sim.Story;

// Act 1's side goal, the prototypes' workshop (docs/STORY.md, Akt 1 im Detail, "Die Weite"; Die Prototypen, "Wiederherstellen"):
// on the floor of the old open-pit mine south-east of the graveyard (tools/planet-maker/wrackoede.py, PIT and PIT_WORKSHOP)
// stands the workshop where the first generation was mended, and in its repair stand under the gantry crane still one old
// Grunt, switched off for centuries. The graveyard's old Locator carries its work order (L-7 reads it with the fragment).
// The Locator mends it, a Grunt lending a hand, for BMU from the foes' wrecks (StorySpot.Bmu), then hacks its core free (a
// Grunt's board): it wakes, asks whether its recall was answered, and drives off to the graveyard to work there again, the
// first of the colony that grows from it ("Aus dem Friedhof wird wieder eine Kolonie"). The story keeps it woken
// (ProtoKept): from then on, and in act 2, it works on the graveyard from the start. Not one of the three goals: the finale
// does not wait for it.
public static partial class Act1
{
    /// <summary>The old Grunt in the workshop's repair stand on the pit's floor, metres, and which way it faces (west, to the haul road's end).</summary>
    public static readonly Vector2 Workshop = new(2172, 2412);

    public const float WorkshopFacing = 180;

    /// <summary>Where the Locator hacks the old Grunt: before the repair stand, on the side it faces.</summary>
    public static readonly Vector2 ProtoPanel = Workshop + new Vector2(-4.5f, 0);

    /// <summary>The old Grunt's role in the workshop, its spot to mend it and its hack target; the find the story keeps once it is woken.</summary>
    public const string ProtoRole = "pit_proto", ProtoSpot = "pit_mend", ProtoTarget = "pit_proto", ProtoKept = "woken:grunt_proto@pit";

    /// <summary>The woken old Grunt's role, at work on the graveyard.</summary>
    public const string ColonyRole = "colony";

    /// <summary>What mending the old Grunt costs, BMU (a whole mend of one of the trio's is 30), and how long Use is held.</summary>
    public const float ProtoMendBmu = 30, ProtoMendSeconds = 4;

    /// <summary>How near the workshop the Locator must come for L-7 to see it for what it is, metres.</summary>
    public const float WorkshopReach = 40;

    /// <summary>
    /// The old Grunt as it is (the original's Grunt 1, unarmed) and the model it is drawn by: the demo's two-eyed Grunt on
    /// tracks (tools/blender/recipes/grunt_proto.py, the story's old Grunt chassis; without it the Grunt 1 stands in).
    /// </summary>
    public static readonly StoryUnit ProtoUnit = new("AGGRESSOR", "GRUNT", 1, null);

    public const string ProtoModel = "AGGRESSOR_1_GRUNT_PROTO";

    /// <summary>
    /// Where the woken old Grunt works on the graveyard, in turn: beside the old wrecks and in the plain's middle, by the
    /// old Locator's pod, a few metres off each so it stands clear of what lies there.
    /// </summary>
    public static readonly IReadOnlyList<Vector2> ColonyWork =
        [new(1094, 1592), new(1018, 1788), new(1176, 1716), new(938, 1664), new(1244, 1598)];

    /// <summary>How long the woken old Grunt works at each place before it drives on to the next, seconds.</summary>
    public const float ColonyDwell = 20;

    /// <summary>The workshop's beats.</summary>
    private static StoryBeat[] WorkshopBeats =>
    [
        new("pit_proto", Open, new Always(), [new Run("the workshop's old Grunt", (world, run, director) => SetUpWorkshop(world, run, director))], ["explore"]),
        new("pit_found", Open, new AllOf(new Near(At(Workshop), WorkshopReach), new Not(new Kept(ProtoKept))), [new Say(Lines.Workshop, StoryAudience.Inner, 0)],
            ["pit_proto"]),
        new("pit_mended", Open, new Flagged(StoryMarks.Done(ProtoSpot)), [new Run("the old Grunt's core to hack", (world, run, director) => Mended(world, run, director)),
            new Say(Lines.ProtoMended, StoryAudience.Inner, 0)], ["pit_proto"]),
        new("pit_woken", Open, new HackDone(ProtoTarget), [new Run("the old Grunt wakes", (world, run, director) => Wake(world, run, director)),
            new Keep(ProtoKept, Workshop), new Say(Lines.Proto), new Say(Lines.ProtoAnswer, StoryAudience.Inner, 0),
            new Say(Lines.BobProto, StoryAudience.Companion, 2)], ["pit_mended"]),
        new("colony_work", Open, new Always(), [new Run("the colony at work", (world, run, director) => ColonyAtWork(world, director))], ["pit_proto"],
            Repeat: true, Every: 1),
    ];

    /// <summary>
    /// The old Grunt in its stand, switched off (it sees nothing, does nothing, nothing hurts it), its spot to mend it; or,
    /// once the story keeps it woken, at work on the graveyard from the start.
    /// </summary>
    private static void SetUpWorkshop(GameWorld world, StoryRun run, StoryDirector director)
    {
        if (run.Salvage.Contains(ProtoKept))
        {
            SettleColony(world, run);
            return;
        }
        var machine = world.SpawnForStory(run.Options.Ship, Workshop, ProtoUnit, exact: true);
        machine.Facing = WorkshopFacing * MathF.PI / 180;
        machine.ModelAs = ProtoModel;
        machine.DefCon = DefCon.High;
        machine.Weapons.Clear();
        world.SendForStory(machine, new StandGroundOrder(), null);
        world.StoryWatch(machine).Blind = true;
        world.SetStoryLamp(machine.Id, false);
        director.Held.Add(machine.Id);
        director.Cast[ProtoRole] = [machine.Id];
        run.Field.Spots[ProtoSpot] = new StorySpot(Workshop, ProtoMendSeconds, NeedsGrunt: true, Bmu: ProtoMendBmu);
    }

    /// <summary>Mended: its eyes light again, and its core is a Grunt's board to hack.</summary>
    private static void Mended(GameWorld world, StoryRun run, StoryDirector director)
    {
        foreach (var machine in director.Of(world, ProtoRole))
            world.SetStoryLamp(machine.Id, true);
        run.Hacks.Registered[ProtoTarget] = (HackKind.Grunt, ProtoPanel);
    }

    /// <summary>Hacked free: the old Grunt is the trio's side's, no longer held, and drives off to the graveyard to work.</summary>
    private static void Wake(GameWorld world, StoryRun run, StoryDirector director)
    {
        foreach (var held in director.Of(world, ProtoRole).ToList())
        {
            director.Held.Remove(held.Id);
            world.WithdrawForStory(held.Id);
        }
        director.Cast.Remove(ProtoRole);
        run.Hacks.Registered.Remove(ProtoTarget);
        var woken = Colonist(world, run, Workshop, WorkshopFacing);
        world.SetStoryLamp(woken.Id, true);
        StoryEvents.Cue(world, "proto woken", Workshop, woken.Id);
    }

    /// <summary>The old Grunts the story keeps woken, at work on the graveyard (act 1 from the start, act 2).</summary>
    internal static void SettleColony(GameWorld world, StoryRun run)
    {
        if (run.Salvage.Contains(ProtoKept))
            world.SetStoryLamp(Colonist(world, run, ColonyWork[0], 270).Id, true);
    }

    /// <summary>A woken old Grunt of the trio's side, unarmed and drawn as the demo's prototype, set down at a place.</summary>
    private static Machine Colonist(GameWorld world, StoryRun run, Vector2 at, float degrees)
    {
        var machine = world.SpawnForStory(run.Options.Race, at, ProtoUnit, exact: false);
        machine.Facing = degrees * MathF.PI / 180;
        machine.ModelAs = ProtoModel;
        machine.Weapons.Clear();
        if (!run.Director.Cast.TryGetValue(ColonyRole, out var ids))
            run.Director.Cast[ColonyRole] = ids = [];
        ids.Add(machine.Id);
        return machine;
    }

    /// <summary>
    /// The colony at work: each woken old Grunt drives to the graveyard and from one of its places to the next, staying
    /// <see cref="ColonyDwell"/> at each (counted in the director's counters, so it is the same on every machine).
    /// </summary>
    private static void ColonyAtWork(GameWorld world, StoryDirector director)
    {
        foreach (var machine in director.Of(world, ColonyRole))
        {
            var key = $"colony_{machine.Id}";
            var (place, stayed) = (director.Counters.GetValueOrDefault(key) / 1000, director.Counters.GetValueOrDefault(key) % 1000);
            var target = ColonyWork[place % ColonyWork.Count];
            if (Vector2.Distance(machine.Position, target) > 6)
            {
                if (machine.Order is not MoveOrder move || move.Target != target)
                    world.SendForStory(machine, new MoveOrder(target), target);
                continue;
            }
            director.Counters[key] = stayed + 1 >= ColonyDwell ? (place + 1) * 1000 : place * 1000 + stayed + 1;
        }
    }
}
