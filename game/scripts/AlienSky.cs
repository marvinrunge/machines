using System.Numerics;

namespace Machines.Game;

/// <summary>
/// What stands in the sky of a planet that is plainly not Earth, over its photographed sky (<see cref="PhotoSky"/>, whose
/// shader draws all of it): thin air that goes dark towards the zenith and lets the brightest stars through by day
/// over the dust along the horizon, a ringed gas giant that never moves (the planet is its moon), moons on orbits of
/// their own, a small second sun beside the sun, and the wreckage a ship left in orbit, glinting along its last track
/// and burning up piece by piece. The giant and the moons show the phase the sun gives them. Godot-free, so that the
/// tests can check where things stand; directions are Godot's (y up), as <c>PlanetLook.Direction</c> gives them.
/// </summary>
public sealed record AlienSky
{
    /// <summary>
    /// A moon: its radius in the sky (degrees), the seconds it takes round, how far its orbit leans from the horizon
    /// and the heading it rises at (degrees), where on the orbit it starts (0 to 1), and its colour in the sun.
    /// </summary>
    public sealed record Moon(float Radius, float Period, float Inclination, float Node, float Start, Vector3 Colour);

    /// <summary>A piece burning up: where its head and the end of its trail are, and how bright it is (0 to 1).</summary>
    public readonly record struct Meteor(Vector3 Head, Vector3 Tail, float Glow);

    /// <summary>What the clear sky overhead is multiplied by (linear): the thin air's dark, and its colour.</summary>
    public Vector3 ZenithTint { get; init; } = Vector3.One;

    /// <summary>How bright the brightest stars are by day, high in the sky (0: none).</summary>
    public float DayStars { get; init; }

    /// <summary>How much of the sky is the dust's colour along the horizon, and overhead (in place of the fog's even veil).</summary>
    public (float Horizon, float Overhead) Haze { get; init; } = (0.6f, 0.6f);

    /// <summary>Where the giant stands, for good.</summary>
    public Vector3 Giant { get; init; } = Vector3.UnitY;

    /// <summary>The giant's radius in the sky, degrees (0: no giant).</summary>
    public float GiantRadius { get; init; }

    /// <summary>The giant's axis: its bands lie round it, its ring in the plane across it.</summary>
    public Vector3 GiantAxis { get; init; } = Vector3.UnitY;

    /// <summary>The ring's inner and outer edge, in the giant's radii.</summary>
    public (float Inner, float Outer) Ring { get; init; } = (1.3f, 2.3f);

    /// <summary>The giant's bands (light, dark, and the tint of its high latitudes) and its ring, in the sun.</summary>
    public Vector3 GiantLight { get; init; } = Vector3.One;
    public Vector3 GiantDark { get; init; } = Vector3.One;
    public Vector3 GiantPoles { get; init; } = Vector3.One;
    public Vector3 RingColour { get; init; } = Vector3.One;

    /// <summary>The moons, at most <see cref="MostMoons"/>.</summary>
    public IReadOnlyList<Moon> Moons { get; init; } = [];

    /// <summary>The second sun: how far from the sun it stands (degrees; 0: none), which way round it, and its colour.</summary>
    public float CompanionAway { get; init; }
    public float CompanionBearing { get; init; }
    public Vector3 CompanionColour { get; init; } = Vector3.One;

    /// <summary>The wreckage's track: where it comes down to the horizon, and its highest point; null: none.</summary>
    public (Vector3 Down, Vector3 Top)? Debris { get; init; }

    /// <summary>How fast the wreckage goes along its track, degrees a second.</summary>
    public float DebrisDrift { get; init; } = 0.25f;

    /// <summary>A piece may burn up in each stretch of this many seconds, with this chance.</summary>
    public float MeteorEvery { get; init; } = 9;
    public float MeteorChance { get; init; } = 0.3f;

    /// <summary>How many moons the sky's shader draws.</summary>
    public const int MostMoons = 3;

    /// <summary>
    /// The crash planet of the story: the mothership came down over the plain into the crater, east-north-east of the
    /// pod, and what broke off it on the way is still up there; the giant stands over the crater.
    /// </summary>
    private static readonly AlienSky Wrackoede = new()
    {
        ZenithTint = new(0.16f, 0.2f, 0.5f),
        DayStars = 0.9f,
        Haze = (0.92f, 0.12f),
        Giant = Towards(CraterHeading - 9, 27),
        GiantRadius = 8.5f,
        GiantAxis = Vector3.Normalize(Towards(CraterHeading + 62, 58)),
        Ring = (1.35f, 2.25f),
        GiantLight = new(0.86f, 0.9f, 0.84f),
        GiantDark = new(0.36f, 0.6f, 0.62f),
        GiantPoles = new(0.42f, 0.5f, 0.78f),
        RingColour = new(0.9f, 0.84f, 0.74f),
        Moons =
        [
            new(1.25f, 3100, 38, 150, 0.19f, new(0.8f, 0.72f, 0.6f)),
            new(0.55f, 900, 24, 20, 0.06f, new(0.62f, 0.4f, 0.32f)),
            new(0.4f, 5300, 71, 260, 0.33f, new(0.78f, 0.88f, 1f)),
        ],
        CompanionAway = 6.5f,
        CompanionBearing = 35,
        CompanionColour = new(0.75f, 0.86f, 1f),
        Debris = (Towards(CraterHeading, 0), Towards(CraterHeading + 90, 56)),
        // A shooting star every ten seconds or so: the ship broke up only days ago, and what is left of it keeps coming down
        // (the pieces big enough to reach the ground are the sim's, StorySkyfall).
        MeteorEvery = 5,
        MeteorChance = 0.5f,
    };

    /// <summary>The heading from the pod to the crater the mothership lies in (the map's x and y are Godot's x and z).</summary>
    private const float CraterHeading = -40.5f;

    private static readonly Dictionary<string, AlienSky> Planets = new(StringComparer.OrdinalIgnoreCase) { ["wrackoede"] = Wrackoede, ["arena_desert"] = Wrackoede };

    /// <summary>The planet's alien sky; null for every planet that has none.</summary>
    public static AlienSky? For(string planet) => Planets.GetValueOrDefault(planet);

    /// <summary>The direction at a heading and a height above the horizon (degrees), as the planets' orbits count them.</summary>
    public static Vector3 Towards(float heading, float elevation)
    {
        var (h, e) = (heading * MathF.PI / 180, elevation * MathF.PI / 180);
        return new Vector3(MathF.Cos(e) * MathF.Cos(h), MathF.Sin(e), MathF.Cos(e) * MathF.Sin(h));
    }

    /// <summary>Where a moon stands at a time: on a circle round the sky that leans from the horizon, half of it below.</summary>
    public static Vector3 MoonAt(Moon moon, float time)
    {
        var rising = Towards(moon.Node, 0);
        var highest = Towards(moon.Node + 90, moon.Inclination);
        var angle = MathF.Tau * (moon.Start + time / moon.Period);
        return Vector3.Normalize(rising * MathF.Cos(angle) + highest * MathF.Sin(angle));
    }

    /// <summary>Where the second sun stands when the sun stands there: beside it, the same way round whatever the hour.</summary>
    public Vector3 CompanionAt(Vector3 towardsSun)
    {
        var sun = Vector3.Normalize(towardsSun);
        var level = Vector3.Cross(sun, MathF.Abs(sun.Y) > 0.99f ? Vector3.UnitX : Vector3.UnitY);
        level = Vector3.Normalize(level);
        var up = Vector3.Cross(level, sun);
        var (away, bearing) = (CompanionAway * MathF.PI / 180, CompanionBearing * MathF.PI / 180);
        return Vector3.Normalize(sun * MathF.Cos(away) + (level * MathF.Cos(bearing) + up * MathF.Sin(bearing)) * MathF.Sin(away));
    }

    /// <summary>The point of the wreckage's track at an angle along it (0 where it comes down, a quarter turn at its top) and off it.</summary>
    public Vector3 OnTrack(float along, float off)
    {
        if (Debris is not { } track)
            return Vector3.UnitY;
        var axis = Vector3.Normalize(Vector3.Cross(track.Down, track.Top));
        var top = Vector3.Cross(axis, track.Down);
        return Vector3.Normalize((track.Down * MathF.Cos(along) + top * MathF.Sin(along)) * MathF.Cos(off) + axis * MathF.Sin(off));
    }

    /// <summary>
    /// The piece burning up at a time, if one is: each stretch of <see cref="MeteorEvery"/> seconds has one with
    /// <see cref="MeteorChance"/>, somewhere on the track above the horizon; it falls the way the wreckage goes, towards
    /// where the ship came down, for a second or two, and its trail fades behind it. The same at the same time, always.
    /// </summary>
    public Meteor? MeteorAt(float time)
    {
        if (Debris is null || MeteorEvery <= 0 || time < 0)
            return null;
        var stretch = (uint)(time / MeteorEvery);
        if (Chance(stretch, 0) >= MeteorChance)
            return null;
        var lasts = 1.1f + 1.3f * Chance(stretch, 1);
        var begins = stretch * MeteorEvery + Chance(stretch, 2) * (MeteorEvery - lasts);
        var done = (time - begins) / lasts;
        if (done is < 0 or > 1)
            return null;
        // From a fifth to four fifths of the way over the sky, a few degrees off the track, 16 to 34 degrees long.
        var from = MathF.PI * (0.22f + 0.6f * Chance(stretch, 3));
        var off = (Chance(stretch, 4) - 0.5f) * 0.16f;
        var length = (16 + 18 * Chance(stretch, 5)) * MathF.PI / 180;
        var head = from - length * done;
        var tail = from - length * MathF.Max(0, done - 0.55f);
        if (head < 0.05f)
            return null;
        return new Meteor(OnTrack(head, off), OnTrack(tail, off), MathF.Sqrt(MathF.Sin(MathF.PI * done)));
    }

    /// <summary>A number from 0 to 1 that is always the same for a stretch and a purpose.</summary>
    private static float Chance(uint stretch, uint purpose)
    {
        var h = stretch * 0x9E3779B1u + purpose * 0x85EBCA6Bu + 0x27D4EB2Fu;
        h ^= h >> 15;
        h *= 0x2C1B3C6Du;
        h ^= h >> 12;
        h *= 0x297A2D39u;
        h ^= h >> 15;
        return (h & 0xFFFFFF) / (float)0x1000000;
    }
}
