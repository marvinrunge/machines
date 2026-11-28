using Godot;
using Machines.Sim.Story;

namespace Machines.Game;

/// <summary>
/// How a story chapter ends after the trio got away: its last cutscene (<paramref name="Cutscene"/>, the prologue's
/// "Abwurf" in the bay, which ends black), then, when the chapter has one, a film outside on <paramref name="Scenario"/> and
/// <paramref name="Planet"/> played live, then the chapter's card (<see cref="StoryDoneCard"/>) and the way back to the
/// menus' story page (the rooms, when the chapter was played online). The prologue has no film outside any more: the pod's
/// landing opens act 1 on its crash planet (data/planets/wrackoede/landung.cut), so its card follows the black at once.
/// Act 1 ends the same way: its last cutscene, the crater's rim (data/planets/wrackoede/kraterrand.cut), plays in the act's
/// own match and ends black, and the card follows. Act 2, until its section 2 is built, stops with the squad back at the pod:
/// no film, its card ("to be continued") over the black, and the chapter is not noted done (StoryProgress.ToBeContinued).
/// MACHINES_STORY_FILM=&lt;chapter&gt; plays a chapter's film outside on its own.
/// </summary>
public sealed record StoryFilm(string Chapter, string Cutscene, string? Scenario, string? Planet, bool Online)
{
    /// <summary>How a chapter ends, or null when it has no last cutscene and card of its own.</summary>
    public static StoryFilm? Of(string chapter, bool online) => chapter switch
    {
        StoryOptions.Prologue => new StoryFilm(chapter, "abwurf", null, null, online),
        StoryOptions.Act1 => new StoryFilm(chapter, Machines.Sim.Story.Act1.FinaleFilm, null, null, online),
        // Act 2 stops for now with the squad back at the pod (StoryProgress.ToBeContinued): no film, its card over the black.
        StoryOptions.Act2 => new StoryFilm(chapter, "", null, null, online),
        _ => null,
    };

    /// <summary>Whether a film goes on outside after the last cutscene, on a map of its own.</summary>
    public bool Outside => Scenario is not null && Planet is not null;

    /// <summary>
    /// The chapter's end on to its film: the match (a story's, which is over) is left, online its room too, and the film's
    /// map comes up behind a black screen, as the bay's part of the cutscene ended in black.
    /// </summary>
    public static void Play(SceneTree tree, StoryFilm film)
    {
        MatchRequest.Current = MatchRequest.ForStoryFilm(film);
        LoadingScreen.ShowBlack(tree);
    }
}

/// <summary>
/// The card after the film a chapter ends with: black, the chapter done ("PROLOGUE COMPLETE", "ACT 1 COMPLETE") over its name, a line on what
/// comes, and the key to go on, which leaves for the menus (or does so by itself after a while).
/// </summary>
public partial class StoryDoneCard : Control
{
    /// <summary>How long the card stands before it goes on by itself, seconds.</summary>
    public const double Stands = 15;

    private readonly StoryFilm _film;
    private readonly Action _onward;
    private HudInk _ink = null!;
    private double _time;
    private bool _gone;

    public StoryDoneCard(StoryFilm film, Action onward)
    {
        (_film, _onward) = (film, onward);
        Name = "StoryDoneCard";
        MouseFilter = MouseFilterEnum.Stop;
    }

    public override void _Ready()
    {
        SetAnchorsPreset(LayoutPreset.FullRect);
        _ink = new HudInk(this);
    }

    /// <summary>
    /// What the card says: the chapter done ("ACT 1 COMPLETE"), its name („Gestrandet“), and what comes after it
    /// (<see cref="StoryProgress.Completion"/>, translated).
    /// </summary>
    public static (string Title, string Name, string Next) Words(string chapter)
    {
        var (title, next) = StoryProgress.Completion(chapter);
        var name = StoryProgress.Subtitle(chapter) is { Length: > 0 } subtitle ? subtitle : StoryProgress.Title(chapter);
        return (Lang.T(title), name, next.Length > 0 ? Lang.T(next) : "");
    }

    public override void _Process(double delta)
    {
        _time += delta;
        if (_time >= Stands)
            GoOn();
        QueueRedraw();
    }

    public override void _Draw()
    {
        var size = GetViewportRect().Size;
        var u = HudInk.ScaleFor(size);
        _ink.U = u;
        var fade = Mathf.Clamp((float)_time / 1.2f, 0, 1);
        DrawRect(new Rect2(Vector2.Zero, size), Colors.Black);
        var middle = size.X / 2;
        var (title, name, next) = Words(_film.Chapter);
        _ink.Say(new Vector2(middle, size.Y * 0.42f), title.Caps(), 54, new Color(MenuTheme.Bright, fade), 0.5f);
        if (name.Length > 0)
            _ink.Say(new Vector2(middle, size.Y * 0.42f + 62 * u), $"„{name}“", 30, new Color(MenuTheme.Glow, fade), 0.5f);
        if (next.Length > 0)
            _ink.Say(new Vector2(middle, size.Y * 0.42f + 120 * u), next, 22, new Color(MenuTheme.Dim, fade), 0.5f);
        if (_time > 2)
        {
            var beat = 0.75f + 0.25f * MathF.Sin((float)_time * 4);
            _ink.Prompt(new Vector2(middle, size.Y * 0.78f), Lang.T("Continue ({0})", Lang.T("Space")), new Color(MenuTheme.Glow, beat * fade), 24);
        }
    }

    public override void _Input(InputEvent @event)
    {
        if (_time < 1.5 || @event is not (InputEventKey { Pressed: true, Echo: false } or InputEventMouseButton { Pressed: true }))
            return;
        GetViewport().SetInputAsHandled();
        if (@event is InputEventKey key && key.Keycode is not (Key.Space or Key.Enter or Key.KpEnter or Key.Escape))
            return;
        GoOn();
    }

    private void GoOn()
    {
        if (_gone)
            return;
        _gone = true;
        _onward();
    }
}
