using System.Numerics;
using Machines.Import.Model;
using Machines.Sim.Combat;
using Machines.Sim.Survival;
using Machines.Sim.World;
using Xunit.Abstractions;

namespace Machines.Tests.Sim;

/// <summary>The Hailstorm's salvo launcher (<see cref="Salvo"/>): nine rockets a shot, up and over, late and spread over the ground.</summary>
public class SalvoTests(ITestOutputHelper output)
{
    private static (GameWorld World, Machine Hero, Vector2 Ahead) Run(string weapon = Salvo.Weapon)
    {
        var world = WiredHeroTests.InHangar();
        world.Wired!.Countdown = 100_000;
        WiredHeroTests.Board(world, "ballista6");
        WiredHeroTests.Wear(world, weapon, WiredSlot.Weapon(Mounting.Left));
        world.Issue(new WiredHangarCommand(Race.Red, false));
        for (var i = 0; i < 40; i++)
            world.Step();
        var hero = world.HeroOf(Race.Red)!;
        var ahead = Vector2.Normalize(hero.Position - world.WiredPod(Race.Red)!.Position);
        hero.Facing = MathF.Atan2(ahead.Y, ahead.X);
        return (world, hero, ahead);
    }

    private static float Ground(GameWorld world, Vector2 at) => world.Terrain?.At(at) ?? 0;

    /// <summary>Pulls the trigger once and lets the salvo land: every rocket, when it left and when it came down.</summary>
    private static List<(Projectile Round, float Left, float Landed)> Shot(GameWorld world, Machine hero, Vector2 aim, float height, Action? everyTick = null)
    {
        var flown = new Dictionary<int, (Projectile Round, float Left, float Landed)>();
        for (var tick = 0; tick < 20 * 9; tick++)
        {
            world.Issue(new DriveCommand(Race.Red, hero.Id, Driving: true, Aim: aim, Weapons: flown.Count == 0 ? 1 : 0, AimHeight: height));
            everyTick?.Invoke();
            world.Step();
            foreach (var round in world.Projectiles.Where(p => p.Shooter == hero.Id))
                flown[round.Id] = flown.TryGetValue(round.Id, out var known) ? known with { Landed = world.Time } : (round, world.Time, world.Time);
        }
        return [.. flown.Values];
    }

    [Fact]
    public void One_pull_sends_all_nine_up_and_down_round_the_point()
    {
        var (world, hero, ahead) = Run();
        var aim = hero.Position + ahead * 80;
        var salvo = Shot(world, hero, aim, Ground(world, aim));

        Assert.Equal(Salvo.Rockets, salvo.Count);
        Assert.All(salvo, r => Assert.True(r.Round.Lofted));
        // Late: the first comes down about three seconds after it left, and none sooner than two.
        Assert.All(salvo, r => Assert.InRange(r.Landed - r.Left, 2, 3.5f));
        // High over the straight line in the middle, and down on the ground about the point, no two in one place.
        Assert.All(salvo, r => Assert.True(r.Round.HeightAfter(r.Round.Reach / 2) > r.Round.StartHeight + 15));
        Assert.All(salvo, r => Assert.InRange(Vector2.Distance(r.Round.Position, aim), 0, 25));
        Assert.True(salvo.SelectMany(a => salvo.Where(b => b.Round.Id > a.Round.Id).Select(b => Vector2.Distance(a.Round.Aim, b.Round.Aim))).Average() > 4);
    }

    [Theory]
    [InlineData(5, 0)]
    [InlineData(14, 0.5f)]
    [InlineData(20, 1)]
    [InlineData(30, 1)]
    public void The_higher_the_mark_the_straighter_the_way(float above, float flat)
    {
        Assert.Equal(flat, Salvo.Flatness(above), 3);
        Assert.True(Salvo.Rise(80, flat) <= Salvo.Rise(80, 0));
        Assert.True(Salvo.FlightTime(80, flat) <= Salvo.FlightTime(80, 0));
    }

    [Fact]
    public void It_goes_nearly_straight_at_a_flyer_and_hits_it()
    {
        var (world, hero, ahead) = Run();
        var at = hero.Position + ahead * 60;
        var flyer = world.AddMachine(Race.Blue, at, "ADMINISTRATOR", "BOSS", 1, "T_WASP_LIGHT_STING");
        flyer.HitPoints = 1_000_000;
        var hits = 0;
        var salvo = Shot(world, hero, flyer.Position, Ground(world, at) + 19, () =>
        {
            flyer.Position = at;
            hero.HitPoints = hero.MaxHitPoints;
            hits += world.Events.Count(e => e.Kind == GameEventKind.Hit && e.Actor == flyer.Id && e.Other == hero.Id);
        });
        output.WriteLine($"{hits} hits, rise {salvo[0].Round.Rise}, {salvo[0].Round.FlightTime} s");

        Assert.Equal(Salvo.Rockets, salvo.Count);
        // Less than a third of the arc and two thirds of the time that the same way has to a point on the ground.
        Assert.All(salvo, r => Assert.InRange(r.Round.Rise, 0, Salvo.Rise(60, 0) / 3));
        Assert.All(salvo, r => Assert.InRange(r.Round.FlightTime, 0, Salvo.FlightTime(60, 0) * 0.65f));
        Assert.True(hits >= 4, $"{hits} hits");
    }

    /// <summary>A tall machine is no flyer: the crosshair high up on it sends the full arc, down on the ground it stands on.</summary>
    [Fact]
    public void High_up_on_a_tall_machine_it_still_comes_down_in_the_full_arc()
    {
        var (world, hero, ahead) = Run();
        var at = hero.Position + ahead * 70;
        var foe = world.AddMachine(Race.Blue, at, "AGGRESSOR", "NINJA", 5, "L_MULTI_LAUNCHER7_T_GORILLA_PUNCH_R_MULTI_LAUNCHER7");
        foe.Weapons.Clear();
        var hits = 0;
        var salvo = Shot(world, hero, at, Ground(world, at) + 12, () =>
        {
            (foe.Position, foe.HitPoints) = (at, foe.MaxHitPoints);
            hits += world.Events.Count(e => e.Kind == GameEventKind.Hit && e.Actor == foe.Id && e.Other == hero.Id);
        });

        Assert.All(salvo, r => Assert.True(r.Round.Rise > 20));
        Assert.True(hits >= 5, $"{hits} hits");
    }

    [Fact]
    public void Nearer_than_it_may_it_comes_down_clear_of_its_own_machine()
    {
        var (world, hero, ahead) = Run();
        var before = (hero.HitPoints, hero.Armour);
        var salvo = Shot(world, hero, hero.Position + ahead * 4, Ground(world, hero.Position));

        Assert.Equal(Salvo.Rockets, salvo.Count);
        Assert.Equal(before, (hero.HitPoints, hero.Armour));
    }

    /// <summary>Over what stops every other gun: a tall machine of its own between the hero and its mark.</summary>
    [Fact]
    public void It_goes_over_its_own_machines_in_the_way()
    {
        var (world, hero, ahead) = Run();
        var friend = world.AddMachine(Race.Red, hero.Position + ahead * 35, "AGGRESSOR", "KNIGHT", 5, "LRT_PLASMA_CANNON2_X3");
        var aim = hero.Position + ahead * 80;
        var hurt = 0;
        var salvo = Shot(world, hero, aim, Ground(world, aim), () => hurt += world.Events.Count(e => e.Kind == GameEventKind.Hit && e.Actor == friend.Id && e.Other == hero.Id));

        Assert.Equal(Salvo.Rockets, salvo.Count);
        Assert.Equal(0, hurt);
    }

    /// <summary>Without a driver a gun waits for a clear line; the salvo is sent over what stands in it.</summary>
    [Theory]
    [InlineData(Salvo.Weapon, true)]
    [InlineData("MULTI_LAUNCHER7", false)]
    public void On_its_own_it_fires_over_what_other_guns_wait_for(string weapon, bool fires)
    {
        var (world, hero, ahead) = Run(weapon);
        var friend = world.AddMachine(Race.Red, hero.Position + ahead * 50, "AGGRESSOR", "KNIGHT", 5, "LRT_PLASMA_CANNON2_X3");
        var foe = world.AddMachine(Race.Blue, hero.Position + ahead * 62, "CONSTRUCTOR", "DOZER", 1, null);
        // What stands where is looked up as of the last step.
        world.Step();
        Assert.False(world.ClearShot(hero, foe));
        var (stand, at) = (hero.Position, foe.Position);
        var between = friend.Position;
        var shots = 0;
        world.Issue(new AttackCommand(Race.Red, [hero.Id], foe.Id));
        for (var tick = 0; tick < 20 * 5; tick++)
        {
            world.Step();
            (hero.Position, foe.Position, friend.Position, foe.HitPoints, hero.HitPoints) = (stand, at, between, foe.MaxHitPoints, hero.MaxHitPoints);
            shots += world.Events.Count(e => e.Kind == GameEventKind.Fired && e.Actor == hero.Id);
        }
        Assert.Equal(fires, shots > 0);
    }

    /// <summary>What a minute of each heavy launcher takes from a standing Knight 5, for its price; the salvo's lie between the least and the most.</summary>
    [Fact]
    public void It_is_worth_about_as_much_as_the_other_heavy_launchers()
    {
        float Dealt(string weapon)
        {
            var (world, hero, ahead) = Run(weapon);
            var at = hero.Position + ahead * 70;
            var foe = world.AddMachine(Race.Blue, at, "AGGRESSOR", "KNIGHT", 5, "LRT_PLASMA_CANNON2_X3");
            var dealt = 0f;
            for (var tick = 0; tick < 20 * 60; tick++)
            {
                world.Issue(new DriveCommand(Race.Red, hero.Id, Driving: true, Aim: at, Weapons: 1, AimHeight: Ground(world, at) + 4));
                (foe.Position, foe.HitPoints, foe.Armour, hero.HitPoints) = (at, foe.MaxHitPoints, foe.MaxArmour, hero.MaxHitPoints);
                world.Step();
                dealt += foe.MaxHitPoints - foe.HitPoints + foe.MaxArmour - foe.Armour;
            }
            output.WriteLine($"{weapon}: {dealt / 60:0.0} a second");
            return dealt / 60;
        }
        var others = new[] { "MULTI_LAUNCHER1", "MULTI_LAUNCHER2", "MULTI_LAUNCHER7" }.Select(Dealt).ToList();

        Assert.InRange(Dealt(Salvo.Weapon), others.Min() * 0.6f, others.Max() * 1.1f);
    }
}
