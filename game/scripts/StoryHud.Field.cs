using Godot;
using Machines.Sim.Story;
using Machines.Sim.World;
using NVector2 = System.Numerics.Vector2;

namespace Machines.Game;

// The HUD of open ground (act 1): a mark over each spot left to use within 60 m (StoryField), the Locator's prompt at one
// ("Take the power cell (E)", "Put the cells in (E)", "Open the hangar (E)", the graveyard's "Take the old Bolter (E)" ...),
// and the hold's bar while Use is held.
public partial class StoryHud
{
    private void DrawField(StoryReadout now)
    {
        if (_game.World is not { Story: { } run } world || run.Field.Spots.Count == 0)
            return;
        DrawSpots(world, run);
        if (!now.IsLocator || !Driving || now.Ending is not null)
            return;
        var middle = Left + (_size.X - Left) / 2;
        if (world.StoryFieldProgress(Game.Me) is { } done)
        {
            _ink.Bar(new Rect2(new Vector2(middle - 160 * _u, _size.Y * 0.64f + 16 * _u), new Vector2(320, 10) * _u), done, MenuTheme.Glow);
            return;
        }
        if (FieldPrompt(world, run) is { } prompt)
            _ink.Prompt(new Vector2(middle, _size.Y * 0.64f), prompt, MenuTheme.Glow, 24);
    }

    /// <summary>The prompt of the spot the Locator stands at, with the key; null when none.</summary>
    private static string? FieldPrompt(GameWorld world, StoryRun run)
    {
        if (world.StoryUseTarget(Game.Me) is not { } target || !target.StartsWith(StoryField.Target, System.StringComparison.Ordinal))
            return null;
        var key = KeyMap.Name(KeyMap.Act.Use);
        var name = target[StoryField.Target.Length..];
        if (run.Field.Spots.GetValueOrDefault(name) is { NeedsGrunt: true } spot && !GruntNear(world, run, spot.At))
            return Lang.T("A Grunt must lend a hand");
        return name switch
        {
            Act1.PowerSpot => Lang.T("Put the cells in ({0})", key),
            Act1.HangarSpot => Lang.T("Open the hangar ({0})", key),
            Act1.FragmentSpot => Lang.T("Read the old Locator ({0})", key),
            _ when Act1.WreckOf(name) is { } wreck => wreck.Bolter ? Lang.T("Take the old Bolter ({0})", key) : Lang.T("Strip the old Grunt ({0})", key),
            _ => Lang.T("Take the power cell ({0})", key),
        };
    }

    private static bool GruntNear(GameWorld world, StoryRun run, NVector2 at) =>
        run.Seats.Skip(1).Any(g => !run.Flags.Contains(StoryMarks.Down(g)) && world.HeroOf(g) is { } grunt
            && NVector2.Distance(grunt.Position, at) <= StoryField.GruntReach + grunt.Radius);

    /// <summary>A gold diamond over each spot left within 60 m of the hero.</summary>
    private void DrawSpots(GameWorld world, StoryRun run)
    {
        if (GetViewport().GetCamera3D() is not { } camera || world.HeroOf(Game.Me) is not { } me)
            return;
        foreach (var spot in run.Field.Spots.Values)
        {
            if (NVector2.Distance(spot.At, me.Position) > 60)
                continue;
            var at = ActorView.World(spot.At) + Vector3.Up * 2.5f;
            if (camera.IsPositionBehind(at))
                continue;
            var screen = camera.UnprojectPosition(at);
            if (!float.IsFinite(screen.X) || !float.IsFinite(screen.Y) || !new Rect2(Vector2.Zero, _size).Grow(40 * _u).HasPoint(screen))
                continue;
            DrawPolygon([screen + new Vector2(0, -7) * _u, screen + new Vector2(7, 0) * _u, screen + new Vector2(0, 7) * _u, screen + new Vector2(-7, 0) * _u], [HudInk.Gold]);
        }
    }
}
