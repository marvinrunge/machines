using Godot;
using Machines.Sim.Survival;
using Machines.Sim.World;

namespace Machines.Game;

// The hero's abilities in the story (found, fitted in the pod's hangar: Machines.Sim.Story.StoryParts): a square for each
// filled slot in the top row beside the hero's plates, its glyph lit when ready, dimmed with the seconds left while it cools, and its key.
public partial class StoryHud
{
    private void DrawAbilities()
    {
        if (_game.World.Wired?.Heroes.GetValueOrDefault(Game.Me) is not { } state)
            return;
        // In the top row, right of the hero's plate, the drive and the BMU (the weapons' panels hang under the hero's).
        var at = new Vector2(Left + 16 * _u, 6 * _u) + new Vector2(_game.World.Story is { } run && GameWorld.ScrapCounts(run) ? 560 : 448, 0) * _u;
        for (var slot = 0; slot < state.Loadout.Abilities.Count; slot++)
        {
            if (state.Loadout.Abilities[slot] is not { } item || WiredCatalogue.FindAbility(item.Catalogue) is not { } ability)
                continue;
            var left = state.AbilitySecondsLeft(slot, _game.World.Time);
            var ready = left <= 0;
            var box = new Rect2(at, new Vector2(52, 52) * _u);
            _ink.Plate(box, HudInk.Plating, ready ? MenuTheme.Glow : MenuTheme.Edge, 8);
            _ink.Glyph(HangarGlyphs.Of(WiredKind.Ability, item.Catalogue), box.Grow(-10 * _u), ready ? MenuTheme.Glow : MenuTheme.Dim);
            if (!ready)
            {
                // The cooldown filling from below.
                var share = ability.Cooldown > 0 ? Mathf.Clamp(1 - left / ability.Cooldown, 0, 1) : 1;
                DrawRect(new Rect2(box.Position + new Vector2(0, box.Size.Y * (1 - share)), new Vector2(box.Size.X, box.Size.Y * share)), new Color(MenuTheme.Glow, 0.12f));
                _ink.Say(box.GetCenter() + new Vector2(0, 8) * _u, $"{Mathf.CeilToInt(left)}", 22, Colors.White, 0.5f, outline: 3);
            }
            if (Driving)
                _ink.Cap(box, KeyMap.Name(slot == 0 ? KeyMap.Act.Ability1 : KeyMap.Act.Ability2));
            at += new Vector2(60, 0) * _u;
        }
    }
}
