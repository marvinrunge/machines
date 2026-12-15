using Godot;

namespace Machines.Game;

/// <summary>
/// A small crater round a prop lying out in the sand (user 2026-12-15: "den Boden etwas absenken und rundherum mit etwas
/// Abstand etwas erhöhen, dann hat man kleine Krater"): a low wall of the ground itself, its crest a metre or two off the
/// prop's sides, steep towards it and running out in a long curve away from it, so the ground between the wall and the
/// prop lies in a hollow. The ground's heights are the sim's, so it is a patch over the ground, as the pod's crater wall
/// is (Game.StoryAct1.Crater), drawn with the ground's own material (TerrainMaterials.GroundMaterial), which looks the
/// ground up by world position: where the patch dips under the ground at its feet no seam shows. Units do not climb it.
/// </summary>
public static class SandRim
{
    private const float Step = 0.5f;

    // Under the ground by this much where there is no wall, metres, so the ground covers the patch's feet.
    private const float Under = 0.12f;

    /// <summary>
    /// The wall round <paramref name="prop"/>, a child of a node at the world's origin, whose ground lies at
    /// <paramref name="ground"/> under its middle; null without a painted ground.
    /// </summary>
    public static MeshInstance3D? Around(MeshInstance3D prop, float ground)
    {
        if (HeightField.Current is not { } field || TerrainMaterials.GroundMaterial is not { } material || prop.Mesh is null)
            return null;

        // The prop's footprint: a box along its own length, round all its corners as it lies (tipped too).
        var t = prop.Transform;
        var along = new Vector3(t.Basis.Column0.X, 0, t.Basis.Column0.Z);
        along = along.LengthSquared() < 1e-6f ? Vector3.Right : along.Normalized();
        var side = new Vector3(-along.Z, 0, along.X);
        var box = prop.Mesh.GetAabb();
        float minU = float.MaxValue, maxU = float.MinValue, minV = float.MaxValue, maxV = float.MinValue, top = float.MinValue;
        for (var i = 0; i < 8; i++)
        {
            var corner = t * box.GetEndpoint(i);
            minU = Mathf.Min(minU, corner.Dot(along));
            maxU = Mathf.Max(maxU, corner.Dot(along));
            minV = Mathf.Min(minV, corner.Dot(side));
            maxV = Mathf.Max(maxV, corner.Dot(side));
            top = Mathf.Max(top, corner.Y);
        }
        var halfU = (maxU - minU) / 2;
        var halfV = (maxV - minV) / 2;
        var middle = along * (minU + halfU) + side * (minV + halfV);
        var largest = Mathf.Max(halfU, halfV);

        // Higher round larger pieces, never over half of what stands out of the sand (flat wreckage would be buried).
        var height = Mathf.Min(Mathf.Clamp(0.25f + 0.05f * largest, 0.35f, 0.8f), 0.45f * (top - ground));
        if (height < 0.15f)
            return null;
        var crest = 0.9f + 0.1f * largest;
        var runOut = 2.5f + 0.2f * largest;
        var reach = crest + runOut;

        var columns = Mathf.CeilToInt(2 * (halfU + reach) / Step);
        var rows = Mathf.CeilToInt(2 * (halfV + reach) / Step);
        var tool = new SurfaceTool();
        tool.Begin(Mesh.PrimitiveType.Triangles);
        for (var r = 0; r <= rows; r++)
        {
            for (var c = 0; c <= columns; c++)
            {
                var u = -halfU - reach + c * Step;
                var v = -halfV - reach + r * Step;
                var p = middle + along * u + side * v;
                // How far outside the footprint, metres.
                var off = new Vector2(Mathf.Max(Mathf.Abs(u) - halfU, 0), Mathf.Max(Mathf.Abs(v) - halfV, 0)).Length();
                // Uneven along its way round: higher and lower, the same on every run.
                var uneven = 0.65f + 0.35f * Mathf.Sin(0.9f * p.X + 0.3f) * Mathf.Sin(0.7f * p.Z + 1.1f) + 0.12f * Mathf.Sin(2.3f * p.X - 1.7f * p.Z);
                var rise = Mathf.SmoothStep(0.25f, crest, off);
                var fall = 1 - Mathf.SmoothStep(crest, reach, off);
                var wall = height * uneven * rise * fall * fall;
                var y = field.At(p.X, p.Z) + (off < 0.25f ? -0.3f : wall - Under);
                tool.SetUV(new Vector2(p.X / field.Width, p.Z / field.Depth));
                tool.AddVertex(new Vector3(p.X, y, p.Z));
            }
        }
        for (var r = 0; r < rows; r++)
        {
            for (var c = 0; c < columns; c++)
            {
                var a = r * (columns + 1) + c;
                var b = a + 1;
                var d = a + columns + 1;
                var e = d + 1;
                tool.AddIndex(a); tool.AddIndex(d); tool.AddIndex(b);
                tool.AddIndex(b); tool.AddIndex(d); tool.AddIndex(e);
            }
        }
        tool.GenerateNormals();
        var mesh = tool.Commit();
        mesh.SurfaceSetMaterial(0, material);
        return new MeshInstance3D { Name = prop.Name + "_Rim", Mesh = mesh };
    }
}
