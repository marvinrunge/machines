using System.Numerics;
using Machines.Sim.Survival;
using Machines.Sim.World;
using static Machines.Sim.Story.Then;
using static Machines.Sim.Story.When;

namespace Machines.Sim.Story;

// Act 1's secret, for the curious (docs/STORY.md, Akt 1 im Detail, "Die verschüttete Kapsel"; user 2026-12-01: "was nur
// Spieler finden, die wirklich sich Mühe gegeben haben und entdeckungsfreudig sind"): the old walker's core. The graveyard's
// old computer gives the walker's blueprint, but a blueprint is nothing without its core, and the walker's lies in a capsule
// of the first seeding that the storm drove off course, buried in the sand by a rock spire east below the mesa, far from
// every goal. Nothing marks it: only the scanner's pulse (J) hears it, faintly from afar (a pale notch on the tracker's rim,
// Act1.CapsuleFaint) and clearly from close by, where its spot shows. A Grunt digs it out. The old probe at the canyon's end
// says roughly where it lies. With the core and the blueprint both kept the walker is the trio's to build later
// (WalkerReady), when the story has a factory: something strong found early that the original never had, to look forward to.
public static partial class Act1
{
    /// <summary>The old walker's core: bigger than an old Grunt's, the firmware of the first generation's heaviest machine.</summary>
    public const string WalkerCore = "core:walker_proto";

    /// <summary>The old walker's blueprint, from the graveyard's old computer (<see cref="OldBlueprints"/>).</summary>
    public const string WalkerBlueprint = BlueprintKind + "walker_proto";

    /// <summary>
    /// The buried capsule, metres: in the lee of the rock spire east below the mesa (tools/planet-maker/wrackoede.py, SPIRES:
    /// 930, 650 on the plan), near the map's eastern edge; its spot's name, and how long a Grunt digs.
    /// </summary>
    public static readonly Vector2 Capsule = new(2850, 1992);

    public const string CapsuleSpot = "walker_capsule";

    public const float DigSeconds = 6;

    /// <summary>How far off the scanner's pulse hears the capsule at all (a pale notch on the tracker's rim), metres.</summary>
    public const float CapsuleFaint = 400;

    /// <summary>
    /// The capsule heard clearly (a pulse close enough), its spot open to dig; and the tick of the Locator's last pulse that was
    /// listened to (a counter of the director's).
    /// </summary>
    public const string CapsuleHeard = "capsule_heard", CapsulePulse = "capsule_pulse";

    /// <summary>
    /// The old probe at the canyon's end, its casing broken (an old Locator's model): its spot's name, and its log as the story
    /// keeps it once read (worn by nobody).
    /// </summary>
    public static readonly Vector2 Probe = new(882, 456);

    public const string ProbeSpot = "walker_probe";

    public const string ProbeLog = "lore:walker_probe";

    /// <summary>The capsule's and the probe's lines.</summary>
    public static class CapsuleLines
    {
        /// <summary>The walker's blueprint without its core: L-7 wants it, Bob tells it to locate it, L-7 balks, Ike shrugs.</summary>
        public const string Missing = "A1_L7_WALKER_MISSING", BobLocate = "A1_BOB_LOCATE", WholePlanet = "A1_L7_WHOLE_PLANET", IkeSoBeIt = "A1_IKE_SO_BE_IT";

        /// <summary>A pulse hears the capsule from afar, or close by.</summary>
        public const string Faint = "A1_L7_CAPSULE_FAINT", Heard = "A1_L7_CAPSULE_HEARD";

        /// <summary>The capsule dug out: the walker's core. Both it and the blueprint kept: the walker is the trio's to build one day.</summary>
        public const string Core = "A1_L7_WALKER_CORE", Ready = "A1_L7_WALKER_READY";

        /// <summary>The probe's log (the HUD's), and L-7 on it.</summary>
        public const string ProbeLog = "A1_HUD_PROBE", Probe = "A1_L7_PROBE";
    }

    /// <summary>
    /// Whether the old walker is the trio's to build once the story has a factory: its blueprint from the graveyard's computer
    /// and its core from the buried capsule, both kept.
    /// </summary>
    public static bool WalkerReady(StoryRun run) => run.Salvage.Contains(WalkerBlueprint) && run.Salvage.Contains(WalkerCore);

    private static IEnumerable<StoryBeat> CapsuleBeats =>
    [
        new("capsule", Open, new Always(), [new Run("the probe and the capsule", (_, run, _) => CapsuleSpots(run))], ["explore"]),
        // Every pulse of the Locator's is listened to, while the core is not kept.
        new("capsule_listen", Open, new Not(new Kept(WalkerCore)), [new Run("the capsule listened for", (world, run, director) => Listen(world, run, director))],
            ["capsule"], Repeat: true, Every: 0.25f),
        new("capsule_faint", Open, new AllOf(new Flagged(CapsuleFaintFlag), new Not(new Flagged(CapsuleHeard))), [new Say(CapsuleLines.Faint, StoryAudience.Inner, 0)],
            ["capsule"]),
        new("capsule_heard", Open, new Flagged(CapsuleHeard), [new Say(CapsuleLines.Heard, StoryAudience.Inner, 0)], ["capsule"]),
        new("capsule_dug", Open, Taking(CapsuleSpot, WalkerCore), [new Keep(WalkerCore, Capsule), new Say(CapsuleLines.Core, StoryAudience.Inner, 0)], ["capsule"]),
        // The probe's log read: roughly where the capsule lies.
        new("probe", Open, Taking(ProbeSpot, ProbeLog), [new Keep(ProbeLog, Probe), new Say(CapsuleLines.ProbeLog), new Say(CapsuleLines.Probe, StoryAudience.Inner, 0)],
            ["capsule"]),
        // The walker's blueprint downloaded at the graveyard's computer without its core: the push to scan the whole planet.
        new("walker_missing", Open, new AllOf(new Since("computer", 4), new Not(new Kept(WalkerCore))), [
            new Say(CapsuleLines.Missing, StoryAudience.Inner, 0),
            new Say(CapsuleLines.BobLocate, StoryAudience.Companion, 2),
            new Say(CapsuleLines.WholePlanet, StoryAudience.Inner, 0),
            new Say(CapsuleLines.IkeSoBeIt, StoryAudience.Companion, 1),
        ], ["computer"]),
        // Both kept now, in whichever order (kept both before: said before, and quiet).
        new("walker_ready", Open, new AllOf(new WalkerFound(), new AnyOf(new Fired("capsule_dug"), new Fired("computer"))), [
            new Cue("walker ready"),
            new Say(CapsuleLines.Ready, StoryAudience.Inner, 0),
        ], ["capsule"]),
    ];

    /// <summary>A pulse heard the capsule from afar (set once; the view's pale notch follows each pulse on its own).</summary>
    public const string CapsuleFaintFlag = "capsule_faint";

    /// <summary>
    /// The probe's spot unless its log is kept; the capsule's spot only once a pulse has heard it clearly, unless its core is
    /// kept (both done from the start then).
    /// </summary>
    private static void CapsuleSpots(StoryRun run)
    {
        if (run.Salvage.Contains(ProbeLog))
            run.Flags.Add(StoryMarks.Done(ProbeSpot));
        else
            run.Field.Spots[ProbeSpot] = new StorySpot(Probe, FragmentSeconds);
        if (run.Salvage.Contains(WalkerCore))
            run.Flags.Add(StoryMarks.Done(CapsuleSpot));
    }

    /// <summary>
    /// The capsule listened for: each pulse of the Locator's not listened to yet, sent out within its scanner's reach of the
    /// capsule, hears it clearly (its spot opens, a Grunt to dig); one within <see cref="CapsuleFaint"/> only faintly.
    /// </summary>
    private static void Listen(GameWorld world, StoryRun run, StoryDirector director)
    {
        if (world.Wired?.Heroes.GetValueOrDefault(run.Locator) is not { } state || float.IsNegativeInfinity(state.LocateReadyAt)
            || world.HeroOf(run.Locator) is not { IsDead: false } locator)
            return;
        var pulse = (int)MathF.Round((state.LocateReadyAt - WiredBalance.LocateCooldown) * GameWorld.TicksPerSecond);
        if (director.Counters.TryGetValue(CapsulePulse, out var heard) && heard >= pulse)
            return;
        director.Counters[CapsulePulse] = pulse;
        // Where it went out: the Locator has moved a quarter of a second at most since.
        var distance = Vector2.Distance(locator.Position, Capsule);
        if (distance <= world.ScannerReach(locator))
        {
            if (run.Flags.Add(CapsuleHeard))
                run.Field.Spots[CapsuleSpot] = new StorySpot(Capsule, DigSeconds, NeedsGrunt: true, Loud: true);
            StoryEvents.Cue(world, "capsule heard", Capsule);
        }
        else if (distance <= CapsuleFaint)
        {
            run.Flags.Add(CapsuleFaintFlag);
            StoryEvents.Cue(world, "capsule faint", Capsule);
        }
    }

    /// <summary>The old walker's blueprint and core both kept (<see cref="WalkerReady"/>).</summary>
    public sealed record WalkerFound : StoryTrigger
    {
        internal override bool Holds(GameWorld world, StoryRun run, StoryDirector director) => WalkerReady(run);
    }

    /// <summary>A beat has fired in this run.</summary>
    public sealed record Fired(string Beat) : StoryTrigger
    {
        internal override bool Holds(GameWorld world, StoryRun run, StoryDirector director) => director.Fired.ContainsKey(Beat);
    }
}
