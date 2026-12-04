using System.Numerics;
using Machines.Import.Model;
using Machines.Sim.World;
using static Machines.Sim.Story.Then;
using static Machines.Sim.Story.When;

namespace Machines.Sim.Story;

// Section 2, Schleichen (plan stufe7 §4, package S; design-stealth): the dark decks past the Thresher. His steps a deck away,
// the window at the niche (the book's), deck A's lane and its round, the Locator by the ducts and the Grunts the long way,
// deck B's island round, his guard at door H, the pipes' lure, the hack and H slammed behind the trio.
public static partial class Prologue
{
    /// <summary>How near the niche the Locator must come in R0 for Bob to call it, metres (R0 east of x 60).</summary>
    public const float NicheCall = 32;

    /// <summary>Where the Thresher's beam rests at the window: on the niche's mouth, Ike's tail (degrees from where he stands, <see cref="InCorridor"/>).</summary>
    public const float NicheLook = 160;

    /// <summary>
    /// Where he stands at the window: in the first corridor itself (R0), through door D, some 15 m from the niche (user
    /// 2026-12-04: "der Thresher soll auch in den ersten Gang kommen, da wo man sich in der Bucht versteckt"), beyond his eye's
    /// 9 m but with his beam on the niche; first he looks along the corridor towards the bays.
    /// </summary>
    public const string InCorridor = "108,74";

    /// <summary>His first look at the window, along the corridor and into the niche's mouth (degrees).</summary>
    public const float CorridorLook = 150;

    /// <summary>The hold on deck A's lane he walks to after the trio wakes, and where he is set down first.</summary>
    public const string ThresherHold = "160,52", ThresherSetDown = "232,52";

    /// <summary>Where he rushes as H opens: before the door, at the end of his reach.</summary>
    public const string BeforeH = "192,184";

    /// <summary>The window's beats: played once a save; a chapter started again from checkpoint 1 has him on his round at once.</summary>
    public static readonly IReadOnlyList<string> Window = ["niche", "lamp_off", "first_look", "window", "window_rest", "window_off", "quiet"];

    /// <summary>
    /// Section 2's beats, from the Thresher's first steps to the antechamber (<see cref="Script"/> joins them in order). Spans
    /// follow the checkpoints 2–5 (Schacht, Schaltraum, Deck B, Wache): a beat before a checkpoint has that checkpoint's span
    /// minus one, so a chapter started there counts it fired.
    /// </summary>
    private static StoryBeat[] Section2 =>
    [
        new("steps", 1, new Since("grunts_awake", 5), [new CueCast("steps", ThresherRole), new Say(Lines.IkeSteps, Bark, 1), new Cue("hint creep")]),

        // The window (design-stealth §5.2, the book's niche): Bob calls it, the Grunts hide, his beam comes through D and rests
        // on the niche's mouth far too long, and he walks on east.
        new("niche", 1, new AnyOf(new Near("niche_l7", NicheCall), new Since("grunts_awake", 45)), [new Say(Lines.BobNiche, Bark, 2),
            new Objective("Hide in the alcove", "niche_l7"), new SneakTo(1, "niche_ike"), new SneakTo(2, "niche_bob")], After: ["grunts_awake"]),
        new("lamp_off", 1, new AllOf(new Since("niche", 0), new LampLit()), [new Cue("hint lamp_off")], After: ["niche"]),
        // He comes through door D into the first corridor, stands before the niche and lights it, then turns back.
        new("first_look", 1, new AnyOf(new InZone("A2"), new Since("niche", 20)), [new OpenDoors("D"),
            // Door D is a Grunt's, 8 m: for this once he finds his way as a Grunt does (Machine.NavSize), and squeezes through.
            new Run("he squeezes through D", (world, _, director) => { foreach (var t in director.Of(world, ThresherRole)) t.NavSize = 1; }),
            new MoveTo(ThresherRole, InCorridor)], After: ["niche"]),
        new("window", 1, new CastAt(ThresherRole, InCorridor, 3), [new Look(ThresherRole, CorridorLook, 5), new Cue("window", InCorridor)], After: ["first_look"]),
        new("window_rest", 1, new Since("window", 5), [new Look(ThresherRole, NicheLook, 4)]),
        new("window_off", 1, new Since("window_rest", 4), [new Round(ThresherRole, "a", 1, Now: true), new SneakTo(1, null), new SneakTo(2, null)]),
        // Out through D again, back on deck A: his own size again.
        new("out_of_corridor", 1, new Check("he is back on deck A", (world, run) => run.Director.Of(world, ThresherRole).All(t => t.Position.X > 124)),
            [new Run("his size again", (world, _, director) => { foreach (var t in director.Of(world, ThresherRole)) t.NavSize = null; })], After: ["window_off"]),
        new("quiet", 1, new Since("window_off", 3), [new Say(Lines.IkeQuiet, Bark, 1), new Say(Lines.BobQuiet, Bark, 2),
            new Objective("Cross deck A", "enter_deckA"), new Cue("hint lane")]),

        new("deck_a", 1, new InZone("R4", StoryWho.AnyHero), [new Say(Lines.Deck1),
            new Objective("Crawl through the ducts to the switch room", "hack_s"), new Cue("hint pulse")]),
        new("leitstand", 1, new InZone("A1"), [new Cue("hint shadow")]),
        new("grate", 1, new AllOf(new InZone("A1"), new CastNear(ThresherRole, "patrol_a_1", 10)), [new Say(Lines.L7Grate, StoryAudience.Inner, 0)]),
        new("round_a", 1, new AnyOf(new RoundDone(ThresherRole, "a"), new Since("deck_a", 100)), [new Say(Lines.BobRoundA, Bark, 2)], After: ["window_off"]),
        new("still", 1, new AllOf(new InSection(2), new ThreatWithin(30), new Quiet(StorySight.ShadowStill)), [new Say(Lines.L7Still, StoryAudience.Inner, 0),
            new Cue("fan down")], After: ["window_off"]),
        new("duct", 1, new InZone("V1am"), [new Cue("hint duct")]),
        // The scare Grunt at n5 glares up as the Locator comes along the Graben to V1a's new mouth beside it.
        new("scare_grunt2", 1, new AllOf(new InZone("graben"), new Near("scare_grunt2", ScareReach)), [new CueCast("scare wake", ScareRole),
            new Lamp(ScareRole, true)]),
        new("scare_dark", 1, new Since("scare_grunt2", 1.5f), [new Lamp(ScareRole, null)]),
        // Checkpoint 2, Schacht: the Locator in the duct (no Grunt lying down); he takes up the ring of both decks, the Grunts
        // go the long way to the E-Nische.
        new("schacht", 1, new AllOf(new AnyOf(new InZone("V1am"), new InZone("V1aw"), new InZone("V1a")), new AllUp()), [new Checkpoint(2),
            new Round(ThresherRole, "ring"), new SneakTo(1, "hide_e"), new SneakTo(2, "ENi")]),

        new("dust", 2, new InZone("dust_fall"), [new Cue("scare dust", "dust_fall")]),
        new("false_alarm", 2, new AllOf(new InZone("R5"), new CastNear(ThresherRole, "false_alarm_stack", FalseAlarmReach)),
            [new HarmProp(StackTag1), new HarmProp(StackTag2), new Cue("scare crates", "false_alarm_stack")]),
        // With the fuse in (Prologue.Section2Fuse.cs); without it L-7 finds the panel dead and goes to the store for one.
        new("switch_room", 2, new AllOf(new InZone("R7"), new Flagged(FuseIn)), [new Objective("Open the service passage for the Grunts", "hack_s")]),
        new("passage", 2, new HackDone("hack_s"), [new OpenDoors("E"), new Objective("Meet on deck B and open the blast door", "hack_h"),
            new SneakTo(1, "cp1b_ike"), new SneakTo(2, "cp1b_bob")]),
        new("schaltraum", 2, new AllOf(new HackDone("hack_s"), new AllUp()), [new Checkpoint(3)]),

        // The noise terminal: F rattles three times and draws him to the west side.
        new("noise_f", 3, new HackDone("hack_noise"), [new Lure("lure_f", 2.5f)]),
        new("ring_b", 3, new AnyOf(new InZone("V1c"), new InZone("S", StoryWho.AnyCompanion)), [new Round(ThresherRole, "b")], After: ["passage"]),
        new("found", 3, new InZone("R6"), [new Cue("scare found"), new Say(Lines.Found)], After: ["passage"]),
        // Checkpoint 4, Deck B: the Locator out of V1c; the Grunts follow it again, the sneaking way.
        new("deck_b", 3, new AllOf(new InZone("R6"), new AllUp()), [new Checkpoint(4), new SneakTo(1, null), new SneakTo(2, null)], After: ["passage"]),

        new("retreat", 4, new AllOf(new InZone("R6"), new CastNear(ThresherRole, "patrol_b_3", 14)), [new Say(Lines.BobRetreat, Bark, 2)], After: ["deck_b"]),
        new("door_h", 4, new CastAt(ThresherRole, "patrol_b_2"), [new Say(Lines.BobDoorH, Bark, 2)], After: ["deck_b"]),
        // Checkpoint 5, Wache: all three in the Nordgang (or the Locator, 150 s after deck B, one round b at the 0.16 pace); he goes to guard H.
        new("guard", 4, new AllOf(new AnyOf(new InZone("nordgang", StoryWho.Everyone), new AllOf(new InZone("nordgang"), new Since("deck_b", 150))), new AllUp()),
            [new Checkpoint(5), new Guard(ThresherRole, "guard_h"), new SneakTo(1, "wait_w"), new SneakTo(2, "wait_o")], After: ["deck_b"]),

        new("offer", 5, new Near("wait_c", 5), [new Say(Lines.BobBangOffer, Bark, 2), new Cue("hint lure"), new Cue("hint pipe")], After: ["guard"]),
        new("ike_bang", 5, new Banged("valve_w"), [new Say(Lines.IkeBang, Bark, 1)], After: ["guard"]),
        new("bob_bang", 5, new Banged("valve_o"), [new Say(Lines.BobBang, Bark, 2)], After: ["guard"]),
        // The Locator waits a minute without ordering: Bob bangs on his own.
        new("auto_bang", 5, new AllOf(new Since("offer", 60), new Not(new Banged("valve_o")), new Not(new HackDone("hack_h"))), [new BangBy(2, "valve_o")]),
        // He comes back before the hack is done: Bob asks, Ike bangs the other valve.
        new("again", 5, new AllOf(new Since("bob_bang", 20), new Not(new Searching(ThresherRole)), new Not(new HackDone("hack_h"))),
            [new Say(Lines.BobAgain, Bark, 2), new BangBy(1, "valve_w")]),

        // "Das Plötzliche": H shrieks open, he gallops to it, the trio is in before him and H slams.
        new("blast_door", 5, new HackDone("hack_h"), [new OpenDoors("H"), new AutoDoors("I"), new Rush(ThresherRole, BeforeH), new Say(Lines.IkeIn, Bark, 1),
            new Cue("door h shriek", "190,210"), new SneakTo(1, null), new SneakTo(2, null), new Objective("Get into the antechamber", "R8")]),
        // H slams once the whole trio is past it, in the antechamber or already in the core: the Locator goes straight on to the
        // console, and the Grunts come in later (one sent to bang a valve waits where it was until the core's beat sends it to
        // its barricade), so the three hardly ever stood in R8 at once and H stayed open, the stealth on. Until H is shut the
        // trio is out of his sight: he stands at BeforeH looking along the open H and I into the lit antechamber and core, and
        // a Grunt walking in past him turned his beam on it and through both doors onto the Locator at the console, 64 m off.
        new("antechamber", 5, new InZone("R8"), [new Checkpoint(6), new Section(3), new Objective("Hack the main computer", "hack_core"),
            new CloseDoors("H", "R8,R9"), new LockDoors("H"), new Unseen(0, true), new Unseen(1, true), new Unseen(2, true)], After: ["blast_door"]),
        new("h_shut", 5, new AllOf(new Since("antechamber", 0), new DoorShut('H')), [new Flag(StoryMarks.Stealth, false), new Cue("door h slam", "190,210"),
            new Unseen(0, false), new Unseen(1, false), new Unseen(2, false)]),
        new("knock", 5, new Since("h_shut", 2), [new Say(Lines.IkeKnock, Bark, 1)]),

        // The fuse from the store and door H coupled to his post: his way crossed twice.
        .. FuseBeats,

        // A Grunt down in the dark: the Locator learns to put it back together (the workshop still teaches it, C10).
        new("assemble", 1, new AllOf(new InSection(2), new AnyDown()), [new Cue("hint assemble")]),
    ];

    /// <summary>The Thresher set down on deck A as the trio wakes: a deck away, walking towards his hold on the lane; section 2's stealth on.</summary>
    private static StoryAction[] ThresherOnPatrol =>
    [
        new Flag(StoryMarks.Stealth),
        new Spawn(ThresherRole, Thresher, [ThresherSetDown], Hunters),
        new MoveTo(ThresherRole, ThresherHold),
    ];

    /// <summary>The dark rows: switched-off machines in the clamps of both decks, and the one on deck A that wakes for a moment.</summary>
    private static StoryAction[] Rows =>
    [
        // Gaps the Grunts need (design-stealth §2.1, §2.3): n2, n3 and n5's Builder (the scare Grunt hangs there), B4 and B5 are empty;
        // the Tech Boy moved from B7 to B3 (in B6 it narrowed the way from the crawl way to wait_c so the Locator stuck there).
        new Spawn(RowRole, Grunt2, ["clampA_s1", "clampA_s4", "clampA_s6", "clampA_n6"], Inert: true),
        new Spawn(RowRole, Grunt3, ["clampA_s2", "clampA_n7", "clampB_2", "clampB_8"], Inert: true),
        new Spawn(RowRole, Reaper2, ["clampA_s5", "clampA_n1"], Inert: true),
        new Spawn(RowRole, Builder, ["clampA_s8"], Inert: true),
        // The cast's rows (docs/STORY.md, Besetzung): Grunts, Reapers, Builders and Engineers (the Tech Boy), nothing else.
        new Spawn(RowRole, TechBoy, ["clampA_s7", "clampA_n8", "clampB_3"], Inert: true),
        new Spawn(ScareRole, Grunt2, ["scare_grunt2"], Inert: true),
    ];

    /// <summary>
    /// Section 2's part of a checkpoint's set-up: the dark rows everywhere; the Thresher where the played run has him, at least
    /// 40 m from the trio and not looking at it (design-stealth §8); from 6 on behind the shut, locked door H.
    /// </summary>
    static partial void SetUpSection2(GameWorld world, StoryRun run, int cp, Action<StoryAction[]> Do)
    {
        Do(Rows);
        switch (cp)
        {
            case 1:
                // A retry has him on his round at once (the window plays once a save).
                foreach (var beat in Window)
                    run.Director.Fired[beat] = 0;
                Do([new Flag(StoryMarks.Stealth), new Spawn(ThresherRole, Thresher, [ThresherHold], Hunters), new Round(ThresherRole, "a", 1, Now: true)]);
                break;
            case 2:
                // L-7 in the duct: he is on the ring (the schacht beat gave it), from deck A's west end.
                Do([new Flag(StoryMarks.Stealth), new Spawn(ThresherRole, Thresher, ["patrol_a_1"], Hunters), new Round(ThresherRole, "ring", 1, Now: true),
                    new SneakTo(1, "hide_e"), new SneakTo(2, "ENi")]);
                break;
            case 3:
                Do([new Flag(StoryMarks.Stealth), new Spawn(ThresherRole, Thresher, ["patrol_ring_r5"], Hunters), new Round(ThresherRole, "ring", 2, Now: true),
                    new SneakTo(1, "cp1b_ike"), new SneakTo(2, "cp1b_bob")]);
                break;
            case 4:
                Do([new Flag(StoryMarks.Stealth), new Spawn(ThresherRole, Thresher, ["patrol_b_1"], Hunters), new Round(ThresherRole, "b", 1, Now: true)]);
                break;
            case 5:
                Do([new Flag(StoryMarks.Stealth), new Spawn(ThresherRole, Thresher, ["patrol_b_1"], Hunters), new Guard(ThresherRole, "guard_h"),
                    new SneakTo(1, "wait_w"), new SneakTo(2, "wait_o")]);
                break;
            case 6:
                // At his post behind the shut door, until the squad sends him off.
                Do([new Spawn(ThresherRole, Thresher, ["guard_h"], Hunters)]);
                break;
        }
        if (cp >= 6)
            run.Director.Locked.Add('H');
    }
}
