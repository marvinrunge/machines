using System.Numerics;
using Machines.Sim.World;
using static Machines.Sim.Story.Then;
using static Machines.Sim.Story.When;

namespace Machines.Sim.Story;

// Act 1's wreck (docs/STORY.md, Akt 1 im Detail): the mothership lies broken in its crater, and one way leads down to it, cut
// through the crater's south rim to the floor south-east of the stern (tools/planet-maker/wrackoede.py, CRATER_WAY and
// STERN_FIELD; the rest of the crater stays closed). Reaching its top is checkpoint 4. The stern field is the act's one goal
// that matters, and it is stormed, not sneaked (user 2026-12-01: "das Schleichen brauchen wir dann am Wrack nicht"): six of
// the survivors guard it, a heavy Grunt 3 by the hole in the stern among them, their searchlights only a sight by day; they
// see the trio as any machine by day does and fight. By the hole in the stern that the Schlepper's drag marks lead into
// (act 2's boss) stands the console with the first blueprint, the Dozer's: the Locator starts its download, and while it
// runs (DownloadSeconds, only with the Locator by the console) the field must be held, against the guards and two waves
// out of the stern (the first one does not hear the alarm once the radio mast is hacked). Downloaded, the wreck is done.
// On the field lie two more finds to take: an electric charge and a Grunt 3 chassis.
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

    /// <summary>
    /// A guard of the stern field (or a roamer): its role, what it is, its round (places as "x,y"), and the place of its
    /// round it is set down at (two guards share a round, set down apart).
    /// </summary>
    public sealed record Guard(string Role, StoryUnit Unit, string Round, IReadOnlyList<string> Places, int From = 0);

    private static readonly IReadOnlyList<string> WestRound = ["2262,1052", "2265,1100", "2295,1108", "2290,1058"],
        EastRound = ["2318,1040", "2352,1060", "2350,1098", "2322,1096"];

    /// <summary>
    /// The survivors' guards on the stern field, each with a searchlight: a Grunt 2 and a Grunt 1 round the field's west side
    /// by the console and the way's foot, a Grunt 1 and a Grunt 2 round its east side by the charge and the chassis, a Grunt 1
    /// to and fro across its middle, and a heavy Grunt 3 by the hole in the stern, before the console. Battered machines of
    /// the ship, armed with Bolters, as the trio's Grunts are.
    /// </summary>
    public static readonly IReadOnlyList<Guard> Guards =
    [
        new("guard_west", new StoryUnit("AGGRESSOR", "GRUNT", 2, "L_BOLTER"), "wreck_west", WestRound),
        new("guard_west_b", new StoryUnit("AGGRESSOR", "GRUNT", 1, "R_BOLTER"), "wreck_west", WestRound, 2),
        new("guard_east", new StoryUnit("AGGRESSOR", "GRUNT", 1, "R_BOLTER"), "wreck_east", EastRound),
        new("guard_east_b", new StoryUnit("AGGRESSOR", "GRUNT", 2, "L_BOLTER"), "wreck_east", EastRound, 2),
        new("guard_middle", new StoryUnit("AGGRESSOR", "GRUNT", 1, "R_BOLTER"), "wreck_middle", ["2300,1118", "2306,1050"]),
        new("guard_hole", new StoryUnit("AGGRESSOR", "GRUNT", 3, "LR_HEAVY_BOLTER1_X2"), "wreck_hole", ["2258,1062", "2262,1088"]),
    ];

    /// <summary>
    /// The flag set while the Dozer's blueprint downloads at its console, the counter of its ticks done (with the Locator by
    /// the console), and the tick it was last counted at.
    /// </summary>
    public const string Downloading = "downloading", DownloadCount = "download", DownloadLast = "download_last";

    /// <summary>How long the download takes, seconds of the Locator by the console, and how near the console that is, metres.</summary>
    public const float DownloadSeconds = 45, DownloadReach = 25;

    /// <summary>Where the Dozer's blueprint downloads: the console thrown out of the stern.</summary>
    public static Vector2 DownloadConsole => SternFinds.First(f => f.Name == BlueprintSpot).At;

    /// <summary>
    /// Whether the Locator is up and too far from the console for the download (further than <see cref="DownloadReach"/>):
    /// it waits then until the Locator is back. The view's ring round the console goes by it too.
    /// </summary>
    public static bool TooFarToDownload(GameWorld world, StoryRun run) =>
        world.HeroOf(run.Locator) is { IsDead: false } locator && Vector2.Distance(locator.Position, DownloadConsole) > DownloadReach;

    /// <summary>
    /// What the download's objective says (English, the HUD translates each step of both): how far it is, in tens of per
    /// cent, and that the Locator has to stay by the console; with the Locator too far off, that it is interrupted and why,
    /// the figure standing still. Until the play test of 2026-12-12 (A1-11) it read "Hold the stern field: download N %"
    /// wherever the Locator was, and the tester drove off after the guards without seeing that the download waited.
    /// </summary>
    public static string DownloadText(int percent, bool tooFar) => tooFar
        ? $"Download interrupted: too far away ({percent} %)"
        : $"Stay near the console: download {percent} %";

    /// <summary>The waves out of the stern while the blueprint downloads: when (seconds into it), and what comes.</summary>
    public sealed record Wave(string Role, float At, IReadOnlyList<StoryUnit> Units);

    public static readonly IReadOnlyList<Wave> Waves =
    [
        new("wave_alarm", 0, [new("AGGRESSOR", "GRUNT", 1, "R_BOLTER"), new("AGGRESSOR", "GRUNT", 1, "R_BOLTER"), new("AGGRESSOR", "GRUNT", 2, "L_BOLTER")]),
        new("wave_late", 20, [new("AGGRESSOR", "GRUNT", 2, "L_BOLTER"), new("AGGRESSOR", "GRUNT", 3, "LR_HEAVY_BOLTER1_X2"), new("AGGRESSOR", "GRUNT", 1, "R_BOLTER")]),
    ];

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

    /// <summary>The stern field's finds: the console with the Dozer's blueprint by the hole in the stern (its download begun), an electric charge, a Grunt 3 chassis.</summary>
    public static readonly IReadOnlyList<SternFind> SternFinds =
    [
        new(BlueprintSpot, new(2250, 1074), Blueprint, 3),
        new("stern_charge", new(2342, 1102), StoryParts.Weapon("ELECTRIC_CHARGE"), 3),
        new("stern_chassis", new(2334, 1042), StoryParts.Chassis("grunt3"), 4),
    ];

    /// <summary>The rounds of the stern field's guards, the roamers (<see cref="Roamers"/>) and the night watch, for <see cref="StoryStealth.Rounds"/>.</summary>
    public static IEnumerable<KeyValuePair<string, IReadOnlyList<string>>> GuardRounds =>
        Guards.Concat(Roamers).Concat(NightPatrols).DistinctBy(g => g.Round).Select(g => KeyValuePair.Create(g.Round, g.Places));

    /// <summary>Whether a point lies in the crater (within its rim's crest).</summary>
    public static bool InCrater(Vector2 at) => Vector2.Distance(at, Crater) < CraterRadius;

    /// <summary>Whether a machine is a guard of the stern field in this run.</summary>
    public static bool IsGuard(StoryRun run, int id) =>
        run.Options.Chapter == StoryOptions.Act1 && Guards.Any(g => run.Director.Cast.TryGetValue(g.Role, out var ids) && ids.Contains(id));

    /// <summary>The wreck's beats.</summary>
    private static StoryBeat[] WreckBeats =>
    [
        // The guards on their rounds, searchlights on; the field's finds not yet kept.
        new("wreck_guards", Open, new Always(), [
            .. Guards.SelectMany(g => (StoryAction[])[
                new Run("a guard set down", (world, run, director) => new Spawn(g.Role, g.Unit, NotBeaten(run, g.Role, [g.Places[g.From]])).Do(world, run, director)),
                new Lamp(g.Role, true), new Round(g.Role, g.Round, g.From, Now: true)]),
            new Run("the stern's finds", (_, run, _) => SternSpots(run)),
        ], ["explore"]),
        // The top of the way: checkpoint 4, the first time; Ike's remark looking down (and L-7's, with no old Grunt woken).
        new("rim", 3, new Near(At(WayTop), RimReach), [new Checkpoint(4), new Run("the rim noted", (_, run, _) => run.Salvage.Add(RimReached)),
            new Cue("rim"), new Cue("hint creep")], ["explore"]),
        new("rim_remark", 3, new Since("rim", 1.5f), [new RimRemark()], ["rim"]),
        new("guards_home", Open, new Always(), [new Run("the guards keep to the field", (world, run, director) => GuardsHome(world, run, director))],
            ["wreck_guards"], Repeat: true, Every: 1),
        .. SternFinds.Select(f => new StoryBeat("take_" + f.Name, Open, Taking(f.Name, f.Kept), Taken(f), ["wreck_guards"])),
        // The download, while the Locator stays by the console; the waves out of the stern as it runs.
        new("download", Open, new Flagged(Downloading), [new Run("the download", (world, run, director) => DownloadStep(world, run, director))],
            ["wreck_guards"], Repeat: true, Every: 0.5f),
        .. Waves.Select(w => new StoryBeat(w.Role, Open, new AllOf(new Flagged(Downloading), new Since("take_" + BlueprintSpot, w.At)),
            [new Run("a wave out of the stern", (world, run, director) => SendWave(world, run, director, w))], ["take_" + BlueprintSpot])),
        new("wreck", Open, new AllOf(new WreckFound(), new Not(new Flagged(WreckDone))), [new Flag(WreckDone), new Cue("goal wreck"), new GoalsObjective()], ["explore"]),
    ];

    /// <summary>
    /// What taking a find does: it is kept; the console's download begins instead (the alarm goes, the guards come for the
    /// Locator; the radio mast hacked, L-7 jams the survivors' radio).
    /// </summary>
    private static IReadOnlyList<StoryAction> Taken(SternFind find) => find.Name == BlueprintSpot
        ? [new Flag(Downloading), new Cue("download on"), new Say(Lines.Download, StoryAudience.Inner, 0),
            new Run("the alarm", (world, run, director) => Alarm(world, run, director))]
        : [new Keep(find.Kept, find.At)];

    /// <summary>The alarm: every guard of the field comes for the Locator; with the radio mast hacked L-7 jams the survivors' radio.</summary>
    private static void Alarm(GameWorld world, StoryRun run, StoryDirector director)
    {
        if (run.Flags.Contains(MastDone))
            new Say(Lines.Jammed, StoryAudience.Inner, 0).Do(world, run, director);
        if (world.HeroOf(run.Locator) is not { } locator)
            return;
        foreach (var machine in Guards.SelectMany(g => director.Of(world, g.Role)))
            world.SendForStory(machine, new AttackOrder(locator.Id), null);
    }

    /// <summary>
    /// A wave out of the hole in the stern, sent at the Locator; the first one does not come while the survivors' radio is
    /// jammed (the radio mast hacked).
    /// </summary>
    private static void SendWave(GameWorld world, StoryRun run, StoryDirector director, Wave wave)
    {
        if (wave.At == 0 && run.Flags.Contains(MastDone))
            return;
        if (wave.At > 0)
            new Say(Lines.Reinforcements, StoryAudience.Companion, 1).Do(world, run, director);
        if (!director.Cast.TryGetValue(wave.Role, out var ids))
            director.Cast[wave.Role] = ids = [];
        var target = world.HeroOf(run.Locator);
        foreach (var unit in wave.Units)
        {
            var machine = world.SpawnForStory(run.Options.Ship, SternHole + new Vector2(14, 0), unit);
            machine.DefCon = DefCon.Low;
            ids.Add(machine.Id);
            if (target is not null)
                world.SendForStory(machine, new AttackOrder(target.Id), null);
        }
        StoryEvents.Cue(world, "wave " + wave.Role, SternHole);
    }

    /// <summary>
    /// A step of the download (about every half second): the ticks since the last step count while the Locator stands by
    /// the console and up; the objective says how far it is in tens of per cent, or that it waits for the Locator to come
    /// back (<see cref="DownloadText"/>); done, the blueprint is kept and announced, and L-7 says what it is.
    /// </summary>
    private static void DownloadStep(GameWorld world, StoryRun run, StoryDirector director)
    {
        var console = SternFinds.First(f => f.Name == BlueprintSpot);
        var now = (int)world.Tick;
        var since = now - director.Counters.GetValueOrDefault(DownloadLast, now);
        director.Counters[DownloadLast] = now;
        var tooFar = TooFarToDownload(world, run);
        if (!tooFar && world.HeroOf(run.Locator) is { IsDead: false } && !run.Flags.Contains(StoryMarks.L7Down))
            director.Counters[DownloadCount] = director.Counters.GetValueOrDefault(DownloadCount) + since;
        var share = Math.Min(1, director.Counters.GetValueOrDefault(DownloadCount) / (DownloadSeconds * GameWorld.TicksPerSecond));
        if (share < 1)
        {
            var text = DownloadText((int)(share * 10) * 10, tooFar);
            if (StoryMarks.Objective(run)?.Text != text)
                new Objective(text, At(console.At)).Do(world, run, director);
            return;
        }
        run.Flags.Remove(Downloading);
        new Keep(console.Kept, console.At).Do(world, run, director);
        StoryEvents.Cue(world, "blueprint dozer1", console.At);
        new Say(Lines.Blueprint, StoryAudience.Inner, 0).Do(world, run, director);
    }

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

    /// <summary>
    /// A guard that hunted or searched too far from the field (up the way, out of the crater) gives up: calm again, back on
    /// its round. So the trio can always get away up the way to mend and come again, and the rim stays safe.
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

    /// <summary>The Dozer's blueprint is kept: the wreck is done.</summary>
    public sealed record WreckFound : StoryTrigger
    {
        internal override bool Holds(GameWorld world, StoryRun run, StoryDirector director) => Found(run, WreckDone);
    }

    /// <summary>
    /// Ike looking down from the top of the way: the backup is down there (the mast hacked first), or who is; with no old
    /// Grunt in the squad, L-7 sees the field is too much for three.
    /// </summary>
    public sealed record RimRemark : StoryAction
    {
        internal override void Do(GameWorld world, StoryRun run, StoryDirector director)
        {
            new Say(run.Flags.Contains(MastDone) ? Lines.IkeBackup : Lines.IkeWreck, StoryAudience.Companion, 1).Do(world, run, director);
            if (!world.Recruits().Any())
                new Say(Lines.TooMany, StoryAudience.Inner, 0).Do(world, run, director);
        }
    }
}
