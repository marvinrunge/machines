using System.Numerics;
using System.Text.RegularExpressions;
using Machines.Game;
using Machines.Import.Model;
using Machines.Sim;
using Machines.Sim.Story;
using Machines.Sim.World;

namespace Machines.Tests.Story;

/// <summary>
/// What the story tells the player about what to do and where, as the play test of 2026-12-12 asked for it
/// (docs/STORY-SPIELTEST.md, phase 1). Act 1 shows an objective from every checkpoint and through the whole night, the
/// dawn's wait for the morning too (A1-04), and at the first foe's wreck of a match the HUD is told to say what its parts
/// are (A1-05). On the crash planet the HUD marks the way on Easy and Normal and not on Hard (A1-03, decision E4). The
/// lamp's key is named as the Thresher is first heard, and the scanner pulse's on act 1's open ground (P-04, A1-07).
/// The download at the stern says to stay by its console and that it waits while the Locator is too far off (A1-11),
/// and the way back to the rim is marked (A1-12).
/// </summary>
public class StoryGuidanceTests
{
    private static readonly Lazy<GameData> DataLoader = new(() => GameData.Load(RepoPaths.OriginalDataFolder()));

    private static GameData Data => DataLoader.Value;

    private static GameWorld Act(int checkpoint = 0, StoryDifficulty difficulty = StoryDifficulty.Normal, string chapter = StoryOptions.Act1) =>
        MatchSetup.Create(Data, StoryOptions.ScenarioOf(chapter), StoryOptions.PlanetOf(chapter),
            new Dictionary<Race, Controller> { [Race.Red] = Controller.Player, [Race.Blue] = Controller.Ai }, 5,
            new MatchOptions { Story = new StoryOptions { Chapter = chapter, Checkpoint = checkpoint, Difficulty = difficulty }, FogOfWar = false });

    /// <summary>Runs the world on, looking at it after every tick with <paramref name="each"/>.</summary>
    private static void Run(GameWorld world, float seconds, Action? each = null)
    {
        for (var i = 0; i < seconds * GameWorld.TicksPerSecond; i++)
        {
            world.Step();
            each?.Invoke();
        }
    }

    private static Machine Hero(GameWorld world, int seat) => world.HeroOf(world.Story!.Seats[seat])!;

    /// <summary>Sets a hero down at a place (as a player would drive it there).</summary>
    private static void Put(GameWorld world, int seat, Vector2 at)
    {
        var hero = Hero(world, seat);
        hero.Position = at;
        hero.Path.Clear();
    }

    /// <summary>The Locator holds Use on a target until it is done (or the seconds run out).</summary>
    private static void Hold(GameWorld world, string target, float seconds, Action? each = null)
    {
        world.Issue(new StoryUseCommand(Race.Red, target));
        Run(world, seconds, each);
        world.Issue(new StoryUseCommand(Race.Red, target, Held: false));
        Run(world, 0.2f, each);
    }

    /// <summary>The director's cues over some seconds.</summary>
    private static List<string> Cues(GameWorld world, float seconds)
    {
        var cues = new List<string>();
        Run(world, seconds, () => cues.AddRange(world.Events.Where(e => e.Kind == GameEventKind.StoryCue).Select(e => e.Detail!)));
        return cues;
    }

    private static string Repo(string path) => Path.Combine(RepoPaths.OriginalDataFolder(), "..", "..", path);

    private static HashSet<string> German() =>
        Regex.Matches(File.ReadAllText(Repo("game/lang/de.po")), @"^msgid ""((?:[^""\\]|\\.)*)""", RegexOptions.Multiline)
            .Select(m => Regex.Unescape(m.Groups[1].Value)).ToHashSet();

    // ---- an objective throughout (A1-04) ------------------------------------------------------------------

    [Fact]
    public void Act_1_shows_an_objective_from_the_first_tick_of_every_checkpoint()
    {
        for (var checkpoint = 0; checkpoint <= 4; checkpoint++)
        {
            var world = Act(checkpoint);
            var run = world.Story!;
            Run(world, 5, () => Assert.True(StoryMarks.Objective(run) is not null, $"from checkpoint {checkpoint} nothing is asked at tick {world.Tick}"));
        }
    }

    /// <summary>
    /// The night from checkpoint 1 as a player goes through it, the world looked at after every tick: the six cells taken
    /// and put in, the hangar opened at its console, both Grunts fitted out. It ends half a second after the refit, the
    /// dawn still to come.
    /// </summary>
    private static void PlayTheNight(GameWorld world, Action each)
    {
        var run = world.Story!;
        Run(world, 1, each);
        // The Schlepper kept far off: the walk is about the objective.
        foreach (var schlepper in run.Director.Of(world, Act1.SchlepperRole))
            schlepper.Position = new Vector2(1500, 2400);
        foreach (var (name, at) in Act1.Cells)
        {
            Put(world, 0, at + new Vector2(1.5f, 0));
            Hold(world, StoryField.Target + name, 4, each);
        }
        Put(world, 0, Act1.PowerBay + new Vector2(0, -1.5f));
        Hold(world, StoryField.Target + Act1.PowerSpot, 4, each);
        Run(world, Act1.PowerSeconds + 0.5f, each);
        Put(world, 0, Act1.Console + new Vector2(1.5f, 0));
        Put(world, 1, Act1.Console + new Vector2(4, 3));
        Put(world, 2, Act1.Console + new Vector2(4, -3));
        Hold(world, StoryField.Target + Act1.HangarSpot, Act1.ConsoleSeconds + 0.5f, each);
        Assert.Equal("Fit out Bob and Ike", StoryMarks.Objective(run)?.Text);
        world.Issue(new StoryRefitCommand(Race.Red, run.Seats[1], "grunt2"));
        world.Issue(new StoryRefitCommand(Race.Red, run.Seats[2], "grunt2"));
        Run(world, 0.5f, each);
        Assert.Contains(Act1.Fitted, run.Flags);
    }

    [Fact]
    public void The_night_played_through_to_the_morning_never_stands_without_an_objective()
    {
        var world = Act(checkpoint: 1);
        var run = world.Story!;
        void Asked() => Assert.True(StoryMarks.Objective(run) is not null, $"nothing is asked at tick {world.Tick} ({world.Time:0.0} s)");
        PlayTheNight(world, Asked);

        // Fitted out, the trio waits for the day: the objective says so, with no place, through the five seconds before
        // the dawn and the dawn itself, until the sun is up. That is the stretch that stood empty (some 145 s).
        var waited = 0;
        Run(world, Act1.FittedSeconds + Act1.DawnSeconds, () =>
        {
            Asked();
            if (run.Checkpoint >= 3)
                return;
            waited++;
            Assert.Equal(Act1.UntilMorning, StoryMarks.Objective(run)?.Text);
            Assert.Null(StoryMarks.Objective(run)?.Place);
        });
        Assert.InRange(waited / (float)GameWorld.TicksPerSecond, 140, 150);
        // The morning's own objective took its place on the tick the sun came up.
        Assert.Equal(3, run.Checkpoint);
        Assert.StartsWith("Storm the stern field.", StoryMarks.Objective(run)?.Text);
        Assert.Contains(Act1.UntilMorning, German());
    }

    // ---- what the wrecks are for (A1-05) ------------------------------------------------------------------

    [Theory]
    [InlineData(3)]
    [InlineData(4)]
    public void The_first_foes_wreck_of_a_match_brings_the_wrecks_hint_once(int checkpoint)
    {
        var world = Act(checkpoint);
        var run = world.Story!;
        Assert.DoesNotContain("hint scrap", Cues(world, 2));
        Assert.DoesNotContain(StoryScrap.WreckSeen, run.Flags);
        var roamers = Act1.Roamers.SelectMany(r => run.Director.Of(world, r.Role)).ToList();
        Assert.True(roamers.Count >= 2);

        // A roamer falls far from the trio: its wreck lies, and the hint comes with it.
        roamers[0].HitPoints = 0;
        var cues = Cues(world, 1);
        Assert.Single(world.Debris, d => d.Race == run.Options.Ship);
        Assert.Contains(StoryScrap.WreckSeen, run.Flags);
        Assert.Single(cues, c => c == "hint scrap");
        // The next wreck says nothing again.
        roamers[1].HitPoints = 0;
        cues = Cues(world, 5);
        Assert.Equal(2, world.Debris.Count(d => d.Race == run.Options.Ship));
        Assert.DoesNotContain("hint scrap", cues);
    }

    [Fact]
    public void A_wreck_taken_on_the_tick_it_falls_brings_the_hint_too()
    {
        var world = Act(checkpoint: 3);
        Run(world, 1);
        var run = world.Story!;
        var roamer = run.Director.Of(world, Act1.Roamers[0].Role).First();
        // The Locator stands at the roamer's side as it falls: the wreck is its on the same tick, before the director looks.
        Put(world, 0, roamer.Position + new Vector2(2, 0));
        roamer.HitPoints = 0;
        var cues = Cues(world, 0.2f);
        Assert.DoesNotContain(world.Debris, d => d.Race == run.Options.Ship);
        Assert.True(run.Scrap > 0);
        Assert.Single(cues, c => c == "hint scrap");
        // What was picked up is told before the hint, so the view's hint is not taken for heeded by its own wreck.
        Assert.True(cues.FindIndex(c => c.StartsWith("scrap ", StringComparison.Ordinal)) < cues.IndexOf("hint scrap"));
    }

    [Fact]
    public void The_trios_own_wreck_and_the_night_bring_no_hint()
    {
        // The night has no foe to fall: nothing is said of wrecks.
        var night = Act(checkpoint: 1);
        Assert.DoesNotContain("hint scrap", Cues(night, 10));
        // A machine of the trio's own race leaves a wreck that is nobody's BMU: not what the hint is about.
        var world = Act(checkpoint: 3);
        Run(world, 1);
        var run = world.Story!;
        Hero(world, 1).HitPoints = 0;
        var cues = Cues(world, 2);
        Assert.Contains(world.Debris, d => d.Race == run.Options.Race);
        Assert.DoesNotContain(StoryScrap.WreckSeen, run.Flags);
        Assert.DoesNotContain("hint scrap", cues);
    }

    // ---- the way marked by difficulty (A1-03, decision E4) -------------------------------------------------

    private static StoryReadout Readout(GameWorld world, int seat = 0) =>
        StoryReadout.Of(world, world.Story!.Seats[seat]) ?? throw new InvalidOperationException("no readout");

    [Theory]
    [InlineData(StoryDifficulty.Easy)]
    [InlineData(StoryDifficulty.Normal)]
    public void On_Easy_and_Normal_act_1_marks_every_objective_that_has_a_place(StoryDifficulty difficulty)
    {
        var world = Act(checkpoint: 1, difficulty);
        var run = world.Story!;
        var placed = new HashSet<string>();
        // Whatever the director asks for at a place, the readout marks there, with how far it is; its goals each by name.
        void Marked()
        {
            var (asked, now) = (StoryMarks.Objective(run), Readout(world));
            Assert.Equal(asked?.Text, now.Objective);
            var place = StoryMarks.Locate(null, asked?.Place);
            Assert.Equal(place, now.ObjectivePlace);
            if (place is { } at)
            {
                placed.Add(asked!.Value.Text);
                Assert.Equal(Vector2.Distance(Hero(world, 0).Position, at), now.ObjectiveDistance!.Value, 3);
            }
            else
                Assert.Null(now.ObjectiveDistance);
            Assert.Equal(StoryMarks.Goals(run).Select(g => (g.Name, StoryMarks.Locate(null, g.Place)!.Value)).ToList(), now.Goals.ToList());
        }
        PlayTheNight(world, Marked);
        Run(world, Act1.FittedSeconds + Act1.DawnSeconds, Marked);
        // The night's objectives with a place were among them: the cells, the pod's power bay, the hangar's console.
        Assert.Contains(placed, text => text.StartsWith("Find the power cells in the debris", StringComparison.Ordinal));
        Assert.Contains("Put the cells into the pod", placed);
        Assert.Contains("Open the pod's hangar", placed);
        // The morning: each of the open middle's four goals is marked where it lies, for every seat.
        Assert.Equal(3, run.Checkpoint);
        var morning = Readout(world);
        Assert.Equal(Act1.Goals.Select(g => (g.Name, g.At)).ToList(), morning.Goals.ToList());
        Assert.Equal(morning.Goals.ToList(), Readout(world, 2).Goals.ToList());
    }

    [Fact]
    public void On_Hard_act_1_marks_nothing_and_asks_for_the_same_in_the_same_words()
    {
        // What is asked through the night and into the morning, each objective once in the order it came.
        List<string> Asked(GameWorld world, Action<StoryReadout> each)
        {
            var asked = new List<string>();
            void Look()
            {
                var now = Readout(world);
                each(now);
                if (now.Objective is { } text && asked.LastOrDefault() != text)
                    asked.Add(text);
            }
            PlayTheNight(world, Look);
            Run(world, Act1.FittedSeconds + Act1.DawnSeconds, Look);
            return asked;
        }

        var hard = Act(checkpoint: 1, StoryDifficulty.Hard);
        var words = Asked(hard, now =>
        {
            Assert.NotNull(now.Objective);
            Assert.Null(now.ObjectivePlace);
            Assert.Null(now.ObjectiveDistance);
            Assert.Empty(now.Goals);
        });
        Assert.Equal(Asked(Act(checkpoint: 1, StoryDifficulty.Normal), _ => { }), words);
        Assert.Contains(Act1.UntilMorning, words);
        // The director sets the places all the same (the sim plays alike on every difficulty); only the HUD leaves them out.
        Assert.Equal(4, StoryMarks.Goals(hard.Story!).Count);
        Assert.Empty(Readout(hard, 1).Goals);
    }

    [Fact]
    public void A_deck_marks_the_way_on_every_difficulty_and_act_2_as_act_1_does()
    {
        foreach (var difficulty in Enum.GetValues<StoryDifficulty>())
        {
            Assert.True(new StoryOptions { Difficulty = difficulty }.MarksTheWay);
            Assert.True(new StoryOptions { Chapter = StoryOptions.Tomb, Difficulty = difficulty }.MarksTheWay);
            foreach (var chapter in new[] { StoryOptions.Act1, StoryOptions.Act2 })
                Assert.Equal(difficulty != StoryDifficulty.Hard, new StoryOptions { Chapter = chapter, Difficulty = difficulty }.MarksTheWay);
        }
        // The prologue on Hard marks its objective as it always did.
        var prologue = Act(difficulty: StoryDifficulty.Hard, chapter: StoryOptions.Prologue);
        StoryMarks.SetObjective(prologue.Story!, "Reach maintenance deck A", "hack_s");
        Assert.Equal(prologue.Deck!.Marker("hack_s").Position, Readout(prologue).ObjectivePlace);
        // Act 2's first objective, the torn-off hull: marked on Normal, only asked for on Hard.
        var act2 = Act(chapter: StoryOptions.Act2);
        Run(act2, 1);
        Assert.Equal(Act2.BreakOutside, Readout(act2).ObjectivePlace);
        var act2Hard = Act(difficulty: StoryDifficulty.Hard, chapter: StoryOptions.Act2);
        Run(act2Hard, 1);
        Assert.Equal("To the torn-off hull", Readout(act2Hard).Objective);
        Assert.Null(Readout(act2Hard).ObjectivePlace);
    }

    // ---- key hints (P-04, A1-07) ---------------------------------------------------------------------------

    [Fact]
    public void The_Thresher_is_first_heard_once_with_the_Locators_lamp_on_and_the_lamps_key_puts_it_out()
    {
        // The view hangs the lamp's hint on the director's cue "steps" (Game.Story) and lets it go once the readout's lamp is off.
        var world = Act(checkpoint: 1, chapter: StoryOptions.Prologue);
        var run = world.Story!;
        var steps = 0;
        Run(world, 12, () =>
        {
            var heard = world.Events.Count(e => e.Kind == GameEventKind.StoryCue && StoryEvents.CueOf(e) is ["steps"]);
            steps += heard;
            if (heard > 0)
                Assert.True(Readout(world).LampOn);
        });
        Assert.Equal(1, steps);
        Assert.True(Readout(world).LampOn);
        world.Issue(new StoryLampCommand(Race.Red) { Issuer = run.Locator });
        Run(world, 0.2f);
        Assert.False(Readout(world).LampOn);
        // The Grunts' players have their own lamp and key.
        Assert.True(Readout(world, 1).LampOn == world.StoryLampOn(Hero(world, 1).Id));
        world.Issue(new StoryLampCommand(Race.Red) { Issuer = run.Locator });
        Run(world, 0.2f);
        Assert.True(Readout(world).LampOn);
    }

    [Fact]
    public void The_readout_tells_when_the_Locator_last_pulsed_and_how_much_was_found()
    {
        var world = Act(checkpoint: 3);
        var run = world.Story!;
        Run(world, 2);
        var before = Readout(world);
        Assert.Null(before.PulsedAt);
        world.Issue(new WiredSpecialCommand(Race.Red));
        var sent = world.Time;
        Run(world, 3);
        Assert.Equal(sent, Readout(world).PulsedAt!.Value, 0.2f);
        Assert.Null(Readout(world, 1).PulsedAt);
        // A place done with is a find.
        Assert.Equal(before.Found, Readout(world).Found);
        run.Flags.Add(StoryMarks.Done("somewhere"));
        Assert.Equal(before.Found + 1, Readout(world).Found);
        Assert.Equal(before.Found + 1, StoryMarks.Found(run));
    }

    [Fact]
    public void The_pulses_reminder_comes_with_the_morning_and_again_only_after_a_long_quiet()
    {
        const float q = PulseReminder.Quiet;
        Assert.InRange(q, 180, 600);
        Assert.InRange(PulseReminder.Seconds, 10, q / 2);

        // The night is not open ground for it: the first look by day reminds, the later ones only after the quiet.
        var reminder = new PulseReminder();
        Assert.False(reminder.Due(10, open: false, 0, null, atStart: true));
        Assert.True(reminder.Due(300, open: true, 0, null, atStart: true));
        Assert.False(reminder.Due(301, true, 0, null, true));
        Assert.False(reminder.Due(300 + q - 1, true, 0, null, true));
        Assert.True(reminder.Due(300 + q, true, 0, null, true));
        Assert.False(reminder.Due(300 + q + 1, true, 0, null, true));
        Assert.True(reminder.Due(300 + 2 * q, true, 0, null, true));

        // A find starts the wait anew, and so does a pulse.
        reminder = new PulseReminder();
        Assert.True(reminder.Due(0, true, 3, null, true));
        Assert.False(reminder.Due(200, true, 4, null, true));
        Assert.False(reminder.Due(q + 100, true, 4, null, true));
        Assert.False(reminder.Due(q + 199, true, 4, null, true));
        Assert.False(reminder.Due(q + 199.5f, true, 4, pulsedAt: q + 199.4f, true));
        Assert.False(reminder.Due(2 * q + 199, true, 4, q + 199.4f, true));
        Assert.True(reminder.Due(2 * q + 199.5f, true, 4, q + 199.4f, true));

        // From the crater's rim (no start) the first comes after the quiet; a pulse just sent holds a start's back too.
        reminder = new PulseReminder();
        Assert.False(reminder.Due(50, true, 0, null, atStart: false));
        Assert.False(reminder.Due(50 + q - 1, true, 0, null, false));
        Assert.True(reminder.Due(50 + q, true, 0, null, false));
        Assert.False(new PulseReminder().Due(100, true, 0, pulsedAt: 60, atStart: true));

        // Away in between (the Locator down, the download's fight): none comes, and never two within the quiet of each other.
        reminder = new PulseReminder();
        Assert.True(reminder.Due(0, true, 0, null, true));
        Assert.False(reminder.Due(30, false, 0, null, true));
        Assert.False(reminder.Due(60, true, 0, null, true));
        Assert.False(reminder.Due(q + 10, false, 0, null, true));
        Assert.True(reminder.Due(q + 20, true, 0, null, true));
        Assert.False(reminder.Due(q + 21, true, 0, null, true));
    }

    // ---- the download at the stern (A1-11) and the way back to the rim (A1-12) ----------------------------

    [Fact]
    public void The_download_says_to_stay_by_the_console_and_that_it_waits_while_the_Locator_is_too_far_off()
    {
        var world = Act(checkpoint: 4);
        var run = world.Story!;
        Run(world, 1);
        Act1Tests.ClearTheField(world);
        Act1Tests.StartDownload(world);
        var console = Act1.DownloadConsole;
        int Count() => run.Director.Counters.GetValueOrDefault(Act1.DownloadCount);
        string? Asked() => StoryMarks.Objective(run)?.Text;

        // By the console it runs: the objective says to stay, and how far it is; it points at the console.
        Act1Tests.HoldTheField(world, 6, console + new Vector2(3, 0));
        Assert.False(Act1.TooFarToDownload(world, run));
        Assert.Equal(Act1.DownloadText(10, tooFar: false), Asked());
        Assert.Equal("Stay near the console: download 10 %", Asked());
        Assert.Equal(console, StoryMarks.Locate(null, StoryMarks.Objective(run)?.Place));
        Assert.Equal(console, Readout(world).ObjectivePlace);

        // Just inside the ring it still runs; just outside it waits, and the objective says so within a second.
        var inside = Count();
        Act1Tests.HoldTheField(world, 2, console + new Vector2(Act1.DownloadReach - 1, 0));
        Assert.True(Count() > inside);
        Assert.StartsWith("Stay near the console: download ", Asked());
        Act1Tests.HoldTheField(world, 1, console + new Vector2(Act1.DownloadReach + 1, 0));
        Assert.True(Act1.TooFarToDownload(world, run));
        var held = Count();
        var events = Act1Tests.HoldTheField(world, 8, console + new Vector2(Act1.DownloadReach + 1, 0));
        Assert.Equal(held, Count());
        var percent = (int)(held / (Act1.DownloadSeconds * GameWorld.TicksPerSecond) * 10) * 10;
        Assert.Equal($"Download interrupted: too far away ({percent} %)", Asked());
        Assert.Equal(console, Readout(world).ObjectivePlace);
        // It is said once, not again every step: no objective is set while it waits.
        Assert.DoesNotContain(events, e => e.Kind == GameEventKind.StoryObjective);
        Assert.Contains(Act1.Downloading, run.Flags);

        // Back by the console it runs on from where it stood, and ends as ever.
        events = Act1Tests.HoldTheField(world, 1, console + new Vector2(3, 0));
        Assert.Contains(events, e => e.Kind == GameEventKind.StoryObjective && e.Detail!.StartsWith("Stay near the console: download ", StringComparison.Ordinal));
        Assert.True(Count() > held);
        Act1Tests.HoldTheField(world, Act1.DownloadSeconds, console + new Vector2(3, 0));
        Assert.Contains(Act1.Blueprint, run.Salvage);
        Assert.DoesNotContain(Act1.Downloading, run.Flags);

        // A1-12: the way back is asked for at the rim's view, and marked there on Normal.
        Act1Tests.HoldTheField(world, 1);
        Assert.Equal("To the crater's rim", Readout(world).Objective);
        Assert.Equal(Act1.RimView, Readout(world).ObjectivePlace);
    }

    [Fact]
    public void Every_step_of_the_downloads_objective_has_its_German()
    {
        var german = German();
        for (var percent = 0; percent < 100; percent += 10)
        {
            Assert.Contains(Act1.DownloadText(percent, tooFar: false), german);
            Assert.Contains(Act1.DownloadText(percent, tooFar: true), german);
        }
        Assert.Equal("Download interrupted: too far away (40 %)", Act1.DownloadText(40, tooFar: true));
    }

    // ---- German ---------------------------------------------------------------------------------------------

    [Fact]
    public void Every_hint_of_the_HUDs_table_has_its_German()
    {
        var known = German();
        var code = File.ReadAllText(Repo("game/scripts/StoryHud.Console.cs"));
        var hints = Regex.Matches(code, @"\[""(\w+)""\] = \((?:KeyMap\.Act\.\w+|null), ""((?:[^""\\]|\\.)*)""\)")
            .ToDictionary(m => m.Groups[1].Value, m => Regex.Unescape(m.Groups[2].Value));
        Assert.True(hints.Count >= 28);
        Assert.Contains("scrap", hints.Keys);
        Assert.Empty(hints.Where(h => !known.Contains(h.Value)).Select(h => h.Key));
    }
}
