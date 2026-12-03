using Godot;

namespace Machines.Game;

// A building's interior opened on its entrance. The original drew the interior domain only while the camera was in it and
// closed its doorway: black planes (chim1, the domain's portal) before and behind the doors, and the gate painted on the
// wall behind them (kfgrl1 on the Pod). The story's pod is driven in and out of through its open door, so there the
// doorway's planes are cut away under the doorway's ceiling and the world shows through the doors.
public partial class RigView
{
    /// <summary>The interior is opened on the entrance (see <see cref="OpenInteriorEntrance"/>).</summary>
    public bool OpenEntrance { get; private set; }

    /// <summary>
    /// Opens the interior on the building's entrance: the planes standing across its doorway (facing along the way through,
    /// from just before its doors to a little past them, as wide as its doors) are cut away below the doorway's ceiling,
    /// and the doors are drawn from inside too (<see cref="ShowInterior"/>), so the world shows through them while they stand
    /// open. Once the doors are added (<see cref="AddDoors(IEnumerable{Machines.Import.Parm.ParmLine})"/>), before they move.
    /// </summary>
    public void OpenInteriorEntrance()
    {
        if (OpenEntrance || !HasInterior || _doors.Count == 0
            || _nodes[_interior].GetNodeOrNull<MeshInstance3D>("Mesh") is not { Mesh: ArrayMesh mesh } inside)
            return;
        OpenEntrance = true;
        // The doorway in the view's own frame: the middle of its doors, the way out through it, and across it.
        var leaves = _doors.Select(d => _nodes[d.Node].GetNodeOrNull<MeshInstance3D>("Mesh") is { } leaf ? InView(leaf) * leaf.GetAabb() : (Aabb?)null)
            .OfType<Aabb>().ToList();
        if (leaves.Count == 0)
            return;
        var door = leaves.Aggregate(Vector3.Zero, (sum, box) => sum + box.GetCenter()) / leaves.Count;
        var outward = new Vector3(door.X, 0, door.Z).Normalized();
        var across = Vector3.Up.Cross(outward);
        var corners = leaves.SelectMany(box => Enumerable.Range(0, 8).Select(box.GetEndpoint)).ToList();
        var (left, right) = (corners.Min(c => (c - door).Dot(across)) - 0.5f, corners.Max(c => (c - door).Dot(across)) + 0.5f);
        var doorTop = corners.Max(c => c.Y);
        var toView = InView(inside);
        bool InDoorway(Vector3 at) => (at - door).Dot(outward) is > -1.2f and < 2.5f && (at - door).Dot(across) is var side && side > left && side < right;

        // The doorway's ceiling: the lowest level face over the middle of its doors, or else the doors' top.
        var ceiling = doorTop;
        var found = false;
        for (var s = 0; s < mesh.GetSurfaceCount(); s++)
            foreach (var (a, b, c) in Triangles(mesh, s, toView))
            {
                var middle = (a + b + c) / 3;
                if (Mathf.Abs(Normal(a, b, c).Y) > 0.9f && middle.Y > door.Y && InDoorway(middle) && (!found || middle.Y < ceiling))
                    (ceiling, found) = (middle.Y, true);
            }

        // Each surface again, its planes across the doorway kept only above the ceiling (in the same order, so the
        // materials put over the surfaces by index stay theirs).
        var opened = new ArrayMesh();
        for (var s = 0; s < mesh.GetSurfaceCount(); s++)
        {
            var arrays = mesh.SurfaceGetArrays(s);
            var vertices = arrays[(int)Mesh.ArrayType.Vertex].AsVector3Array();
            var indices = arrays[(int)Mesh.ArrayType.Index].AsInt32Array();
            var built = new SurfaceBuilder(arrays);
            for (var t = 0; t + 2 < indices.Length; t += 3)
            {
                int[] corner = [indices[t], indices[t + 1], indices[t + 2]];
                var (a, b, c) = (toView * vertices[corner[0]], toView * vertices[corner[1]], toView * vertices[corner[2]]);
                if (Mathf.Abs(Normal(a, b, c).Dot(outward)) < 0.85f || !InDoorway((a + b + c) / 3))
                {
                    built.Keep(corner);
                    continue;
                }
                // Sutherland-Hodgman against the ceiling's level: what lies above it stays.
                var kept = new List<int>();
                for (var i = 0; i < 3; i++)
                {
                    var (from, to) = (corner[i], corner[(i + 1) % 3]);
                    var (fromY, toY) = ((toView * vertices[from]).Y - ceiling, (toView * vertices[to]).Y - ceiling);
                    if (fromY >= 0)
                        kept.Add(from);
                    if (fromY >= 0 != toY >= 0)
                        kept.Add(built.Between(from, to, fromY / (fromY - toY)));
                }
                for (var i = 1; i + 1 < kept.Count; i++)
                    built.Keep([kept[0], kept[i], kept[i + 1]]);
            }
            opened.AddSurfaceFromArrays(Mesh.PrimitiveType.Triangles, built.Arrays());
            opened.SurfaceSetMaterial(s, mesh.SurfaceGetMaterial(s));
        }
        inside.Mesh = opened;
        GD.Print($"rig: interior opened on its entrance, its doorway {ceiling - corners.Min(c => c.Y):0.0} m high");
    }

    /// <summary>A node's frame in the view's own.</summary>
    private Transform3D InView(Node3D node)
    {
        var frame = Transform3D.Identity;
        for (Node? at = node; at is Node3D part && at != this; at = at.GetParent())
            frame = part.Transform * frame;
        return frame;
    }

    private static Vector3 Normal(Vector3 a, Vector3 b, Vector3 c) => (b - a).Cross(c - a).Normalized();

    private static IEnumerable<(Vector3, Vector3, Vector3)> Triangles(ArrayMesh mesh, int surface, Transform3D frame)
    {
        var arrays = mesh.SurfaceGetArrays(surface);
        var vertices = arrays[(int)Mesh.ArrayType.Vertex].AsVector3Array();
        var indices = arrays[(int)Mesh.ArrayType.Index].AsInt32Array();
        for (var t = 0; t + 2 < indices.Length; t += 3)
            yield return (frame * vertices[indices[t]], frame * vertices[indices[t + 1]], frame * vertices[indices[t + 2]]);
    }

    /// <summary>A surface built again from one's arrays: the triangles kept, and vertices made between two of its own.</summary>
    private sealed class SurfaceBuilder(Godot.Collections.Array source)
    {
        private readonly List<Vector3> _vertices = [.. source[(int)Mesh.ArrayType.Vertex].AsVector3Array()];
        private readonly List<Vector3>? _normals = Has(source, Mesh.ArrayType.Normal) ? [.. source[(int)Mesh.ArrayType.Normal].AsVector3Array()] : null;
        private readonly List<float>? _tangents = Has(source, Mesh.ArrayType.Tangent) ? [.. source[(int)Mesh.ArrayType.Tangent].AsFloat32Array()] : null;
        private readonly List<Vector2>? _uvs = Has(source, Mesh.ArrayType.TexUV) ? [.. source[(int)Mesh.ArrayType.TexUV].AsVector2Array()] : null;
        private readonly List<Vector2>? _uvs2 = Has(source, Mesh.ArrayType.TexUV2) ? [.. source[(int)Mesh.ArrayType.TexUV2].AsVector2Array()] : null;
        private readonly List<Color>? _colours = Has(source, Mesh.ArrayType.Color) ? [.. source[(int)Mesh.ArrayType.Color].AsColorArray()] : null;
        private readonly List<int> _indices = [];

        private static bool Has(Godot.Collections.Array arrays, Mesh.ArrayType type) => arrays[(int)type].VariantType != Variant.Type.Nil;

        public void Keep(int[] triangle) => _indices.AddRange(triangle);

        /// <summary>A new vertex <paramref name="share"/> of the way from one vertex to another; its index.</summary>
        public int Between(int from, int to, float share)
        {
            _vertices.Add(_vertices[from].Lerp(_vertices[to], share));
            _normals?.Add(_normals[from].Lerp(_normals[to], share).Normalized());
            if (_tangents is not null)
            {
                var tangent = new Vector3(_tangents[from * 4], _tangents[from * 4 + 1], _tangents[from * 4 + 2])
                    .Lerp(new Vector3(_tangents[to * 4], _tangents[to * 4 + 1], _tangents[to * 4 + 2]), share).Normalized();
                _tangents.AddRange([tangent.X, tangent.Y, tangent.Z, _tangents[from * 4 + 3]]);
            }
            _uvs?.Add(_uvs[from].Lerp(_uvs[to], share));
            _uvs2?.Add(_uvs2[from].Lerp(_uvs2[to], share));
            _colours?.Add(_colours[from].Lerp(_colours[to], share));
            return _vertices.Count - 1;
        }

        public Godot.Collections.Array Arrays()
        {
            var arrays = new Godot.Collections.Array();
            arrays.Resize((int)Mesh.ArrayType.Max);
            arrays[(int)Mesh.ArrayType.Vertex] = _vertices.ToArray();
            if (_normals is not null)
                arrays[(int)Mesh.ArrayType.Normal] = _normals.ToArray();
            if (_tangents is not null)
                arrays[(int)Mesh.ArrayType.Tangent] = _tangents.ToArray();
            if (_uvs is not null)
                arrays[(int)Mesh.ArrayType.TexUV] = _uvs.ToArray();
            if (_uvs2 is not null)
                arrays[(int)Mesh.ArrayType.TexUV2] = _uvs2.ToArray();
            if (_colours is not null)
                arrays[(int)Mesh.ArrayType.Color] = _colours.ToArray();
            // A surface left without triangles keeps one that covers nothing, so the surfaces after it keep their places.
            arrays[(int)Mesh.ArrayType.Index] = _indices.Count > 0 ? _indices.ToArray() : [0, 0, 0];
            return arrays;
        }
    }
}
