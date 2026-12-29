using System.Numerics;
using Machines.Import.Model;
using Machines.Sim.Combat;
using Machines.Sim.Survival;

namespace Machines.Sim.World;

public sealed partial class GameWorld
{
    private readonly List<(float At, WeaponSpec Weapon, Vector2 Target, Race By, Vector2 Direction, int? Shooter, PlayerId? Owner)> _incoming = [];

    /// <summary>Area weapons going off now.</summary>
    public List<Blast> Blasts { get; } = [];

    /// <summary>Blasts still to come (nuclear missiles in flight, punches on their way down): where and when.</summary>
    public IEnumerable<(float At, Vector2 Target)> Incoming => _incoming.Select(i => (i.At, i.Target));

    /// <summary>A nuclear missile in flight: the silo it left and from where, its target, when it left and when it lands.</summary>
    public readonly record struct MissileFlight(int Launcher, Vector2 From, Vector2 Target, float Launched, float Lands);

    private readonly List<MissileFlight> _missiles = [];

    /// <summary>The nuclear missiles in flight, for drawing them; their bombs are among <see cref="Incoming"/>.</summary>
    public IReadOnlyList<MissileFlight> MissilesInFlight => _missiles;

    /// <summary>The research item that gives every pod of a race its ion cannon.</summary>
    public static readonly ResearchKey IonCannonResearch = new("POD", null, 1, "T_ION_ORBITAL_CANNON");

    /// <summary>Whether a research item is a superweapon (<see cref="MatchOptions.Superweapons"/>): the pod's ion cannon or the nuclear silo.</summary>
    public static bool IsSuperweapon(ResearchKey key) => key == IonCannonResearch || IsSilo(key.Type, key.SubType);

    /// <summary>Whether a building is the nuclear silo, the one superweapon a constructor builds.</summary>
    public static bool IsSilo(string type, string? subType) => type == "MISSILE_EMPLACEMENT" && subType == "ICBM";

    /// <summary>An area weapon goes off now; <paramref name="owner"/> is the player who set it off, credited with what it hurts.</summary>
    /// <param name="gear">What a hero's modules make of it, where it is a hero's ability: harder and wider.</param>
    public Blast StartBlast(WeaponSpec weapon, Vector2 position, Race? by, Vector2 direction = default, int? shooter = null, PlayerId? owner = null, HeroGear gear = default)
    {
        var waves = Blast.WavesFor(weapon);
        if (gear != default)
        {
            waves = [.. waves.Select(w => w with
            {
                Damage = (int)MathF.Round(gear.Strong(w.Damage)), FromRadius = gear.Wide(w.FromRadius), ToRadius = gear.Wide(w.ToRadius),
            })];
        }
        var blast = new Blast(weapon.TypeName, position, by, Time, waves,
            direction == default ? default : Vector2.Normalize(direction), shooter, owner);
        Blasts.Add(blast);
        Raise(new GameEvent(GameEventKind.Blast, 0, position, Detail: weapon.TypeName));
        return blast;
    }

    /// <summary>A blast that goes off later, at the time <paramref name="at"/>: a missile landing, a punch coming down.</summary>
    internal void ScheduleBlast(float at, WeaponSpec weapon, Vector2 position, Race by, Vector2 direction = default, int? shooter = null, PlayerId? owner = null) =>
        _incoming.Add((at, weapon, position, by, direction, shooter, owner));

    /// <summary>What a player's nuclear missile costs to launch (MachPhysGeneralData::nukeLaunchCost).</summary>
    public const int NukeLaunchCost = 500;

    /// <summary>
    /// Fires an ion cannon or nuclear missile. The ion beam comes down at once; the missile flies at its
    /// SPEED and its bomb goes off on arrival.
    /// </summary>
    internal void LaunchStrike(Construction launcher, WeaponMount weapon, Vector2 target)
    {
        weapon.Reload = weapon.Spec.ReloadTime;
        Raise(new GameEvent(GameEventKind.Fired, launcher.Id, launcher.Position, Detail: weapon.Spec.TypeName));
        var nuclear = weapon.Spec.TypeName == "NUCLEAR_MISSILE";
        foreach (var other in Races.Keys.Where(r => r != launcher.Race))
            SendVoiceMail(other, nuclear ? "VID_POD_ENEMY_NUKE_LAUNCH" : "VID_POD_ENEMY_ION_CANNON");
        if (nuclear)
        {
            var flight = Vector2.Distance(launcher.Position, target) / MathF.Max(1, weapon.Spec.ProjectileSpeed);
            ScheduleBlast(Time + flight, weapon.Spec, target, launcher.Race, owner: launcher.Owner);
            _missiles.Add(new MissileFlight(launcher.Id, launcher.Position, target, Time, Time + flight));
        }
        else
        {
            StartBlast(weapon.Spec, target, launcher.Race, owner: launcher.Owner);
        }
    }

    /// <summary>
    /// The missile leaves along the silo's barrel, so a target out of its head's way is turned to first, and the
    /// operation looks again half a second later (MachLogNukeAttackOperation, MachLogMissileEmplacement::inAngleRange).
    /// </summary>
    private void AimSilo(Construction silo, WeaponMount missile, Vector2 target)
    {
        if (silo.LaunchAt is not null)
            return;
        var way = target - silo.Position;
        var turn = MathF.Atan2(way.Y, way.X) - silo.Orientation * MathF.PI / 180;
        if (MathF.Abs(MathF.Sin(turn)) < 0.5f * MathF.Cos(turn))
        {
            LaunchStrike(silo, missile, target);
            return;
        }
        var angle = MathF.Abs(MathF.IEEERemainder(turn, 2 * MathF.PI));
        var rate = silo.Stats.MaxRotation is > 0 and var degrees ? degrees * MathF.PI / 180 : 2 * MathF.PI;
        silo.StrikeAt = target;
        silo.LaunchAt = Time + angle / rate + 0.5f;
    }

    /// <summary>
    /// A silo opens its dome for a ready missile, which takes 3.5 s, and tells its race. A missile gone, it waits
    /// 2.5 s for it to clear the tube, turns its head back and starts closing 2 s later (MachLogMissileEmplacement::update).
    /// </summary>
    private void UpdateDome(Construction silo)
    {
        if (silo.Weapons.FirstOrDefault(w => w.Spec.TypeName == "NUCLEAR_MISSILE") is not { } missile)
            return;
        if (silo.LaunchAt <= Time && silo.StrikeAt is { } target)
        {
            silo.LaunchAt = null;
            LaunchStrike(silo, missile, target);
        }
        var ready = missile.Reload <= 0;
        if (ready == silo.DomeOpen)
            return;
        if (silo.DomeChange is { } change)
        {
            if (Time < change)
                return;
            silo.DomeChange = null;
            silo.DomeOpen = ready;
            if (ready)
                SendVoiceMail(silo.Race, "VID_POD_NUKE_READY");
        }
        else if (ready)
            silo.DomeChange = Time + 3.5f;
        else if (missile.Spec.ReloadTime - missile.Reload >= 2.5f)
        {
            silo.DomeChange = Time + 2;
            silo.StrikeAt = null;
        }
    }

    /// <summary>
    /// A pod mounts its ion cannon once its race has researched it, or when the scenario grants it; the
    /// cannon then charges for its RELOAD_TIME before the first shot (MachLogPod::activateIonCannon). Research
    /// that gives a race its first cannon is reported to it, and to whoever watches from a level 3 beacon
    /// (MachLogPod::ionCannonAcquiredForFirstTime, MachLogRaces::builtIonCannon).
    /// </summary>
    private void ArmPods()
    {
        // A match without superweapons (MatchOptions.Superweapons) arms no pod, whatever a scenario or a capture brings.
        if (!Options.Superweapons)
            return;
        foreach (var pod in Constructions.Where(c => c.IsType("POD") && c.Complete && c.Weapons.Count == 0))
        {
            if (!pod.IonCannonGranted && !Races[pod.Race].Researched.Contains(IonCannonResearch))
                continue;
            var spec = Data.Parm.Weapons.FirstOrDefault(w => w.TypeName == "ION_ORBITAL_CANNON");
            if (spec is null)
                continue;
            if (!pod.IonCannonGranted && !Constructions.Any(c => c.Race == pod.Race && c.Weapons.Any(w => w.Spec == spec)))
            {
                SendVoiceMail(pod.Race, "VID_POD_ION_CANNON_ACQUIRED");
                WarnOfSuperweapon(pod.Race, "VID_POD_ENEMY_ION_CANNON_ONLINE");
            }
            pod.WeaponCombo = IonCannonResearch.WeaponCombo;
            pod.Weapons.Add(new WeaponMount(Mounting.Top, spec) { Reload = spec.ReloadTime });
        }
    }

    /// <summary>A race's first superweapon is seen from any other race's finished level 3 beacon (MachLogRaces::builtIonCannon, builtNuclearWeapon).</summary>
    private void WarnOfSuperweapon(Race builder, string mail)
    {
        foreach (var other in Races.Keys.Where(r => r != builder))
            if (BeaconLevel(other) == 3)
                SendVoiceMail(other, mail);
    }

    private void UpdateBlasts()
    {
        for (var i = _incoming.Count - 1; i >= 0; i--)
        {
            if (_incoming[i].At > Time)
                continue;
            StartBlast(_incoming[i].Weapon, _incoming[i].Target, _incoming[i].By, _incoming[i].Direction, _incoming[i].Shooter, _incoming[i].Owner);
            _incoming.RemoveAt(i);
        }
        _missiles.RemoveAll(m => m.Lands <= Time);

        foreach (var blast in Blasts)
        {
            var age = Time - blast.StartTime;
            for (var w = 0; w < blast.Waves.Count; w++)
            {
                var wave = blast.Waves[w];
                if (age < wave.Start)
                    continue;
                var radius = wave.RadiusAt(age);
                foreach (var actor in Actors.Concat(Artefacts).Where(a => !a.IsDead && !blast.Hit[w].Contains(a.Id)).ToList())
                {
                    if (actor is Machine { Inside: not null })
                        continue;
                    // A fist does not reach what flies (MachLogPunchBlast's CANT_HIT_AIR_UNITS). Nor does a bee bomb
                    // (MachLogBeeBombExplosion says the same), or its ring would catch the bee at any range it can throw;
                    // only a Wired run goes by that, so that other matches and their replays stay as they are.
                    if ((Blast.IsPunch(blast.Weapon) || Wired is not null && blast.Weapon == "BEE_BOMB")
                        && actor is Machine { Stats.Locomotion: Locomotion.Glider })
                        continue;
                    var offset = actor.Position - blast.Position;
                    var distance = MathF.Max(0, offset.Length() - actor.Radius);
                    if (distance > radius)
                        continue;
                    // A cone (the punch) spares whoever stands at its point: the puncher.
                    if (wave.ConeHalfAngle is { } cone && (offset.LengthSquared() < 1e-4f
                        || DetMath.Acos(Math.Clamp(Vector2.Dot(Vector2.Normalize(offset), blast.Direction), -1, 1)) > cone))
                        continue;
                    blast.Hit[w].Add(actor.Id);
                    Damage(actor, wave.DamageAt(distance), blast.By, weapon: blast.Weapon, blaster: blast.Shooter, player: blast.Owner);
                    // MachLogIonBeam::inflictDamageSecondWave: what the beam itself kills gets no explosion.
                    actor.Vaporised = actor.IsDead && w == 0 && blast.Weapon == "ION_ORBITAL_CANNON";
                    actor.Swallowed = actor.IsDead && blast.Weapon == "VORTEX";
                    Raise(new GameEvent(GameEventKind.Hit, actor.Id, actor.Position, Detail: blast.Weapon));
                }
                // Land mines go up with their middle within the wave (MachLogExpandingBlast::buildVictimList).
                foreach (var mine in LandMines.Where(m => Vector2.Distance(m.Position, blast.Position) <= radius).ToList())
                {
                    var way = mine.Position - blast.Position;
                    if (wave.ConeHalfAngle is not { } half || way.LengthSquared() >= 1e-4f
                        && DetMath.Acos(Math.Clamp(Vector2.Dot(Vector2.Normalize(way), blast.Direction), -1, 1)) <= half)
                        BlowUp(mine);
                }
            }
        }
        Blasts.RemoveAll(b => Time - b.StartTime > b.Duration);
    }
}
