using System.Numerics;
using System.Text.RegularExpressions;
using Machines.Import.Model;
using Machines.Sim;
using Machines.Sim.Story;
using Machines.Sim.World;

namespace Machines.Tests.Story;

/// <summary>
/// What the story tells the player about what to do and where, as the play test of 2026-12-12 asked for it
/// (docs/STORY-SPIELTEST.md, phase 1). Act 1 shows an objective from every checkpoint and through the whole night, the
/// dawn's wait for the morning too (A1-04), and at the first foe's wreck of a match the HUD is told to say what its parts
/// are (A1-05).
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

    [Fact]
    public void The_night_played_through_to_the_morning_never_stands_without_an_objective()
    {
        var world = Act(checkpoint: 1);
        var run = world.Story!;
        void Asked() => Assert.True(StoryMarks.Objective(run) is not null, $"nothing is asked at tick {world.Tick} ({world.Time:0.0} s)");
        Run(world, 1, Asked);
        // The Schlepper kept far off: the walk is about the objective.
        foreach (var schlepper in run.Director.Of(world, Act1.SchlepperRole))
            schlepper.Position = new Vector2(1500, 2400);
        foreach (var (name, at) in Act1.Cells)
        {
            Put(world, 0, at + new Vector2(1.5f, 0));
            Hold(world, StoryField.Target + name, 4, Asked);
        }
        Put(world, 0, Act1.PowerBay + new Vector2(0, -1.5f));
        Hold(world, StoryField.Target + Act1.PowerSpot, 4, Asked);
        Run(world, Act1.PowerSeconds + 0.5f, Asked);
        Put(world, 0, Act1.Console + new Vector2(1.5f, 0));
        Put(world, 1, Act1.Console + new Vector2(4, 3));
        Put(world, 2, Act1.Console + new Vector2(4, -3));
        Hold(world, StoryField.Target + Act1.HangarSpot, Act1.ConsoleSeconds + 0.5f, Asked);
        Assert.Equal("Fit out Bob and Ike", StoryMarks.Objective(run)?.Text);
        world.Issue(new StoryRefitCommand(Race.Red, run.Seats[1], "grunt2"));
        world.Issue(new StoryRefitCommand(Race.Red, run.Seats[2], "grunt2"));
        Run(world, 0.5f, Asked);
        Assert.Contains(Act1.Fitted, run.Flags);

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
