using System.Numerics;
using Machines.Sim.Navigation;
using Machines.Sim.Story;

namespace Machines.Sim.World;

/// <summary>
/// The rules of the armoury's explosive barrels (play test 2026-12-12, P-14; what they are and their numbers:
/// <see cref="StoryBarrels"/>). Old Iron's armour lets a tenth of the trio's hits through (<see cref="StoryDent"/>, the last
/// word in <see cref="WiredHit"/>); a barrel whose hit points are gone, which his charge runs into (<see cref="ChargeRun"/>)
/// or whose carrier is hit goes off at the next look of the armoury (<see cref="UpdateBarrels"/>); the Locator's order sends
/// the computer's Grunt nearest the store for one (<see cref="OrderBarrel"/>, carried out by CompanionBot.Barrel), and a
/// person's Grunt takes one up by driving into it (<see cref="PushCrates"/>).
/// </summary>
public sealed partial class GameWorld
{
    /// <summary>The barrels standing on the deck, in id order.</summary>
    public List<Artefact> StandingBarrels() =>
        _artefacts.Values.Where(a => !a.IsDead && a.Type.Name == StoryBarrels.Type).OrderBy(a => a.Id).ToList();

    /// <summary>The store's barrels still standing where the deck has them (props <c>fass_lager_*</c>), in id order.</summary>
    public List<Artefact> StoreBarrels()
    {
        if (Deck is not { } deck)
            return [];
        var stored = deck.Props.Where(p => p.Name.StartsWith(StoryBarrels.StorePrefix, StringComparison.Ordinal)).ToDictionary(p => p.Id, p => p.Position);
        return StandingBarrels().Where(a => a.Tag is { } tag && stored.TryGetValue(tag, out var home) && Vector2.DistanceSquared(a.Position, home) < 1).ToList();
    }

    /// <summary>Whether the barrels can go off and be fetched: while Old Iron stands in the armoury's fight.</summary>
    public bool BarrelsLive(StoryRun run) => run.Waves.Boss != 0 && Find<Machine>(run.Waves.Boss) is { IsDead: false };

    /// <summary>Whether what a Grunt carries is a barrel.</summary>
    public static bool IsBarrel(CarriedCrate? carried) => carried?.Type.Name == StoryBarrels.Type;

    /// <summary>Whether a machine is a Grunt of the trio carrying a barrel: it goes at <see cref="StoryBarrels.CarryPace"/> of its pace.</summary>
    public bool CarriesBarrel(StoryRun run, Machine machine)
    {
        foreach (var companion in run.Crew.Grunts.Values)
        {
            if (IsBarrel(companion.Carrying) && HeroOf(companion.Seat)?.Id == machine.Id)
                return true;
        }
        return false;
    }

    // ---- his armour ---------------------------------------------------------------------------------------

    /// <summary>
    /// The last word on a hit in a story (<see cref="WiredHit"/>, once its damage is whole): of a hit of the trio's on the
    /// armoury's boss a tenth gets through. The tenths are counted (<see cref="StoryBarrels.Dent"/>); a hit that fills no
    /// whole point is no hit at all (false: the armour's own rule takes a point for every hit, which would make a tenth of
    /// a Bolter's 4 a quarter), one that does takes the whole points, his armour kept. Not while he stands stunned from a
    /// crash with his radiator open (<see cref="StoryChargePhase.Stunned"/>): then the trio's rounds bite as they did, the
    /// reward for luring him into a crate, a wall or a barrel. A barrel's blast has no dealer and is never held off.
    /// </summary>
    private bool StoryDent(Actor target, ref int damage, Actor? dealer)
    {
        if (Story is not { } run || run.Waves.Boss == 0 || target.Id != run.Waves.Boss || damage <= 0
            || dealer is not Machine own || !InTrio(run, own) || run.Waves.Phase == StoryChargePhase.Stunned)
            return true;
        var barrels = run.Barrels;
        barrels.Dent += damage;
        var whole = barrels.Dent / StoryBarrels.BolterOneIn;
        if (whole <= 0)
        {
            barrels.Shrugged++;
            // The view hears a round glance off, twice a second at most.
            if (Tick - barrels.ShrugCue >= TicksPerSecond / 2)
            {
                barrels.ShrugCue = Tick;
                StoryEvents.Cue(this, "boss shrug", target.Position, target.Id);
            }
            // He still knows who shot at him.
            ReactToHit(target, dealer);
            return false;
        }
        barrels.Dent -= whole * StoryBarrels.BolterOneIn;
        // Set whole, as the harm seam sets a share: raised by what the armour would absorb, which he then gets back (BarrelStruck).
        barrels.KeepArmour = target.Armour;
        damage = whole + Math.Max(0, target.Armour);
        return true;
    }

    // ---- going off ----------------------------------------------------------------------------------------

    /// <summary>
    /// After a hit in a story (<see cref="StoryStruck"/>): a barrel whose hit points are gone goes off where it stood, one a
    /// Grunt carries goes off in its arms when the Grunt is hit; before Old Iron is in the room and after he is down a barrel
    /// takes no harm at all. Old Iron gets the armour back that a hit let through spent.
    /// </summary>
    private void BarrelStruck(StoryRun run, Actor target)
    {
        var barrels = run.Barrels;
        if (barrels.KeepArmour is { } kept)
        {
            barrels.KeepArmour = null;
            if (!target.IsDead)
                target.Armour = kept;
        }
        if (target is Artefact barrel)
        {
            if (barrel.Type.Name != StoryBarrels.Type)
                return;
            if (!BarrelsLive(run))
                barrel.HitPoints = barrel.MaxHitPoints;
            else if (barrel.HitPoints <= 0)
                barrels.Pending.Add(barrel.Position);
            return;
        }
        if (target is not Machine grunt || CompanionSeat(grunt) is not { } seat || !run.Crew.Grunts.TryGetValue(seat.Value, out var companion)
            || !IsBarrel(companion.Carrying) || !BarrelsLive(run))
            return;
        var ahead = new Vector2(DetMath.Cos(grunt.Facing), DetMath.Sin(grunt.Facing));
        companion.Carrying = null;
        companion.Crate = null;
        if (companion.Step == CompanionStep.Pushing)
            companion.Step = CompanionStep.None;
        barrels.Pending.Add(grunt.Position + ahead * grunt.Radius);
    }

    /// <summary>A look of the barrels, once a tick with the armoury's: those set off since the last look go off.</summary>
    internal void UpdateBarrels(StoryRun run)
    {
        var barrels = run.Barrels;
        if (barrels.Pending.Count == 0)
            return;
        // What these set off in turn (a barrel beside them, one in a Grunt's arms) goes off at the next look.
        var now = barrels.Pending.ToList();
        barrels.Pending.Clear();
        foreach (var at in now)
            BarrelBlast(run, at);
    }

    /// <summary>
    /// A barrel goes off at a place: every machine whose edge is within <see cref="StoryBarrels.Radius"/> loses its share of
    /// its hit points whatever its armour (Old Iron <see cref="StoryBarrels.BossShare"/>, a hero of the trio its
    /// difficulty's, any other of the ship all), its armour left as it was; a barrel standing within
    /// <see cref="StoryBarrels.ChainRadius"/> is set off. The view hears "barrel blast".
    /// </summary>
    private void BarrelBlast(StoryRun run, Vector2 at)
    {
        var barrels = run.Barrels;
        barrels.Blasts++;
        StoryEvents.Cue(this, "barrel blast", at);
        foreach (var other in StandingBarrels())
        {
            if (Vector2.Distance(other.Position, at) <= StoryBarrels.ChainRadius)
                Damage(other, other.HitPoints + other.Armour + 1000, null);
        }
        foreach (var machine in Machines.Where(m => !m.IsDead && m.Inside is null && Vector2.Distance(m.Position, at) <= StoryBarrels.Radius + m.Radius)
            .OrderBy(m => m.Id).ToList())
        {
            var trio = InTrio(run, machine);
            var armour = machine.Armour;
            barrels.BlastShare = machine.Id == run.Waves.Boss ? StoryBarrels.BossShare
                : trio ? StoryBarrels.TrioShare(run.Options.Difficulty) : StoryBarrels.FoeShare;
            try
            {
                // No dealer: the harm seam vetoes the trio's own hits on itself, and a barrel is nobody's. The ship's losses are the trio's kills.
                Damage(machine, 1, trio ? null : run.Options.Race, null, StoryBarrels.Weapon);
            }
            finally
            {
                barrels.BlastShare = null;
            }
            if (!machine.IsDead && machine.Armour < armour)
                machine.Armour = armour;
        }
    }

    // ---- the charge ---------------------------------------------------------------------------------------

    /// <summary>The first standing barrel the boss's plough meets on a step of its run (the heroes' test, <see cref="ChargeRun"/>); null when none.</summary>
    private Artefact? BarrelInWay(Machine boss, Vector2 next, Vector2 way)
    {
        foreach (var barrel in StandingBarrels())
        {
            if (DistanceToSegment(barrel.Position, boss.Position, next) <= boss.Radius + BarrelReach && Vector2.Dot(barrel.Position - boss.Position, way) >= 0)
                return barrel;
        }
        return null;
    }

    /// <summary>How far a barrel reaches from its middle, for the plough (m): its corner.</summary>
    private const float BarrelReach = 0.85f;

    /// <summary>
    /// Whether what shuts a charge line is barrels alone: every place on it that the boss's class cannot stand on is open
    /// floor within its room of a barrel. The deck's grid shuts the cells round a barrel as round a crate, and without this
    /// he would never charge at a hero who stands behind one: the lure the barrels are there for.
    /// </summary>
    private bool BarrelsOnly(Vector2 from, Vector2 to, Mobility mobility)
    {
        var barrels = StandingBarrels();
        if (barrels.Count == 0)
            return false;
        var near = Mobility.Room(mobility.Size, Nav.GapScale) + 1.5f;
        var steps = (int)(Vector2.Distance(from, to) / (Nav.CellSize * 0.5f)) + 1;
        for (var i = 1; i <= steps; i++)
        {
            var p = Vector2.Lerp(from, to, i / (float)steps);
            if (Nav.IsFree(p, mobility))
                continue;
            if (!Nav.OnPlanet(p) || !Nav.IsGround(p, mobility) || !barrels.Any(b => Vector2.Distance(b.Position, p) <= near))
                return false;
        }
        return true;
    }

    // ---- the order ----------------------------------------------------------------------------------------

    /// <summary>
    /// The Locator's order to carry a barrel (a <see cref="StoryOrderCommand"/> to distract with
    /// <see cref="StoryBarrels.OrderTarget"/> for its target): of the computer's Grunts that stand and carry none, the one
    /// nearest a barrel of the store it can get to fetches it and sets it down at the order's point, or in Old Iron's way to
    /// the Locator where the point is no floor it can reach. Its last order stays: it goes back to it afterwards. An order to one seat
    /// sends that Grunt. Null when one goes, else why none does.
    /// </summary>
    private string? OrderBarrel(StoryRun run, StoryOrderCommand command)
    {
        if (!BarrelsLive(run))
            return "nothing to carry a barrel for";
        List<PlayerId> seats;
        if (command.Seat is { } one)
        {
            if (run.Seats.IndexOf(one) < 1)
                return "no such Grunt";
            if (!StoryBotPlays(one))
                return "a person plays that Grunt";
            seats = [one];
        }
        else
            seats = run.Seats.Skip(1).Where(StoryBotPlays).ToList();
        (PlayerId Seat, Machine Grunt, Artefact Barrel, float Distance)? best = null;
        foreach (var seat in seats)
        {
            if (HeroOf(seat) is not { } grunt || CompanionDown(seat) || CompanionDormant(seat) || run.Crew.Of(seat).Task == CompanionTask.Barrel)
                continue;
            if (FreeBarrel(run, seat, grunt) is not { } barrel)
                continue;
            var distance = Vector2.Distance(barrel.Position, grunt.Position);
            if (best is null || distance < best.Value.Distance)
                best = (seat, grunt, barrel, distance);
        }
        if (best is not { } pick)
            return StoreBarrels().Count == 0 ? "the barrel store is empty" : "no Grunt is free to carry a barrel";
        var companion = run.Crew.Of(pick.Seat);
        EndJob(run, companion);
        companion.Task = CompanionTask.Barrel;
        companion.Point = command.Point;
        companion.Back = pick.Grunt.Position;
        companion.Crate = pick.Barrel.Id;
        companion.Step = CompanionStep.ToPile;
        companion.StepUntil = Tick + BarrelTripSeconds * TicksPerSecond;
        // Where the Locator pointed if the Grunt's way gets it near there (a place by a wall or a crate has no room for the
        // Grunt itself: it sets the barrel down toward it from as near as it gets), else into Old Iron's way.
        companion.Place = Nav.OnPlanet(command.Point) && Nav.IsGround(command.Point, Mobility.Land) && CompanionReaches(pick.Grunt, command.Point, PointReach)
            ? null : StoryBarrels.AtBoss;
        CompanionBark(run, pick.Seat, CompanionBarks.Cue.Barrel, urgent: true);
        return null;
    }

    /// <summary>How near the place the Locator pointed at a Grunt's way must get it for the barrel to go there (m).</summary>
    public const float PointReach = 6;

    /// <summary>How long a trip of the barrel's carrier may take before it gives the job up (s): the armoury's far corner and back at a carrier's pace.</summary>
    public const int BarrelTripSeconds = 60;

    /// <summary>The store's barrel nearest a Grunt that no other Grunt goes for and this one can get to; null when none.</summary>
    internal Artefact? FreeBarrel(StoryRun run, PlayerId seat, Machine grunt) =>
        StoreBarrels().OrderBy(b => Vector2.DistanceSquared(b.Position, grunt.Position)).ThenBy(b => b.Id)
            .FirstOrDefault(b => !run.Crew.Grunts.Values.Any(c => c.Seat != seat && c.Crate == b.Id)
                && CompanionReaches(grunt, b.Position, b.Radius + grunt.Radius + 3));

    /// <summary>
    /// Where a Grunt sets its barrel down: the nearest of the places a barrel's length before it, toward
    /// <paramref name="toward"/> first and then round it, that is open floor with no machine on it; null when it is hemmed in.
    /// </summary>
    internal Vector2? BarrelSpot(Machine grunt, CarriedCrate barrel, Vector2 toward)
    {
        var size = Reach(barrel);
        var way = toward - grunt.Position;
        var facing = way.LengthSquared() > 1e-4f ? DetMath.Atan2(way.Y, way.X) : grunt.Facing;
        foreach (var turn in (ReadOnlySpan<float>)[0, 0.5f, -0.5f, 1, -1, 1.5f, -1.5f, 2, -2, 2.5f, -2.5f, MathF.PI])
        {
            var angle = facing + turn;
            var at = grunt.Position + new Vector2(DetMath.Cos(angle), DetMath.Sin(angle)) * (grunt.Radius + size + PushAhead);
            if (Nav.OnPlanet(at) && Nav.IsFree(at, Mobility.Land)
                && !Machines.Any(m => !m.IsDead && m.Inside is null && Vector2.Distance(m.Position, at) < m.Radius + size))
                return at;
        }
        return null;
    }

    /// <summary>
    /// A Grunt lets go of the barrel it carries (its job ended, a person took its seat): set down before it where there is
    /// room, else back where it was taken. A crate goes back on its pile (<see cref="EndJob"/>); a barrel carried half way
    /// across the armoury stays where the fight is.
    /// </summary>
    private void SetBarrelDown(Companion companion, CarriedCrate barrel)
    {
        var at = HeroOf(companion.Seat) is { } grunt
            ? BarrelSpot(grunt, barrel, grunt.Position + new Vector2(DetMath.Cos(grunt.Facing), DetMath.Sin(grunt.Facing))) ?? barrel.From
            : barrel.From;
        SetCrate(barrel, at);
        StoryEvents.Cue(this, "barrel set", at);
    }
}
