using Godot;

namespace Machines.Game;

/// <summary>
/// A shield that lies round a machine as the machine is shaped (user 2026-12-28: the Knight's "sollte der Chassis-Form
/// entsprechend um die Einheit gehen", then "nicht so Waben haben, sondern auch kantiger" and "diese Plasmatextur"): each part
/// in a crystal of flat faces with its edges cut off, all of them grown together into one closed skin, with see-through plasma
/// wandering over it. It goes along as the upper body, the arms and the legs move. Made from the model once: its parts are read
/// one a frame and the skin is worked out beside the game, so that no frame waits for it.
/// </summary>
public sealed partial class FormShell : Node3D
{
    // How many cells the longest side has, how far off the parts the skin lies in cells, and how many parts may pull at one point.
    private const int Cells = 40, Pulls = 4;
    private const float Off = 1.5f;

    private readonly RigView _view;
    private readonly List<(int Bone, Transform3D Place, Mesh Mesh)> _unread = [];
    private readonly List<(int Bone, Vector3[] Corners, Basis Turn)> _read = [];
    private readonly int[] _bones;
    private readonly Transform3D[] _rest;
    private Task<Skinned?>? _work;
    private Skeleton3D? _skeleton;
    private MeshInstance3D? _skin;
    private float _strength, _struck;

    private sealed record Skinned(Vector3[] Points, Vector3[] Normals, Vector2[] Uv, Vector2[] Uv2, int[] Bones, float[] Weights, int[] Indices);

    private Color _colour;

    public FormShell(RigView view, Color colour)
    {
        (_view, _colour, Name) = (view, colour, "FormShell");
        var nodes = view.Rig.Nodes;
        _rest = new Transform3D[nodes.Length];
        var known = new bool[nodes.Length];
        Transform3D Rest(int i)
        {
            if (!known[i])
            {
                var up = nodes[i].Parent;
                _rest[i] = up >= 0 && up < nodes.Length && up != i ? Rest(up) * nodes[i].Rest : nodes[i].Rest;
                known[i] = true;
            }
            return _rest[i];
        }
        // What spins by itself would wring the skin: it belongs to the part that carries it.
        var spins = view.Rig.Idle.Select(i => i.Track.Node).Concat(view.Rig.Wheels is { } w ? w.Left.Concat(w.Right) : [])
            .Concat(view.Rig.Weapons.Select(g => g.Node).Where(n => n >= 0 && n < nodes.Length && nodes[n].Name.ToLowerInvariant() is not ("l_gun" or "r_gun" or "t_gun"))).ToHashSet();
        var used = new List<int>();
        for (var i = 0; i < nodes.Length; i++)
        {
            Rest(i);
            if (nodes[i].Mesh is not { } mesh)
                continue;
            var carrier = i;
            while (spins.Contains(carrier) && nodes[carrier].Parent is >= 0 and var up && up != carrier && up < nodes.Length)
                carrier = up;
            if (!used.Contains(carrier))
                used.Add(carrier);
            _unread.Add((used.IndexOf(carrier), _rest[i], mesh));
        }
        _bones = [.. used];
        Visible = false;
    }

    /// <summary>Whether it is this model's: a machine that changed or was refitted has another.</summary>
    public bool Fits(RigView? view) => ReferenceEquals(view, _view) && IsInstanceValid(_view);

    /// <summary>Goes on with making it, and shows it as strongly as told (0: not at all), lit where <paramref name="struck"/>.</summary>
    public void Follow(float strength, float struck, bool seen)
    {
        (_strength, _struck) = (strength, struck);
        if (_skin is null)
            Make();
        Visible = seen && strength > 0 && _skin is not null && _view.IsInsideTree();
        if (!Visible || _skeleton is null)
            return;
        GlobalTransform = _view.GlobalTransform;
        for (var b = 0; b < _bones.Length; b++)
        {
            var now = _view.PartInView(_bones[b]);
            _skeleton.SetBonePosePosition(b, now.Origin);
            _skeleton.SetBonePoseRotation(b, now.Basis.GetRotationQuaternion());
            _skeleton.SetBonePoseScale(b, now.Basis.Scale);
        }
        _skin!.SetInstanceShaderParameter("strength", _strength);
        _skin.SetInstanceShaderParameter("struck", _struck);
    }

    private void Make()
    {
        if (_unread.Count > 0)
        {
            var (bone, place, mesh) = _unread[^1];
            _unread.RemoveAt(_unread.Count - 1);
            var corners = mesh.GetFaces();
            for (var i = 0; i < corners.Length; i++)
                corners[i] = place * corners[i];
            _read.Add((bone, corners, place.Basis));
            return;
        }
        _work ??= Task.Run(() => Work(_read));
        if (!_work.IsCompleted)
            return;
        if (_work.IsFaulted)
        {
            GD.PushWarning($"shield skin: {_work.Exception?.InnerException?.Message}");
            _work = Task.FromResult<Skinned?>(null);
        }
        if (_work.Result is not { } made)
            return;
        (_skeleton, _skin) = Dress(made, [.. _bones.Select(b => _rest[b].AffineInverse())], _colour);
        AddChild(_skeleton);
        _read.Clear();
    }

    /// <summary>A small skin for the warm-up, made as every other is: the graphics card prepares for the form of its points as well as for its look.</summary>
    public static Node3D Rehearsal()
    {
        var made = Work([(0, new BoxMesh().GetFaces(), Basis.Identity)])!;
        return Dress(made, [Transform3D.Identity], HudInk.Ice).Bones;
    }

    private static (Skeleton3D Bones, MeshInstance3D Skin) Dress(Skinned made, Transform3D[] rests, Color colour)
    {
        var arrays = new Godot.Collections.Array();
        arrays.Resize((int)Mesh.ArrayType.Max);
        arrays[(int)Mesh.ArrayType.Vertex] = made.Points;
        arrays[(int)Mesh.ArrayType.Normal] = made.Normals;
        arrays[(int)Mesh.ArrayType.TexUV] = made.Uv;
        arrays[(int)Mesh.ArrayType.TexUV2] = made.Uv2;
        arrays[(int)Mesh.ArrayType.Bones] = made.Bones;
        arrays[(int)Mesh.ArrayType.Weights] = made.Weights;
        arrays[(int)Mesh.ArrayType.Index] = made.Indices;
        var skin = new ArrayMesh();
        skin.AddSurfaceFromArrays(Mesh.PrimitiveType.Triangles, arrays);
        var bones = new Skeleton3D { Name = "Bones" };
        var binds = new Skin();
        for (var b = 0; b < rests.Length; b++)
        {
            bones.AddBone($"b{b}");
            binds.AddBind(b, rests[b]);
        }
        var worn = new MeshInstance3D { Name = "Skin", Mesh = skin, MaterialOverride = Look.Value, CastShadow = GeometryInstance3D.ShadowCastingSetting.Off };
        worn.SetInstanceShaderParameter("colour", new Vector3(colour.R, colour.G, colour.B));
        bones.AddChild(worn);
        worn.Skin = binds;
        worn.Skeleton = worn.GetPathTo(bones);
        // Raised arms and turned barrels reach out of the box it was made in.
        worn.CustomAabb = skin.GetAabb().Grow(skin.GetAabb().Size.Length() * 0.3f);
        return (bones, worn);
    }

    internal static readonly Lazy<ShaderMaterial> Look = new(() =>
    {
        var look = new ShaderMaterial
        {
            Shader = new Shader
            {
                Code = """
                    shader_type spatial;
                    render_mode unshaded, blend_premul_alpha, cull_back, depth_draw_never, shadows_disabled, fog_disabled;
                    instance uniform vec3 colour = vec3(0.48, 0.8, 1.0);
                    instance uniform float strength = 1.0;
                    instance uniform float struck = 0.0;
                    uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
                    // Where a point lies on the machine at rest and which way it faces there: the plasma stays on as the parts move.
                    varying vec3 place;
                    varying vec3 faces;
                    varying float edge;

                    void vertex() {
                        place = vec3(UV, UV2.x);
                        edge = UV2.y;
                        faces = NORMAL;
                    }

                    vec3 turned(vec3 p, float by) {
                        float c = cos(by);
                        float s = sin(by);
                        return vec3(p.x * c - p.z * s, p.y, p.x * s + p.z * c);
                    }

                    // Noise about a place, from the three sides, by which way the face looks.
                    float cloud(vec3 p, vec3 w) {
                        return texture(noise, p.zy).r * w.x + texture(noise, p.xz).r * w.y + texture(noise, p.xy).r * w.z;
                    }

                    void fragment() {
                        // Two layers go round the machine against each other, the one bending the other: the streaks of a plasma
                        // cannon's muzzle, longer than they are wide.
                        float one = TIME * 0.32;
                        float two = -TIME * 0.21;
                        vec3 n = normalize(faces);
                        vec3 w1 = pow(abs(turned(n, one)), vec3(4.0));
                        vec3 w2 = pow(abs(turned(n, two)), vec3(4.0));
                        w1 /= w1.x + w1.y + w1.z;
                        w2 /= w2.x + w2.y + w2.z;
                        float slow = cloud(turned(place, one) * vec3(0.075, 0.05, 0.075) + vec3(0.0, -TIME * 0.02, 0.0), w1);
                        float fine = cloud(turned(place, two) * vec3(0.11, 0.055, 0.11) + vec3(slow * 0.3, TIME * 0.035, slow * 0.2), w2);
                        float body = smoothstep(0.3, 0.75, slow * 0.55 + fine * 0.45);
                        // Bright where the two come to the same height.
                        float streak = pow(1.0 - clamp(abs(fine - slow) * 3.6, 0.0, 1.0), 2.6);
                        float rim = pow(clamp(1.0 - abs(dot(normalize(NORMAL), VIEW)), 0.0, 1.0), 2.5);
                        float line = pow(clamp(edge, 0.0, 1.0), 3.0);
                        float beat = 0.9 + 0.1 * sin(TIME * 4.0);
                        float glow = (0.06 + body * 0.3 + streak * 0.34 + line * 0.38 + rim * 0.25) * beat + struck * (0.2 + 0.5 * streak);
                        vec3 hot = mix(colour, vec3(1.0), 0.45);
                        ALBEDO = (colour * glow + hot * (streak * 0.22 + line * 0.12)) * strength;
                        ALPHA = clamp((0.05 + body * 0.2 + streak * 0.14 + line * 0.15) * strength, 0.0, 0.6);
                    }
                    """,
            },
        };
        look.SetShaderParameter("noise", TerrainMaterials.NoiseTexture);
        return look;
    });

    // ---- the skin ------------------------------------------------------------------------------------------

    // The ways a part's crystal is cut: its six sides and its twelve edges.
    private static readonly Vector3[] Ways = [.. from x in new[] { -1, 0, 1 } from y in new[] { -1, 0, 1 } from z in new[] { -1, 0, 1 }
        where Math.Abs(x) + Math.Abs(y) + Math.Abs(z) is 1 or 2 select new Vector3(x, y, z).Normalized()];

    /// <summary>A part's crystal: how far it reaches each way, in cells, the skin's distance included.</summary>
    private sealed record Crystal(int Bone, Vector3[] Ways, float[] Reach, Vector3 Low, Vector3 High)
    {
        /// <summary>How far a point is outside its nearest face (inside: below 0), and that face's way.</summary>
        public (float Far, Vector3 Way) At(Vector3 p)
        {
            var (far, way) = (float.MinValue, 0);
            for (var i = 0; i < Ways.Length; i++)
            {
                var d = Ways[i].Dot(p) - Reach[i];
                if (d > far)
                    (far, way) = (d, i);
            }
            return (far, Ways[way]);
        }
    }

    /// <summary>
    /// The skin about all parts: each in its crystal, cut along the part's own axes, and one surface laid round them all, whose
    /// points sit on the crystals' edges and corners so that these stay sharp.
    /// </summary>
    private static Skinned? Work(List<(int Bone, Vector3[] Corners, Basis Turn)> parts)
    {
        var (low, high) = (Vector3.Inf, -Vector3.Inf);
        foreach (var corner in parts.SelectMany(p => p.Corners))
            (low, high) = (low.Min(corner), high.Max(corner));
        if (!low.IsFinite() || !high.IsFinite())
            return null;
        var cell = MathF.Max(high.X - low.X, MathF.Max(high.Y - low.Y, high.Z - low.Z)) / Cells;
        if (cell <= 0)
            return null;
        low -= Vector3.One * cell * 4;
        var (nx, ny, nz) = ((int)((high.X - low.X) / cell) + 6, (int)((high.Y - low.Y) / cell) + 6, (int)((high.Z - low.Z) / cell) + 6);
        int At(int x, int y, int z) => (z * ny + y) * nx + x;
        var count = nx * ny * nz;

        var crystals = new List<Crystal>();
        foreach (var (bone, corners, turn) in parts)
        {
            if (corners.Length == 0)
                continue;
            var axes = turn.Orthonormalized();
            var ways = Ways.Select(w => (axes * w).Normalized()).ToArray();
            var reach = new float[ways.Length];
            Array.Fill(reach, float.MinValue);
            var (from, to) = (Vector3.Inf, -Vector3.Inf);
            foreach (var corner in corners)
            {
                var c = (corner - low) / cell;
                (from, to) = (from.Min(c), to.Max(c));
                for (var i = 0; i < ways.Length; i++)
                    reach[i] = MathF.Max(reach[i], ways[i].Dot(c));
            }
            // Lamps and bolts would only make it restless; what they stand on wears its own.
            if (parts.Count > 3 && (to - from).Length() < 3)
                continue;
            for (var i = 0; i < reach.Length; i++)
                reach[i] += Off;
            crystals.Add(new Crystal(bone, ways, reach, from - Vector3.One * Off * 2, to + Vector3.One * Off * 2));
        }
        if (crystals.Count == 0)
            return null;

        var field = new float[count];
        Array.Fill(field, 3f);
        foreach (var crystal in crystals)
            for (var z = Math.Max(0, (int)crystal.Low.Z - 1); z <= Math.Min(nz - 1, (int)crystal.High.Z + 2); z++)
                for (var y = Math.Max(0, (int)crystal.Low.Y - 1); y <= Math.Min(ny - 1, (int)crystal.High.Y + 2); y++)
                    for (var x = Math.Max(0, (int)crystal.Low.X - 1); x <= Math.Min(nx - 1, (int)crystal.High.X + 2); x++)
                        field[At(x, y, z)] = MathF.Min(field[At(x, y, z)], crystal.At(new Vector3(x, y, z)).Far);
        // What cannot be reached from outside lies in the machine.
        var outside = new bool[count];
        var open = new Stack<int>();
        outside[0] = true;
        open.Push(0);
        while (open.Count > 0)
        {
            var i = open.Pop();
            var (x, y, z) = (i % nx, i / nx % ny, i / (nx * ny));
            foreach (var (dx, dy, dz) in (ReadOnlySpan<(int, int, int)>)[(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)])
            {
                var (u, v, w) = (x + dx, y + dy, z + dz);
                if (u < 0 || v < 0 || w < 0 || u >= nx || v >= ny || w >= nz || outside[At(u, v, w)] || field[At(u, v, w)] <= 0)
                    continue;
                outside[At(u, v, w)] = true;
                open.Push(At(u, v, w));
            }
        }
        for (var i = 0; i < count; i++)
            if (!outside[i])
                field[i] = MathF.Min(field[i], -0.01f);

        (float Far, Vector3 Way) Nearest(Vector3 p)
        {
            var best = (Far: float.MaxValue, Way: Vector3.Up);
            foreach (var crystal in crystals)
                if (p.X >= crystal.Low.X && p.Y >= crystal.Low.Y && p.Z >= crystal.Low.Z && p.X <= crystal.High.X && p.Y <= crystal.High.Y && p.Z <= crystal.High.Z
                    && crystal.At(p) is var here && here.Far < best.Far)
                    best = here;
            return best;
        }

        // Where the surface cuts the grid's lines, and which face it is there.
        var strides = new[] { 1, nx, nx * ny };
        Vector3[] along = [Vector3.Right, Vector3.Up, Vector3.Back];
        var cuts = new Dictionary<int, (Vector3 At, Vector3 Way)>();
        for (var z = 1; z < nz - 1; z++)
            for (var y = 1; y < ny - 1; y++)
                for (var x = 1; x < nx - 1; x++)
                    for (var axis = 0; axis < 3; axis++)
                    {
                        var i = At(x, y, z);
                        if (field[i] < 0 == field[i + strides[axis]] < 0)
                            continue;
                        var corner = new Vector3(x, y, z);
                        var (inner, outer) = field[i] < 0 ? (0f, 1f) : (1f, 0f);
                        for (var step = 0; step < 8; step++)
                        {
                            var middle = (inner + outer) / 2;
                            (inner, outer) = Nearest(corner + along[axis] * middle).Far < 0 ? (middle, outer) : (inner, middle);
                        }
                        var at = corner + along[axis] * (inner + outer) / 2;
                        cuts[i * 3 + axis] = (at, Nearest(at).Way);
                    }

        // One point in each cell the surface goes through, where the faces that cut it meet.
        var places = new Dictionary<int, (Vector3 At, float Edge, int[] Bones, float[] Weights)>();
        for (var z = 1; z < nz - 2; z++)
            for (var y = 1; y < ny - 2; y++)
                for (var x = 1; x < nx - 2; x++)
                {
                    var i = At(x, y, z);
                    var met = new List<(Vector3 At, Vector3 Way)>();
                    for (var axis = 0; axis < 3; axis++)
                        for (var side = 0; side < 4; side++)
                            if (cuts.TryGetValue((i + (side & 1) * strides[(axis + 1) % 3] + (side >> 1) * strides[(axis + 2) % 3]) * 3 + axis, out var cut))
                                met.Add(cut);
                    if (met.Count == 0)
                        continue;
                    var middle = met.Aggregate(Vector3.Zero, (sum, m) => sum + m.At) / met.Count;
                    var (a, b, c, by) = (new Vector3(0.05f, 0, 0), new Vector3(0, 0.05f, 0), new Vector3(0, 0, 0.05f), Vector3.Zero);
                    var bend = 1f;
                    foreach (var (at, way) in met)
                    {
                        (a, b, c) = (a + way * way.X, b + way * way.Y, c + way * way.Z);
                        by += way * way.Dot(at - middle);
                        bend = MathF.Min(bend, way.Dot(met[0].Way));
                    }
                    var point = middle + new Basis(a, b, c).Inverse() * by;
                    var corner = new Vector3(x, y, z);
                    point = point.Clamp(corner - Vector3.One * 0.1f, corner + Vector3.One * 1.1f);
                    var (bones, weights) = Pull(point);
                    places[i] = (point, bend < 0.95f ? 1 : 0, bones, weights);
                }

        // The nearer a part, the more the point goes with it.
        (int[] Bones, float[] Weights) Pull(Vector3 p)
        {
            var (near, whose) = (new float[Pulls], new int[Pulls]);
            Array.Fill(near, 6f);
            Array.Fill(whose, -1);
            foreach (var crystal in crystals)
                Keep(near, whose, MathF.Max(0, crystal.At(p).Far), crystal.Bone);
            var weights = new float[Pulls];
            for (var k = 0; k < Pulls; k++)
                if (whose[k] >= 0)
                    weights[k] = 1 / MathF.Pow(near[k] - near[0] + 0.35f, 3);
            var total = weights.Sum();
            if (total <= 0)
                (weights[0], total) = (1, 1);
            return ([.. whose.Select(w => Math.Max(0, w))], [.. weights.Select(w => w / total)]);
        }

        // Every face has corners of its own, so that it stays flat in the light.
        var (points, normals, uv, uv2, allBones, allWeights, indices) = (new List<Vector3>(), new List<Vector3>(), new List<Vector2>(), new List<Vector2>(),
            new List<int>(), new List<float>(), new List<int>());
        var known = new Dictionary<(int Cell, Vector3I Way), int>();
        int Corner(int cellAt, Vector3 way)
        {
            var key = (cellAt, (Vector3I)(way * 50).Round());
            if (known.TryGetValue(key, out var index))
                return index;
            var (at, edge, bones, weights) = places[cellAt];
            var place = low + at * cell;
            points.Add(place);
            normals.Add(way);
            uv.Add(new Vector2(place.X, place.Y));
            uv2.Add(new Vector2(place.Z, edge));
            allBones.AddRange(bones);
            allWeights.AddRange(weights);
            return known[key] = points.Count - 1;
        }
        void Face(int a, int b, int c, Vector3 way)
        {
            // Godot's front is where the corners go round clockwise.
            if ((points[b] - points[a]).Cross(points[c] - points[a]).Dot(way) > 0)
                (b, c) = (c, b);
            indices.AddRange([a, b, c]);
        }
        foreach (var (line, (_, way)) in cuts)
        {
            var (i, axis) = (line / 3, line % 3);
            var (u, v) = (strides[(axis + 1) % 3], strides[(axis + 2) % 3]);
            if (!places.ContainsKey(i) || !places.ContainsKey(i - u) || !places.ContainsKey(i - u - v) || !places.ContainsKey(i - v))
                continue;
            var (p0, p1, p2, p3) = (Corner(i, way), Corner(i - u, way), Corner(i - u - v, way), Corner(i - v, way));
            // Outward is known from the line itself; a face's own way may lie flat to a sliver of it.
            var outward = along[axis] * (field[i] < 0 ? 1 : -1);
            Face(p0, p1, p2, outward);
            Face(p0, p2, p3, outward);
        }
        return points.Count == 0 ? null : new Skinned([.. points], [.. normals], [.. uv], [.. uv2], [.. allBones], [.. allWeights], [.. indices]);
    }

    private static void Keep(Span<float> near, Span<int> whose, float d, int bone)
    {
        if (d >= near[^1])
            return;
        var at = whose.IndexOf(bone);
        if (at < 0)
            at = near.Length - 1;
        else if (near[at] <= d)
            return;
        while (at > 0 && near[at - 1] > d)
        {
            (near[at], whose[at]) = (near[at - 1], whose[at - 1]);
            at--;
        }
        (near[at], whose[at]) = (d, bone);
    }
}
