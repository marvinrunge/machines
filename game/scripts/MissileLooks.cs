using Godot;

namespace Machines.Game;

/// <summary>
/// What each missile looks like in flight, as the original has it: the model its launcher fires
/// (MachPhysMultiLauncher::createMissile: launcher 1 flies missile 6, 2 flies 5, 3 flies 1, 5 flies 2, 6 flies 3; 4 and 7
/// their own), whether it leaves a trail and in which colour (parmdata.dat's TRAIL lines, MachPhysVapourTrail), and how
/// the "flame" part of its model flickers (the FLAME lines, MachPhysTrailedProjectile::startFlame: every tenth of a
/// second a new size between two bounds, and with ROTATE a new turn about the line of flight). <see cref="Glow"/> is
/// the colour of the model's own light, which the remake's exhaust burns in, and <see cref="Spin"/> how many turns a
/// second the flame's own "spin" plan gives it (missile 5's turns twice a second, the large one's once in 1.67 s).
/// </summary>
public sealed record MissileLook(string Model, Color? Trail, bool Rotate, float From, float To, Color Glow, float Spin = 0)
{
    /// <summary>Shows the missile's flame (the node "Flame") and the remake's nozzle glow ("Glow") as they are at a time.</summary>
    public void Flick(Node3D view, int id, double time)
    {
        var (scale, turn) = Flicker(id, time);
        if (view.GetNodeOrNull<Node3D>("Flame") is { } flame)
        {
            flame.Scale = Vector3.One * scale;
            flame.Rotation = new Vector3(turn + Spin * Mathf.Tau * (float)(time % 60), 0, 0);
        }
        // The remake's exhaust breathes in the same rhythm: where the flame is between its bounds, from 0 to 1.
        var breath = To > From ? (scale - From) / (To - From) : 0.5f;
        if (view.GetNodeOrNull<GeometryInstance3D>("Glow") is { } glow)
        {
            glow.Scale = Vector3.One * glow.GetMeta("size", 1f).AsSingle() * Mathf.Lerp(0.75f, 1.3f, breath);
            if (Rotate)
                glow.SetInstanceShaderParameter("turn", turn);
        }
        foreach (var name in Jets)
            if (view.GetNodeOrNull<GeometryInstance3D>(name) is { } jet)
                jet.SetInstanceShaderParameter("reach", jet.GetMeta("reach", 1f).AsSingle() * Mathf.Lerp(0.65f, 1.3f, breath));
    }

    private static readonly string[] Jets = ["Jet", "JetCore"];

    /// <summary>
    /// The size of the original's flame part behind the missile, metres long and wide (fx/&lt;model&gt;flame.json: a cone of
    /// heat, a streak, or none), which the remake's flame takes its shape from.
    /// </summary>
    public (float Length, float Width) Flame { get; init; } = (3, 0.5f);

    /// <summary>How large the glow sprite at the original's tail is, metres across, and how many rays it has (a star) or 0 (a soft light).</summary>
    public float GlowSize { get; init; } = 2.8f;
    public int Rays { get; init; }

    private static readonly Dictionary<string, MissileLook> All = new()
    {
        ["MULTI_LAUNCHER1"] = new("mis6", null, true, 2, 4, new Color(0.25f, 0.55f, 1)) { Flame = (3.2f, 0.45f), GlowSize = 4.1f, Rays = 12 },
        ["MULTI_LAUNCHER2"] = new("mis5", new Color(1, 0, 0), false, 0.5f, 2, new Color(1, 0.2f, 0.15f), Spin: 2) { Flame = (4.6f, 1.2f), GlowSize = 5.6f, Rays = 12 },
        ["MULTI_LAUNCHER3"] = new("mis1", new Color(1, 0.71f, 0), false, 0.5f, 2, new Color(1, 0.75f, 0.2f)) { Flame = (3, 0.4f), GlowSize = 8.3f, Rays = 16 },
        ["MULTI_LAUNCHER4"] = new("mis4", new Color(0, 1, 0), false, 0.5f, 2, new Color(0.3f, 1, 0.35f)) { Flame = (3, 0.4f) },
        ["MULTI_LAUNCHER5"] = new("mis2", new Color(0.5f, 0.31f, 0.03f), true, 0.5f, 2, new Color(0.45f, 1, 0.4f)) { Flame = (4.6f, 0.9f) },
        ["MULTI_LAUNCHER6"] = new("mis3", new Color(0, 0, 0), true, 0.5f, 2, new Color(1, 0.95f, 0.75f)) { Flame = (2.5f, 2.8f) },
        ["MULTI_LAUNCHER7"] = new("mis7", new Color(0.49f, 0.2f, 0.75f), false, 0.5f, 2, new Color(0.85f, 0.35f, 0.95f)) { Flame = (0, 0), GlowSize = 2.1f },
        ["MULTI_LAUNCHER8"] = new("mis8", new Color(1, 0.45f, 0.1f), false, 0.5f, 2, new Color(1, 0.55f, 0.15f)) { Flame = (2.4f, 0.5f), GlowSize = 3 },
        ["LARGE_MISSILE"] = new("lmiss", new Color(1, 1, 1), false, 1, 1, new Color(1, 0.6f, 0.15f), Spin: 0.6f) { Flame = (9, 1.8f), GlowSize = 8 },
        ["WASP_METAL_STING"] = new("stingmetal", new Color(1, 0, 0), false, 1, 1, new Color(1, 0.3f, 0.2f)),
    };

    /// <summary>The look of the weapon's round, or null for one that is no missile.</summary>
    public static MissileLook? Of(string weapon) => All.GetValueOrDefault(weapon);

    /// <summary>
    /// How large the tail's glow is and how far it has turned at a time, for the round of that id: straight lines between
    /// a new value every tenth of a second, as the original's plans run, the same on every screen.
    /// </summary>
    public (float Scale, float Turn) Flicker(int id, double time)
    {
        var step = (long)Math.Floor(time * 10);
        var share = (float)(time * 10 - step);
        float Value(long at, int salt)
        {
            var hash = unchecked((uint)(id * 73856093 ^ (int)at * 19349663 ^ salt * 83492791));
            hash ^= hash >> 13;
            hash *= 0x5bd1e995;
            hash ^= hash >> 15;
            return (hash & 0xffff) / 65535f;
        }
        var scale = Mathf.Lerp(From, To, Mathf.Lerp(Value(step, 1), Value(step + 1, 1), share));
        var turn = Rotate ? Mathf.Lerp(Value(step, 2), Value(step + 1, 2), share) * Mathf.Tau - Mathf.Pi : 0;
        return (scale, turn);
    }
}
