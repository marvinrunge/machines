using System.Text.Json.Nodes;

namespace Machines.Game;

/// <summary>
/// Moves one part of a built model for good (user 2026-12-18: place eye boxes and weapons by hand in the showroom,
/// <see cref="Showroom"/>'s editor). The part's own transform and animation stay as they are; what hangs on it moves
/// instead: its meshes, sprites and spinners, the transforms of its child parts in rest and in every motion, and the
/// eye point when it is the faceplate. The machine's flat part list is made anew from the rig afterwards (as
/// tools/tripo-hd/flat_parts.py does). Godot-free, so it can be checked in the tests.
/// </summary>
/// <remarks>
/// A transform is 12 numbers in the export's layout and axes (z up): the x, y and z columns, then the place. The
/// adjustment applies within the part, after its own transform: the part stands at parent * own * adjustment.
/// </remarks>
public static class RigAdjust
{
    /// <summary>Moves node <paramref name="node"/>'s contents by <paramref name="adjust"/> in the model's JSON.</summary>
    public static void Bake(JsonNode model, int node, double[] adjust)
    {
        var rig = model["rig"]!;
        var nodes = rig["nodes"]!.AsArray();
        var part = nodes[node]!;
        var scale = Length(adjust, 0);

        foreach (var mesh in Items(part["parts"]))
        {
            Map(mesh["positions"], p => Point(adjust, p));
            Map(mesh["normals"], n => Normalised(Direction(adjust, n)));
        }
        foreach (var sprite in Items(part["sprites"]))
        {
            Replace(sprite, "centre", Point(adjust, Numbers(sprite["centre"])));
            Scale(sprite, "width", scale);
            Scale(sprite, "height", scale);
        }
        foreach (var spinner in Items(part["spinners"]))
        {
            Replace(spinner, "base", Point(adjust, Numbers(spinner["base"])));
            Replace(spinner, "axis", Normalised(Direction(adjust, Numbers(spinner["axis"]))));
            if (spinner["corners"] is JsonArray corners)
                Replace(spinner, "corners", corners.Select(c => c!.GetValue<double>() * scale).ToArray());
        }

        // The child parts hang on the moved contents: their transforms, at rest and in every motion, come after it.
        var children = new HashSet<int>();
        for (var i = 0; i < nodes.Count; i++)
            if (i != node && nodes[i]!["parent"]!.GetValue<int>() == node)
            {
                children.Add(i);
                Replace(nodes[i]!, "transform", Compose(adjust, Numbers(nodes[i]!["transform"])));
            }
        foreach (var track in Tracks(rig))
            if (children.Contains(track["node"]!.GetValue<int>()) && track["samples"] is JsonArray samples)
                for (var s = 0; s < samples.Count; s++)
                    samples[s] = Array(Compose(adjust, Numbers(samples[s])));

        if (rig["faceplate"]?.GetValue<int>() == node && rig["eye"] is JsonArray)
            Replace(rig, "eye", Point(adjust, Numbers(rig["eye"])));
    }

    /// <summary>The machine's flat part list (<c>parts</c>), made anew from its rig's nodes as they stand at rest.</summary>
    public static void Flatten(JsonNode model)
    {
        var nodes = model["rig"]!["nodes"]!.AsArray();
        var worlds = new double[]?[nodes.Count];
        double[] World(int i)
        {
            if (worlds[i] is { } known)
                return known;
            var own = Numbers(nodes[i]!["transform"]);
            var parent = nodes[i]!["parent"]!.GetValue<int>();
            return worlds[i] = parent < 0 || parent >= nodes.Count || parent == i ? own : Compose(World(parent), own);
        }
        var flat = new JsonArray();
        for (var i = 0; i < nodes.Count; i++)
        {
            var world = World(i);
            foreach (var mesh in Items(nodes[i]!["parts"]))
            {
                var copy = mesh.DeepClone();
                Map(copy["positions"], p => Point(world, p));
                Map(copy["normals"], n => Normalised(Direction(world, n)));
                flat.Add(copy);
            }
        }
        model["parts"] = flat;
    }

    /// <summary>a after b: b's transform, then a's.</summary>
    public static double[] Compose(double[] a, double[] b)
    {
        var r = new double[12];
        for (var column = 0; column < 3; column++)
        {
            var d = Direction(a, [b[column * 3], b[column * 3 + 1], b[column * 3 + 2]]);
            r[column * 3] = d[0];
            r[column * 3 + 1] = d[1];
            r[column * 3 + 2] = d[2];
        }
        var p = Point(a, [b[9], b[10], b[11]]);
        r[9] = p[0];
        r[10] = p[1];
        r[11] = p[2];
        return r;
    }

    public static double[] Point(double[] t, double[] p)
    {
        var d = Direction(t, p);
        return [d[0] + t[9], d[1] + t[10], d[2] + t[11]];
    }

    public static double[] Direction(double[] t, double[] v) =>
    [
        t[0] * v[0] + t[3] * v[1] + t[6] * v[2],
        t[1] * v[0] + t[4] * v[1] + t[7] * v[2],
        t[2] * v[0] + t[5] * v[1] + t[8] * v[2],
    ];

    private static double Length(double[] t, int column) =>
        Math.Sqrt(t[column] * t[column] + t[column + 1] * t[column + 1] + t[column + 2] * t[column + 2]);

    private static double[] Normalised(double[] v)
    {
        var length = Math.Sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2]);
        return length > 1e-12 ? [v[0] / length, v[1] / length, v[2] / length] : v;
    }

    private static IEnumerable<JsonNode> Items(JsonNode? list) => list is JsonArray array ? array.OfType<JsonNode>() : [];

    private static IEnumerable<JsonNode> Tracks(JsonNode rig)
    {
        if (rig["animations"] is JsonObject animations)
            foreach (var (_, animation) in animations)
                foreach (var track in Items(animation?["tracks"]))
                    yield return track;
        foreach (var name in new[] { "idle", "working" })
            foreach (var track in Items(rig[name]))
                yield return track;
    }

    private static double[] Numbers(JsonNode? list) => list!.AsArray().Select(x => x!.GetValue<double>()).ToArray();

    private static JsonArray Array(double[] values) => new(values.Select(v => (JsonNode?)JsonValue.Create(Math.Round(v, 6))).ToArray());

    private static void Replace(JsonNode owner, string name, double[] values) => owner[name] = Array(values);

    private static void Scale(JsonNode owner, string name, double by)
    {
        if (owner[name] is JsonValue value)
            owner[name] = Math.Round(value.GetValue<double>() * by, 6);
    }

    /// <summary>Each triple of a flat number list, changed by <paramref name="change"/>.</summary>
    private static void Map(JsonNode? list, Func<double[], double[]> change)
    {
        if (list is not JsonArray array)
            return;
        var numbers = array.Select(x => x!.GetValue<double>()).ToArray();
        var result = new JsonNode?[numbers.Length];
        for (var i = 0; i + 2 < numbers.Length; i += 3)
        {
            var v = change([numbers[i], numbers[i + 1], numbers[i + 2]]);
            for (var k = 0; k < 3; k++)
                result[i + k] = JsonValue.Create(Math.Round(v[k], 6));
        }
        array.Clear();
        foreach (var x in result)
            array.Add(x);
    }
}
