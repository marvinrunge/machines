using Godot;

namespace Machines.Game;

/// <summary>
/// Whether this build offers the story (user 2026-12-12: "Mach eine neue Release Version aber deaktiviere die story
/// vorerst"). The standard download closes it: no Story button under Single Player, no "Story together" in the lobby, no
/// story rooms in its list, no story keys page and no story rows in the options. A build closes it when its variant.txt
/// says standard (<see cref="AssetDownload.Variant"/>, written by tools/release/build-windows.sh and build-linux.sh) or
/// when it was exported with the feature no_story (custom_features in game/export_presets.cfg, as the standard builds
/// were up to 0.9.3). Since the story came into main its preset no longer carries no_story, so the variant decides: the
/// experimental download keeps the story, and a run from the editor or the checkout, which has no variant, keeps it too,
/// so the play tests go on. MACHINES_STORY=1 opens it in a released build, MACHINES_STORY=0 closes it anywhere (for
/// checks). To release the story in the standard download, take the variant's check out of here.
/// </summary>
public static class StoryGate
{
    public static bool Open { get; } = System.Environment.GetEnvironmentVariable("MACHINES_STORY") switch
    {
        "1" => true,
        "0" => false,
        _ => !OS.HasFeature("no_story") && AssetDownload.Variant(Paths.Root) != "standard",
    };
}
