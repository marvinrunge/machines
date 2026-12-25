using System.Text.Json;
using Machines.Game;
using Machines.Sim.Story;

namespace Machines.Tests.Story;

/// <summary>
/// The story's progress (game/scripts/StoryProgress.cs, plan WP-K): where Continue and the host's co-op room go on from, a
/// checkpoint reached, and a chapter played to its end with its film and card.
/// </summary>
public class StoryProgressTests
{
    [Fact]
    public void A_story_never_begun_starts_the_prologue_from_its_start()
    {
        var progress = new StoryProgress();
        Assert.False(progress.CanContinue);
        Assert.Equal((StoryOptions.Prologue, 0), progress.Next);
    }

    [Fact]
    public void A_checkpoint_reached_is_where_the_story_goes_on()
    {
        var progress = new StoryProgress();
        progress.Reached(StoryOptions.Prologue, 0);
        progress.Reached(StoryOptions.Prologue, 4);
        Assert.True(progress.CanContinue);
        Assert.Equal((StoryOptions.Prologue, 4), progress.Next);
        Assert.Equal([StoryOptions.Prologue], progress.Begun);
        Assert.Empty(progress.Done);
    }

    [Fact]
    public void A_chapter_played_to_its_end_is_done_and_begins_again_from_its_start()
    {
        var progress = new StoryProgress();
        progress.Reached(StoryOptions.Prologue, 6);
        progress.Finished(StoryOptions.Prologue);
        Assert.True(progress.Ended);
        Assert.Equal([StoryOptions.Prologue], progress.Done);
        // After the prologue, Continue goes on with act 1 from its start.
        Assert.True(progress.CanContinue);
        Assert.Equal((StoryOptions.Act1, 0), progress.Next);

        // Played again: under way until it ends again, still done once.
        progress.Reached(StoryOptions.Prologue, 2);
        Assert.True(progress.CanContinue);
        Assert.Equal((StoryOptions.Prologue, 2), progress.Next);
        progress.Finished(StoryOptions.Prologue);
        Assert.Single(progress.Done);
    }

    [Fact]
    public void Act_1_played_to_its_end_is_done_with_its_card_and_leads_on_into_act_2()
    {
        var progress = new StoryProgress();
        progress.Finished(StoryOptions.Prologue);
        progress.Reached(StoryOptions.Act1, 4);
        progress.Finished(StoryOptions.Act1);
        Assert.Equal([StoryOptions.Prologue, StoryOptions.Act1], progress.Done);
        Assert.True(progress.Ended);
        // Continue goes on with act 2 from its start, as the prologue's led into act 1.
        Assert.True(progress.CanContinue);
        Assert.Equal((StoryOptions.Act2, 0), progress.Next);
        Assert.Equal(StoryOptions.Act2, StoryProgress.After(StoryOptions.Act1));
        // Its card: "Act 1 complete", and act 2 follows; the prologue's as before. Each in German too.
        Assert.Equal(("Act 1 complete", "Act 2 follows: Continue on the Story page."), StoryProgress.Completion(StoryOptions.Act1));
        Assert.Equal(("Prologue complete", "Act 1 follows: Continue on the Story page."), StoryProgress.Completion(StoryOptions.Prologue));
        // Whatever line ends the checkout gave the file (git's autocrlf writes CRLF on Windows).
        var po = File.ReadAllText(Path.Combine(RepoPaths.OriginalDataFolder(), "..", "..", "game", "lang", "de.po")).Replace("\r\n", "\n");
        foreach (var (english, german) in new[] { ("Act 1 complete", "Akt 1 abgeschlossen"), ("Act 2 follows: Continue on the Story page.", "Weiter mit Akt 2: auf der Story-Seite „Weiter“."),
                     ("Stranded", "Gestrandet"), ("The Wreck", "Das Wrack"), ("Act 2: to be continued", "Akt 2 – Fortsetzung folgt") })
            Assert.Contains($"msgid \"{english}\"\nmsgstr \"{german}\"", po);
    }

    [Fact]
    public void Act_2_so_far_stops_at_the_pod_with_its_card_and_goes_on_from_there_not_done()
    {
        var progress = new StoryProgress();
        progress.Finished(StoryOptions.Prologue);
        progress.Finished(StoryOptions.Act1);
        progress.Reached(StoryOptions.Act2, 0);
        progress.Reached(StoryOptions.Act2, 2);
        // The stage's end (Game.FollowStoryEnd): a chapter to be continued is not noted done; it goes on from its checkpoint.
        Assert.True(StoryProgress.ToBeContinued(StoryOptions.Act2));
        Assert.False(StoryProgress.ToBeContinued(StoryOptions.Act1));
        Assert.Equal((StoryOptions.Act2, 2), progress.Next);
        Assert.DoesNotContain(StoryOptions.Act2, progress.Done);
        Assert.Equal(("Act 2: to be continued", "The rift into the wreck is coming."), StoryProgress.Completion(StoryOptions.Act2));
        // A recruit destroyed is no longer kept.
        Assert.True(progress.AddSalvaged("recruit:grunt1@hull_clamp_a"));
        Assert.True(progress.RemoveSalvaged("recruit:grunt1@hull_clamp_a"));
        Assert.Empty(progress.Salvaged);
    }

    [Fact]
    public void The_options_carry_the_checkpoint()
    {
        var progress = new StoryProgress();
        progress.Reached(StoryOptions.Prologue, 3);
        var (chapter, checkpoint) = progress.Next;
        var options = progress.Options(chapter, checkpoint);
        Assert.Equal((StoryOptions.Prologue, 3), (options.Chapter, options.Checkpoint));
    }

    [Fact]
    public void A_file_that_names_the_grunts_otherwise_still_loads_and_its_names_go_nowhere()
    {
        // Saved while the story page had its two name fields (play test 2026-12-12, G-01: they are gone, the Grunts are Ike
        // and Bob): the file is read as any other, past its names.
        var old = """
            { "Chapter": "akt1", "Checkpoint": 4, "Begun": ["prolog", "akt1"], "Done": ["prolog"], "Ended": false, "BootSeen": true,
              "CheckpointVersion": 2, "Salvaged": ["chassis:grunt2"], "Scrap": 12.5, "IkeName": "Rost", "BobName": "Bolzen", "Difficulty": 1 }
            """;
        var progress = StoryProgress.FromJson(old)!;

        Assert.Equal((StoryOptions.Act1, 4), progress.Next);
        Assert.Equal([StoryOptions.Prologue], progress.Done);
        Assert.Equal((true, 12.5f), (progress.BootSeen, progress.Scrap));
        // The chapter goes on with what the file kept, the same as from a file that never named them.
        var options = progress.Options(StoryOptions.Act1, 4);
        Assert.Equal((4, 12.5f), (options.Checkpoint, options.Scrap));
        Assert.Equal(["chassis:grunt2"], options.Salvage);
        var named = "\"IkeName\": \"Rost\", \"BobName\": \"Bolzen\", ";
        Assert.Contains(named, old);
        Assert.Equal(StoryProgress.FromJson(old.Replace(named, ""))!.Options(StoryOptions.Act1, 4), options);
        // Saved again, the file has them no more.
        var text = JsonSerializer.Serialize(progress);
        Assert.All((string[])["IkeName", "BobName", "Rost", "Bolzen"], word => Assert.DoesNotContain(word, text));
    }

    [Fact]
    public void The_file_keeps_what_was_reached_and_nothing_worked_out()
    {
        var progress = new StoryProgress();
        progress.Reached(StoryOptions.Prologue, 6);
        progress.Finished(StoryOptions.Prologue);
        var text = JsonSerializer.Serialize(progress);
        Assert.DoesNotContain("CanContinue", text);
        Assert.DoesNotContain("Next", text);
        var back = JsonSerializer.Deserialize<StoryProgress>(text)!;
        Assert.True(back.Ended);
        Assert.Equal([StoryOptions.Prologue], back.Done);
        Assert.Equal((StoryOptions.Act1, 0), back.Next);
    }

    [Fact]
    public void A_file_from_before_stage_7s_checkpoints_is_dropped_and_the_story_starts_afresh()
    {
        // Saved before stage 7 numbered the checkpoints 0–14: without a numbering, or an older one. Its 5 meant another place.
        var old = """{ "Chapter": "prolog", "Checkpoint": 5, "Begun": ["prolog"], "IkeName": "Rost", "BobName": "Bob" }""";
        Assert.Null(StoryProgress.FromJson(old));
        Assert.Null(StoryProgress.FromJson("""{ "CheckpointVersion": 1, "Chapter": "prolog", "Checkpoint": 5 }"""));
        Assert.ThrowsAny<JsonException>(() => StoryProgress.FromJson("{ broken"));
    }

    [Fact]
    public void A_file_of_today_keeps_its_checkpoint_and_the_parts_salvaged()
    {
        var progress = new StoryProgress();
        progress.Reached(StoryOptions.Prologue, 11);
        Assert.True(progress.AddSalvaged("chassis:grunt2"));
        Assert.True(progress.AddSalvaged("weapon:ELECTRIC_CHARGE"));
        Assert.False(progress.AddSalvaged("chassis:grunt2"));
        var back = StoryProgress.FromJson(JsonSerializer.Serialize(progress))!;
        Assert.Equal(StoryProgress.CurrentCheckpoints, back.CheckpointVersion);
        Assert.Equal((StoryOptions.Prologue, 11), back.Next);
        Assert.Equal(["chassis:grunt2", "weapon:ELECTRIC_CHARGE"], back.Salvaged);
    }
}
