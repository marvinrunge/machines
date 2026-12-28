using System.Text.Json;
using Godot;

namespace Machines.Game;

/// <summary>
/// The races' emblems on the HD machines and buildings, sprayed into their paint (user 2026-12-20: "die symbole sozusagen
/// drauf sprühen"; 2026-12-23: "die könnten wir doch jetzt sozusagen aufdrucken"). They are where the original has its emblem
/// plates: <c>classic/built/emblems.json</c> says so for each model (renders/hd-parts/rad/zeichen/stellen.py writes it), and
/// <c>emblems.png</c> holds the signs, a row for each and a column for each race (bogen.py). A part's mesh carries its places
/// along, also onto a hero put together from it, and <see cref="LackShader"/> lays the signs on the surface under them.
/// </summary>
public static class Emblems
{
    /// <summary>The most signs one part can have: what the shader has room for.</summary>
    public const int Most = 3;

    private static readonly string[] Signs = ["wappen", "grunt", "ballista", "dozer", "transport", "wirbel"];

    private static readonly StringName Meta = "emblems", SignsOf = "emblem_signs";

    private static readonly StringName[][] Planes = [.. Enumerable.Range(1, Most).Select(i => new StringName[] { $"emblem{i}_across", $"emblem{i}_up", $"emblem{i}_out" })];

    /// <summary>A sign on a part, in the part's own space: across and up are 1 at the sign's edge, out in half sizes of the sign.</summary>
    private readonly record struct Place(string Node, int Sign, Vector4 Across, Vector4 Up, Vector4 Out);

    public static string SheetPath => Path.Combine(Paths.Classic, "built", "emblems.png");

    private static readonly Lazy<Dictionary<string, List<Place>>> Places = new(Read);

    private static Dictionary<string, List<Place>> Read()
    {
        var places = new Dictionary<string, List<Place>>(StringComparer.Ordinal);
        var file = Path.Combine(Paths.Classic, "built", "emblems.json");
        if (!File.Exists(file) || !File.Exists(SheetPath))
            return places;
        using var document = JsonDocument.Parse(File.ReadAllBytes(file));
        foreach (var model in document.RootElement.EnumerateObject())
            places[model.Name] = model.Value.EnumerateArray().Select(One).ToList();
        return places;

        static Place One(JsonElement place)
        {
            var (middle, across, up) = (V("middle"), V("across"), V("up"));
            return new Place(place.GetProperty("node").GetString()!, Array.IndexOf(Signs, place.GetProperty("sign").GetString()),
                Plane(across / across.LengthSquared()), Plane(up / up.LengthSquared()), Plane(V("out").Normalized() / Mathf.Max(across.Length(), up.Length())));

            // As the meshes: the original's z-up to y-up.
            Vector3 V(string name)
            {
                var v = place.GetProperty(name).EnumerateArray().Select(e => e.GetSingle()).ToArray();
                return new Vector3(v[0], v[2], v[1]);
            }

            Vector4 Plane(Vector3 n) => new(n.X, n.Y, n.Z, -n.Dot(middle));
        }
    }

    /// <summary>Whether a model carries an emblem anywhere.</summary>
    public static bool On(string id) => Places.Value.ContainsKey(id);

    /// <summary>Writes a model's places into its parts' meshes.</summary>
    public static void Mark(string id, Rig rig)
    {
        if (!Places.Value.TryGetValue(id, out var places))
            return;
        foreach (var part in places.Where(p => p.Sign >= 0).GroupBy(p => p.Node))
        {
            if (Array.Find(rig.Nodes, n => n.Name == part.Key)?.Mesh is not { } mesh)
                continue;
            var values = new Godot.Collections.Array();
            foreach (var place in part.Take(Most))
            {
                values.Add(place.Sign);
                values.Add(place.Across);
                values.Add(place.Up);
                values.Add(place.Out);
            }
            mesh.SetMeta(Meta, values);
        }
    }

    /// <summary>A mesh made from another's surfaces, in the same place, keeps its signs.</summary>
    public static T Kept<T>(T made, Mesh from) where T : Mesh
    {
        if (from.HasMeta(Meta))
            made.SetMeta(Meta, from.GetMeta(Meta));
        return made;
    }

    /// <summary>Gives a part on show the signs its mesh carries.</summary>
    public static void Spray(MeshInstance3D part)
    {
        if (part.Mesh is not { } mesh || !mesh.HasMeta(Meta))
            return;
        var values = mesh.GetMeta(Meta).AsGodotArray();
        // No sign is 0, the first is 1.
        var signs = Vector4.Zero;
        for (var i = 0; i < values.Count / 4; i++)
        {
            signs[i] = values[i * 4].AsInt32() + 1;
            for (var k = 0; k < 3; k++)
                part.SetInstanceShaderParameter(Planes[i][k], values[i * 4 + 1 + k]);
        }
        part.SetInstanceShaderParameter(SignsOf, signs);
    }
}
