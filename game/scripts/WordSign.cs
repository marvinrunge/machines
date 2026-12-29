using Godot;

namespace Machines.Game;

/// <summary>
/// One word large across the middle of the view, in place of the original's small bitmaps of it (misc/paused.bmp, victory.bmp ...):
/// the menus' letters, spread wide on a dark band that fades out to both sides, between two thin lines.
/// </summary>
public partial class WordSign : Control
{
    private string _word = "";
    private Color _colour;

    public WordSign() => MouseFilter = MouseFilterEnum.Ignore;

    /// <summary>The word and colour that stand for one of the original's pictures; null for any other.</summary>
    public static (string Text, Color Colour)? WordOf(string bitmap) => bitmap switch
    {
        "misc/paused.bmp" => ("PAUSED", new Color(0.95f, 0.93f, 0.86f)),
        "misc/victory.bmp" => ("Victory", new Color(0.45f, 0.95f, 0.35f)),
        "misc/defeat.bmp" => ("Defeat", new Color(0.98f, 0.33f, 0.25f)),
        "misc/complete.bmp" => ("Training complete", new Color(0.45f, 0.95f, 0.35f)),
        "misc/failed.bmp" => ("Training failed", new Color(0.98f, 0.33f, 0.25f)),
        _ => null,
    };

    /// <summary>Shows the word in the middle of <paramref name="view"/>.</summary>
    public void Show(string word, Color colour, Rect2 view)
    {
        var size = new Vector2(view.Size.X, Mathf.Clamp(view.Size.Y * 0.13f, 70, 220));
        var at = view.Position + new Vector2(0, (view.Size.Y - size.Y) / 2);
        if (_word == word && _colour == colour && Size == size && Position == at)
            return;
        (_word, _colour, Size, Position) = (word, colour, size, at);
        QueueRedraw();
    }

    public override void _Draw()
    {
        var font = MenuTheme.Font;
        var text = _word.ToUpper();
        var high = (int)(Size.Y * 0.56f);
        var apart = high * 0.16f;
        var widths = text.Select(c => font.GetStringSize(c.ToString(), HorizontalAlignment.Left, -1, high).X).ToArray();
        var wide = widths.Sum() + apart * (text.Length - 1);
        var middle = Size.X / 2;
        var reach = Mathf.Min(middle, wide / 2 + Size.Y * 2.2f);
        var (dark, clear) = (new Color(0.02f, 0.025f, 0.03f, 0.72f), new Color(0.02f, 0.025f, 0.03f, 0));
        foreach (var side in new[] { -1, 1 })
        {
            var (inner, outer) = (middle + side * wide * 0.45f, middle + side * reach);
            DrawPolygon([new(middle, 0), new(inner, 0), new(outer, 0), new(outer, Size.Y), new(inner, Size.Y), new(middle, Size.Y)], [dark, dark, clear, clear, dark, dark]);
            var line = Mathf.Max(1.5f, Size.Y * 0.018f);
            foreach (var y in new[] { 0, Size.Y - line })
                DrawPolygon([new(middle, y), new(outer, y), new(outer, y + line), new(middle, y + line)], [_colour, _colour with { A = 0 }, _colour with { A = 0 }, _colour]);
        }
        var x = middle - wide / 2;
        var foot = (Size.Y + font.GetAscent(high) - font.GetDescent(high)) / 2;
        for (var i = 0; i < text.Length; i++)
        {
            DrawString(font, new Vector2(x, foot + high * 0.04f), text[i].ToString(), HorizontalAlignment.Left, -1, high, new Color(0, 0, 0, 0.6f));
            DrawString(font, new Vector2(x, foot), text[i].ToString(), HorizontalAlignment.Left, -1, high, _colour);
            x += widths[i] + apart;
        }
    }
}
