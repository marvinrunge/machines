using System.Numerics;
using Machines.Import.Model;
using Machines.Sim;
using Machines.Sim.Combat;
using Machines.Sim.Survival;
using Machines.Sim.World;

namespace Machines.Tests.Sim;

/// <summary>The proving ground: every machine to drive for nothing, targets and enemies as asked for, and no way for it to end.</summary>
public class WiredProvingTests
{
    private static readonly Lazy<GameData> DataLoader = new(() => GameData.Load(RepoPaths.OriginalDataFolder()));

    private static readonly ResearchKey Knight = new("AGGRESSOR", "KNIGHT", 3, "LR_PLASMA_CANNON1_X2");

    private static GameWorld New(bool proving = true) =>
        MatchSetup.Create(DataLoader.Value, "m_desert", "m_desert",
            new Dictionary<Race, Controller> { [Race.Red] = Controller.Player, [Race.Blue] = Controller.Ai }, 7,
            new MatchOptions { Wired = new WiredOptions { Proving = proving } });

    private static WiredState Red(GameWorld world) => world.Wired!.Heroes[Race.Red];

    private static Machine Hero(GameWorld world) => world.HeroOf(Race.Red)!;

    private static string? Do(GameWorld world, Command command)
    {
        world.Issue(command);
        world.Step();
        return world.Rejected.FirstOrDefault()?.Reason;
    }

    private static void Run(GameWorld world, float seconds)
    {
        for (var i = 0; i < seconds * GameWorld.TicksPerSecond; i++)
            world.Step();
    }

    /// <summary>L-7's spider holds the light weapons and the Heavy Bolter, no launcher and no cannon (user 2026-12-24).</summary>
    [Fact]
    public void The_spider_carries_nothing_bigger_than_a_heavy_bolter()
    {
        var spider = WiredCatalogue.FindChassis("geo_spider")!;
        Assert.Equal(["BOLTER", "AUTO_CANNON", "ELECTRIC_CHARGE", "FLAME_THROWER2", "PULSE_RIFLE", "PLASMA_RIFLE", "HEAVY_BOLTER1"],
            WiredCatalogue.Weapons.Where(w => WiredCatalogue.WhyNotFit(spider, Mounting.Top, w) is null).Select(w => w.Id));
    }

    /// <summary>The old walker raises what the original does not have, and nothing else (user 2026-12-24).</summary>
    [Fact]
    public void The_old_walker_raises_the_remakes_own_towers_and_the_bunker()
    {
        var world = New();
        var walker = WiredCatalogue.FindChassis("walker_proto")!;
        Assert.Null(Do(world, new WiredProvingOutfitCommand(Race.Red, walker.Id, WiredProving.Outfit(walker))));
        Assert.Equal(["bolter2", "heavybolter2", "plasma2", "charge1", "bunker"], world.TowersFor(walker).Select(t => t.Id));
        Assert.Contains(world.TowerKinds(Red(world)), k => k.Tower.Id == "bunker");
        Assert.DoesNotContain(WiredCatalogue.Chassis, c => world.TowersFor(c).Any(t => t.Id == "bunker"));
        Assert.Equal("this chassis cannot build that", Do(world, new WiredTowerCommand(Race.Red, "turret1", Hero(world).Position, 0)));

        foreach (var kind in world.TowersFor(walker))
        {
            var hero = Hero(world);
            var place = Enumerable.Range(0, 72).Select(i => hero.Position + (16 + i / 24 * 5) * new Vector2(MathF.Cos(i * MathF.Tau / 24), MathF.Sin(i * MathF.Tau / 24)))
                .First(p => world.WhyNoTower(Red(world), kind.Id, p, 0) is null);
            Assert.Null(Do(world, new WiredTowerCommand(Race.Red, kind.Id, place, 0)));
            var site = world.TowersOf(Red(world))[^1];
            Assert.Equal(kind.TypeName, site.TypeName);
            Run(world, 25);
            Assert.True(site.Complete || Vector2.Distance(site.Position, hero.Position) > 20, $"{kind.Id} was not built");
        }
    }

    /// <summary>The bunker shelters and does no more: nobody inside is mended (user 2026-12-24: "Nur Unterschlupf").</summary>
    [Fact]
    public void A_bunker_takes_two_machines_in_and_mends_none()
    {
        var world = New();
        var at = Hero(world).Position + new Vector2(0, 70);
        var bunker = world.AddConstruction(Race.Red, at, WiredTower.ShelterType, WiredTower.Bunker, 1, 0, complete: true);
        Assert.Equal(2, GameWorld.GarrisonStations(bunker));
        var grunts = Enumerable.Range(0, 3).Select(i => world.AddMachine(Race.Red, at + new Vector2(24, 6 * i - 6), "AGGRESSOR", "GRUNT", 1, "R_BOLTER")).ToList();
        grunts.ForEach(g => g.HitPoints = 5);
        world.Issue(new EnterGarrisonCommand(Race.Red, [.. grunts.Select(g => g.Id)], bunker.Id));
        Run(world, 40);
        Assert.True(grunts.Count(g => g.Inside == bunker.Id) == 2, string.Join(" | ", grunts.Select(g => $"{g.Inside} {g.IsDead} {g.Order.GetType().Name} {g.Position - at} {g.HitPoints}")) + string.Join(",", world.Rejected.Select(r => r.Reason)));
        Assert.All(grunts.Where(g => g.Inside is not null), g => Assert.Equal(5, g.HitPoints));
    }

    /// <summary>The walker's punch hits what stands before it and nothing further off, where the Gorilla's slam runs 40 m.</summary>
    [Fact]
    public void The_walkers_punch_reaches_an_arms_length()
    {
        var world = New();
        var walker = WiredCatalogue.FindChassis("walker_proto")!;
        Assert.Null(Do(world, new WiredProvingOutfitCommand(Race.Red, walker.Id, [])));
        var hero = Hero(world);
        var ahead = new Vector2(MathF.Cos(hero.Facing), MathF.Sin(hero.Facing));
        var near = world.AddMachine(Race.Blue, hero.Position + ahead * 8, "RESOURCE_CARRIER", null, 1, null);
        var far = world.AddMachine(Race.Blue, hero.Position + ahead * 22, "RESOURCE_CARRIER", null, 1, null);
        var (nearFull, farFull) = (near.HitPoints + near.Armour, far.HitPoints + far.Armour);
        world.StartBlast(world.Data.Parm.Weapon("WALKER_PUNCH"), hero.Position, Race.Red, ahead, hero.Id);
        Run(world, 0.5f);
        Assert.True(near.HitPoints + near.Armour < nearFull);
        Assert.Equal(farFull, far.HitPoints + far.Armour);
    }

    [Fact]
    public void Every_chassis_can_be_worn_at_once_with_its_outfit()
    {
        var world = New();
        foreach (var chassis in WiredProving.Machines)
        {
            for (var mk = 1; mk <= WiredProving.MostMk; mk++)
                Assert.Null(Do(world, new WiredProvingOutfitCommand(Race.Red, chassis.Id, WiredProving.Outfit(chassis), mk)));
            var state = Red(world);
            Assert.Equal(chassis.Id, state.Loadout.Chassis.Catalogue);
            Assert.Equal(chassis.Level, Hero(world).Stats.HardwareLevel);
            Assert.Equal(Hero(world).MaxHitPoints, Hero(world).HitPoints);
            Assert.All(chassis.Slots.Where(s => s.Fixed is null), s => Assert.NotNull(state.Loadout.Weapon(s.Mounting)));
            Assert.Empty(state.Inventory);
        }
    }

    [Fact]
    public void An_outfit_that_does_not_fit_changes_nothing()
    {
        var world = New();
        var before = Red(world).Loadout;
        Assert.NotNull(Do(world, new WiredProvingOutfitCommand(Race.Red, "grunt1", [new WiredStartItem("PLASMA_CANNON2", WiredSlot.Weapon(Mounting.Right))])));
        Assert.NotNull(Do(world, new WiredProvingOutfitCommand(Race.Red, "nothing", [])));
        Assert.Same(before, Red(world).Loadout);
        Assert.All(before.Worn, item => Assert.NotNull(Red(world).Item(item.Id)));
    }

    [Fact]
    public void Targets_neither_move_nor_fire_and_fall_when_cleared()
    {
        var world = New();
        foreach (var key in WiredProving.Foes)
        {
            Assert.Null(Do(world, new WiredProvingFoesCommand(Race.Red, key, 1, Still: true)));
            var target = world.Wired!.Foes.Single().Machine;
            var (place, health) = (target.Position, Hero(world).HitPoints + Hero(world).Armour);
            Run(world, 6);
            Assert.True(Vector2.Distance(place, target.Position) < 0.5f, $"{key} went off");
            Assert.True(Hero(world).HitPoints + Hero(world).Armour >= health, $"{key} hurt the hero");
            Assert.Null(Do(world, new WiredProvingClearCommand(Race.Red)));
            Run(world, 0.5f);
            Assert.Empty(world.Wired.Foes);
        }
    }

    [Fact]
    public void Enemies_fight_the_hero_whom_the_shield_keeps_whole_and_who_comes_back_without_end()
    {
        var world = New();
        Assert.Null(Do(world, new WiredProvingShieldCommand(Race.Red, true)));
        Assert.Null(Do(world, new WiredProvingFoesCommand(Race.Red, Knight, 5, Still: false)));
        Run(world, 30);
        Assert.Contains(world.Wired!.Foes, f => f.Machine.DistanceTo(Hero(world)) < 80);
        Assert.Equal(Hero(world).MaxHitPoints, Hero(world).HitPoints);
        var bodies = Red(world).SpareBodies;
        Assert.Null(Do(world, new WiredProvingShieldCommand(Race.Red, false)));
        Run(world, 120);
        Assert.True(Red(world).Stats.Deaths > 1, $"{Red(world).Stats.Deaths} deaths, {string.Join(", ", world.Wired.Foes.Select(f => $"{f.Machine.Order} at {f.Machine.DistanceTo(world.WiredPod(Race.Red)!)}"))}");
        Assert.Equal(bodies, Red(world).SpareBodies);
        Assert.NotEqual(WiredPhase.Ended, world.Wired.Phase);
        Assert.Equal(world.WiredPod(Race.Red)!.MaxHitPoints, world.WiredPod(Race.Red)!.HitPoints);
        // No wave ever comes.
        Assert.Equal(0, world.Wired.Wave);
    }

    [Fact]
    public void A_run_takes_none_of_it()
    {
        var world = New(proving: false);
        Assert.NotNull(Do(world, new WiredProvingFoesCommand(Race.Red, Knight, 1, Still: true)));
        Assert.NotNull(Do(world, new WiredProvingOutfitCommand(Race.Red, "knight5", [])));
        Assert.Equal("grunt1", Red(world).Loadout.Chassis.Catalogue);
    }

    [Fact]
    public void The_same_commands_make_the_same_ground()
    {
        ulong Play()
        {
            var world = New();
            Do(world, new WiredProvingOutfitCommand(Race.Red, "manta7", WiredProving.Outfit(WiredCatalogue.FindChassis("manta7")!), 3));
            Do(world, new WiredProvingFoesCommand(Race.Red, Knight, 3, Still: false));
            Run(world, 10);
            return world.Checksum();
        }

        Assert.Equal(Play(), Play());
    }
}
