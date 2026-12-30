using Godot;

namespace Machines.Game;

/// <summary>
/// The land beyond a planet's edge: hills that carry its ground on from the rim, so that no black gapes there when the
/// camera comes near a start in a corner (user 2026-12-30: "maybe we can extend the terrain there on each map"). Scenery
/// only: neither the simulation nor the heights know of it, no machine goes there and nothing is built. It begins at the
/// rim's own line, corner by corner, rises to hills over the first hundred metres or so and falls away at its far end, which
/// makes a ridge against the sky. It wears the planet's plain ground tile; painted, the ground's shader reads its maps mirrored
/// out here (<c>fold</c> in TerrainMaterials). Where the rim lies in the water the water goes on, with shores in the distance.
/// Every planet under an open sky has it; stations and platforms in space end where they end.
/// </summary>
public static class Borderland
{
    /// <summary>How far it reaches, metres: the highest camera sees some 230 m past its focus, and further into the picture's corners.</summary>
    public const float Reach = 320;

    /// <summary>How far out the grass grows; it thins out from <see cref="GrassThins"/> on.</summary>
    public const float GrassReach = 120, GrassThins = 30;

    // The cells by the rim and the longest further out, how far the outer tiles' corners may lie off the edge itself, and how
    // much of the rim's ground the land laps under.
    private const float Step = 7.5f, LongestStep = 20, Off = 0.5f, Lap = 1, LapDepth = 1.5f;

    /// <summary>Stations, platforms and the training grid, beyond which nothing lies, and roller, whose islands stand in a wide sea of the original's.</summary>
    private static readonly HashSet<string> Stations = new(StringComparer.OrdinalIgnoreCase)
        { "control", "deepspac", "guns", "home", "joust", "kidnap", "m_contrl", "midian", "roller", "sat", "space", "suicide", "tut" };

    /// <summary>The plain ground among a planet's tiles, by the picture's name; the first one it has counts. The others are cliffs, corners and borders.</summary>
    private static readonly string[] Plain = ["groun1", "grass1", "sand", "dirt", "grnd3", "grnd1"];

    /// <summary>Whether the ground goes on beyond this planet's edge; <c>MACHINES_NO_BORDERLAND=1</c> leaves it out, to compare.</summary>
    public static bool Around(string planet) => !Stations.Contains(planet) && System.Environment.GetEnvironmentVariable("MACHINES_NO_BORDERLAND") is not { Length: > 0 };

    /// <summary>
    /// The land by the planet's rim, where grass may grow, the hills behind it, and the ground's surface whose material they
    /// wear; the water beyond a rim that lies in it, with its surface, or null.
    /// </summary>
    public sealed record Land(TerrainGeometry.Part Near, TerrainGeometry.Part Far, int Surface, TerrainGeometry.Part? Sea, int SeaSurface);

    /// <summary>A point of the rim: how far along its side it lies, its height, normal and corner colour.</summary>
    private readonly record struct Mark(float At, float Height, Vector3 Normal, Color Colour);

    /// <summary>How far outside the planet a point lies, metres; 0 on it.</summary>
    public static float Beyond(float x, float z, float width, float depth)
    {
        var (dx, dz) = (Mathf.Max(Mathf.Max(-x, x - width), 0), Mathf.Max(Mathf.Max(-z, z - depth), 0));
        return Mathf.Sqrt(dx * dx + dz * dz);
    }

    /// <summary>The land round a planet from its original tiles, or null where there is none (see <see cref="Around"/>).</summary>
    public static Land? Create(Mesh terrain, string planet, float width, float depth)
    {
        if (!Around(planet))
            return null;

        // Some planets' tiles end a little past the size they are said to have.
        var end = terrain.GetAabb().End;
        (width, depth) = (Mathf.Abs(end.X - width) is > Off and < 4 ? end.X : width, Mathf.Abs(end.Z - depth) is > Off and < 4 ? end.Z : depth);

        // The rim's own line on the four sides (z = 0, z = depth, x = 0, x = width), the plain ground's tile, and the water at the rim.
        var sides = Enumerable.Range(0, 4).Select(_ => new SortedDictionary<int, Mark>()).ToArray();
        var (best, bestRank) = (-1, (Rank: int.MaxValue, Area: 0f));
        var (sea, level) = (-1, float.MinValue);
        Func<Vector3, Vector2> picture = _ => Vector2.Zero, seaPicture = picture;
        for (var s = 0; s < terrain.GetSurfaceCount(); s++)
        {
            var arrays = terrain.SurfaceGetArrays(s);
            var vertices = arrays[(int)Mesh.ArrayType.Vertex].AsVector3Array();
            var normals = arrays[(int)Mesh.ArrayType.Normal].AsVector3Array();
            var uvs = arrays[(int)Mesh.ArrayType.TexUV].AsVector2Array();
            var indices = arrays[(int)Mesh.ArrayType.Index].AsInt32Array();
            var colours = arrays[(int)Mesh.ArrayType.Color] is { VariantType: not Variant.Type.Nil } given ? given.AsColorArray() : null;
            var atRim = false;
            for (var i = 0; i < vertices.Length; i++)
            {
                var v = vertices[i];
                void Note(int side, bool there, float at)
                {
                    // Where a step stands in the rim itself the upper corner counts.
                    var key = Mathf.RoundToInt(at * 20);
                    atRim |= there;
                    if (there && (!sides[side].TryGetValue(key, out var known) || known.Height < v.Y))
                        sides[side][key] = new Mark(at, v.Y, normals[i].Y < 0 ? -normals[i] : normals[i], colours is { Length: > 0 } ? colours[i] : Colors.White);
                }
                Note(0, Mathf.Abs(v.Z) < Off, v.X);
                Note(1, Mathf.Abs(v.Z - depth) < Off, v.X);
                Note(2, Mathf.Abs(v.X) < Off, v.Z);
                Note(3, Mathf.Abs(v.X - width) < Off, v.Z);
            }

            var material = terrain.SurfaceGetMaterial(s);
            var name = Path.GetFileNameWithoutExtension(material?.GetMeta("texture", "").AsString() ?? "").ToLowerInvariant();
            if (name.StartsWith("watr") && atRim)
            {
                (sea, seaPicture) = (s, Picture(vertices, uvs, indices).Lie);
                level = vertices.Where(v => Mathf.Min(Mathf.Min(v.X, width - v.X), Mathf.Min(v.Z, depth - v.Z)) < Off).Min(v => v.Y);
                continue;
            }
            if (material is not StandardMaterial3D { Transparency: BaseMaterial3D.TransparencyEnum.Disabled, AlbedoTexture: not null })
                continue;
            // The plainest tile, lit by its corner colours if the planet has such; of several like it the commonest.
            var plain = Array.FindIndex(Plain, p => name == p + "_b");
            var (lie, area) = Picture(vertices, uvs, indices);
            var rank = (Rank: (plain < 0 ? Plain.Length : plain) * 2 + (colours is { Length: > 0 } ? 0 : 1), Area: area);
            if (area > 0 && (rank.Rank < bestRank.Rank || (rank.Rank == bestRank.Rank && rank.Area > bestRank.Area)))
                (best, bestRank, picture) = (s, rank, lie);
        }
        if (best < 0 || sides.Any(s => s.Count < 2))
            return null;

        var rims = sides.Select(s => s.Values.ToArray()).ToArray();
        // The lines across and along: an even grid, and one through every corner of the rim, or its steps left holes.
        var (across, along) = (Lines(width, rims[0], rims[1]), Lines(depth, rims[2], rims[3]));
        var ground = new Ground(rims, width, depth, level);
        var (near, far) = (new Builder(ground, picture), new Builder(ground, picture));
        var water = sea >= 0 ? new Builder(ground, seaPicture, level) : null;
        for (var z = 0; z + 1 < along.Length; z++)
        {
            for (var x = 0; x + 1 < across.Length; x++)
            {
                var middle = new Vector2(across[x] + across[x + 1], along[z] + along[z + 1]) / 2;
                var beyond = Beyond(middle.X, middle.Y, width, depth);
                if (beyond <= 0)
                    continue;
                var (a, b) = (new Vector2(across[x], along[z]), new Vector2(across[x + 1], along[z]));
                var (c, d) = (new Vector2(across[x + 1], along[z + 1]), new Vector2(across[x], along[z + 1]));
                // Ground deep under the water is not seen, nor water under the ground.
                var heights = water is null ? null : new[] { a, b, c, d }.Select(p => ground.At(p).Height).ToArray();
                if (heights is null || heights.Max() > level - 1)
                    (beyond < GrassReach ? near : far).Cell(a, b, c, d);
                if (heights is not null && heights.Min() < level)
                    water!.Cell(a, b, c, d);
            }
        }
        // A strip lapping under the rim, so that no crack shows light between the two.
        foreach (var (a, b) in across.Zip(across.Skip(1)).Where(p => p.First >= 0 && p.Second <= width))
        {
            near.LapUnder(new Vector2(a, 0), new Vector2(b, 0), new Vector2(0, 1));
            near.LapUnder(new Vector2(b, depth), new Vector2(a, depth), new Vector2(0, -1));
        }
        foreach (var (a, b) in along.Zip(along.Skip(1)).Where(p => p.First >= 0 && p.Second <= depth))
        {
            near.LapUnder(new Vector2(0, b), new Vector2(0, a), new Vector2(1, 0));
            near.LapUnder(new Vector2(width, a), new Vector2(width, b), new Vector2(-1, 0));
        }
        return new Land(near.ToPart(), far.ToPart(), best, water is { Empty: false } ? water.ToPart() : null, sea);
    }

    /// <summary>How a tile's picture lies on the ground, taken from its largest level face and carried on, and how much level ground wears it.</summary>
    private static (Func<Vector3, Vector2> Lie, float Area) Picture(Vector3[] vertices, Vector2[] uvs, int[] indices)
    {
        var (area, largest, sample) = (0f, 0f, -1);
        for (var t = 0; t + 2 < indices.Length; t += 3)
        {
            var (a, b, c) = (vertices[indices[t]], vertices[indices[t + 1]], vertices[indices[t + 2]]);
            var across = (b - a).Cross(c - a);
            if (Mathf.Abs(across.Y) < 0.9f * across.Length())
                continue;
            area += Mathf.Abs(across.Y);
            if (Mathf.Abs(across.Y) > largest)
                (largest, sample) = (Mathf.Abs(across.Y), t);
        }
        if (sample < 0)
            return (_ => Vector2.Zero, 0);
        var (i0, i1, i2) = (indices[sample], indices[sample + 1], indices[sample + 2]);
        var (p0, u0) = (vertices[i0], uvs[i0]);
        var (e1, e2) = (new Vector2(vertices[i1].X - p0.X, vertices[i1].Z - p0.Z), new Vector2(vertices[i2].X - p0.X, vertices[i2].Z - p0.Z));
        var (d1, d2, whole) = (uvs[i1] - u0, uvs[i2] - u0, e1.Cross(e2));
        return (p =>
        {
            var at = new Vector2(p.X - p0.X, p.Z - p0.Z);
            return u0 + d1 * (at.Cross(e2) / whole) + d2 * (e1.Cross(at) / whole);
        }, area);
    }

    /// <summary>The grid's lines along one side, from beyond its one end to beyond its other: evenly spaced, and through the rim's corners; further out they lie wider apart.</summary>
    private static float[] Lines(float length, params Mark[][] rims)
    {
        var count = Mathf.CeilToInt(length / Step);
        var beyond = new List<float>();
        for (var at = Step; at < Reach; at += Mathf.Min(Step * (1 + at / 100), LongestStep))
            beyond.Add(at);
        beyond.Add(Reach);
        var lines = Enumerable.Range(1, count - 1).Select(i => i * length / count).ToList();
        var corners = rims.SelectMany(r => r).Select(m => m.At).Where(a => a > 0.1f && a < length - 0.1f).ToList();
        // An even line close beside a corner's gives way to it.
        lines.RemoveAll(l => corners.Any(c => Mathf.Abs(c - l) < 1));
        var kept = new List<float>();
        foreach (var line in lines.Concat(corners).Order())
            if (kept.Count == 0 || line - kept[^1] > 0.05f)
                kept.Add(line);
        return [.. beyond.Select(b => -b).Reverse(), 0, .. kept, length, .. beyond.Select(b => length + b)];
    }

    /// <summary>
    /// The lie of the land: the rim's line, evened out the further away from it, with hills on top. Off a rim that lies in the
    /// water (at <paramref name="level"/>) it sinks to a sea bed, and the hills rise only far out, as shores and islands.
    /// </summary>
    private sealed class Ground(Mark[][] rims, float width, float depth, float level)
    {
        private Mark Rim(int side, float at)
        {
            var marks = rims[side];
            var (next, last) = (0, marks.Length);
            while (next < last)
            {
                var half = (next + last) / 2;
                if (marks[half].At >= at)
                    last = half;
                else
                    next = half + 1;
            }
            if (next == 0 || next == marks.Length)
                return next == 0 ? marks[0] : marks[^1];
            var (a, b) = (marks[next - 1], marks[next]);
            var t = Mathf.Clamp((at - a.At) / Mathf.Max(b.At - a.At, 1e-4f), 0, 1);
            return new Mark(at, Mathf.Lerp(a.Height, b.Height, t), a.Normal.Lerp(b.Normal, t).Normalized(), a.Colour.Lerp(b.Colour, t));
        }

        /// <summary>The rim at a way round the planet from its corner (0, 0), along z = 0, x = width, z = depth and x = 0.</summary>
        private Mark Round(float way)
        {
            way = Mathf.PosMod(way, 2 * (width + depth));
            if (way <= width)
                return Rim(0, way);
            if ((way -= width) <= depth)
                return Rim(3, way);
            if ((way -= depth) <= width)
                return Rim(1, width - way);
            return Rim(2, depth - (way - width));
        }

        private float Way(float x, float z)
        {
            var (cx, cz) = (Mathf.Clamp(x, 0, width), Mathf.Clamp(z, 0, depth));
            return cz <= 0 ? cx : cx >= width ? width + cz : cz >= depth ? width + depth + (width - cx) : 2 * width + depth + (depth - cz);
        }

        public (float Height, Color Colour) At(Vector2 p)
        {
            var (way, beyond) = (Way(p.X, p.Y), Borderland.Beyond(p.X, p.Y, width, depth));
            if (beyond <= 0)
                return (Round(way).Height - 0.5f * Wet(Round(way).Height), Round(way).Colour);
            // The rim's height and colour near this point, over a stretch as wide as it is far away.
            var (height, wet, colour) = (0f, 0f, new Color(0, 0, 0));
            const int samples = 9;
            for (var i = 0; i < samples; i++)
            {
                var mark = Round(way + (i / (samples - 1f) * 2 - 1) * beyond);
                height += mark.Height / samples;
                wet += Wet(mark.Height) / samples;
                colour += mark.Colour / samples;
            }
            var hills = (1 - wet) * Rise(0, 150, beyond) * (9 + 22 * TerrainGeometry.Bumps.At(p.X / 130, 0.5f, p.Y / 130))
                + wet * (Rise(90, 230, beyond) * (15 + 36 * TerrainGeometry.Bumps.At(p.X / 110, 0.5f, p.Y / 110)) - 0.5f - 8.5f * Rise(0, 12, beyond))
                + Rise(0, 30, beyond) * 1.6f * TerrainGeometry.Bumps.At(p.X / 28, 7.5f, p.Y / 28);
            // The original darkens its ground towards the rim: out here it grows light again, in broad patches, as its own
            // corner colours lie over the ground (they show in the classic look; painted ground has its light from the map).
            var patch = 0.62f + 0.4f * TerrainGeometry.Bumps.At(p.X / 70, 3.5f, p.Y / 70) + 0.15f * TerrainGeometry.Bumps.At(p.X / 21, 11.5f, p.Y / 21);
            colour = colour.Lerp(new Color(patch, patch, patch * 0.94f), Rise(0, 70, beyond));
            return (height + hills - 70 * Rise(Reach - 90, Reach, beyond), colour with { A = 1 });
        }

        /// <summary>1 for a rim at the water's level, 0 for one well above it.</summary>
        private float Wet(float height) => level > float.MinValue ? Rise(level + 6, level, height) : 0;

        public Vector3 Normal(Vector2 p)
        {
            if (Borderland.Beyond(p.X, p.Y, width, depth) <= 0)
                return Round(Way(p.X, p.Y)).Normal;
            const float d = 1.5f;
            float H(float dx, float dz) => At(p + new Vector2(dx, dz)).Height;
            return new Vector3(H(-d, 0) - H(d, 0), 2 * d, H(0, -d) - H(0, d)).Normalized();
        }

        public float Beyond(Vector3 at) => Borderland.Beyond(at.X, at.Z, width, depth);

        public static float Rise(float from, float to, float x)
        {
            var t = Mathf.Clamp((x - from) / (to - from), 0, 1);
            return t * t * (3 - 2 * t);
        }
    }

    /// <summary>Collects the cells' faces: on the ground, or all at one height, the water's.</summary>
    private sealed class Builder(Ground ground, Func<Vector3, Vector2> picture, float? level = null)
    {
        public bool Empty => _indices.Count == 0;

        private readonly Dictionary<Vector2, int> _known = [];
        private readonly List<Vector3> _vertices = [], _normals = [];
        private readonly List<Vector2> _uvs = [];
        private readonly List<Color> _colours = [];
        private readonly List<int> _indices = [];

        private int Corner(Vector2 p)
        {
            if (_known.TryGetValue(p, out var known))
                return known;
            var (height, colour) = ground.At(p);
            return _known[p] = Add(new Vector3(p.X, level ?? height, p.Y), level is null ? ground.Normal(p) : Vector3.Up, colour);
        }

        private int Add(Vector3 at, Vector3 normal, Color colour)
        {
            _vertices.Add(at);
            _normals.Add(normal);
            // The picture runs on straight at the rim and bends further out: laid straight for hundreds of metres its bands showed.
            var bend = 14 * Ground.Rise(0, 60, ground.Beyond(at));
            _uvs.Add(picture(at + new Vector3(TerrainGeometry.Bumps.At(at.X / 90, 21.5f, at.Z / 90), 0, TerrainGeometry.Bumps.At(at.X / 90, 33.5f, at.Z / 90)) * bend));
            _colours.Add(colour);
            return _vertices.Count - 1;
        }

        /// <summary>A cell by its corners, clockwise seen from above, which is Godot's front.</summary>
        public void Cell(Vector2 a, Vector2 b, Vector2 c, Vector2 d)
        {
            var (ia, ib, ic, id) = (Corner(a), Corner(b), Corner(c), Corner(d));
            _indices.AddRange([ia, ib, ic, ia, ic, id]);
        }

        public void LapUnder(Vector2 a, Vector2 b, Vector2 inward)
        {
            int Under(Vector2 p)
            {
                var (height, colour) = ground.At(p);
                return Add(new Vector3(p.X + inward.X * Lap, height - LapDepth, p.Y + inward.Y * Lap), ground.Normal(p), colour);
            }
            var (ia, ib, ic, id) = (Corner(a), Corner(b), Under(b), Under(a));
            _indices.AddRange([ia, ib, ic, ia, ic, id]);
        }

        public TerrainGeometry.Part ToPart() => new([.. _vertices], [.. _normals], null, [.. _uvs], [.. _colours], [.. _indices]);
    }
}
