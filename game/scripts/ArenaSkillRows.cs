using Godot;
using Machines.Sim.Survival;

namespace Machines.Game;

/// <summary>
/// The three abilities of a line on the arena's page: each with its drawing, its name and wait, and what it does in a sentence; the
/// great one says from when on it is there. Arena is the remake's own addition.
/// </summary>
public partial class ArenaSkillRows : VBoxContainer
{
    private readonly List<(Drawing Mark, Label Name, Label About)> _rows = [];

    public ArenaSkillRows()
    {
        AddThemeConstantOverride("separation", 6);
        for (var i = 0; i < 3; i++)
        {
            var mark = new Drawing { CustomMinimumSize = new Vector2(34, 34), SizeFlagsVertical = SizeFlags.ShrinkBegin, MouseFilter = MouseFilterEnum.Ignore };
            var name = MenuTheme.Label("", 16, MenuTheme.Glow);
            var about = MenuTheme.Paragraph("", 14, MenuTheme.Text);
            foreach (var label in new[] { name, about })
                label.AutoTranslateMode = AutoTranslateModeEnum.Disabled;
            var column = MenuPage.Column(0, name, about);
            column.SizeFlagsHorizontal = SizeFlags.ExpandFill;
            var row = MenuPage.Line(10);
            row.AddChild(mark);
            row.AddChild(column);
            AddChild(row);
            _rows.Add((mark, name, about));
        }
    }

    public void Show(ArenaLine line, ArenaVariant variant)
    {
        for (var i = 0; i < _rows.Count; i++)
        {
            var skill = line.Skill(i, variant);
            var (mark, name, about) = _rows[i];
            mark.Skill = skill.Id;
            mark.QueueRedraw();
            name.Text = i == 2 ? $"{ArenaDesk.Named(skill)}  ·  {Lang.T("from level {0}", ArenaLines.From[ArenaLines.GreatFrom])}" : ArenaDesk.Named(skill);
            name.AddThemeColorOverride("font_color", i == 2 ? HudInk.Gold : MenuTheme.Glow);
            about.Text = Lang.T(skill.About);
        }
    }

    private sealed partial class Drawing : Control
    {
        public string Skill { get; set; } = "";

        public override void _Draw() => new HudInk(this).Glyph(SkillGlyphs.All.GetValueOrDefault(Skill), new Rect2(Vector2.One * 3, Size - Vector2.One * 6), MenuTheme.Glow);
    }
}
