using System.Text.Json;
using Godot;
using Machines.Sim.Story;

namespace Machines.Game;

// The story's progress on disk and in the menus: its file, its words and the way a chapter starts from it.
public sealed partial class StoryProgress
{
    private static readonly JsonSerializerOptions Json = new() { WriteIndented = true };

    public static string FilePath => System.IO.Path.Combine(Game.SaveFolder, "story.json");

    /// <summary>What is saved, or a story not yet begun when there is no file or it cannot be read.</summary>
    public static StoryProgress Load()
    {
        try
        {
            if (!File.Exists(FilePath))
                return new();
            if (FromJson(File.ReadAllText(FilePath), Json) is { } read)
                return read;
            // A save of the checkpoints before stage 7: its numbers meant other places, so the story starts afresh.
            GD.Print("story progress of an older checkpoint numbering dropped: the story starts afresh");
            return new();
        }
        catch (Exception exception) when (exception is IOException or JsonException or UnauthorizedAccessException)
        {
            GD.PushWarning($"story progress not read: {exception.Message}");
            return new();
        }
    }

    /// <summary>The path of the saved game the story goes on from (<see cref="LastSave"/>), if it is there.</summary>
    [System.Text.Json.Serialization.JsonIgnore]
    public string? SavedGame => LastSave is { } name && System.IO.Path.Combine(Game.SaveFolder, System.IO.Path.GetFileName(name)) is var file && File.Exists(file) ? file : null;

    public void Save()
    {
        try
        {
            Directory.CreateDirectory(Game.SaveFolder);
            File.WriteAllText(FilePath, JsonSerializer.Serialize(this, Json));
        }
        catch (Exception exception) when (exception is IOException or UnauthorizedAccessException)
        {
            GD.PushWarning($"story progress not saved: {exception.Message}");
        }
    }

    /// <summary>A chapter's title as the menus and the loading screen show it, in the player's language.</summary>
    public static string Title(string chapter) => chapter switch
    {
        StoryOptions.Prologue => Lang.T("Prologue"),
        StoryOptions.Act1 => Lang.T("Act 1"),
        StoryOptions.Act2 => Lang.T("Act 2"),
        StoryOptions.Tomb or StoryOptions.Bunker => Lang.T("Act 1"),
        _ => chapter,
    };

    /// <summary>A chapter's name under its title: the prologue is "Fault", the ship's word for L-7.</summary>
    public static string Subtitle(string chapter) => chapter switch
    {
        StoryOptions.Prologue => Lang.T("Fault"),
        StoryOptions.Act1 => Lang.T("Stranded"),
        StoryOptions.Act2 => Lang.T("The Wreck"),
        StoryOptions.Tomb => Lang.T("The Tomb"),
        StoryOptions.Bunker => Lang.T("The Bunker"),
        _ => "",
    };

    /// <summary>The loading screen's line for a chapter: "PROLOGUE – FAULT".</summary>
    public static string Heading(string chapter) =>
        (Subtitle(chapter) is { Length: > 0 } name ? $"{Title(chapter)} – {name}" : Title(chapter)).ToUpperInvariant();

    /// <summary>
    /// Starts a chapter from a checkpoint behind the loading screen, noting it as the one to continue. The menus' Story page
    /// and the HUD's way back to the checkpoint come here.
    /// </summary>
    public static void Play(SceneTree tree, StoryOptions options)
    {
        var progress = Load();
        progress.Reached(options.Chapter, options.Checkpoint);
        // A match of its own: the save before it is no longer where the story stands.
        progress.LastSave = null;
        progress.Save();
        MatchRequest.Current = MatchRequest.ForStory(options);
        LoadingScreen.Show(tree, Heading(options.Chapter), Lang.T("STORY"));
    }
}
