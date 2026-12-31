using Godot;
using Machines.Sim.Combat;
using Machines.Sim.World;

namespace Machines.Game;

/// <summary>
/// The first-person weapon panels at the top left (MachGuiFirstPerson::displayWeapons): left, top and right
/// weapon in that order, each dropping down in ten frames (gui/fstpersn/weapon/weap0..9) as first person begins,
/// one after another, then showing its icon and how far it has recharged. A weapon not selected (Tab) folds back up.
/// The bitmaps are drawn a texel to a screen pixel at a whole number of pixels to each of the original's (<see cref="HudArt"/>:
/// the enlargements of tools/hud-sharp where made, else the bitmaps blown up by Scale2x).
/// Where each weapon has its own trigger, the remake's own, a mark under each panel shows what fires it, and a place of
/// a hero's chassis without a gun has its panel, empty. A hero's battery, one gun that fires as often as it has copies, has
/// one panel too: "×n" on its icon, the charge of the copy due next and a pip for each copy, lit while it is loaded.
/// A tool of the driven machine that waits between uses (the story's scanner; play test 2026-12-12, A1-09) has a panel after
/// the weapons': rings where a weapon's icon is, the bar filling as it comes back with the seconds left over the rings, and
/// its key under it.
/// </summary>
public partial class WeaponDisplay : Control
{
    private const float DropTime = 0.7f, DropDelay = 0.4f;
    private const int DropFrames = 10;

    // MachGuiFirstPerson::loadWeaponBmps; multi-launchers fire other numbers' missiles.
    private static readonly Dictionary<string, string> Icons = new()
    {
        ["ELECTRIC_CHARGE"] = "echarge", ["BOLTER"] = "bolter", ["HEAVY_BOLTER1"] = "hbolter", ["HEAVY_BOLTER2"] = "hbolter2",
        ["FLAME_THROWER1"] = "flame1", ["FLAME_THROWER2"] = "flame2", ["AUTO_CANNON"] = "autoc",
        ["SUPERCHARGE_ADVANCED"] = "heala", ["SUPERCHARGE_SUPER"] = "heals", ["PLASMA_CANNON1"] = "plscan1",
        ["PLASMA_CANNON2"] = "plscan2", ["PLASMA_RIFLE"] = "plsrif", ["PULSE_CANNON"] = "pulscan", ["PULSE_RIFLE"] = "pulsrif",
        ["LARGE_MISSILE"] = "misslrg", ["MULTI_LAUNCHER1"] = "miss6", ["MULTI_LAUNCHER2"] = "miss5", ["MULTI_LAUNCHER3"] = "miss1",
        ["MULTI_LAUNCHER4"] = "miss4", ["MULTI_LAUNCHER5"] = "miss2", ["MULTI_LAUNCHER6"] = "miss3", ["MULTI_LAUNCHER7"] = "miss7", ["MULTI_LAUNCHER8"] = "miss1",
        ["VORTEX"] = "vortex", ["ORB_OF_TREACHERY"] = "treach", ["GORILLA_PUNCH"] = "punch", ["WALKER_PUNCH"] = "punch", ["VIRUS"] = "virus",
        ["BEE_BOMB"] = "beebomb", ["WASP_LIGHT_STING"] = "wasplite", ["WASP_METAL_STING"] = "waspmis",
    };

    private readonly Dictionary<(string, int), Texture2D?> _bitmaps = [];
    private readonly Dictionary<Mounting, float> _drop = [];
    private List<(WeaponMount Weapon, bool Selected)> _weapons = [];
    private IReadOnlyList<GunPlace>? _places;
    private IReadOnlyList<AutoGun> _autos = [];
    private bool _autosHeld;

    private ToolPlace? _tool;
    private float _toolDrop;

    /// <summary>A tool beside the weapons: how far its wait has come (1 once ready), the seconds left of it, whether its key would work now, and the key.</summary>
    public sealed record ToolPlace(float Share, float SecondsLeft, bool Ready, KeyMap.Act Trigger);

    /// <summary>The driven machine's tool that waits between uses, drawn after its weapons; null for none.</summary>
    public void ShowTool(ToolPlace? tool) => _tool = tool;

    /// <summary>A place for a gun: what is on it, if anything, and what fires it.</summary>
    public sealed record GunPlace(Mounting Mounting, WeaponMount? Weapon, IReadOnlyList<KeyMap.Act> Triggers);

    /// <summary>Whether the driver holds a trigger, which the game knows better than the system when the focus came and went.</summary>
    public Func<KeyMap.Act, bool> Held { get; set; } = KeyMap.Held;

    /// <summary>Whether a held trigger waits for the gun to come round ("Fire waits for the gun"): it is drawn held, but dimmed.</summary>
    public Func<KeyMap.Act, bool> Waiting { get; set; } = _ => false;

    /// <summary>Where the marks under the panels end, in pixels from the top; 0 without any.</summary>
    public float Bottom { get; private set; }

    /// <summary>What the panels and the marks under them take of the screen; empty without any.</summary>
    public Rect2 Area { get; private set; }

    /// <summary>How far down, in pixels, the panels start at least: below the plates of a Wired run or a battle over them.</summary>
    public float Top { get; set; }

    public static WeaponDisplay Create() => new() { Name = "Weapons", MouseFilter = MouseFilterEnum.Ignore, Visible = false };

    /// <summary>The panels from left to right: each upper gun its driver fires (the Paladin's) next to the one below it.</summary>
    private static readonly Mounting[] Panels = [Mounting.Left, Mounting.Auto1, Mounting.Top, Mounting.Auto2, Mounting.Right];

    /// <summary>Starts the panels dropping down, one after another, as on taking over a machine.</summary>
    public void Start()
    {
        _drop.Clear();
        var order = 0;
        foreach (var mounting in Panels)
            _drop[mounting] = -DropDelay * order++ / DropTime * DropFrames;
        _toolDrop = -DropDelay * order / DropTime * DropFrames;
    }

    /// <summary>The driven machine's weapons, and which of them are selected to fire.</summary>
    public void Show(IReadOnlyList<WeaponMount> weapons, int selected) =>
        _weapons = weapons.Select((w, i) => (w, (selected & (1 << i)) != 0)).ToList();

    /// <summary>With a trigger for each weapon, the machine's places for guns; null where Tab picks the weapons, which draws no marks.</summary>
    public void ShowTriggers(IReadOnlyList<GunPlace>? places) => _places = places;

    /// <summary>A Wired hero's automatic guns, a small row under the panels, and whether the player holds their fire.</summary>
    public void ShowAutoGuns(IReadOnlyList<AutoGun> guns, bool held) => (_autos, _autosHeld) = (guns, held);

    private double _sinceDrawn = 1;

    public override void _Process(double delta)
    {
        if (!Visible)
            return;
        void Drop(Mounting mounting, bool down)
        {
            var drop = _drop.GetValueOrDefault(mounting);
            var step = (float)delta / DropTime * DropFrames;
            _drop[mounting] = down ? Mathf.Min(DropFrames, drop + step) : Mathf.Max(0, drop - step);
        }
        // A battery's copies share their mounting's panel: it is down while any of them is selected.
        foreach (var mounting in _weapons.Select(w => w.Weapon.Mounting).Distinct())
            Drop(mounting, _weapons.Any(w => w.Weapon.Mounting == mounting && w.Selected));
        foreach (var place in _places ?? [])
            if (place.Weapon is null)
                Drop(place.Mounting, true);
        _toolDrop = Mathf.Min(DropFrames, _toolDrop + (float)delta / DropTime * DropFrames);
        // Drawing it takes half a millisecond: thirty times a second is enough for what moves on it.
        _sinceDrawn += delta;
        if (_sinceDrawn < 1 / 30.0)
            return;
        _sinceDrawn = 0;
        QueueRedraw();
    }

    public override void _Draw()
    {
        if (Plated)
        {
            DrawPlates();
            return;
        }
        var scale = HudScale.Of(GetViewportRect().Size);
        // The original's panels start below a border of 5 % of the screen, and below the plates over them.
        var at = new Vector2(1, (int)Mathf.Max(GetViewportRect().Size.Y * 0.05f, Mathf.Ceil(Top)));
        var (start, end) = (at, at);
        Bottom = 0;
        foreach (var mounting in Panels)
        {
            var battery = _weapons.Where(w => w.Weapon.Mounting == mounting).Select(w => w.Weapon).ToList();
            var weapon = battery.FirstOrDefault();
            var place = _places?.FirstOrDefault(p => p.Mounting == mounting);
            if (weapon is null && place is null)
                continue;
            var frame = (int)_drop.GetValueOrDefault(mounting);
            if (Bitmap("weapon", scale) is not { } background)
                continue;
            if (frame >= DropFrames)
            {
                DrawTexture(background, at);
                if (weapon is null)
                {
                    DrawRect(new Rect2(at + new Vector2(8, 33) * scale, new Vector2(background.GetWidth() - 16 * scale, 34 * scale)), new Color(0, 0, 0, 0.55f));
                    Say(at + new Vector2(background.GetWidth() / 2f, 54 * scale), Lang.T("Empty"), Mathf.RoundToInt(9 * scale), MenuTheme.Text, 0.5f);
                }
                else if (Icons.TryGetValue(weapon.Spec.TypeName, out var icon) && Bitmap(icon, scale) is { } picture)
                    DrawTexture(picture, (at + new Vector2(8, 33) * scale).Round());
                // The copy due next is the one most charged.
                if (weapon is not null && Bitmap("chrgey", scale) is { } charge)
                {
                    var width = charge.GetWidth() * battery.Max(w => w.ChargePercent) / 100;
                    DrawTextureRectRegion(charge, new Rect2((at + new Vector2(9, 19) * scale).Round(), new Vector2(width, charge.GetHeight())),
                        new Rect2(0, 0, width, charge.GetHeight()));
                }
                if (battery.Count > 1)
                    DrawBattery(battery, at, background.GetWidth(), scale);
            }
            else if (Bitmap($"weap{Math.Max(0, frame)}", scale) is { } dropping)
            {
                DrawTexture(dropping, at);
            }
            if (place is not null)
                DrawTriggers(place, at + new Vector2(background.GetWidth() / 2f, background.GetHeight() + 3 * scale), scale);
            end = new Vector2(at.X + background.GetWidth(), Mathf.Max(end.Y, Mathf.Max(at.Y + background.GetHeight(), Bottom)));
            at.X += background.GetWidth() + Mathf.Round(2 * scale);
        }
        if (_autos.Count > 0)
            end = DrawAutoGuns(new Vector2(start.X + Mathf.Round(2 * scale), end.Y + Mathf.Round(4 * scale)), end, scale);
        if (_tool is { } tool && Bitmap("weapon", scale) is { } panel)
        {
            if (_toolDrop >= DropFrames)
                DrawTool(tool, panel, at, scale);
            else if (Bitmap($"weap{Math.Max(0, (int)_toolDrop)}", scale) is { } dropping)
                DrawTexture(dropping, at);
            end = new Vector2(at.X + panel.GetWidth(), Mathf.Max(end.Y, Mathf.Max(at.Y + panel.GetHeight(), Bottom)));
        }
        Area = new Rect2(start, end - start);
    }

    /// <summary>
    /// The automatic guns: for each a little plate with its weapon's icon at half its size, its charge under it and a lamp that
    /// is lit while it has a target; while they hold their fire they are dimmed and say so.
    /// </summary>
    private Vector2 DrawAutoGuns(Vector2 at, Vector2 end, float scale)
    {
        var size = Mathf.RoundToInt(8 * scale);
        var word = _autosHeld ? Lang.T("Auto: hold [{0}]", KeyMap.Name(KeyMap.Act.AutoGuns)) : Lang.T("Auto [{0}]", KeyMap.Name(KeyMap.Act.AutoGuns));
        Say(at + new Vector2(0, 8 * scale), word, size, _autosHeld ? MenuTheme.Bright : MenuTheme.Dim.Lightened(0.2f), 0);
        at.Y += Mathf.Round(11 * scale);
        var box = new Vector2(Mathf.Round(39 * scale), Mathf.Round(24 * scale));
        foreach (var gun in _autos)
        {
            var plate = new Rect2(at, box);
            var lit = gun.Target is not null;
            DrawRect(plate, new Color(0, 0, 0, 0.55f));
            if (Icons.TryGetValue(gun.Weapons[0].Spec.TypeName, out var icon) && Bitmap(icon, scale) is { } picture)
                DrawTextureRect(picture, new Rect2(at + new Vector2(2, 2) * scale, picture.GetSize() * 0.5f), false, new Color(1, 1, 1, _autosHeld ? 0.35f : 0.9f));
            var charge = gun.Weapons.Max(w => w.ChargePercent) / 100f;
            DrawRect(new Rect2(at + new Vector2(2, 21) * scale, new Vector2((box.X - 4 * scale) * charge, 1.5f * scale)), new Color(MenuTheme.Glow, _autosHeld ? 0.35f : 0.9f));
            DrawRect(plate, new Color(lit ? MenuTheme.Glow : MenuTheme.Dim, lit ? 0.9f : 0.5f), false, scale);
            if (lit)
                DrawRect(new Rect2(plate.End.X - 5 * scale, at.Y + 2 * scale, 3 * scale, 3 * scale), MenuTheme.Glow);
            at.X += box.X + Mathf.Round(3 * scale);
        }
        Bottom = at.Y + box.Y;
        return new Vector2(Mathf.Max(end.X, at.X), Bottom);
    }

    /// <summary>The tool's panel: the scanner's rings in a weapon's place, dim with the seconds over them while it waits, the bar as far as the wait has come, its key under it.</summary>
    private void DrawTool(ToolPlace tool, Texture2D panel, Vector2 at, float scale)
    {
        DrawTexture(panel, at);
        // The panel is a frame: a dark ground behind the rings, as an empty place has, so that they read over bright sand.
        DrawRect(new Rect2(at + new Vector2(8, 33) * scale, new Vector2(panel.GetWidth() - 16 * scale, 34 * scale)), new Color(0, 0, 0, 0.55f));
        var colour = tool.Ready ? MenuTheme.Glow : MenuTheme.Dim;
        var centre = at + new Vector2(panel.GetWidth() / 2f, 50 * scale);
        DrawCircle(centre, 1.6f * scale, colour);
        foreach (var radius in new[] { 5f, 9.5f, 14f })
            DrawArc(centre, radius * scale, 0, Mathf.Tau, 32, new Color(colour, radius < 6 ? 1 : radius < 10 ? 0.8f : 0.55f), Mathf.Max(1, scale), true);
        DrawLine(centre, centre + new Vector2(10, -10) * scale, colour, Mathf.Max(1, scale), true);
        if (!tool.Ready && tool.SecondsLeft > 0)
        {
            var size = Mathf.RoundToInt(13 * scale);
            var seconds = $"{Mathf.CeilToInt(tool.SecondsLeft)}";
            var font = MenuTheme.Font;
            var baseline = centre + new Vector2(-font.GetStringSize(seconds, HorizontalAlignment.Left, -1, size).X / 2, 4.5f * scale);
            DrawStringOutline(font, baseline, seconds, HorizontalAlignment.Left, -1, size, Mathf.Max(2, Mathf.RoundToInt(2 * scale)), Colors.Black);
            DrawString(font, baseline, seconds, HorizontalAlignment.Left, -1, size, Colors.White);
        }
        if (Bitmap("chrgey", scale) is { } charge)
        {
            var width = charge.GetWidth() * Mathf.Clamp(tool.Share, 0, 1);
            DrawTextureRectRegion(charge, new Rect2((at + new Vector2(9, 19) * scale).Round(), new Vector2(width, charge.GetHeight())),
                new Rect2(0, 0, width, charge.GetHeight()));
        }
        var capSize = Mathf.RoundToInt(8 * scale);
        var name = KeyMap.Name(tool.Trigger);
        var wide = MenuTheme.Font.GetStringSize(name, HorizontalAlignment.Left, -1, capSize).X + 6 * scale;
        var top = at + new Vector2(panel.GetWidth() / 2f, panel.GetHeight() + 3 * scale);
        DrawKeyCap(name, new Rect2(top.X - wide / 2, top.Y + 2 * scale, wide, 13 * scale), !tool.Ready ? MenuTheme.Dim : Held(tool.Trigger) ? Colors.White : MenuTheme.Glow, capSize, scale);
        Bottom = Mathf.Max(Bottom, top.Y + 19 * scale);
    }

    /// <summary>A battery's marks on its panel: "×n" in the icon's top right corner, and between bar and icon a pip for each copy, lit while loaded.</summary>
    private void DrawBattery(IReadOnlyList<WeaponMount> battery, Vector2 at, float panel, float scale)
    {
        var mark = Lang.T("×{0}", battery.Count);
        var size = Mathf.RoundToInt(9 * scale);
        var width = MenuTheme.Font.GetStringSize(mark, HorizontalAlignment.Left, -1, size).X + 4 * scale;
        var plate = new Rect2(at + new Vector2(77 * scale - width, 34 * scale), new Vector2(width, 11 * scale));
        DrawRect(plate, new Color(MenuTheme.Bright, 0.92f));
        DrawString(MenuTheme.Font, plate.Position + new Vector2(2 * scale, 9 * scale), mark, HorizontalAlignment.Left, -1, size, MenuTheme.OnLight);
        var (wide, gap) = (6 * scale, 3 * scale);
        var x = at.X + (panel - (battery.Count * wide + (battery.Count - 1) * gap)) / 2;
        var loaded = battery.Count(w => w.ChargePercent >= 100);
        for (var pip = 0; pip < battery.Count; pip++)
        {
            var box = new Rect2(x + pip * (wide + gap), at.Y + 28.5f * scale, wide, 3 * scale);
            DrawRect(box, pip < loaded ? MenuTheme.Glow : new Color(0, 0, 0, 0.7f));
            if (pip >= loaded)
                DrawRect(box, new Color(MenuTheme.Glow, 0.5f), false, 1);
        }
    }

    /// <summary>What fires a place, side by side and centred on a point; it lights up while held.</summary>
    private void DrawTriggers(GunPlace place, Vector2 top, float scale)
    {
        var size = Mathf.RoundToInt(8 * scale);
        var gap = 3 * scale;
        float Wide(KeyMap.Act act) => IsPlainButton(act) ? 12 * scale : MenuTheme.Font.GetStringSize(KeyMap.Name(act), HorizontalAlignment.Left, -1, size).X + 6 * scale;
        var x = top.X - (place.Triggers.Sum(Wide) + gap * (place.Triggers.Count - 1)) / 2;
        foreach (var act in place.Triggers)
        {
            var colour = place.Weapon is null ? MenuTheme.Dim : Held(act) ? Waiting(act) ? new Color(1, 1, 1, 0.4f) : Colors.White : MenuTheme.Glow;
            if (IsPlainButton(act))
                DrawMouse(KeyMap.Button(act)!.Value, new Rect2(x, top.Y, 12 * scale, 17 * scale), colour, scale);
            else
                DrawKeyCap(KeyMap.Name(act), new Rect2(x, top.Y + 2 * scale, Wide(act), 13 * scale), colour, size, scale);
            x += Wide(act) + gap;
        }
        Bottom = Mathf.Max(Bottom, top.Y + 19 * scale);
    }

    // The three a little mouse can show; the thumb buttons go by name.
    private static bool IsPlainButton(KeyMap.Act act) => Gamepad.NameOf(act) is null && KeyMap.Button(act) is MouseButton.Left or MouseButton.Right or MouseButton.Middle;

    /// <summary>A mouse seen from above with the one button filled in.</summary>
    private void DrawMouse(MouseButton button, Rect2 box, Color colour, float scale)
    {
        const int steps = 8;
        var radius = box.Size.X / 2;
        var (middle, waist) = (box.Position.X + radius, box.Position.Y + radius * 1.3f);
        Vector2 Arc(float centre, int step) => new Vector2(middle, centre) + Vector2.FromAngle(step * Mathf.Pi / steps) * radius;
        var (high, low) = (box.Position.Y + radius, box.End.Y - radius);
        var shell = Enumerable.Range(steps, steps + 1).Select(step => Arc(high, step)).Concat(Enumerable.Range(0, steps + 1).Select(step => Arc(low, step))).ToArray();
        DrawColoredPolygon(shell, new Color(0, 0, 0, 0.6f));
        if (button == MouseButton.Middle)
            DrawRect(new Rect2(middle - 1.5f * scale, box.Position.Y + 1.5f * scale, 3 * scale, 5 * scale), colour);
        else
        {
            var quarter = button == MouseButton.Left ? Enumerable.Range(steps, steps / 2 + 1) : Enumerable.Range(steps + steps / 2, steps / 2 + 1).Reverse();
            var edge = button == MouseButton.Left ? box.Position.X : box.End.X;
            DrawColoredPolygon([new Vector2(middle, waist), new Vector2(edge, waist), .. quarter.Select(step => Arc(high, step))], colour);
        }
        var line = new Color(colour, 0.8f);
        DrawPolyline([.. shell, shell[0]], line, scale, true);
        DrawLine(new Vector2(box.Position.X, waist), new Vector2(box.End.X, waist), line, scale);
        DrawLine(new Vector2(middle, box.Position.Y), new Vector2(middle, waist), line, scale);
    }

    private void DrawKeyCap(string key, Rect2 box, Color colour, int size, float scale)
    {
        DrawRect(box, new Color(0, 0, 0, 0.6f));
        DrawRect(box, new Color(colour, 0.75f), false, scale);
        Say(box.Position + new Vector2(box.Size.X / 2, box.Size.Y - 3.5f * scale), key, size, colour, 0.5f);
    }

    private void Say(Vector2 at, string text, int size, Color colour, float align)
    {
        var font = MenuTheme.Font;
        DrawString(font, at - new Vector2(font.GetStringSize(text, HorizontalAlignment.Left, -1, size).X * align, 0), text, HorizontalAlignment.Left, -1, size, colour);
    }

    // The panel's art at the screen's scale: enlarged where tools/hud-sharp made it, else blown up by Scale2x.
    private static Texture2D? Bitmap(string name, float scale) => HudArt.Get($"fstpersn/weapon/{name}.bmp", scale, HudArt.Fallback.Scale2x);
}
