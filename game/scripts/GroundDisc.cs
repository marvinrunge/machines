using Godot;

namespace Machines.Game;

/// <summary>
/// A flat mesh a metre round laid over the ground as that rises and falls, wherever and as large as it is wanted (a geo locator's
/// scanning rings): its triangles are cut fine enough to follow, and each corner stands as high over the ground as every other.
/// </summary>
public sealed class GroundDisc
{
    /// <summary>The longest edge left, as a share of the mesh's own metre.</summary>
    private const float Finest = 0.09f;

    private readonly HeightField _ground;
    private readonly List<(Vector3[] Flat, Vector3[] Laid, Godot.Collections.Array Arrays, Material? Material)> _surfaces = [];

    public ArrayMesh Mesh { get; } = new();

    public GroundDisc(Mesh flat, HeightField ground)
    {
        _ground = ground;
        for (var surface = 0; surface < flat.GetSurfaceCount(); surface++)
        {
            var arrays = flat.SurfaceGetArrays(surface);
            var points = arrays[(int)Godot.Mesh.ArrayType.Vertex].AsVector3Array().ToList();
            var uvs = arrays[(int)Godot.Mesh.ArrayType.TexUV] is { VariantType: not Variant.Type.Nil } u ? u.AsVector2Array().ToList() : null;
            var colours = arrays[(int)Godot.Mesh.ArrayType.Color] is { VariantType: not Variant.Type.Nil } c ? c.AsColorArray().ToList() : null;
            var corners = arrays[(int)Godot.Mesh.ArrayType.Index] is { VariantType: not Variant.Type.Nil } i ? i.AsInt32Array().ToList() : Enumerable.Range(0, points.Count).ToList();
            Cut(points, uvs, colours, corners);
            var fine = new Godot.Collections.Array();
            fine.Resize((int)Godot.Mesh.ArrayType.Max);
            if (uvs is not null)
                fine[(int)Godot.Mesh.ArrayType.TexUV] = uvs.ToArray();
            if (colours is not null)
                fine[(int)Godot.Mesh.ArrayType.Color] = colours.ToArray();
            fine[(int)Godot.Mesh.ArrayType.Normal] = Enumerable.Repeat(Vector3.Up, points.Count).ToArray();
            fine[(int)Godot.Mesh.ArrayType.Index] = corners.ToArray();
            _surfaces.Add((points.ToArray(), new Vector3[points.Count], fine, flat.SurfaceGetMaterial(surface)));
        }
    }

    // Every triangle with an edge too long becomes four, through the middles of its edges, until none is left.
    private static void Cut(List<Vector3> points, List<Vector2>? uvs, List<Color>? colours, List<int> corners)
    {
        for (var pass = 0; pass < 6; pass++)
        {
            var middles = new Dictionary<(int, int), int>();
            int Middle(int a, int b)
            {
                var key = (Math.Min(a, b), Math.Max(a, b));
                if (middles.TryGetValue(key, out var known))
                    return known;
                points.Add((points[a] + points[b]) / 2);
                uvs?.Add((uvs[a] + uvs[b]) / 2);
                colours?.Add(colours[a].Lerp(colours[b], 0.5f));
                return middles[key] = points.Count - 1;
            }
            var tooLong = false;
            for (var t = 0; t + 2 < corners.Count && !tooLong; t += 3)
                tooLong = points[corners[t]].DistanceTo(points[corners[t + 1]]) > Finest || points[corners[t + 1]].DistanceTo(points[corners[t + 2]]) > Finest
                    || points[corners[t + 2]].DistanceTo(points[corners[t]]) > Finest;
            if (!tooLong)
                return;
            var next = new List<int>(corners.Count * 4);
            for (var t = 0; t + 2 < corners.Count; t += 3)
            {
                var (a, b, c) = (corners[t], corners[t + 1], corners[t + 2]);
                var (ab, bc, ca) = (Middle(a, b), Middle(b, c), Middle(c, a));
                next.AddRange([a, ab, ca, ab, b, bc, ca, bc, c, ab, bc, ca]);
            }
            corners.Clear();
            corners.AddRange(next);
        }
    }

    /// <summary>Lays it round <paramref name="at"/>, where its node stands unturned: that many times its size, turned about the upright, so high over the ground.</summary>
    public void Lay(Vector3 at, float size, float turn, float high)
    {
        Mesh.ClearSurfaces();
        var (cos, sin) = (Mathf.Cos(turn), Mathf.Sin(turn));
        foreach (var (flat, laid, arrays, material) in _surfaces)
        {
            for (var i = 0; i < flat.Length; i++)
            {
                var (x, z) = ((flat[i].X * cos + flat[i].Z * sin) * size, (flat[i].Z * cos - flat[i].X * sin) * size);
                laid[i] = new Vector3(x, _ground.At(at.X + x, at.Z + z) - at.Y + high, z);
            }
            arrays[(int)Godot.Mesh.ArrayType.Vertex] = laid;
            Mesh.AddSurfaceFromArrays(Godot.Mesh.PrimitiveType.Triangles, arrays);
            Mesh.SurfaceSetMaterial(Mesh.GetSurfaceCount() - 1, material);
        }
    }
}
