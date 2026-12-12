using System.Numerics;
using Machines.Import.Model;
using Machines.Sim.World;
using static Machines.Sim.Story.Then;
using static Machines.Sim.Story.When;

namespace Machines.Sim.Story;

// Section 2, Schleichen (plan stufe7 §4, package S; design-stealth): the dark decks past the Thresher. His steps a deck away,
// his pass through the first corridor (the book's window at the niche), deck A's lane and its round, the Locator by the ducts
// and the Grunts the long way, deck B's island round, his guard at door H, the pipes' lure, the hack and H slammed behind the trio.
public static partial class Prologue
{
    /// <summary>How near the niche the Locator must come in R0 for Bob to call it, metres (R0 east of x 60).</summary>
    public const float NicheCall = 32;

    /// <summary>
    /// The pass (user 2026-12-04: "dass der Thresher initial einmal direkt zu einem kommt und man sich so wirklich richtig
    /// verstecken muss, weil es keinen anderen Weg gibt"): he comes through door D into the first corridor and walks it on
    /// the round "pass" (<see cref="StoryStealth.Rounds"/>, the deck's markers pass_1 … pass_5): he stops before the
    /// Leitstand A1 and lights it, stops before the niche A2 and lights it, walks on west past door C and lights the
    /// corridor's dead end, comes back, lights the niche once more and goes out through D. C is shut behind the trio and D while he is in, so the
    /// corridor is a trap open to his beam, and only the two shadows hide: the niche, a dead end 20 m deep, and the Leitstand.
    /// A hero there is safe only standing still with its lamp off (StorySight.ShadowLit: then he sees it within 10 m only);
    /// the niche's back is some 18 m from his way, beyond his touch.
    /// </summary>
    public const string PassRound = "pass";

    /// <summary>When he comes at the latest after Bob called the niche (seconds), the trio hidden or not.</summary>
    public const float PassAfter = 40;

    /// <summary>
    /// The entry (<see cref="StoryOptions.Entry"/>) that starts checkpoint 1 past the pass, as the chapter did before it
    /// (him on deck A's round at once, D opening to the trio): for the tests of section 2's rules and the co-op's.
    /// </summary>
    public const string PastThePass = "past_the_pass";

    /// <summary>The pass's beats, counted fired at an entry <see cref="PastThePass"/>.</summary>
    public static readonly IReadOnlyList<string> PassBeats =
        ["niche", "lamp_off", "first_look", "pass_in", "window", "west_end", "window_back", "window_off", "out_of_corridor", "d_again", "quiet"];

    /// <summary>The pass's lines (tools/voice/lines.json).</summary>
    public static class PassLines
    {
        public const string Comes = "P_L7_HE_COMES";
    }

    /// <summary>The hold on deck A's lane he walks to after the trio wakes, and where he is set down first.</summary>
    public const string ThresherHold = "160,52", ThresherSetDown = "232,52";

    /// <summary>Where he rushes as H opens: before the door, at the end of his reach.</summary>
    public const string BeforeH = "192,184";

    /// <summary>
    /// Where Ike and Bob go in the antechamber while door H waits for the trio (<see cref="CloseUp"/>): either side of the way
    /// from H to I, 8 m past H's frame, between the crate piles.
    /// </summary>
    public const string IkePastH = "186,220", BobPastH = "197,220";

    /// <summary>The rooms door H waits for the trio in: the antechamber, or the core beyond it.</summary>
    public const string PastH = "R8,R9";

    /// <summary>
    /// How long door H waits for the computer's Grunts once the Locator is in the antechamber, seconds (play test 2026-12-12,
    /// P-11). At the trio's walk (the limiter is still on: nobody sprints here) both Grunts are in 17 s after it from their
    /// wait places in the Nordgang, 5 s of that turning on the spot, and 27 s after it from the north lane's west end; from
    /// deck B's south lane or farther they are not in time. One still outside after this is set down in the antechamber
    /// (<see cref="BringIn"/>).
    /// </summary>
    public const float LateForH = 30;

    /// <summary>
    /// Section 2's beats, from the Thresher's first steps to the antechamber (<see cref="Script"/> joins them in order). Spans
    /// follow the checkpoints 2–5 (Schacht, Schaltraum, Deck B, Wache): a beat before a checkpoint has that checkpoint's span
    /// minus one, so a chapter started there counts it fired.
    /// </summary>
    private static StoryBeat[] Section2 =>
    [
        new("steps", 1, new Since("grunts_awake", 5), [new CueCast("steps", ThresherRole), new Say(Lines.IkeSteps, Bark, 1), new Cue("hint creep")]),

        // The window (design-stealth §5.2, the book's niche), now the pass: Bob calls the niche, the Grunts hide, C shuts behind
        // the trio and D no longer opens to it; he comes through D and walks the corridor, lighting the Leitstand and the niche
        // on his way, lights its dead end in the west, lights the niche once more on his way back and goes out through D again.
        new("niche", 1, new AnyOf(new Near("niche_l7", NicheCall), new Since("grunts_awake", 45)), [new Say(Lines.BobNiche, Bark, 2),
            new Objective("Hide in the alcove", "niche_l7"), new SneakTo(1, "niche_ike"), new SneakTo(2, "niche_bob"),
            new CloseDoors("C", "R0,A1,A2"), new CloseDoors("D")], After: ["grunts_awake"]),
        new("lamp_off", 1, new AllOf(new Since("niche", 0), new LampLit()), [new Cue("hint lamp_off")], After: ["niche"]),
        // He comes once the whole trio is in the niche, or after PassAfter seconds wherever it is.
        new("first_look", 1, new AnyOf(new AllOf(new Since("niche", 3), new InZone("A2", StoryWho.Everyone)), new Since("niche", PassAfter)), [new OpenDoors("D"),
            // Door D is a Grunt's, 8 m: for the pass he finds his way as a Grunt does (Machine.NavSize), and squeezes through.
            new Run("he squeezes through D", (world, _, director) => { foreach (var t in director.Of(world, ThresherRole)) t.NavSize = 1; }),
            new Say(PassLines.Comes, StoryAudience.Inner, 0), new Round(ThresherRole, PassRound, 0, Now: true)], After: ["niche"]),
        // In: D shuts behind him.
        new("pass_in", 1, new CastAt(ThresherRole, "pass_1", 4), [new CloseDoors("D")], After: ["first_look"]),
        new("window", 1, new CastAt(ThresherRole, "pass_2", 3), [new Cue("window", "pass_2")], After: ["pass_in"]),
        new("west_end", 1, new CastAt(ThresherRole, "pass_3", 4), [], After: ["window"]),
        // Before the niche again on his way back: D opens for him to go out by.
        new("window_back", 1, new CastAt(ThresherRole, "pass_4", 3), [new OpenDoors("D")], After: ["west_end"]),
        new("window_off", 1, new RoundDone(ThresherRole, PassRound), [new Round(ThresherRole, "a", 1, Now: true), new SneakTo(1, null), new SneakTo(2, null)],
            After: ["window_back"]),
        // Out through D again, back on deck A: his own size again, D shut behind him and opening to the trio once it is.
        new("out_of_corridor", 1, new Check("he is back on deck A", (world, run) => run.Director.Of(world, ThresherRole).All(t => t.Position.X > 124)),
            [new Run("his size again", (world, _, director) => { foreach (var t in director.Of(world, ThresherRole)) t.NavSize = null; }),
                new CloseDoors("D")], After: ["window_off"]),
        new("d_again", 1, new AllOf(new Since("out_of_corridor", 0), new DoorShut('D')), [new AutoDoors("D")], After: ["out_of_corridor"]),
        new("quiet", 1, new Since("out_of_corridor", 3), [new Say(Lines.IkeQuiet, Bark, 1), new Say(Lines.BobQuiet, Bark, 2),
            new Objective("Cross deck A", "enter_deckA"), new Cue("hint lane")]),

        new("deck_a", 1, new InZone("R4", StoryWho.AnyHero), [new Say(Lines.Deck1),
            new Objective("Crawl through the ducts to the switch room", "hack_s"), new Cue("hint pulse")]),
        new("leitstand", 1, new InZone("A1"), [new Cue("hint shadow")]),
        // Across the lane from the Locator's gap hangs the Löscher: the HUD knows him, and L-7 sees he is not here for maintenance.
        new("eraser_seen", 1, new Near(EraserClamp, EraserReach), [new Say(Lines.HudEraser), new Say(Lines.L7Eraser, StoryAudience.Inner, 0)],
            After: ["deck_a"]),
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
        // From here he keeps his own size (StoryMarks.OwnSize): hunting he squeezes through what he visibly fits, and that
        // would be H too; he is to stand before it and never follows into the antechamber.
        new("blast_door", 5, new HackDone("hack_h"), [new Flag(StoryMarks.OwnSize), new OpenDoors("H"), new AutoDoors("I"), new Rush(ThresherRole, BeforeH), new Say(Lines.IkeIn, Bark, 1),
            new Cue("door h shriek", "190,210"), new SneakTo(1, null), new SneakTo(2, null), new Objective("Get into the antechamber", "R8")]),
        // H slams once the whole trio is past it, in the antechamber or already in the core: the Locator goes straight on to the
        // console, and the Grunts come in later (one sent to bang a valve waits where it was until the core's beat sends it to
        // its barricade), so the three hardly ever stood in R8 at once and H stayed open, the stealth on. Until H is shut the
        // trio is out of his sight: he stands at BeforeH looking along the open H and I into the lit antechamber and core, and
        // a Grunt walking in past him turned his beam on it and through both doors onto the Locator at the console, 64 m off.
        new("antechamber", 5, new InZone("R8"), [new Checkpoint(6), new Section(3), new Objective("Hack the main computer", "hack_core"),
            new CloseDoors("H", PastH), new LockDoors("H"), new Unseen(0, true), new Unseen(1, true), new Unseen(2, true)], After: ["blast_door"]),
        // H waits for the whole trio, and the Grunts that are late still get through (play test 2026-12-12, P-11): while it
        // stands open the computer's Grunts walk straight in, no longer the sneaking way (they froze in the beam of a Thresher
        // that is blind to them here, or parked in H's frame, and H never shut), and one still outside LateForH seconds after
        // the Locator came in is set down in the antechamber. A person's Grunt and one lying down H waits for without limit.
        new("h_close_up", 5, new AllOf(new Since("antechamber", 0), new Not(new Since("h_shut", 0))), [new CloseUp(IkePastH, BobPastH)], Repeat: true, Every: 1),
        new("h_late", 5, new AllOf(new Since("antechamber", LateForH), new Not(new Since("h_shut", 0))), [new BringIn(PastH, IkePastH, BobPastH)]),
        new("h_shut", 5, new AllOf(new Since("antechamber", 0), new DoorShut('H')), [new Flag(StoryMarks.Stealth, false), new Cue("door h slam", "190,210"),
            new Unseen(0, false), new Unseen(1, false), new Unseen(2, false), new FallIn(IkePastH, BobPastH)]),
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
        // The bays the trio crosses deck A by are empty (design-stealth §2.1, §2.3): n2 and n4 (the Bahnsprung, from the
        // west Graben over the lane into the east one), n6 and n7 (the Grunts' way on from the duct's mouth to the E-Nische:
        // the Graben is shut between them, so up n6, along the lane and down n7); n3 is no bay (solid stacks). On deck B, B4,
        // B5 and B6 are empty (B6 is the way from the crawl way to wait_c). A machine in a clamp leaves 3 m beside it at most,
        // less than a Grunt is wide: a Grunt 2 hung in n6 and a Grunt 3 in n7 until 2026-12-06, and the Grunts squeezed by.
        new Spawn(RowRole, Grunt2, ["clampA_s1", "clampA_s5", "clampA_s6", "clampA_s3"], Inert: true),
        new Spawn(RowRole, Grunt3, ["clampA_s2", "clampB_7", "clampB_2", "clampB_8"], Inert: true),
        // The Löscher hangs on standby in a clamp of the south row (EraserClamp).
        new Spawn(EraserRole, Eraser, [EraserClamp], Inert: true),
        new Spawn(RowRole, Reaper2, ["clampA_n1"], Inert: true),
        new Spawn(RowRole, Builder, ["clampA_s8"], Inert: true),
        // The cast's rows (docs/STORY.md, Besetzung): Grunts, Reapers, Builders and Engineers (the Tech Boy), nothing else.
        new Spawn(RowRole, TechBoy, ["clampA_s7", "clampA_n8", "clampB_3"], Inert: true),
        new Spawn(ScareRole, Grunt2, ["scare_grunt2"], Inert: true),
        // They hang fast in their clamps (the director holds them): none makes way for a Grunt squeezing through its bay.
        // Asked to (a resting machine of the mover's side steps aside), the Grunt 3 of n7 slid out into the Graben behind Bob
        // and, with other ticks of the senses (one machine more aboard), stood in Ike's way there for good. And the grid
        // knows where they hang, as it knows a building: a way is planned round an occupied bay, not through it.
        new Run("the rows hang fast", (world, run, _) =>
        {
            foreach (var role in (ReadOnlySpan<string>)[RowRole, ScareRole, EraserRole])
            {
                foreach (var machine in run.Director.Of(world, role))
                {
                    run.Director.Held.Add(machine.Id);
                    var (at, r) = (machine.Position, machine.Radius);
                    world.Nav.SetArea([at + new Vector2(-r, -r), at + new Vector2(r, -r), at + new Vector2(r, r), at + new Vector2(-r, r)], present: true);
                }
            }
        }),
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
            case 1 when run.Options.Entry == PastThePass:
                foreach (var beat in PassBeats)
                    run.Director.Fired[beat] = 0;
                Do([new Flag(StoryMarks.Stealth), new Spawn(ThresherRole, Thresher, [ThresherHold], Hunters), new Round(ThresherRole, "a", 1, Now: true)]);
                break;
            case 1:
                // A retry plays the pass again (it is the way on): he waits at his hold on deck A's lane until Bob calls the niche.
                Do([new Flag(StoryMarks.Stealth), new Spawn(ThresherRole, Thresher, [ThresherHold], Hunters), new MoveTo(ThresherRole, ThresherHold)]);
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
