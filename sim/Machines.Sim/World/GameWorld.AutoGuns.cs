using Machines.Import.Model;
using Machines.Sim.Combat;
using Machines.Sim.Survival;

namespace Machines.Sim.World;

// ---- the automatic mounts of a Wired hero (the remake's own; the user: "mehr als drei Waffenslots ... oder Auto Geschütze") --
//
// They stand apart from the machine's Weapons (Machine.AutoGuns), so that triggers, orders, ranges and the computer's
// tactics know nothing of them. Each picks its target as a tower does, the nearest enemy it can hit, an armed machine before
// anything else, and aims afresh for every burst. Nothing here runs, nor draws a random number, for a machine without any.
public sealed partial class GameWorld
{
    /// <summary>One tick of a machine's automatic guns: each looks, turns and fires. Without a target it turns back to rest.</summary>
    private void UpdateAutoGuns(Machine machine)
    {
        var silent = AutoGun.Holds(PlayerWeapons.GetValueOrDefault(machine.Id, -1));
        foreach (var gun in machine.AutoGuns)
        {
            var target = silent ? null : AutoTarget(machine, gun);
            gun.Target = target?.Id;
            var bearing = target is null ? gun.Rest : BearingTo(machine, target);
            gun.TurnTo(bearing, WiredBalance.AutoGunTurn * MathF.PI / 180 * Dt);
            var aimed = target is not null && MathF.Abs(MathF.IEEERemainder(bearing - gun.Bearing, 2 * MathF.PI)) <= WiredBalance.AutoGunPlay
                && ClearShot(machine, target);
            Fire(machine, gun.Weapons, aimed ? target : null, auto: true);
        }
    }

    /// <summary>How an actor lies from where a machine's upper body (or its hull) points, radians anticlockwise.</summary>
    private float BearingTo(Machine machine, Actor target)
    {
        var way = target.Position - machine.Position;
        return way.LengthSquared() < 0.0001f ? 0 : MathF.IEEERemainder(DetMath.Atan2(way.Y, way.X) - Heading(machine), 2 * MathF.PI);
    }

    /// <summary>
    /// What an automatic gun fires at. It keeps its target while it can reach it; twice a second it looks whether to change:
    /// for any it can hit when its own is behind cover, for an armed machine when its own is none, or for one a good deal
    /// nearer, so that it does not swing to and fro between two at much the same distance.
    /// </summary>
    private Actor? AutoTarget(Machine machine, AutoGun gun)
    {
        var current = gun.Target is { } id && FindTarget(id) is { } known && Reaches(machine, gun, known) ? known : null;
        // One that has just lost its target looks for the next at once.
        if ((current is not null || gun.Target is null) && Time < gun.NextLook)
            return current;
        gun.NextLook = Time + WiredBalance.AutoGunLook;
        var nearest = NearestEnemy(machine, AutoReach(machine, gun), clearShot: true, accept: enemy => Reaches(machine, gun, enemy),
            gunReach: gun.Weapons[0].Spec.Range);
        if (nearest is null || current is null || nearest == current)
            return nearest;
        static bool Armed(Actor actor) => actor is Machine { CanFight: true };
        return !ClearShot(machine, current) || Armed(nearest) && !Armed(current)
            || machine.DistanceTo(nearest) < machine.DistanceTo(current) * WiredBalance.AutoGunNearer ? nearest : current;
    }

    /// <summary>How far an automatic gun looks: as far as its weapon opens fire, and no further than the machine's scanner sees.</summary>
    private float AutoReach(Machine machine, AutoGun gun) => MathF.Min(gun.Weapons[0].Spec.Range * FiringRangeShare, ScannerReach(machine));

    /// <summary>Whether an automatic gun can fire at an actor from here once it has turned to it, whatever stands between them.</summary>
    private bool Reaches(Machine machine, AutoGun gun, Actor target) =>
        !target.IsDead && AreEnemies(machine.Race, target.Race) && CanAttack(machine.Race, target)
        && target is not Machine { Inside: not null } and not Machine { Camouflaged: true } && !Shadowed(machine, target)
        && gun.Weapons[0].FiresAt(target) && CanFireAt(machine, target, gun.Weapons[0].Spec.Range)
        && machine.DistanceTo(target) <= AutoReach(machine, gun) && gun.Covers(BearingTo(machine, target)) && WithinTilt(machine, gun.Weapons[0], target);

    /// <summary>An automatic gun's burst: aimed afresh every time as a tower's, with the machine's own steadiness, which it does not change.</summary>
    private FireData AutoAim(Actor shooter, Actor target) =>
        Drifted(GunneryOf(shooter).Inaccuracy, MathF.Min(100, Random.NextSingle() * 100 - AimPenalty(shooter, target)) - Random.NextSingle() * 10);

    /// <summary>Whether a build's weapon on that mounting fires on its own.</summary>
    private static bool Automatic(HeroBuild build, Mounting mounting) => mounting.IsAuto() && build.Chassis.Slot(mounting)!.Automatic;

    /// <summary>The automatic guns a hero's build has, with the arcs of its chassis' slots.</summary>
    private static IEnumerable<AutoGun> AutoGuns(HeroBuild build)
    {
        const float radians = MathF.PI / 180;
        foreach (var weapons in build.Weapons.Where(w => Automatic(build, w.Mounting)).GroupBy(w => w.Mounting))
        {
            var slot = build.Chassis.Slot(weapons.Key)!;
            yield return new AutoGun(weapons.Key, slot.Facing * radians, slot.Arc * radians,
                weapons.Select(w => new WeaponMount(w.Mounting, w.Spec) { Copy = w.Copy }).ToList());
        }
    }

    /// <summary>The automatic guns for the checksum: what each has picked, where it points and how far it has reloaded.</summary>
    private static long AutoGunFingerprint(Machine machine, long hash)
    {
        foreach (var gun in machine.AutoGuns)
        {
            hash = hash * 31 + (int)gun.Mounting;
            hash = hash * 31 + (gun.Target ?? -1);
            hash = hash * 31 + BitConverter.SingleToInt32Bits(gun.Turned);
            foreach (var weapon in gun.Weapons)
                hash = hash * 31 + BitConverter.SingleToInt32Bits(weapon.Reload);
        }
        return hash;
    }
}
