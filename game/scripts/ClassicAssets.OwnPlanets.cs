using Godot;

namespace Machines.Game;

/// <summary>
/// The remake's own planets (<c>data/planets/&lt;planet&gt;</c>, made by tools/planet-maker): their heights come with
/// them, and their ground is built here from those heights and a map of what ground lies where, in the pictures of
/// the original planet whose sky they borrow (<c>sky.txt</c>), so every look paints them as it paints that planet.
/// </summary>
public sealed partial class ClassicAssets
{
    /// <summary>Marks an own planet's ground mesh: it has its final shape, and the painted look takes it as it is.</summary>
    public const string OwnGroundMeta = "own_ground";

    /// <summary>The ground's grid on gentle ground, in metres; where it is steep, the heights' own (4 m).</summary>
    private const float OwnGroundSpacing = 8;

    /// <summary>How much the ground must rise across a cell (rise over run, about 11°) for the cell to be drawn finely: the rock and the dunes.</summary>
    private const float OwnDetailRise = 0.19f;

    /// <summary>The original's pictures repeat every 20 m on its tiles, and here alike.</summary>
    private const float OwnTextureRepeat = 20;

    /// <summary>What each value of materials.png stands for: the picture and its colour, as the desert's tiles have them.</summary>
    private static readonly (string Texture, float[] Diffuse)[] DesertGround =
    [
        ("models/planet/m_desert/texture4/sand_b.bmp", [0.72549f, 0.6f, 0.435294f, 1]),
        ("models/planet/m_desert/texture4/sand2_b.bmp", [0.839216f, 0.686275f, 0.552941f, 1]),
        ("models/planet/m_desert/texture4/ridge_b.bmp", [0.470588f, 0.329412f, 0.235294f, 1]),
    ];

    /// <summary>The same as the hills' tiles have them (the arena, tools/planet-maker/arena.py): grass, gravel, sand and rock.</summary>
    private static readonly (string Texture, float[] Diffuse)[] HillsGround =
    [
        ("models/planet/hilly/texture4/grnd1_b.bmp", [1, 1, 1, 1]),
        ("models/planet/hilly/texture4/mud_b.bmp", [1, 1, 1, 1]),
        ("models/planet/hilly/texture4/sand_b.bmp", [1, 1, 1, 1]),
        ("models/planet/hilly/texture4/rock_b.bmp", [1, 1, 1, 1]),
    ];

    /// <summary>
    /// The arena on Gracko and on the moon (tools/planet-maker/arena_worlds.py), in the same order. Their rock lies only in strips
    /// on the original's tiles, which would run over an own ground as stripes: it is the hills', toned to the planet's.
    /// </summary>
    private static readonly (string Texture, float[] Diffuse)[] GrackoGround =
    [
        ("models/planet/gracko/texture4/grnd2_b.bmp", [1, 1, 1, 1]),
        ("models/planet/hilly/texture4/mud_b.bmp", [0.8f, 0.7f, 0.65f, 1]),
        ("models/planet/gracko/texture4/grnd2_b.bmp", [0.86f, 0.84f, 0.82f, 1]),
        ("models/planet/hilly/texture4/rock_b.bmp", [0.75f, 0.68f, 0.7f, 1]),
    ];

    private static readonly (string Texture, float[] Diffuse)[] MoonGround =
    [
        ("models/planet/m_moon/texture4/groun1_b.bmp", [1, 1, 1, 1]),
        ("models/planet/m_moon/texture4/groun3_b.bmp", [1, 1, 1, 1]),
        // The moon's yellow sand has the grey of its neighbours in the tile's corners, which shows as a grid.
        ("models/planet/m_moon/texture4/groun1_b.bmp", [0.8f, 0.76f, 0.66f, 1]),
        ("models/planet/hilly/texture4/rock_b.bmp", [0.85f, 0.88f, 0.9f, 1]),
    ];

    /// <summary>
    /// The planets whose kinds of ground run into one another where the look shows the original's pictures as they are (the
    /// original has tiles with the border painted in; an own ground's borders would run in squares): the first kind lies
    /// everywhere, the others over it, clearer towards their edges. The painted look softens the borders itself.
    /// </summary>
    private static readonly HashSet<string> SoftBorders = new(StringComparer.OrdinalIgnoreCase) { "hilly", "gracko", "m_moon" };

    /// <summary>What an own planet's water shows, by the planet whose sky it takes; how high it lies says its <c>water.txt</c>.</summary>
    private static readonly Dictionary<string, string> OwnWaters = new(StringComparer.OrdinalIgnoreCase)
    {
        ["hilly"] = "models/planet/hilly/texture4/wat00_b.bmp",
    };

    /// <summary>
    /// Ground this far under the water is left out of an own planet's mesh, in metres: nothing shows of it, and the painted
    /// look takes ground without a tile beside it for the shore (wet sand, TerrainMaterials).
    /// </summary>
    private const float Drowned = 1;

    /// <summary>The ground of an own planet, by the planet whose sky it takes: the deserts by day and by day and night alike.</summary>
    private static readonly Dictionary<string, (string Texture, float[] Diffuse)[]> OwnGrounds = new(StringComparer.OrdinalIgnoreCase)
    {
        ["m_desert"] = DesertGround,
        ["daynight"] = DesertGround,
        ["hilly"] = HillsGround,
        ["gracko"] = GrackoGround,
        ["m_moon"] = MoonGround,
    };

    /// <summary>The folder of one of the remake's own planets, or null when the planet is the original's.</summary>
    private string? OwnPlanet(string planet)
    {
        var folder = Path.Combine(_ownPlanetFolder, planet);
        return Directory.Exists(folder) ? folder : null;
    }

    /// <summary>Whose sky (and pictures) a planet takes: an own planet names an original one in its <c>sky.txt</c>.</summary>
    private string SkyPlanet(string planet) =>
        OwnPlanet(planet) is { } folder && File.Exists(Path.Combine(folder, "sky.txt"))
            ? File.ReadAllText(Path.Combine(folder, "sky.txt")).Trim()
            : planet;

    /// <summary>An own planet's ground: a grid over its heights, one surface for each kind of ground.</summary>
    private Mesh? OwnTerrain(string planet)
    {
        if (OwnPlanet(planet) is not { } folder || PlanetHeights(planet) is not { } data
            || !OwnGrounds.TryGetValue(SkyPlanet(planet), out var grounds))
            return null;
        var start = HitchLog.Start;
        var columns = BitConverter.ToInt32(data, 0);
        var rows = BitConverter.ToInt32(data, 4);
        var spacing = BitConverter.ToSingle(data, 8);
        float Height(int x, int y) => BitConverter.ToSingle(data, 12 + 4 * (Math.Clamp(y, 0, rows - 1) * columns + Math.Clamp(x, 0, columns - 1)));

        // Heights finer than the nav grid's (2 m) make cells of twice their spacing: beside a fine cell a coarse one has
        // a corner halfway along the shared edge and no more (the fan below).
        var step = spacing < 4 ? 2 : Math.Max(1, (int)MathF.Round(OwnGroundSpacing / spacing));
        var (cellsX, cellsY) = ((columns - 1) / step, (rows - 1) / step);
        var materials = Image.LoadFromFile(Path.Combine(folder, "materials.png"));
        int Kind(int cx, int cy)
        {
            var mx = Math.Clamp(cx * materials.GetWidth() / cellsX, 0, materials.GetWidth() - 1);
            var my = Math.Clamp(cy * materials.GetHeight() / cellsY, 0, materials.GetHeight() - 1);
            return Math.Clamp((int)MathF.Round(materials.GetPixel(mx, my).R * 255), 0, grounds.Length - 1);
        }

        // A cell whose ground rises or falls steeply within it is drawn at the heights' own spacing: the painted look takes
        // steep faces from this grid rather than from the heights (TerrainGeometry), and the rock's layers are finer than
        // the coarse cells. Gentle ground keeps the coarse cells; where the two meet, the refiner mends the T-junctions.
        var water = Path.Combine(folder, "water.txt") is var waterFile && File.Exists(waterFile) && OwnWaters.ContainsKey(SkyPlanet(planet))
            ? float.Parse(File.ReadAllText(waterFile), System.Globalization.CultureInfo.InvariantCulture) : float.MinValue;
        var drowned = new bool[cellsX, cellsY];
        var wet = new bool[cellsX, cellsY];
        var detailed = new bool[cellsX, cellsY];
        for (var y = 0; y < cellsY; y++)
            for (var x = 0; x < cellsX; x++)
            {
                var (low, high) = (float.MaxValue, float.MinValue);
                for (var j = 0; j <= step; j++)
                    for (var i = 0; i <= step; i++)
                    {
                        var h = Height(x * step + i, y * step + j);
                        (low, high) = (MathF.Min(low, h), MathF.Max(high, h));
                    }
                detailed[x, y] = high - low > OwnDetailRise * step * spacing;
                (wet[x, y], drowned[x, y]) = (low < water, high < water - Drowned);
            }

        // With soft borders each kind but the first is laid over the first as clearly as it is found round a corner: over the
        // four by four cells there, the nearer ones counting more.
        var soft = GraphicsSettings.Terrain != TerrainLook.Painted && SoftBorders.Contains(SkyPlanet(planet));
        var shares = new float[(cellsX + 1) * (cellsY + 1)];
        void Shares(int kind)
        {
            Array.Clear(shares);
            ReadOnlySpan<float> weights = [1 / 8f, 3 / 8f, 3 / 8f, 1 / 8f];
            for (var y = 0; y <= cellsY; y++)
                for (var x = 0; x <= cellsX; x++)
                    for (var j = 0; j < 4; j++)
                        for (var i = 0; i < 4; i++)
                            if (Kind(Math.Clamp(x + i - 2, 0, cellsX - 1), Math.Clamp(y + j - 2, 0, cellsY - 1)) == kind)
                                shares[y * (cellsX + 1) + x] += weights[i] * weights[j];
        }
        float ShareAt(int x, int y) => shares[y * (cellsX + 1) + x];
        float Share(int hx, int hy)
        {
            var (x, y) = (Math.Min(hx / step, cellsX - 1), Math.Min(hy / step, cellsY - 1));
            var (tx, ty) = ((float)(hx - x * step) / step, (float)(hy - y * step) / step);
            return Mathf.Lerp(Mathf.Lerp(ShareAt(x, y), ShareAt(x + 1, y), tx), Mathf.Lerp(ShareAt(x, y + 1), ShareAt(x + 1, y + 1), tx), ty);
        }

        var mesh = new ArrayMesh();
        for (var kind = 0; kind < grounds.Length; kind++)
        {
            var over = soft && kind > 0;
            if (over)
                Shares(kind);
            var colours = new List<Color>();
            var used = new Dictionary<int, int>();
            var (vertices, vertexNormals, uvs, indices) = (new List<Vector3>(), new List<Vector3>(), new List<Vector2>(), new List<int>());
            // A corner of the heights' own grid, its normal from the heights around it.
            int Corner(int hx, int hy)
            {
                var id = hy * columns + hx;
                if (!used.TryGetValue(id, out var index))
                {
                    used[id] = index = vertices.Count;
                    var point = new Vector3(hx * spacing, Height(hx, hy), hy * spacing);
                    vertices.Add(point);
                    var dx = (Height(hx + 1, hy) - Height(hx - 1, hy)) / (2 * spacing);
                    var dy = (Height(hx, hy + 1) - Height(hx, hy - 1)) / (2 * spacing);
                    vertexNormals.Add(new Vector3(-dx, 1, -dy).Normalized());
                    uvs.Add(new Vector2(point.X, point.Z) / OwnTextureRepeat);
                    if (over)
                        colours.Add(new Color(1, 1, 1, Mathf.SmoothStep(0, 1, Share(hx, hy))));
                }
                return index;
            }
            // Godot's front faces wind clockwise seen from above.
            void Quad(int x0, int y0, int size)
            {
                var (a, b, c, d) = (Corner(x0, y0), Corner(x0 + size, y0), Corner(x0, y0 + size), Corner(x0 + size, y0 + size));
                indices.AddRange([a, b, c, b, d, c]);
            }
            bool Fine(int x, int y) => x >= 0 && y >= 0 && x < cellsX && y < cellsY && detailed[x, y];
            for (var y = 0; y < cellsY; y++)
                for (var x = 0; x < cellsX; x++)
                {
                    if (drowned[x, y] || (over ? ShareAt(x, y) + ShareAt(x + 1, y) + ShareAt(x, y + 1) + ShareAt(x + 1, y + 1) <= 0 : !soft && Kind(x, y) != kind))
                        continue;
                    var (x0, y0) = (x * step, y * step);
                    if (detailed[x, y])
                    {
                        for (var j = 0; j < step; j++)
                            for (var i = 0; i < step; i++)
                                Quad(x0 + i, y0 + j, 1);
                        continue;
                    }
                    var (north, east, south, west) = (Fine(x, y - 1), Fine(x + 1, y), Fine(x, y + 1), Fine(x - 1, y));
                    if (!(north || east || south || west) || step % 2 != 0)
                    {
                        Quad(x0, y0, step);
                        continue;
                    }
                    // Beside a fine cell: a fan round the cell's middle, through the fine cell's corners on the shared
                    // edge, so no corner of one lies on the edge of another (no T-junction for the refiner to mend).
                    var half = step / 2;
                    var ring = new List<int> { Corner(x0, y0) };
                    if (north) ring.Add(Corner(x0 + half, y0));
                    ring.Add(Corner(x0 + step, y0));
                    if (east) ring.Add(Corner(x0 + step, y0 + half));
                    ring.Add(Corner(x0 + step, y0 + step));
                    if (south) ring.Add(Corner(x0 + half, y0 + step));
                    ring.Add(Corner(x0, y0 + step));
                    if (west) ring.Add(Corner(x0, y0 + half));
                    var middle = Corner(x0 + half, y0 + half);
                    for (var k = 0; k < ring.Count; k++)
                        indices.AddRange([middle, ring[k], ring[(k + 1) % ring.Count]]);
                }
            if (indices.Count == 0)
                continue;
            var arrays = new Godot.Collections.Array();
            arrays.Resize((int)Mesh.ArrayType.Max);
            arrays[(int)Mesh.ArrayType.Vertex] = vertices.ToArray();
            arrays[(int)Mesh.ArrayType.Normal] = vertexNormals.ToArray();
            arrays[(int)Mesh.ArrayType.TexUV] = uvs.ToArray();
            arrays[(int)Mesh.ArrayType.Index] = indices.ToArray();
            if (over)
                arrays[(int)Mesh.ArrayType.Color] = colours.ToArray();
            var (texture, diffuse) = grounds[kind];
            if (Sharp(texture) && HdTextures.Made)
            {
                var tool = new SurfaceTool();
                tool.CreateFromArrays(arrays);
                tool.GenerateTangents();
                arrays = tool.CommitToArrays();
            }
            var material = MaterialFor(texture, diffuse);
            if (over && material is StandardMaterial3D plain)
            {
                // Laid on the very same triangles, in the order of the kinds and before anything else one sees through.
                var clear = (StandardMaterial3D)plain.Duplicate();
                (clear.VertexColorUseAsAlbedo, clear.Transparency, clear.RenderPriority) = (true, BaseMaterial3D.TransparencyEnum.Alpha, kind - 20);
                material = clear;
            }
            mesh.AddSurfaceFromArrays(Mesh.PrimitiveType.Triangles, arrays);
            mesh.SurfaceSetMaterial(mesh.GetSurfaceCount() - 1, material);
        }
        OwnWater(mesh, wet, water, step * spacing, SkyPlanet(planet));
        HitchLog.Loaded($"own ground {planet}", start);
        if (mesh.GetSurfaceCount() == 0)
            return null;
        mesh.SetMeta(OwnGroundMeta, true);
        return mesh;
    }

    /// <summary>
    /// An own planet's water: one level sheet over every cell some of whose ground lies under it, so the shore runs where the
    /// ground comes out of the water.
    /// </summary>
    private void OwnWater(ArrayMesh mesh, bool[,] wet, float level, float cell, string sky)
    {
        var (vertices, normals, uvs, indices) = (new List<Vector3>(), new List<Vector3>(), new List<Vector2>(), new List<int>());
        for (var y = 0; y < wet.GetLength(1); y++)
            for (var x = 0; x < wet.GetLength(0); x++)
            {
                if (!wet[x, y])
                    continue;
                // As far along the row as it goes.
                var end = x;
                while (end < wet.GetLength(0) && wet[end, y])
                    end++;
                var first = vertices.Count;
                foreach (var (px, py) in new[] { (x, y), (end, y), (x, y + 1), (end, y + 1) })
                {
                    vertices.Add(new Vector3(px * cell, level, py * cell));
                    normals.Add(Vector3.Up);
                    uvs.Add(new Vector2(px * cell, py * cell) / OwnTextureRepeat);
                }
                indices.AddRange([first, first + 1, first + 2, first + 1, first + 3, first + 2]);
                x = end;
            }
        if (indices.Count == 0)
            return;
        var arrays = new Godot.Collections.Array();
        arrays.Resize((int)Mesh.ArrayType.Max);
        arrays[(int)Mesh.ArrayType.Vertex] = vertices.ToArray();
        arrays[(int)Mesh.ArrayType.Normal] = normals.ToArray();
        arrays[(int)Mesh.ArrayType.TexUV] = uvs.ToArray();
        arrays[(int)Mesh.ArrayType.Index] = indices.ToArray();
        if (Sharp(OwnWaters[sky]) && HdTextures.Made)
        {
            var tool = new SurfaceTool();
            tool.CreateFromArrays(arrays);
            tool.GenerateTangents();
            arrays = tool.CommitToArrays();
        }
        mesh.AddSurfaceFromArrays(Mesh.PrimitiveType.Triangles, arrays);
        mesh.SurfaceSetMaterial(mesh.GetSurfaceCount() - 1, MaterialFor(OwnWaters[sky], [1, 1, 1, 1]));
    }
}
