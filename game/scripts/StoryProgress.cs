using Machines.Sim.Story;

namespace Machines.Game;

/// <summary>
/// How far the story has come, kept in <c>saves/story.json</c> (StoryProgress.Files.cs): the chapter played last and the
/// checkpoint reached in it, the chapters begun and played to their end, and what the story kept. The story page's
/// Continue and the co-op room the host opens start from it; a chapter goes on from its checkpoint as the deck's script
/// sets the world up for it (Prologue.SetUp). Only the host's (the Locator's) game writes it. This part is plain data and
/// rules, linked into the tests.
/// </summary>
/// <remarks>
/// A file saved while the story page let the host name the Grunts holds <c>IkeName</c> and <c>BobName</c>. They are Ike and
/// Bob now, always (play test 2026-12-12, G-01), so the progress has no place for names: such a file is read past them as
/// any other, and is written without them the next time it is saved.
/// </remarks>
public sealed partial class StoryProgress
{
    /// <summary>The chapter played last; null before the story was ever begun.</summary>
    public string? Chapter { get; set; }

    /// <summary>The last checkpoint reached in <see cref="Chapter"/>.</summary>
    public int Checkpoint { get; set; }

    /// <summary>Every chapter begun, in the order begun: the chapter list offers these.</summary>
    public List<string> Begun { get; set; } = [];

    /// <summary>Every chapter ever played to its end (its film and card seen), in the order first done.</summary>
    public List<string> Done { get; set; } = [];

    /// <summary>Whether <see cref="Chapter"/> was played to its end the last time: nothing of it is left to continue.</summary>
    public bool Ended { get; set; }

    /// <summary>
    /// Whether this player has seen the Locator's boot in its clamp to its end once: from then on it may be skipped (Esc held),
    /// the first time not.
    /// </summary>
    public bool BootSeen { get; set; }

    /// <summary>
    /// How the checkpoints of this file are numbered: <see cref="CurrentCheckpoints"/> since stage 7 (0–14). A file of an older
    /// numbering, or one without it, is not read at all (<see cref="FromJson"/>): nothing was played for real before.
    /// </summary>
    public int CheckpointVersion { get; set; } = CurrentCheckpoints;

    /// <summary>The checkpoints' numbering of today: 2, stage 7's 0–14.</summary>
    public const int CurrentCheckpoints = 2;

    /// <summary>What the Locator stripped and marked in the wreck for act 2, in the order stripped (plan stufe7 §7; act 2 reads it).</summary>
    public List<string> Salvaged { get; set; } = [];

    /// <summary>A part stripped in the wreck is kept, once; the host's game saves it as it happens. True when it is new.</summary>
    public bool AddSalvaged(string id)
    {
        if (Salvaged.Contains(id))
            return false;
        Salvaged.Add(id);
        return true;
    }

    /// <summary>
    /// The BMUs the trio carried at its last checkpoint or chapter's end, or when it started again from a checkpoint (the
    /// host's; StoryOptions.Scrap): a chapter after the prologue starts with them.
    /// </summary>
    public float Scrap { get; set; }

    /// <summary>
    /// What the story has seen of the crash planet's map (StoryFog.Text; play test 2026-12-12, A1-01: the fog of war belongs
    /// to the saved game): acts 1 and 2 start with it uncovered (StoryOptions.Seen). Empty with nothing seen.
    /// </summary>
    public string Seen { get; set; } = "";

    /// <summary>What the trio wore when the progress was last noted (StoryOptions.Outfits): a chapter from act 1's morning on starts so.</summary>
    public List<string> Outfits { get; set; } = [];

    /// <summary>The saved game the story goes on from (its file's name in saves/), the last made or loaded; null once a chapter was started instead.</summary>
    public string? LastSave { get; set; }

    /// <summary>This progress as a saved game carries it.</summary>
    public string ToJson() => System.Text.Json.JsonSerializer.Serialize(this);

    /// <summary>
    /// The progress a saved game carries, taken up again in place of <paramref name="now"/>: what was kept, gathered and worn
    /// goes back to what it was then; the chapters once begun or done, the boot once seen and the difficulty chosen stay.
    /// </summary>
    public static StoryProgress TakenUp(string saved, StoryProgress now, string file)
    {
        var then = FromJson(saved) ?? now;
        then.Begun = [.. then.Begun.Union(now.Begun)];
        then.Done = [.. then.Done.Union(now.Done)];
        then.BootSeen |= now.BootSeen;
        then.Difficulty = now.Difficulty;
        then.LastSave = file;
        return then;
    }

    /// <summary>What a run carries besides its finds, noted: its BMUs, the map it uncovered and, once the hangar works, what the trio wears.</summary>
    public void Carry(Machines.Sim.World.GameWorld world, StoryRun run)
    {
        (Scrap, Seen) = (run.Scrap, run.Seen);
        if (run.Options.Chapter != StoryOptions.Prologue && (run.Options.Chapter != StoryOptions.Act1 || run.Checkpoint >= 3))
            Outfits = [.. StoryParts.Outfits(world, run)];
    }

    /// <summary>A find the story kept is gone again (act 2's recruit destroyed: it is kept lost instead). True when it was kept.</summary>
    public bool RemoveSalvaged(string id) => Salvaged.Remove(id);

    /// <summary>
    /// The progress a file holds, or null when it is of an older checkpoint numbering (before stage 7, or without one): such
    /// a save is dropped and the story starts afresh. Throws <see cref="System.Text.Json.JsonException"/> on a broken file.
    /// </summary>
    public static StoryProgress? FromJson(string text, System.Text.Json.JsonSerializerOptions? options = null)
    {
        using (var document = System.Text.Json.JsonDocument.Parse(text))
        {
            if (!document.RootElement.TryGetProperty(nameof(CheckpointVersion), out var version)
                || version.ValueKind != System.Text.Json.JsonValueKind.Number || version.GetInt32() < CurrentCheckpoints)
                return null;
        }
        return System.Text.Json.JsonSerializer.Deserialize<StoryProgress>(text, options);
    }

    /// <summary>The chapters there are, in order, as the chapter list shows them.</summary>
    public static IReadOnlyList<string> Chapters { get; } = [StoryOptions.Prologue, StoryOptions.Act1, StoryOptions.Act2];

    /// <summary>Whether there is a chapter to go on with: one begun and not yet played to its end, or the one after a chapter played to its end.</summary>
    [System.Text.Json.Serialization.JsonIgnore]
    public bool CanContinue => Chapter is not null && (!Ended || After(Chapter) is not null);

    /// <summary>
    /// What the card after a chapter's end says (StoryDoneCard, in English: the card translates it): the chapter done, and a
    /// line on what comes after it (empty for none).
    /// </summary>
    public static (string Title, string Next) Completion(string chapter) => chapter switch
    {
        StoryOptions.Prologue => ("Prologue complete", "Act 1 follows: Continue on the Story page."),
        StoryOptions.Act1 => ("Act 1 complete", "Act 2 follows: Continue on the Story page."),
        // Act 2 so far only to the squad back at the pod: section 2 ("Brückenkopf") is to come (ToBeContinued).
        StoryOptions.Act2 => ("Act 2: to be continued", "The rift into the wreck is coming."),
        _ => ("Chapter complete", ""),
    };

    /// <summary>
    /// Whether a chapter's end is only where it stops for now (act 2, until its section 2 is built): its card says so, but the
    /// chapter is not noted as done; it stays the one to continue, from the checkpoint it stopped at.
    /// </summary>
    public static bool ToBeContinued(string chapter) => chapter == StoryOptions.Act2;

    /// <summary>The chapter after <paramref name="chapter"/> in <see cref="Chapters"/>; null after the last.</summary>
    public static string? After(string chapter) =>
        Chapters.ToList().IndexOf(chapter) is var at && at >= 0 && at + 1 < Chapters.Count ? Chapters[at + 1] : null;

    /// <summary>
    /// The chapter and checkpoint a story goes on from (the story page's Continue, a co-op room the host opens): the last
    /// reached; once a chapter was played to its end, the next from its start (or the last again, when it was the last).
    /// </summary>
    [System.Text.Json.Serialization.JsonIgnore]
    public (string Chapter, int Checkpoint) Next =>
        Chapter is null ? (StoryOptions.Prologue, 0)
        : !Ended ? (Chapter, Checkpoint)
        : (After(Chapter) ?? Chapter, 0);

    /// <summary>A chapter played to its end: noted as done, nothing left of it to continue; begun again, it starts from its start.</summary>
    public void Finished(string chapter)
    {
        if (!Begun.Contains(chapter))
            Begun.Add(chapter);
        if (!Done.Contains(chapter))
            Done.Add(chapter);
        (Chapter, Checkpoint, Ended, LastSave) = (chapter, 0, true, null);
    }

    /// <summary>A chapter is begun or reached a checkpoint: it is the one to continue, from there.</summary>
    public void Reached(string chapter, int checkpoint)
    {
        (Chapter, Checkpoint) = (chapter, checkpoint);
        if (!Begun.Contains(chapter))
            Begun.Add(chapter);
        // Played again from its start, a checkpoint or a save: it is under way until it ends again.
        Ended = false;
    }

    /// <summary>
    /// The options a chapter starts with from <paramref name="checkpoint"/>, with the difficulty chosen and, after the
    /// prologue, what the story kept (<see cref="Salvaged"/>: the trio's parts, StoryOptions.Salvage).
    /// </summary>
    public StoryOptions Options(string chapter, int checkpoint) =>
        new()
        {
            Chapter = chapter, Checkpoint = checkpoint,
            Difficulty = AskedDifficulty ?? Difficulty,
            Salvage = chapter == StoryOptions.Prologue ? [] : [.. Salvaged],
            Scrap = chapter == StoryOptions.Prologue ? 0 : Scrap,
            Seen = chapter == StoryOptions.Prologue ? "" : Seen,
            Outfits = chapter == StoryOptions.Prologue ? [] : [.. Outfits],
        };

    /// <summary>
    /// The story's difficulty for one run, when MACHINES_STORY_DIFFICULTY=easy|normal|hard asks for one; null otherwise, and
    /// the story page's choice (<see cref="Difficulty"/>) holds.
    /// </summary>
    public static StoryDifficulty? AskedDifficulty =>
        Enum.TryParse<StoryDifficulty>(System.Environment.GetEnvironmentVariable("MACHINES_STORY_DIFFICULTY"), ignoreCase: true, out var asked)
            ? asked : null;

    /// <summary>The story's difficulty as the story page sets it (StoryOptions.Difficulty): Normal until the player picks another.</summary>
    public StoryDifficulty Difficulty { get; set; } = StoryDifficulty.Normal;
}
