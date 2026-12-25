using System.Numerics;
using System.Text.RegularExpressions;
using Machines.Import.Model;
using Machines.Sim;
using Machines.Sim.Story;
using Machines.Sim.World;

namespace Machines.Tests.Story;

/// <summary>
/// The quest log of the crash planet (Machines.Sim.Story.StoryLog; play test 2026-12-12, A1-06): each goal with its steps
/// and whether each is done, read from what a run starts with again after a reload (its checkpoint and what the story
/// kept), with what is not found out yet held back as "?".
/// </summary>
public class StoryLogTests
{
    private static readonly Lazy<GameData> DataLoader = new(() => GameData.Load(RepoPaths.OriginalDataFolder()));

    private static GameWorld Act(int checkpoint, IReadOnlyList<string>? salvage = null, string chapter = StoryOptions.Act1) =>
        MatchSetup.Create(DataLoader.Value, StoryOptions.ScenarioOf(chapter), StoryOptions.PlanetOf(chapter),
            new Dictionary<Race, Controller> { [Race.Red] = Controller.Player, [Race.Blue] = Controller.Ai }, 5,
            new MatchOptions { Story = new StoryOptions { Chapter = chapter, Checkpoint = checkpoint, Salvage = salvage ?? [] }, FogOfWar = false });

    private static StoryRun Run(string chapter, int checkpoint, params string[] salvage) =>
        new(new StoryOptions { Chapter = chapter, Checkpoint = checkpoint, Salvage = salvage });

    private static StoryLogGoal Goal(StoryRun run, string title) => StoryLog.Of(run).Single(g => g.Title == title);

    private static StoryLogStep Step(StoryRun run, string goal, string start) => Goal(run, goal).Steps.Single(s => s.Text.StartsWith(start, StringComparison.Ordinal));

    [Fact]
    public void The_graveyard_shows_each_of_its_steps_with_what_is_done()
    {
        // The tester's case: the goal counts as done ("1 of 3"), but are all its parts found?
        var run = Run(StoryOptions.Act1, 3, [.. Act1.OldBlueprints, Act1.GraveWrecks[0].Kept, Act1.GraveWrecks[2].Kept, Act1.Fragment]);
        var graveyard = Goal(run, "Graveyard");

        Assert.True(graveyard.Done);
        Assert.False(graveyard.Complete);
        var cores = Step(run, "Graveyard", "Old Grunts' cores");
        Assert.Equal((2, 4, StoryLogState.Open), (cores.Have, cores.Of, cores.State));
        Assert.True(Step(run, "Graveyard", "Old computer").Done);
        Assert.True(Step(run, "Graveyard", "Old Locator").Done);
        // The mast is not named before the trio came upon it; the cores name the workshop, but its old Grunts' waking only
        // once one is mended (user 2026-12-19: a step at a time).
        Assert.False(Goal(run, "Radio mast").Known);
        Assert.True(Goal(run, "Workshop").Known);
        Assert.Equal(StoryLogState.Open, Step(run, "Workshop", "Old Grunts mended").State);
        Assert.Equal(StoryLogState.Unknown, Step(run, "Workshop", "Old Grunts woken").State);
        // All four cores: nothing is left of it.
        var all = Run(StoryOptions.Act1, 3, [.. Act1.OldBlueprints, .. Act1.GraveWrecks.Select(w => w.Kept), Act1.Fragment]);
        Assert.True(Goal(all, "Graveyard").Complete);
    }

    [Fact]
    public void What_is_not_found_out_yet_shows_as_unknown()
    {
        var fresh = Run(StoryOptions.Act1, 3);
        // The buried capsule and the tomb are not given away, nor the stern field's parts, nor the preparations: the main
        // task names only its next step (user 2026-12-19).
        Assert.False(Goal(fresh, "The old walker").Known);
        Assert.False(Goal(fresh, "The tomb").Known);
        Assert.False(Goal(fresh, "The stern field's finds").Known);
        foreach (var side in new[] { "Graveyard", "Radio mast", "Workshop", "Camera drone" })
            Assert.False(Goal(fresh, side).Known, side);
        Assert.Equal(StoryLogState.Open, Step(fresh, "The wreck", "Get to the wreck's stern field").State);
        Assert.Equal(StoryLogState.Unknown, Step(fresh, "The wreck", "Dozer's blueprint").State);
        // At the top of the way the next step is named; come upon, a stern field's find is named, the other not.
        var down = Run(StoryOptions.Act1, 3, Act1.RimReached, Act1.SeenMark("stern_charge"));
        Assert.Equal(StoryLogState.Open, Step(down, "The wreck", "Dozer's blueprint").State);
        Assert.Equal(StoryLogState.Unknown, Step(down, "The wreck", "At the crater's rim").State);
        Assert.Equal(StoryLogState.Open, Step(down, "The stern field's finds", "Electric charge").State);
        Assert.Equal(StoryLogState.Unknown, Step(down, "The stern field's finds", "Grunt 3").State);
        // The graveyard come upon: named, but only the steps whose things were come upon.
        var graveyard = Run(StoryOptions.Act1, 3, Act1.SeenMark("graveyard"), Act1.SeenMark("grave_core"));
        Assert.True(Goal(graveyard, "Graveyard").Known);
        Assert.Equal(StoryLogState.Open, Step(graveyard, "Graveyard", "Old Grunts' cores").State);
        Assert.Equal(StoryLogState.Unknown, Step(graveyard, "Graveyard", "Old computer").State);

        // The graveyard's computer gave the walker's blueprint: L-7 says its core is missing, and the log names the capsule.
        var blueprints = Run(StoryOptions.Act1, 3, [.. Act1.OldBlueprints]);
        Assert.True(Goal(blueprints, "The old walker").Known);
        Assert.Equal(StoryLogState.Open, Step(blueprints, "The old walker", "Core").State);
        Assert.Equal(StoryLogState.Unknown, Step(blueprints, "The old walker", "Old probe").State);
        // A pulse that heard it does the same, within a run.
        fresh.Flags.Add(Act1.CapsuleFaintFlag);
        Assert.True(Goal(fresh, "The old walker").Known);

        // A looter's small charge tells of the tomb; its inside is named a step at a time.
        var charge = Run(StoryOptions.Act1, 3, $"{Tomb.SmallCharge}@{Act1.Roamers[0].Role}");
        Assert.True(Goal(charge, "The tomb").Known);
        Assert.Equal(StoryLogState.Open, Step(charge, "The tomb", "Entrance").State);
        Assert.Equal(StoryLogState.Unknown, Step(charge, "The tomb", "Generator").State);
        var open = Run(StoryOptions.Act1, 3, Act1.TombOpen, Tomb.Powered);
        Assert.True(Step(open, "The tomb", "Generator").Done);
        Assert.Equal(StoryLogState.Open, Step(open, "The tomb", "Guardian defeated").State);
        Assert.Equal(StoryLogState.Unknown, Step(open, "The tomb", "Vault: the record").State);
    }

    [Fact]
    public void The_first_night_fills_in_as_it_goes_and_is_done_from_the_morning()
    {
        var start = Run(StoryOptions.Act1, 0);
        var night = Goal(start, "The first night");
        Assert.False(night.Done);
        Assert.Equal(StoryLogState.Open, night.Steps[0].State);
        Assert.Equal(StoryLogState.Unknown, Step(start, "The first night", "Power cells").State);
        // The day's goals are L-7's plan of the morning: not named before.
        Assert.False(Goal(start, "Graveyard").Known);

        start.Flags.Add(Act1.Out);
        start.Flags.Add(StoryMarks.Done(Act1.Cells[1].Name));
        var cells = Step(start, "The first night", "Power cells");
        Assert.Equal((1, Act1.Cells.Count, StoryLogState.Open), (cells.Have, cells.Of, cells.State));

        var morning = Run(StoryOptions.Act1, 3);
        Assert.True(Goal(morning, "The first night").Complete);
        Assert.True(Goal(morning, "The wreck").Known);
        // The graveyard is not an order of the morning: it is named once the trio comes upon it.
        Assert.False(Goal(morning, "Graveyard").Known);
    }

    [Fact]
    public void A_core_taken_stands_in_the_log_and_still_does_after_the_checkpoint_is_loaded_again()
    {
        var world = Act(3);
        var run = world.Story!;
        for (var i = 0; i < 2 * GameWorld.TicksPerSecond; i++)
            world.Step();
        Assert.Equal(0, Step(run, "Graveyard", "Old Grunts' cores").Have);

        var wreck = Act1.GraveWrecks[1];
        var hero = world.HeroOf(run.Locator)!;
        hero.Position = wreck.At + new Vector2(0, 2);
        hero.Path.Clear();
        world.Issue(new StoryUseCommand(Race.Red, StoryField.Target + wreck.Name));
        for (var i = 0; i < (Act1.StripSeconds + 1) * GameWorld.TicksPerSecond; i++)
            world.Step();
        Assert.Equal(1, Step(run, "Graveyard", "Old Grunts' cores").Have);

        // Loaded again: a fresh match from the checkpoint with what the story kept, and nothing else.
        var again = Act(3, [.. run.Salvage]).Story!;
        var cores = Step(again, "Graveyard", "Old Grunts' cores");
        Assert.Equal((1, 4), (cores.Have, cores.Of));
        Assert.False(Goal(again, "Graveyard").Done);
    }

    [Fact]
    public void Act_2_lists_the_hull_and_the_bridgehead()
    {
        var start = Run(StoryOptions.Act2, 0);
        Assert.Equal(["The torn-off hull", "The bridgehead at the pod"], StoryLog.Of(start).Select(g => g.Title));
        Assert.False(Goal(start, "The bridgehead at the pod").Known);
        Assert.Equal(StoryLogState.Open, Step(start, "The torn-off hull", "Hull reached").State);

        var clamp = Act2.Clamps[0];
        var wall = Act2.Sites.First(s => !s.Light);
        var later = Run(StoryOptions.Act2, 2, clamp.Kept, Act2.Clamps[1].Lost, Act2.Blueprint, Act2.DozerKept, wall.Kept);
        Assert.True(Goal(later, "The torn-off hull").Done);
        var freed = Step(later, "The torn-off hull", "Machines freed");
        Assert.Equal((2, Act2.Clamps.Count), (freed.Have, freed.Of));
        Assert.True(Step(later, "The bridgehead at the pod", "Dozer").Done);
        Assert.Equal(1, Step(later, "The bridgehead at the pod", "Barricades").Have);
        Assert.Equal(StoryLogState.Open, Step(later, "The bridgehead at the pod", "Night raid").State);
        Assert.True(Goal(Run(StoryOptions.Act2, 4), "The bridgehead at the pod").Done);
    }

    [Fact]
    public void The_prologue_has_no_log()
    {
        Assert.Empty(StoryLog.Of(Run(StoryOptions.Prologue, 0)));
    }

[Fact]
    public void Every_text_of_the_log_has_its_German()
    {
        string Repo(string path) => Path.Combine(RepoPaths.OriginalDataFolder(), "..", "..", path);
        var known = Regex.Matches(File.ReadAllText(Repo("game/lang/de.po")), @"^msgid ""((?:[^""\\]|\\.)*)""", RegexOptions.Multiline)
            .Select(m => Regex.Unescape(m.Groups[1].Value)).ToHashSet();
        // Every goal and step of every chapter's log, whatever its state.
        var texts = new[] { StoryOptions.Act1, StoryOptions.Act2, StoryOptions.Tomb }
            .SelectMany(chapter => StoryLog.Of(Run(chapter, 0)))
            .SelectMany(goal => goal.Steps.Select(s => s.Text).Prepend(goal.Title)).Distinct().ToList();
        Assert.True(texts.Count >= 40);
        Assert.DoesNotContain(texts, t => !known.Contains(t));
        // The HUD's own words round it (StoryHud.Log) and the key's name on the keys' page.
        Assert.DoesNotContain(new[] { "Quest log", "[{0}] close", "all done", "done, more to find", "side goal", "open" }, t => !known.Contains(t));
    }
}
