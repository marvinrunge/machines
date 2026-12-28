using System.Numerics;
using Machines.Import.Model;
using Machines.Sim;
using Machines.Sim.Combat;
using Machines.Sim.Survival;
using Machines.Sim.World;

namespace Machines.Tests.Sim;

/// <summary>The bosses of a growing arena: who comes when, what hurts them and from where, their attacks and what they leave.</summary>
public class ArenaBossTests
{
    /// <summary>An arena past its opening with everyone at the wheel, far from the boss that has come and still sleeps.</summary>
    private static (GameWorld World, Machine Boss, ArenaBossFight Fight) New(string kind, bool bots = false, int level = 9)
    {
        var options = new BattleOptions { TeamSize = 3, TeamA = [Race.Red], TeamB = [Race.Blue], Arena = new ArenaOptions { Growth = true, Boss = kind, Level = level } };
        var seats = BattleSeats.Of(options);
        string[] chassis = ["grunt3", "knight4", "ballista3"];
        var given = seats.Select((s, i) => new BattleHero(s.Race, $"H{i}", chassis[i % 3], [], Bot: bots, Player: s.Player)).ToList();
        var ground = ArenaCatalogue.Ground("arena")!;
        var table = new PlayerTable(seats.Select((s, i) => new PlayerSeat(s.Player, s.Race, bots ? PlayerKind.Bot : PlayerKind.Human, $"H{i}")));
        var world = MatchSetup.Create(Arenas.Data, ground.Scenario, ground.Planet, table, 5, new MatchOptions { Battle = options with { Heroes = given }, FogOfWar = false });
        if (!bots)
        {
            foreach (var player in world.Battle!.Members.SelectMany(m => m))
                world.HeroOf(player)!.DrivenByPlayer = true;
        }
        Battles.Run(world, BattleBalance.Opening + ArenaCatalogue.TriedBossAfter + 0.2f);
        return (world, world.Find<Machine>(world.Arena!.Boss!.Value)!, world.Arena.Fight!);
    }

    private static Vector2 Lair(GameWorld world) => world.Arena!.Map.Boss.Position;

    private static Vector2 Way(Machine boss, float degrees)
    {
        var angle = boss.Facing + degrees * MathF.PI / 180;
        return new Vector2(MathF.Cos(angle), MathF.Sin(angle));
    }

    private static int Life(Machine machine) => machine.HitPoints + machine.Armour;

    /// <summary>What a hit of 200 from a hero at a place takes off the boss.</summary>
    private static int Hit(GameWorld world, Machine boss, Vector2 from, int damage = 200)
    {
        var hero = Arenas.Hero(world, 0, 0);
        hero.Position = from;
        var before = Life(boss);
        world.Damage(boss, damage, hero.Race, hero, player: hero.Owner);
        return before - Life(boss);
    }

    /// <summary>Runs until a mark of a kind lies on the ground, and returns it.</summary>
    private static ArenaZone Await(GameWorld world, string kind, float most = 40, Action? each = null)
    {
        for (var i = 0; i < most / GameWorld.Dt; i++)
        {
            if (world.Arena!.Zones.Find(z => z.Kind == kind && z.From <= world.Time) is { } zone)
                return zone;
            each?.Invoke();
            world.Step();
        }
        Assert.Fail($"no {kind}");
        return null!;
    }

    [Fact]
    public void The_two_take_turns_are_announced_and_leave_each_its_own_gift()
    {
        var (world, boss, fight) = New(ArenaBosses.Bumblebee);
        var arena = world.Arena!;
        Assert.Equal((ArenaBosses.Bumblebee, ArenaBosses.Gorilla), (fight.Kind.Id, arena.NextBoss.Id));
        var player = Arenas.Player(world, 0, 0);
        var hero = Arenas.Hero(world, 0, 0);
        hero.Position = Lair(world) + new Vector2(20, 0);
        for (var i = 0; i < 60 && !boss.IsDead; i++)
            world.Damage(boss, 1_000_000, Race.Red, hero, player: player);
        var events = Battles.Run(world, 0.2f);
        Assert.Contains(events, e => e.Kind == GameEventKind.ArenaBossFell && e.Other == 0 && e.Detail == ArenaBosses.Bumblebee);
        Assert.Null(arena.Fight);
        Assert.Equal((0.15f, 0f), (arena.SpeedOf(0, world.Time), arena.SpeedOf(1, world.Time)));
        Assert.Equal(1, arena.DamageOf(0, world.Time), 3);
        hero.Position = Arenas.Building(world, ArenaKind.Core, 0, -1).Building.Position + new Vector2(60, 0);
        events = Battles.Run(world, ArenaBalance.BossAgain - ArenaBosses.Announced + 0.3f);
        Assert.Contains(events, e => e.Kind == GameEventKind.ArenaBossComing && e.Detail == ArenaBosses.Gorilla && e.Other is 30 or 31);
        Battles.Run(world, ArenaBosses.Announced);
        Assert.Equal(ArenaBosses.Gorilla, arena.Fight!.Kind.Id);
    }

    [Theory]
    [InlineData(ArenaBosses.Gorilla)]
    [InlineData(ArenaBosses.Bumblebee)]
    public void Nothing_from_outside_the_circle_hurts_it(string kind)
    {
        var (world, boss, fight) = New(kind);
        var before = Life(boss);
        Assert.Equal(0, Hit(world, boss, Lair(world) + new Vector2(73, 0)));
        Assert.Equal(before, Life(boss));
        Assert.Equal(world.Time, fight.ShieldedAt);
        Assert.True(Hit(world, boss, Lair(world) + new Vector2(30, 0)) > 0);
    }

    [Fact]
    public void The_Gorilla_is_to_be_taken_from_behind()
    {
        var (world, boss, _) = New(ArenaBosses.Gorilla);
        var (front, side, back) = (Hit(world, boss, boss.Position + Way(boss, 0) * 20), Hit(world, boss, boss.Position + Way(boss, 90) * 20), Hit(world, boss, boss.Position + Way(boss, 180) * 20));
        Assert.InRange(front / (float)side, 0.45f, 0.55f);
        Assert.InRange(back / (float)side, 1.45f, 1.55f);
    }

    [Fact]
    public void A_blow_throws_up_who_stands_in_its_cone_and_spares_who_left_it()
    {
        var (world, boss, _) = New(ArenaBosses.Gorilla);
        var (mine, other) = (Arenas.Hero(world, 0, 0), Arenas.Hero(world, 0, 1));
        (mine.HitPoints, mine.Armour) = (mine.MaxHitPoints, mine.MaxArmour);
        mine.Position = boss.Position + Way(boss, 0) * 14;
        other.Position = boss.Position + Way(boss, 20) * 14;
        var zone = Await(world, GameWorld.BossPunch, each: () => { mine.Position = boss.Position + Way(boss, 0) * 13; other.Position = boss.Position + Way(boss, 20) * 13; });
        Assert.Equal(ArenaBosses.PunchWarns, zone.StrikeAt - zone.From, 2);
        other.Position = boss.Position + Way(boss, 60) * 16;
        (mine.HitPoints, mine.Armour, other.HitPoints, other.Armour) = (mine.MaxHitPoints, mine.MaxArmour, other.MaxHitPoints, other.MaxArmour);
        var (whole, spared) = (Life(mine), Life(other));
        Battles.Run(world, ArenaBosses.PunchWarns + 0.4f);
        Assert.InRange(1 - Life(mine) / (float)whole, 0.13f, 0.17f);
        Assert.Equal(spared, Life(other));
        Assert.True(world.LeapHeight(mine) > 3);
        Assert.Equal(0, world.LeapHeight(other));
        Assert.NotNull(world.WhyNoSkill(world.Wired!.Heroes[mine.Owner], 0));
        Battles.Run(world, 1);
        Assert.Equal(0, world.LeapHeight(mine));
    }

    [Fact]
    public void Its_core_glows_after_an_attack_and_bursts_from_behind_alone()
    {
        var (world, boss, fight) = New(ArenaBosses.Gorilla);
        var mine = Arenas.Hero(world, 0, 0);
        mine.Position = boss.Position + Way(boss, 0) * 13;
        Await(world, GameWorld.BossPunch, each: () => mine.Position = boss.Position + Way(boss, 0) * 13);
        Assert.False(fight.CoreGlows(world.Time));
        Battles.Run(world, ArenaBosses.PunchWarns + 0.2f);
        Assert.True(fight.CoreGlows(world.Time));
        Hit(world, boss, boss.Position + Way(boss, 0) * 13, 150);
        Assert.Equal(0, fight.CoreLoad);
        Hit(world, boss, boss.Position + Way(boss, 180) * 13, 150);
        Assert.Equal(1, fight.CoreLoad);
        var before = Life(boss);
        var events = Battles.Run(world, 0.1f);
        Assert.Contains(events, e => e.Kind == GameEventKind.ArenaBossBurst && e.Detail == "core" && e.Player == mine.Owner);
        Assert.InRange((before - Life(boss)) / (float)(boss.MaxHitPoints + boss.MaxArmour), 0.07f, 0.09f);
        Assert.True(fight.Slumped(world.Time));
        // It lies still: neither turns nor goes.
        var (at, facing) = (boss.Position, boss.Facing);
        Battles.Run(world, 1.5f);
        Assert.Equal((at, facing), (boss.Position, boss.Facing));
    }

    [Fact]
    public void Who_stands_close_behind_it_too_long_is_thrown_off()
    {
        var (world, boss, _) = New(ArenaBosses.Gorilla);
        var (front, behind) = (Arenas.Hero(world, 0, 0), Arenas.Hero(world, 0, 1));
        void Stand()
        {
            front.Position = boss.Position + Way(boss, 0) * 13;
            behind.Position = boss.Position + Way(boss, 180) * 11;
            (front.HitPoints, behind.HitPoints) = (front.MaxHitPoints, behind.MaxHitPoints);
        }
        Await(world, GameWorld.BossSweep, each: Stand);
        behind.Position = boss.Position + Way(boss, 180) * 11;
        Battles.Run(world, ArenaBosses.SweepWarns + 0.1f);
        Assert.True(Vector2.Distance(behind.Position, boss.Position) > 17);
    }

    [Fact]
    public void The_blue_ball_falls_slows_and_can_be_burst()
    {
        var (world, boss, fight) = New(ArenaBosses.Bumblebee);
        var mine = Arenas.Hero(world, 0, 0);
        mine.Position = Lair(world) + new Vector2(24, 0);
        var ball = Await(world, GameWorld.BossBall);
        Assert.True(Vector2.Distance(ball.At, mine.Position) < 1);
        (mine.HitPoints, mine.Armour) = (mine.MaxHitPoints, mine.MaxArmour);
        var whole = Life(mine);
        Battles.Run(world, ArenaBosses.BallWarns + 0.3f);
        Assert.InRange(1 - Life(mine) / (float)whole, 0.16f, 0.2f);
        Assert.Equal(1 - ArenaBosses.FieldSlow, world.StoryPace(mine), 2);
        // The next one, hit hard while it charges, bursts at her.
        for (var i = 0; i < 40 / GameWorld.Dt && !fight.BallCharges(world.Time); i++)
        {
            mine.HitPoints = mine.MaxHitPoints;
            mine.Position = Lair(world) + new Vector2(24, 0);
            world.Step();
        }
        var before = Life(boss);
        var hit = Hit(world, boss, Lair(world) + new Vector2(24, 0), 400);
        var events = Battles.Run(world, 0.2f);
        Assert.Contains(events, e => e.Kind == GameEventKind.ArenaBossBurst && e.Detail == "ball");
        Assert.InRange((before - hit - Life(boss)) / (float)(boss.MaxHitPoints + boss.MaxArmour), 0.05f, 0.07f);
        Assert.DoesNotContain(world.Arena!.Zones, z => z.Kind == GameWorld.BossBall);
        Assert.False(fight.BallCharges(world.Time));
    }

    [Fact]
    public void It_flies_along_its_strip_and_sits_down_to_cool()
    {
        var (world, boss, fight) = New(ArenaBosses.Bumblebee);
        var mine = Arenas.Hero(world, 0, 0);
        void Stand() => (mine.Position, mine.HitPoints) = (Lair(world) + new Vector2(18, 4), mine.MaxHitPoints);
        var strip = Await(world, GameWorld.BossFlight, each: Stand);
        var whole = Life(mine);
        Battles.Run(world, ArenaBosses.FlightWarns + 2.1f);
        Assert.True(Life(mine) < whole);
        Assert.True(fight.Landed(world.Time));
        Assert.True(Vector2.Distance(boss.Position, strip.At + strip.Way * 20) < 12);
        Assert.True(Vector2.Distance(boss.Position, Lair(world)) <= ArenaBosses.Far + 12);
        var at = boss.Position;
        var landed = Hit(world, boss, boss.Position + new Vector2(5, 0));
        Battles.Run(world, ArenaBosses.LandedTime - 0.5f);
        Assert.Equal(at, boss.Position);
        Assert.Equal(-14.3f, world.LeapHeight(boss), 1);
        Battles.Run(world, 1);
        Assert.InRange(landed / (float)Hit(world, boss, Lair(world) + new Vector2(5, 0)), 1.2f, 1.3f);
        Battles.Run(world, 1);
        Assert.Equal(-5, world.LeapHeight(boss), 1);
    }

    [Theory]
    [InlineData(ArenaBosses.Gorilla)]
    [InlineData(ArenaBosses.Bumblebee)]
    public void Left_alone_it_goes_home_and_mends(string kind)
    {
        var (world, boss, fight) = New(kind);
        var mine = Arenas.Hero(world, 0, 0);
        mine.Position = Lair(world) + new Vector2(35, 0);
        Battles.Run(world, 3);
        Hit(world, boss, Lair(world) + new Vector2(35, 0), 900);
        Battles.Run(world, 3);
        // Away with the hero: patience runs out, and it takes next to nothing any more.
        mine.Position = Lair(world) + new Vector2(200, 0);
        var events = Battles.Run(world, ArenaBosses.PatienceTime + ArenaBosses.Forgets + 0.5f);
        Assert.Contains(events, e => e.Kind == GameEventKind.ArenaBossAway);
        Battles.Run(world, 20);
        Assert.False(fight.GoesHome);
        Assert.False(fight.Awake);
        Assert.Equal(1, fight.Patience);
        Assert.Equal(boss.MaxHitPoints, boss.HitPoints);
        Assert.True(Vector2.Distance(boss.Position, Lair(world)) < 5);
    }

    [Fact]
    public void One_lured_away_loses_its_patience()
    {
        var (world, boss, fight) = New(ArenaBosses.Gorilla);
        var mine = Arenas.Hero(world, 0, 0);
        var patience = 1f;
        for (var i = 0; i < 40 / GameWorld.Dt && !fight.GoesHome; i++)
        {
            (mine.Position, mine.HitPoints) = (Lair(world) + new Vector2(0, 54), mine.MaxHitPoints);
            if (i % 40 == 0)
                Hit(world, boss, mine.Position, 60);
            world.Step();
            patience = MathF.Min(patience, fight.Patience);
        }
        Assert.True(fight.GoesHome || patience < 0.7f, $"patience {patience}, {Vector2.Distance(boss.Position, Lair(world))} m from home");
    }

    /// <summary>
    /// The slowest hero of all gets out of the middle of every attack, a little late at that and without its dash: the plan's
    /// condition for damage as high as this.
    /// </summary>
    [Fact]
    public void The_slowest_hero_can_leave_every_attack()
    {
        const float Late = 0.35f;
        var slowest = ArenaLines.All.SelectMany(l => l.Stages).Min(s => s.Speed);
        void Way(float metres, float warns) => Assert.True(metres <= slowest * (warns - Late), $"{metres} m in {warns} s at {slowest} m/s");
        Way(ArenaBosses.BallRadius, ArenaBosses.BallWarns);
        Way(ArenaBosses.RocketRadius, ArenaBosses.RocketWarns);
        Way(ArenaBosses.FlightWidth, ArenaBosses.FlightWarns);
        Way(ArenaBosses.StingWidth, ArenaBosses.StingWarns);
        // The blow: back out of it from where it is aimed, or out at the side; the sweep: out from against its back.
        Way(MathF.Min(ArenaBosses.PunchReach - 11, 11 * MathF.Sin(ArenaBosses.PunchHalf * MathF.PI / 180)), ArenaBosses.PunchWarns);
        Way(ArenaBosses.SweepRadius - 9, ArenaBosses.SweepWarns);
    }

    /// <summary>Three bots that mean to fell it get out of most of what it does, and do fell it.</summary>
    [Theory]
    [InlineData(ArenaBosses.Gorilla)]
    [InlineData(ArenaBosses.Bumblebee)]
    public void Bots_fell_it(string kind)
    {
        var (world, boss, _) = New(kind, bots: true, level: 5);
        foreach (var player in world.Battle!.Members[1])
            world.HeroOf(player)!.HitPoints = 0;
        foreach (var player in world.Battle.Members[0])
            world.HeroOf(player)!.Position = Lair(world) + new Vector2(-45, 6 * player.Value);
        var landed = 0;
        for (var i = 0; i < 120 / GameWorld.Dt && !boss.IsDead; i++)
        {
            world.Step();
            landed += world.Events.Count(e => e.Kind == GameEventKind.ArenaBossAttacks);
            if (world.Tick % 100 == 0)
            {
                foreach (var player in world.Battle.Members[1])
                {
                    if (world.HeroOf(player) is { } foe)
                        foe.HitPoints = 0;
                }
            }
        }
        Assert.True(boss.IsDead, $"{Life(boss)} left after {landed} attacks");
        Assert.True(landed >= 4, $"{landed} attacks, {world.Time} s");
    }

    [Theory]
    [InlineData(ArenaBosses.Gorilla)]
    [InlineData(ArenaBosses.Bumblebee)]
    public void Two_worlds_of_the_same_seed_fight_it_alike(string kind)
    {
        var ((one, _, _), (two, _, _)) = (New(kind, bots: true), New(kind, bots: true));
        for (var i = 0; i < 1600; i++)
        {
            one.Step();
            two.Step();
            if (i % 200 == 0)
                Assert.Equal(one.Checksum(), two.Checksum());
        }
        Assert.Equal(one.Checksum(), two.Checksum());
    }
}
