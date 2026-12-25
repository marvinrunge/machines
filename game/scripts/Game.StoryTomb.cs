using Godot;
using Machines.Sim.Story;

namespace Machines.Game;

// The tomb of the first prototype (Machines.Sim.Story.Tomb, and its way in on the crash planet, Act1.Tomb.cs): the story
// going on in another chapter when a beat says so (StoryRun.Travel: into the tomb, and out again before its entrance),
// and the cues of both sides. Its walls are the deck's greybox for now (data/planets/grabkammer).
public partial class Game
{
    private bool _travelling;

    /// <summary>
    /// The story goes on in another chapter (StoryRun.Travel): started as a checkpoint is started again, with what the story
    /// kept, the BMUs carried and the entry; online the room is opened again on it (without the entry for now: the trio
    /// comes out at the chapter's checkpoint).
    /// </summary>
    private void FollowStoryTravel()
    {
        if (_travelling || Watching || World.Story is not { Travel: { } travel } story)
            return;
        _travelling = true;
        GD.Print($"story: on to {travel.Chapter} {travel.Checkpoint} {travel.Entry} at {_runTime:0.0}");
        if (Me == story.Locator)
        {
            var progress = StoryProgress.Load();
            // Act 1 goes on into act 2 without a card (user 2026-12-19): it is done, and act 2 the one to continue.
            if (story.Options.Chapter == StoryOptions.Act1 && travel.Chapter == StoryOptions.Act2)
            {
                progress.Finished(StoryOptions.Act1);
                progress.Reached(StoryOptions.Act2, travel.Checkpoint);
            }
            progress.Carry(World, story);
            progress.Save();
        }
        if (Online)
        {
            MultiplayerPage.BackToStoryRoom(travel.Chapter, travel.Checkpoint);
            ExitToMenus();
            return;
        }
        StoryProgress.Play(GetTree(), story.Options with
        {
            Chapter = travel.Chapter,
            Checkpoint = travel.Checkpoint,
            Entry = travel.Entry ?? "",
            Salvage = [.. story.Salvage],
            Scrap = story.Scrap,
            Seen = story.Seen,
            Outfits = StoryParts.Outfits(World, story),
        });
    }

    private Node3D? _tombSpider;
    private bool _tombSpiderLaid;

    /// <summary>
    /// Prototype 0 in the tomb's vault (Tomb.Spider): the old Locator spider lying weathered at its find, once, while it is
    /// not taken; taken, it is gone (L-7 puts it on at the pod's hangar).
    /// </summary>
    private void FollowTombSpider()
    {
        if (World.Story is not { } run || run.Options.Chapter != StoryOptions.Tomb || World.Deck is not { } deck)
            return;
        var taken = run.Salvage.Contains(Tomb.Spider);
        if (!_tombSpiderLaid)
        {
            _tombSpiderLaid = true;
            if (!taken)
                _tombSpider = GraveFind("spider", deck.Marker(Tomb.SpiderSpot).Position, 0.15f);
            GD.Print($"tomb: prototype 0 {(taken ? "taken already" : _tombSpider is { } laid ? $"laid at {laid.GlobalPosition}" : "has no model")}");
        }
        if (taken && _tombSpider is { } body)
        {
            _effects.SparkShower(body.GlobalPosition + Vector3.Up * 0.8f, Vector3.Up, 20);
            body.QueueFree();
            _tombSpider = null;
        }
    }

    /// <summary>The tomb's cues, inside it and on its way in on the crash planet.</summary>
    private bool StoryCueTomb(string[] words, Vector3 at)
    {
        if (World.Story is not { } run)
            return false;
        // The bunker under the graveyard is the same kind of level (Machines.Sim.Story.Bunker).
        var inside = run.Options.Chapter is StoryOptions.Tomb or StoryOptions.Bunker;
        switch (words)
        {
            case ["travel", var to] when to != StoryOptions.Act2:
                StoryAudio.Play("console_chirp", at);
                return true;
            case ["travel", _]:
                return true;
            case ["charge", "carried", var seat]:
                StoryAudio.Play("clamp_release", at);
                GD.Print($"act 1: the big charge carried by seat {seat} at {_runTime:0.0}");
                return true;
            case ["charge", "lost"]:
                GD.Print($"act 1: the big charge went off at {_runTime:0.0}");
                return true;
            case ["charge", "set"]:
                StoryAudio.Play("console_chirp", at);
                return true;
            case ["bunker"]:
                GD.Print($"bunker: entered at {_runTime:0.0}");
                return true;
            // The workshop's station used (Machines.Sim.Story.Workshop): the hangar on the Locator's screen.
            case ["hangar"] when inside:
                StoryAudio.Play("console_chirp", at);
                if (run.Locator == Me && !Watching)
                    OpenStoryHangar();
                return true;
            case ["tomb"]:
                GD.Print($"tomb: entered at {_runTime:0.0}");
                return true;
            case ["spot", var spot] when inside && (Tomb.IsTombSpot(spot) || Bunker.IsBunkerSpot(spot)):
                _effects.SparkShower(at + Vector3.Up * 0.8f, Vector3.Up, spot == Tomb.GeneratorSpot ? 36 : 14);
                return true;
            case ["kept", var find] when inside:
                StoryAudio.Play(find.StartsWith("lore:", System.StringComparison.Ordinal) ? "console_chirp" : "strip_snap", at);
                AnnounceStoryFind(find);
                // The host keeps what was found at once, as act 1 does (Game.StoryAct1.Day).
                if (Me == run.Locator && !Watching)
                {
                    var progress = StoryProgress.Load();
                    if (progress.AddSalvaged(find))
                        progress.Save();
                    SaveStorySoon();
                }
                return true;
        }
        return false;
    }
}
