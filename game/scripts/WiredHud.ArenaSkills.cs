using Godot;
using Machines.Sim.Survival;

namespace Machines.Game;

// The growing heroes on the arena's screen: their three abilities in the foot, and the choice a new machine brings. Arena is the
// remake's own addition.
public partial class WiredHud
{
    private const float ChoiceWidth = 300, ChoiceHeight = 104;

    private readonly double[] _skillReadyAt = [-10, -10, -10];
    private readonly bool[] _skillWas = [true, true, true];
    private double _choiceSince;

    /// <summary>The ability whose key is held, so that its slot lights up; -1 for none.</summary>
    public int AimedSkill { get; set; } = -1;

    private void FollowSkills(ArenaReadout now)
    {
        foreach (var skill in now.Skills)
        {
            if (skill.Ready && !_skillWas[skill.Slot])
                _skillReadyAt[skill.Slot] = _time;
            _skillWas[skill.Slot] = skill.Ready;
        }
        if (now.ChoiceDue == 0)
            _choiceSince = _time;
    }

    private static KeyMap.Act SkillKey(int slot) => slot switch { 0 => KeyMap.Act.Ability1, 1 => KeyMap.Act.Ability2, _ => KeyMap.Act.Special };

    /// <summary>One of the line's abilities: its drawing and name, dark while it waits, gold while it works, struck through while it is blocked.</summary>
    private void DrawSkill(ArenaSkillReadout skill, Vector2 at)
    {
        var box = new Rect2(at, new Vector2(Rise, Rise) * _u);
        var flash = Fading(_skillReadyAt[skill.Slot], 0.6);
        // In the colour of the hero's energy, as the ground the ability covers (user 2026-12-28); nearly white while it works.
        var own = _game.EnergyOf(Game.Me);
        var colour = skill.Working > 0 ? own.Lerp(Colors.White, 0.6f) : skill.Ready ? own : MenuTheme.Dim;
        var aimed = AimedSkill == skill.Slot || skill.Armed;
        Plate(box, aimed ? new Color(own, 0.25f) : Plating, aimed ? Colors.White : skill.Ready || skill.Working > 0 ? colour.Lerp(Colors.White, flash) : MenuTheme.Edge, 10);
        var inner = box.Grow(-20 * _u);
        Glyph(SkillGlyphs.All.GetValueOrDefault(skill.Id), new Rect2(inner.Position - new Vector2(0, 7 * _u), inner.Size), colour);
        if (skill.Locked)
        {
            DrawRect(box.Grow(-4 * _u), new Color(0, 0, 0, 0.55f));
            Say(box.GetCenter() + new Vector2(0, 5) * _u, Lang.T("Level {0}", ArenaLines.From[ArenaLines.GreatFrom]), 17, MenuTheme.Text, 0.5f, outline: 3);
        }
        else if (skill.Left > 0)
        {
            Sweep(box.Grow(-4 * _u), skill.Share);
            Say(box.GetCenter() + new Vector2(0, 8) * _u, $"{Mathf.CeilToInt(skill.Left)}", 30, Colors.White, 0.5f, outline: 3);
        }
        if (skill.Blocked)
        {
            DrawRect(box.Grow(-4 * _u), new Color(Danger, 0.2f));
            DrawLine(box.Position + new Vector2(14, 14) * _u, box.End - new Vector2(14, 14) * _u, Danger, 4 * _u, true);
        }
        // Made ready, it waits for the trigger: it beats in white until the next shot sets it off.
        if (skill.Armed)
        {
            DrawRect(box.Grow((3 + 3 * MathF.Sin((float)_time * 9)) * _u), Colors.White, false, 3 * _u);
            Say(box.Position + new Vector2(Rise / 2, -10) * _u, Lang.T("Fire!"), 17, Colors.White, 0.5f, outline: 3);
        }
        if (skill.Store is { } store)
            for (var i = 0; i < store.Most; i++)
                DrawCircle(box.Position + new Vector2(14 + 13 * i, 14) * _u, 4.5f * _u, i < store.Has ? own : MenuTheme.Edge);
        if (skill.Working > 0)
            DrawRect(new Rect2(box.Position + new Vector2(6, 6) * _u, new Vector2((Rise - 12) * skill.Working, 4) * _u), Gold);
        if (flash > 0)
            DrawRect(box.Grow(flash * 6 * _u), new Color(own, flash * 0.7f), false, 2 * _u);
        var name = Lang.T(skill.Name);
        var size = Shrunk(name, 13, Rise - 8);
        Say(box.Position + new Vector2(Rise / 2, 88) * _u, Fit(name, size, Rise - 8), size, skill.Locked ? MenuTheme.Dim : MenuTheme.Text, 0.5f);
        Cap(box, Driving ? KeyMap.Name(skill.Id == "step" ? KeyMap.Act.SideStep : SkillKey(skill.Slot)) : null);
    }

    private const float CloakWidth = 58;

    /// <summary>The spy's cloak: a struck-out eye, bright in the energy's colour while nobody sees the machine, dark and filling up until then.</summary>
    private void DrawCloak(float share, Vector2 at)
    {
        var box = new Rect2(at, new Vector2(CloakWidth, Rise) * _u);
        var own = _game.EnergyOf(Game.Me);
        var hidden = share >= 1;
        Plate(box, hidden ? new Color(own, 0.22f) : Plating, hidden ? own : MenuTheme.Edge, 10);
        Glyph(SkillGlyphs.All["cloak"], new Rect2(box.GetCenter() - Vector2.One * 21 * _u, Vector2.One * 42 * _u), hidden ? own.Lerp(Colors.White, 0.35f) : MenuTheme.Dim);
        if (!hidden)
            DrawRect(new Rect2(box.Position + new Vector2(6, Rise - 10) * _u, new Vector2((CloakWidth - 12) * share, 4) * _u), own);
    }

    /// <summary>The two upgrades to choose from, over the foot at the left, where they cover neither the hero nor the sight.</summary>
    private void DrawChoice(ArenaReadout arena)
    {
        if (arena.ChoiceDue == 0 || _game.Watching)
            return;
        var fresh = _time - _choiceSince < 6;
        var beat = fresh ? 0.5f + 0.5f * MathF.Sin((float)_time * 4) : 0;
        var x = Left + 16 * _u;
        var top = _footTop - (ChoiceHeight + 14) * _u;
        Say(new Vector2(x, top - 10 * _u), Lang.T("Choose an upgrade").Caps(), 18, Gold.Lerp(Colors.White, beat * 0.5f), outline: 3);
        for (var i = 0; i < 2; i++)
        {
            var upgrade = arena.Choices[i];
            var box = new Rect2(new Vector2(x + i * (ChoiceWidth + Gap) * _u, top), new Vector2(ChoiceWidth, ChoiceHeight) * _u);
            Plate(box, Plating, Gold.Lerp(Colors.White, beat * 0.7f), 10);
            Glyph(SkillGlyphs.All.GetValueOrDefault(arena.Skills[upgrade.Slot].Id), new Rect2(box.Position + new Vector2(12, 14) * _u, Vector2.One * 40 * _u), Gold);
            Say(box.Position + new Vector2(64, 30) * _u, Fit(Lang.T(upgrade.Name), 19, ChoiceWidth - 108), 19, Colors.White);
            var line = 0;
            foreach (var part in Broken(Lang.T(upgrade.About), 14, ChoiceWidth - 78).Take(3))
                Say(box.Position + new Vector2(64, 52 + 18 * line++) * _u, part, 14, MenuTheme.Text);
            Cap(box, KeyMap.Name(i == 0 ? KeyMap.Act.Choice1 : KeyMap.Act.Choice2));
        }
    }

    /// <summary>A text broken into lines of a width in the HUD's pixels.</summary>
    private IEnumerable<string> Broken(string text, float size, float width)
    {
        var line = "";
        foreach (var word in text.Split(' '))
        {
            var longer = line.Length == 0 ? word : $"{line} {word}";
            if (line.Length > 0 && Width(longer, size) > width * _u)
            {
                yield return line;
                line = word;
            }
            else
                line = longer;
        }
        yield return line;
    }
}
