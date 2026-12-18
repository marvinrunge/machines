using Godot;
using Machines.Sim.Story;

namespace Machines.Game;

// The rockfall in the canyon's middle (Machines.Sim.Story.Act1.Canyon): the ground there is a heap the planet maker raised
// (tools/planet-maker/wrackoede.py, ROCKFALL), on a 4 m grid a smooth dome of sand and rock (user 2026-12-18: "felssturz
// schöner machen"). Here it gets what a rockfall is made of: the blocks that came down from the east wall, sandstone broken
// along its beds into slabs and lumps, the largest on the heap, sunk into it and leaning as they came to rest, smaller ones
// down its flanks, a skin of rubble over the heap's smooth ground, and scree at its foot running out onto the canyon's
// floor. The blocks are the remake's rock scans (Scenery, the desert's) in the walls' own sandstone; only drawn, as the
// original's rocks are: the heap's ground is what blocks the way, and blocks and rubble lie only where machines never
// drive (World.Nav), so the way past it, its west foot and the crack in the east, stays as it was.
public partial class Game
{
    private Node3D? _act1Rockfall;

    /// <summary>The scans the blocks are made of: the desert's boulders and its stone.</summary>
    private static readonly string[] RockfallScans = ["namaqualand_boulder_02", "namaqualand_boulder_05_1", "namaqualand_boulder_05_2", "boulder_01", "stone_01"];

    /// <summary>How far from the old tower's middle no block lies, metres (its footing and its gun's swing).</summary>
    private const float RockfallTowerClear = 4.5f;

    /// <summary>The ground of the heap itself (not the canyon's floor, 1.5 to 4 m there), metres: the blocks lie on it.</summary>
    private const float RockfallHeapGround = 5.5f;

    /// <summary>The heap's foot, metres: its steep lowest stretch, where the flanks' blocks still lie.</summary>
    private const float RockfallFoot = 4.6f;

    /// <summary>The rockfall's blocks and scree, once; an empty node without the scans (not built), so it is not asked again.</summary>
    private Node3D Act1Rockfall()
    {
        var root = new Node3D { Name = "Act1Rockfall" };
        AddChild(root);
        if (HeightField.Current is not { } ground)
            return root;
        var big = RockfallScans.Select(n => Scenery.Load(n)).OfType<Scenery.Model>().ToArray();
        var small = RockfallScans.Select(n => Scenery.Load(n, small: true)).OfType<Scenery.Model>().ToArray();
        if (big.Length == 0)
            return root;
        // The blocks wear the canyon's own rock (RockfallMaterial); without its pictures they keep the scans' own.
        var bigRock = big.Select(RockfallMaterial).ToArray();
        var smallRock = small.Select(RockfallMaterial).ToArray();

        // The same heap on every run and for every peer.
        var dice = new Random(318);
        float Roll(float a, float b) => a + (b - a) * (float)dice.NextDouble();
        var middle = new Vector2(Act1.Rockfall.X, Act1.Rockfall.Y);
        var tower = new Vector2(Act1.CanyonTower.X, Act1.CanyonTower.Y);
        var placed = new List<(Vector2 At, float Size)>();

        // Whether machines never drive there, the ground under it and round it that far closed (the heap's slopes), or on
        // the heap's top by the tower, which no way leads up to: a block must not stand where one drives through it.
        bool Closed(Vector2 at, float reach)
        {
            if (at.DistanceTo(tower) < 9)
                return true;
            for (var i = 0; i < 7; i++)
            {
                var p = i == 0 ? at : at + new Vector2(Mathf.Cos(i * Mathf.Tau / 6), Mathf.Sin(i * Mathf.Tau / 6)) * reach;
                if (World.Nav.IsGround(new System.Numerics.Vector2(p.X, p.Y), false))
                    return false;
            }
            return true;
        }

        // A spot on the heap: within that share of its radius, nearer the east wall it came from, clear of the tower and of
        // the blocks already lying there, on the heap's own ground (at least that high). Near the tower the blocks are
        // smaller, so it still stands out on the heap's top, seen from the canyon's floor; the size is given back. (The
        // map's y runs south.)
        (Vector2 At, float Size)? Spot(float inner, float outer, float size, float eastward, float apart, float lowest)
        {
            for (var attempt = 0; attempt < 60; attempt++)
            {
                var angle = Roll(0, Mathf.Tau);
                var radius = Act1.RockfallRadius * Mathf.Sqrt(Roll(inner * inner, outer * outer));
                var at = middle + new Vector2(eastward, 0) + new Vector2(Mathf.Cos(angle), Mathf.Sin(angle)) * radius;
                // Between the tower and the way the trio comes up the canyon (from the south) they stay low the longer way on
                // the heap's upper part (over 9 m), where they would stand between the floor and the tower.
                var near = at.DistanceTo(tower);
                var before = at.Y - tower.Y > Mathf.Abs(at.X - tower.X) - 4 && ground.At(at.X, at.Y) > 9;
                var sized = size * Mathf.Clamp((near - 2) / (before ? 20 : 12), 0.3f, 1);
                if (near < RockfallTowerClear + sized * 0.35f || ground.At(at.X, at.Y) < lowest || !Closed(at, sized * 0.4f))
                    continue;
                if (placed.Any(p => p.At.DistanceTo(at) < apart * (p.Size + sized)))
                    continue;
                placed.Add((at, sized));
                return (at, sized);
            }
            return null;
        }

        // The largest blocks, six to eleven metres, piled on the heap's crown and its east side, standing well out of it, so
        // they make its outline rather than the ground's dome; then the flanks' blocks, sunk deeper.
        void Block(float size, float sink, float flat, Vector2 at)
        {
            var which = dice.Next(big.Length);
            root.AddChild(new MeshInstance3D
            {
                Name = "Block",
                Mesh = big[which].Mesh,
                Transform = RockfallPlacing(big[which], at, size, sink, flat, dice, ground),
                MaterialOverride = bigRock[which],
            });
        }
        for (var i = 0; i < 34; i++)
        {
            if (Spot(0, 0.8f, Roll(6f, 11f), 2, 0.3f, RockfallHeapGround) is { } spot)
                Block(spot.Size, Roll(0.1f, 0.22f), Roll(0.7f, 1.05f), spot.At);
        }
        // The flanks' blocks reach down to the heap's foot (still steep ground, closed to machines).
        for (var i = 0; i < 130; i++)
        {
            if (Spot(0.25f, 1.05f, Roll(1.8f, 4.5f), 1, 0.36f, RockfallFoot) is { } spot)
                Block(spot.Size, Roll(0.18f, 0.35f), Roll(0.55f, 0.95f), spot.At);
        }

        // The scree: stones down the flanks and spilling onto the floor at the heap's foot, thinning out away from it.
        if (small.Length > 0)
        {
            var stones = small.Select(_ => new List<Transform3D>()).ToArray();
            for (var i = 0; i < 1500 && stones.Sum(s => s.Count) < 450; i++)
            {
                var angle = Roll(0, Mathf.Tau);
                var radius = Act1.RockfallRadius * Roll(0.45f, 1.3f);
                var at = middle + new Vector2(Mathf.Cos(angle), Mathf.Sin(angle)) * radius;
                // On the heap's closed ground the stones are larger; where machines drive, none larger than a step.
                var onHeap = Closed(at, 0.3f);
                // Fewer the further out on the floor; none where the ground is too steep to hold a stone.
                if ((!onHeap && dice.NextDouble() > Mathf.Clamp(1.25f - radius / Act1.RockfallRadius, 0, 1)) || ground.Normal(at.X, at.Y).Y < 0.7f
                    || at.DistanceTo(tower) < RockfallTowerClear)
                    continue;
                var size = onHeap ? Roll(0.4f, 1.3f) : Roll(0.25f, 0.7f);
                var which = dice.Next(small.Length);
                stones[which].Add(RockfallPlacing(small[which], at, size, Roll(0.25f, 0.4f), Roll(0.55f, 0.95f), dice, ground));
            }
            for (var m = 0; m < small.Length; m++)
            {
                if (stones[m].Count == 0)
                    continue;
                var multi = new MultiMesh { TransformFormat = MultiMesh.TransformFormatEnum.Transform3D, Mesh = small[m].Mesh, InstanceCount = stones[m].Count };
                for (var i = 0; i < stones[m].Count; i++)
                    multi.SetInstanceTransform(i, stones[m][i]);
                root.AddChild(new MultiMeshInstance3D { Name = "Scree", Multimesh = multi, MaterialOverride = smallRock[m] });
            }
        }
        if (RockfallRubble(ground, middle, p => p.DistanceTo(tower) < 9 ? p.DistanceTo(tower) > 4 : !World.Nav.IsGround(new System.Numerics.Vector2(p.X, p.Y), false)) is { } rubble)
            root.AddChild(rubble);
        return root;
    }

    /// <summary>
    /// The heap's skin of rubble: on a 4 m grid the ground of the heap is a smooth dome, so a patch over it of broken
    /// stones a metre or two across, each lying a little higher or lower than its neighbours with a crease between them
    /// (cellular noise), drawn with the ground's own material, which paints by world position (TerrainMaterials): the
    /// stones' sides take the walls' sandstone as the steep ground does. Towards the heap's foot it dips under the ground,
    /// so no edge shows, and so it does where machines drive (<paramref name="closed"/> says where they do not). Only drawn:
    /// the heap is closed to machines all the same. Null without a painted ground.
    /// </summary>
    private static MeshInstance3D? RockfallRubble(HeightField ground, Vector2 middle, Func<Vector2, bool> closed)
    {
        if (TerrainMaterials.GroundMaterial is not { } material)
            return null;
        const float Step = 0.35f, Reach = 29f, Cell = 0.55f;
        var edges = new FastNoiseLite
        {
            Seed = 318,
            NoiseType = FastNoiseLite.NoiseTypeEnum.Cellular,
            Frequency = Cell,
            CellularDistanceFunction = FastNoiseLite.CellularDistanceFunctionEnum.Euclidean,
            CellularReturnType = FastNoiseLite.CellularReturnTypeEnum.Distance2Sub,
            CellularJitter = 0.9f,
        };
        var heights = new FastNoiseLite
        {
            Seed = 318,
            NoiseType = FastNoiseLite.NoiseTypeEnum.Cellular,
            Frequency = Cell,
            CellularDistanceFunction = FastNoiseLite.CellularDistanceFunctionEnum.Euclidean,
            CellularReturnType = FastNoiseLite.CellularReturnTypeEnum.CellValue,
            CellularJitter = 0.9f,
        };
        var size = Mathf.CeilToInt(2 * Reach / Step);
        var lift = new float[size + 1, size + 1];
        var tool = new SurfaceTool();
        tool.Begin(Mesh.PrimitiveType.Triangles);
        for (var r = 0; r <= size; r++)
        {
            for (var c = 0; c <= size; c++)
            {
                var p = middle + new Vector2(c * Step - Reach, r * Step - Reach);
                var under = ground.At(p.X, p.Y);
                // On the heap's own ground, fading out at its foot and towards the patch's edge.
                var shown = Mathf.SmoothStep(4.2f, 5.4f, under) * (1 - Mathf.SmoothStep(Reach - 5, Reach - 1, p.DistanceTo(middle)));
                if (shown > 0)
                {
                    var shut = 0;
                    for (var i = 0; i < 4; i++)
                        shut += closed(p + new Vector2(i < 2 ? (i == 0 ? -1.5f : 1.5f) : 0, i < 2 ? 0 : (i == 2 ? -1.5f : 1.5f))) ? 1 : 0;
                    shown *= Mathf.SmoothStep(1.5f, 4f, shut);
                }
                // A stone: higher or lower by the cell, flat on top, falling off into the crease at its rim.
                var crease = Mathf.SmoothStep(0.02f, 0.28f, edges.GetNoise2D(p.X, p.Y) + 1);
                var stone = (0.45f + 0.35f * heights.GetNoise2D(p.X, p.Y)) * crease;
                lift[c, r] = shown;
                tool.SetUV(new Vector2(p.X / ground.Width, p.Y / ground.Depth));
                tool.AddVertex(new Vector3(p.X, under + shown * (stone + 0.05f) - (1 - shown) * 0.3f - 0.1f, p.Y));
            }
        }
        for (var r = 0; r < size; r++)
        {
            for (var c = 0; c < size; c++)
            {
                if (lift[c, r] + lift[c + 1, r] + lift[c, r + 1] + lift[c + 1, r + 1] <= 0.001f)
                    continue;
                var a = r * (size + 1) + c;
                var b = a + 1;
                var d = a + size + 1;
                var e = d + 1;
                tool.AddIndex(a); tool.AddIndex(d); tool.AddIndex(b);
                tool.AddIndex(b); tool.AddIndex(d); tool.AddIndex(e);
            }
        }
        tool.GenerateNormals();
        var mesh = tool.Commit();
        mesh.SurfaceSetMaterial(0, material);
        return new MeshInstance3D { Name = "Rubble", Mesh = mesh };
    }

    /// <summary>
    /// A scan as a block of that size across lying at <paramref name="at"/>: sandstone breaks along its beds, so mostly
    /// flatter than the scan and drawn out along one side; turned at random, leaning with the ground as it came to rest
    /// and a little more; sunk by that share of its height under the lower side of the ground it covers.
    /// </summary>
    private static Transform3D RockfallPlacing(Scenery.Model model, Vector2 at, float size, float sink, float flat, Random dice, HeightField ground)
    {
        float Roll(float a, float b) => a + (b - a) * (float)dice.NextDouble();
        var bounds = model.Bounds;
        var across = size / Mathf.Max(Mathf.Max(bounds.Size.X, bounds.Size.Z), 0.01f);
        var stretch = new Vector3(across * Roll(0.8f, 1.15f), across * flat, across * Roll(0.75f, 1.1f));
        var up = ground.Normal(at.X, at.Y).Lerp(Vector3.Up, 0.3f).Normalized();
        var lean = new Basis(new Vector3(Roll(-1, 1), 0, Roll(-1, 1)).Normalized(), Mathf.DegToRad(Roll(0, 14)));
        var yaw = new Basis(Vector3.Up, Roll(0, Mathf.Tau));
        var tilt = Vector3.Up.Cross(up) is { } axis && axis.LengthSquared() > 1e-6f ? new Basis(axis.Normalized(), Vector3.Up.AngleTo(up)) : Basis.Identity;
        var basis = lean * tilt * yaw * Basis.FromScale(stretch);
        // The ground under its footprint: the block rests between the lowest and the highest of it, and sinks from there.
        float low = float.MaxValue, high = float.MinValue;
        for (var i = 0; i < 7; i++)
        {
            var p = i == 0 ? at : at + new Vector2(Mathf.Cos(i * Mathf.Tau / 6), Mathf.Sin(i * Mathf.Tau / 6)) * size * 0.45f;
            var h = ground.At(p.X, p.Y);
            low = Mathf.Min(low, h);
            high = Mathf.Max(high, h);
        }
        var height = bounds.Size.Y * stretch.Y;
        var rest = Mathf.Lerp(low, high, 0.35f) - sink * height;
        // The scan's own middle over the spot, its foot at the resting height.
        var foot = new Vector3(bounds.Position.X + bounds.Size.X / 2, bounds.Position.Y, bounds.Position.Z + bounds.Size.Z / 2);
        return new Transform3D(basis, new Vector3(at.X, rest, at.Y)) * new Transform3D(Basis.Identity, -foot);
    }

    /// <summary>
    /// A scan's material as a block of the canyon's sandstone: the walls' own rock picture (the desert's sandstone layer,
    /// tinted halfway to the original's rock colour as the ground tints it, TerrainMaterials) laid on from three sides in
    /// world metres, darker and lighter by the scan's own picture (its cracks and hollows) and bent by its normals; sand
    /// lying on what faces up. The scans' grey granite stood out as pale lumps against the red walls. Null without the pictures.
    /// </summary>
    private static ShaderMaterial? RockfallMaterial(Scenery.Model model)
    {
        if (TerrainDetail.LayerAlbedo("sandstone") is not { } rock || TerrainDetail.LayerAlbedo("sand") is not { } sand
            || model.Mesh.SurfaceGetMaterial(0) is not ShaderMaterial scan)
            return null;
        var material = new ShaderMaterial { Shader = RockfallShader.Value };
        material.SetShaderParameter("scan_albedo", scan.GetShaderParameter("albedo_tex"));
        material.SetShaderParameter("scan_normal", scan.GetShaderParameter("normal_tex"));
        material.SetShaderParameter("use_normal", scan.GetShaderParameter("use_normal"));
        material.SetShaderParameter("rock_tex", rock);
        material.SetShaderParameter("sand_tex", sand);
        if (TerrainMaterials.GroundMaterial is { } ground)
        {
            material.SetShaderParameter("light_map", ground.GetShaderParameter("light_map"));
            material.SetShaderParameter("light_size", ground.GetShaderParameter("light_size"));
        }
        var (rockColour, sandColour) = (Color.FromHtml("#846b47").SrgbToLinear(), Color.FromHtml("#c68440").SrgbToLinear());
        material.SetShaderParameter("rock_colour", new Vector3(rockColour.R, rockColour.G, rockColour.B));
        material.SetShaderParameter("sand_colour", new Vector3(sandColour.R, sandColour.G, sandColour.B));
        return material;
    }

    private static readonly Lazy<Shader> RockfallShader = new(() => new Shader { Code = """
        shader_type spatial;
        uniform sampler2D scan_albedo : source_color, hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
        uniform sampler2D scan_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
        uniform bool use_normal = false;
        uniform sampler2D rock_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
        uniform sampler2D sand_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
        uniform vec3 rock_colour = vec3(0.23, 0.15, 0.06);
        uniform vec3 sand_colour = vec3(0.56, 0.23, 0.05);
        uniform sampler2D light_map : filter_linear, hint_default_white;
        uniform vec2 light_size = vec2(1600.0);
        varying vec3 world_position;
        varying vec3 world_normal;

        void vertex() {
            world_position = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
            world_normal = normalize(mat3(MODEL_MATRIX) * NORMAL);
        }

        vec3 sides(sampler2D t, vec3 p, vec3 w) {
            return texture(t, p.zy).rgb * w.x + texture(t, p.xz).rgb * w.y + texture(t, p.xy).rgb * w.z;
        }

        void fragment() {
            vec3 n = normalize(world_normal);
            vec3 w = pow(abs(n), vec3(4.0));
            w /= w.x + w.y + w.z;
            // The walls' sandstone, six metres to a repeat (the walls' fourteen would show one flat patch on a block),
            // tinted as the ground tints it: most of the way (0.95) from its own average to the original's rock colour.
            vec3 rock = sides(rock_tex, world_position / 6.0, w);
            vec3 rock_mean = textureLod(rock_tex, vec2(0.5), 12.0).rgb;
            rock *= pow(rock_colour / max(rock_mean, vec3(0.01)), vec3(0.95));
            // The scan's own cracks and hollows, against its average.
            float scan = dot(texture(scan_albedo, UV).rgb, vec3(0.333)) / max(dot(textureLod(scan_albedo, vec2(0.5), 12.0).rgb, vec3(0.333)), 0.02);
            vec3 colour = rock * mix(1.0, clamp(scan, 0.35, 1.7), 0.6);
            // Sand blown onto what faces up, in drifts by the sand picture's own light and dark at a larger scale.
            vec3 grains = texture(sand_tex, world_position.xz / 5.0).rgb;
            vec3 sand_mean = textureLod(sand_tex, vec2(0.5), 12.0).rgb;
            float patchy = dot(texture(sand_tex, world_position.xz / 23.0).rgb, vec3(0.333)) / max(dot(sand_mean, vec3(0.333)), 0.02);
            float drift = smoothstep(0.62, 0.9, n.y) * smoothstep(0.75, 1.1, patchy + 0.25);
            colour = mix(colour, grains * pow(sand_colour / max(sand_mean, vec3(0.01)), vec3(0.95)), drift * 0.85);
            // Lit as the ground round it is: the tiles' corner colours, as the original lit its ground by them (TerrainMaterials).
            colour *= texture(light_map, world_position.xz / light_size).rgb;
            ALBEDO = colour;
            if (use_normal)
                NORMAL_MAP = texture(scan_normal, UV).rgb;
            ROUGHNESS = 0.92;
        }
        """ });
}
