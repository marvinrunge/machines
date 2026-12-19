using Godot;
using Machines.Net;
using Machines.Sim.Story;
using Machines.Sim.World;

namespace Machines.Game;

// The story's saved games (user 2026-12-16: "ganz normale Saves", which restore the exact state and go on at the very
// place, instead of checkpoints). A save holds the world as it stands (WorldState) and the story's progress with it. The
// game saves by itself at every checkpoint and find, as a level is entered and on leaving (not by the clock: user 2026-12-19,
// "Jede Minute soll nicht gespeichert werden");
// the player saves in the menu whenever they like. Continue on the story page and the card after a defeat load the last
// save. Online the story still goes on from its checkpoints, in a room.
public partial class Game
{
    /// <summary>The save the game keeps by itself, and the one before it.</summary>
    public const string StoryAutosave = "Story Autosave", StoryAutosaveBefore = "Story Autosave 2";

    /// <summary>How long it must have been calm for a save by the clock (only for checks, <see cref="AutosaveAsked"/>).</summary>
    private const double AutosaveCalm = 3;

    /// <summary>
    /// For checks: MACHINES_AUTOSAVE=&lt;seconds&gt; saves that often as well, and while pictures are taken too. Otherwise the game
    /// saves only when something asks for it (<see cref="SaveStorySoon"/>), never by the clock.
    /// </summary>
    private static readonly double? AutosaveAsked = double.TryParse(System.Environment.GetEnvironmentVariable("MACHINES_AUTOSAVE"),
        System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out var seconds) ? seconds : null;

    private static readonly double AutosaveEvery = AutosaveAsked ?? double.PositiveInfinity;

    // The seconds since the last save, and since something last was after the trio.
    private double _sinceSave, _calmFor;

    // A save is due as soon as the match may be saved (a checkpoint, a find), calm or not.
    private bool _saveDue = true;

    // The match goes on from a saved state: the view shows what was done before as done.
    private bool _putBack;

    /// <summary>Whether the match goes on from a saved state: how its keys work was told before.</summary>
    public bool PutBackFromSave => _putBack;

    // The last save still being written.
    private static Task _writing = Task.CompletedTask;

    /// <summary>The checkpoint the story stands at as the match begins: the one it was started from, or a saved game's own.</summary>
    private int StoryFrom => World.Story is not { } story ? 0 : _putBack ? story.Checkpoint : story.Options.Checkpoint;

    /// <summary>Whether a story match may be saved now: not under a film, before the match shows or once the chapter is over.</summary>
    private bool CanSaveStory => World.Story is { Over: false, Travel: null } && !InCutscene && !Hidden && !_act1LandingAsked && _act1Black is null && !CutsceneOnly;

    /// <summary>
    /// The state of a story's saved game put into the world just built for it. Where it does not fit this version of the game
    /// any more, the story goes on from the checkpoint the save had reached, with all it had kept: that match is built
    /// instead, and its request returned.
    /// </summary>
    private MatchRequest PutBack(MatchRequest request, Replay saved)
    {
        try
        {
            WorldState.Load(World, saved.UnpackedState());
            _putBack = true;
            GD.Print($"story: saved game put back at tick {World.Tick}, checksum {World.Checksum():x16}");
            return request;
        }
        catch (Exception exception) when (exception is StateMismatchException or IOException or InvalidDataException or NotSupportedException)
        {
            GD.PushWarning($"story: the saved game does not fit this version ({exception.Message}): on from its checkpoint");
            var story = saved.Match.Options.Story!;
            var progress = StoryProgress.Load();
            var (chapter, checkpoint) = progress.Chapter == story.Chapter ? progress.Next : (story.Chapter, story.Checkpoint);
            var instead = MatchRequest.ForStory(progress.Options(chapter, checkpoint) with { Entry = checkpoint == story.Checkpoint ? story.Entry : "" });
            MatchRequest.Current = instead;
            World = MatchSetup.Create(Paths.Data, instead.Scenario, instead.Planet, instead.Players, _seed, instead.Options);
            return instead;
        }
    }

    /// <summary>
    /// What the view cannot read from a world put back by itself: the scenario's props that are gone or were carried off since
    /// (those carried get their model where they stand now, FollowCrates), the ship's list and its alarm.
    /// </summary>
    private void ShowPutBack()
    {
        if (!_putBack || World.Story is not { } story)
            return;
        if (_artefactSection is { } section && World.Deck is null)
        {
            var active = section.Types.Where(t => t.Active).Select(t => t.Name).ToHashSet();
            foreach (var index in _artefactModels.Keys.Where(i => i < section.Placements.Count && active.Contains(section.Placements[i].TypeName)).ToList())
            {
                var was = section.Placements[index].Position;
                if (World.FindTarget(Artefact.IdBase + index) is Artefact { IsDead: false } standing
                    && System.Numerics.Vector2.DistanceSquared(standing.Position, new(was.X, was.Y)) <= 0.01f)
                    continue;
                _artefactModels.Remove(index, out var model);
                model!.QueueFree();
            }
        }
        // The list the last beat that tilted the view left it at.
        var tilted = story.Director.Script.Where(b => story.Director.Fired.ContainsKey(b.Name) && b.Then.Any(t => t is Then.Tilt))
            .OrderBy(b => story.Director.Fired[b.Name]).LastOrDefault();
        if (tilted?.Then.OfType<Then.Tilt>().Last() is { } tilt)
            Tilt = new CameraTilt(tilt.Roll, tilt.Pitch, Sway: tilt.Roll > 6 ? 0.8f : 0);
        if (story.Flags.Contains(StoryMarks.Alarm))
            StoryAudio.SetLayer("amb_alarm_klaxon", true, -14);
    }

    /// <summary>The next moment it can, the game saves by itself: something was reached or found that should not be lost.</summary>
    public void SaveStorySoon() => _saveDue = true;

    /// <summary>Each frame: the game saves by itself when it is due (and by the clock only when a check asks for it).</summary>
    private void FollowStorySaves(double delta)
    {
        if (World.Story is not { } story || !Autosaves)
            return;
        _sinceSave += delta;
        _calmFor = Calm(story) ? _calmFor + delta : 0;
        if (!CanSave || _runTime < 1 || !_saveDue && (_sinceSave < AutosaveEvery || _calmFor < AutosaveCalm))
            return;
        AutosaveStory(wait: false);
    }

    /// <summary>Whether this match saves by itself: the story played alone, but not while pictures are taken (<see cref="AutosaveAsked"/>).</summary>
    private bool Autosaves => !Online && !Watching && World.Story is { Options.Unscripted: false }
        && (string.IsNullOrEmpty(System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT")) || AutosaveAsked is not null);

    /// <summary>
    /// Whether nothing is after the trio: nobody attacks it or has an eye on it, no countdown runs, every Grunt stands and the
    /// Locator is not nearly gone. A save of the game's own must not be one the trio cannot get out of.
    /// </summary>
    private bool Calm(StoryRun story) =>
        World.HeroOf(story.Locator) is { } hero && hero.HitPoints * 3 >= hero.MaxHitPoints && !StoryFight()
        && story.Seats.All(seat => World.HeroOf(seat) is { } one && World.StorySuspicionOf(one.Id) < 0.1f)
        && story.Seats.Skip(1).All(seat => !World.CompanionDown(seat))
        && !story.Timers.ContainsKey(StoryMarks.Countdown);

    /// <summary>The game's own save, the last one kept beside it; on leaving (<paramref name="wait"/>) it is written before this returns.</summary>
    private void AutosaveStory(bool wait)
    {
        (_saveDue, _sinceSave) = (false, 0);
        try
        {
            SettleWriting();
            var (file, before) = (SaveFile(StoryAutosave), SaveFile(StoryAutosaveBefore));
            if (File.Exists(file))
                File.Copy(file, before, overwrite: true);
            SaveStory(file, wait);
            if (!wait)
                _hud.Story?.Saved();
        }
        catch (Exception exception) when (exception is IOException or UnauthorizedAccessException or NotSupportedException)
        {
            GD.PushWarning($"story: not saved: {exception.Message}");
        }
    }

    /// <summary>Before the match is left: the story saved where it stands, so that Continue goes on there.</summary>
    private void SaveStoryOnLeaving()
    {
        if (Autosaves && CanSave && _runTime >= 1)
            AutosaveStory(wait: true);
        SettleWriting();
    }

    private static string SaveFile(string name) => System.IO.Path.Combine(SaveFolder, name + SaveExtension);

    /// <summary>Waits for the save still being written.</summary>
    private static void SettleWriting()
    {
        try
        {
            _writing.Wait();
        }
        catch (AggregateException exception)
        {
            GD.PushWarning($"story: not saved: {exception.InnerException?.Message}");
            _writing = Task.CompletedTask;
        }
    }

    /// <summary>The story as it stands written to a file; its progress notes it as the save to go on from.</summary>
    private void SaveStory(string file, bool wait)
    {
        var story = World.Story!;
        Directory.CreateDirectory(SaveFolder);
        var clock = System.Diagnostics.Stopwatch.StartNew();
        // First the state, so that nothing is noted of a save that cannot be made.
        var state = WorldState.Save(World);
        var progress = StoryProgress.Load();
        progress.Reached(story.Options.Chapter, story.Checkpoint);
        progress.Carry(World, story);
        progress.LastSave = System.IO.Path.GetFileName(file);
        var match = MatchRequest.Current.ToMatchInfo(_seed, _session.InputDelay, World.Terrain?.Fingerprint());
        var saved = new Replay(match, [], World.Tick, Story: progress.ToJson(),
            Look: _driven is not null && float.IsFinite(_aimYaw) ? [_aimYaw, _lookPitch] : null);
        GD.Print($"story: saving at tick {World.Tick}, checksum {World.Checksum():x16}, {clock.Elapsed.TotalMilliseconds:0} ms");
        // Written beside it and put in its place when whole, so that a save broken off leaves the last one; then noted.
        void Write()
        {
            (saved with { State = Replay.Pack(state) }).Save(file + ".new");
            File.Move(file + ".new", file, overwrite: true);
        }
        SettleWriting();
        if (wait)
            Write();
        else
            _writing = Task.Run(Write);
        progress.Save();
    }

    /// <summary>The chapter is lost: the last save is loaded; without one (or online) it goes on from its checkpoint.</summary>
    public void FromLastSave()
    {
        SettleWriting();
        if (!Online && StoryProgress.Load().SavedGame is { } file && FilesPage.OpenSaved(GetTree(), file) is null)
            return;
        FromCheckpoint();
    }
}
