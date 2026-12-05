using Godot;
using Machines.Sim.Story;

namespace Machines.Game;

// The Löscher in the prologue (docs/STORY.md, Wiederkehrender Gegner): Wired's Widow hanging switched off in a clamp
// of deck A, in the dark livery act 1's last film gives him (kraterrand.cut: paint=0.3,0.15,0.14), so the machine on the wreck's
// bow is one the player has stood beside before.
public partial class Game
{
    /// <summary>The Löscher's livery until he has a model of his own: his colours multiplied by this, as in act 1's film.</summary>
    private static readonly Color EraserPaint = new(0.3f, 0.15f, 0.14f);

    private double _eraserLooked;

    /// <summary>Each second: the Löscher's model wears his livery (again, should the view have built its meshes anew).</summary>
    private void FollowEraser(double delta)
    {
        if ((_eraserLooked -= delta) > 0)
            return;
        _eraserLooked = 1;
        if (World.Story?.Director.Cast.GetValueOrDefault(Prologue.EraserRole) is not { } cast)
            return;
        foreach (var id in cast)
        {
            if (!_views.TryGetValue(id, out var view))
                continue;
            if (view.FindChildren("*", "MeshInstance3D", true, false).OfType<MeshInstance3D>().Any(mesh => mesh.MaterialOverlay is null))
                FilmCamera.PaintModel(view, EraserPaint);
        }
    }
}
