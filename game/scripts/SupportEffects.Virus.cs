using Godot;

namespace Machines.Game;

/// <summary>
/// The virus as a short circuit, the remake's own (the original never finished the weapon): yellow arcs crackle over every
/// infected machine for as long as it has the virus; at each second's drain they leap all over it, a light flashes, the
/// machine flickers dark like a failing lamp and smoke comes from its faceplate (Game.ShowVirus); when the virus jumps a
/// yellow bolt of lightning strikes from the one to the next; when it ends a last spark, and the arcs are gone. In both looks.
/// </summary>
public partial class SupportEffects
{
    private readonly Dictionary<ActorView, VirusArcs> _sick = [];

    /// <summary>The machines that have the virus now: arcs crackle over each, and leave with a last spark those that are over it.</summary>
    public void ShowVirus(IReadOnlyCollection<ActorView> infected)
    {
        foreach (var view in infected)
            if (!_sick.ContainsKey(view) && IsInstanceValid(view))
            {
                var arcs = VirusArcs.Over(view.Bounds, quiet: Mathf.Clamp(view.Bounds.Size.Length() * 1.5f, 4, 12));
                view.AddChild(arcs);
                arcs.Jolt();
                _sick[view] = arcs;
            }
        foreach (var (view, arcs) in _sick.Where(s => !infected.Contains(s.Key) || !IsInstanceValid(s.Key)).ToList())
        {
            if (IsInstanceValid(arcs))
                arcs.Fade();
            _sick.Remove(view);
        }
    }

    /// <summary>The virus takes its share: the arcs leap all over the machine and it flickers dark.</summary>
    public void VirusDrains(ActorView view)
    {
        if (_sick.TryGetValue(view, out var arcs) && IsInstanceValid(arcs))
            arcs.Jolt();
        Flicker(view);
    }

    /// <summary>The virus jumps from one machine to the next: a yellow bolt of lightning between them.</summary>
    public void VirusJumps(Vector3 from, Vector3 to) => Bolt(from, to, VirusArcs.Yellow, 0.35f);

    private static readonly Lazy<StandardMaterial3D> Dimmed = new(() => new StandardMaterial3D
    {
        ShadingMode = BaseMaterial3D.ShadingModeEnum.Unshaded,
        BlendMode = BaseMaterial3D.BlendModeEnum.Mul,
        AlbedoColor = new Color(0.3f, 0.3f, 0.32f),
    });

    private readonly HashSet<Node> _flickering = [];

    /// <summary>Its power fails for a moment: the machine goes dark twice, like a lamp on a loose wire.</summary>
    private void Flicker(ActorView view)
    {
        if (!_flickering.Add(view))
            return;
        var meshes = view.Shape().ToArray();
        void Dark(bool on)
        {
            foreach (var mesh in meshes)
                if (IsInstanceValid(mesh) && (on ? mesh.MaterialOverlay is null : mesh.MaterialOverlay == Dimmed.Value))
                    mesh.MaterialOverlay = on ? Dimmed.Value : null;
        }
        Dark(true);
        var tree = GetTree();
        tree.CreateTimer(0.06f).Timeout += () => Dark(false);
        tree.CreateTimer(0.11f).Timeout += () => Dark(true);
        tree.CreateTimer(0.15f).Timeout += () =>
        {
            Dark(false);
            _flickering.Remove(view);
        };
    }
}
