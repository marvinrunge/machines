using System.Numerics;
using Machines.Sim.World;
using static Machines.Sim.Story.Then;
using static Machines.Sim.Story.When;

namespace Machines.Sim.Story;

// Act 1's wreck (docs/STORY.md, Akt 1 im Detail): the mothership lies broken in its crater, and one way leads down to it, cut
// through the crater's south rim to the floor south-east of the stern (tools/planet-maker/wrackoede.py, CRATER_WAY and
// STERN_FIELD; the rest of the crater stays closed). Reaching its top is checkpoint 4. On the stern field the survivors of
// the crash patrol with searchlights, as the prologue's Thresher did (StoryWatch, rounds, the sneaking's rule while the
// Locator is in the crater); seen, they hunt and call each other, and a guard that catches the Locator ends it (the act starts
// again at the rim). The Grunts can fight back with the graveyard's Bolters; without them the trio must sneak. On the field
// lie finds to take: an electric charge, a Grunt 3 chassis, and by the hole in the stern that the Schlepper's drag marks
// lead into (act 2's boss), the first blueprint: the Dozer's. Taken, the wreck is done.
public static partial class Act1
{
    /// <summary>The stern field on the crater's floor: its middle and its radii east and north, metres (the planet's STERN_FIELD).</summary>
    public static readonly Vector2 FieldMiddle = new(2305, 1078), FieldRadii = new(64, 52);

    /// <summary>The hole in the stern's flank, where the Schlepper crawled in (act 2 finds him there).</summary>
    public static readonly Vector2 SternHole = new(2222, 1078);

    /// <summary>
    /// The Schlepper's drag marks from the top of the way, down it and over the field into the hole in the stern (the view's,
    /// the planet keeps its wreckage off them).
    /// </summary>
    public static readonly IReadOnlyList<Vector2> DragMarks =
        [new(2201, 1383), new(2232, 1282), new(2259, 1193), WayFoot, new(2262, 1092), SternHole];

    /// <summary>Where the trio stands from checkpoint 4, at the top of the way, looking down it.</summary>
    public static readonly IReadOnlyList<(Vector2 At, float Angle)> RimSpawns =
    [
        (new(2200.5f, 1385.9f), -73),
        (new(2199.5f, 1402.6f), -73),
        (new(2191.9f, 1400.2f), -73),
    ];

    /// <summary>How near the top of the way the Locator must come for checkpoint 4, metres.</summary>
    public const float RimReach = 24;

    /// <summary>A guard of the stern field: its role, what it is, and its round over the field (places as "x,y").</summary>
    public sealed record Guard(string Role, StoryUnit Unit, string Round, IReadOnlyList<string> Places);

    /// <summary>
    /// The survivors' patrols on the stern field, each with a searchlight: a Grunt 2 round the field's west side by the
    /// blueprint and the way's foot, a Grunt 1 round its east side by the charge and the chassis, a Grunt 1 to and fro
    /// across its middle. Battered machines of the ship, armed with Bolters, as the trio's Grunts can be.
    /// </summary>
    public static readonly IReadOnlyList<Guard> Guards =
    [
        new("guard_west", new StoryUnit("AGGRESSOR", "GRUNT", 2, "L_BOLTER"), "wreck_west", ["2262,1052", "2265,1100", "2295,1108", "2290,1058"]),
        new("guard_east", new StoryUnit("AGGRESSOR", "GRUNT", 1, "R_BOLTER"), "wreck_east", ["2318,1040", "2352,1060", "2350,1098", "2322,1096"]),
        new("guard_middle", new StoryUnit("AGGRESSOR", "GRUNT", 1, "R_BOLTER"), "wreck_middle", ["2300,1118", "2306,1050"]),
    ];

    /// <summary>
    /// How near a guard on the hunt may have the Locator in its sight before it has caught it, metres between their sides.
    /// Further off it only fires (its Bolter wears the Locator down slowly: there is time to get away up the way, or for the
    /// Grunts to fight).
    /// </summary>
    public const float CatchReach = 6;

    /// <summary>How far from the field's middle a guard hunts or searches before it gives up and goes back to its round, metres.</summary>
    public const float GuardLeash = 150;

    /// <summary>A find of the stern field: its spot's name, where it lies, what it gives, how long Use is held to take it.</summary>
    public sealed record SternFind(string Name, Vector2 At, string Find, float Seconds)
    {
        /// <summary>The find as the story keeps it: a part named for its spot (<see cref="StoryParts.Plain"/>), a blueprint by its own name.</summary>
        public string Kept => Find.StartsWith(BlueprintKind, StringComparison.Ordinal) ? Find : $"{Find}@{Name}";
    }

    /// <summary>A blueprint the story keeps (<c>blueprint:&lt;chassis&gt;</c>): collected across the worlds, it unlocks what can be built later.</summary>
    public const string BlueprintKind = "blueprint:";

    /// <summary>The first blueprint: the Dozer, the first constructor (Wired's chassis dozer1).</summary>
    public const string Blueprint = BlueprintKind + "dozer1", BlueprintSpot = "stern_blueprint";

    /// <summary>The stern field's finds: the Dozer's blueprint by the hole in the stern, an electric charge, a Grunt 3 chassis.</summary>
    public static readonly IReadOnlyList<SternFind> SternFinds =
    [
        new(BlueprintSpot, new(2250, 1074), Blueprint, 3),
        new("stern_charge", new(2342, 1102), StoryParts.Weapon("ELECTRIC_CHARGE"), 3),
        new("stern_chassis", new(2334, 1042), StoryParts.Chassis("grunt3"), 4),
    ];

    /// <summary>The rounds of the stern field's guards and of the roamers (<see cref="Roamers"/>), for <see cref="StoryStealth.Rounds"/>.</summary>
    public static IEnumerable<KeyValuePair<string, IReadOnlyList<string>>> GuardRounds => Guards.Concat(Roamers).Select(g => KeyValuePair.Create(g.Round, g.Places));

    /// <summary>Whether a point lies in the crater (within its rim's crest): the sneaking's rule holds there.</summary>
    public static bool InCrater(Vector2 at) => Vector2.Distance(at, Crater) < CraterRadius;

    /// <summary>Whether a machine is a guard of the stern field in this run.</summary>
    public static bool IsGuard(StoryRun run, int id) =>
        run.Options.Chapter == StoryOptions.Act1 && Guards.Any(g => run.Director.Cast.TryGetValue(g.Role, out var ids) && ids.Contains(id));

    /// <summary>The wreck's beats.</summary>
    private static StoryBeat[] WreckBeats =>
    [
        // The guards on their rounds, searchlights on; the field's finds not yet kept.
        new("wreck_guards", Open, new Always(), [
            .. Guards.SelectMany(g => (StoryAction[])[new Spawn(g.Role, g.Unit, [g.Places[0]]), new Lamp(g.Role, true), new Round(g.Role, g.Round, 0, Now: true)]),
            new Run("the stern's finds", (_, run, _) => SternSpots(run)),
        ], ["explore"]),
        // The sneaking's rule (the searchlights' cones, the walk heard) holds while the Locator is in the crater.
        new("crater_stealth", Open, new Always(), [new Run("sneaking in the crater", (world, run, _) => CraterStealth(world, run))], ["explore"],
            Repeat: true, Every: 0.5f),
        // The top of the way: checkpoint 4, the first time; Ike's remark looking down.
        new("rim", 3, new Near(At(WayTop), RimReach), [new Checkpoint(4), new Cue("rim"), new Cue("hint creep")], ["explore"]),
        new("rim_remark", 3, new Since("rim", 1.5f), [new RimRemark()], ["rim"]),
        new("guards_home", Open, new Always(), [new Run("the guards keep to the field", (world, run, director) => GuardsHome(world, run, director))],
            ["wreck_guards"], Repeat: true, Every: 1),
        new("caught", Open, new GuardCatches(), [new Cue("wreck caught"), new End(StoryEnding.LocatorLost)], ["wreck_guards"]),
        .. SternFinds.Select(f => new StoryBeat("take_" + f.Name, Open, Taking(f.Name, f.Kept), Taken(f), ["wreck_guards"])),
        new("wreck", Open, new AllOf(new WreckFound(), new Not(new Flagged(WreckDone))), [new Flag(WreckDone), new Cue("goal wreck"), new GoalsObjective()], ["explore"]),
    ];

    /// <summary>What taking a find does: it is kept; the blueprint is announced, and L-7 says what it is.</summary>
    private static IReadOnlyList<StoryAction> Taken(SternFind find) => find.Name == BlueprintSpot
        ? [new Keep(find.Kept, find.At), new Cue("blueprint dozer1"), new Say(Lines.Blueprint, StoryAudience.Inner, 0)]
        : [new Keep(find.Kept, find.At)];

    /// <summary>The trio set down at the top of the way, looking down it (<see cref="RimSpawns"/>).</summary>
    private static void AtTheRim(GameWorld world, StoryRun run)
    {
        for (var seat = 0; seat < run.Seats.Count && seat < RimSpawns.Count; seat++)
        {
            if (world.HeroOf(run.Seats[seat]) is { } hero)
                world.SetHeroForStory(hero, RimSpawns[seat].At, RimSpawns[seat].Angle);
        }
    }

    /// <summary>The stern field's spots, but those whose find the story kept already: those are done from the start.</summary>
    private static void SternSpots(StoryRun run)
    {
        foreach (var find in SternFinds)
        {
            if (run.Salvage.Contains(find.Kept))
                run.Flags.Add(StoryMarks.Done(find.Name));
            else
                run.Field.Spots[find.Name] = new StorySpot(find.At, find.Seconds);
        }
    }

    /// <summary>The sneaking's flag set while the Locator is in the crater, cleared outside it.</summary>
    private static void CraterStealth(GameWorld world, StoryRun run)
    {
        if (world.HeroOf(run.Locator) is { } locator && InCrater(locator.Position))
            run.Flags.Add(StoryMarks.Stealth);
        else
            run.Flags.Remove(StoryMarks.Stealth);
    }

    /// <summary>
    /// A guard that hunted or searched too far from the field (up the way, out of the crater) gives up: calm again, back on
    /// its round. So the trio can always get away up the way, and the rim stays safe.
    /// </summary>
    private static void GuardsHome(GameWorld world, StoryRun run, StoryDirector director)
    {
        foreach (var guard in Guards)
        {
            foreach (var machine in director.Of(world, guard.Role).ToList())
            {
                if (Vector2.Distance(machine.Position, FieldMiddle) <= GuardLeash || machine.Order is not (AttackOrder or SearchOrder))
                    continue;
                if (world.StorySeekerOf(machine.Id) is { } eyes)
                {
                    eyes.Suspicion = 0;
                    eyes.Quarry = 0;
                    eyes.Wary = false;
                    eyes.SightSince.Clear();
                }
                world.StoryRound(machine, guard.Round);
            }
        }
    }

    /// <summary>A guard on the hunt for the Locator has it in its sight within reach: caught.</summary>
    public sealed record GuardCatches : StoryTrigger
    {
        internal override bool Holds(GameWorld world, StoryRun run, StoryDirector director)
        {
            if (world.HeroOf(run.Locator) is not { } locator)
                return false;
            foreach (var guard in Guards)
            {
                foreach (var machine in director.Of(world, guard.Role))
                {
                    if (world.StorySeekerOf(machine.Id) is { Suspicion: >= 1 } eyes && eyes.Quarry == locator.Id && eyes.Sees.Contains(locator.Id)
                        && Vector2.Distance(machine.Position, locator.Position) <= CatchReach + machine.Radius + locator.Radius)
                        return true;
                }
            }
            return false;
        }
    }

    /// <summary>The Dozer's blueprint is kept: the wreck is done.</summary>
    public sealed record WreckFound : StoryTrigger
    {
        internal override bool Holds(GameWorld world, StoryRun run, StoryDirector director) => Found(run, WreckDone);
    }

    /// <summary>Ike looking down from the top of the way: the backup is down there (the mast hacked first), or who is.</summary>
    public sealed record RimRemark : StoryAction
    {
        internal override void Do(GameWorld world, StoryRun run, StoryDirector director) =>
            new Say(run.Flags.Contains(MastDone) ? Lines.IkeBackup : Lines.IkeWreck, StoryAudience.Companion, 1).Do(world, run, director);
    }
}
