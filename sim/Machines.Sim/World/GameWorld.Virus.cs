using System.Numerics;
using Machines.Import.Model;
using Machines.Sim.Combat;
using Machines.Sim.Survival;

namespace Machines.Sim.World;

/// <summary>One shot of the virus and all it has infected: whose it is, as its round carried it, and how many machines it has reached.</summary>
public sealed class VirusOutbreak(int id, int carrier, Race race, PlayerId? owner)
{
    public int Id { get; } = id;

    /// <summary>The machine that fired it.</summary>
    public int Carrier { get; } = carrier;
    public Race Race { get; } = race;
    public PlayerId? Owner { get; } = owner;
    public int Reached { get; set; }

    /// <summary>What its hero's modules and core make of it: how strongly it drains, how long it lasts, how often it jumps and to how many in all.</summary>
    public HeroGear Gear { get; init; }

    /// <summary>Whether a plague core drives it. Kept as what it is, not as the numbers, so that a game saved before has the plain ones.</summary>
    public bool Plague { get; init; }

    public int Lasts => (int)MathF.Round(Gear.Long(VirusRules.Lasts));

    public int JumpEvery => Plague ? ArenaCores.PlagueJump : VirusRules.JumpEvery;

    public int MostPerShot => Plague ? ArenaCores.PlagueMost : VirusRules.MostPerShot;

    public int MostPerCarrier => Plague ? ArenaCores.PlagueMost : VirusRules.MostPerCarrier;
}

/// <summary>A machine's infection: the outbreak it belongs to and the tick it began.</summary>
public sealed record VirusInfection(VirusOutbreak Outbreak, int Since);

/// <summary>
/// The virus (<see cref="VirusRules"/>), the remake's own addition: the enemy machine its bolt hits loses a share of its armour
/// and hit points every second, armour first, and grows no armour back meanwhile. Every few seconds, and as it is
/// destroyed, it passes the virus on to the nearest of its shooter's other enemies. A healer's beam ends it. Indoors and
/// aboard a transport an infection runs on without taking anything or spreading, as nothing else reaches a machine there.
/// </summary>
public sealed partial class GameWorld
{
    // By machine id, in order, so that every player's simulation goes through them alike.
    private readonly SortedDictionary<int, VirusInfection> _infections = [];
    private readonly SortedDictionary<int, int> _immuneUntil = [];
    private int _nextOutbreak = 1;

    /// <summary>The infected machines by their ids.</summary>
    public IReadOnlyDictionary<int, VirusInfection> Infections => _infections;

    public bool IsInfected(Actor actor) => _infections.ContainsKey(actor.Id);

    /// <summary>Whether a machine has had the virus too lately to catch it again.</summary>
    public bool IsImmune(Actor actor) => _immuneUntil.TryGetValue(actor.Id, out var until) && Tick < until;

    /// <summary>Whether a machine would catch the virus of a race now.</summary>
    public bool CanInfect(Race by, Machine machine) =>
        !machine.IsDead && machine.Inside is null && AreEnemies(by, machine.Race) && !IsInfected(machine) && !IsImmune(machine)
        && !(Battle is { } battle && (battle.Over || !BattleHits(machine, by))) && (Story is null || StoryHit(machine));

    /// <summary>
    /// Whom a bolt goes for while its shooter fights a target: the target, unless that has the virus already or cannot catch
    /// it now, and then the nearest enemy machine in the gun's arc and reach that can, if there is one. A computer's goes for
    /// the one among them with the most others about it that could catch it too, wherever its shooter's other gun fires.
    /// </summary>
    private Actor VirusMark(Actor shooter, WeaponMount weapon, Actor target)
    {
        var computer = AiPlays(shooter.Race);
        if (!computer && (target is not Machine sick || CanInfect(shooter.Race, sick)))
            return target;
        int Crowd(Machine middle) => FiledNear(middle.Position, VirusRules.JumpReach + _spatialReach).OfType<Machine>()
            .Count(m => m.Id != middle.Id && middle.DistanceTo(m) <= VirusRules.JumpReach && CanInfect(shooter.Race, m));
        return FiledNear(shooter.Position, weapon.Spec.Range + _spatialReach).OfType<Machine>()
            .Where(m => CanInfect(shooter.Race, m) && InReach(shooter, weapon, m) && CanFireAt(shooter, m) && !Shadowed(shooter, m)
                && InArc(shooter, weapon, m, botPlay: false))
            .OrderByDescending(m => computer ? Math.Min(Crowd(m), VirusRules.MostPerShot - 1) : 0)
            .ThenBy(shooter.DistanceTo).ThenBy(m => m.Id)
            .FirstOrDefault(m => ClearShot(shooter, m)) ?? target;
    }

    /// <summary>The bolt has hit and done its damage: the machine nearest to where, within reach of a bolt's burst, catches the virus if it can.</summary>
    private void Infect(Projectile bolt, Vector3 point)
    {
        var (radius, _) = BurstOf(bolt.Weapon.TypeName);
        float Off(Machine machine)
        {
            if (OffBody(machine, point) is { } toBody)
                return toBody;
            var (min, max) = BoxOf(machine);
            return Vector3.DistanceSquared(point, Vector3.Clamp(point, min, max));
        }
        var struck = FiledNear(new Vector2(point.X, point.Y), radius + _spatialReach).OfType<Machine>()
            .Where(m => m.Id != bolt.Shooter && m.Inside is null)
            .Select(m => (Machine: m, Off: Off(m)))
            .Where(m => m.Off < radius * radius)
            .OrderBy(m => m.Off).ThenBy(m => m.Machine.Id)
            .Select(m => m.Machine).FirstOrDefault();
        if (struck is not null)
            Infect(OutbreakOf(bolt.Shooter, bolt.Race, bolt.Owner), struck, bolt.Shooter);
    }

    /// <summary>A new outbreak, with what the hero it comes from makes of it, if it comes from one.</summary>
    private VirusOutbreak OutbreakOf(int carrier, Race race, PlayerId? owner)
    {
        var id = _nextOutbreak++;
        if (Find<Machine>(carrier) is not { } machine || HeroStateOf(machine) is not { } state)
            return new VirusOutbreak(id, carrier, race, owner);
        return new VirusOutbreak(id, carrier, race, owner) { Gear = state.Build(Data).Gear, Plague = GrownHero(machine)?.Is("plague") == true };
    }

    /// <returns>Whether the machine caught it.</returns>
    private bool Infect(VirusOutbreak outbreak, Machine machine, int from)
    {
        if (outbreak.Reached >= outbreak.MostPerShot || !CanInfect(outbreak.Race, machine)
            || _infections.Values.Count(i => i.Outbreak.Carrier == outbreak.Carrier) >= outbreak.MostPerCarrier)
            return false;
        outbreak.Reached++;
        _immuneUntil.Remove(machine.Id);
        _infections.Add(machine.Id, new VirusInfection(outbreak, Tick));
        Raise(new GameEvent(GameEventKind.VirusCaught, machine.Id, machine.Position, from, VirusRules.Weapon));
        return true;
    }

    /// <summary>An infection is over, run out or healed, and the machine immune for a while.</summary>
    private void EndInfection(Machine machine, bool healed = false)
    {
        if (!_infections.Remove(machine.Id))
            return;
        _immuneUntil[machine.Id] = Tick + VirusRules.Immune * TicksPerSecond;
        Raise(new GameEvent(GameEventKind.VirusGone, machine.Id, machine.Position, Detail: healed ? "healed" : null));
    }

    /// <summary>A tick of every infection: each second it takes its share, every few it jumps, and at last it runs out.</summary>
    private void UpdateVirus()
    {
        if (_infections.Count == 0 && _immuneUntil.Count == 0)
            return;
        foreach (var id in _immuneUntil.Where(i => Tick >= i.Value).Select(i => i.Key).ToList())
            _immuneUntil.Remove(id);
        foreach (var (id, infection) in _infections.ToList())
        {
            if (Find<Machine>(id) is not { } host)
            {
                _infections.Remove(id);
                continue;
            }
            // The dead pass it on as they are taken off the field (RemoveDead).
            if (host.IsDead)
                continue;
            // One turned to the shooter's side, or whose race has become its ally, is no prey of it any more.
            if (!AreEnemies(infection.Outbreak.Race, host.Race))
            {
                EndInfection(host);
                continue;
            }
            var ticks = Tick - infection.Since;
            if (ticks == 0 || ticks % TicksPerSecond != 0)
                continue;
            var seconds = ticks / TicksPerSecond;
            if (host.Inside is null)
            {
                DrainHost(host, infection.Outbreak, seconds);
                if (host.IsDead)
                    continue;
                if (seconds % infection.Outbreak.JumpEvery == 0)
                    Jump(host, infection.Outbreak);
            }
            if (seconds >= infection.Outbreak.Lasts)
                EndInfection(host);
        }
    }

    private void DrainHost(Machine host, VirusOutbreak outbreak, int second)
    {
        var drain = IsWiredHero(host) ? VirusRules.HeroDrain : IsWiredBoss(host) ? VirusRules.BossDrain : VirusRules.Drain;
        drain = (int)MathF.Round(outbreak.Gear.Strong(drain));
        var whole = host.MaxArmour + host.MaxHitPoints;
        var share = VirusRules.Taken(whole, drain, second) - VirusRules.Taken(whole, drain, second - 1);
        if (share > 0)
            Damage(host, share, outbreak.Race, weapon: VirusRules.Weapon, blaster: outbreak.Carrier, player: outbreak.Owner, drains: true);
    }

    /// <summary>The virus goes from its host to the nearest machine it can infect, on whichever side of the shooter's enemies.</summary>
    private void Jump(Machine host, VirusOutbreak outbreak)
    {
        if (outbreak.Reached >= outbreak.MostPerShot)
            return;
        var next = Machines.Where(m => m.Id != host.Id && host.DistanceTo(m) <= VirusRules.JumpReach && CanInfect(outbreak.Race, m))
            .OrderBy(host.DistanceTo).ThenBy(m => m.Id).FirstOrDefault();
        if (next is not null)
            Infect(outbreak, next, host.Id);
    }

    /// <summary>An infected machine is destroyed, by whatever: the virus leaves it for the next.</summary>
    private void HostDestroyed(Machine host)
    {
        _immuneUntil.Remove(host.Id);
        if (!_infections.Remove(host.Id, out var infection))
            return;
        if (host.Inside is null)
            Jump(host, infection.Outbreak);
    }
}
