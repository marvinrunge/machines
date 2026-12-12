using Godot;

namespace Machines.Game;

/// <summary>
/// The virus's short circuit (SupportEffects.Virus.cs, RoundLooks): short yellow arcs that crackle over a box, each a jagged
/// band of light (<see cref="FxShaders.Ribbon"/>) between two points of its surface, drawn anew along other paths every
/// twentieth of a second, and a yellow light that flickers with them. Quiet, only now and then an arc; at a jolt
/// (<see cref="Jolt"/>) many at once and a flash. The box is in the parent's space: a machine's bounds, or round a bolt.
/// </summary>
public partial class VirusArcs : Node3D
{
    /// <summary>The virus's yellow, as the original lit its muzzle (Effects.MuzzleLight).</summary>
    public static readonly Color Yellow = new(1f, 0.85f, 0.12f);

    private Aabb _box;
    private float _quiet;
    private float _width;
    private OmniLight3D? _light;
    private float _lightRange;
    private readonly List<(MeshInstance3D Arc, float Until)> _arcs = [];
    private float _time, _nextFrame, _jolt = -1, _joltUntil = -1;

    /// <param name="box">Where the arcs run, in the parent's space.</param>
    /// <param name="quiet">How many arcs a second crackle while nothing jolts it.</param>
    /// <param name="lit">Whether a light flickers with them.</param>
    public static VirusArcs Over(Aabb box, float quiet, bool lit = true)
    {
        var arcs = new VirusArcs { Name = "VirusArcs", _box = box, _quiet = quiet };
        var size = Mathf.Max(box.Size.X, Mathf.Max(box.Size.Y, box.Size.Z));
        arcs._width = Mathf.Clamp(size * 0.05f, 0.06f, 0.22f);
        if (lit)
        {
            arcs._lightRange = Mathf.Clamp(size * 2.5f, 4, 14);
            arcs._light = new OmniLight3D { LightColor = Yellow, LightEnergy = 0, OmniRange = arcs._lightRange, ShadowEnabled = false, Position = box.GetCenter() };
            arcs.AddChild(arcs._light);
        }
        return arcs;
    }

    /// <summary>A jolt: for <paramref name="seconds"/> it crackles all over and flashes.</summary>
    public void Jolt(float seconds = 0.35f) => (_jolt, _joltUntil) = (_time, _time + seconds);

    /// <summary>The last spark: it jolts once more and then goes, freeing itself.</summary>
    public void Fade()
    {
        Jolt(0.3f);
        _quiet = 0;
        GetTree().CreateTimer(0.4f).Timeout += () =>
        {
            if (IsInstanceValid(this))
                QueueFree();
        };
    }

    public override void _Process(double delta)
    {
        _time += (float)delta;
        var jolting = _time < _joltUntil;
        foreach (var (arc, until) in _arcs.Where(a => a.Until <= _time).ToList())
        {
            arc.QueueFree();
            _arcs.RemoveAll(a => a.Arc == arc);
        }
        if (_time >= _nextFrame)
        {
            _nextFrame = _time + 0.05f;
            // A twentieth of a second: so many arcs it would see in that time, the fraction by chance.
            var expected = (jolting ? 70 : _quiet) * 0.05f;
            var count = (int)expected + (GD.Randf() < expected - (int)expected ? 1 : 0);
            for (var i = 0; i < count; i++)
                AddArc(jolting);
        }
        if (_light is not null)
        {
            var on = _arcs.Count > 0;
            var flash = jolting ? 1 - (_time - _jolt) / Mathf.Max(0.01f, _joltUntil - _jolt) : 0;
            _light.LightEnergy = on ? (0.6f + GD.Randf() * 0.9f) * (1 + 3 * flash) : 0;
        }
    }

    private void AddArc(bool jolting)
    {
        var from = OnSurface();
        // To another point not far off: along the hull, not across it.
        var reach = Mathf.Max(_box.Size.X, Mathf.Max(_box.Size.Y, _box.Size.Z)) * (jolting ? 0.7f : 0.45f);
        var to = OnSurface();
        for (var tries = 0; tries < 4 && from.DistanceTo(to) > reach; tries++)
            to = OnSurface();
        if (from.DistanceTo(to) < 0.1f)
            return;
        var points = Jagged(from, to, Math.Clamp((int)(from.DistanceTo(to) * 4), 4, 10));
        var arc = FxShaders.NewRibbon(points, Yellow, jolting ? 4.5f : 3.2f, _width * (jolting ? 1.3f : 1));
        AddChild(arc);
        _arcs.Add((arc, _time + (jolting ? 0.06f : 0.05f + GD.Randf() * 0.07f)));
    }

    /// <summary>A point on the box's surface, a little outside it so the arc lies over the hull.</summary>
    private Vector3 OnSurface()
    {
        var p = _box.Position + new Vector3(GD.Randf() * _box.Size.X, GD.Randf() * _box.Size.Y, GD.Randf() * _box.Size.Z);
        var axis = GD.RandRange(0, 2);
        var high = GD.Randf() < 0.5f;
        // Not the underside: nobody sees it, and the arcs would light the ground beneath it.
        if (axis == 1)
            high = true;
        p[axis] = high ? _box.End[axis] + 0.05f : _box.Position[axis] - 0.05f;
        return p;
    }

    private static List<Vector3> Jagged(Vector3 from, Vector3 to, int steps)
    {
        var length = from.DistanceTo(to);
        var along = (to - from) / length;
        var side = along.Cross(Mathf.Abs(along.Y) > 0.98f ? Vector3.Right : Vector3.Up).Normalized();
        var up = side.Cross(along);
        var points = new List<Vector3>();
        for (var i = 0; i <= steps; i++)
        {
            var t = (float)i / steps;
            var swing = Mathf.Sin(t * Mathf.Pi) * 0.22f * length;
            points.Add(from.Lerp(to, t) + side * (float)GD.RandRange(-swing, swing) + up * (float)GD.RandRange(-swing, swing));
        }
        return points;
    }
}
