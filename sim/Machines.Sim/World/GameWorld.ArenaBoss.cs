using System.Globalization;
using System.Numerics;
using Machines.Sim.Combat;
using Machines.Sim.Survival;

namespace Machines.Sim.World;

/// <summary>
/// The bosses of a growing arena (docs/KAMPF-PLAN.md, section 6). Neither fires a gun: all they do is an attack whose ground is
/// marked first, so that whoever drives out of it in time takes nothing. Nothing from outside the circle about their lair hurts
/// them, and one lured away or left alone loses its patience and goes home. The Gorilla is to be taken from behind, where its
/// core glows after its attacks; the Bumblebee while its blue ball charges and while it cools down on the ground.
/// </summary>
public sealed partial class GameWorld
{
    public const string BossPunch = "bosspunch", BossRocket = "bossrocket", BossSweep = "bosssweep", BossBall = "bossball", BossField = "bossfield",
        BossFlight = "bossflight", BossSting = "bosssting";

    private static int LifeOf(Machine machine) => machine.HitPoints + machine.Armour;

    private static int WholeLife(Machine machine) => machine.MaxHitPoints + machine.MaxArmour;

    private static Vector2 Ahead(float facing) => new(DetMath.Cos(facing), DetMath.Sin(facing));

    private void UpdateBossFight(ArenaRun arena)
    {
        if (arena.BossMachine is { IsDead: true } fallen)
        {
            BossFell(arena, fallen);
            return;
        }
        if ((arena.BossMachine ?? BossComes(arena)) is not { } boss)
            return;
        var (lair, fight) = (arena.Map.Boss, arena.Fight!);
        if (fight.BurstBy is { } burster)
            Burst(arena, fight, boss, burster);
        if (boss.IsDead)
            return;
        if (fight.GoesHome)
        {
            GoHome(arena, fight, boss);
            return;
        }
        var near = HeroesInCircle(arena);
        if (near.Exists(h => Vector2.Distance(h.Position, boss.Position) <= BossWakes))
            fight.FoughtAt = Time;
        if (!fight.Awake)
        {
            if (Time - fight.FoughtAt > Dt * 2)
                return;
            fight.Awake = true;
            fight.NextAt = Time + 1.5f;
        }
        var fought = near.Count > 0 && Time - fight.FoughtAt <= ArenaBosses.Forgets;
        var patient = fought && Vector2.Distance(boss.Position, lair.Position) <= ArenaBosses.Far;
        fight.Patience = Math.Clamp(fight.Patience + (patient ? Dt / ArenaBosses.PatienceBack : -Dt / ArenaBosses.PatienceTime), 0, 1);
        if (fight.Patience <= 0)
        {
            CallOff(arena, fight, boss);
            fight.GoesHome = true;
            Raise(new GameEvent(GameEventKind.ArenaBossAway, boss.Id, boss.Position, Detail: fight.Kind.Id));
            return;
        }
        if (Tick % 20 == 0)
        {
            foreach (var player in fight.Hurt.Keys.ToList())
                fight.Hurt[player] *= 0.85f;
        }
        if (fight.Attack.Length > 0 && Came(fight.AttackUntil))
            fight.Attack = "";
        if (fight.Slumped(Time))
            return;
        if (fight.Kind.Id == ArenaBosses.Gorilla)
            UpdateGorilla(arena, fight, boss, near);
        else
            UpdateBumblebee(arena, fight, boss, near);
    }

    /// <summary>The next boss is announced, and comes when its time has.</summary>
    private Machine? BossComes(ArenaRun arena)
    {
        var (lair, kind) = (arena.Map.Boss, arena.NextBoss);
        if (!arena.BossTold && Came(arena.BossAt - ArenaBosses.Announced))
        {
            arena.BossTold = true;
            Raise(new GameEvent(GameEventKind.ArenaBossComing, 0, lair.Position, (int)MathF.Ceiling(MathF.Max(0, arena.BossAt - Time)), kind.Id));
        }
        if (Time < arena.BossAt)
            return null;
        var boss = AddArenaMachine(arena.Map.Neutral, lair.Position, kind.Machine, 1 + ArenaBalance.BossGrowth * arena.BossCame, null);
        boss.Facing = lair.Turn * MathF.PI / 180;
        arena.BossCame++;
        arena.BossTold = false;
        (arena.BossMachine, arena.Boss, arena.BossHitAt, arena.Fight) = (boss, boss.Id, float.NegativeInfinity, new ArenaBossFight(kind, boss.Id));
        Raise(new GameEvent(GameEventKind.ArenaBossCame, boss.Id, boss.Position, Detail: kind.Id));
        return boss;
    }

    private void BossFell(ArenaRun arena, Machine fallen)
    {
        var kind = arena.Fight!.Kind;
        var team = fallen.LastHitBy is { } by ? Battle!.TeamOf(by) : -1;
        Raise(new GameEvent(GameEventKind.ArenaBossFell, fallen.Id, fallen.Position, team >= 0 ? team : null, kind.Id,
            By: fallen.LastHitByPlayer is { } last && arena.Heroes.ContainsKey(last) ? last : null));
        arena.Zones.RemoveAll(z => z.Team < 0);
        (arena.BossMachine, arena.Boss, arena.Fight) = (null, null, null);
        arena.BossAt = Time + ArenaBalance.BossAgain;
        if (team < 0)
            return;
        arena.BoostUntil[team] = Time + ArenaBalance.BossBoost;
        arena.BoostOf[team] = kind;
        foreach (var player in Battle!.Members[team])
            Reward(player, kind.Machine.Credits, kind.Machine.Xp, fallen.Position);
    }

    /// <summary>The heroes in the boss' circle, in the order of their players.</summary>
    private List<Machine> HeroesInCircle(ArenaRun arena) => arena.Heroes.Select(h => HeroOf(h.Key)).OfType<Machine>()
        .Where(m => !m.IsDead && m.Inside is null && Vector2.Distance(m.Position, arena.Map.Boss.Position) <= arena.Map.Boss.Leash).ToList();

    /// <summary>The one it turns to: who has lately hurt it most, else the nearest.</summary>
    private static Machine? Threat(ArenaBossFight fight, Machine boss, List<Machine> near) => near
        .OrderByDescending(h => fight.Hurt.GetValueOrDefault(h.Owner.Value)).ThenBy(h => Vector2.DistanceSquared(h.Position, boss.Position)).ThenBy(h => h.Id).FirstOrDefault();

    /// <summary>It stops where it is; its driving begins anew.</summary>
    private void Halt(Machine boss)
    {
        if (boss.Order is IdleOrder && boss.Path.Count == 0)
            return;
        if (_motion.TryGetValue(boss.Id, out var rolling))
        {
            AnnounceStop(boss, rolling);
            StopDead(rolling);
        }
        StartAfresh(boss);
    }

    private static void TurnBoss(Machine boss, Vector2 to, float rate)
    {
        if (to.LengthSquared() < 1e-4f)
            return;
        var most = rate * MathF.PI / 180 * Dt;
        boss.Facing += Math.Clamp(MathF.IEEERemainder(DetMath.Atan2(to.Y, to.X) - boss.Facing, 2 * MathF.PI), -most, most);
    }

    /// <summary>Its attack ends without coming to anything, marks and all.</summary>
    private void CallOff(ArenaRun arena, ArenaBossFight fight, Machine boss)
    {
        arena.Zones.RemoveAll(z => z.Team < 0 && z.Kind != BossField);
        // One that is called off in the middle of a flight comes down on ground it can set out from again.
        if (fight.Attack == BossFlight)
            boss.Position = Landing(boss, boss.Position);
        fight.Attack = "";
        (fight.BallFrom, fight.BallUntil) = (float.PositiveInfinity, float.NegativeInfinity);
        (fight.CoreFrom, fight.CoreUntil) = (float.PositiveInfinity, float.NegativeInfinity);
        (fight.LandedFrom, fight.LandedUntil) = (float.PositiveInfinity, float.NegativeInfinity);
        fight.BehindSince = float.PositiveInfinity;
        Halt(boss);
    }

    /// <summary>Out of patience it drives home, hard to hurt, and mends until it is whole; then it waits as at the start.</summary>
    private void GoHome(ArenaRun arena, ArenaBossFight fight, Machine boss)
    {
        var home = arena.Map.Boss.Position;
        var there = Vector2.Distance(boss.Position, home) <= 4;
        if (there)
            Halt(boss);
        else if (boss.Order is not MoveOrder)
            Send(boss, new MoveOrder(home), home);
        AddHitPoints(boss, boss.MaxHitPoints * ArenaBosses.HomeMend * Dt);
        if (boss.Armour < boss.MaxArmour)
            boss.ArmourRegen += boss.MaxArmour * ArenaBosses.HomeMend * Dt;
        if (!there || boss.HitPoints < boss.MaxHitPoints)
            return;
        (fight.GoesHome, fight.Awake, fight.Patience, fight.FoughtAt) = (false, false, 1, float.NegativeInfinity);
        fight.Hurt.Clear();
    }

    /// <summary>The core or the ball has burst: that costs it a good part of its life and the attack it was at.</summary>
    private void Burst(ArenaRun arena, ArenaBossFight fight, Machine boss, PlayerId by)
    {
        fight.BurstBy = null;
        var core = fight.Kind.Id == ArenaBosses.Gorilla;
        CallOff(arena, fight, boss);
        fight.SlumpUntil = Time + (core ? ArenaBosses.CoreSlump : 1);
        fight.NextAt = fight.SlumpUntil + 1.2f;
        Raise(new GameEvent(GameEventKind.ArenaBossBurst, boss.Id, boss.Position, Detail: core ? "core" : "ball", Player: by));
        Damage(boss, (int)MathF.Round(WholeLife(boss) * (core ? ArenaBosses.CoreBurst : ArenaBosses.BallBurst)), Players.RaceOf(by), weapon: SkillWeapon, player: by);
    }

    // ---- the Gorilla -------------------------------------------------------------------------------

    private void UpdateGorilla(ArenaRun arena, ArenaBossFight fight, Machine boss, List<Machine> near)
    {
        var ahead = Ahead(boss.Facing);
        if (!near.Exists(h => Vector2.Distance(h.Position, boss.Position) <= ArenaBosses.SweepRadius && BossSide(boss, h.Position) < 0))
            fight.BehindSince = float.PositiveInfinity;
        else if (fight.BehindSince > Time)
            fight.BehindSince = Time;
        // While it winds up it stands and does not turn: who goes round it is safe.
        if (fight.Attack.Length > 0 || Threat(fight, boss, near) is not { } threat)
            return;
        if (Came(fight.NextAt))
        {
            Halt(boss);
            if (Time - fight.BehindSince > ArenaBosses.SweepAfter)
            {
                fight.BehindSince = float.PositiveInfinity;
                Mark(arena, BossSweep, boss.Position, ahead, ArenaBosses.SweepRadius, ArenaBosses.SweepWarns);
                Begin(fight, boss, BossSweep, ArenaBosses.SweepWarns, 1.5f);
                return;
            }
            var low = LifeOf(boss) < WholeLife(boss) * ArenaBosses.Low;
            var lasts = 0f;
            // Every third attack is the rockets whoever stands before it, and every one while nobody does.
            var punches = fight.Count % 3 != 2 && near.Exists(h => InCone(h.Position, boss.Position, ahead, ArenaBosses.PunchReach - 1, ArenaBosses.PunchHalf - 4));
            if (punches)
            {
                Mark(arena, BossPunch, boss.Position, ahead, ArenaBosses.PunchReach, ArenaBosses.PunchWarns, half: ArenaBosses.PunchHalf);
                lasts = ArenaBosses.PunchWarns;
            }
            if (!punches || low)
            {
                Rain(arena, boss, near, lasts);
                lasts += ArenaBosses.RocketWarns;
            }
            Begin(fight, boss, punches ? BossPunch : BossRocket, lasts, 2.4f);
            fight.CoreLoad = 0;
            fight.CoreFrom = Time + lasts;
            fight.CoreUntil = fight.CoreFrom + (low ? ArenaBosses.CoreTimeLow : ArenaBosses.CoreTime);
            return;
        }
        // It walks up to whoever hurt it most and turns to them, slowly.
        var (lair, to, goal) = (arena.Map.Boss, threat.Position - boss.Position, threat.Position);
        if (Vector2.Distance(goal, lair.Position) > lair.Leash - 5)
            goal = lair.Position + Vector2.Normalize(goal - lair.Position) * (lair.Leash - 5);
        if (to.Length() > ArenaBosses.PunchReach - 5 && Vector2.Distance(goal, boss.Position) > 6)
        {
            if (Tick % 10 == 0 && (boss.Order is not MoveOrder move || Vector2.Distance(move.Target, goal) > 6))
                Send(boss, new MoveOrder(goal), goal);
            return;
        }
        Halt(boss);
        TurnBoss(boss, to, ArenaBosses.Turn);
    }

    /// <summary>
    /// Five rockets come down: two at the hero farthest off, one at each other's place, and what is left about the boss. The two
    /// at one hero lie side by side, so that the way out is always on the other side.
    /// </summary>
    private void Rain(ArenaRun arena, Machine boss, List<Machine> near, float after)
    {
        var farthest = near.OrderByDescending(h => Vector2.DistanceSquared(h.Position, boss.Position)).ThenBy(h => h.Id).First();
        var turn = Random.NextSingle() * MathF.Tau;
        List<Vector2> aims = [farthest.Position, farthest.Position + Ahead(turn) * (ArenaBosses.RocketRadius * 1.7f)];
        aims.AddRange(near.Where(h => h != farthest).Take(ArenaBosses.Rockets - 2).Select(h => h.Position));
        while (aims.Count < ArenaBosses.Rockets)
        {
            turn += MathF.Tau * 0.38f;
            aims.Add(boss.Position + Ahead(turn) * (14 + 12 * Random.NextSingle()));
        }
        for (var i = 0; i < aims.Count; i++)
            Mark(arena, BossRocket, aims[i], Vector2.UnitX, ArenaBosses.RocketRadius, after + ArenaBosses.RocketWarns - (aims.Count - 1 - i) * ArenaBosses.RocketApart, from: after);
    }

    // ---- the Bumblebee -----------------------------------------------------------------------------

    private void UpdateBumblebee(ArenaRun arena, ArenaBossFight fight, Machine boss, List<Machine> near)
    {
        if (fight.Attack == BossFlight)
        {
            Fly(fight, boss);
            return;
        }
        if (fight.Landed(Time) || Threat(fight, boss, near) is not { } threat)
            return;
        if (fight.Attack == BossBall && !fight.BallLaid && Came(fight.BallFrom + ArenaBosses.BallCharges))
        {
            fight.BallLaid = true;
            LayBalls(arena, boss, near, threat);
        }
        if (fight.Attack.Length == 0 && Came(fight.NextAt))
        {
            Halt(boss);
            switch (fight.Count % 4)
            {
                case 0:
                    var falls = ArenaBosses.BallCharges + ArenaBosses.BallWarns;
                    (fight.BallFrom, fight.BallUntil, fight.BallLoad, fight.BallLaid) = (Time, Time + falls, 0, false);
                    Begin(fight, boss, BossBall, falls, 1.2f);
                    break;
                case 2:
                    SetOut(arena, fight, boss, threat);
                    break;
                default:
                    Sting(arena, fight, boss, near[fight.Count / 2 % near.Count]);
                    break;
            }
            return;
        }
        var to = threat.Position - boss.Position;
        TurnBoss(boss, to, 120);
        // It keeps away from whoever is after it, on the far side of its lair.
        var lair = arena.Map.Boss.Position;
        var off = threat.Position - lair;
        var goal = off.LengthSquared() > 1 ? lair - Vector2.Normalize(off) * 12 : lair;
        if (fight.Attack.Length == 0 && Tick % 10 == 0 && to.Length() < 34 && Vector2.Distance(goal, boss.Position) > 9
            && (boss.Order is not MoveOrder move || Vector2.Distance(move.Target, goal) > 8))
            Send(boss, new MoveOrder(goal), goal);
    }

    /// <summary>Six stings fly at a hero along a narrow strip.</summary>
    private void Sting(ArenaRun arena, ArenaBossFight fight, Machine boss, Machine prey)
    {
        var way = prey.Position - boss.Position;
        var length = MathF.Max(12, way.Length() + 8);
        way = way.LengthSquared() > 1e-4f ? Vector2.Normalize(way) : Ahead(boss.Facing);
        boss.Facing = DetMath.Atan2(way.Y, way.X);
        var lasts = ArenaBosses.Stings * ArenaBosses.StingEvery;
        Mark(arena, BossSting, boss.Position + way * (length / 2), way, ArenaBosses.StingWidth, ArenaBosses.StingWarns, lasts, length);
        Begin(fight, boss, BossSting, ArenaBosses.StingWarns + lasts, 1.3f);
    }

    /// <summary>The ground of the ball, or of two below <see cref="ArenaBosses.Low"/>: those always leave a clear strip between them.</summary>
    private void LayBalls(ArenaRun arena, Machine boss, List<Machine> near, Machine threat)
    {
        var first = threat.Position;
        Mark(arena, BossBall, first, Vector2.UnitX, ArenaBosses.BallRadius, ArenaBosses.BallWarns);
        if (LifeOf(boss) >= WholeLife(boss) * ArenaBosses.Low)
            return;
        var other = near.Where(h => Vector2.Distance(h.Position, first) >= ArenaBosses.BallApart).OrderBy(h => h.Id).FirstOrDefault();
        var away = arena.Map.Boss.Position - first;
        away = away.LengthSquared() > 1 ? Vector2.Normalize(away) : Vector2.UnitX;
        Mark(arena, BossBall, other?.Position ?? first + away * ArenaBosses.BallApart, Vector2.UnitX, ArenaBosses.BallRadius, ArenaBosses.BallWarns);
    }

    /// <summary>It picks the strip of a flight, through whoever hurt it most and never far from its lair, and marks it.</summary>
    private void SetOut(ArenaRun arena, ArenaBossFight fight, Machine boss, Machine threat)
    {
        var lair = arena.Map.Boss.Position;
        var middle = threat.Position;
        if (Vector2.Distance(middle, lair) > 20)
            middle = lair + Vector2.Normalize(middle - lair) * 20;
        var way = middle - boss.Position;
        way = way.LengthSquared() > 1 ? Vector2.Normalize(way) : Ahead(boss.Facing);
        fight.FlightAt = boss.Position;
        fight.FlightStart = middle - way * (ArenaBosses.FlightLength / 2);
        fight.FlightEnd = middle + way * (ArenaBosses.FlightLength / 2);
        var lasts = ArenaBosses.FlightBombs * ArenaBosses.FlightEvery;
        Mark(arena, BossFlight, middle, way, ArenaBosses.FlightWidth, ArenaBosses.FlightWarns, lasts, ArenaBosses.FlightLength);
        Begin(fight, boss, BossFlight, ArenaBosses.FlightWarns + lasts, ArenaBosses.LandedTime + 1);
        fight.LandedFrom = fight.AttackUntil;
        fight.LandedUntil = fight.LandedFrom + ArenaBosses.LandedTime;
    }

    /// <summary>To the beginning of its strip while that is marked, then along it, and down at its end.</summary>
    private void Fly(ArenaBossFight fight, Machine boss)
    {
        var since = Time - fight.AttackFrom;
        TurnBoss(boss, fight.FlightEnd - fight.FlightStart, 240);
        if (since < ArenaBosses.FlightWarns)
        {
            var t = since / ArenaBosses.FlightWarns;
            boss.Position = Vector2.Lerp(fight.FlightAt, fight.FlightStart, t * t * (3 - 2 * t));
            return;
        }
        boss.Position = Vector2.Lerp(fight.FlightStart, fight.FlightEnd, Math.Clamp((since - ArenaBosses.FlightWarns) / (ArenaBosses.FlightBombs * ArenaBosses.FlightEvery), 0, 1));
        if (Came(fight.AttackUntil - Dt))
            boss.Position = Landing(boss, fight.FlightEnd);
    }

    /// <summary>
    /// How much lower than its model hangs over its place the Bumblebee flies: some way while it fights, so that whoever is near
    /// still sees it, and down to the ground while it cools there.
    /// </summary>
    private float BossHeight(ArenaBossFight fight)
    {
        if (fight.Kind.Id != ArenaBosses.Bumblebee)
            return 0;
        const float Flies = -5, Sits = -14.3f, Falls = 0.5f, Rises = 0.9f;
        var down = fight.Landed(Time) ? Math.Clamp((Time - fight.LandedFrom) / Falls, 0, 1)
            : Time >= fight.LandedUntil ? 1 - Math.Clamp((Time - fight.LandedUntil) / Rises, 0, 1) : 0;
        // A burst drops it halfway for a moment.
        if (fight.Slumped(Time))
            down = MathF.Max(down, 0.5f * Math.Clamp((fight.SlumpUntil - Time) * 3, 0, 1));
        down = down * down * (3 - 2 * down);
        return Flies + (Sits - Flies) * down;
    }

    // ---- the marks ---------------------------------------------------------------------------------

    private void Begin(ArenaBossFight fight, Machine boss, string attack, float lasts, float pause)
    {
        (fight.Attack, fight.AttackFrom, fight.AttackUntil) = (attack, Time, Time + lasts);
        fight.NextAt = fight.AttackUntil + pause;
        fight.Count++;
        Raise(new GameEvent(GameEventKind.ArenaBossAttacks, boss.Id, boss.Position, Detail: attack));
    }

    /// <summary>Marks the ground of an attack, seen from <paramref name="from"/> seconds on, struck after <paramref name="strike"/>.</summary>
    private void Mark(ArenaRun arena, string kind, Vector2 at, Vector2 way, float radius, float strike, float lasts = 0, float length = 0, float half = 0, float from = 0) =>
        arena.Zones.Add(new ArenaZone(arena.NextZone++, kind, ArenaRun.Nobody, -1, way, length, radius, Time + from, Time + strike, Time + strike + lasts, 1) { At = at, Half = half });

    private static bool InCone(Vector2 place, Vector2 tip, Vector2 way, float reach, float half)
    {
        var to = place - tip;
        var distance = to.Length();
        return distance <= reach && (distance < 0.5f || Vector2.Dot(to / distance, way) >= DetMath.Cos(half * MathF.PI / 180));
    }

    /// <summary>Whether a place lies on a mark, or so near it: the middle of a machine counts, so that half out of it is out of it.</summary>
    public static bool Covers(ArenaZone zone, Vector2 place, float margin = 0)
    {
        if (zone.Half > 0)
            return InCone(place, zone.At, zone.Way, zone.Radius + margin, zone.Half + margin * 4);
        var to = place - zone.At;
        return zone.Length > 0
            ? MathF.Abs(Vector2.Dot(to, zone.Way)) <= zone.Length / 2 + margin && MathF.Abs(to.X * zone.Way.Y - to.Y * zone.Way.X) <= zone.Radius + margin
            : to.Length() <= zone.Radius + margin;
    }

    /// <summary>What a mark of a boss' does this tick.</summary>
    private void UpdateBossZone(ArenaRun arena, ArenaZone zone)
    {
        if (arena.BossMachine is not { IsDead: false } boss)
            return;
        switch (zone.Kind)
        {
            case BossPunch when Came(zone.StrikeAt):
                foreach (var victim in Under(v => Covers(zone, v)))
                {
                    Hit(victim, ArenaBosses.PunchDamage);
                    if (victim.IsDead)
                        continue;
                    var status = StatusOf(victim);
                    var before = status.StunUntil;
                    Stun(victim, ArenaBosses.PunchLift);
                    if (status.StunUntil > before)
                        (status.LiftFrom, status.LiftUntil) = (Time, status.StunUntil);
                }
                Lands(zone.At + zone.Way * (zone.Radius * 0.55f));
                break;
            case BossRocket when Came(zone.StrikeAt):
                HitAll(ArenaBosses.RocketDamage);
                break;
            case BossBall when Came(zone.StrikeAt):
                HitAll(ArenaBosses.BallDamage);
                Mark(arena, BossField, zone.At, zone.Way, zone.Radius, 0, ArenaBosses.FieldTime);
                break;
            case BossSweep when Came(zone.StrikeAt):
                foreach (var victim in Under(v => Covers(zone, v)))
                {
                    Hit(victim, ArenaBosses.SweepDamage);
                    var away = victim.Position - zone.At;
                    if (!victim.IsDead)
                        Throw(victim, (away.LengthSquared() > 0.01f ? Vector2.Normalize(away) : zone.Way) * ArenaBosses.SweepPush, 0);
                }
                Lands(zone.At);
                break;
            case BossField when (Tick + zone.Id) % 5 == 0:
                foreach (var victim in Under(v => Covers(zone, v)))
                    Slow(victim, ArenaBosses.FieldSlow, 0.4f);
                break;
            case BossFlight:
                while (zone.Done < ArenaBosses.FlightBombs && Came(zone.StrikeAt + (zone.Done + 0.5f) * ArenaBosses.FlightEvery))
                {
                    var part = zone.Length / ArenaBosses.FlightBombs;
                    var middle = zone.At + zone.Way * ((zone.Done + 0.5f) * part - zone.Length / 2);
                    zone.Done++;
                    foreach (var victim in Under(v => MathF.Abs(Vector2.Dot(v - middle, zone.Way)) <= part / 2 && Covers(zone, v)))
                    {
                        if (zone.Struck.Contains(victim.Id))
                            continue;
                        zone.Struck.Add(victim.Id);
                        Hit(victim, ArenaBosses.FlightDamage);
                    }
                    Lands(middle);
                }
                break;
            case BossSting:
                while (zone.Done < ArenaBosses.Stings && Came(zone.StrikeAt + zone.Done * ArenaBosses.StingEvery))
                {
                    zone.Done++;
                    HitAll(ArenaBosses.StingDamage);
                }
                break;
        }

        void HitAll(float share)
        {
            foreach (var victim in Under(v => Covers(zone, v)))
                Hit(victim, share);
            Lands(zone.At);
        }

        List<Machine> Under(Func<Vector2, bool> covered) =>
            Machines.Where(m => m != boss && !m.IsDead && m.Inside is null && AreEnemies(boss.Race, m.Race) && covered(m.Position)).OrderBy(m => m.Id).ToList();

        void Hit(Machine victim, float share) =>
            Damage(victim, Math.Max(1, (int)MathF.Round(WholeLife(victim) * share)), boss.Race, boss, SkillWeapon);

        void Lands(Vector2 at) =>
            Raise(new GameEvent(GameEventKind.ArenaSkillLanded, boss.Id, at, zone.Id, $"{zone.Kind}:{zone.Radius.ToString("0.0", CultureInfo.InvariantCulture)}"));
    }

    // ---- being hurt --------------------------------------------------------------------------------

    /// <summary>
    /// What a hit on a boss comes to by where it is dealt from: nothing from outside the circle about its lair, little on its way
    /// home, half from the Gorilla's front and more from behind, more on a Bumblebee that sits on the ground.
    /// </summary>
    /// <returns>False if nothing gets through.</returns>
    private bool BossTakes(ArenaRun arena, Machine boss, Actor? dealer, ref float share)
    {
        if (arena.Fight is not { } fight)
            return true;
        var lair = arena.Map.Boss;
        if (dealer is not null && Vector2.Distance(dealer.Position, lair.Position) > lair.Leash)
        {
            if (Time - fight.ShieldedAt > 0.4f)
            {
                Raise(new GameEvent(GameEventKind.ArenaBossShielded, boss.Id, lair.Position + Vector2.Normalize(dealer.Position - lair.Position) * lair.Leash, Player: dealer.Owner));
                fight.ShieldedAt = Time;
            }
            return false;
        }
        if (fight.GoesHome)
            share *= ArenaBosses.HomeShare;
        else if (dealer is not null && fight.Kind.Id == ArenaBosses.Gorilla)
            share *= BossSide(boss, dealer.Position) switch { > 0 => ArenaBosses.FrontShare, < 0 => ArenaBosses.BackShare, _ => 1 };
        else if (fight.Landed(Time))
            share *= ArenaBosses.LandedShare;
        return true;
    }

    /// <summary>Which side of a machine a place lies on: 1 before it, -1 behind it, 0 beside it, each a third of the way round.</summary>
    public static int BossSide(Machine boss, Vector2 from)
    {
        var to = from - boss.Position;
        if (to.LengthSquared() < 1e-4f)
            return 0;
        var cos = Vector2.Dot(Vector2.Normalize(to), Ahead(boss.Facing));
        return cos >= 0.5f ? 1 : cos <= -0.5f ? -1 : 0;
    }

    /// <summary>A boss has lost so much to a hero: it remembers whom to turn to, and its core or its ball loads up.</summary>
    private void BossHurt(ArenaRun arena, Machine boss, int lost, PlayerId player)
    {
        if (arena.Fight is not { GoesHome: false } fight || lost <= 0)
            return;
        fight.FoughtAt = Time;
        fight.Hurt[player.Value] = fight.Hurt.GetValueOrDefault(player.Value) + lost;
        if (boss.IsDead || HeroOf(player) is not { } hero)
            return;
        var whole = WholeLife(boss);
        if (fight.CoreGlows(Time) && fight.CoreLoad < 1 && BossSide(boss, hero.Position) < 0
            && (fight.CoreLoad = MathF.Min(1, fight.CoreLoad + lost / (whole * ArenaBosses.CoreLoad))) >= 1)
            fight.BurstBy = player;
        if (fight.BallCharges(Time) && fight.BallLoad < 1 && (fight.BallLoad = MathF.Min(1, fight.BallLoad + lost / (whole * ArenaBosses.BallLoad))) >= 1)
            fight.BurstBy = player;
    }
}
