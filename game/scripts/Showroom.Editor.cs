using System.Text.Json;
using System.Text.Json.Nodes;
using Godot;
using Machines.Import.Model;

namespace Machines.Game;

/// <summary>
/// The showroom's part editor (user 2026-12-18: "die Teile noch bewegen und neu positionieren", the eye box or the
/// weapons, so a remade machine looks right in the game). It works on the HD look of the machine in front, where that
/// is a built model (classic/built). G turns it on; Tab picks a part (a yellow box shows it), the arrow keys and
/// Page Up/Down move it, R switches them to turning, + and - scale it; a part named l… or r… takes its twin along,
/// mirrored (M switches that off). Ctrl+Z takes the last step back, Backspace all of the part's. Ctrl+S writes it into
/// the model of every race (<see cref="RigAdjust"/>), a copy of the files before into renders/showroom-backup.
/// </summary>
public partial class Showroom
{
    private const int HdLook = 2;

    private bool _editing;
    private bool _turnMode;
    private bool _twins = true;
    private int _part;
    private int[] _parts = [];
    private Row? _editRow;
    private MeshInstance3D? _marker;

    /// <summary>Each changed part's step in the machine's axes (about where the part stands), and the steps before.</summary>
    private readonly Dictionary<int, Transform3D> _moved = [];
    private readonly Stack<Dictionary<int, Transform3D>> _undo = new();

    /// <summary>Each changed part's transform as the animation left it and as the edit set it, last frame.</summary>
    private readonly Dictionary<int, (Transform3D Before, Transform3D Set)> _shown = [];
    private string _saved = "";

    private Row? CurrentRow => _rows.Count == 0 ? null : _rows[Math.Clamp(_current, 0, _rows.Count - 1)];

    private string? BuiltFile(Row row, Race race) =>
        _assets[HdLook].ModelFile(row.Id, race) is { } path && path.Replace('\\', '/').Contains("/built/models/") ? path : null;

    private void ToggleEditor()
    {
        if (_editing)
        {
            StopEditing();
            return;
        }
        if (CurrentRow is not { } row || row.Views[HdLook] is null || row.Rigs[HdLook] is not { } rig)
            return;
        if (BuiltFile(row, Race.Red) is null)
        {
            _saved = "Dieses HD-Modell ist noch nicht gebaut (classic/built): nichts zu verschieben.";
            return;
        }
        _editing = true;
        _editRow = row;
        // Parts that show something: their own mesh or one below them. The root stays put.
        _parts = Enumerable.Range(1, rig.Nodes.Length - 1).Where(i => Shows(rig, i)).ToArray();
        _part = Math.Max(0, Array.FindIndex(_parts, i => i == rig.Faceplate));
        _saved = "";
        CloseUp(HdLook, false);
        Mark();
    }

    private static bool Shows(Rig rig, int node) =>
        rig.Nodes[node].Mesh is not null || Enumerable.Range(0, rig.Nodes.Length).Any(i => i != node && rig.Nodes[i].Parent == node && Shows(rig, i));

    private void StopEditing()
    {
        _editing = false;
        _marker?.QueueFree();
        _marker = null;
        if (_moved.Count > 0)
            _saved = "Ungespeicherte Änderungen bleiben sichtbar, bis du die Maschine speicherst (G, Strg+S) oder den Showroom schließt.";
    }

    /// <summary>Every frame after the animation: the changed parts stand where the edit put them.</summary>
    private void ShowEdits()
    {
        if (_editRow?.Views[HdLook] is not { } view || _editRow.Rigs[HdLook] is not { } rig)
            return;
        var adjustments = Adjustments(rig).ToDictionary(p => p.Node, p => p.Adjust);
        foreach (var (node, adjust) in adjustments)
        {
            var now = view[node];
            if (_shown.TryGetValue(node, out var last) && now.IsEqualApprox(last.Set))
                now = last.Before;
            var set = now * adjust;
            view[node] = set;
            _shown[node] = (now, set);
        }
        // A part no longer changed (undone) goes back to what the animation gives it.
        foreach (var node in _shown.Keys.Where(n => !adjustments.ContainsKey(n)).ToArray())
        {
            if (view[node].IsEqualApprox(_shown[node].Set))
                view[node] = _shown[node].Before;
            _shown.Remove(node);
        }
    }

    /// <summary>The changes within each part (after its own transform), twins mirrored along.</summary>
    private IEnumerable<(int Node, Transform3D Adjust)> Adjustments(Rig rig)
    {
        var done = new Dictionary<int, Transform3D>();
        foreach (var (node, step) in _moved)
        {
            done[node] = Within(rig, node, step);
            if (_twins && Twin(rig, node) is var twin and >= 0 && !_moved.ContainsKey(twin))
                done[twin] = Within(rig, twin, Mirror * step * Mirror);
        }
        return done.Select(p => (p.Key, p.Value));
    }

    /// <summary>The machine's left and right swap (Godot's z is the original's y).</summary>
    private static readonly Transform3D Mirror = new(new Basis(new Vector3(1, 0, 0), new Vector3(0, 1, 0), new Vector3(0, 0, -1)), Vector3.Zero);

    private static Transform3D Within(Rig rig, int node, Transform3D step)
    {
        var rest = AtRest(rig, node);
        return rest.AffineInverse() * step * rest;
    }

    /// <summary>A part's place in the machine at rest.</summary>
    private static Transform3D AtRest(Rig rig, int node)
    {
        var at = rig.Nodes[node].Rest;
        for (var i = rig.Nodes[node].Parent; i >= 0 && i < rig.Nodes.Length; i = rig.Nodes[i].Parent)
        {
            at = rig.Nodes[i].Rest * at;
            if (rig.Nodes[i].Parent == i)
                break;
        }
        return at;
    }

    /// <summary>The part of the other side: l… for r… and back, or -1.</summary>
    private static int Twin(Rig rig, int node)
    {
        var name = rig.Nodes[node].Name;
        var side = name.Length < 2 ? ' ' : char.ToLowerInvariant(name[0]);
        if (side is not ('l' or 'r'))
            return -1;
        var other = (side == 'l' ? "r" : "l") + name[1..];
        return Array.FindIndex(rig.Nodes, n => n.Name.Equals(other, StringComparison.OrdinalIgnoreCase));
    }

    private int Selected => _parts.Length == 0 ? -1 : _parts[Math.Clamp(_part, 0, _parts.Length - 1)];

    /// <summary>A step for the selected part, in the machine's axes (x ahead, y up, z its right side), about where it stands now.</summary>
    private void Step(Vector3 move, Vector3 turn, float scale)
    {
        if (_editRow?.Rigs[HdLook] is not { } rig || Selected < 0)
            return;
        var node = Selected;
        _undo.Push(new Dictionary<int, Transform3D>(_moved));
        var step = _moved.TryGetValue(node, out var s) ? s : Transform3D.Identity;
        var pivot = (step * AtRest(rig, node)).Origin;
        var basis = Basis.FromEuler(turn) * Basis.FromScale(Vector3.One * scale);
        var around = new Transform3D(Basis.Identity, pivot) * new Transform3D(basis, Vector3.Zero) * new Transform3D(Basis.Identity, -pivot);
        _moved[node] = new Transform3D(Basis.Identity, move) * around * step;
        _saved = "";
    }

    private bool EditKey(InputEventKey k)
    {
        if (!_editing)
            return false;
        var fine = !k.ShiftPressed;
        var (metres, degrees) = (fine ? 0.01f : 0.05f, Mathf.DegToRad(fine ? 1 : 5));
        // As the machine sees it: up ahead (+x), down back, left to its left (+z, the original's y), right to its right.
        Vector3? along = k.Keycode switch
        {
            Key.Up => new Vector3(1, 0, 0),
            Key.Down => new Vector3(-1, 0, 0),
            Key.Left => new Vector3(0, 0, 1),
            Key.Right => new Vector3(0, 0, -1),
            Key.Pageup => Vector3.Up,
            Key.Pagedown => Vector3.Down,
            _ => null,
        };
        if (along is { } direction)
        {
            if (_turnMode)
            {
                // Up/down tilts the nose, left/right turns about the vertical, Page Up/Down rolls.
                var turn = k.Keycode switch
                {
                    Key.Up => new Vector3(0, 0, -1),
                    Key.Down => new Vector3(0, 0, 1),
                    Key.Left => new Vector3(0, 1, 0),
                    Key.Right => new Vector3(0, -1, 0),
                    Key.Pageup => new Vector3(1, 0, 0),
                    _ => new Vector3(-1, 0, 0),
                };
                Step(Vector3.Zero, turn * degrees, 1);
            }
            else
                Step(direction * metres, Vector3.Zero, 1);
            return true;
        }
        if (k.Echo)
            return k.Keycode is Key.Plus or Key.Minus or Key.KpAdd or Key.KpSubtract or Key.Equal;
        switch (k.Keycode)
        {
            case Key.Tab:
                _part = (_part + (k.ShiftPressed ? _parts.Length - 1 : 1)) % Math.Max(1, _parts.Length);
                Mark();
                return true;
            case Key.R:
                _turnMode = !_turnMode;
                return true;
            case Key.M:
                _twins = !_twins;
                return true;
            case Key.Plus or Key.KpAdd or Key.Equal:
                Step(Vector3.Zero, Vector3.Zero, fine ? 1.01f : 1.05f);
                return true;
            case Key.Minus or Key.KpSubtract:
                Step(Vector3.Zero, Vector3.Zero, fine ? 1 / 1.01f : 1 / 1.05f);
                return true;
            case Key.Z when k.CtrlPressed:
                if (_undo.Count > 0)
                {
                    _moved.Clear();
                    foreach (var (node, step) in _undo.Pop())
                        _moved[node] = step;
                }
                return true;
            case Key.Backspace:
                _undo.Push(new Dictionary<int, Transform3D>(_moved));
                _moved.Remove(Selected);
                return true;
            case Key.S when k.CtrlPressed:
                Save();
                return true;
            case Key.G or Key.Escape:
                StopEditing();
                return true;
        }
        return false;
    }

    /// <summary>A yellow box round the selected part and what hangs on it, moving with it.</summary>
    private void Mark()
    {
        _marker?.QueueFree();
        _marker = null;
        if (_editRow?.Views[HdLook] is not { } view || Selected < 0 || view.FindChild($"Part{Selected}", true, false) is not Node3D part)
            return;
        Aabb? box = null;
        var inverse = part.GlobalTransform.AffineInverse();
        foreach (var mesh in part.FindChildren("*", "MeshInstance3D", true, false).OfType<MeshInstance3D>().Prepend(part.GetNodeOrNull<MeshInstance3D>("Mesh")))
        {
            if (mesh?.Mesh is null)
                continue;
            var b = inverse * mesh.GlobalTransform * mesh.Mesh.GetAabb();
            box = box is { } a ? a.Merge(b) : b;
        }
        if (box is not { } found)
            return;
        var lines = new ImmediateMesh();
        lines.SurfaceBegin(Mesh.PrimitiveType.Lines);
        Vector3 Corner(int i) => found.Position + found.Size * new Vector3(i & 1, (i >> 1) & 1, (i >> 2) & 1);
        foreach (var (a, b) in new[] { (0, 1), (2, 3), (4, 5), (6, 7), (0, 2), (1, 3), (4, 6), (5, 7), (0, 4), (1, 5), (2, 6), (3, 7) })
        {
            lines.SurfaceAddVertex(Corner(a));
            lines.SurfaceAddVertex(Corner(b));
        }
        lines.SurfaceEnd();
        _marker = new MeshInstance3D
        {
            Mesh = lines,
            MaterialOverride = new StandardMaterial3D
            {
                ShadingMode = BaseMaterial3D.ShadingModeEnum.Unshaded, AlbedoColor = new Color(1, 0.85f, 0.1f), NoDepthTest = true,
            },
            CastShadow = GeometryInstance3D.ShadowCastingSetting.Off,
        };
        part.AddChild(_marker);
    }

    private void Save()
    {
        if (_editRow is not { } row || row.Rigs[HdLook] is not { } rig || _moved.Count == 0)
            return;
        var changes = Adjustments(rig).ToArray();
        var backup = Path.Combine(Paths.Root, "renders", "showroom-backup", DateTime.Now.ToString("yyyy-MM-dd_HH-mm-ss"));
        var written = new List<string>();
        var files = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
        try
        {
            foreach (var race in new[] { Race.Red, Race.Blue, Race.Green, Race.Yellow })
            {
                // A machine painted by LackShader has one file for every race, the red one: changed once.
                if (BuiltFile(row, race) is not { } file || !files.Add(Path.GetFullPath(file)))
                    continue;
                Directory.CreateDirectory(Path.Combine(backup, race.ToString().ToLowerInvariant()));
                File.Copy(file, Path.Combine(backup, race.ToString().ToLowerInvariant(), Path.GetFileName(file)), true);
                var model = JsonNode.Parse(File.ReadAllText(file))!;
                foreach (var (node, adjust) in changes)
                    RigAdjust.Bake(model, node, Export(adjust));
                RigAdjust.Flatten(model);
                File.WriteAllText(file, model.ToJsonString(new JsonSerializerOptions { WriteIndented = false }));
                written.Add(race.ToString());
            }
        }
        catch (Exception e)
        {
            _saved = $"Speichern fehlgeschlagen: {e.Message}";
            GD.PrintErr($"Showroom: {e}");
            return;
        }
        // The machine anew from its files: fresh assets, so nothing comes from the cache.
        _assets[HdLook] = new ClassicAssets(Paths.Root, ModelLook.Hd);
        var old = row.Views[HdLook]!;
        if (_assets[HdLook].RigFor(row.Id, Race.Red) is { } fresh)
        {
            var view = RigView.Create(fresh);
            AddChild(view);
            view.Transform = old.Transform;
            row.Views[HdLook] = view;
            row.Rigs[HdLook] = fresh;
            if (fresh.Faceplate >= 0 && view.FindChild($"Part{fresh.Faceplate}", true, false) is Node3D face)
                row.Faces[HdLook] = face;
            old.QueueFree();
        }
        _moved.Clear();
        _undo.Clear();
        _shown.Clear();
        _saved = $"Gespeichert: {string.Join(", ", written)} (Sicherung in renders/showroom-backup).";
        Mark();
    }

    /// <summary>A Godot transform (y up) in the export's layout and axes (z up): C M C, with C the swap of y and z.</summary>
    private static double[] Export(Transform3D t)
    {
        static double[] Swap(Vector3 v) => [v.X, v.Z, v.Y];
        return [.. Swap(t.Basis.X), .. Swap(t.Basis.Z), .. Swap(t.Basis.Y), .. Swap(t.Origin)];
    }

    /// <summary>For checks: MACHINES_SHOWROOM_EDIT=&lt;part&gt;,&lt;ahead&gt;,&lt;up&gt;,&lt;left&gt;[,save] moves a part of the row in front.</summary>
    private void EditForShot()
    {
        if (System.Environment.GetEnvironmentVariable("MACHINES_SHOWROOM_EDIT") is not { Length: > 0 } spec)
            return;
        var bits = spec.Split(',');
        ToggleEditor();
        if (!_editing || _editRow?.Rigs[HdLook] is not { } rig)
            return;
        _part = Math.Max(0, Array.FindIndex(_parts, i => rig.Nodes[i].Name == bits[0]));
        Mark();
        float At(int i) => bits.Length > i ? float.Parse(bits[i], System.Globalization.CultureInfo.InvariantCulture) : 0;
        Step(new Vector3(At(1), At(2), At(3)), Vector3.Zero, 1);
        if (bits.Length > 4 && bits[4] == "save")
            Save();
        GD.Print($"Showroom edit: {rig.Nodes[Selected].Name} {_saved}");
    }

    private string EditorHud()
    {
        if (!_editing)
            return _saved.Length > 0 ? "\n" + _saved : "\nG Teile verschieben (HD)";
        var rig = _editRow?.Rigs[HdLook];
        var names = rig is null ? "" : string.Join("  ", _parts.Select((n, i) =>
            (i == _part ? "[" : "") + rig.Nodes[n].Name + (_moved.ContainsKey(n) ? "*" : "") + (i == _part ? "]" : "")));
        return "\nEDITOR · Tab Teil · Pfeile (aus Sicht der Maschine) und Bild↑↓ " + (_turnMode ? "drehen" : "schieben") + " (Umschalt größer) · R schieben/drehen · +/- Größe · M Zwilling "
            + (_twins ? "an" : "aus") + " · Strg+Z zurück · Rück Teil zurücksetzen · Strg+S speichern · G aus\n" + names
            + (_saved.Length > 0 ? "\n" + _saved : "");
    }
}
