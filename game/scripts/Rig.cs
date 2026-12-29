using System.Text.Json;
using Godot;

namespace Machines.Game;

/// <summary>
/// A machine as the original animates it (exported by tools/classic-export): a tree of parts, each with its rest
/// transform and mesh; the part that turns the upper body; and its locomotion: spider-leg cycles sampled from
/// the original plans, wheels with their radius, or tracks with their texture speed.
/// </summary>
public sealed class Rig
{
    public required RigNode[] Nodes { get; init; }
    /// <summary>The part that turns the weapons towards a target, or -1.</summary>
    public int UpperBody { get; init; } = -1;
    public Dictionary<string, RigAnimation> Animations { get; init; } = [];
    public RigWheels? Wheels { get; init; }
    public RigTracks? Tracks { get; init; }

    /// <summary>The same rig with other parts: more of them at the end, or changed ones in their places.</summary>
    public Rig With(RigNode[] nodes) => new()
    {
        Nodes = nodes, UpperBody = UpperBody, Animations = Animations, Wheels = Wheels, Tracks = Tracks, Idle = Idle, Working = Working,
        Weapons = Weapons, Lights = Lights, Flaps = Flaps, Faceplate = Faceplate, Eye = Eye,
    };

    // The rigs on a higher base, by the plain one.
    private static readonly System.Runtime.CompilerServices.ConditionalWeakTable<Rig, Rig> Taller = [];

    /// <summary>
    /// A tower's rig with its base (the part <c>hip</c>) drawn out <paramref name="times"/> as high and all it carries lifted by
    /// as much: the arena's towers look out over the machines before them (user 2026-12-29). The same rig where there is no base.
    /// </summary>
    public Rig OnHigherBase(float times) => Taller.GetValue(this, _ =>
    {
        var hip = Array.FindIndex(Nodes, n => n.Name == "hip");
        if (hip < 0 || Nodes[hip].Mesh is not ArrayMesh low)
            return this;
        var foot = low.GetAabb().Position.Y;
        var lift = Vector3.Up * (low.GetAabb().Size.Y * (times - 1));
        var high = new ArrayMesh();
        for (var s = 0; s < low.GetSurfaceCount(); s++)
        {
            var arrays = low.SurfaceGetArrays(s);
            arrays[(int)Mesh.ArrayType.Vertex] = arrays[(int)Mesh.ArrayType.Vertex].AsVector3Array().Select(p => p with { Y = foot + (p.Y - foot) * times }).ToArray();
            if (arrays[(int)Mesh.ArrayType.Normal].VariantType != Variant.Type.Nil)
                arrays[(int)Mesh.ArrayType.Normal] = arrays[(int)Mesh.ArrayType.Normal].AsVector3Array().Select(n => (n with { Y = n.Y / times }).Normalized()).ToArray();
            high.AddSurfaceFromArrays(low.SurfaceGetPrimitiveType(s), arrays);
            high.SurfaceSetMaterial(s, low.SurfaceGetMaterial(s));
        }
        return With(Nodes.Select((n, i) => i == hip ? n with { Mesh = high } : n.Parent == hip ? n with { Rest = n.Rest with { Origin = n.Rest.Origin + lift } } : n).ToArray());
    });

    /// <summary>What parts do by themselves all the time: rotors spin, hips bob, a weapon's ball turns.</summary>
    public RigIdle[] Idle { get; init; } = [];

    /// <summary>A building's parts while it works (MachPhysConstruction::doWorking): fans turn, arms dig.</summary>
    public RigIdle[] Working { get; init; } = [];

    /// <summary>The part of each mounted weapon that moves as it fires: it recoils, or the autocannon's barrels turn.</summary>
    public RigWeapon[] Weapons { get; init; } = [];

    /// <summary>The furthest a weapon is shown to recoil, in metres (see <see cref="HeroDonors.MostRecoil"/>).</summary>
    public float MostRecoil { get; init; } = float.MaxValue;

    /// <summary>The automatic mounts of a Wired hero that carry something and turn with it (see <see cref="HeroRig"/>).</summary>
    public RigTurret[] Turrets { get; init; } = [];

    /// <summary>The lamps of a building's interior.</summary>
    public RigLight[] Lights { get; init; } = [];

    /// <summary>
    /// An HD interior's lamps where they are seen to glow (renders/hd-parts/innen/lampen.py): they light the room in place
    /// of the original's grey lights, which hung in the air and under the floor; its coloured ones are in <see cref="LampsKept"/>.
    /// </summary>
    public RigLamp[] Lamps { get; init; } = [];

    /// <summary>The original's coloured lights that stay beside the <see cref="Lamps"/>: screens, the furnace.</summary>
    public RigLight[] LampsKept { get; init; } = [];

    /// <summary>
    /// Plates that hang on a hinge and swing by themselves (tools/tripo-hd/pod_flaps.py): each part's x axis is its
    /// hinge, its y axis (the original's) points outward, and it hangs down; see RigView.MoveFlaps.
    /// </summary>
    public int[] Flaps { get; init; } = [];

    /// <summary>The faceplate part and the point on it first person looks out from (centre front), or -1.</summary>
    public int Faceplate { get; init; } = -1;
    public Vector3 Eye { get; init; }

    public static Rig Read(JsonElement rig, Func<JsonElement, Mesh?> mesh)
    {
        var nodes = rig.GetProperty("nodes").EnumerateArray()
            .Select(n => new RigNode(n.GetProperty("parent").GetInt32(), Transform(n.GetProperty("transform")), mesh(n),
                n.TryGetProperty("name", out var name) ? name.GetString() ?? "" : ""))
            .ToArray();
        var animations = new Dictionary<string, RigAnimation>();
        if (rig.TryGetProperty("animations", out var anims))
        {
            foreach (var anim in anims.EnumerateObject())
            {
                var tracks = anim.Value.GetProperty("tracks").EnumerateArray()
                    .Select(t => new RigTrack(t.GetProperty("node").GetInt32(), t.GetProperty("samples").EnumerateArray().Select(Transform).ToArray()))
                    .ToArray();
                animations[anim.Name] = new RigAnimation(anim.Value.GetProperty("duration").GetSingle(), tracks);
            }
        }
        RigWheels? wheels = null;
        if (rig.TryGetProperty("wheels", out var w))
            wheels = new RigWheels(w.GetProperty("radius").GetSingle(),
                w.GetProperty("left").EnumerateArray().Select(e => e.GetInt32()).ToArray(),
                w.GetProperty("right").EnumerateArray().Select(e => e.GetInt32()).ToArray());
        RigTracks? tracksOf = null;
        if (rig.TryGetProperty("tracks", out var t2))
            tracksOf = new RigTracks(t2.GetProperty("repeatsPerMeter").GetSingle(), t2.GetProperty("left").GetInt32(), t2.GetProperty("right").GetInt32());
        return new Rig
        {
            Nodes = nodes,
            UpperBody = rig.GetProperty("upperBody").GetInt32(),
            Animations = animations,
            Wheels = wheels,
            Tracks = tracksOf,
            Idle = Motion(rig, "idle"),
            Working = Motion(rig, "working"),
            Weapons = rig.TryGetProperty("weapons", out var weapons)
                ? weapons.EnumerateArray().Select(w => new RigWeapon(w.GetProperty("node").GetInt32(), w.GetProperty("mounting").GetString() ?? "")).ToArray()
                : [],
            Lights = rig.TryGetProperty("lights", out var lights)
                ? lights.EnumerateArray().Select(RigLight.Read).ToArray()
                : [],
            Lamps = rig.TryGetProperty("lamps", out var lamps) ? lamps.EnumerateArray().Select(RigLamp.Read).ToArray() : [],
            LampsKept = rig.TryGetProperty("lampsKept", out var kept) ? kept.EnumerateArray().Select(RigLight.Read).ToArray() : [],
            Flaps = rig.TryGetProperty("flaps", out var flaps) ? flaps.EnumerateArray().Select(x => x.GetInt32()).ToArray() : [],
            Faceplate = rig.TryGetProperty("faceplate", out var f) ? f.GetInt32() : -1,
            Eye = rig.TryGetProperty("eye", out var e) && e.EnumerateArray().Select(x => x.GetSingle()).ToArray() is [var ex, var ey, var ez]
                ? new Vector3(ex, ez, ey)   // original z up
                : Vector3.Zero,
        };
    }

    private static RigIdle[] Motion(JsonElement rig, string name) => rig.TryGetProperty(name, out var motion)
        ? motion.EnumerateArray().Select(t => new RigIdle(t.GetProperty("duration").GetSingle(),
            new RigTrack(t.GetProperty("node").GetInt32(), t.GetProperty("samples").EnumerateArray().Select(Transform).ToArray()))).ToArray()
        : [];

    /// <summary>
    /// An original transform (x, y and z basis, then position; z up) in Godot's axes (y up). The models swap y
    /// and z (see ClassicAssets), so a transform M becomes C M C with C the swap.
    /// </summary>
    private static Transform3D Transform(JsonElement e)
    {
        var v = e.EnumerateArray().Select(x => x.GetSingle()).ToArray();
        static Vector3 Swap(float x, float y, float z) => new(x, z, y);
        var xb = Swap(v[0], v[1], v[2]);
        var yb = Swap(v[3], v[4], v[5]);
        var zb = Swap(v[6], v[7], v[8]);
        // C B C: the columns are C x, C z, C y.
        return new Transform3D(new Basis(xb, zb, yb), Swap(v[9], v[10], v[11]));
    }
}

/// <summary>A lamp of a building's interior (W4dLightData).</summary>
public sealed record RigLight(Vector3 Position, Color Colour, float Range)
{
    public static RigLight Read(JsonElement light)
    {
        float[] Numbers(string name) => light.GetProperty(name).EnumerateArray().Select(x => x.GetSingle()).ToArray();
        var (at, colour) = (Numbers("position"), Numbers("colour"));
        // Original axes, z up: y and z swap.
        return new RigLight(new Vector3(at[0], at[2], at[1]), new Color(colour[0], colour[1], colour[2]), light.GetProperty("range").GetSingle());
    }
}

/// <summary>A lamp of an HD interior: a glowing rectangle, the way it faces, and how much it gives off (area times brightness).</summary>
public sealed record RigLamp(Transform3D Place, Vector2 Size, Color Colour, float Flux, bool Shadow)
{
    public static RigLamp Read(JsonElement lamp)
    {
        float[] Numbers(string name) => lamp.GetProperty(name).EnumerateArray().Select(x => x.GetSingle()).ToArray();
        // Original axes, z up: y and z swap.
        Vector3 Swapped(string name) => Numbers(name) is [var x, var y, var z] ? new Vector3(x, z, y) : default;
        var (size, colour) = (Numbers("size"), Numbers("colour"));
        // An area light shines along its -Z, its width lies along X.
        var back = -Swapped("normal").Normalized();
        var across = Swapped("across").Normalized();
        return new RigLamp(new Transform3D(new Basis(across, back.Cross(across), back), Swapped("position")), new Vector2(size[0], size[1]),
            new Color(colour[0], colour[1], colour[2]).LinearToSrgb(), lamp.GetProperty("flux").GetSingle(), lamp.GetProperty("shadow").GetBoolean());
    }
}

public sealed record RigNode(int Parent, Transform3D Rest, Mesh? Mesh, string Name = "");

public sealed record RigTrack(int Node, Transform3D[] Samples)
{
    /// <summary>The part's transform at a point of the cycle (0 to 1), between the two nearest samples.</summary>
    public Transform3D At(float phase)
    {
        var position = Mathf.Clamp(phase, 0, 1) * (Samples.Length - 1);
        var i = Math.Min((int)position, Samples.Length - 2);
        return Samples[i].InterpolateWith(Samples[i + 1], position - i);
    }
}

public sealed record RigAnimation(float Duration, RigTrack[] Tracks);

/// <summary>A part's endless motion of its own, one period long.</summary>
public sealed record RigIdle(float Duration, RigTrack Track);

/// <summary>A mounted weapon's moving part (see <see cref="Rig.Weapons"/>) and where it is mounted: left, right or top.</summary>
public sealed record RigWeapon(int Node, string Mounting);

/// <summary>
/// An automatic mount's part: what it turns about, in its parent's terms, and how far it stands turned at rest from where the
/// upper body (or the hull) points, radians as <see cref="RigView.UpperBody"/>.
/// </summary>
public sealed record RigTurret(int Node, Machines.Sim.Combat.Mounting Mounting, Vector3 Pivot, float Yaw);

/// <summary>Wheels spin about their axle (the original's local y axis) by distance over radius.</summary>
public sealed record RigWheels(float Radius, int[] Left, int[] Right);

/// <summary>Track treads scroll their texture at the machine's speed times the repeats per metre.</summary>
public sealed record RigTracks(float RepeatsPerMeter, int Left, int Right);
