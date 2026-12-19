using System.Numerics;
using Machines.Import.Model;
using Machines.Sim.World;
using static Machines.Sim.Story.Then;
using static Machines.Sim.Story.When;

namespace Machines.Sim.Story;

/// <summary>
/// The tomb of the first prototype (docs/STORY.md, Akt 1 im Detail, "Die Grabkammer"): act 1's enclosed level at the canyon's
/// end, a deck of its own (data/planets/grabkammer, drawn by tools/deck/grabkammer.py; its walls placeholders until the rusty
/// style of the original's "control" comes as wall pieces). The trio comes in through the entrance it blew open in act 1
/// (Act1.Tomb.cs) and leaves by it again, back into act 1 before the entrance (<see cref="StoryRun.Travel"/>).
/// <list type="bullet">
/// <item>The two side passages are buried: each opens with a small charge taken from the looters (<see cref="SmallCharge"/>),
/// and its chamber holds extras: BMU and a record (west), an electric charge for the hangar (east).</item>
/// <item>The hall's inner door has no power: the generator in the power room is fed with BMU (<see cref="PowerBmu"/>), then
/// L-7 hacks the door's panel.</item>
/// <item>Behind it the guardian wakes, an old machine still keeping its order to guard the chamber. It is fought down but
/// never destroyed (<see cref="StoryRun.Spared"/>); down, it lies switched off, and L-7 may hack it into the squad or leave
/// it. The vault behind it opens: the record that the first seeding's recall was heard and not answered, and a booster for
/// the scanner's pulse (<see cref="ScannerUpgrade"/>).</item>
/// </list>
/// What is found or done is kept (<see cref="StoryRun.Salvage"/>), so a start again inside finds it so. Seats: 0 the Locator,
/// 1 Ike, 2 Bob.
/// </summary>
public static class Tomb
{
    // ---- what the story keeps -------------------------------------------------------------------------------------

    /// <summary>A small charge, as the looters of act 1 carry them (<c>charge:small@roam_grave</c>): one opens a side passage.</summary>
    public const string SmallCharge = "charge:small";

    /// <summary>The side passages blown, the generator fed, the guardian brought down: kept so that the tomb stays so.</summary>
    public const string RubbleW = "tomb:rubble_w", RubbleO = "tomb:rubble_o", Powered = "tomb:power", GuardianDown = "tomb:guardian";

    /// <summary>The side chambers' finds: BMU, a record, an electric charge for the hangar.</summary>
    public const string Cache = "tomb:cache_w", SideLore = "lore:tomb_w", SidePart = "weapon:ELECTRIC_CHARGE@tomb_o";

    /// <summary>The guardian's reward: the trio's first ability, Supercharge, which mends the hero and those round it (found: Act1.Modules.cs).</summary>
    public const string Supercharge = "ability:supercharge@tomb_guardian";

    /// <summary>The vault's finds: the record of the unanswered recall, and the scanner's booster.</summary>
    public const string Record = "lore:tomb_record", ScannerUpgrade = "upgrade:scanner";

    /// <summary>
    /// Prototype 0, whom the tomb was sealed for: the first seeding's Locator spider, its chassis whole (user 2026-12-18: the
    /// spider is one of the old chassis, found only on the desert planet, "in der Grabkammer"). Taken, it is the trio's part
    /// (WiredCatalogue.StoryChassis geo_spider), which L-7 puts on at the pod's hangar.
    /// </summary>
    public const string Spider = StoryParts.ChassisKind + "geo_spider";

    /// <summary>The guardian hacked into the squad (a recruit as act 2's), and lost again.</summary>
    public const string GuardianKept = StorySquad.RecruitKind + "knight3@tomb", GuardianLost = StorySquad.LostKind + "tomb";

    // ---- the numbers ---------------------------------------------------------------------------------------------

    /// <summary>The BMU the generator takes, and how long Use is held at it.</summary>
    public const float PowerBmu = 60, PowerSeconds = 5;

    /// <summary>What the west chamber's cache gives, BMU.</summary>
    public const float CacheBmu = 40;

    /// <summary>The hit points the guardian is brought down to and no further; where it lies switched off.</summary>
    public const int GuardianFloor = 60;

    /// <summary>How far the booster carries the Locator's scanner: its reach times this.</summary>
    public const float UpgradeReach = 1.5f;

    /// <summary>The guardian: an old Knight 3 with plasma cannons, its model a stand-in from the original.</summary>
    public static readonly StoryUnit Guardian = new("AGGRESSOR", "KNIGHT", 3, "LR_PLASMA_CANNON1_X2");

    public const string GuardianRole = "guardian", GuardianTarget = "tomb_guardian", InnerTarget = "tomb_inner";

    /// <summary>The spots: the two charges, the chambers' finds, the generator, the vault's finds, and the way out.</summary>
    public const string ChargeW = "charge_w", ChargeO = "charge_o", CacheSpot = "cache_w", LoreSpot = "lore_w", PartSpot = "part_o",
        GeneratorSpot = "generator", RecordSpot = "record", UpgradeSpot = "upgrade", SpiderSpot = "spider", ExitSpot = "exit";

    /// <summary>The tomb's lines.</summary>
    public static class Lines
    {
        public const string Enter = "A1_L7_TOMB", Power = "A1_L7_TOMB_POWER", Guardian = "A1_HUD_GUARDIAN", GuardianDown = "A1_L7_GUARDIAN_DOWN",
            GuardianJoins = "A1_L7_GUARDIAN_JOINS", Record = "A1_HUD_RECORD", RecordL7 = "A1_L7_RECORD", Upgrade = "A1_L7_UPGRADE", Spider = "A1_L7_SPIDER",
            SideLore = "A1_HUD_TOMB_LORE";
    }

    /// <summary>Whether a spot is one of the tomb's.</summary>
    public static bool IsTombSpot(string name) =>
        name is ChargeW or ChargeO or CacheSpot or LoreSpot or PartSpot or GeneratorSpot or RecordSpot or UpgradeSpot or SpiderSpot or ExitSpot;

    private static Vector2 At(GameWorld world, string marker) => world.Deck!.Marker(marker).Position;

    // ---- the script ----------------------------------------------------------------------------------------------

    public static IReadOnlyList<StoryBeat> Script => ScriptOnce.Value;

    private static readonly Lazy<IReadOnlyList<StoryBeat>> ScriptOnce = new(() =>
    [
        new("enter", 0, new Always(), [new Run("the tomb's spots", (world, run, _) => Spots(world, run)), new Cue("tomb"),
            new Run("the squad", (world, run, _) => Act1.KeptPrototypes(world, run))]),
        new("enter_line", 0, new Since("enter", 2), [new Say(Lines.Enter, StoryAudience.Inner, 0), new TombObjective()], ["enter"]),
        new("objective", 0, new Always(), [new TombObjective()], ["enter"], Repeat: true, Every: 1),
        Workshop.Beat(["enter"]),
        // The side passages: a small charge set, the rubble blown.
        new("rubble_w", 0, Taking(ChargeW, RubbleW), [new Keep(RubbleW), new BlowDoor('W'), new Blast("charge_w", 6, 0, 2)], ["enter"]),
        new("rubble_o", 0, Taking(ChargeO, RubbleO), [new Keep(RubbleO), new BlowDoor('O'), new Blast("charge_o", 6, 0, 2)], ["enter"]),
        new("cache", 0, Taking(CacheSpot, Cache), [new Keep(Cache), new Run("the cache's BMU", (_, run, _) => run.Scrap += CacheBmu)], ["enter"]),
        new("side_lore", 0, Taking(LoreSpot, SideLore), [new Keep(SideLore), new Say(Lines.SideLore)], ["enter"]),
        new("side_part", 0, Taking(PartSpot, SidePart), [new Keep(SidePart)], ["enter"]),
        // The generator fed: the hall's lamps come back, the inner door's panel can be hacked.
        new("power", 0, Taking(GeneratorSpot, Powered), [new Keep(Powered), new Run("the power back", (world, run, _) => PowerBack(world, run)),
            new Say(Lines.Power, StoryAudience.Inner, 0)], ["enter"]),
        // The inner door hacked: it opens, the guardian wakes.
        new("inner", 0, new AllOf(new HackDone(InnerTarget), new Not(new Act1.Kept(GuardianDown))), [new OpenDoors("I"), new Run("the guardian wakes", (world, run, director) => Wake(world, run, director)),
            new Say(Lines.Guardian)], ["enter"]),
        new("guardian_down", 0, new GuardianBeaten(), [new Keep(GuardianDown), new Run("the guardian down", (world, run, director) => Down(world, run, director)),
            new Say(Lines.GuardianDown, StoryAudience.Inner, 0)], ["enter"]),
        // Beaten, the guardian gives up the ability it carried (also for one beaten before it carried one).
        new("supercharge", 0, new AllOf(new Act1.Kept(GuardianDown), new Not(new Act1.Kept(Supercharge))), [new Keep(Supercharge)], ["enter"]),
        new("guardian_hacked", 0, new HackDone(GuardianTarget), [new Run("the guardian joins", (world, run, director) => Join(world, run, director)),
            new Say(Lines.GuardianJoins, StoryAudience.Inner, 0)], ["enter"]),
        new("record", 0, Taking(RecordSpot, Record), [new Keep(Record), new Say(Lines.Record), new Say(Lines.RecordL7, StoryAudience.Inner, 0)], ["enter"]),
        new("upgrade", 0, Taking(UpgradeSpot, ScannerUpgrade), [new Keep(ScannerUpgrade), new Say(Lines.Upgrade, StoryAudience.Inner, 0)], ["enter"]),
        new("spider", 0, Taking(SpiderSpot, Spider), [new Keep(Spider), new Say(Lines.Spider, StoryAudience.Inner, 0)], ["enter"]),
        // Out again: act 1 goes on before the entrance (and, the guardian down, the looters who heard the blast wait there).
        new("leave", 0, new Flagged(StoryMarks.Done(ExitSpot)), [new Travel(StoryOptions.Act1, 3, "tomb")], ["enter"]),
    ]);

    /// <summary>
    /// The tomb as the story kept it: dark, the trio's lamps on, the limiter off; what was blown, fed or brought down so
    /// again. Its one checkpoint is the entrance.
    /// </summary>
    internal static void SetUp(GameWorld world, StoryRun run, int checkpoint)
    {
        run.Flags.Add(StoryMarks.SprintFree);
        StoryParts.Dress(world, run);
        foreach (var seat in run.Seats)
        {
            if (world.HeroOf(seat) is { } hero)
                world.SetStoryLamp(hero.Id, true);
        }
        run.Director.SkipTo(checkpoint);
    }

    /// <summary>Each spot whose find is not kept; the doors of what was blown, fed or brought down opened again.</summary>
    private static void Spots(GameWorld world, StoryRun run)
    {
        void Offer(string spot, string kept, float seconds, string? uses = null, float bmu = 0, bool grunt = false)
        {
            if (run.Salvage.Contains(kept))
                run.Flags.Add(StoryMarks.Done(spot));
            else
                run.Field.Spots[spot] = new StorySpot(At(world, spot), seconds, NeedsGrunt: grunt, Loud: uses is not null, Bmu: bmu, Uses: uses);
        }

        Offer(ChargeW, RubbleW, 3, SmallCharge);
        Offer(ChargeO, RubbleO, 3, SmallCharge);
        Offer(CacheSpot, Cache, 2);
        Offer(LoreSpot, SideLore, 2);
        Offer(PartSpot, SidePart, 2);
        Offer(GeneratorSpot, Powered, PowerSeconds, bmu: PowerBmu);
        Offer(RecordSpot, Record, 2);
        Offer(UpgradeSpot, ScannerUpgrade, 2);
        Offer(SpiderSpot, Spider, 4);
        run.Field.Spots[ExitSpot] = new StorySpot(At(world, ExitSpot), 1);
        Workshop.Offer(world, run);
        if (run.Salvage.Contains(RubbleW))
            new BlowDoor('W').Do(world, run, run.Director);
        if (run.Salvage.Contains(RubbleO))
            new BlowDoor('O').Do(world, run, run.Director);
        if (run.Salvage.Contains(Powered))
            PowerBack(world, run);
        if (run.Salvage.Contains(GuardianDown))
        {
            run.Hacks.Done.Add(InnerTarget);
            run.Hacks.Registered.Remove(InnerTarget);
            new OpenDoors("IV", Instant: true).Do(world, run, run.Director);
            // Down and not yet taken into the squad (nor lost): it lies where it fell, switched off, to hack.
            if (!run.Salvage.Contains(GuardianKept) && !run.Salvage.Contains(GuardianLost))
            {
                Wake(world, run, run.Director);
                Down(world, run, run.Director);
            }
        }
        // The vault's finds only once its door is open.
        if (!run.Salvage.Contains(GuardianDown))
        {
            run.Field.Spots.Remove(RecordSpot);
            run.Field.Spots.Remove(UpgradeSpot);
            run.Field.Spots.Remove(SpiderSpot);
        }
    }

    /// <summary>The power back: the hall's lamps on, the inner door's panel open to hack (unless its door is open already).</summary>
    private static void PowerBack(GameWorld world, StoryRun run)
    {
        new Lights("on", "lamps_halle", "lamps_waechter").Do(world, run, run.Director);
        if (!run.Hacks.Done.Contains(InnerTarget) && !run.Salvage.Contains(GuardianDown))
            run.Hacks.Registered[InnerTarget] = (HackKind.Door, At(world, "inner_panel"));
    }

    /// <summary>The guardian wakes in its hall and goes for the Locator; spared below its floor.</summary>
    private static void Wake(GameWorld world, StoryRun run, StoryDirector director)
    {
        run.Hacks.Registered.Remove(InnerTarget);
        new Spawn(GuardianRole, Guardian, ["guardian"], DefCon.Low).Do(world, run, director);
        foreach (var guardian in director.Of(world, GuardianRole))
        {
            run.Spared[guardian.Id] = GuardianFloor;
            if (world.HeroOf(run.Locator) is { } locator)
                world.SendForStory(guardian, new AttackOrder(locator.Id), null);
        }
    }

    /// <summary>Brought down: switched off where it stands (it sees nothing, does nothing, nothing hurts it), its board to hack; the vault opens.</summary>
    private static void Down(GameWorld world, StoryRun run, StoryDirector director)
    {
        foreach (var guardian in director.Of(world, GuardianRole))
        {
            director.Held.Add(guardian.Id);
            world.SetStoryLamp(guardian.Id, false);
            guardian.HitPoints = Math.Min(guardian.HitPoints, GuardianFloor);
            run.Hacks.Registered[GuardianTarget] = (HackKind.Grunt, guardian.Position);
        }
        new OpenDoors("V").Do(world, run, director);
        if (!run.Salvage.Contains(Record))
            run.Field.Spots[RecordSpot] = new StorySpot(At(world, RecordSpot), 2);
        if (!run.Salvage.Contains(ScannerUpgrade))
            run.Field.Spots[UpgradeSpot] = new StorySpot(At(world, UpgradeSpot), 2);
        if (!run.Salvage.Contains(Spider))
            run.Field.Spots[SpiderSpot] = new StorySpot(At(world, SpiderSpot), 4);
    }

    /// <summary>Hacked: its old order overwritten, it rises as a recruit of the squad, kept (it comes again at every checkpoint).</summary>
    private static void Join(GameWorld world, StoryRun run, StoryDirector director)
    {
        foreach (var guardian in director.Of(world, GuardianRole).ToList())
        {
            var (at, facing) = (guardian.Position, guardian.Facing);
            director.Held.Remove(guardian.Id);
            run.Spared.Remove(guardian.Id);
            world.WithdrawForStory(guardian.Id);
            world.AddRecruit(GuardianKept, Guardian, at, facing * 180 / MathF.PI, exact: true);
        }
        director.Cast.Remove(GuardianRole);
        new Keep(GuardianKept).Do(world, run, director);
    }

    /// <summary>A spot's find taken now (one kept before is done from the start, and quiet).</summary>
    private static StoryTrigger Taking(string spot, string find) => new AllOf(new Flagged(StoryMarks.Done(spot)), new Not(new Act1.Kept(find)));

    /// <summary>The guardian brought to its floor (the story spares it there).</summary>
    public sealed record GuardianBeaten : StoryTrigger
    {
        internal override bool Holds(GameWorld world, StoryRun run, StoryDirector director) =>
            director.Of(world, GuardianRole).Any(g => !director.Held.Contains(g.Id) && g.HitPoints <= GuardianFloor);
    }

    /// <summary>A find kept (the view hears <c>kept &lt;find&gt;</c> and saves it at once), where the Locator stands.</summary>
    public sealed record Keep(string Find) : StoryAction
    {
        internal override void Do(GameWorld world, StoryRun run, StoryDirector director)
        {
            if (run.Salvage.Add(Find))
                StoryEvents.Cue(world, $"kept {Find}", world.HeroOf(run.Locator)?.Position ?? default);
        }
    }

    /// <summary>
    /// The objective inside: open the inner door (feed the generator, then hack it), defeat the guardian, then take what the
    /// vault holds, then leave; set anew only when it changes.
    /// </summary>
    public sealed record TombObjective : StoryAction
    {
        internal override void Do(GameWorld world, StoryRun run, StoryDirector director)
        {
            var text = !run.Salvage.Contains(Powered) ? "Get the inner door power: feed the generator with BMU"
                : !run.Salvage.Contains(GuardianDown) && !run.Hacks.Done.Contains(InnerTarget) ? "Hack the inner door"
                : !run.Salvage.Contains(GuardianDown) ? "Defeat the guardian"
                : !run.Salvage.Contains(Record) || !run.Salvage.Contains(ScannerUpgrade) || !run.Salvage.Contains(Spider) ? "Search the vault"
                : "Leave the tomb";
            if (StoryMarks.Objective(run)?.Text != text)
                new Objective(text).Do(world, run, director);
        }
    }
}

public static partial class Then
{
    /// <summary>The story goes on in another chapter (<see cref="StoryRun.Travel"/>): the view starts it as a checkpoint again.</summary>
    public sealed record Travel(string Chapter, int Checkpoint, string? Entry = null) : StoryAction
    {
        internal override void Do(GameWorld world, StoryRun run, StoryDirector director)
        {
            // Back up into act 1 at the rim's checkpoint once it was reached (Act1.BackAt).
            run.Travel = (Chapter, Chapter == StoryOptions.Act1 ? Act1.BackAt(run, Checkpoint) : Checkpoint, Entry);
            StoryEvents.Cue(world, $"travel {Chapter}", world.HeroOf(run.Locator)?.Position ?? default);
        }
    }
}
