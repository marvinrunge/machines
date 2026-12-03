using System.Numerics;
using Machines.Sim.World;
using static Machines.Sim.Story.Then;
using static Machines.Sim.Story.When;

namespace Machines.Sim.Story;

// The way into the tomb at the canyon's end (docs/STORY.md, Akt 1 im Detail, "Die Grabkammer"; its inside is Tomb.cs): the
// entrance is buried. In an old mining shed on the graveyard's north edge lie the big charges: a Grunt carries one up the
// canyon (a hit on it sets it off: lost, and another is fetched), it is set at the rubble, and its blast opens the way.
// The looters of the plain carry small charges, which open the tomb's side passages: each pair destroyed leaves theirs.
// Come out again (StoryOptions.Entry "tomb"), the trio stands before the entrance; with the guardian brought down, the
// looters who heard the blast wait at the canyon's mouth, and the way back to the pod is shut until they are beaten.
public static partial class Act1
{
    /// <summary>The entrance in the canyon's north wall, where the charge is set; before it, where the trio comes out.</summary>
    public static readonly Vector2 TombEntrance = new(912, 338), TombOutside = new(912, 376);

    /// <summary>The mining shed with the big charges, on the graveyard's north edge towards the canyon's mouth.</summary>
    public static readonly Vector2 Shed = new(1010, 1300);

    /// <summary>The entry act 1 is started with, come out of the tomb (<see cref="StoryOptions.Entry"/>).</summary>
    public const string TombEntry = "tomb";

    /// <summary>The spots: the shed's charge, the charge set at the rubble, the way in once blown.</summary>
    public const string ShedSpot = "tomb_shed", SetChargeSpot = "tomb_charge", EnterSpot = "tomb_enter";

    /// <summary>The entrance blown open (kept), and the looters at the canyon's mouth beaten (kept).</summary>
    public const string TombOpen = "tomb:open", AmbushDone = "tomb:ambush";

    /// <summary>A Grunt carries the big charge (its seat's index plus one in the counter), with its hit points when it took it up.</summary>
    public const string Carrying = "charge_carried", Carrier = "charge_carrier", CarrierHealth = "charge_health";

    /// <summary>The charge set, its seconds until it goes off.</summary>
    public const string ChargeSet = "charge_set";

    public const float ChargeFuse = 5;

    /// <summary>The looters who heard the blast, at the canyon's mouth.</summary>
    public const string AmbushRole = "tomb_ambush";

    public static readonly IReadOnlyList<string> AmbushPlaces = ["900,1290", "930,1300", "870,1300", "960,1290"];

    public static readonly StoryUnit Looter = new("AGGRESSOR", "GRUNT", 2, "L_BOLTER");

    /// <summary>The tomb's lines on the crash planet.</summary>
    public static class TombLines
    {
        public const string Sealed = "A1_L7_TOMB_SEALED", Shed = "A1_L7_SHED", Lost = "A1_IKE_CHARGE_LOST", Set = "A1_L7_CHARGE_SET",
            SmallCharge = "A1_L7_SMALL_CHARGE", Ambush = "A1_IKE_AMBUSH";
    }

    private static IEnumerable<StoryBeat> TombBeats =>
    [
        new("tomb_spots", Open, new Always(), [new Run("the tomb's way in", (_, run, _) => TombSpots(run))], ["explore"]),
        // At the buried entrance without a charge: what it takes.
        new("tomb_sealed", Open, new AllOf(new Near(At(TombEntrance), 40), new Not(new Kept(TombOpen)), new Not(new Flagged(Carrying))),
            [new Say(TombLines.Sealed, StoryAudience.Inner, 0)], ["tomb_spots"]),
        // A big charge taken up at the shed by the Grunt nearest it.
        new("tomb_take", Open, new Flagged(StoryMarks.Done(ShedSpot)), [new Run("the charge taken up", (world, run, director) => TakeCharge(world, run, director))],
            ["tomb_spots"], Repeat: true),
        new("tomb_shed_line", Open, new Flagged(Carrying), [new Say(TombLines.Shed, StoryAudience.Inner, 0)], ["tomb_spots"]),
        new("tomb_carry", Open, new Flagged(Carrying), [new Run("the charge carried", (world, run, director) => CarryStep(world, run, director))],
            ["tomb_spots"], Repeat: true, Every: 0.1f),
        // Set at the rubble: a few seconds, then the blast, and the way in.
        new("tomb_set", Open, new Flagged(StoryMarks.Done(SetChargeSpot)), [new Flag(Carrying, false), new Flag(ChargeSet), new Cue("charge set", At(TombEntrance)),
            new Say(TombLines.Set, StoryAudience.Inner, 0)], ["tomb_spots"]),
        new("tomb_blast", Open, new Since("tomb_set", ChargeFuse), [new Flag(ChargeSet, false), new Blast(At(TombEntrance), 14, 40, 4),
            new Keep(TombOpen, TombEntrance), new Run("the way in", (_, run, _) => run.Field.Spots[EnterSpot] = new StorySpot(TombEntrance, 1))], ["tomb_set"]),
        new("tomb_enter", Open, new Flagged(StoryMarks.Done(EnterSpot)), [new Travel(StoryOptions.Tomb, 0)], ["tomb_spots"]),
        // The looters' small charges, one from each pair destroyed.
        .. Roamers.Select(r => new StoryBeat("charge_" + r.Role, Open, new Dead(r.Role), [new Keep($"{Tomb.SmallCharge}@{r.Role}", Place(r.Places[0]))], ["explore"])),
        new("small_charge_line", Open, new SmallChargeKept(), [new Say(TombLines.SmallCharge, StoryAudience.Inner, 0)], ["explore"]),
        // Come out with the guardian down: the looters who heard the blast wait at the canyon's mouth.
        new("tomb_ambush", Open, new AllOf(new EntryIs(TombEntry), new Kept(Tomb.GuardianDown), new Not(new Kept(AmbushDone))), [
            new Flag(NoRecall),
            new Spawn(AmbushRole, Looter, AmbushPlaces, DefCon.Low),
            new Say(TombLines.Ambush, StoryAudience.Companion, 1),
        ], ["explore"]),
        new("tomb_ambush_done", Open, new Dead(AmbushRole), [new Flag(NoRecall, false), new Keep(AmbushDone, Place(AmbushPlaces[0]))], ["tomb_ambush"]),
    ];

    /// <summary>The shed's charge (unless the entrance is open), the way in once it is; set down before the entrance, come out.</summary>
    private static void TombSpots(StoryRun run)
    {
        if (run.Salvage.Contains(TombOpen))
            run.Field.Spots[EnterSpot] = new StorySpot(TombEntrance, 1);
        else
            run.Field.Spots[ShedSpot] = new StorySpot(Shed, 2);
    }

    /// <summary>
    /// The charge taken up at the shed: the Grunt nearest it carries it (none near: nothing happens, and the shed offers it
    /// again); the shed is empty while it is carried, and the rubble takes it.
    /// </summary>
    private static void TakeCharge(GameWorld world, StoryRun run, StoryDirector director)
    {
        run.Flags.Remove(StoryMarks.Done(ShedSpot));
        run.Field.Spots.Remove(ShedSpot);
        var grunt = Enumerable.Range(1, run.Seats.Count - 1)
            .Select(i => (Seat: i, Hero: world.HeroOf(run.Seats[i])))
            .Where(g => g.Hero is not null && !run.Flags.Contains(StoryMarks.Down(run.Seats[g.Seat])))
            .OrderBy(g => Vector2.Distance(g.Hero!.Position, Shed)).FirstOrDefault();
        if (grunt.Hero is null || Vector2.Distance(grunt.Hero.Position, Shed) > StoryField.GruntReach + 6)
        {
            run.Field.Spots[ShedSpot] = new StorySpot(Shed, 2);
            return;
        }
        run.Flags.Add(Carrying);
        director.Counters[Carrier] = grunt.Seat + 1;
        director.Counters[CarrierHealth] = (int)MathF.Ceiling(grunt.Hero.HitPoints + grunt.Hero.Armour);
        run.Field.Spots[SetChargeSpot] = new StorySpot(TombEntrance, 3, NeedsGrunt: true);
        StoryEvents.Cue(world, $"charge carried {grunt.Seat}", grunt.Hero.Position);
    }

    /// <summary>The carrier watched: hit or down, the charge goes off on it (it is lost; the shed offers another).</summary>
    private static void CarryStep(GameWorld world, StoryRun run, StoryDirector director)
    {
        var seat = director.Counters.GetValueOrDefault(Carrier) - 1;
        var carrier = seat > 0 && seat < run.Seats.Count ? world.HeroOf(run.Seats[seat]) : null;
        var hit = carrier is null || run.Flags.Contains(StoryMarks.Down(run.Seats[seat]))
            || MathF.Ceiling(carrier.HitPoints + carrier.Armour) < director.Counters.GetValueOrDefault(CarrierHealth);
        if (!hit)
            return;
        var at = carrier?.Position ?? Shed;
        run.Flags.Remove(Carrying);
        run.Field.Spots.Remove(SetChargeSpot);
        world.ScriptExplosion(at, 10, 30, 3);
        if (carrier is not null)
            world.KnockDownForStory(carrier.Id);
        run.Field.Spots[ShedSpot] = new StorySpot(Shed, 2);
        StoryEvents.Cue(world, "charge lost", at);
        new Say(TombLines.Lost, StoryAudience.Companion, 1).Do(world, run, director);
    }

    /// <summary>Come out of the tomb: the trio before its entrance, facing down the canyon.</summary>
    private static void OutOfTheTomb(GameWorld world, StoryRun run)
    {
        Vector2[] offsets = [new(0, 0), new(-8, 6), new(8, 6)];
        for (var seat = 0; seat < run.Seats.Count && seat < offsets.Length; seat++)
        {
            if (world.HeroOf(run.Seats[seat]) is { } hero)
                world.SetHeroForStory(hero, TombOutside + offsets[seat], 90);
        }
    }

    /// <summary>The chapter entered at that entry (<see cref="StoryOptions.Entry"/>).</summary>
    public sealed record EntryIs(string Entry) : StoryTrigger
    {
        internal override bool Holds(GameWorld world, StoryRun run, StoryDirector director) => run.Options.Entry == Entry;
    }

    /// <summary>A small charge kept (the first one: L-7 sees what it is good for).</summary>
    public sealed record SmallChargeKept : StoryTrigger
    {
        internal override bool Holds(GameWorld world, StoryRun run, StoryDirector director) => StoryUses.Unused(run, Tomb.SmallCharge).Any();
    }
}
