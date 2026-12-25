using Godot;
using Machines.Sim.Story;
using NVector2 = System.Numerics.Vector2;

namespace Machines.Game;

// Act 2's view (Machines.Sim.Story.Act2): act 1's ground as it left it (Game.StoryAct1 draws the pod, the camp, the mast and
// the wreck), and the torn-off hull section on the plain. The hull is built here: its shell, a piece of the mothership's
// plated hull (the shape extruded along its length, its east end closed, its west end the torn break with a charred face),
// and inside it a maintenance bay of the prologue's deck kit (plating, walls, ceiling, the clamps and their panels, the
// fabrication console), dim in its emergency light, sand blown in at the break, a torn cable throwing sparks. The clamps'
// lamps say how each stands (amber blinking: waiting; dark: freed; red: updated); the blueprint blinks blue in its console
// while it lies there. And the act's cues: the morning, the break, a recruit freed, a clamp updated, the survivors, the
// blueprint, the squad's orders and a recruit lost, each heard where it happens.
public partial class Game
{
    // The hull section, its lamps flickering, the clamps' lamps by name, the blueprint's glow, the torn cable's sparks.
    private Node3D? _act2Hull;
    private readonly List<(OmniLight3D Lamp, float Energy, float Phase)> _act2Lamps = [];
    private readonly Dictionary<string, OmniLight3D> _act2ClampLamps = [];
    private OmniLight3D? _act2Blueprint;
    private MeshInstance3D? _act2BlueprintGlow;
    private double _act2SparksAt;

    /// <summary>The hull's floor: the ground the planet levels under it (wrackoede.py's HULL_BOX).</summary>
    private static float HullFloor => HeightField.Current?.At(Act2.Hull.X, Act2.Hull.Y) ?? 0;

    /// <summary>The bay's height under its ceiling, metres, as the prologue's decks have it.</summary>
    private const float BayHeight = 8;

    /// <summary>Where the torn cable hangs and sparks, in the hull's own frame (x along it from its middle, z across).</summary>
    private static readonly Vector3 TornCable = new(-9, 7.4f, -10.5f);

    /// <summary>Each frame of act 2: the hull once, then its lamps, the clamps' state, the blueprint and the sparks.</summary>
    private void FollowAct2(Machines.Sim.Story.StoryRun story)
    {
        FollowAct2Base(story);
        _act2Hull ??= Act2Hull();
        if (_act2Hull is null)
            return;
        var t = (float)_runTime;
        foreach (var (lamp, energy, phase) in _act2Lamps)
        {
            // Emergency light on failing power: steady mostly, a stutter now and then, each lamp its own.
            var stutter = Mathf.Sin(t * 1.7f + phase) > 0.93f && (int)(t * 23 + phase * 7) % 3 == 0;
            lamp.LightEnergy = stutter ? energy * 0.15f : energy * (0.9f + 0.1f * Mathf.Sin(t * 3.1f + phase));
        }
        foreach (var clamp in Act2.Clamps)
        {
            if (!_act2ClampLamps.TryGetValue(clamp.Name, out var lamp))
                continue;
            if (story.Squad.Hanging.ContainsKey(clamp.Name))
            {
                // Waiting: amber, blinking as the prologue's clamps did; faster while the survivors update it.
                var updating = story.Timers.ContainsKey(Act2.UpdateClock(clamp));
                (lamp.LightColor, lamp.LightEnergy) = (new Color(1f, 0.62f, 0.12f), (int)(t * (updating ? 6 : 1.4f)) % 2 == 0 ? 1.6f : 0.15f);
            }
            else if (story.Squad.Updated.Contains(clamp.Name))
                (lamp.LightColor, lamp.LightEnergy) = (new Color(1f, 0.1f, 0.08f), 1.4f);
            else
                lamp.LightEnergy = 0;
        }
        var lying = story.Field.Spots.ContainsKey(Act2.BlueprintSpot);
        if (_act2Blueprint is { } blue)
            blue.LightEnergy = lying ? 0.8f + 0.8f * Mathf.Max(0, Mathf.Sin(t * 4)) : 0.25f;
        if (_act2BlueprintGlow is { } glow)
            glow.Visible = lying;
        if (_runTime >= _act2SparksAt)
        {
            _act2SparksAt = _runTime + 0.9 + 1.7 * Mathf.Abs(Mathf.Sin(t * 12.9898f));
            _effects.SparkShower(_act2Hull.ToGlobal(TornCable), Vector3.Down, 10 + (int)(t * 7) % 14);
        }
    }

    // ---- the hull ---------------------------------------------------------------------------------------------

    /// <summary>
    /// The hull section: in its own frame (x along it, east; z across, south; y up from the bay's floor), its middle at
    /// Act2.Hull. Its shell 56 by 32 m and some 20 m high, sunk two metres into the sand; inside, the bay of 48 by 24 m.
    /// </summary>
    private Node3D? Act2Hull()
    {
        if (Props.Get("kit_wall") is null)
            return null;
        var hull = new Node3D { Name = "Act2Hull", Position = new Vector3(Act2.Hull.X, HullFloor, Act2.Hull.Y) };
        AddChild(hull);
        hull.AddChild(HullShell());
        BuildBay(hull);
        hull.AddChild(SandDrift());
        BuildHullDebris(hull);
        GetNodeOrNull<GroundScatter>("Terrain/GroundScatter")?.ClearUnder(new Vector2(Act2.HullMin.X - 4, Act2.HullMin.Y - 4), new Vector2(Act2.HullMax.X + 4, Act2.HullMax.Y + 4));
        GD.Print($"act 2: hull section at {hull.Position}");
        return hull;
    }

    /// <summary>
    /// The shell's outline across it (z, y), from its north foot up over its back to its south foot: flanks that bulge out
    /// above the height of a machine, as the mothership's hull does, and a broad back.
    /// </summary>
    private static readonly Vector2[] HullProfile =
    [
        new(-16, -2.5f), new(-16.6f, 2), new(-17.4f, 6), new(-18.2f, 10), new(-18, 13.5f), new(-16.5f, 16.5f), new(-13, 19),
        new(-8, 20.8f), new(-3, 21.5f), new(3, 21.5f), new(8, 20.8f), new(13, 19), new(16.5f, 16.5f), new(18, 13.5f),
        new(18.2f, 10), new(17.4f, 6), new(16.6f, 2), new(16, -2.5f),
    ];

    /// <summary>The break's opening across it (z, y), from its south foot up over its torn top to its north foot.</summary>
    private static readonly Vector2[] BreakOpening =
    [
        new(8, -2.5f), new(8, 2.5f), new(8.3f, 5.2f), new(7.4f, 7.1f), new(6.1f, 7.7f), new(4.6f, 7.2f), new(3.1f, 7.9f),
        new(1.2f, 7.4f), new(-0.6f, 7.95f), new(-2.4f, 7.3f), new(-4.1f, 7.8f), new(-5.8f, 7.0f), new(-7.3f, 7.6f),
        new(-8.4f, 5.8f), new(-8, 2.5f), new(-8, -2.5f),
    ];

    /// <summary>How far the torn west end of the shell runs at each point of its outline, along it from -28 (east positive): ragged.</summary>
    private static float TornAt(Vector2 p) =>
        -28 + 1.3f * Mathf.Sin(p.X * 1.7f + p.Y * 0.9f) + 0.9f * Mathf.Sin(p.Y * 2.3f - p.X * 0.6f) + (p.Y > 15 ? 1.6f : 0);

    /// <summary>Where the opening's own edge runs along it at a point of its outline: a little in from the torn face.</summary>
    private static float OpeningAt(Vector2 p) => -27.6f + 0.6f * Mathf.Sin(p.X * 3.1f + p.Y);

    /// <summary>How the shell lies: rolled 3 degrees to the south and its east end a little deeper in the sand.</summary>
    private static readonly Basis HullLie = new Basis(Vector3.Right, Mathf.DegToRad(3)) * new Basis(Vector3.Back, Mathf.DegToRad(-1.2f));

    /// <summary>
    /// The shell, in the mothership's own red plating: its outline drawn along it from the torn west end to the closed east
    /// end (x 28), smooth round its back, with a ridge along its back; the east end's face; and the break, a face between the
    /// outline and the opening, burnt black, with the opening's sides running 4 m in to the bay's west wall, and the frames
    /// and stringers of the hull sticking out of it, bent. Both sides drawn, so nothing of it is hollow from any side.
    /// </summary>
    private static Node3D HullShell()
    {
        var shell = new Node3D { Name = "Shell", Basis = HullLie };
        const float east = 28, inner = -24;
        var tool = new SurfaceTool();
        tool.Begin(Mesh.PrimitiveType.Triangles);
        var n = HullProfile.Length;
        var normals = new Vector3[n];
        var arc = new float[n];
        for (var i = 0; i < n; i++)
        {
            var sum = Vector2.Zero;
            if (i > 0)
            {
                sum += EdgeOut(HullProfile[i - 1], HullProfile[i]);
                arc[i] = arc[i - 1] + (HullProfile[i] - HullProfile[i - 1]).Length();
            }
            if (i < n - 1)
                sum += EdgeOut(HullProfile[i], HullProfile[i + 1]);
            var flat = sum.Normalized();
            normals[i] = new Vector3(0, flat.Y, flat.X);
        }
        static void Point(SurfaceTool to, Vector3 at, Vector3 normal, Vector2 uv)
        {
            to.SetNormal(normal);
            to.SetUV(uv);
            to.AddVertex(at);
        }
        for (var i = 0; i < n - 1; i++)
        {
            var (a, b) = (HullProfile[i], HullProfile[i + 1]);
            var (wa, wb) = (new Vector3(TornAt(a), a.Y, a.X), new Vector3(TornAt(b), b.Y, b.X));
            var (ea, eb) = (new Vector3(east, a.Y, a.X), new Vector3(east, b.Y, b.X));
            Point(tool, wa, normals[i], new Vector2(wa.X, arc[i]));
            Point(tool, ea, normals[i], new Vector2(east, arc[i]));
            Point(tool, eb, normals[i + 1], new Vector2(east, arc[i + 1]));
            Point(tool, wa, normals[i], new Vector2(wa.X, arc[i]));
            Point(tool, eb, normals[i + 1], new Vector2(east, arc[i + 1]));
            Point(tool, wb, normals[i + 1], new Vector2(wb.X, arc[i + 1]));
        }
        // The east end, closed.
        foreach (var i in Geometry2D.TriangulatePolygon(HullProfile))
            Point(tool, new Vector3(east, HullProfile[i].Y, HullProfile[i].X), Vector3.Right, new Vector2(HullProfile[i].X, HullProfile[i].Y));
        // A ridge along its back, and two housings on it.
        Box(tool, new Vector3(-20, 20.6f, -5.5f), new Vector3(19, 23.4f, 5.5f));
        Box(tool, new Vector3(-8, 23.4f, -3.5f), new Vector3(-1, 25.2f, 2.5f));
        Box(tool, new Vector3(6, 23.4f, -2), new Vector3(13, 24.6f, 3.5f));
        tool.GenerateTangents();
        shell.AddChild(new MeshInstance3D { Name = "Plating", Mesh = tool.Commit(), MaterialOverride = HullPaint(false) });

        // The break: the face round the opening, at the torn end, and the opening's sides in to the bay.
        var torn = new SurfaceTool();
        torn.Begin(Mesh.PrimitiveType.Triangles);
        var face = HullProfile.Concat(BreakOpening).ToArray();
        foreach (var index in Geometry2D.TriangulatePolygon(face))
        {
            var p = face[index];
            Point(torn, new Vector3(index < n ? TornAt(p) : OpeningAt(p), p.Y, p.X), Vector3.Left, new Vector2(p.X, p.Y));
        }
        for (var i = 0; i < BreakOpening.Length - 1; i++)
        {
            var (a, b) = (BreakOpening[i], BreakOpening[i + 1]);
            var inward = new Vector3(0, -EdgeOut(a, b).Y, -EdgeOut(a, b).X);
            foreach (var (x, p) in new[] { (OpeningAt(a), a), (inner, a), (inner, b), (OpeningAt(a), a), (inner, b), (OpeningAt(b), b) })
                Point(torn, new Vector3(x, p.Y, p.X), inward, new Vector2(x, p.Y + p.X));
        }
        // The hull's frames sticking out of the torn face, bent, here and there; and stringers, torn off at their ends.
        for (var i = 0; i < n - 1; i++)
        {
            var (a, b) = (HullProfile[i], HullProfile[i + 1]);
            var keep = Mathf.Abs(Mathf.Sin(i * 12.9898f + 4.1f));
            if (keep < 0.35f)
                continue;
            var (ia, ib) = (a - EdgeOut(a, b) * 0.4f, b - EdgeOut(a, b) * 0.4f);
            var x = Mathf.Min(TornAt(a), TornAt(b)) - 0.3f - 0.9f * keep;
            Beam(torn, new Vector3(x, ia.Y, ia.X), new Vector3(x - 0.4f * keep, ib.Y, ib.X), 0.6f);
            // Joined back to the face by a web.
            Beam(torn, new Vector3(x, (ia.Y + ib.Y) / 2, (ia.X + ib.X) / 2), new Vector3(Mathf.Max(TornAt(a), TornAt(b)) + 0.5f, (ia.Y + ib.Y) / 2, (ia.X + ib.X) / 2), 0.3f);
        }
        foreach (var i in new[] { 2, 5, 8, 11, 14 })
        {
            var p = HullProfile[i] - EdgeOut(HullProfile[i], HullProfile[i + 1]) * 0.5f;
            var reach = 2 + 2.5f * Mathf.Abs(Mathf.Sin(i * 3.7f));
            Beam(torn, new Vector3(TornAt(p) + 1, p.Y, p.X), new Vector3(TornAt(p) - reach, p.Y - 0.6f * Mathf.Sin(i), p.X + 0.4f), 0.45f);
        }
        // The ship's decks inside the hull, torn off with it: slabs sticking out of the face at the bay's ceiling and the deck
        // above, broken off unevenly; and pipes between them.
        foreach (var (y, z0, z1, reach) in new[] { (8.1f, -16.5f, -8.6f, 1.8f), (8.1f, 8.6f, 16.5f, 1.1f), (14.4f, -15f, -5f, 2.4f),
                     (14.4f, -5f, 4f, 1.2f), (14.4f, 4f, 15f, 2.0f) })
        {
            var face0 = Mathf.Min(TornAt(new Vector2(z0, y)), TornAt(new Vector2(z1, y)));
            Box(torn, new Vector3(face0 - reach, y, z0), new Vector3(face0 + 1.5f, y + 0.6f, z1));
        }
        foreach (var (y, z, reach) in new[] { (11.2f, -12f, 2.8f), (10.6f, -6.5f, 1.6f), (11.6f, 3f, 3.2f), (10.9f, 10.5f, 2.2f), (17.2f, -2f, 1.9f) })
        {
            var at = TornAt(new Vector2(z, y));
            Beam(torn, new Vector3(at + 1, y, z), new Vector3(at - reach, y - 0.25f * reach, z + 0.3f), 0.35f);
        }
        torn.GenerateTangents();
        shell.AddChild(new MeshInstance3D { Name = "Break", Mesh = torn.Commit(), MaterialOverride = HullPaint(true) });
        return shell;
    }

    /// <summary>An axis-aligned box's six faces (outward), its UVs in metres along each face.</summary>
    private static void Box(SurfaceTool tool, Vector3 min, Vector3 max)
    {
        void Face(Vector3 normal, Vector3 a, Vector3 b, Vector3 c, Vector3 d, Func<Vector3, Vector2> uv)
        {
            foreach (var p in new[] { a, b, c, a, c, d })
            {
                tool.SetNormal(normal);
                tool.SetUV(uv(p));
                tool.AddVertex(p);
            }
        }
        var (x0, y0, z0, x1, y1, z1) = (min.X, min.Y, min.Z, max.X, max.Y, max.Z);
        Face(Vector3.Up, new(x0, y1, z0), new(x1, y1, z0), new(x1, y1, z1), new(x0, y1, z1), p => new Vector2(p.X, p.Z));
        Face(Vector3.Forward, new(x0, y0, z0), new(x1, y0, z0), new(x1, y1, z0), new(x0, y1, z0), p => new Vector2(p.X, p.Y));
        Face(Vector3.Back, new(x0, y0, z1), new(x1, y0, z1), new(x1, y1, z1), new(x0, y1, z1), p => new Vector2(p.X, p.Y));
        Face(Vector3.Left, new(x0, y0, z0), new(x0, y0, z1), new(x0, y1, z1), new(x0, y1, z0), p => new Vector2(p.Z, p.Y));
        Face(Vector3.Right, new(x1, y0, z0), new(x1, y0, z1), new(x1, y1, z1), new(x1, y1, z0), p => new Vector2(p.Z, p.Y));
    }

    /// <summary>A square beam from one point to another, <paramref name="thick"/> across, its four sides.</summary>
    private static void Beam(SurfaceTool tool, Vector3 from, Vector3 to, float thick)
    {
        var along = (to - from).Normalized();
        var side = along.Cross(Mathf.Abs(along.Y) > 0.9f ? Vector3.Right : Vector3.Up).Normalized() * thick / 2;
        var up = along.Cross(side).Normalized() * thick / 2;
        var corners = new[] { side + up, side - up, -side - up, -side + up };
        var length = (to - from).Length();
        for (var k = 0; k < 4; k++)
        {
            var (c, d) = (corners[k], corners[(k + 1) % 4]);
            var normal = (c + d).Normalized();
            foreach (var (p, uv) in new[] { (from + c, new Vector2(0, k)), (to + c, new Vector2(length, k)), (to + d, new Vector2(length, k + 1)),
                         (from + c, new Vector2(0, k)), (to + d, new Vector2(length, k + 1)), (from + d, new Vector2(0, k + 1)) })
            {
                tool.SetNormal(normal);
                tool.SetUV(uv);
                tool.AddVertex(p);
            }
        }
    }

    /// <summary>The outward normal of an edge of the outline going round from the south foot over the back (z, y).</summary>
    private static Vector2 EdgeOut(Vector2 a, Vector2 b)
    {
        var d = b - a;
        return new Vector2(-d.Y, d.X).Normalized();
    }

    /// <summary>
    /// The bay inside: the deck's plating on its floor (a grate here and there), its walls of the deck kit, a ceiling at 8 m,
    /// the clamps with their machines' frames, panels and lamps, the fabrication console at the east end with the blueprint,
    /// emergency lamps along the walls, pipes, cables and a fallen ceiling panel.
    /// </summary>
    private void BuildBay(Node3D hull)
    {
        var bay = new Node3D { Name = "Bay" };
        hull.AddChild(bay);
        void Prop(string name, Vector3 at, float angle, Vector3? scale = null, Basis? tilt = null)
        {
            if (Props.Get(name) is not { } model)
                return;
            var place = Props.Place(model, at, angle, scale ?? Vector3.One);
            if (tilt is { } lean)
                place = new Transform3D(lean * place.Basis, place.Origin);
            bay.AddChild(new MeshInstance3D { Name = name, Mesh = model.Mesh, Transform = place });
        }
        // The floor: plates of 4 m, a grate at every fifth, under sand by the break (SandDrift).
        for (var x = -22; x <= 22; x += 4)
            for (var z = -10; z <= 10; z += 4)
                Prop((x * 7 + z * 3) % 5 == 0 ? "kit_floor_grate" : "kit_floor", new Vector3(x, -0.26f, z), 90);
        // The walls: the long sides, the closed east end, and the two stubs either side of the break.
        for (var x = -22; x <= 22; x += 4)
        {
            Prop(x % 12 == 2 ? "kit_wall_plain" : "kit_wall", new Vector3(x, 0, -12.5f), 90);
            Prop(x % 12 == -2 ? "kit_wall_plain" : "kit_wall", new Vector3(x, 0, 12.5f), -90);
        }
        for (var z = -10; z <= 10; z += 4)
            Prop("kit_wall", new Vector3(24.5f, 0, z), 180);
        Prop("kit_wall", new Vector3(-24.5f, 0, -10), 0);
        Prop("kit_wall", new Vector3(-24.5f, 0, 10), 0);
        // The ceiling; a beam fallen from it lies by the break.
        for (var x = -22; x <= 22; x += 4)
            for (var z = -10; z <= 10; z += 4)
                Prop("kit_ceiling", new Vector3(x, BayHeight, z), 90);

        Prop("debris_beam", new Vector3(-17, 0, -5), 70, tilt: new Basis(Vector3.Right, 0.1f));
        // Pipes and cables along the walls under the ceiling; one torn, hanging, sparking (TornCable).
        for (var x = -20; x <= 20; x += 8)
        {
            Prop("pipe_run", new Vector3(x, 5.6f, -11.7f), 90);
            Prop("pipe_run", new Vector3(x + 4, 5.6f, 11.7f), -90);
        }
        Prop("cable_hang", TornCable + new Vector3(0, -3.2f, 0.4f), 90);
        Prop("cable_hang", new Vector3(6, 4.6f, 11.4f), -90);
        // The clamps: each machine's frame against the wall behind it, its panel beside it, its lamp on top.
        foreach (var clamp in Act2.Clamps)
        {
            var angle = clamp.Facing;
            var at = Local(clamp.At);
            var back = new Vector3(clamp.Ahead.X, 0, clamp.Ahead.Y);
            Prop("clamp", at - back * 1.6f, angle);
            var panel = Local(clamp.Terminal) - back * 1.4f;
            Prop("clamp_terminal", panel, angle);
            var lamp = new OmniLight3D
            {
                Name = "ClampLamp_" + clamp.Name, LightColor = new Color(1f, 0.62f, 0.12f), LightEnergy = 0, OmniRange = 6,
                ShadowEnabled = false, Position = at - back * 1.6f + Vector3.Up * 7.2f,
            };
            bay.AddChild(lamp);
            _act2ClampLamps[clamp.Name] = lamp;
            bay.AddChild(new OmniLight3D
            {
                Name = "PanelGlow", LightColor = new Color(0.45f, 0.9f, 1f), LightEnergy = 0.5f, OmniRange = 3, ShadowEnabled = false,
                Position = panel + Vector3.Up * 1.6f + back * 0.6f,
            });
        }
        // The fabrication console at the east end, the factory's blueprint blinking blue in it.
        var console = Local(Act2.Console) + new Vector3(3.9f, 0, 0);
        Prop("core_console", console, 180);
        Prop("wall_screen", new Vector3(23.6f, 2.2f, -5), 180);
        Prop("wall_screen", new Vector3(23.6f, 2.2f, 5), 180);
        _act2Blueprint = new OmniLight3D
        {
            Name = "Blueprint", LightColor = new Color(0.3f, 0.6f, 1f), LightEnergy = 1, OmniRange = 6, ShadowEnabled = false,
            Position = console + new Vector3(-0.8f, 2.4f, 0),
        };
        bay.AddChild(_act2Blueprint);
        _act2BlueprintGlow = Glow(new Color(0.35f, 0.65f, 1f), 0.5f, 0);
        _act2BlueprintGlow.Position = console + new Vector3(-0.9f, 2.2f, 0);
        bay.AddChild(_act2BlueprintGlow);
        // Crates the bay kept, and a rack of parts.
        Prop("crate_large", new Vector3(18, 0, -9), 95);
        Prop("crate_small", new Vector3(20.5f, 0, -9.5f), 80);
        Prop("crate_large", new Vector3(-6, 0, 9.4f), -88);
        Prop("weapon_rack", new Vector3(12, 0, 11.6f), -90);
        // The emergency lamps along the walls, red, and one white strip still alive by the console.
        foreach (var (x, z, angle) in new[] { (-18, -11.8f, 90f), (-4, -11.8f, 90f), (10, -11.8f, 90f), (-11, 11.8f, -90f), (3, 11.8f, -90f), (17, 11.8f, -90f) })
        {
            Prop("lamp_emergency", new Vector3(x, 6.2f, z), angle);
            var lamp = new OmniLight3D
            {
                Name = "EmergencyLamp", LightColor = new Color(1f, 0.22f, 0.12f), LightEnergy = 1.6f, OmniRange = 13, OmniAttenuation = 1.2f,
                ShadowEnabled = false, Position = new Vector3(x, 6.0f, z - Mathf.Sign(z) * 0.8f),
            };
            bay.AddChild(lamp);
            _act2Lamps.Add((lamp, 1.6f, x * 0.37f + z));
        }
        var strip = new OmniLight3D
        {
            Name = "WorkLamp", LightColor = new Color(0.85f, 0.92f, 1f), LightEnergy = 1.4f, OmniRange = 14, ShadowEnabled = true,
            Position = new Vector3(19, BayHeight - 0.6f, 0),
        };
        bay.AddChild(strip);
        _act2Lamps.Add((strip, 1.4f, 2.1f));
        // Inside the shell the sky's light does not reach: the ambient light is the bay's own, dim and red (a probe over the
        // bay sets it), and a haze of fine sand hangs in it, which the lamps and the day at the break light.
        bay.AddChild(new ReflectionProbe
        {
            Name = "BayLight", Size = new Vector3(48, BayHeight + 1, 24), Position = new Vector3(0, BayHeight / 2, 0), Interior = true,
            AmbientMode = ReflectionProbe.AmbientModeEnum.Color, AmbientColor = new Color(0.11f, 0.07f, 0.065f), AmbientColorEnergy = 1,
            BlendDistance = 3, UpdateMode = ReflectionProbe.UpdateModeEnum.Once,
        });
        bay.AddChild(new FogVolume
        {
            Name = "BayDust", Size = new Vector3(46, BayHeight, 22), Position = new Vector3(1, BayHeight / 2, 0),
            Material = new FogMaterial { Density = 0.035f, Albedo = new Color(0.7f, 0.55f, 0.42f), EdgeFade = 0.3f },
        });
        // The daylight's glow in at the break, so the bay is not black there.
        bay.AddChild(new OmniLight3D
        {
            Name = "BreakLight", LightColor = new Color(1f, 0.82f, 0.6f), LightEnergy = 1.2f, OmniRange = 18, ShadowEnabled = false,
            Position = new Vector3(-21, 4, 0),
        });
    }

    /// <summary>A place on the planet in the hull's own frame.</summary>
    private static Vector3 Local(NVector2 at) => new(at.X - Act2.Hull.X, 0, at.Y - Act2.Hull.Y);

    /// <summary>
    /// The sand blown in at the break: a drift over the floor from outside the torn end some 14 m in, highest in the
    /// opening, and banks along the walls, sloping down into the ground outside.
    /// </summary>
    private static MeshInstance3D SandDrift()
    {
        const float x0 = -34, x1 = -14, z0 = -12, z1 = 12, step = 1;
        var tool = new SurfaceTool();
        tool.Begin(Mesh.PrimitiveType.Triangles);
        float H(float x, float z)
        {
            var drift = 0.6f * Mathf.Exp(-Mathf.Pow((x + 26) / 4.5f, 2)) * (1 - Mathf.Pow(Mathf.Abs(z) / 12.5f, 3));
            var bank = 0.45f * Mathf.Exp(-Mathf.Pow((12 - Mathf.Abs(z)) / 1.4f, 2)) * Mathf.Clamp((x1 - x) / 6, 0, 1) * (x > -24 ? 1 : 0);
            var ripple = 0.04f * Mathf.Sin(x * 1.3f + z * 0.4f) * Mathf.Sin(z * 0.9f);
            var fade = Mathf.Clamp((x - x0) / 5, 0, 1) * Mathf.Clamp((x1 - x) / 4, 0, 1);
            // Into the ground and under the floor's plates where it thins out.
            return (drift + bank + ripple + 0.12f) * fade - 0.1f;
        }
        Vector3 P(float x, float z) => new(x, H(x, z), z);
        Vector3 N(float x, float z) => new Vector3(H(x - 0.5f, z) - H(x + 0.5f, z), 1, H(x, z - 0.5f) - H(x, z + 0.5f)).Normalized();
        for (var x = x0; x < x1; x += step)
            for (var z = z0; z < z1; z += step)
            {
                // Outside the shell it runs only within the break's width; inside across the bay.
                if (x < -26 && Mathf.Abs(z + 0.5f) > 9)
                    continue;
                foreach (var (px, pz) in new[] { (x, z), (x + step, z), (x + step, z + step), (x, z), (x + step, z + step), (x, z + step) })
                {
                    tool.SetNormal(N(px, pz));
                    tool.SetUV(new Vector2(px, pz) / 4);
                    tool.AddVertex(P(px, pz));
                }
            }
        return new MeshInstance3D
        {
            Name = "SandDrift", Mesh = tool.Commit(), CastShadow = GeometryInstance3D.ShadowCastingSetting.Off,
            MaterialOverride = new StandardMaterial3D { AlbedoColor = new Color(0.7f, 0.47f, 0.31f), Roughness = 1 },
        };
    }

    /// <summary>Outside: torn plates and a beam in the sand before the break, cables hanging out of its top.</summary>
    private static void BuildHullDebris(Node3D hull)
    {
        void Prop(string name, Vector3 at, float angle, Vector3 scale, Basis tilt)
        {
            if (Props.Get(name) is not { } model)
                return;
            var floor = HeightField.Current?.At(Act2.Hull.X + at.X, Act2.Hull.Y + at.Z) ?? HullFloor;
            var place = Props.Place(model, at + Vector3.Up * (floor - HullFloor), angle, scale);
            hull.AddChild(new MeshInstance3D { Name = name, Mesh = model.Mesh, Transform = new Transform3D(tilt * place.Basis, place.Origin) });
        }
        Prop("debris_panel", new Vector3(-36, -0.4f, -12), 20, Vector3.One * 1.6f, new Basis(Vector3.Right, 0.35f));
        Prop("debris_panel", new Vector3(-41, -0.3f, 9), -40, Vector3.One * 1.3f, new Basis(Vector3.Forward, -0.3f));
        Prop("debris_beam", new Vector3(-33, -0.2f, 13), 75, Vector3.One * 1.4f, new Basis(Vector3.Right, 0.12f));
        Prop("debris_panel", new Vector3(12, -0.4f, -19.5f), 5, Vector3.One * 1.5f, new Basis(Vector3.Right, -0.5f));
        Prop("cable_hang", new Vector3(-27.4f, 4.6f, -3), 0, Vector3.One * 1.2f, Basis.Identity);
        Prop("cable_hang", new Vector3(-27.6f, 4.9f, 4), 0, Vector3.One * 1.1f, Basis.Identity);
    }

    /// <summary>
    /// The hull's paint: the mothership's own plating, a strip of its red panels from the wreck's texture (the prop
    /// mothership_wreck, tools/blender/mothership_wreck.py), tiled mirrored along and round the hull in metres, with its
    /// relief; a little bleached, sand and grime up from where it lies and settled on its back, soot towards the torn end.
    /// <paramref name="burnt"/>: the torn face and the frames, from the texture's machinery, burnt black.
    /// </summary>
    private static ShaderMaterial HullPaint(bool burnt)
    {
        var paint = new ShaderMaterial { Shader = HullShader.Value };
        paint.SetShaderParameter("atlas", GD.Load<Texture2D>($"{Props.Folder}/mothership_wreck_basecolor-8k.jpg"));
        paint.SetShaderParameter("relief", GD.Load<Texture2D>($"{Props.Folder}/mothership_wreck_normal-4k.jpg"));
        // The red panels (8k pixels 1240..3240 by 7450..8090), or the machinery in the texture's middle for the torn face.
        paint.SetShaderParameter("rect", burnt ? new Vector4(0.3f, 0.3f, 0.4f, 0.25f) : new Vector4(0.15137f, 0.90942f, 0.24414f, 0.078125f));
        paint.SetShaderParameter("tile", burnt ? new Vector2(14, 9) : new Vector2(15, 4.8f));
        paint.SetShaderParameter("ground", HullFloor);
        paint.SetShaderParameter("torn_x", Act2.HullMin.X);
        paint.SetShaderParameter("burnt", burnt ? 0.72f : 0f);
        return paint;
    }

    private static readonly Lazy<Shader> HullShader = new(() => new Shader
    {
        Code = """
            shader_type spatial;
            render_mode cull_disabled;
            uniform sampler2D atlas : source_color, filter_linear_mipmap_anisotropic;
            uniform sampler2D relief : hint_normal, filter_linear_mipmap_anisotropic;
            uniform vec4 rect;
            uniform vec2 tile;
            uniform float ground;
            uniform float torn_x;
            uniform float burnt;
            varying vec3 wpos;
            varying vec3 wnrm;
            float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
            float noise(vec2 p) {
                vec2 i = floor(p), f = fract(p);
                vec2 u = f * f * (3.0 - 2.0 * f);
                return mix(mix(hash(i), hash(i + vec2(1, 0)), u.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), u.x), u.y);
            }
            void vertex() {
                wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
                wnrm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
            }
            void fragment() {
                vec2 t = UV / tile;
                vec2 cell = floor(t);
                vec2 f = fract(t);
                // Mirrored at every other tile, so the strip's ends meet themselves.
                f = mix(f, 1.0 - f, mod(cell, 2.0));
                vec2 uv = rect.xy + f * rect.zw;
                vec2 g = rect.zw / tile;
                vec2 dx = dFdx(UV) * g, dy = dFdy(UV) * g;
                vec3 col = textureGrad(atlas, uv, dx, dy).rgb;
                NORMAL_MAP = textureGrad(relief, uv, dx, dy).rgb;
                float h = wpos.y - ground;
                col = mix(col, vec3(dot(col, vec3(0.333))), 0.15) * 0.9;
                float dirt = smoothstep(3.2, 0.0, h + 1.4 * noise(wpos.xz * 0.35));
                col = mix(col, vec3(0.6, 0.49, 0.36), dirt * 0.85);
                float dust = smoothstep(0.7, 0.95, wnrm.y) * (0.35 + 0.4 * noise(wpos.xz * 0.25));
                col = mix(col, vec3(0.7, 0.58, 0.42), dust);
                float soot = max(burnt, smoothstep(10.0, 0.0, wpos.x - torn_x) * (0.5 + 0.5 * noise(wpos.zy * 0.6)));
                soot *= 0.75 + 0.25 * noise(wpos.zy * 2.3 + wpos.xx);
                col = mix(col, vec3(0.04, 0.035, 0.03), soot * 0.9);
                ALBEDO = col;
                ROUGHNESS = mix(0.5, 0.95, max(max(dirt, dust), soot));
                METALLIC = 0.35 * (1.0 - max(dirt, dust));
            }
            """,
    });

    // ---- the cues ---------------------------------------------------------------------------------------------

    /// <summary>The act's own cues (before act 1's, which the act shares the ground with).</summary>
    private bool StoryCueAct2(string[] words, Vector3 at)
    {
        if (StoryCueAct2Base(words, at))
            return true;
        switch (words)
        {
            case ["act2", "morning"]:
                _hud.Story?.Announce(StoryProgress.Title(StoryOptions.Act2).Caps(), StoryProgress.Subtitle(StoryOptions.Act2), MenuTheme.Glow, 4.5f);
                return true;
            case ["hull", "break"]:
                StoryAudio.Sting("sting_dread");
                return true;
            case ["freed", var name] when Act2.ClampOf(name) is { } clamp:
                StoryAudio.Play("clamp_release", at);
                StoryAudio.Play("restart_whine", at);
                _effects.SparkShower(at + Vector3.Up * 3, Vector3.Down, 24);
                _hud.Story?.Announce(Lang.T("Recruit").Caps(), RecruitName(clamp.Kind), MenuTheme.Glow, 3);
                GD.Print($"act 2: {name} freed at {_runTime:0.0}");
                return true;
            case ["update", "on", _]:
                StoryAudio.Play("hud_glitch", at);
                return true;
            case ["update", "off", _]:
                return true;
            case ["updated", var name] when Act2.ClampOf(name) is { } clamp:
                StoryAudio.Sting("sting_alarm");
                StoryAudio.Play("restart_whine", at);
                _effects.SparkShower(at + Vector3.Up * 3, Vector3.Down, 30, new Color(1f, 0.3f, 0.2f));
                _hud.Story?.Announce(Lang.T("Lost to the update").Caps(), RecruitName(clamp.Kind), HudInk.Danger, 3);
                GD.Print($"act 2: {name} updated by the survivors at {_runTime:0.0}");
                return true;
            case ["survivors"]:
                StoryAudio.Sting("sting_dread");
                GD.Print($"act 2: the survivors' team comes at {_runTime:0.0}");
                return true;
            case ["blueprint", "factory1"]:
                StoryAudio.Play("console_chirp", at);
                StoryAudio.Sting("sting_found");
                _hud.Story?.Announce(Lang.T("Blueprint found").Caps(), Lang.T("Factory"), MenuTheme.Glow, 5f);
                GD.Print($"act 2: blueprint factory1 found at {_runTime:0.0}");
                return true;
            case ["spot", Act2.BlueprintSpot]:
                _effects.SparkShower(at + Vector3.Up * 1.6f, Vector3.Up, 12);
                return true;
            case ["kept", var find] when find.StartsWith(StorySquad.RecruitKind, StringComparison.Ordinal) || find.StartsWith(StorySquad.LostKind, StringComparison.Ordinal):
                KeepForStory(find);
                return true;
            case ["lost", var find]:
                if (World.Story is { } story && Me == story.Locator && !Watching)
                {
                    var progress = StoryProgress.Load();
                    if (progress.RemoveSalvaged(find))
                        progress.Save();
                }
                _hud.Story?.Announce(Lang.T("Recruit lost").Caps(), RecruitName(StoryParts.Plain(find)[StorySquad.RecruitKind.Length..]), HudInk.Danger, 3);
                return true;
            case ["squad", _]:
                return true;
            case ["bay", "done"]:
                StoryAudio.Play("console_chirp", at);
                return true;
            case ["act2", "pod"]:
                GD.Print($"act 2: the squad back at the pod at {_runTime:0.0}");
                return true;
        }
        return false;
    }

    /// <summary>A find the story keeps, saved by the host at once (as act 1's are).</summary>
    private void KeepForStory(string find)
    {
        if (World.Story is not { } story || Me != story.Locator || Watching)
            return;
        var progress = StoryProgress.Load();
        if (progress.AddSalvaged(find))
            progress.Save();
        SaveStorySoon();
    }

    /// <summary>A recruit's kind as the HUD and the story page name it: its chassis' name (Grunt 1, Reaper 2).</summary>
    public static string RecruitName(string kind) => HangarText.Name(kind);
}
