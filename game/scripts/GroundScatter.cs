using Godot;

namespace Machines.Game;

/// <summary>
/// What lies and grows on the ground in the remake look: tufts of grass swaying in the wind on grass and soil, and
/// pebbles and stones on rock, sand, gravel, mud and snow, each in the colours of the ground beneath it.
/// They are scattered over the terrain's triangles by what the material map has where each triangle lies
/// (<see cref="TerrainMaterials"/>), or else by the layer the ground detail gave its tile (<see cref="TerrainDetail"/>),
/// the same way every time on a planet, never on steep slopes, water, roads or metal, and drawn in 64 m pieces that
/// fade out with distance. Buildings clear the ground they stand on (<see cref="ClearUnder"/>).
/// </summary>
public partial class GroundScatter : Node3D
{
    private const float ChunkSize = 64;

    // Metres from the camera over which a tuft of grass shrinks away, and how far each tuft's own distance differs.
    private const float GrassFadeFrom = 200, GrassFadeTo = 250, GrassFadeJitter = 30;

    /// <summary>What a layer carries: grass tufts and stones per square metre.</summary>
    private static (float Grass, float Stones) Density(string layer) => layer switch
    {
        "grass" => (0.45f, 0.02f),
        "soil" => (0.12f, 0.05f),
        "sand" => (0, 0.03f),
        "laterite" => (0.03f, 0.06f),
        "rock" => (0.0f, 0.12f),
        "cliff" => (0.0f, 0.08f),
        "gravel" => (0.0f, 0.15f),
        "mud" => (0.02f, 0.05f),
        "snow" => (0.0f, 0.03f),
        _ => (0, 0),
    };

    private readonly List<MultiMeshInstance3D> _pieces = [];
    private GrassShade? _shade;

    /// <summary>
    /// The scatter for the ground's surfaces: those the ground detail sorted into layers, as their layer has it, and those
    /// painted from the material map, as the map has it where each triangle lies; null for none.
    /// </summary>
    public static GroundScatter? Create(TerrainGeometry.Part[] ground,
        IReadOnlyDictionary<int, (string Layer, Color Colour, string Texture, TerrainDetail.Picture? Picture)> surfaces,
        TerrainMaterials.Ground? painted, string planet, int seed, float width, float depth)
    {
        // Scanned stones where the planet has them (Scenery), else coarse balls; and the bushes and dead trees between.
        var scans = Scenery.Stones(planet);
        var decoration = Scenery.Decoration(planet);
        // What grows at a point of a triangle, from where it lies, its place in the tile's picture and the shade of the
        // triangle's corners: grass tufts and stones per square metre, and their colours.
        var work = new List<(int Surface, Func<Vector3, Vector2, Color, (float Grass, float Stones, Color GrassColour, Color StoneColour)> Cover)>();
        foreach (var (surface, (layer, colour, texture, picture)) in surfaces)
        {
            var (grassDensity, stoneDensity) = Density(layer);
            if (grassDensity + stoneDensity == 0 || texture.Contains("road") || texture.Contains("walk") || texture.Contains("strip"))
                continue;
            if (painted is not null)
                // On a painted planet the tiles it left (shores, tiles with see-through edges) follow its map too: by
                // their own layer they stood out as rectangles thick with stones.
                work.Add((surface, (middle, _, _) => painted.At(middle.X, middle.Z)));
            else if (picture is null)
                // The tile's corners shade its colour as they shade its picture: their shade counts as it is (linear),
                // and the colours here are sRGB.
                work.Add((surface, (_, _, shade) => (grassDensity, stoneDensity, colour * shade.LinearToSrgb(), colour * shade.LinearToSrgb() * 0.85f)));
            else
                // Each takes the colour of the picture where it stands, shaded so too; on a grass tile grass grows only
                // where the picture is green (the tutorial's tiles hold paths, pads and roots round their lawns).
                work.Add((surface, (_, uv, shade) =>
                {
                    var here = picture.At(uv);
                    var lit = here * shade.LinearToSrgb();
                    return (layer == "grass" ? grassDensity * TerrainDetail.Picture.Greenness(here) : grassDensity, stoneDensity, lit, lit * 0.85f);
                }));
        }
        foreach (var surface in painted?.Surfaces ?? new HashSet<int>())
            if (!painted!.Roads.Contains(surface))
                work.Add((surface, (middle, _, _) => painted.At(middle.X, middle.Z)));

        // Each surface is scattered on its own, side by side, with dice of its own: the same each time.
        var grassOf = new Dictionary<Vector2I, List<(Transform3D, Color)>>[work.Count];
        var stonesOf = new Dictionary<Vector2I, List<(Transform3D, Color)>>[work.Count];
        var plantsOf = new Dictionary<Vector2I, List<(Transform3D, Color)>>[work.Count, decoration.Length];
        Parallel.For(0, work.Count, w =>
        {
            var (surface, cover) = work[w];
            var random = new Random(seed + surface);
            var (grass, stones) = (grassOf[w] = [], stonesOf[w] = []);
            for (var d = 0; d < decoration.Length; d++)
                plantsOf[w, d] = [];
            var (vertices, indices, colours, uvs) = (ground[surface].Vertices, ground[surface].Indices, ground[surface].Colours, ground[surface].Uvs);
            for (var t = 0; t + 2 < indices.Length; t += 3)
            {
                var (a, b, c) = (vertices[indices[t]], vertices[indices[t + 1]], vertices[indices[t + 2]]);
                var normal = (b - a).Cross(c - a);
                var area = normal.Length() / 2;
                normal = normal.Normalized();
                if (Mathf.Abs(normal.Y) < 0.88f || area < 0.01f)
                    continue;
                if (normal.Y < 0)
                    normal = -normal;
                var shade = colours is null ? Colors.White : (colours[indices[t]] + colours[indices[t + 1]] + colours[indices[t + 2]]) / 3;
                var (ua, ub, uc) = (uvs[indices[t]], uvs[indices[t + 1]], uvs[indices[t + 2]]);
                var (ab, ac, d00, d01, d11) = (b - a, c - a, (b - a).Dot(b - a), (b - a).Dot(c - a), (c - a).Dot(c - a));
                var denominator = d00 * d11 - d01 * d01;
                // What grows at a point of the triangle, its place in the picture from its share of each corner.
                (float Grass, float Stones, Color GrassColour, Color StoneColour) Cover(Vector3 at)
                {
                    var (d20, d21) = ((at - a).Dot(ab), (at - a).Dot(ac));
                    var (v, w) = ((d11 * d20 - d01 * d21) / denominator, (d00 * d21 - d01 * d20) / denominator);
                    return cover(at, ua * (1 - v - w) + ub * v + uc * w, shade);
                }
                // The most the triangle carries anywhere on it (a big one may cross a border); each point is then kept
                // by what grows just there, so the cover thins out over the ground's soft edges instead of stopping at
                // the triangle's.
                var corners = new[] { Cover(a), Cover(b), Cover(c), Cover((a + b + c) / 3), Cover((a + b) / 2), Cover((b + c) / 2), Cover((c + a) / 2) };
                var (grassMost, stonesMost) = (corners.Max(k => k.Grass), corners.Max(k => k.Stones));
                for (var d = 0; d < decoration.Length; d++)
                {
                    var (_, perGrass, perGround) = decoration[d];
                    float Density((float Grass, float Stones, Color, Color) k) => perGrass * k.Grass + (k.Stones > 0 ? perGround : 0);
                    // What grows on grass stands in patches, each kind in its own; a clearing between has hardly any.
                    var most = corners.Max(Density) * (perGrass > 0 ? MostClump : 1);
                    var kind = d;
                    Scatter(random, a, b, c, Count(random, area * most), plantsOf[w, d], (at, r) =>
                        new Transform3D(new Basis(Vector3.Up, (float)r.NextDouble() * Mathf.Tau).Scaled(Vector3.One * (0.8f + 0.5f * (float)r.NextDouble())), at - Vector3.Up * 0.1f),
                        (at, r) => r.NextDouble() * most < Density(Cover(at)) * (perGrass > 0 ? Clump(at, kind) : 1) ? Colors.White : null);
                }
                var (grassCount, stoneCount) = (Count(random, area * grassMost), Count(random, area * stonesMost));
                if (grassCount + stoneCount == 0)
                    continue;
                Scatter(random, a, b, c, grassCount, grass, (at, r) =>
                    new Transform3D(new Basis(Vector3.Up, (float)r.NextDouble() * Mathf.Tau).Scaled(Vector3.One * (0.7f + 0.6f * (float)r.NextDouble())), at),
                    (at, r) => Cover(at) is var here && r.NextDouble() * grassMost < here.Grass ? here.GrassColour.SrgbToLinear() : null);
                Scatter(random, a, b, c, stoneCount, stones, (at, r) =>
                {
                    // Mostly pebbles, now and then a stone; lying along the ground, sunk a little into it.
                    var size = r.NextDouble() < 0.85 ? 0.12f + 0.25f * (float)r.NextDouble() : 0.4f + 0.35f * (float)r.NextDouble();
                    var up = normal;
                    var side = up.Cross(Vector3.Forward).Normalized();
                    var basis = new Basis(side, up, side.Cross(up)).Rotated(up, (float)r.NextDouble() * Mathf.Tau);
                    // A scan keeps its own shape; a ball is flattened into a pebble.
                    var shape = scans.Length > 0 ? Vector3.One * size
                        : new Vector3(size, size * (0.5f + 0.3f * (float)r.NextDouble()), size * (0.8f + 0.4f * (float)r.NextDouble()));
                    return new Transform3D(basis.Scaled(shape), at - up * size * 0.15f);
                }, (at, r) => Cover(at) is var here && r.NextDouble() * stonesMost < here.Stones ? here.StoneColour : null);
            }
        });
        var (grass, stones) = (Merge(grassOf), Merge(stonesOf));
        var plants = Enumerable.Range(0, decoration.Length).Select(d => Merge(Enumerable.Range(0, work.Count).Select(w => plantsOf[w, d]).ToArray())).ToArray();
        if (grass.Count == 0 && stones.Count == 0 && plants.All(p => p.Count == 0))
            return null;

        var scatter = new GroundScatter { Name = "GroundScatter" };
        var tuft = Tuft();
        var grassMaterial = new ShaderMaterial { Shader = GrassShader.Value };
        grassMaterial.SetShaderParameter("blades", Blades.Value);
        // Each tuft shrinks away by itself in the distance (the shader's fade_from to fade_to, give or take its own
        // GrassFadeJitter), as whole 64 m pieces popped in at once; a piece is dropped only when none of it shows.
        // The graphics quality sets how far out it grows (QualityTiers.GrassReach).
        var (fadeFrom, fadeTo) = (GrassFadeFrom * QualityTiers.GrassReach, GrassFadeTo * QualityTiers.GrassReach);
        grassMaterial.SetShaderParameter("fade_from", fadeFrom);
        grassMaterial.SetShaderParameter("fade_to", fadeTo);
        grassMaterial.SetShaderParameter("fade_jitter", GrassFadeJitter);
        var grassReach = fadeTo + GrassFadeJitter / 2 + ChunkSize * 0.75f;
        if (grass.Count > 0)
            scatter._shade = new GrassShade(grass.Values.SelectMany(items => items).Select(i => i.Item1), width, depth);
        foreach (var (chunk, items) in grass)
            scatter.AddPiece(tuft, grassMaterial, items, grassReach, shadows: false, fade: false);
        if (scans.Length > 0)
        {
            // The scans in their own pictures, taking a third of the ground's colour; each brought to a unit across first.
            // Stones cast no shadows: thousands of them, smaller than a shadow map's texel further off, flickered in and
            // out as the camera moved (the ambient occlusion darkens the ground at their feet).
            foreach (var (chunk, items) in stones)
                for (var v = 0; v < scans.Length; v++)
                {
                    var unit = scans[v].Unit;
                    scatter.AddPiece(scans[v].Mesh, null, items.Where((_, i) => i % scans.Length == v)
                        .Select(s => (new Transform3D(s.Item1.Basis.Scaled(Vector3.One * unit), s.Item1.Origin), s.Item2)).ToList(), 320, shadows: false);
                }
        }
        else
        {
            var stoneMeshes = Enumerable.Range(0, 3).Select(i => Stone(new Random(seed + i))).ToArray();
            // The rock's picture gives the grain; its own darkness is lifted out, so the stones keep the ground's colour
            // (they came out nearly black).
            var lift = 1 / TerrainDetail.LayerBrightness("rock");
            var stoneMaterial = new StandardMaterial3D
            {
                AlbedoTexture = TerrainDetail.LayerAlbedo("rock"),
                AlbedoColor = new Color(lift, lift, lift),
                Uv1Triplanar = true,
                Uv1Scale = Vector3.One * 0.7f,
                VertexColorUseAsAlbedo = true,
                VertexColorIsSrgb = true,
                Roughness = 0.9f,
            };
            foreach (var (chunk, items) in stones)
                for (var v = 0; v < stoneMeshes.Length; v++)
                    scatter.AddPiece(stoneMeshes[v], stoneMaterial, items.Where((_, i) => i % stoneMeshes.Length == v).ToList(), 320, shadows: false);
        }
        // Bushes are seen a few hundred metres off, dead trees as far as the trees.
        for (var d = 0; d < decoration.Length; d++)
        {
            var model = decoration[d].Model;
            foreach (var (chunk, items) in plants[d])
                scatter.AddPiece(model.Mesh, null, items, model.Bounds.Size.Y > 4 ? 900 : model.Bounds.Size.Y > 1.4f ? 300 : 170 * QualityTiers.GrassReach,
                    shadows: model.Bounds.Size.Y > 1.4f || QualityTiers.GrassReach >= 1);
        }
        return scatter;
    }

    private static Dictionary<Vector2I, List<(Transform3D, Color)>> Merge(Dictionary<Vector2I, List<(Transform3D, Color)>>[] parts)
    {
        var all = new Dictionary<Vector2I, List<(Transform3D, Color)>>();
        foreach (var part in parts)
        {
            foreach (var (chunk, items) in part)
            {
                if (all.TryGetValue(chunk, out var list))
                    list.AddRange(items);
                else
                    all[chunk] = items;
            }
        }
        return all;
    }

    private const float MostClump = 4.2f;

    /// <summary>How thick the undergrowth of a kind stands at a point against its mean: patches ten to twenty metres across.</summary>
    private static float Clump(Vector3 at, int kind)
    {
        var (x, z) = (at.X + kind * 37.3f, at.Z - kind * 21.7f);
        var wave = Mathf.Sin(x * 0.21f + 1.7f * Mathf.Sin(z * 0.083f)) * Mathf.Sin(z * 0.19f + 1.9f * Mathf.Sin(x * 0.071f)) + 0.35f * Mathf.Sin(x * 0.53f + z * 0.41f);
        return (MostClump - 0.12f) * Mathf.SmoothStep(0.05f, 0.95f, wave) + 0.12f;
    }

    /// <summary>About <paramref name="expected"/>: as many whole, and one more as often as the rest says.</summary>
    private static int Count(Random random, float expected) => (int)expected + (random.NextDouble() < expected - (int)expected ? 1 : 0);

    /// <summary><paramref name="count"/> random points on a triangle; those kept, with their colour, sorted into chunks.</summary>
    private static void Scatter(Random random, Vector3 a, Vector3 b, Vector3 c, int count, Dictionary<Vector2I, List<(Transform3D, Color)>> into,
        Func<Vector3, Random, Transform3D> place, Func<Vector3, Random, Color?> keep)
    {
        for (var i = 0; i < count; i++)
        {
            var (u, v) = ((float)random.NextDouble(), (float)random.NextDouble());
            if (u + v > 1)
                (u, v) = (1 - u, 1 - v);
            var at = a + (b - a) * u + (c - a) * v;
            if (keep(at, random) is not { } tint)
                continue;
            var chunk = new Vector2I(Mathf.FloorToInt(at.X / ChunkSize), Mathf.FloorToInt(at.Z / ChunkSize));
            if (!into.TryGetValue(chunk, out var list))
                into[chunk] = list = [];
            var variation = 0.85f + 0.3f * (float)random.NextDouble();
            list.Add((place(at, random), new Color(tint.R * variation, tint.G * variation, tint.B * variation)));
        }
    }

    /// <summary>
    /// One chunk's instances of a mesh, in the material given or the mesh's own, shown up to <paramref name="reach"/>
    /// metres off and faded out over the last part of that unless the material fades them itself; null for none.
    /// </summary>
    private MultiMeshInstance3D? AddPiece(Mesh mesh, Material? material, List<(Transform3D Transform, Color Colour)> items, float reach, bool shadows,
        bool fade = true)
    {
        if (items.Count == 0)
            return null;
        var multimesh = new MultiMesh
        {
            TransformFormat = MultiMesh.TransformFormatEnum.Transform3D,
            UseColors = true,
            Mesh = mesh,
            InstanceCount = items.Count,
        };
        // All instances in one go: per instance its basis rows and origin (12 floats), then its colour (4).
        var buffer = new float[items.Count * 16];
        for (var i = 0; i < items.Count; i++)
        {
            var (t, c) = (items[i].Transform, items[i].Colour);
            var o = i * 16;
            (buffer[o], buffer[o + 1], buffer[o + 2], buffer[o + 3]) = (t.Basis.Row0.X, t.Basis.Row0.Y, t.Basis.Row0.Z, t.Origin.X);
            (buffer[o + 4], buffer[o + 5], buffer[o + 6], buffer[o + 7]) = (t.Basis.Row1.X, t.Basis.Row1.Y, t.Basis.Row1.Z, t.Origin.Y);
            (buffer[o + 8], buffer[o + 9], buffer[o + 10], buffer[o + 11]) = (t.Basis.Row2.X, t.Basis.Row2.Y, t.Basis.Row2.Z, t.Origin.Z);
            (buffer[o + 12], buffer[o + 13], buffer[o + 14], buffer[o + 15]) = (c.R, c.G, c.B, c.A);
        }
        multimesh.Buffer = buffer;
        var piece = new MultiMeshInstance3D
        {
            Multimesh = multimesh,
            MaterialOverride = material,
            CastShadow = shadows ? GeometryInstance3D.ShadowCastingSetting.On : GeometryInstance3D.ShadowCastingSetting.Off,
            VisibilityRangeEnd = reach,
            VisibilityRangeEndMargin = fade ? reach * 0.15f : 0,
            VisibilityRangeFadeMode = fade ? GeometryInstance3D.VisibilityRangeFadeModeEnum.Self : GeometryInstance3D.VisibilityRangeFadeModeEnum.Disabled,
        };
        AddChild(piece);
        _pieces.Add(piece);
        return piece;
    }

    /// <summary>Takes away the grass and stones within a rectangle on the ground (a building's footprint, in metres).</summary>
    public void ClearUnder(Vector2 min, Vector2 max)
    {
        _shade?.Clear(min, max);
        foreach (var piece in _pieces)
        {
            var aabb = piece.Multimesh.GetAabb();
            if (aabb.End.X < min.X || aabb.Position.X > max.X || aabb.End.Z < min.Y || aabb.Position.Z > max.Y)
                continue;
            for (var i = 0; i < piece.Multimesh.InstanceCount; i++)
            {
                var at = piece.Multimesh.GetInstanceTransform(i).Origin;
                if (at.X >= min.X && at.X <= max.X && at.Z >= min.Y && at.Z <= max.Y)
                    piece.Multimesh.SetInstanceTransform(i, new Transform3D(Basis.FromScale(Vector3.Zero), at));
            }
        }
    }

    /// <summary>
    /// A tuft: five quads of blades, a metre wide, rising from its middle and leaning outwards like a fountain, so they
    /// show from the strategy camera above as well as from the side; white, for the instance colour to tint.
    /// </summary>
    private static Mesh Tuft()
    {
        var tool = new SurfaceTool();
        tool.Begin(Mesh.PrimitiveType.Triangles);
        for (var k = 0; k < 5; k++)
        {
            var angle = k * Mathf.Tau / 5;
            var outward = new Vector3(Mathf.Cos(angle), 0, Mathf.Sin(angle));
            var across = new Vector3(-outward.Z, 0, outward.X) * 0.5f;
            var top = outward * 0.34f + Vector3.Up * (0.5f + 0.09f * (k % 3));
            Vector3[] corners = [-across * 0.6f, across * 0.6f, across + top, -across + top];
            Vector2[] uvs = [new(0, 1), new(1, 1), new(1, 0), new(0, 0)];
            foreach (var i in new[] { 0, 1, 2, 0, 2, 3 })
            {
                tool.SetUV(uvs[i]);
                // The way the quad leans, for the shader to round the light over the tuft and over each blade.
                tool.SetNormal(outward);
                tool.SetColor(Colors.White);
                tool.AddVertex(corners[i]);
            }
        }
        return tool.Commit();
    }

    /// <summary>A pebble: a coarse ball pushed in and out at random, about a unit across.</summary>
    private static Mesh Stone(Random random)
    {
        var sphere = new SphereMesh { Radius = 0.5f, Height = 1, RadialSegments = 9, Rings = 5 };
        var arrays = sphere.GetMeshArrays();
        var vertices = arrays[(int)Mesh.ArrayType.Vertex].AsVector3Array();
        // The same direction moves the same way, so the seam stays closed.
        var bumps = new Dictionary<Vector3I, float>();
        for (var i = 0; i < vertices.Length; i++)
        {
            var key = new Vector3I(Mathf.RoundToInt(vertices[i].X * 100), Mathf.RoundToInt(vertices[i].Y * 100), Mathf.RoundToInt(vertices[i].Z * 100));
            if (!bumps.TryGetValue(key, out var bump))
                bumps[key] = bump = 0.85f + 0.25f * (float)random.NextDouble();
            vertices[i] *= bump;
        }
        arrays[(int)Mesh.ArrayType.Vertex] = vertices;
        arrays[(int)Mesh.ArrayType.Normal] = new Variant();
        arrays[(int)Mesh.ArrayType.Tangent] = new Variant();
        // White, for the instance colour to tint.
        arrays[(int)Mesh.ArrayType.Color] = Enumerable.Repeat(Colors.White, vertices.Length).ToArray();
        var tool = new SurfaceTool();
        tool.CreateFromArrays(arrays);
        // Smooth across the seams, where the sphere repeats its vertices.
        tool.Deindex();
        tool.Index();
        tool.GenerateNormals();
        return tool.Commit();
    }

    /// <summary>
    /// Blades of grass on a clear picture: in red each blade's own lightness, for the instance colour to tint, in green
    /// where across the blade a pixel lies (0 its left edge, 1 its right), in blue how far up the blade (0 the root, 1 the tip).
    /// </summary>
    private static readonly Lazy<Texture2D> Blades = new(() =>
    {
        const int size = 256;
        var image = Image.CreateEmpty(size, size, false, Image.Format.Rgba8);
        // The clear pixels carry the blades' colour, or the smaller mipmaps would mix black into the blades far away.
        image.Fill(new Color(0.85f, 0.5f, 0.5f, 0));
        var random = new Random(1999);
        for (var blade = 0; blade < 58; blade++)
        {
            var root = 4 + random.Next(size - 8);
            var height = size * (0.45f + 0.55f * (float)random.NextDouble());
            var lean = (float)(random.NextDouble() - 0.5) * size * 0.35f;
            var width = 4.4f + 3.2f * (float)random.NextDouble();
            var own = 0.75f + 0.3f * (float)random.NextDouble();
            for (var step = 0; step < height; step++)
            {
                var t = step / height;
                var x = root + lean * t * t;
                var half = width * (1 - t) * 0.5f + 0.3f;
                var y = size - 1 - step;
                for (var px = (int)(x - half); px <= (int)(x + half); px++)
                    if (px >= 0 && px < size)
                        image.SetPixel(px, y, new Color(Mathf.Min(1, own), Mathf.Clamp(0.5f + (px + 0.5f - x) / (2 * half), 0, 1), t, 1));
            }
        }
        // The smaller mipmaps keep as much of each pixel above the shader's cut (0.3) as the full picture has: plain
        // averaging thinned the blades away into the ground long before the tufts fade out.
        image.GenerateMipmaps(preserveAlphaTestCoverage: true, alphaTestThreshold: 0.3f);
        return ImageTexture.CreateFromImage(image);
    });

    /// <summary>The group machines that press the grass down are in (ActorView), and how many of them it feels at once.</summary>
    public const string Trampling = "trampling";
    private const int MostTrampling = 16;

    private static Image? _trampleImage;
    private static ImageTexture? _trample;

    /// <summary>
    /// Adds the grass's table of the machines pressing it (one texel each: x, z, reach), once, before the shader that
    /// reads it is made; returns nothing to put in the code.
    /// </summary>
    private static string EnsureTrample()
    {
        if (_trample is not null)
            return "";
        _trampleImage = Image.CreateEmpty(MostTrampling, 1, false, Image.Format.Rgbaf);
        _trample = ImageTexture.CreateFromImage(_trampleImage);
        RenderingServer.GlobalShaderParameterAdd("grass_trample", RenderingServer.GlobalShaderParameterType.Sampler2D, _trample);
        return "";
    }

    /// <summary>The machines nearest the camera that press the grass, written to its table each frame.</summary>
    private static void Trample(SceneTree tree, Vector3 camera)
    {
        if (_trample is null || _trampleImage is null)
            return;
        var near = tree.GetNodesInGroup(Trampling).OfType<ActorView>().Where(v => v.Visible)
            .OrderBy(v => v.GlobalPosition.DistanceSquaredTo(camera)).Take(MostTrampling).ToList();
        for (var i = 0; i < MostTrampling; i++)
            _trampleImage.SetPixel(i, 0, i < near.Count
                ? new Color(near[i].GlobalPosition.X, near[i].GlobalPosition.Z, Mathf.Max(1.5f, near[i].Size * 0.5f), 0)
                : new Color(0, 0, 0, 0));
        _trample.Update(_trampleImage);
    }

    public override void _Process(double delta)
    {
        if (GetViewport().GetCamera3D() is { } camera)
            Trample(GetTree(), camera.GlobalPosition);
        _shade?.Refresh();
    }

    /// <summary>
    /// Grass: the blades cut out of their picture, tinted by the instance's colour and swaying in a wind that runs across
    /// the planet; the tips move, the roots stay. Near the camera a tuft is lit as a round clump of round blades: a light
    /// and a dark side, the sun shining through when it stands behind, a sheen towards the tips and shade among the roots
    /// (user 2026-12-29: the grass looked oddly flat). Further off it goes over into the light of the ground beneath it.
    /// Machines driving through press it down and aside (<see cref="Trample"/>).
    /// </summary>
    private static readonly Lazy<Shader> GrassShader = new(() => new Shader
    {
        Code = EnsureTrample() + """
            shader_type spatial;
            render_mode cull_disabled;
            uniform sampler2D blades : filter_linear_mipmap;
            uniform float fade_from = 200.0;
            uniform float fade_to = 250.0;
            uniform float fade_jitter = 30.0;
            global uniform vec2 weather_wind;
            global uniform sampler2D grass_trample : filter_nearest;
            varying flat float dryness;
            // How much of the tuft's own light shows (1 near the camera, 0 where only the ground's is left), how much sun
            // comes through a blade, and the way across the quad's blades as the camera sees it.
            varying float round_light;
            varying float through;
            varying vec3 across;
            void vertex() {
                vec3 outward = NORMAL;
                vec3 world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
                // Far off the tuft shrinks into the ground, each a little nearer or further than its neighbours.
                vec3 root = MODEL_MATRIX[3].xyz;
                float own = fract(sin(dot(root.xz, vec2(12.9898, 78.233))) * 43758.5453) - 0.5;
                dryness = clamp(0.4 + 0.35 * sin(root.x * 0.09 + 1.6 * sin(root.z * 0.047)) + 0.5 * own, 0.0, 1.0);
                VERTEX *= 1.0 - smoothstep(fade_from, fade_to, distance(root, CAMERA_POSITION_WORLD) + own * fade_jitter);
                // Leaning with the weather's wind and swaying about it, harder as it blows.
                float strength = length(weather_wind);
                vec2 along = weather_wind / max(strength, 0.001);
                float sway = sin(TIME * (1.7 + strength * 0.15) + world.x * 0.21 + world.z * 0.17) + 0.5 * sin(TIME * 3.1 + world.z * 0.43);
                vec2 bend = along * (0.02 * strength) + vec2(0.06, 0.04) * sway * (0.6 + strength * 0.08);
                VERTEX.xz += bend * min(1.0, 0.5 + strength * 0.05) * (1.0 - UV.y);
                // Pressed down and aside by the machines near it (x, z, reach of each; none where the reach is 0).
                vec2 push = vec2(0.0);
                float pressed = 0.0;
                for (int i = 0; i < 16; i++) {
                    vec4 machine = texelFetch(grass_trample, ivec2(i, 0), 0);
                    if (machine.z <= 0.0)
                        continue;
                    vec2 away = root.xz - machine.xy;
                    float d = length(away);
                    float near = 1.0 - smoothstep(machine.z * 0.6, machine.z * 1.4, d);
                    push += away / max(d, 0.01) * near;
                    pressed = max(pressed, near);
                }
                if (pressed > 0.0) {
                    // Into the tuft's own space (turned and sized as it was set down).
                    mat3 placed = mat3(MODEL_MATRIX);
                    vec3 aside = transpose(placed) * vec3(push.x, 0.0, push.y) / dot(placed[0], placed[0]);
                    VERTEX += aside * 0.7 * (1.0 - UV.y);
                    VERTEX.y *= 1.0 - 0.6 * pressed;
                }
                round_light = 1.0 - smoothstep(35.0, 110.0, distance(root, CAMERA_POSITION_WORLD));
                // Round as a clump: outwards at its sides, up in its middle.
                NORMAL = normalize(mix(vec3(0.0, 1.0, 0.0), vec3(VERTEX.x, 0.42, VERTEX.z), round_light));
                across = normalize(mat3(VIEW_MATRIX) * mat3(MODEL_MATRIX) * vec3(-outward.z, 0.0, outward.x));
            }
            void fragment() {
                vec4 blade = texture(blades, UV);
                float up = blade.b;
                // Dark among the roots, where the blades shade one another, and light at the tips; each blade its own.
                // Near the camera the shade is deeper.
                float shade = mix(mix(0.16, 1.0, up), mix(0.08, 1.05, smoothstep(0.0, 0.9, up)), round_light);
                // Greener than the ground between them, by patches fresher or drier, and lighter towards the tips.
                vec3 tint = mix(vec3(0.80, 0.94, 0.66), vec3(1.10, 0.98, 0.70), dryness);
                ALBEDO = blade.r * blade.r * shade * COLOR.rgb * tint * mix(vec3(1.0), vec3(0.96, 1.05, 0.88), up * round_light);
                // The same from either side: seen from behind, Godot turns a normal round to face down, away from all
                // light, and the tufts showed as black specks. Each blade is rounded a little across its width.
                vec3 clump = FRONT_FACING ? NORMAL : -NORMAL;
                NORMAL = normalize(clump + across * (blade.g * 2.0 - 1.0) * 0.55 * round_light);
                through = round_light * up;
                ALPHA = blade.a;
                ALPHA_SCISSOR_THRESHOLD = 0.3;
                // Soft blade edges under MSAA (alpha to coverage), so the grass does not shimmer.
                // No ALPHA_ANTIALIASING_EDGE: with it Godot draws the blades among the see-through things, over the smoke of a
                // blast above them, and leaves them black in the picture of the screen its hot air bends (2026-12-28).
                ROUGHNESS = 0.85;
                SPECULAR = 0.2;
            }
            void light() {
                // Light wraps round the thin blades, so the side turned away is dim, not black.
                float wrap = 0.35 * round_light;
                float lit = max(0.0, (dot(NORMAL, LIGHT) + wrap) / (1.0 + wrap));
                // The sun behind the blades shines through them fresh green, most when looked at against it.
                float against = pow(max(0.0, dot(VIEW, -LIGHT)), 3.0);
                vec3 glow = vec3(0.62, 1.0, 0.40) * through * (0.12 + 0.9 * against);
                DIFFUSE_LIGHT += (lit + glow) * ATTENUATION * LIGHT_COLOR / PI;
                // The sheen of the waxy blades.
                float sheen = pow(max(0.0, dot(NORMAL, normalize(VIEW + LIGHT))), 24.0) * through * 0.1;
                SPECULAR_LIGHT += sheen * ATTENUATION * LIGHT_COLOR * SPECULAR_AMOUNT / PI;
            }
            """,
    });
}
