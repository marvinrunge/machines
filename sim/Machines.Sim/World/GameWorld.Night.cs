using System.Numerics;
using Machines.Import.Model;

namespace Machines.Sim.World;

public sealed partial class GameWorld
{
    // ---- night (W4dEnvironment, MachLogMachine::perceivedDarkness) -----------------------------------
    //
    // How dark it is follows from the planet's satellites at the game's own time, the same on every machine. Darkness
    // cuts a machine's scanner by up to half and spoils every aim it takes afresh; what has night vision sees as by
    // day, and a commander lends his to his squad, the more the nearer he is.

    /// <summary>The illumination at or below which it counts as night, and at or above which as day, unless a planet says (W4dEnvironment).</summary>
    private const float NightThreshold = 0.25f, DayThreshold = 0.35f;

    /// <summary>How dark it is, from 0 by day to 1 at night; it is worked out once a second.</summary>
    public float Darkness { get; set; }

    /// <summary>
    /// A darkness that holds whatever the sky says, for a night wave of a Wired run; null otherwise, as in every other
    /// match. The view darkens its sky by this.
    /// </summary>
    public float? ForcedDarkness { get; set; }

    /// <summary>
    /// The hour the sky stands still at, in the game's seconds as the planet's orbits count them (act 1's first night holds
    /// midnight, moon and all, whatever the clock); null: the sky moves with the game's time, as in every other match.
    /// </summary>
    public float? HeldHour { get; set; }

    /// <summary>
    /// The hour the sky showed at <see cref="SkyFrom"/>, and how fast it runs on from there, a share of the game's time: 0 and 1
    /// in every match but act 1's, whose day starts at midnight and runs slower (<see cref="RunSky"/>).
    /// </summary>
    public float SkyHour { get; private set; }

    /// <inheritdoc cref="SkyHour"/>
    public float SkyFrom { get; private set; }

    /// <inheritdoc cref="SkyHour"/>
    public float SkyRate { get; private set; } = 1;

    /// <summary>The time the sky shows: the hour held (<see cref="HeldHour"/>), or the game's, as fast and from where <see cref="RunSky"/> set it.</summary>
    public float SkyTime => HeldHour ?? SkyHour + (Time - SkyFrom) * SkyRate;

    /// <summary>The sky let go from an hour now, to run on at a share of the game's time (act 1: midnight, a third as fast).</summary>
    public void RunSky(float hour, float rate)
    {
        HeldHour = null;
        (SkyHour, SkyFrom, SkyRate) = (hour, Time, rate);
    }

    private void UpdateDarkness()
    {
        if (Tick % TicksPerSecond == 0)
            Darkness = ForcedDarkness ?? DarknessAt(Planet.Environment, SkyTime);
    }

    /// <summary>W4dEnvironment::darkness at a game time. A world without any satellites (only a test has one) knows no night.</summary>
    public static float DarknessAt(PlanetEnvironment environment, float time)
    {
        if (environment.Satellites.Count == 0)
            return 0;
        var (night, day) = (NightThreshold, DayThreshold);
        if (environment.OtherBlocks.FirstOrDefault(b => b.Kind == "day phase") is { } phase)
        {
            float? Threshold(string name) => phase.Properties.FirstOrDefault(p => p.Key == name).Value?.Number;
            (night, day) = (Threshold("night threshold") ?? night, Threshold("day threshold") ?? day);
        }
        var light = Illumination(environment, time);
        return light >= day ? 0 : light <= night ? 1 : 1 - (light - night) / (day - night);
    }

    /// <summary>W4dEnvironment::averageIllumination: the satellites' ambient and directional light, red, green and blue together, over three.</summary>
    private static float Illumination(PlanetEnvironment environment, float time)
    {
        var sum = 0f;
        foreach (var satellite in environment.Satellites)
        {
            if (!environment.Orbits.TryGetValue(satellite.Orbit, out var orbit))
                continue;
            var elevation = Elevation(orbit, time);
            foreach (var name in new[] { satellite.AmbientColourTable, satellite.DirectionalColourTable })
            {
                if (name is not null && environment.ColourTables.TryGetValue(name, out var table) && table.Count > 0)
                {
                    var colour = ColourAt(table, elevation);
                    sum += colour.X + colour.Y + colour.Z;
                }
            }
        }
        return sum / 3;
    }

    /// <summary>A satellite's elevation in degrees at a game time (EnvOrbit): up to its highest over the first half of the period, and down again.</summary>
    public static float Elevation(Orbit orbit, float time)
    {
        var period = MathF.Abs(orbit.Period);
        if (period == 0)
            return orbit.MinElevation;
        var t = (orbit.StartTime + time) % period;
        var half = period / 2;
        var phase = t < half ? t / half : 2 - t / half;
        return orbit.MinElevation + (orbit.MaxElevation - orbit.MinElevation) * phase;
    }

    /// <summary>EnvElevationColourTable::colour: between the keys in a straight line, beyond them as at the last one.</summary>
    private static Vector4 ColourAt(IReadOnlyList<ColourKey> table, float elevation)
    {
        var (below, above) = ((ColourKey?)null, (ColourKey?)null);
        foreach (var key in table)
        {
            if (key.Key <= elevation && (below is null || key.Key > below.Key))
                below = key;
            if (key.Key >= elevation && (above is null || key.Key < above.Key))
                above = key;
        }
        if (below is null || above is null || below.Key == above.Key)
            return (below ?? above!).Colour;
        return Vector4.Lerp(below.Colour, above.Colour, (elevation - below.Key) / (above.Key - below.Key));
    }

    /// <summary>How dark it is to a machine (MachLogMachine::perceivedDarkness).</summary>
    public float PerceivedDarkness(Machine machine)
    {
        if (machine.Stats.NightVision || Darkness <= 0)
            return 0;
        return CommanderFor(machine) is { } commander
            ? MathF.Min(Darkness, Vector2.Distance(machine.Position, commander.Position) / 200)
            : Darkness;
    }

    /// <summary>How far a machine's scanner reaches as things stand (MachLogMachine::effectiveScannerRange, lightLevelEfficiency).</summary>
    public float ScannerReach(Machine machine) => machine.Stats.ScannerRange * (2 - PerceivedDarkness(machine)) / 2 * StoryScannerBoost(machine);

    /// <summary>The tomb's booster (Story.Tomb.ScannerUpgrade) carries the Locator's scanner further, once the story keeps it.</summary>
    private float StoryScannerBoost(Machine machine) =>
        Story is { } run && run.Salvage.Contains(global::Machines.Sim.Story.Tomb.ScannerUpgrade) && HeroOf(run.Locator)?.Id == machine.Id ? global::Machines.Sim.Story.Tomb.UpgradeReach : 1;
}
