using Machines.Import.Model;
using Machines.Import.Parm;

namespace Machines.Sim.Combat;

/// <summary>
/// The Hailstorm's box of nine, the remake's own launcher (user 2026-12-31: "immer eine Salve [...] im Bogen auf den Punkt, auf den
/// man zielt", and at flyers "relativ direkt [...], je nachdem wie hoch die fliegen"): every shot is the whole box, its rockets
/// climb and come down late, spread over the ground round the point. What stands between does not stop them, hills, walls and
/// machines alike, unless it reaches up into the arc.
/// </summary>
public static class Salvo
{
    public const string Weapon = "MULTI_LAUNCHER8";

    public const int Rockets = 9;

    /// <summary>The nearest point it can be sent to, metres from the shooter: nearer, its own rockets would come down on it.</summary>
    public const float Nearest = 18;

    /// <summary>How far one rocket's burst reaches, metres; the damage falls off to nothing there.</summary>
    public const float BurstRadius = 8;

    /// <summary>What lies lower than this over the ground is fired at on the ground; from there up to <see cref="Aloft"/> the arc grows flatter.</summary>
    public const float Low = 8, Aloft = 20;

    public static bool Is(string? weapon) => weapon == Weapon;

    /// <summary>How flat the arc to a point is, by its height over the ground: 0 for the full arc, 1 for the nearly straight one at a flyer.</summary>
    public static float Flatness(float above) => Math.Clamp((above - Low) / (Aloft - Low), 0, 1);

    /// <summary>How long a rocket flies over that distance, seconds.</summary>
    public static float FlightTime(float distance, float flatness)
    {
        var (lofted, direct) = (1.2f + distance / 45, 0.4f + distance / 70);
        return lofted + (direct - lofted) * flatness;
    }

    /// <summary>How far the arc rises over the straight line in its middle, metres.</summary>
    public static float Rise(float distance, float flatness) => (6 + distance * 0.32f) * (1 - 0.88f * flatness);

    /// <summary>How far from the point aimed at the outermost rockets come down, metres; closer together at a flyer.</summary>
    public static float Spread(float distance, float flatness) => (3 + distance * 0.045f) * (1 - 0.5f * flatness);

    /// <summary>
    /// The box as a weapon: the Gorilla's launcher with nine rockets a shot from nine tubes. In the numbers of the others it
    /// deals about as much a second as the Ballista 3's launcher, were all nine to hit one machine in the middle.
    /// </summary>
    public static WeaponSpec Spec(WeaponSpec gorilla) => gorilla with
    {
        TypeName = Weapon,
        Damage = 30,
        Range = 120,
        ProjectileSpeed = 32,
        BurstRounds = Rockets,
        BurstDuration = 1.35f,
        ReloadTime = 11,
        Presentation =
        [
            // The tubes in the order they fire: across the box and back, so that no two neighbours follow each other.
            .. new (string Aside, string Up)[]
                {
                    ("-0.75", "2.01"), ("0.75", "0.50"), ("0", "2.01"), ("-0.75", "0.50"), ("0.75", "1.25"), ("0", "0.50"), ("-0.75", "1.25"), ("0.75", "2.01"), ("0", "1.25"),
                }.Select(t => Line("LAUNCH_OFFSET", "1.33", t.Aside, t.Up)),
            Line("RECOIL", "1.0", "0.02", "0.02"),
            Line("TILT_ANGLES", "-30", "75"),
            Line("DEVIATION_ANGLES", "15", "15"),
        ],
    };

    private static ParmLine Line(string keyword, params string[] args) => new(keyword, args, 0);
}
