using Godot;
using Machines.Sim.Story;

namespace Machines.Game;

// The quest log (play test 2026-12-12, A1-06: "Ein Questlog, in dem man genau sieht, was geschafft ist"): on its key a
// plate over the middle of the view with every goal of the chapter and its steps, each with a tick, a count, or a "?" for
// what the trio has not found out yet. What it shows is Machines.Sim.Story.StoryLog, read from the run each frame it is
// open: from the checkpoint and what the story kept, so a checkpoint loaded again shows the same.
public partial class StoryHud
{
    /// <summary>Whether the log is open (its key, <see cref="KeyMap.Act.Log"/>).</summary>
    public bool LogOpen { get; private set; }

    /// <summary>The log's key: opens and shuts it, where the chapter has a log (the crash planet and its tomb).</summary>
    public void ToggleLog()
    {
        if (!LogOpen && (_game.World?.Story is not { } run || StoryLog.Of(run).Count == 0))
            return;
        LogOpen = !LogOpen;
        // The key is known now: its hint has done its work.
        Heeded(LogHint);
    }

    private const float LogLine = 25, LogTitle = 34, LogWidth = 620;

    /// <summary>For pictures: MACHINES_STORY_LOG=1 opens the log as soon as the chapter has one.</summary>
    private static readonly bool LogAsked = System.Environment.GetEnvironmentVariable("MACHINES_STORY_LOG") == "1";

    private bool _logAskedDone;

    private void FollowLogAsked()
    {
        if (!LogAsked || _logAskedDone || _game.World?.Story is not { } run || StoryLog.Of(run).Count == 0)
            return;
        _logAskedDone = true;
        if (!LogOpen)
            ToggleLog();
    }

    private const float LogHeading = 30;

    /// <summary>
    /// The goals the log shows: only what is known, the main task first and the side goals after it (user 2026-12-19: the
    /// log must not give the act away, not even as a "?"; the skill .claude/skills/quest-log).
    /// </summary>
    private static List<StoryLogGoal> LogGoals(StoryRun run) => [.. StoryLog.Of(run).Where(g => g.Known).OrderBy(g => g.Side)];

    /// <summary>The steps of a goal the log shows: those known; none for a goal with nothing left, which is only its title.</summary>
    private static IEnumerable<StoryLogStep> Shown(StoryLogGoal goal) => goal.Complete ? [] : goal.Steps.Where(s => s.State != StoryLogState.Unknown);

    /// <summary>How high the log's lines stand for these goals, in the HUD's units: a heading over the main task and one over the side goals.</summary>
    private static float LogHeight(IReadOnlyList<StoryLogGoal> goals) =>
        goals.Sum(g => LogTitle + Shown(g).Count() * LogLine + 8) + LogHeading * goals.Select(g => g.Side).Distinct().Count();

    /// <summary>The log on its own key: a plate under the objective with every goal.</summary>
    private void DrawLog(StoryReadout now)
    {
        if (!LogOpen || now.Ending is not null || _game.World?.Story is not { } run)
            return;
        var goals = LogGoals(run);
        if (goals.Count == 0)
            return;
        var middle = Left + (_size.X - Left) / 2;
        var height = LogHeight(goals) + 74;
        // Smaller where the view is too low for all of it (a small window): the whole log stays on the plate.
        var fit = Mathf.Min(1, (_size.Y / _u - 150) / height);
        var u = _u * fit;
        var box = new Rect2(middle - LogWidth * u / 2, 96 * _u, LogWidth * u, height * u);
        _ink.Plate(_ink.Corners(box, 14, 0, 14, 0), new Color(HudInk.Plating, 0.94f), MenuTheme.Edge, 1.5f);
        var before = _ink.U;
        _ink.U = u;
        _ink.Say(box.Position + new Vector2(20, 30) * u, Lang.T("Quest log").Caps(), 17, MenuTheme.Glow);
        _ink.Say(new Vector2(box.End.X - 20 * u, box.Position.Y + 30 * u), Lang.T("[{0}] close", KeyMap.Name(KeyMap.Act.Log)), 13, MenuTheme.Dim, 1);
        DrawLogLines(box.Position + new Vector2(20, 44) * u, LogWidth - 40, goals, u);
        _ink.U = before;
    }

    /// <summary>
    /// The log's lines from a corner down, in a column so many units wide: each goal's title with how many of its steps are
    /// done, then its steps, each with a box ticked or empty, a count behind what is counted, or a "?" for what is unknown.
    /// </summary>
    private void DrawLogLines(Vector2 at, float width, IReadOnlyList<StoryLogGoal> goals, float u)
    {
        var y = at.Y;
        bool? part = null;
        foreach (var goal in goals)
        {
            if (part != goal.Side)
            {
                part = goal.Side;
                y += LogHeading * u;
                _ink.Say(new Vector2(at.X, y - 6 * u), Lang.T(goal.Side ? "Side tasks" : "Main task").Caps(), 13, HudInk.Gold);
            }
            y += LogTitle * u;
            var tint = goal.Complete ? MenuTheme.Glow : goal.Done ? HudInk.Gold : MenuTheme.Text;
            _ink.Say(new Vector2(at.X, y - 8 * u), Lang.T(goal.Title).Caps(), 17, tint);
            // No count of steps: it would tell how many are still unknown.
            var state = goal.Complete ? Lang.T("all done") : goal.Done ? Lang.T("done, more to find") : Lang.T("open");
            _ink.Say(new Vector2(at.X + width * u, y - 8 * u), state, 13, tint, 1);
            DrawLine(new Vector2(at.X, y - 1 * u), new Vector2(at.X + width * u, y - 1 * u), new Color(tint, 0.35f), Mathf.Max(1, u));
            foreach (var step in Shown(goal))
            {
                y += LogLine * u;
                var mark = new Rect2(at.X + 6 * u, y - 15 * u, 13 * u, 13 * u);
                var colour = step.Done ? MenuTheme.Glow : MenuTheme.Text;
                DrawRect(mark, new Color(colour, step.Done ? 0.9f : 0.55f), false, Mathf.Max(1, 1.5f * u));
                if (step.Done)
                    DrawPolyline([mark.Position + new Vector2(2.5f, 6.5f) * u, mark.Position + new Vector2(5.5f, 10) * u, mark.Position + new Vector2(13.5f, -1) * u],
                        MenuTheme.Glow, 2.4f * u, true);
                var count = step.Of > 0 ? $"{step.Have}/{step.Of}" : "";
                var room = width - 36 - (count.Length > 0 ? _ink.Width(count, 16) / u + 12 : 0);
                _ink.Say(new Vector2(at.X + 30 * u, y - 3 * u), _ink.Fit(Lang.T(step.Text), 16, room), 16, step.Done ? MenuTheme.Text.Lerp(MenuTheme.Glow, 0.35f) : MenuTheme.Text);
                if (count.Length > 0)
                    _ink.Say(new Vector2(at.X + width * u, y - 3 * u), count, 16, step.Done ? MenuTheme.Glow : HudInk.Gold, 1);
            }
            y += 8 * u;
        }
    }
}
