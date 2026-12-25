using Godot;
using Machines.Import.Model;

namespace Machines.Game;

/// <summary>
/// The story's props (game/assets/story/props): the deck's kit (floors, walls, ceilings, doors, grates) and its set pieces
/// (clamps, consoles, crates, the computer core, the pods' cradles ...), made with Meshy and fitted in Blender
/// (tools/blender/prop_pack.py) to metres, y up, their front facing +z, the origin at the bottom centre. Godot imports them
/// (textures compressed, mipmapped, packed into a build); here their materials are made the remake's: a metallic share kept
/// low as the machines' (in the dark decks fully metallic paint shows nothing but highlights) and only the front faces drawn.
/// Each is loaded once and shared. A scenario's artefacts of a deck take the prop of their name (<see cref="Artefact"/>).
/// The story is the remake's own.
/// </summary>
public static class Props
{
    public const string Folder = "res://assets/story/props";

    /// <summary>The metallic share of the props' paint, as the overhauled machines have it (ClassicAssets.ModelMetal).</summary>
    private const float Metal = 0.35f;

    /// <summary>A prop as loaded: its mesh, where the mesh stands in the prop's frame, and its bounds there.</summary>
    public sealed record Model(Mesh Mesh, Transform3D Offset, Aabb Bounds)
    {
        /// <summary>Its size, metres: across its front, up, and out of its front.</summary>
        public Vector3 Size => Bounds.Size;
    }

    private static readonly Dictionary<string, Model?> Loaded = [];
    private static readonly object Lock = new();

    /// <summary>Whether there is a prop of that name.</summary>
    public static bool Exists(string name) => ResourceLoader.Exists($"{Folder}/{name}.glb");

    /// <summary>The names of every prop (for the warm-up); a build lists the imported files only by their .import.</summary>
    public static IEnumerable<string> Names() =>
        DirAccess.GetFilesAt(Folder)
            .Select(f => f.EndsWith(".import", StringComparison.Ordinal) ? f[..^".import".Length] : f)
            .Where(f => f.EndsWith(".glb", StringComparison.Ordinal))
            .Select(f => f[..^".glb".Length])
            .Distinct()
            .Order(StringComparer.Ordinal);

    /// <summary>
    /// Whether the prop belongs to a deck kit other than the one in use (DeckLook.Kit): a kit is a prefix with a floor of its
    /// own (ctrl_floor), the ship's kit_ excepted. The warm-up leaves those out: a ship deck never shows control's twenty
    /// pieces, and each brings 2048 px textures of its own to the card.
    /// </summary>
    public static bool OfOtherKit(string name)
    {
        var cut = name.IndexOf('_');
        if (cut <= 0)
            return false;
        var prefix = name[..cut];
        return prefix != "kit" && prefix != DeckLook.Current.Kit && Exists(prefix + "_floor");
    }

    /// <summary>The prop of that name, loaded once; null when there is none.</summary>
    public static Model? Get(string name)
    {
        // A deck built from another kit (DeckLook.Kit) takes its pieces in place of the ship's (kit_wall: ctrl_wall), and its own
        // version of any other prop it has one of (crate_large: ctrl_crate_large); its ceiling only if the deck is shut above (DeckLook.Roof).
        if (DeckLook.Current.Kit is { Length: > 0 } kit)
        {
            var own = kit + (name.StartsWith("kit_", StringComparison.Ordinal) ? name["kit".Length..] : "_" + name);
            if (name == "kit_ceiling" && !(DeckLook.Current.Roof && Exists(own)))
                return null;
            if (Exists(own))
                name = own;
        }
        lock (Lock)
        {
            if (Loaded.TryGetValue(name, out var known))
                return known;
            var model = Load(name);
            Loaded[name] = model;
            return model;
        }
    }

    /// <summary>
    /// The door frame bent to a slot (<see cref="DeckFrame.Fit"/>), made once for each fit and kept under its own name with the
    /// props, so frames alike share one mesh; null when there is no kit_door_frame.
    /// </summary>
    public static (string Name, Model Model)? Frame(DeckFrame frame)
    {
        // Under the kit's name too: a ship deck's frame and a ctrl deck's, alike in their fit, are not the same mesh.
        var name = string.Create(System.Globalization.CultureInfo.InvariantCulture,
            $"{DeckLook.Current.Kit}kit_door_frame@{frame.Half:F2},{frame.Open:F2},{frame.Depth:F2},{frame.PostMinus:F3},{frame.PostPlus:F3},{frame.Lintel:F3}");
        lock (Lock)
        {
            if (Loaded.TryGetValue(name, out var known))
                return known is null ? null : (name, known);
        }
        if (Get("kit_door_frame") is not { Mesh: ArrayMesh kit } model)
            return null;
        var bent = new ArrayMesh { ResourceName = name };
        var back = model.Offset.AffineInverse();
        for (var surface = 0; surface < kit.GetSurfaceCount(); surface++)
        {
            var arrays = kit.SurfaceGetArrays(surface);
            if (arrays[(int)Mesh.ArrayType.Vertex].As<Vector3[]>() is { Length: > 0 } vertices)
            {
                var normals = arrays[(int)Mesh.ArrayType.Normal].As<Vector3[]>();
                var tangents = arrays[(int)Mesh.ArrayType.Tangent].As<float[]>();
                var placed = new Vector3[vertices.Length];
                for (var v = 0; v < vertices.Length; v++)
                {
                    var at = model.Offset * vertices[v];
                    var (fitted, stretch) = frame.Fit(new System.Numerics.Vector3(at.X, at.Y, at.Z));
                    placed[v] = at;
                    vertices[v] = back * new Vector3(fitted.X, fitted.Y, fitted.Z);
                    // A stretch turns a normal the other way (by the inverse), a tangent along with it; a post squeezed flat keeps a direction.
                    var s = new Vector3(Mathf.Max(stretch.X, 1e-3f), Mathf.Max(stretch.Y, 1e-3f), Mathf.Max(stretch.Z, 1e-3f));
                    if (normals is { } n && n.Length == vertices.Length)
                        n[v] = (n[v] / s).Normalized();
                    if (tangents is { } t && t.Length == vertices.Length * 4)
                    {
                        var turned = (new Vector3(t[4 * v], t[4 * v + 1], t[4 * v + 2]) * s).Normalized();
                        (t[4 * v], t[4 * v + 1], t[4 * v + 2]) = (turned.X, turned.Y, turned.Z);
                    }
                }
                arrays[(int)Mesh.ArrayType.Vertex] = vertices;
                if (normals is { Length: > 0 })
                    arrays[(int)Mesh.ArrayType.Normal] = normals;
                if (tangents is { Length: > 0 })
                    arrays[(int)Mesh.ArrayType.Tangent] = tangents;
                // Nothing stands in the opening: a slab Meshy left in its left half would be stretched across the way, and a
                // face reaching in from a post with one corner (one does, 5 m tall) would stand in it as a wedge.
                if (kit.SurfaceGetPrimitiveType(surface) == Mesh.PrimitiveType.Triangles
                    && arrays[(int)Mesh.ArrayType.Index].As<int[]>() is { Length: > 0 } indices)
                {
                    bool Inside(int corner) => DeckFrame.InOpening(new System.Numerics.Vector3(placed[corner].X, placed[corner].Y, placed[corner].Z));
                    var kept = new List<int>(indices.Length);
                    for (var i = 0; i + 2 < indices.Length; i += 3)
                    {
                        if (!Inside(indices[i]) && !Inside(indices[i + 1]) && !Inside(indices[i + 2]))
                            kept.AddRange([indices[i], indices[i + 1], indices[i + 2]]);
                    }
                    arrays[(int)Mesh.ArrayType.Index] = kept.ToArray();
                }
            }
            bent.AddSurfaceFromArrays(kit.SurfaceGetPrimitiveType(surface), arrays);
            bent.SurfaceSetMaterial(surface, kit.SurfaceGetMaterial(surface));
        }
        var made = new Model(bent, model.Offset, model.Offset * bent.GetAabb());
        lock (Lock)
            Loaded[name] = made;
        return (name, made);
    }

    private static Model? Load(string name)
    {
        if (!Exists(name) || GD.Load<PackedScene>($"{Folder}/{name}.glb") is not { } scene)
            return null;
        var root = scene.Instantiate<Node3D>();
        try
        {
            if (FirstMesh(root) is not { Mesh: ArrayMesh imported } part)
                return null;
            // Where the mesh stands in the prop: its node's transform and its parents' up to the scene's root.
            var offset = Transform3D.Identity;
            for (Node? node = part; node is not null && node != root; node = node.GetParent())
                if (node is Node3D spatial)
                    offset = spatial.Transform * offset;
            var mesh = Footless(Turned(imported), offset);
            if (name == "pod_cradle")
                mesh = Opened(mesh, offset);
            // Another kit's frame (ctrl_door_frame) has its jambs where the ship's has them, and they show as light.
            var jambs = name.EndsWith("_door_frame", StringComparison.Ordinal) && Darken(mesh, JambFaces);
            for (var surface = 0; surface < mesh.GetSurfaceCount(); surface++)
                if ((part.GetSurfaceOverrideMaterial(surface) ?? mesh.SurfaceGetMaterial(surface)) is BaseMaterial3D material)
                {
                    var remade = Remade(material);
                    remade.VertexColorUseAsAlbedo = jambs;
                    mesh.SurfaceSetMaterial(surface, remade);
                }
            if (name == "clamp_terminal")
                AddScreen(mesh, offset);
            return new Model(mesh, offset, offset * mesh.GetAabb());
        }
        finally
        {
            root.Free();
        }
    }

    /// <summary>
    /// The pods' cradle with its ring opened wider about its middle, its outer rim and feet as they were: drawn round the
    /// game's Pod at its own size (DeckLayout.PodCradle), its clamps and inner ring stood in the pod's hull, 34 m across
    /// where the ring left it 28 m. Within <see cref="CradleRim"/> every point moves out so that the ring's inner edge (2.81 m
    /// from the middle of the 10 m model) lies at <see cref="CradleOpening"/>, the rest of the ring closing up toward the rim.
    /// </summary>
    private static ArrayMesh Opened(ArrayMesh mesh, Transform3D offset)
    {
        const float inner = 2.81f;
        var squeeze = (CradleRim - CradleOpening) / (CradleRim - inner);
        var back = offset.AffineInverse();
        var opened = new ArrayMesh { ResourceName = mesh.ResourceName };
        for (var surface = 0; surface < mesh.GetSurfaceCount(); surface++)
        {
            var arrays = mesh.SurfaceGetArrays(surface);
            if (arrays[(int)Mesh.ArrayType.Vertex].As<Vector3[]>() is { Length: > 0 } vertices)
            {
                for (var v = 0; v < vertices.Length; v++)
                {
                    var p = offset * vertices[v];
                    var r = new Vector2(p.X, p.Z).Length();
                    if (r < CradleRim && r > 0.01f)
                    {
                        var widened = (CradleRim - (CradleRim - r) * squeeze) / r;
                        p = new Vector3(p.X * widened, p.Y, p.Z * widened);
                    }
                    vertices[v] = back * p;
                }
                arrays[(int)Mesh.ArrayType.Vertex] = vertices;
            }
            opened.AddSurfaceFromArrays(mesh.SurfaceGetPrimitiveType(surface), arrays);
            opened.SurfaceSetMaterial(surface, mesh.SurfaceGetMaterial(surface));
        }
        return opened;
    }

    /// <summary>The cradle's ring opened to this inner radius, and how far out (its rim) the model stays as it was, model metres.</summary>
    private const float CradleOpening = 3.55f, CradleRim = 6.0f;

    /// <summary>
    /// The mesh with its normals turned the way its faces are wound where Meshy left them pointing into the model: such a
    /// face (the clamp's inner faces, a crate's lid) faces the eye but catches the light of the side it hides, and shows
    /// white under a ceiling lamp. Which way a face is wound outward is what most of the model's faces say.
    /// </summary>
    private static ArrayMesh Turned(ArrayMesh imported)
    {
        var mesh = new ArrayMesh { ResourceName = imported.ResourceName };
        var turned = 0;
        for (var surface = 0; surface < imported.GetSurfaceCount(); surface++)
        {
            var arrays = imported.SurfaceGetArrays(surface);
            var material = imported.SurfaceGetMaterial(surface);
            if (imported.SurfaceGetPrimitiveType(surface) == Mesh.PrimitiveType.Triangles
                && arrays[(int)Mesh.ArrayType.Vertex].As<Vector3[]>() is { Length: > 0 } vertices
                && arrays[(int)Mesh.ArrayType.Normal].As<Vector3[]>() is { } normals && normals.Length == vertices.Length)
            {
                var indices = arrays[(int)Mesh.ArrayType.Index].As<int[]>() is { Length: > 0 } given ? given : Enumerable.Range(0, vertices.Length).ToArray();
                var faces = new Vector3[vertices.Length];
                var outward = 0;
                for (var t = 0; t + 2 < indices.Length; t += 3)
                {
                    var (a, b, c) = (indices[t], indices[t + 1], indices[t + 2]);
                    var face = (vertices[b] - vertices[a]).Cross(vertices[c] - vertices[a]);
                    faces[a] += face;
                    faces[b] += face;
                    faces[c] += face;
                    outward += Math.Sign(face.Dot(normals[a] + normals[b] + normals[c]));
                }
                var sign = outward >= 0 ? 1 : -1;
                for (var v = 0; v < normals.Length; v++)
                    if (normals[v].Dot(faces[v]) * sign < 0)
                    {
                        normals[v] = -normals[v];
                        turned++;
                    }
                arrays[(int)Mesh.ArrayType.Normal] = normals;
            }
            mesh.AddSurfaceFromArrays(imported.SurfaceGetPrimitiveType(surface), arrays);
            mesh.SurfaceSetMaterial(surface, material);
        }
        return turned > 0 ? mesh : imported;
    }

    /// <summary>How close to a prop's foot a face lies flat to count as its sole (<see cref="Footless"/>), metres.</summary>
    private const float Sole = 0.01f;

    /// <summary>
    /// The mesh without the faces that lie flat at its foot and look up: the door frame's sill across its opening, the
    /// pillars' base rims, the walls' plinth step. A prop stands with its foot on the deck's floor, so these lay in the
    /// floor's own plane; the two fought over each pixel, and as the eye or the screen's smoothing moved by a hair the
    /// floor and the sill took turns (a black bar across every doorway, flickering). The floor shows there instead. The
    /// vertices stay, so the prop's bounds and fitting do not change.
    /// </summary>
    private static ArrayMesh Footless(ArrayMesh mesh, Transform3D offset)
    {
        var foot = float.MaxValue;
        for (var surface = 0; surface < mesh.GetSurfaceCount(); surface++)
            if (mesh.SurfaceGetArrays(surface)[(int)Mesh.ArrayType.Vertex].As<Vector3[]>() is { } vertices)
                foreach (var vertex in vertices)
                    foot = Mathf.Min(foot, (offset * vertex).Y);
        var footless = new ArrayMesh { ResourceName = mesh.ResourceName };
        var dropped = 0;
        for (var surface = 0; surface < mesh.GetSurfaceCount(); surface++)
        {
            var arrays = mesh.SurfaceGetArrays(surface);
            if (mesh.SurfaceGetPrimitiveType(surface) == Mesh.PrimitiveType.Triangles
                && arrays[(int)Mesh.ArrayType.Vertex].As<Vector3[]>() is { Length: > 0 } vertices)
            {
                var indices = arrays[(int)Mesh.ArrayType.Index].As<int[]>() is { Length: > 0 } given ? given : Enumerable.Range(0, vertices.Length).ToArray();
                var kept = new List<int>(indices.Length);
                for (var t = 0; t + 2 < indices.Length; t += 3)
                {
                    var (a, b, c) = (offset * vertices[indices[t]], offset * vertices[indices[t + 1]], offset * vertices[indices[t + 2]]);
                    var up = (b - a).Cross(c - a);
                    // Up by its normals (Turned has them agree with the winding), by its winding where it has none.
                    var flat = Mathf.Max(a.Y, Mathf.Max(b.Y, c.Y)) < foot + Sole && Mathf.Abs(up.Y) > 0.9f * up.Length();
                    var looksUp = arrays[(int)Mesh.ArrayType.Normal].As<Vector3[]>() is { } normals && normals.Length == vertices.Length
                        ? offset.Basis * (normals[indices[t]] + normals[indices[t + 1]] + normals[indices[t + 2]]) is var n && n.Y > 0
                        : up.Y > 0;
                    if (flat && looksUp)
                        dropped++;
                    else
                        kept.AddRange([indices[t], indices[t + 1], indices[t + 2]]);
                }
                arrays[(int)Mesh.ArrayType.Index] = kept.ToArray();
            }
            footless.AddSurfaceFromArrays(mesh.SurfaceGetPrimitiveType(surface), arrays);
            footless.SurfaceSetMaterial(surface, mesh.SurfaceGetMaterial(surface));
        }
        return dropped > 0 ? footless : mesh;
    }

    /// <summary>
    /// The faces inside the door frame's opening (kit_door_frame, 7 m wide, its posts' inner sides 1.39 m either side of
    /// its middle under a lintel at 5.55 m, see DeckFrame): its posts' inner sides and the lintel's underside, the wall's
    /// reveal once bent to a slot. Their texture is a plain light grey, and under a door's lamp they showed white beside
    /// the darker walls and frame.
    /// </summary>
    private static bool JambFaces(Vector3 at, Vector3 normal) =>
        Mathf.Abs(at.X) < 1.45f && (Mathf.Abs(normal.X) > 0.6f && at.Y < 5.6f || normal.Y < -0.6f && at.Y > 5.5f && at.Y < 5.6f);

    /// <summary>Gives a mesh vertex colours: dark where <paramref name="which"/> says, else white. False when nothing was darkened.</summary>
    private static bool Darken(ArrayMesh mesh, Func<Vector3, Vector3, bool> which)
    {
        var any = false;
        var surfaces = new List<(Godot.Collections.Array Arrays, Material? Material, Mesh.PrimitiveType Kind)>();
        for (var surface = 0; surface < mesh.GetSurfaceCount(); surface++)
        {
            var arrays = mesh.SurfaceGetArrays(surface);
            if (arrays[(int)Mesh.ArrayType.Vertex].As<Vector3[]>() is { Length: > 0 } vertices
                && arrays[(int)Mesh.ArrayType.Normal].As<Vector3[]>() is { } normals && normals.Length == vertices.Length)
            {
                var colours = new Color[vertices.Length];
                for (var v = 0; v < vertices.Length; v++)
                {
                    var dark = which(vertices[v], normals[v]);
                    any |= dark;
                    colours[v] = dark ? new Color(0.32f, 0.3f, 0.3f) : Colors.White;
                }
                arrays[(int)Mesh.ArrayType.Color] = colours;
            }
            surfaces.Add((arrays, mesh.SurfaceGetMaterial(surface), mesh.SurfaceGetPrimitiveType(surface)));
        }
        if (!any)
            return false;
        mesh.ClearSurfaces();
        foreach (var (arrays, material, kind) in surfaces)
        {
            mesh.AddSurfaceFromArrays(kind, arrays);
            mesh.SurfaceSetMaterial(mesh.GetSurfaceCount() - 1, material);
        }
        return true;
    }

    /// <summary>
    /// Where the terminal's display lies in the prop's frame (metres, front +Z, origin at the bottom centre): the glass is a plane
    /// tilted back about 25°, z = (ScreenD - ScreenN.Y * y) / ScreenN.Z, inside its bezel from x Left to Right and y Bottom to Top.
    /// </summary>
    private const float ScreenLeft = -0.35f, ScreenRight = 0.34f, ScreenBottom = 1.44f, ScreenTop = 1.87f, ScreenD = 0.7205f;

    private static readonly Vector3 ScreenN = new Vector3(0, 0.42f, 0.907f).Normalized();

    /// <summary>
    /// A glowing face over the terminal's dark display (Meshy painted it black), so a terminal is plainly something to hack at:
    /// green console lines typed at the bottom and scrolling up under a header, a blinking cursor, scan lines and a little
    /// flicker (<see cref="ScreenShader"/>), each terminal at its own place in the text (by where it stands). A terminal
    /// without power shows nothing: its instance's <see cref="ScreenPower"/> at 0 (the pod's console before its power is back).
    /// </summary>
    private static void AddScreen(ArrayMesh mesh, Transform3D offset)
    {
        var inverse = offset.AffineInverse();
        Vector3 At(float x, float y) => inverse * (new Vector3(x, y, (ScreenD - 0.42f * y) / 0.907f) + ScreenN * 0.004f);
        var normal = (inverse.Basis * ScreenN).Normalized();
        var arrays = new Godot.Collections.Array();
        arrays.Resize((int)Mesh.ArrayType.Max);
        arrays[(int)Mesh.ArrayType.Vertex] = new[]
        {
            At(ScreenLeft, ScreenTop), At(ScreenRight, ScreenTop), At(ScreenRight, ScreenBottom), At(ScreenLeft, ScreenBottom),
        };
        arrays[(int)Mesh.ArrayType.Normal] = new[] { normal, normal, normal, normal };
        arrays[(int)Mesh.ArrayType.TexUV] = new[] { new Vector2(0, 0), new Vector2(1, 0), new Vector2(1, 1), new Vector2(0, 1) };
        arrays[(int)Mesh.ArrayType.Index] = new[] { 0, 1, 2, 0, 2, 3 };
        mesh.AddSurfaceFromArrays(Mesh.PrimitiveType.Triangles, arrays);
        mesh.SurfaceSetMaterial(mesh.GetSurfaceCount() - 1, new ShaderMaterial { Shader = ScreenShader.Value });
    }

    /// <summary>The instance parameter of a terminal's screen: 1 (as it is unless set) shows its picture, 0 a dead display.</summary>
    public static readonly StringName ScreenPower = "power";

    private static readonly Lazy<Shader> ScreenShader = new(() => new Shader
    {
        Code = """
            shader_type spatial;
            render_mode cull_disabled;

            // 0: no power, the display is dead; 1: its picture.
            instance uniform float power = 1.0;

            varying float seed;

            float hash(vec2 p) {
                p = fract(p * vec2(123.34, 456.21));
                p += dot(p, p + 45.32);
                return fract(p.x * p.y);
            }

            void vertex() {
                vec3 o = MODEL_MATRIX[3].xyz;
                seed = fract(sin(dot(o.xz, vec2(12.9898, 78.233))) * 43758.5453);
            }

            // A cell's glyph: 3 x 5 lit pixels of a 4 x 7 cell, at random (it reads as text at a glance).
            float glyph(vec2 cell, float key) {
                vec2 px = floor(cell * vec2(4.0, 7.0));
                if (px.x > 2.0 || px.y < 1.0 || px.y > 5.0)
                    return 0.0;
                return step(0.42, hash(vec2(key + px.x * 1.7, px.y + seed * 9.0)));
            }

            void fragment() {
                const float ROWS = 12.0;
                const float COLS = 30.0;
                vec2 grid = vec2(UV.x * COLS, UV.y * ROWS);
                vec2 cell = fract(grid);
                float c = floor(grid.x);
                float r = floor(grid.y);
                float t = TIME * 0.8 + seed * 60.0;
                float lit = 0.0;
                if (r < 1.0) {
                    // The header: a bright bar with a dark title and a blinking lamp at its right end.
                    float bar = step(0.12, cell.y) * step(cell.y, 0.88);
                    float title = c >= 1.0 && c < 11.0 ? glyph(cell, c * 13.0 + 7.0) : 0.0;
                    float lamp = c == COLS - 2.0 && fract(TIME * 1.3 + seed) < 0.6 ? 1.0 : 0.0;
                    lit = bar * mix(0.55, 0.06, max(title, lamp));
                } else {
                    // The lines: the bottom one is being typed, those above scroll up a line at a time.
                    float line = r + floor(t);
                    float indent = floor(hash(vec2(line, seed + 3.0)) * 3.0) * 2.0;
                    float len = floor(hash(vec2(line, seed)) * (COLS - indent - 4.0)) + 3.0;
                    bool last = r == ROWS - 1.0;
                    float shown = last ? min(len, floor(fract(t) * len * 1.3)) : len;
                    if (c >= indent && c < indent + shown && hash(vec2(line * 7.0 + c, seed)) > 0.16)
                        lit = glyph(cell, line * 31.0 + c * 3.0);
                    if (last && c == indent + shown && fract(TIME * 2.0) < 0.5)
                        lit = step(cell.x, 0.75) * step(0.15, cell.y) * step(cell.y, 0.85);
                }
                float scan = 0.8 + 0.2 * sin(UV.y * 320.0);
                float flicker = 0.95 + 0.05 * sin(TIME * 47.0 + seed * 20.0);
                vec2 edge = UV * (1.0 - UV);
                float vignette = clamp(pow(edge.x * edge.y * 16.0, 0.3), 0.0, 1.0);
                ALBEDO = vec3(0.01);
                ROUGHNESS = 0.15;
                SPECULAR = 0.6;
                EMISSION = vec3(0.25, 1.0, 0.45) * (0.07 + lit * 1.6) * scan * flicker * vignette * power;
            }
            """,
    });

    private static MeshInstance3D? FirstMesh(Node node)
    {
        if (node is MeshInstance3D mesh)
            return mesh;
        foreach (var child in node.GetChildren())
            if (FirstMesh(child) is { } found)
                return found;
        return null;
    }

    /// <summary>The remake's version of an imported material (see the class).</summary>
    private static BaseMaterial3D Remade(BaseMaterial3D imported)
    {
        var material = (BaseMaterial3D)imported.Duplicate();
        material.Metallic = Math.Min(material.Metallic, Metal);
        material.CullMode = BaseMaterial3D.CullModeEnum.Back;
        material.TextureFilter = BaseMaterial3D.TextureFilterEnum.LinearWithMipmapsAnisotropic;
        // The clamp's floor ring (tools/blender/prop_pack.py adds it plain, without UVs) wears the deck plates' steel,
        // laid on from above and the sides: a flat grey torus under Ike's wheels looked like greybox.
        if (imported.ResourceName == "ring_steel" && ResourceLoader.Exists($"{Folder}/kit_floor_kit-floor-gemini-clean.jpg"))
        {
            material.AlbedoTexture = GD.Load<Texture2D>($"{Folder}/kit_floor_kit-floor-gemini-clean.jpg");
            material.AlbedoColor = new Color(0.62f, 0.6f, 0.6f);
            material.Uv1Triplanar = true;
            material.Uv1WorldTriplanar = true;
            material.Uv1Scale = Vector3.One * 0.35f;
            material.Roughness = 0.65f;
        }
        return material;
    }

    /// <summary>
    /// The transform that sets a prop's bottom centre at <paramref name="at"/> (Godot's frame), its front facing the deck's angle
    /// <paramref name="angle"/> (degrees, 0 east, 90 north), scaled by <paramref name="scale"/> in its own frame.
    /// </summary>
    public static Transform3D Place(Model model, Vector3 at, float angle, Vector3 scale) =>
        new Transform3D(new Basis(Vector3.Up, Mathf.DegToRad(90 - angle)) * Basis.FromScale(scale), at) * model.Offset;

    /// <summary>A deck point (x east, y north, z up) in Godot's frame.</summary>
    public static Vector3 World(System.Numerics.Vector3 deck) => new(deck.X, deck.Z, deck.Y);

    /// <summary>Which prop a scenario's artefact type of a deck is shown by (tools/deck/deck.mjs names them), or null.</summary>
    public static string? ForArtefact(string type) => type switch
    {
        "door_small" => "kit_door_small",
        "vent_cover" => "kit_vent_cover",
        _ when type.StartsWith("secret_wall", StringComparison.Ordinal) => "kit_wall",
        _ when type.StartsWith("door_leaf", StringComparison.Ordinal) => "kit_door_leaf",
        _ when type.StartsWith("gate_leaf", StringComparison.Ordinal) => "kit_grate_wall",
        // The escape's hold (package E): the containers and the rack until their rails take them over (DeckView.Escape),
        // the lanes' chocks, and the crane's amber lock in the bay.
        "container" or "rack" => "crate_large",
        "chock" => "crate_small",
        "lock_amber" => "junction_box",
        // The gas main beside Y, to shoot when the pack comes through (GameWorld.UpdateGasMain).
        "gas_main" => "pipe_run",
        // The Kühlschlange's crate walls (GameWorld.UpdateBarricades): crates stacked across the lane (CrateWall).
        "barricade" => "crate_large",
        // The armoury's explosive barrels (GameWorld.StoryBarrels): the kit's barrel, with warning bands (Hazard).
        "fuel_barrel" => "barrel",
        // A prop under another name, so a map can set the same prop at several sizes (one artefact type each):
        // "debris_panel@big" shows debris_panel.
        _ when type.IndexOf('@') is > 0 and var at => Exists(type[..at]) ? type[..at] : null,
        _ => Exists(type) ? type : null,
    };

    /// <summary>Props shown at their own size, their boxes only what is hit (see <see cref="Artefact"/>).</summary>
    private static readonly HashSet<string> OwnSize = ["bunker_entry", "bunker_door"];

    /// <summary>
    /// A deck's artefact as its prop, fitted to the artefact's box (BOUNDARY across and deep, HEIGHT up) and placed and turned as
    /// the scenario has it; doors, gates and vent covers keep their own thickness in their slots. Null when no prop shows it.
    /// </summary>
    public static MeshInstance3D? Artefact(ArtefactType? type, ArtefactPlacement placement, Vector3 at)
    {
        if (ForArtefact(placement.TypeName) is not { } name || Get(name) is not { } model)
            return null;
        // On the crash's plain a wreck piece of its own (Wreckage) at its own proportions, as big as the box lets it be.
        var whole = false;
        if (Wreckage(placement.TypeName, at) is { } piece && Get(piece) is { } charred)
        {
            (name, model, whole) = (piece, charred, true);
        }
        if (placement.TypeName == "barricade")
            return CrateWall(type, placement, at, model);
        if (placement.TypeName.StartsWith("secret_wall", StringComparison.Ordinal))
            return SecretWall(type, placement, at, model);
        var size = model.Size;
        var scale = Vector3.One;
        if (type is { Boundary.Count: > 0 } box)
        {
            var across = box.Boundary.Max(p => p.X) - box.Boundary.Min(p => p.X);
            var deep = box.Boundary.Max(p => p.Y) - box.Boundary.Min(p => p.Y);
            var thin = name is "kit_door_small" or "kit_door_leaf" or "kit_grate_wall" or "kit_vent_cover";
            scale = new Vector3(across / Mathf.Max(size.X, 0.01f), (type.Height ?? size.Y) / Mathf.Max(size.Y, 0.01f), thin ? 1 : deep / Mathf.Max(size.Z, 0.01f));
            if (whole)
                scale = Vector3.One * Mathf.Min(scale.X, scale.Z);
        }
        // Shown at their own size about their own origin, whatever their box: the bunker's entrance and its door, whose boxes
        // cover only what is to be hit (the entrance's body without its ramp, the door before it; tools/blender/bunker_door.py).
        if (OwnSize.Contains(name))
            scale = Vector3.One;
        // The scenario turns an artefact by its orientation; the prop's own frame is then the artefact's.
        var turn = new Basis(Vector3.Up, -Mathf.DegToRad(placement.Orientation));
        if (placement.TypeName.EndsWith("@old", StringComparison.Ordinal))
            turn = Lean(placement.Position.X, placement.Position.Y) * turn;
        var place = new Transform3D(turn * Basis.FromScale(scale), at) * model.Offset;
        // A curved hull plate stands slanted, one long edge driven deep into the sand and the other up in the air (user
        // 2026-12-15: lying on its rims it floated, the ground showing under it; on its back it did not convince either):
        // turned about its length by 125 degrees, its hollow towards the sky, and let down so its lowest edge is a third of
        // its slanted height under the ground.
        if (whole && name == "debris_hull_plate")
        {
            var slant = new Basis(Vector3.Right, Mathf.DegToRad(125));
            var bounds = model.Offset * model.Mesh.GetAabb();
            float low = float.MaxValue, high = float.MinValue;
            for (var i = 0; i < 8; i++)
            {
                var y = (slant * bounds.GetEndpoint(i)).Y;
                low = Mathf.Min(low, y);
                high = Mathf.Max(high, y);
            }
            place = new Transform3D(turn * Basis.FromScale(scale), at) * new Transform3D(slant, Vector3.Up * (-low - (high - low) / 3)) * model.Offset;
        }
        var shown = new MeshInstance3D { Name = placement.TypeName, Mesh = model.Mesh, Transform = place };
        if (placement.TypeName == Machines.Sim.Story.StoryBarrels.Type)
            Hazard(shown);
        // The lift cabin behind the bunker's doorway is lit by the panel in its ceiling (tools/blender/bunker_lift.py), which
        // only glows by itself; its shadows keep the light off the sand about the bunker.
        if (name == "bunker_entry")
        {
            shown.AddChild(new OmniLight3D
            {
                Name = "lift_lamp", LightColor = new Color(1f, 0.82f, 0.6f), LightEnergy = 3, OmniRange = 8, OmniAttenuation = 1,
                ShadowEnabled = true, DistanceFadeEnabled = true, DistanceFadeBegin = 70, DistanceFadeLength = 20, DistanceFadeShadow = 45,
                Position = new Vector3(0, 4.1f, -1.7f),
            });
        }
        return shown;
    }

    /// <summary>
    /// A secret wall (tools/dungeon): a block as deep as its slot, on its two long sides the wall modules the deck's walls
    /// have, the vented and the plain in turn, flush with the wall beside it, so that nothing gives it away until it sinks.
    /// </summary>
    private static MeshInstance3D SecretWall(ArtefactType? type, ArtefactPlacement placement, Vector3 at, Model model)
    {
        var box = type!.Boundary;
        var (across, deep, tall) = (box.Max(p => p.X) - box.Min(p => p.X), box.Max(p => p.Y) - box.Min(p => p.Y), type.Height ?? model.Size.Y);
        var body = new MeshInstance3D
        {
            Name = placement.TypeName,
            Mesh = new BoxMesh { Size = new Vector3(across - 0.04f, tall, MathF.Max(0.2f, deep - 2 * model.Size.Z - 0.02f)) },
            MaterialOverride = new StandardMaterial3D { AlbedoColor = new Color(0.12f, 0.11f, 0.1f), Roughness = 0.8f, Metallic = 0.2f },
            Transform = new Transform3D(new Basis(Vector3.Up, -Mathf.DegToRad(placement.Orientation)), at + Vector3.Up * tall / 2),
        };
        var count = Math.Max(1, (int)MathF.Round(across / DeckLayout.Module));
        var rows = Math.Max(1, (int)MathF.Round(tall / model.Size.Y));
        var scale = new Vector3(across / count / model.Size.X, tall / rows / model.Size.Y, 1);
        var plain = Get("kit_wall_plain");
        foreach (var side in new[] { 1, -1 })
            for (var i = 0; i < count; i++)
                for (var row = 0; row < rows; row++)
                {
                    var module = (i + row) % 2 == 1 && plain is not null ? plain : model;
                    var place = new Vector3((i + 0.5f) * across / count - across / 2, row * tall / rows - tall / 2, side * (deep - module.Size.Z) / 2);
                    body.AddChild(new MeshInstance3D { Mesh = module.Mesh, Transform = Place(module, place, side * 90, scale) });
                }
        return body;
    }

    /// <summary>
    /// Marks a barrel as one that goes off (play test 2026-12-12, P-14): two warning-yellow bands round it, a third and two
    /// thirds up, a little wider than the drum, so it is told from the ship's plain barrels at a glance. No new asset: two
    /// short cylinders in the mesh's own frame, which is turned and scaled with it.
    /// </summary>
    public static void Hazard(MeshInstance3D barrel)
    {
        var box = barrel.Mesh.GetAabb();
        var paint = new StandardMaterial3D
        {
            AlbedoColor = new Color(0.95f, 0.7f, 0.05f),
            Roughness = 0.6f,
            EmissionEnabled = true,
            Emission = new Color(0.95f, 0.55f, 0.05f),
            EmissionEnergyMultiplier = 0.35f,
        };
        var band = new CylinderMesh
        {
            TopRadius = Mathf.Max(box.Size.X, box.Size.Z) * 0.52f,
            BottomRadius = Mathf.Max(box.Size.X, box.Size.Z) * 0.52f,
            Height = box.Size.Y * 0.12f,
            RadialSegments = 16,
            Rings = 1,
            Material = paint,
        };
        foreach (var up in (ReadOnlySpan<float>)[1f / 3, 2f / 3])
        {
            barrel.AddChild(new MeshInstance3D
            {
                Name = "hazard",
                Mesh = band,
                Position = new Vector3(box.GetCenter().X, box.Position.Y + box.Size.Y * up, box.GetCenter().Z),
                CastShadow = GeometryInstance3D.ShadowCastingSetting.Off,
            });
        }
    }

    /// <summary>
    /// How a relic lies that has sunk where it came down centuries ago (a story prop at the size <c>old</c>, act 1's
    /// graveyard; and its old machines): leaning 9 to 26 degrees one way, the same each match for the same place.
    /// </summary>
    public static Basis Lean(float x, float y)
    {
        var seed = (uint)(Mathf.RoundToInt(x * 7) * 73856093 ^ Mathf.RoundToInt(y * 7) * 19349663);
        float Share(int shift) => ((seed >> shift) & 0xFF) / 255f;
        var towards = Share(0) * Mathf.Tau;
        var by = Mathf.DegToRad(9 + 17 * Share(8));
        return new Basis(new Vector3(Mathf.Cos(towards), 0, Mathf.Sin(towards)), by);
    }

    /// <summary>The large charred wreck pieces that lie on the crash's plain (user 2026-12-15), flat ones and long ones.</summary>
    private static readonly string[] WreckPlates = ["debris_hull_ribs", "debris_hull_plate", "debris_deck"];
    private static readonly string[] WreckLongs = ["debris_truss", "debris_boxbeam", "debris_spine"];

    /// <summary>
    /// Which charred wreck piece lies where a map of the crash's plain sets a hull panel or a beam (debris_panel@…,
    /// debris_beam@…, tools/planet-maker/wrackoede.py): one of three of the same build for each, picked by the place, the
    /// same every match; null for any other artefact, and for the decks' plain panels and beams (no @size).
    /// </summary>
    public static string? Wreckage(string type, Vector3 at)
    {
        var pieces = type.StartsWith("debris_panel@", StringComparison.Ordinal) ? WreckPlates
            : type.StartsWith("debris_beam@", StringComparison.Ordinal) ? WreckLongs : null;
        if (pieces is null)
            return null;
        var seed = (uint)(Mathf.RoundToInt(at.X * 3) * 73856093 ^ Mathf.RoundToInt(at.Z * 3) * 19349663);
        var name = pieces[(seed >> 7) % (uint)pieces.Length];
        return Exists(name) ? name : null;
    }

    /// <summary>
    /// Tips a prop standing on the plain as it lies where it was thrown (user 2026-12-15: the crates stood too straight in
    /// the sand): by <paramref name="least"/> to <paramref name="most"/> degrees towards a side of its own, about the point
    /// <paramref name="at"/> on the ground, the same every match, and sinks it by what its low side would lift off the
    /// ground, so no edge hangs in the air (<paramref name="sinkShare"/> of that: a flat wide piece of wreckage would go under
    /// whole, so it lies with one edge raised instead). The side and the slant follow <paramref name="seedAt"/> (else <paramref name="at"/>).
    /// </summary>
    public static void Tip(MeshInstance3D prop, Vector3 at, float least, float most, Vector3? seedAt = null, float sinkShare = 1)
    {
        var spot = seedAt ?? at;
        var seed = (uint)(Mathf.RoundToInt(spot.X * 5) * 83492791 ^ Mathf.RoundToInt(spot.Z * 5) * 2654435761u);
        float Share(int shift) => ((seed >> shift) & 0xFF) / 255f;
        var towards = Share(3) * Mathf.Tau;
        var by = Mathf.DegToRad(least + (most - least) * Share(13));
        var tip = new Basis(new Vector3(Mathf.Cos(towards), 0, Mathf.Sin(towards)), by);
        var placed = prop.Transform;
        var reach = prop.Mesh is { } mesh ? (placed.Basis * mesh.GetAabb().Size).Abs() : Vector3.One;
        var lift = Mathf.Sin(by) * Mathf.Max(reach.X, reach.Z) / 2 * sinkShare;
        prop.Transform = new Transform3D(tip * placed.Basis, at + tip * (placed.Origin - at) + Vector3.Down * lift);
    }

    /// <summary>
    /// A crate wall (the Kühlschlange's barricades): crates of their own size side by side across the artefact's box, two
    /// high, each a little turned and pushed out of line as stacked in a hurry (the same every match), rather than one
    /// crate stretched to the box.
    /// </summary>
    private static MeshInstance3D CrateWall(ArtefactType? type, ArtefactPlacement placement, Vector3 at, Model model)
    {
        var across = type is { Boundary.Count: > 0 } box ? box.Boundary.Max(p => p.X) - box.Boundary.Min(p => p.X) : 16;
        var height = type?.Height ?? 4.4f;
        var size = model.Size;
        var count = Mathf.Max(1, Mathf.RoundToInt(across / Mathf.Max(size.X, 0.01f)));
        var layers = Mathf.Max(1, Mathf.RoundToInt(height / Mathf.Max(size.Y, 0.01f)));
        var wide = across / count;
        var wall = new MeshInstance3D { Name = placement.TypeName, Transform = new Transform3D(new Basis(Vector3.Up, -Mathf.DegToRad(placement.Orientation)), at) };
        for (var layer = 0; layer < layers; layer++)
        {
            for (var i = 0; i < count - layer % 2; i++)
            {
                var n = layer * 31 + i * 7 + 3;
                var turn = ((n * 37) % 13 - 6) * 0.9f;
                var shift = ((n * 53) % 9 - 4) * 0.06f;
                var x = -across / 2 + wide * (i + 0.5f + 0.5f * (layer % 2));
                var scale = new Vector3(wide * 0.97f / Mathf.Max(size.X, 0.01f), height / layers / Mathf.Max(size.Y, 0.01f), 1);
                var place = new Transform3D(new Basis(Vector3.Up, Mathf.DegToRad(turn)) * Basis.FromScale(scale),
                    new Vector3(x, layer * height / layers, shift)) * model.Offset;
                wall.AddChild(new MeshInstance3D { Name = $"Crate{layer}_{i}", Mesh = model.Mesh, Transform = place });
            }
        }
        return wall;
    }

    /// <summary>How deep a prop standing in the open sinks into the sand, metres of its own frame (user 2026-12-15: the crates stood clean on the ground, as if pasted in).</summary>
    public const float SandSink = 0.08f;

}
