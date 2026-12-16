using Godot;
using Machines.Sim.Story;

namespace Machines.Game;

/// <summary>
/// The story's page in the menus: the chapter played last and when it was saved, the difficulty, and Continue (the last
/// saved game, exactly where it was left; without one the checkpoint reached), Load Game, New (the prologue from its start), Chapters (a chapter begun, from its start) and Back. The trio
/// is always L-7, Ike and Bob: the page had a field for each Grunt's name until the play test of 2026-12-12 (G-01) asked
/// for the names to be fixed. MACHINES_MENU_SCREENSHOT=&lt;png&gt;,story shows it.
/// </summary>
public partial class StoryPage(MenuScreens screens) : MenuPage(screens.ShowSinglePlayer)
{
    private readonly StoryProgress _progress = StoryProgress.Load();

    protected override void Build()
    {
        var page = Column(Gap);
        AddChild(page);
        page.AddChild(Heading("Story"));
        var columns = Line(Gap);
        columns.SizeFlagsVertical = SizeFlags.ExpandFill;
        page.AddChild(columns);

        var chapter = _progress.Chapter ?? StoryOptions.Prologue;
        var about = new ChipPanel { SizeFlagsHorizontal = SizeFlags.ExpandFill, Padding = 28 };
        var status = _progress.Ended ? StoryDoneCard.Words(chapter).Title
            : _progress.SavedGame is { } saved ? Lang.T("Saved: {0}", File.GetLastWriteTime(saved).ToString("d.M.yyyy, HH:mm", System.Globalization.CultureInfo.InvariantCulture))
            : _progress.CanContinue
            ? _progress.Checkpoint > 0 ? Lang.T("Last checkpoint reached: {0}", _progress.Checkpoint) : Lang.T("Begun, no checkpoint reached yet")
            : Lang.T("Not begun yet");
        about.AddChild(Column(22,
            MenuTheme.Label(StoryProgress.Heading(chapter), 34, MenuTheme.Bright),
            MenuTheme.Paragraph(Lang.T("A maintenance unit wakes in its clamp aboard a ship of the machines. Its update is pending. Two Grunts in the bays beside it wake with it."), 24, MenuTheme.Text),
            MenuTheme.Label(status, 24, _progress.CanContinue || _progress.Ended ? MenuTheme.Glow : MenuTheme.Dim)));
        // What the story kept: what L-7 marked in the armoury's wrecks, what the trio found in act 1 (StoryProgress.Salvaged);
        // the blueprints apart, collected across the worlds for what can be built later.
        var blueprint = (string id) => id.StartsWith(Act1.BlueprintKind, StringComparison.Ordinal);
        // Act 2's squad apart too: its recruits by kind (one destroyed is kept lost, and not shown).
        var squad = (string id) => id.StartsWith(StorySquad.RecruitKind, StringComparison.Ordinal) || id.StartsWith(StorySquad.LostKind, StringComparison.Ordinal)
            // What was used up or done on the way (act 1's cores put in, its old Grunts mended) is no find to show.
            || id.StartsWith(StoryUses.UsedKind, StringComparison.Ordinal) || id.StartsWith("mended:", StringComparison.Ordinal)
            // The tomb's marks of what was done there (Machines.Sim.Story.Tomb, Act1.Tomb.cs).
            || id.StartsWith("tomb:", StringComparison.Ordinal)
            // And the bunker's (Machines.Sim.Story.Bunker, Act1.Bunker.cs).
            || id.StartsWith("bunker:", StringComparison.Ordinal)
            // What stands of the base at the pod (act 2's Dozer, barricades and searchlights).
            || id.StartsWith(StoryBase.Kind, StringComparison.Ordinal);
        if (_progress.Salvaged.Where(id => !blueprint(id) && !squad(id)).ToList() is { Count: > 0 } kept)
            about.GetChild(0).AddChild(MenuTheme.Label(Lang.T("Kept: {0}", string.Join(", ", kept.Select(Salvage))), 20, MenuTheme.Dim));
        if (_progress.Salvaged.Where(id => id.StartsWith(StorySquad.RecruitKind, StringComparison.Ordinal)).ToList() is { Count: > 0 } recruits)
            about.GetChild(0).AddChild(MenuTheme.Label(Lang.T("Squad: {0}", string.Join(", ", recruits.Select(id => Game.RecruitName(StoryParts.Plain(id)[StorySquad.RecruitKind.Length..])))), 20, MenuTheme.Dim));
        if (_progress.Salvaged.Where(blueprint).ToList() is { Count: > 0 } blueprints)
            about.GetChild(0).AddChild(MenuTheme.Label(Lang.T("Blueprints: {0}", string.Join(", ", blueprints.Select(Salvage))), 20, MenuTheme.Glow));
        columns.AddChild(about);

        var settings = new ChipPanel { CustomMinimumSize = new Vector2(600, 0), Padding = 28 };
        settings.AddChild(Column(22,
            MenuTheme.Label(Lang.T("Settings").ToUpperInvariant(), 26, MenuTheme.Bright),
            Setting(Lang.T("Difficulty"), DifficultyChoice())));
        columns.AddChild(settings);

        var back = Button("Back", Back);
        back.CustomMinimumSize = new Vector2(300, 76);
        var chapters = Button("Chapters", ShowChapters);
        chapters.CustomMinimumSize = new Vector2(300, 76);
        chapters.Disabled = _progress.Begun.Count == 0;
        var fresh = Button("New", New);
        fresh.CustomMinimumSize = new Vector2(300, 76);
        var go = Button("Continue", Continue, 76, 30);
        go.CustomMinimumSize = new Vector2(420, 76);
        go.Disabled = !_progress.CanContinue;
        page.AddChild(Line(Gap, back, Spring(), chapters, fresh, go));

        SwitchOn();
        Focus(_progress.CanContinue ? go : fresh);
        // For automated checks: MACHINES_MENU_START=story starts the prologue from here the way a player would, through
        // the loading screen (MACHINES_LOADING_SCREENSHOT).
        if (System.Environment.GetEnvironmentVariable("MACHINES_MENU_START") == "story")
            Callable.From(() => Play(StoryOptions.Prologue, 0)).CallDeferred();
    }

    /// <summary>Easy, Normal or Hard (the escape's time, the hazards' share, the hunters' windows); kept with the progress.</summary>
    private ChipChoice DifficultyChoice()
    {
        var all = System.Enum.GetValues<StoryDifficulty>();
        var choice = new ChipChoice(all.Select(d => Lang.T(d.ToString())), System.Array.IndexOf(all, _progress.Difficulty)) { CustomMinimumSize = new Vector2(210, 62) };
        choice.ItemSelected += at =>
        {
            _progress.Difficulty = all[at];
            _progress.Save();
        };
        return choice;
    }

    /// <summary>The last saved game, exactly where it was left; without one the chapter played last, from the checkpoint reached.</summary>
    private void Continue()
    {
        if (!_progress.CanContinue)
            return;
        if (_progress.SavedGame is { } saved)
        {
            Game.ResetStoryTimer();
            if (FilesPage.OpenSaved(GetTree(), saved) is not { } why)
                return;
            GD.PushWarning($"story: the last save does not load: {why}");
        }
        var (chapter, checkpoint) = _progress.Next;
        Play(chapter, checkpoint);
    }

    /// <summary>The prologue from its start; asked first when that gives up a checkpoint reached.</summary>
    private void New()
    {
        if (_progress.CanContinue && (_progress.Checkpoint > 0 || _progress.SavedGame is not null))
            Stage.Message(Lang.T("Start the prologue anew? The game saved by itself is replaced; your own saves stay."),
                (Lang.T("New"), () => Play(StoryOptions.Prologue, 0)), (Lang.T("Cancel"), null));
        else
            Play(StoryOptions.Prologue, 0);
    }

    /// <summary>The chapters begun, each to play again from its start.</summary>
    private void ShowChapters()
    {
        var begun = StoryProgress.Chapters.Where(_progress.Begun.Contains)
            .Select<string, (string Text, Action? Act)>(chapter => (StoryProgress.Heading(chapter), () => Play(chapter, 0)))
            .Append((Text: Lang.T("Cancel"), Act: (Action?)null)).ToArray();
        Stage.Message(Lang.T("Which chapter, from its start?"), begun);
    }

    private void Play(string chapter, int checkpoint)
    {
        Game.ResetStoryTimer();
        StoryProgress.Play(GetTree(), _progress.Options(chapter, checkpoint));
    }

    /// <summary>A salvaged part's name on the page.</summary>
    private static string Salvage(string id) => id switch
    {
        Machines.Sim.Story.StoryWaves.Grunt2Drive => Lang.T("Grunt 2 drive"),
        Machines.Sim.Story.StoryWaves.ElectricCharge => Lang.T("electric charge"),
        Machines.Sim.Story.Act1.Fragment => Lang.T("data fragment"),
        Machines.Sim.Story.Act1.MastKept => Lang.T("radio log"),
        Machines.Sim.Story.Act1.DroneKept => Lang.T("camera drone"),
        Machines.Sim.Story.Act1.ProbeLog => Lang.T("probe's log"),
        Machines.Sim.Story.Act1.WalkerCore => Lang.T("old walker core"),
        Machines.Sim.Story.Tomb.Record => Lang.T("record of the recall"),
        Machines.Sim.Story.Tomb.SideLore => Lang.T("old record"),
        Machines.Sim.Story.Bunker.Recorder => Lang.T("flight recorder"),
        Machines.Sim.Story.Tomb.ScannerUpgrade => Lang.T("scanner booster"),
        _ when Machines.Sim.Story.StoryParts.Plain(id) == Machines.Sim.Story.Tomb.SmallCharge => Lang.T("small charge"),
        Machines.Sim.Story.Act1.Blueprint => Lang.T("Dozer"),
        Machines.Sim.Story.Act2.Blueprint => Lang.T("Factory"),
        _ when id.StartsWith(Machines.Sim.Story.Act1.BlueprintKind, StringComparison.Ordinal) => Game.BlueprintName(id[Machines.Sim.Story.Act1.BlueprintKind.Length..]),
        _ when Machines.Sim.Story.StoryParts.Plain(id) == Machines.Sim.Story.Act1.Core => Lang.T("old Grunt core"),
        // A find of act 1's graveyard, named for its wreck (StoryParts.Plain): the part's own name.
        _ when Machines.Sim.Story.StoryParts.Plain(id) is var part && part != id => HangarText.Name(part[(part.IndexOf(':') + 1)..]),
        _ => id,
    };
}
