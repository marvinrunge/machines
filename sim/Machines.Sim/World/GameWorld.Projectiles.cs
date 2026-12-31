using System.Numerics;
using Machines.Import.Model;
using Machines.Sim.Combat;

namespace Machines.Sim.World;

/// <summary>
/// A round in flight (MachLogLinearProjectile): it flies straight at its weapon's SPEED from where it was fired
/// and bursts on the first thing in its way, friend or foe, on the ground where a hill rises into its path, or in the
/// air once it has flown its weapon's RANGE.
/// </summary>
public sealed class Projectile(int id, WeaponSpec weapon, int shooter, Race race, Vector2 start, Vector2 direction, Mounting mounting = Mounting.Top, int barrel = 0, Vector2? aim = null,
    float startHeight = 0, float aimHeight = 0)
{
    /// <summary>Its height where it was fired and over the point it was fired at; between and beyond, a straight line.</summary>
    public float StartHeight { get; } = startHeight;
    public float AimHeight { get; } = aimHeight;

    /// <summary>Its height over a point <paramref name="travelled"/> metres along its way.</summary>
    public float HeightAfter(float travelled)
    {
        var toAim = Vector2.Distance(Start, Aim);
        if (toAim < 0.01f)
            return StartHeight;
        var along = travelled / toAim;
        return StartHeight + (AimHeight - StartHeight) * along + 4 * Rise * along * (1 - along);
    }

    /// <summary>How far a lofted round (<see cref="Salvo"/>) rises over that line in the middle of its way, metres; 0 for one that flies straight.</summary>
    public float Rise { get; init; }

    /// <summary>How long a lofted round is on its way, seconds: it comes down on its <see cref="Aim"/> then and flies no further. 0 for any other.</summary>
    public float FlightTime { get; init; }

    public bool Lofted => FlightTime > 0;

    /// <summary>How fast it goes over the ground, m/s, and how far it goes at most.</summary>
    public float Speed => Lofted ? Vector2.Distance(Start, Aim) / FlightTime : Weapon.ProjectileSpeed;
    public float Reach => Lofted ? Vector2.Distance(Start, Aim) : Weapon.Range;

    public int Id { get; } = id;
    public WeaponSpec Weapon { get; } = weapon;
    public int Shooter { get; } = shooter;

    /// <summary>Which of the shooter's weapons fired it, and from which of its barrels (LAUNCH_OFFSET, in turn).</summary>
    public Mounting Mounting { get; } = mounting;
    public int Barrel { get; } = barrel;

    /// <summary>Which copy of a Wired hero's battery on that mounting fired it: 0 for the first, and for every other weapon.</summary>
    public int Copy { get; init; }
    public Race Race { get; } = race;

    /// <summary>The player who fired it, taken as it was fired: a hero that falls before it lands keeps what it does.</summary>
    public PlayerId? Owner { get; init; }
    public Vector2 Start { get; } = start;

    /// <summary>The point it was fired at (a view flies it there in a straight line, height and all).</summary>
    public Vector2 Aim { get; } = aim ?? start + direction;

    /// <summary>Which way it flies (a unit vector).</summary>
    public Vector2 Direction { get; } = direction;

    public Vector2 Position { get; set; } = start;
    public float Travelled { get; set; }

    /// <summary>
    /// Whether it was fired in first person at the very point under the crosshair, so that <see cref="AimHeight"/> is
    /// that point's height (a view flies it through the point) rather than a guess at the middle of what is there.
    /// </summary>
    public bool Sighted { get; init; }

    /// <summary>
    /// Whether it left along a sighted driver's gun line while the gun was still off the line to where the driver looks,
    /// so that it flies away from the sight; for the view only.
    /// </summary>
    public bool OffSight { get; init; }
}

public sealed partial class GameWorld
{
    private readonly List<Projectile> _projectiles = [];
    private int _nextProjectile = 1;

    /// <summary>The rounds in flight, in the order they were fired.</summary>
    public IReadOnlyList<Projectile> Projectiles => _projectiles;

    /// <summary>
    /// Weapons whose rounds fly to their mark and can be dodged: plasma and pulse bolts, missiles, stings, the orb.
    /// Bolters and cannons (1000 m/s), the short sprays and the area weapons hit at once, as before.
    /// </summary>
    public static bool Flies(WeaponMount weapon) => Flies(weapon.Spec);

    public static bool Flies(WeaponSpec weapon) =>
        !Blast.IsArea(weapon.TypeName) && !weapon.TypeName.StartsWith("SUPERCHARGE", StringComparison.Ordinal)
        && weapon.ProjectileSpeed is > 20 and < 500 && weapon.Range > 20;

    /// <summary>
    /// Sends a round from the shooter's middle towards a point <paramref name="aimHeight"/> up; it flies on past it
    /// until its range is spent. <paramref name="offSight"/> marks a round sent along a gun still turning to its driver's
    /// view (<see cref="Projectile.OffSight"/>).
    /// </summary>
    private void Launch(Actor shooter, WeaponMount weapon, Vector2 towards, float aimHeight, bool sighted = false, bool offSight = false)
    {
        var offset = towards - shooter.Position;
        var direction = offset.LengthSquared() > 0.01f
            ? Vector2.Normalize(offset)
            : shooter is Machine machine ? new Vector2(DetMath.Cos(machine.Facing), DetMath.Sin(machine.Facing)) : Vector2.UnitX;
        _projectiles.Add(new Projectile(_nextProjectile++, weapon.Spec, shooter.Id, shooter.Race, shooter.Position, direction,
            weapon.Mounting, weapon.Shots++, towards, MuzzlePoint(shooter, weapon).Z, aimHeight) { Sighted = sighted, OffSight = offSight, Copy = weapon.Copy, Owner = shooter.Owner });
    }

    /// <summary>
    /// Sends one rocket of a salvo (<see cref="Salvo"/>) up over the ground and down near a point: each of the nine has its own place
    /// round it, the same in every salvo, so that they cover the ground evenly. A point high over the ground (a flyer) is
    /// met in the air, on a flatter and quicker way; anything lower on the ground itself.
    /// </summary>
    private void Loft(Actor shooter, WeaponMount weapon, Vector2 towards, float aimHeight, bool sighted = false)
    {
        var way = towards - shooter.Position;
        var ahead = way.LengthSquared() > 0.01f ? Vector2.Normalize(way)
            : shooter is Machine machine ? new Vector2(DetMath.Cos(machine.Facing), DetMath.Sin(machine.Facing)) : Vector2.UnitX;
        var distance = Math.Clamp(way.Length(), Salvo.Nearest, weapon.Spec.Range);
        var middle = shooter.Position + ahead * distance;
        var flatness = Salvo.Flatness(aimHeight - (Terrain?.At(middle) ?? 0));
        // The places of a sunflower's seeds: evenly over a disc, the next one always across from the last.
        var place = weapon.Shots % Salvo.Rockets;
        var outward = Salvo.Spread(distance, flatness) * MathF.Sqrt((place + 0.5f) / Salvo.Rockets);
        var mark = middle + new Vector2(DetMath.Cos(place * 2.4f), DetMath.Sin(place * 2.4f)) * outward;
        // On the ground a little below it, so that the ground is what stops it.
        var height = flatness > 0 ? aimHeight : (Terrain?.At(mark) ?? 0) - 0.4f;
        var direction = Vector2.Normalize(mark - shooter.Position);
        _projectiles.Add(new Projectile(_nextProjectile++, weapon.Spec, shooter.Id, shooter.Race, shooter.Position, direction,
            weapon.Mounting, weapon.Shots++, mark, MuzzlePoint(shooter, weapon).Z, height)
        {
            Sighted = sighted, Copy = weapon.Copy, Owner = shooter.Owner,
            Rise = Salvo.Rise(distance, flatness), FlightTime = Salvo.FlightTime(distance, flatness),
        });
    }

    /// <summary>Where a salvo at a target goes: where it will be when the rockets come down, or off to a side where the burst strays.</summary>
    private Vector3 LoftedAt(Actor shooter, WeaponMount weapon, Actor target)
    {
        var way = target.Position - shooter.Position;
        var distance = way.Length();
        var ground = Terrain?.At(target.Position) ?? 0;
        // Only what flies is met in the air: however tall a machine stands, the salvo comes down on the ground it stands on.
        var flies = target is Machine { Stats.Locomotion: Locomotion.Glider };
        var mark = Predicted(target, Salvo.FlightTime(distance, flies ? Salvo.Flatness(ShotPoint(target).Z - ground) : 0));
        if (!flies)
            mark.Z = ground;
        return !weapon.Burst.Missed || distance < 0.01f ? mark : mark + new Vector3(-way.Y, way.X, 0) * (weapon.Burst.FirstDrift / 150);
    }

    private void UpdateProjectiles()
    {
        var spent = new List<Projectile>();
        foreach (var projectile in _projectiles)
        {
            var step = MathF.Min(projectile.Speed * Dt, projectile.Reach - projectile.Travelled);
            var from = projectile.Position;
            var to = from + projectile.Direction * step;
            var (fromHeight, toHeight) = (projectile.HeightAfter(projectile.Travelled), projectile.HeightAfter(projectile.Travelled + step));
            // A hill rising into its way stops it there (MachLogLinearProjectile's ON_TERRAIN strike); anything
            // before that point is struck first.
            var grounded = Terrain?.FirstBlocked(new Vector3(from, fromHeight), new Vector3(to, toHeight), step: 1.5f, ends: 0);
            if (grounded is { } share)
                (to, toHeight) = (Vector2.Lerp(from, to, share), fromHeight + (toHeight - fromHeight) * share);
            // So does a builder's wall in a growing arena, which the enemy's rounds wear down; a lofted one comes down behind it.
            var walled = Growing && !projectile.Lofted ? WallBetween(from, to) : null;
            if (walled is { Share: var along })
                (to, toHeight) = (Vector2.Lerp(from, to, along), fromHeight + (toHeight - fromHeight) * along);
            var (start, end) = (new Vector3(from, fromHeight), new Vector3(to, toHeight));
            if (FirstOnLine(start, end, actor => actor.Id != projectile.Shooter) is { } struck)
            {
                End(projectile, Vector3.Lerp(start, end, struck.Along));
                spent.Add(projectile);
                continue;
            }
            if (walled is { Wall: var wall })
            {
                BatterWall(wall, projectile.Race, projectile.Weapon.Damage);
                Raise(new GameEvent(GameEventKind.ArenaSkillLanded, projectile.Shooter, to, null, "wall"));
                spent.Add(projectile);
                continue;
            }
            if (grounded is not null)
            {
                Raise(new GameEvent(GameEventKind.Impact, projectile.Shooter, to, null, projectile.Weapon.TypeName));
                End(projectile, end);
                spent.Add(projectile);
                continue;
            }
            projectile.Position = to;
            projectile.Travelled += step;
            if (projectile.Travelled >= projectile.Reach - 0.01f)
            {
                End(projectile, end);
                spent.Add(projectile);
            }
        }
        foreach (var projectile in spent)
            _projectiles.Remove(projectile);
    }

    /// <summary>The end of a round's flight, wherever that is: it bursts (<see cref="Burst"/>), the virus infects what it hit, and the orb of treachery does its work.</summary>
    private void End(Projectile projectile, Vector3 point)
    {
        if (projectile.Weapon.TypeName == "ORB_OF_TREACHERY")
        {
            Treachery(projectile, point);
            return;
        }
        Burst(InWorld(point), projectile.Weapon, projectile.Shooter, projectile.Race, projectile.Owner);
        if (projectile.Weapon.TypeName == VirusRules.Weapon)
            Infect(projectile, InWorld(point));
    }

    /// <summary>The first machine of any other race within a metre of where the orb ends changes sides, an ally's too (MachLogTreacheryOrb::doBeDestroyed).</summary>
    private void Treachery(Projectile orb, Vector3 point)
    {
        foreach (var actor in FiledNear(new Vector2(point.X, point.Y), 1 + _spatialReach).ToList())
        {
            if (actor is not Machine { IsDead: false, Inside: null } traitor || traitor.Race == orb.Race || IsWiredHero(traitor) || IsWiredBoss(traitor))
                continue;
            var (min, max) = BoxOf(traitor);
            if (Vector3.DistanceSquared(point, Vector3.Clamp(point, min, max)) >= 1)
                continue;
            Defect(traitor, orb.Race);
            // It goes to whoever threw the orb; in a race of one player that is the race's own player, as it always was.
            if (orb.Owner is { } thrower && Plays(thrower, orb.Race))
                traitor.GiveTo(thrower);
            Raise(new GameEvent(GameEventKind.Hit, traitor.Id, traitor.Position, orb.Shooter, orb.Weapon.TypeName));
            return;
        }
    }
}
