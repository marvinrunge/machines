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

    /// <summary>The ground of an own planet, by the planet whose sky it takes: the deserts by day and by day and night alike.</summary>
    private static readonly Dictionary<string, (string Texture, float[] Diffuse)[]> OwnGrounds = new(StringComparer.OrdinalIgnoreCase)
    {
        ["m_desert"] = DesertGround,
        ["daynight"] = DesertGround,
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

        var step = Math.Max(1, (int)MathF.Round(OwnGroundSpacing / spacing));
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
            }

        var mesh = new ArrayMesh();
        for (var kind = 0; kind < grounds.Length; kind++)
        {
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
                    if (Kind(x, y) != kind)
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
            var (texture, diffuse) = grounds[kind];
            if (Sharp(texture) && HdTextures.Made)
            {
                var tool = new SurfaceTool();
                tool.CreateFromArrays(arrays);
                tool.GenerateTangents();
                arrays = tool.CommitToArrays();
            }
            mesh.AddSurfaceFromArrays(Mesh.PrimitiveType.Triangles, arrays);
            mesh.SurfaceSetMaterial(mesh.GetSurfaceCount() - 1, MaterialFor(texture, diffuse));
        }
        HitchLog.Loaded($"own ground {planet}", start);
        if (mesh.GetSurfaceCount() == 0)
            return null;
        mesh.SetMeta(OwnGroundMeta, true);
        return mesh;
    }
}
