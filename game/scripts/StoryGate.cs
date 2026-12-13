using Godot;

namespace Machines.Game;

/// <summary>
/// Whether this build offers the story (user 2026-12-12: "Mach eine neue Release Version aber deaktiviere die story
/// vorerst"). The released game is exported with the feature no_story (custom_features in game/export_presets.cfg), which
/// closes it: no Story button under Single Player, no "Story together" in the lobby, no story rooms in its list, no story
/// keys page and no story rows in the options. A run from the editor or the checkout has no such feature and keeps the
/// story, so the play tests go on. MACHINES_STORY=1 opens it in a released build, MACHINES_STORY=0 closes it anywhere (for
/// checks). To release the story again, take no_story out of the preset.
/// </summary>
public static class StoryGate
{
    public static bool Open { get; } = System.Environment.GetEnvironmentVariable("MACHINES_STORY") switch
    {
        "1" => true,
        "0" => false,
        _ => !OS.HasFeature("no_story"),
    };
}
