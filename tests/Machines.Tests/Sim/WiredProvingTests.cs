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

    [Fact]
    public void Every_chassis_can_be_worn_at_once_with_its_outfit()
    {
        var world = New();
        foreach (var chassis in WiredCatalogue.Chassis)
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
