using Godot;
using Machines.Sim.Story;

namespace Machines.Game;

// Act 2's squad on the HUD (Machines.Sim.Story.StorySquad): beside the Grunts' cards a plate of its own, a small card for
// each recruit with its kind, its health and what it is about (following, holding, attacking), as the Grunts' cards have it.
public partial class StoryHud
{
    private const float RecruitWidth = 118, RecruitHeight = 44, RecruitGap = 5;

    /// <summary>The squad's recruits at the foot of the view, beside the Grunts' plate whose top left is <paramref name="at"/>.</summary>
    private void DrawRecruits(StoryReadout now, Vector2 at)
    {
        if (_game.World is not { Story: { } run } world || run.Squad.Recruits.Count == 0)
            return;
        var recruits = world.Recruits().ToList();
        if (recruits.Count == 0)
            return;
        var width = 12 + recruits.Count * (RecruitWidth + RecruitGap);
        var top = at + new Vector2(0, (CardHeight + 30 - RecruitHeight - 26) * _u);
        var box = new Rect2(top, new Vector2(width, RecruitHeight + 26) * _u);
        _ink.Plate(box, HudInk.Plating, MenuTheme.Edge, 10);
        _ink.Say(top + new Vector2(10, 17) * _u, $"{Lang.T("Squad").Caps()}  {recruits.Count}", 13, MenuTheme.Dim);
        var hero = world.HeroOf(Game.Me);
        for (var i = 0; i < recruits.Count; i++)
        {
            var machine = recruits[i];
            if (world.RecruitOf(machine.Id) is not { } recruit)
                continue;
            var card = new Rect2(top + new Vector2(6 + i * (RecruitWidth + RecruitGap), 22) * _u, new Vector2(RecruitWidth, RecruitHeight - 2) * _u);
            var health = machine.MaxHitPoints > 0 ? (float)machine.HitPoints / machine.MaxHitPoints : 0;
            var colour = health < 0.3f ? HudInk.Danger : MenuTheme.Glow;
            _ink.Plate(card, MenuTheme.Well, health < 0.3f ? HudInk.Danger : MenuTheme.Edge, 5);
            _ink.Glyph(HangarGlyphs.All.GetValueOrDefault(recruit.Kind.StartsWith("reaper", StringComparison.Ordinal) ? "ASSASSIN" : "GRUNT"),
                new Rect2(card.Position + new Vector2(3, 3) * _u, new Vector2(24, 24) * _u), colour);
            _ink.Say(card.Position + new Vector2(31, 15) * _u, _ink.Fit(Game.RecruitName(recruit.Kind).Caps(), 12, RecruitWidth - 34), 12, MenuTheme.Text);
            var (doing, word) = recruit.Order switch
            {
                CompanionOrder.Wait => (GruntDoing.Waiting, "Holding"),
                CompanionOrder.Attack => (GruntDoing.Moving, "Attacking"),
                _ => (GruntDoing.Following, "Following"),
            };
            DrawDoing(doing, card.Position + new Vector2(36, 27) * _u, 0.7f);
            _ink.Say(card.Position + new Vector2(44, 31) * _u, _ink.Fit(Lang.T(word).Caps(), 10, RecruitWidth - 48), 10, colour);
            _ink.Bar(new Rect2(card.Position + new Vector2(5, 35) * _u, new Vector2(RecruitWidth - 10, 4) * _u), health, colour);
            if (hero is not null && System.Numerics.Vector2.Distance(hero.Position, machine.Position) is var far && far > 30)
                _ink.Say(new Vector2(card.End.X - 5 * _u, card.Position.Y + 15 * _u), $"{Mathf.RoundToInt(far)} m", 10, MenuTheme.Dim, 1);
        }
    }
}
