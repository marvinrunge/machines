using Machines.Import.Model;
using System.Numerics;
using Machines.Sim.Combat;

namespace Machines.Sim.World;

/// <summary>
/// How high the guns of each type and level stand over the ground, metres: the one on top, and those at the sides. Measured
/// from the models in their rest pose, the middle of what the looks and loadouts give (they hardly differ), by
/// <c>MACHINES_STUDIO_HITBOX=guns</c> (game/scripts/Studio.Hitbox.cs). Every client plays by these, whatever look it shows
/// (<see cref="MatchOptions.ShotsFromGuns"/>). What is not here fires from its middle.
/// </summary>
public static class GunHeights
{
    private static readonly Dictionary<(string Type, string? SubType, int Level), (float? Top, float? Side)> Heights = new()
    {
        [("ADMINISTRATOR", "BOSS", 1)] = (15.46f, null),
        [("ADMINISTRATOR", "BOSS", 2)] = (17.12f, null),
        [("ADMINISTRATOR", "BOSS", 3)] = (19.59f, 22.78f),
        [("ADMINISTRATOR", "BOSS", 4)] = (15.62f, 23.87f),
        [("ADMINISTRATOR", "BOSS", 5)] = (25.06f, 24.39f),
        [("ADMINISTRATOR", "COMMANDER", 4)] = (null, 3.87f),
        [("ADMINISTRATOR", "COMMANDER", 5)] = (null, 4.60f),
        [("ADMINISTRATOR", "COMMANDER", 6)] = (6.84f, 5.75f),
        [("ADMINISTRATOR", "COMMANDER", 7)] = (6.84f, 5.75f),
        [("ADMINISTRATOR", "OVERSEER", 2)] = (null, 2.53f),
        [("ADMINISTRATOR", "OVERSEER", 3)] = (null, 3.52f),
        [("AGGRESSOR", "ASSASSIN", 2)] = (3.71f, 3.71f),
        [("AGGRESSOR", "ASSASSIN", 3)] = (3.71f, 3.71f),
        [("AGGRESSOR", "ASSASSIN", 4)] = (null, 4.87f),
        [("AGGRESSOR", "ASSASSIN", 5)] = (8.13f, 5.67f),
        [("AGGRESSOR", "ASSASSIN", 6)] = (null, 4.54f),
        [("AGGRESSOR", "ASSASSIN", 7)] = (8.13f, 5.67f),
        [("AGGRESSOR", "BALLISTA", 3)] = (1.90f, null),
        [("AGGRESSOR", "BALLISTA", 4)] = (null, 6.70f),
        [("AGGRESSOR", "BALLISTA", 5)] = (10.13f, 6.13f),
        [("AGGRESSOR", "BALLISTA", 6)] = (null, 4.96f),
        [("AGGRESSOR", "GRUNT", 1)] = (null, 1.54f),
        [("AGGRESSOR", "GRUNT", 2)] = (null, 1.87f),
        [("AGGRESSOR", "GRUNT", 3)] = (null, 2.62f),
        [("AGGRESSOR", "GRUNT", 4)] = (4.19f, 3.39f),
        [("AGGRESSOR", "GRUNT", 5)] = (5.29f, 4.21f),
        [("AGGRESSOR", "GRUNT", 6)] = (4.19f, 3.39f),
        [("AGGRESSOR", "GRUNT", 7)] = (5.29f, 4.21f),
        [("AGGRESSOR", "KNIGHT", 3)] = (null, 4.32f),
        [("AGGRESSOR", "KNIGHT", 4)] = (null, 5.97f),
        [("AGGRESSOR", "KNIGHT", 5)] = (5.50f, 4.87f),
        [("AGGRESSOR", "KNIGHT", 6)] = (5.50f, 4.87f),
        [("AGGRESSOR", "NINJA", 5)] = (null, 11.58f),
        [("CONSTRUCTOR", "BEHEMOTH", 4)] = (7.69f, null),
        [("CONSTRUCTOR", "BEHEMOTH", 6)] = (10.30f, null),
        [("CONSTRUCTOR", "BUILDER", 3)] = (5.79f, null),
        [("CONSTRUCTOR", "DOZER", 1)] = (3.42f, null),
        [("GEO_LOCATOR", null, 1)] = (1.76f, null),
        [("GEO_LOCATOR", null, 3)] = (21.58f, null),
        [("MISSILE_EMPLACEMENT", "LAUNCHER", 4)] = (null, 4.57f),
        [("MISSILE_EMPLACEMENT", "SENTRY", 3)] = (null, 2.55f),
        [("MISSILE_EMPLACEMENT", "SENTRY", 4)] = (null, 2.47f),
        [("MISSILE_EMPLACEMENT", "TURRET", 1)] = (1.22f, null),
        [("MISSILE_EMPLACEMENT", "TURRET", 2)] = (1.82f, 1.82f),
        [("MISSILE_EMPLACEMENT", "TURRET", 3)] = (null, 2.28f),
        [("SPY_LOCATOR", null, 3)] = (2.93f, null),
        [("SPY_LOCATOR", null, 5)] = (null, 2.00f),
        [("SPY_LOCATOR", null, 6)] = (null, 4.20f),
    };

    /// <summary>The height of the gun on a mounting, or of the only kind there is; null where none was measured.</summary>
    public static float? Of(string type, string? subType, int level, Mounting mounting) =>
        !Heights.TryGetValue((type, subType, level), out var at) ? null
        : mounting is Mounting.Left or Mounting.Right ? at.Side ?? at.Top : at.Top ?? at.Side;

    // From where to where the models of the flyers reach, by the same measurement; the grown Hornets (4 and 5) as the HD look
    // shows them, their guns above too, for the other looks show them as the Hornet they grew from.
    private static readonly Dictionary<(string Type, string? SubType, int Level), (float Bottom, float Top)> Flights = new()
    {
        [("ADMINISTRATOR", "BOSS", 1)] = (14.50f, 23.68f),
        [("ADMINISTRATOR", "BOSS", 2)] = (14.66f, 26.75f),
        [("ADMINISTRATOR", "BOSS", 3)] = (17.57f, 35.31f),
        [("ADMINISTRATOR", "BOSS", 4)] = (14.55f, 31.27f),
        [("ADMINISTRATOR", "BOSS", 5)] = (23.95f, 30.63f),
        [("APC", null, 4)] = (20.46f, 26.50f),
        [("APC", null, 5)] = (20.41f, 25.56f),
        [("GEO_LOCATOR", null, 3)] = (14.93f, 24.32f),
    };

    /// <summary>From where to where over the ground the model of a flyer reaches; null for what does not fly.</summary>
    public static (float Bottom, float Top)? Flight(string type, string? subType, int level) =>
        Flights.TryGetValue((type, subType, level), out var at) ? at : null;

    /// <summary>Every type and level measured, for the tests.</summary>
    public static IEnumerable<(string Type, string? SubType, int Level)> All => Heights.Keys;
}

public sealed partial class GameWorld
{
    /// <summary>
    /// Where a weapon's shots start: over the shooter's middle, as high as its gun stands (<see cref="GunHeights"/>), so that a
    /// round is stopped by what it is seen to fly into; without a <paramref name="weapon"/> the lowest of the shooter's
    /// guns, from which all have a clear line where it has. The middle (<see cref="ShotPoint"/>) in matches from
    /// before (<see cref="MatchOptions.ShotsFromGuns"/>) and for what was not measured.
    /// </summary>
    public Vector3 MuzzlePoint(Actor shooter, WeaponMount? weapon = null)
    {
        var middle = ShotPoint(shooter);
        if (!Options.ShotsFromGuns)
            return middle;
        var lowest = float.MaxValue;
        if (weapon is not null)
            lowest = GunHeight(shooter, weapon.Mounting) ?? lowest;
        else
            foreach (var mount in shooter switch { Machine machine => machine.Weapons, Construction tower => tower.Weapons, _ => (IReadOnlyList<WeaponMount>)[] })
                lowest = MathF.Min(lowest, GunHeight(shooter, mount.Mounting) ?? lowest);
        return lowest == float.MaxValue ? middle : middle with { Z = (Terrain?.At(shooter.Position) ?? 0) + lowest };
    }

    /// <summary>
    /// From where to where over the ground a flyer is met: where it is seen (<see cref="GunHeights.Flight"/>). Null for what
    /// does not fly, and in matches from before, in which every flyer's middle lay 10 m up, below its picture.
    /// </summary>
    private (float Bottom, float Top)? FlightOf(Actor actor) =>
        Options.ShotsFromGuns && actor is Machine { Stats.Locomotion: Locomotion.Glider } flyer
            && GunHeights.Flight(flyer.Spec.Type, flyer.Spec.SubType, flyer.Stats.HardwareLevel) is { } at
            ? (at.Bottom * flyer.Size, at.Top * flyer.Size)
            : null;

    private static float? GunHeight(Actor shooter, Mounting mounting) => shooter switch
    {
        Machine machine => GunHeights.Of(machine.Spec.Type, machine.Spec.SubType, machine.Stats.HardwareLevel, mounting) * machine.Size,
        Construction tower => GunHeights.Of(tower.Spec.Type, tower.Spec.SubType, tower.Stats.HardwareLevel, mounting) * tower.Size,
        _ => null,
    };
}
