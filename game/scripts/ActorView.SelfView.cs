using Godot;

namespace Machines.Game;

// The driven machine seen from its own faceplate (user's wish after the first play test): first person used to leave the
// whole machine out of its camera (DrivenLayer). Now only the parts the camera sits in or right beside stay out, so looking
// down shows its legs, wheels or tracks and its guns, and nothing is ever cut open by the near plane. Each frame, for each mesh:
// the camera's distance to the mesh's own box, in the mesh's space so a long thin leg is measured as it stands.
// The parts left out still cast their shadow (user 2026-12-01: "der Schatten ... sieht nicht komplett aus, weil das
// Ausgeblendete für den Schatten auch ausgeblendet ist"): a layer the camera culls casts no shadow into its picture either
// (Godot 4's cull mask counts for shadows too), so they stay on the usual layer and are drawn as shadows only.
public partial class ActorView
{
    /// <summary>How close the camera may come to a part's box before the part is left out, metres (the near plane is 0.1).</summary>
    private const float SelfClearance = 0.35f;

    /// <summary>
    /// Shows the driven machine to the first-person camera at <paramref name="camera"/>, all but the parts within
    /// <see cref="SelfClearance"/> of it; null leaves the whole machine out again (from behind, in a film).
    /// </summary>
    public void ShowSelf(Vector3? camera)
    {
        if (!_driven || _model is null)
            return;
        // What stands straight before the camera stays out too: the HD Commander's hull, whose eye box lies under the roof, filled the view.
        var way = camera is null || GetViewport()?.GetCamera3D() is not { } eye ? Vector3.Zero : -eye.GlobalBasis.Z;
        _ahead = new Vector3(way.X, 0, way.Z).Normalized() * AheadClear;
        // The model only: its marker, shadow plate, lamp cones and effects stay out of the picture.
        if (_model is MeshInstance3D whole)
            ShowPart(whole, camera);
        Layer(_model, camera);
    }

    // Which way the camera looks along the ground, and how far before it nothing of the machine's own may stand.
    private static Vector3 _ahead;
    private const float AheadClear = 3;

    private static void Layer(Node node, Vector3? camera)
    {
        foreach (var child in node.GetChildren())
        {
            if (child is MeshInstance3D mesh)
                ShowPart(mesh, camera);
            Layer(child, camera);
        }
    }

    // Meta on a part left out of the first-person picture but casting its shadow: how it cast before.
    private static readonly StringName SelfCast = "self_cast";

    /// <summary>
    /// One part for the first-person camera at <paramref name="camera"/>: shown as it is when clear of it; within reach of
    /// it, a shadow only (one that casts none stays out); for none, out of that camera on the driven layer as before.
    /// </summary>
    private static void ShowPart(MeshInstance3D mesh, Vector3? camera)
    {
        var cast = mesh.HasMeta(SelfCast) ? (GeometryInstance3D.ShadowCastingSetting)(int)mesh.GetMeta(SelfCast) : mesh.CastShadow;
        var shadowOnly = camera is { } at && mesh.Visible && !Clear(mesh, at) && cast != GeometryInstance3D.ShadowCastingSetting.Off;
        mesh.Layers = camera is { } seen && mesh.Visible && (shadowOnly || Clear(mesh, seen)) ? 1u : DrivenLayer;
        if (shadowOnly)
        {
            if (!mesh.HasMeta(SelfCast))
                mesh.SetMeta(SelfCast, (int)cast);
            mesh.CastShadow = GeometryInstance3D.ShadowCastingSetting.ShadowsOnly;
        }
        else if (mesh.HasMeta(SelfCast))
        {
            mesh.CastShadow = cast;
            mesh.RemoveMeta(SelfCast);
        }
    }

    /// <summary>Every part drawn as a shadow only for the first-person camera is drawn again as it was.</summary>
    private static void RestoreSelf(Node node)
    {
        foreach (var child in node.GetChildren())
        {
            if (child is MeshInstance3D mesh && mesh.HasMeta(SelfCast))
            {
                mesh.CastShadow = (GeometryInstance3D.ShadowCastingSetting)(int)mesh.GetMeta(SelfCast);
                mesh.RemoveMeta(SelfCast);
            }
            RestoreSelf(child);
        }
    }

    /// <summary>Whether a part stands clear of the camera: its box, grown by the clearance, does not hold it, nor stands in its way ahead.</summary>
    private static bool Clear(MeshInstance3D mesh, Vector3 camera)
    {
        var box = mesh.GetAabb();
        if (box.Size == Vector3.Zero)
            return false;
        var scale = mesh.GlobalBasis.Scale;
        var grow = SelfClearance / Mathf.Max(0.001f, Mathf.Min(scale.X, Mathf.Min(scale.Y, scale.Z)));
        var inside = mesh.GlobalTransform.AffineInverse();
        return !box.Grow(grow).HasPoint(inside * camera) && !box.IntersectsSegment(inside * camera, inside * (camera + _ahead));
    }
}
