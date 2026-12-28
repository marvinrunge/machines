using Godot;
using Machines.Sim.Combat;
using Machines.Sim.World;

namespace Machines.Game;

// The weapon panels as plates of the remake's own HUDs (HudInk), beside the hero's, the pod's and the abilities' (user
// 2026-12-24: "Du kannst auch die Waffenslots ui angleichen"): name and trigger at the top, the weapon's picture, and its
// charge along the foot, in as many pieces as a battery has copies. In a run of Wired and a battle, whatever the look, and in
// the HD look everywhere; the original's hanging panels stay in the other looks' ordinary matches.
public partial class WeaponDisplay
{
    private const float PlateWide = 196, PlateHigh = 116, PlateStrip = 27, PlateGap = 7;
    private const float AutoWide = 92, AutoHigh = 60;

    private readonly Dictionary<Texture2D, Rect2> _painted = [];
    private HudInk? _ink;

    /// <summary>Whether the weapons stand on the remake's plates rather than in the original's panels.</summary>
    public bool Plated
    {
        get => _plated;
        set
        {
            if (_plated == value)
                return;
            _plated = value;
            // The weapons' pictures stand much smaller than they were taken.
            TextureFilter = value ? TextureFilterEnum.LinearWithMipmaps : TextureFilterEnum.ParentNode;
        }
    }

    private bool _plated;

    private void DrawPlates()
    {
        var ink = _ink ??= new HudInk(this);
        var view = GetViewportRect().Size;
        var u = ink.U = HudInk.ScaleFor(view);
        // In line with the hero's plate, and close under it.
        var start = new Vector2(16 * u, Mathf.Max(6 * u, Mathf.Ceil(Top) + 5 * u));
        var (at, end) = (start, start);
        Bottom = 0;
        // The upper guns their driver fires have a row of their own, each over the gun below it, as on the machine.
        var upper = new[] { Mounting.Auto1, Mounting.Auto2 };
        var rows = upper.Any(m => _weapons.Any(w => w.Weapon.Mounting == m) || _places?.Any(p => p.Mounting == m) == true);
        foreach (var mounting in rows ? [.. upper, Mounting.Left, Mounting.Right] : new[] { Mounting.Left, Mounting.Top, Mounting.Right })
        {
            if (rows && mounting == Mounting.Left)
                at = new Vector2(start.X, end.Y + PlateGap * u);
            var battery = _weapons.Where(w => w.Weapon.Mounting == mounting).Select(w => w.Weapon).ToList();
            var place = _places?.FirstOrDefault(p => p.Mounting == mounting);
            if (battery.Count == 0 && place is null)
                continue;
            var open = Mathf.Clamp(_drop.GetValueOrDefault(mounting) / DropFrames, 0, 1);
            var box = new Rect2(at, new Vector2(PlateWide, Mathf.Lerp(PlateStrip, PlateHigh, open)) * u);
            DrawPlate(ink, box, battery, place, open >= 1);
            end = new Vector2(box.End.X, Mathf.Max(end.Y, box.End.Y));
            at.X = box.End.X + PlateGap * u;
        }
        if (_autos.Count > 0)
            end = DrawAutoPlates(ink, new Vector2(start.X, end.Y + (end.Y > start.Y ? PlateGap : 0) * u), end);
        Bottom = end.Y > start.Y ? end.Y : 0;
        Area = new Rect2(start, end - start);
    }

    private void DrawPlate(HudInk ink, Rect2 box, List<WeaponMount> battery, GunPlace? place, bool open)
    {
        var u = ink.U;
        // The copy due next is the one most charged.
        var charge = battery.Count == 0 ? 0 : battery.Max(w => w.ChargePercent) / 100f;
        var held = place?.Triggers.Any(act => Held(act) && !Waiting(act)) == true && battery.Count > 0;
        var ready = open && charge >= 1;
        ink.Plate(box, HudInk.Plating, held ? Colors.White : ready ? MenuTheme.Glow : MenuTheme.Edge, 10);
        var left = place is null ? box.End.X - 8 * u : DrawPlateTriggers(ink, place, new Vector2(box.End.X - 7 * u, box.Position.Y + 4 * u));
        var name = battery.Count == 0 ? Lang.T("Empty")
            : battery[0].Spec.TypeName.StartsWith("SUPERCHARGE", StringComparison.Ordinal) ? Lang.T("Healing gun") : Lang.T(Studio.Title(battery[0].Spec.TypeName));
        ink.Say(box.Position + new Vector2(12, 19) * u, ink.Fit(name, 15, (left - box.Position.X) / u - 18), 15, open && battery.Count > 0 ? MenuTheme.Text : MenuTheme.Dim);
        if (!open || battery.Count == 0)
            return;
        var stage = new Rect2(box.Position + new Vector2(12, 28) * u, new Vector2(PlateWide - 24, PlateHigh - 52) * u);
        DrawPicture(battery[0], stage, charge >= 1 ? 1 : 0.55f);
        if (battery.Count > 1)
            ink.Say(new Vector2(stage.End.X, stage.End.Y - 1 * u), Lang.T("×{0}", battery.Count), 19, MenuTheme.Bright, 1, outline: 2);
        DrawCharge(ink, new Rect2(box.Position + new Vector2(12, PlateHigh - 17) * u, new Vector2(PlateWide - 24, 7) * u), battery);
    }

    /// <summary>The charge along a plate's foot, a piece for each copy of a battery: green once loaded, amber while it loads.</summary>
    private static void DrawCharge(HudInk ink, Rect2 bar, IReadOnlyList<WeaponMount> battery)
    {
        var gap = battery.Count > 1 ? 4 * ink.U : 0;
        var wide = (bar.Size.X - gap * (battery.Count - 1)) / battery.Count;
        var x = bar.Position.X;
        foreach (var share in battery.Select(w => w.ChargePercent / 100f).OrderDescending())
        {
            ink.Bar(new Rect2(x, bar.Position.Y, wide, bar.Size.Y), share, share >= 1 ? MenuTheme.Glow : HudInk.Warning);
            x += wide + gap;
        }
    }

    /// <summary>A weapon's picture as large as a box takes it, in its middle.</summary>
    private void DrawPicture(WeaponMount weapon, Rect2 box, float alpha)
    {
        // The weapon itself, taken from its HD model; else the original's picture of its round.
        if ((UnitIcons.Weapon(weapon.Spec.TypeName)
            ?? (Icons.TryGetValue(weapon.Spec.TypeName, out var icon) ? Bitmap(icon, HudScale.Of(GetViewportRect().Size)) : null)) is not { } picture)
            return;
        // The bitmaps leave a wide margin round some weapons: only what is painted counts.
        if (!_painted.TryGetValue(picture, out var part))
            _painted[picture] = part = picture.GetImage() is { } image && !image.IsCompressed() && image.GetUsedRect() is { Size: { X: > 0, Y: > 0 } } used
                ? new Rect2(used.Position, used.Size) : new Rect2(Vector2.Zero, picture.GetSize());
        var size = part.Size * Mathf.Min(box.Size.X / part.Size.X, box.Size.Y / part.Size.Y);
        DrawTextureRectRegion(picture, new Rect2(box.GetCenter() - size / 2, size), part, new Color(1, 1, 1, alpha));
    }

    /// <summary>What fires a plate's weapon, from its top right corner leftwards; returns where the marks begin.</summary>
    private float DrawPlateTriggers(HudInk ink, GunPlace place, Vector2 corner)
    {
        var u = ink.U;
        var x = corner.X;
        foreach (var act in place.Triggers.Reverse())
        {
            var colour = place.Weapon is null ? MenuTheme.Dim : Held(act) ? Waiting(act) ? new Color(1, 1, 1, 0.4f) : Colors.White : MenuTheme.Glow;
            if (IsPlainButton(act))
            {
                x -= 15 * u;
                DrawMouse(KeyMap.Button(act)!.Value, new Rect2(x, corner.Y, 15 * u, 21 * u), colour, 1.2f * u);
            }
            else
            {
                var word = KeyMap.Name(act);
                var wide = Mathf.Max(ink.Width(word, 14) + 10 * u, 21 * u);
                x -= wide;
                var cap = new Rect2(x, corner.Y, wide, 20 * u);
                DrawRect(cap, MenuTheme.Well);
                DrawRect(cap, new Color(colour, 0.75f), false, 1);
                ink.Say(cap.Position + new Vector2(wide / 2, 15 * u), word, 14, colour, 0.5f);
            }
            x -= 4 * u;
        }
        return x;
    }

    /// <summary>The automatic guns on small plates of their own: lit at the edge while they have a target, dimmed while they hold their fire.</summary>
    private Vector2 DrawAutoPlates(HudInk ink, Vector2 at, Vector2 end)
    {
        var u = ink.U;
        var word = _autosHeld ? Lang.T("Auto: hold [{0}]", KeyMap.Name(KeyMap.Act.AutoGuns)) : Lang.T("Auto [{0}]", KeyMap.Name(KeyMap.Act.AutoGuns));
        var strip = new Rect2(at, new Vector2(ink.Width(word, 14) + 24 * u, 22 * u));
        ink.Plate(strip, HudInk.Plating, _autosHeld ? HudInk.Warning : MenuTheme.Edge, 7);
        ink.Say(at + new Vector2(12, 16) * u, word, 14, _autosHeld ? HudInk.Warning : MenuTheme.Text);
        at.Y += (22 + 4) * u;
        foreach (var gun in _autos)
        {
            var box = new Rect2(at, new Vector2(AutoWide, AutoHigh) * u);
            var lit = gun.Target is not null && !_autosHeld;
            ink.Plate(box, HudInk.Plating, lit ? MenuTheme.Glow : MenuTheme.Edge, 8);
            DrawPicture(gun.Weapons[0], new Rect2(at + new Vector2(8, 6) * u, new Vector2(AutoWide - 16, AutoHigh - 24) * u), _autosHeld ? 0.35f : 1);
            DrawCharge(ink, new Rect2(at + new Vector2(8, AutoHigh - 12) * u, new Vector2(AutoWide - 16, 5) * u), gun.Weapons.ToList());
            at.X = box.End.X + PlateGap * u;
            end = new Vector2(Mathf.Max(end.X, box.End.X), box.End.Y);
        }
        return new Vector2(Mathf.Max(end.X, strip.End.X), end.Y);
    }
}
