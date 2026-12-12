using Godot;
using Machines.Sim.Story;

namespace Machines.Game;

// Act 1's download in the view (Machines.Sim.Story.Act1.Wreck, DownloadStep): while the Dozer's blueprint downloads at the
// stern's console, a ring of light on the ground round it shows how near the Locator has to stay (Act1.DownloadReach).
// Play test 2026-12-12, A1-11: nothing showed that the download runs only by the console, nor how near that is.
public partial class Game
{
    private Decal? _downloadRing;

    /// <summary>The ring's colour while the download runs, and while it waits for the Locator to come back.</summary>
    private static readonly Color DownloadRuns = new(0.25f, 1f, 0.7f, 0.85f), DownloadWaits = new(1f, 0.6f, 0.15f, 0.85f);

    /// <summary>How strongly the ring glows, and how many times a second it blinks while the download waits.</summary>
    private const float DownloadRingGlow = 1.5f, DownloadRingBlink = 1.2f;

    /// <summary>
    /// Each frame: the ring lies round the console while the blueprint downloads and goes once it is done. It is the
    /// wreckage's warning ring (SkyPiece.Ring, its band at 0.86 of its half width, so the decal is 2.3 times the reach
    /// across) in another colour: green while the download runs, amber and blinking while the Locator is too far off
    /// (Act1.TooFarToDownload). It lies on the ground only, deep enough for the field's slopes.
    /// </summary>
    private void FollowDownloadRing(StoryRun story)
    {
        if (!story.Flags.Contains(Act1.Downloading))
        {
            _downloadRing?.QueueFree();
            _downloadRing = null;
            return;
        }
        if (_downloadRing is null)
        {
            AddChild(_downloadRing = new Decal
            {
                Name = "DownloadRing",
                TextureAlbedo = SkyPiece.Ring.Value,
                TextureEmission = SkyPiece.Ring.Value,
                Size = new Vector3(Act1.DownloadReach * 2.3f, 30, Act1.DownloadReach * 2.3f),
                UpperFade = 0.2f,
                LowerFade = 0.2f,
                CullMask = TerrainBuilder.GroundLayer,
            });
            _downloadRing.GlobalPosition = ActorView.World(Act1.DownloadConsole);
        }
        var waits = Act1.TooFarToDownload(World, story);
        _downloadRing.Modulate = waits ? DownloadWaits : DownloadRuns;
        _downloadRing.EmissionEnergy = DownloadRingGlow * (waits ? 0.6f + 0.4f * Mathf.Sin((float)_runTime * Mathf.Tau * DownloadRingBlink) : 1);
    }
}
