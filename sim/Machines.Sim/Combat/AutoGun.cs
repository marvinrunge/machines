namespace Machines.Sim.Combat;

/// <summary>
/// An automatic mount of a Wired hero with what stands on it: a small turret that looks for its own targets, turns to them
/// within its arc and fires, whoever drives the machine or nobody (GameWorld.AutoGuns.cs). Angles are radians
/// anticlockwise, as everywhere in the simulation (the view mirrors them: to the right), measured from where the machine's upper body points, or its hull without one.
/// </summary>
public sealed class AutoGun(Mounting mounting, float facing, float arc, IReadOnlyList<WeaponMount> weapons)
{
    /// <summary>
    /// The bit of a driver's weapons (<see cref="World.DriveCommand.Weapons"/>) that keeps the automatic guns silent, far above
    /// the bits of the driven weapons. It counts only in a mask of its own: -1, every weapon there is, holds nothing back.
    /// </summary>
    public const int HoldBit = 1 << 30;

    /// <summary>Whether a driver's weapons keep the automatic guns silent.</summary>
    public static bool Holds(int weapons) => weapons >= 0 && (weapons & HoldBit) != 0;

    public Mounting Mounting { get; } = mounting;

    /// <summary>The middle of its arc.</summary>
    public float Facing { get; } = facing;

    /// <summary>How far it turns either way of <see cref="Facing"/>; a half turn or more goes all the way round.</summary>
    public float Arc { get; } = arc;

    /// <summary>The weapon on it, or the copies of its battery in order.</summary>
    public List<WeaponMount> Weapons { get; } = [.. weapons];

    /// <summary>What it has picked to fire at, by id.</summary>
    public int? Target { get; internal set; }

    /// <summary>How far it stands turned from <see cref="Facing"/>, never beyond its arc.</summary>
    public float Turned { get; internal set; } = Ahead(facing, arc) - facing;

    /// <summary>Where it points with nothing to fire at: straight ahead if its arc reaches that far, else the middle of its arc.</summary>
    public float Rest => Ahead(Facing, Arc);

    private static float Ahead(float facing, float arc) => MathF.Abs(facing) <= arc ? 0 : facing;

    /// <summary>Where it points now.</summary>
    public float Bearing => Facing + Turned;

    /// <summary>When it next looks whether there is a better target.</summary>
    internal float NextLook { get; set; }

    /// <summary>Whether it turns all the way round.</summary>
    public bool TurnsRound => Arc >= MathF.PI - 0.001f;

    /// <summary>How far a bearing lies from <see cref="Facing"/>, within a half turn either way.</summary>
    public float Off(float bearing) => MathF.IEEERemainder(bearing - Facing, 2 * MathF.PI);

    /// <summary>Whether it can point along a bearing.</summary>
    public bool Covers(float bearing) => TurnsRound || MathF.Abs(Off(bearing)) <= Arc;

    /// <summary>
    /// Turns it by at most <paramref name="step"/> towards a bearing: round the shorter way if it turns all the way round, else
    /// through its arc and never across what lies behind it.
    /// </summary>
    internal void TurnTo(float bearing, float step)
    {
        var wanted = TurnsRound ? Off(bearing) : Math.Clamp(Off(bearing), -Arc, Arc);
        var way = TurnsRound ? MathF.IEEERemainder(wanted - Turned, 2 * MathF.PI) : wanted - Turned;
        Turned += Math.Clamp(way, -step, step);
        if (TurnsRound)
            Turned = MathF.IEEERemainder(Turned, 2 * MathF.PI);
    }
}
