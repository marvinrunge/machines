using System.Numerics;
using Machines.Import.Model;
using Machines.Sim;
using Machines.Sim.Survival;
using Machines.Sim.World;

namespace Machines.Tests.Sim;

/// <summary>The arena's proving ground: the player alone, any machine at once, and only what is set down.</summary>
public class ArenaProvingTests
{
    private static GameWorld New(bool proving = true)
    {
        var options = ArenaCatalogue.Settled(new BattleOptions { TeamA = [Race.Red], TeamB = [Race.Blue], Arena = new ArenaOptions { Growth = true, Proving = proving } });
        var composed = ArenaCatalogue.Compose(options, [new BattleHero(Race.Red, "Me", "knight4", []) { Variant = "plasma", Player = PlayerId.Of(Race.Red) }]);
        var ground = ArenaCatalogue.Ground("arena")!;
        var table = new PlayerTable(BattleSeats.Of(composed).Select((s, i) => new PlayerSeat(s.Player, s.Race, s.Player == PlayerId.Of(Race.Red) ? PlayerKind.Human : PlayerKind.Bot, $"H{i}")));
        var world = MatchSetup.Create(Arenas.Data, ground.Scenario, ground.Planet, table, 5, new MatchOptions { Battle = composed, FogOfWar = false });
        if (world.HeroOf(Me) is { } hero)
            hero.DrivenByPlayer = true;
        return world;
    }

    private static readonly PlayerId Me = PlayerId.Of(Race.Red);

    private static string? Do(GameWorld world, Command command) => Arenas.Do(world, Me, command);

    private static int Heroes(GameWorld world) => world.Battle!.Members.SelectMany(m => m).Count(p => world.HeroOf(p) is not null);

    private static int Life(Machine machine) => machine.HitPoints + machine.Armour;

    [Fact]
    public void The_player_is_alone_and_no_wave_boss_or_clock_comes()
    {
        var world = New();
        Assert.False(world.Battle!.InOpening(world.Time));
        Battles.Run(world, 90);
        Assert.Equal(1, Heroes(world));
        Assert.Empty(world.Arena!.Troops);
        Assert.Null(world.Arena.Boss);
        typeof(BattleRun).GetField($"<{nameof(BattleRun.OpeningEnds)}>k__BackingField", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance)!
            .SetValue(world.Battle, world.Time - ArenaBalance.TimeLimit - 1);
        Battles.Run(world, 1);
        Assert.Null(world.Battle.Result);
        Assert.Equal(1, world.Arena.Heroes[Me].Level);
    }

    [Fact]
    public void The_hero_is_any_machine_of_any_line_at_once()
    {
        var world = New();
        foreach (var line in ArenaLines.All)
        {
            foreach (var variant in line.Variants)
            {
                // Down again too: from the last stage of one line to the first of the next.
                foreach (var level in new[] { 9, 1, 5, 12 })
                {
                    Assert.Null(Do(world, new ArenaProvingHeroCommand(Race.Red, line.Id, variant.Id, level, 3, 1, 0)));
                    var hero = world.Arena!.Heroes[Me];
                    var stage = ArenaLines.StageAt(level);
                    Assert.Equal((level, stage, line.Stages[stage].Chassis), (hero.Level, hero.Stage, world.Wired!.Heroes[Me].Loadout.Chassis.Catalogue));
                    Assert.Equal(stage >= 1, hero.Has(line.Upgrades[0][1].Id));
                    Assert.Equal(stage >= 2, hero.Has(line.Upgrades[1][0].Id));
                    Assert.Equal(0, hero.ChoiceDue);
                    var machine = world.HeroOf(Me)!;
                    Assert.Equal((machine.MaxHitPoints, machine.MaxArmour), (machine.HitPoints, machine.Armour));
                    Battles.Run(world, 0.2f);
                }
            }
        }
        Assert.NotNull(Do(world, new ArenaProvingHeroCommand(Race.Red, "knight", "nothing", 1)));
        Assert.NotNull(Do(world, new ArenaProvingHeroCommand(Race.Red, "knight", "plasma", 13)));
        Assert.NotNull(Do(world, new ArenaProvingHeroCommand(Race.Red, "knight", "plasma", 9, 9)));
    }

    [Fact]
    public void Its_abilities_have_no_wait_until_that_is_switched_off()
    {
        var world = New();
        var aim = world.HeroOf(Me)!.Position + new Vector2(20, 0);
        Assert.Null(Do(world, new ArenaProvingHeroCommand(Race.Red, "grunt", "bolter", 9)));
        for (var i = 0; i < 3; i++)
        {
            Assert.Null(Do(world, new ArenaSkillCommand(Race.Red, 0, aim)));
            Battles.Run(world, 0.2f);
        }
        Assert.Null(Do(world, new ArenaProvingRulesCommand(Race.Red, Free: false, Shield: false)));
        Assert.Null(Do(world, new ArenaSkillCommand(Race.Red, 0, aim)));
        Battles.Run(world, 0.2f);
        Assert.NotNull(Do(world, new ArenaSkillCommand(Race.Red, 0, aim)));
    }

    [Fact]
    public void Targets_stand_where_they_are_set_down_and_do_not_fire()
    {
        var world = New();
        Assert.Null(Do(world, new ArenaProvingRulesCommand(Race.Red, Free: true, Shield: false)));
        Assert.Null(Do(world, new ArenaProvingGuestsCommand(Race.Red, "reaper", "plasma", 9, 3, Still: true)));
        Assert.Null(Do(world, new ArenaProvingTroopsCommand(Race.Red, Still: true)));
        Assert.Equal(4, Heroes(world));
        Assert.Equal(5, world.Arena!.Troops.Count);
        Assert.NotNull(Do(world, new ArenaProvingGuestsCommand(Race.Red, "reaper", "plasma", 9, 1, Still: true)));
        var mine = world.HeroOf(Me)!;
        var stood = world.Arena.Proving!.Still.ToDictionary(id => id, id => world.Find<Machine>(id)!.Position);
        Assert.Equal(8, stood.Count);
        var target = world.HeroOf(Arenas.Player(world, 1, 0))!;
        world.Damage(target, 10, Race.Red, mine, player: Me);
        Battles.Run(world, 10);
        Assert.All(stood, s => Assert.True(Vector2.Distance(world.Find<Machine>(s.Key)!.Position, s.Value) < 1.5f, "a target moved"));
        Assert.Equal(mine.MaxHitPoints + mine.MaxArmour, Life(mine));
        // A target that falls stays away and leaves its seat for the next.
        world.Damage(target, 1_000_000, Race.Red, mine, player: Me);
        Battles.Run(world, 60);
        Assert.Equal(3, Heroes(world));
        Assert.Null(Do(world, new ArenaProvingGuestsCommand(Race.Red, "spy", "virus", 1, 1, Still: true)));
        Assert.Equal("spy3", world.Wired!.Heroes[Arenas.Player(world, 1, 0)].Loadout.Chassis.Catalogue);
        Assert.Null(Do(world, new ArenaProvingClearCommand(Race.Red)));
        Battles.Run(world, 0.5f);
        Assert.Equal(1, Heroes(world));
        Assert.Empty(world.Arena.Troops);
        Assert.Empty(world.Arena.Proving.Still);
    }

    [Fact]
    public void Enemies_fight_the_hero_which_nothing_hurts_while_that_is_wished_for()
    {
        var world = New();
        var mine = world.HeroOf(Me)!;
        Assert.Null(Do(world, new ArenaProvingGuestsCommand(Race.Red, "knight", "plasma", 9, 3, Still: false)));
        var events = Battles.Run(world, 15);
        Assert.Contains(events, e => e.Kind == GameEventKind.ArenaSkillUsed);
        Assert.True(Vector2.Distance(world.HeroOf(Arenas.Player(world, 1, 0))!.Position, mine.Position) < 70);
        Assert.Equal(mine.MaxHitPoints + mine.MaxArmour, Life(mine));
        Assert.Null(Do(world, new ArenaProvingRulesCommand(Race.Red, Free: true, Shield: false)));
        var id = mine.Id;
        Battles.Run(world, 30);
        Assert.True(world.HeroOf(Me) is not { } still || still.Id != id || Life(still) < still.MaxHitPoints + still.MaxArmour, "three Paladins did nothing to it");
    }

    [Fact]
    public void Mates_fight_what_is_set_down_and_the_fallen_player_comes_back_soon()
    {
        var world = New();
        Assert.Null(Do(world, new ArenaProvingGuestsCommand(Race.Red, "grunt", "bolter", 9, 2, Still: false, Mates: true)));
        Assert.NotNull(Do(world, new ArenaProvingGuestsCommand(Race.Red, "grunt", "bolter", 9, 1, Still: false, Mates: true)));
        Assert.Null(Do(world, new ArenaProvingTroopsCommand(Race.Red, Still: false)));
        Battles.Run(world, 40);
        Assert.True(world.Arena!.Troops.Count < 5, "the mates left the troops alone");
        Do(world, new ArenaProvingRulesCommand(Race.Red, Free: true, Shield: false));
        world.Step();
        world.Damage(world.HeroOf(Me)!, 1_000_000, Race.Blue);
        world.Step();
        Assert.Null(world.HeroOf(Me));
        Battles.Run(world, 3);
        Assert.NotNull(world.HeroOf(Me));
    }

    [Theory]
    [InlineData(ArenaBosses.Gorilla)]
    [InlineData(ArenaBosses.Bumblebee)]
    public void A_boss_comes_when_it_is_called_and_again_after_it_fell(string boss)
    {
        var world = New();
        for (var time = 0; time < 2; time++)
        {
            Assert.Null(Do(world, new ArenaProvingBossCommand(Race.Red, boss)));
            Battles.Run(world, 0.2f);
            Assert.Equal(boss, world.Arena!.Fight!.Kind.Id);
            Assert.NotNull(Do(world, new ArenaProvingBossCommand(Race.Red, boss)));
            Assert.InRange(Vector2.Distance(world.HeroOf(Me)!.Position, world.Arena.Map.Boss.Position), 20, 45);
            Assert.Null(Do(world, new ArenaProvingClearCommand(Race.Red)));
            Battles.Run(world, 0.3f);
            Assert.Null(world.Arena.Boss);
        }
        Battles.Run(world, 5);
        Assert.Null(world.Arena!.Boss);
    }

    [Fact]
    public void An_arena_takes_none_of_it_and_the_shop_is_open_anywhere_here()
    {
        var match = New(proving: false);
        Assert.Null(match.Arena!.Proving);
        Assert.Equal(6, Heroes(match));
        Assert.NotNull(Do(match, new ArenaProvingHeroCommand(Race.Red, "knight", "plasma", 9)));
        Assert.NotNull(Do(match, new ArenaProvingRulesCommand(Race.Red, true, true)));
        var world = New();
        Assert.Null(Do(world, new WiredBuyCommand(Race.Red, "drive", WiredSlot.Module(0))));
        Assert.Null(Do(world, new ArenaProvingHeroCommand(Race.Red, "reaper", "plasma", 1)));
        Assert.Equal("drive", world.Wired!.Heroes[Me].Loadout.Modules[0]!.Catalogue);
    }

    [Fact]
    public void The_core_stands_and_the_towers_are_silent()
    {
        var world = New();
        foreach (var building in new[] { Arenas.Building(world, ArenaKind.Tower, 1, 0), Arenas.Building(world, ArenaKind.Tower, 1, 0, 1), Arenas.Building(world, ArenaKind.Gate, 1, 0) })
            Arenas.Fell(world, building);
        var core = world.Arena!.Core(1).Building;
        world.Damage(core, 1_000_000, Race.Red);
        Assert.Equal(core.MaxHitPoints, core.HitPoints);
        var tower = Arenas.Building(world, ArenaKind.Tower, 1, 1).Building;
        world.HeroOf(Me)!.Position = tower.Position + new Vector2(20, 0);
        Battles.Run(world, 2);
        Assert.Null(world.AimOf(tower.Id));
    }

    [Fact]
    public void Two_worlds_with_the_same_commands_stay_alike()
    {
        var (one, two) = (New(), New());
        foreach (var world in new[] { one, two })
        {
            Do(world, new ArenaProvingHeroCommand(Race.Red, "tactician", "pulse", 9, 2, 0, 1));
            Do(world, new ArenaProvingGuestsCommand(Race.Red, "spy", "virus", 9, 2, Still: false));
            Do(world, new ArenaProvingTroopsCommand(Race.Red, Still: false));
            Do(world, new ArenaProvingBossCommand(Race.Red, ArenaBosses.Bumblebee));
        }
        for (var i = 0; i < 20 * 40; i++)
        {
            one.Step();
            two.Step();
        }
        Assert.Equal(one.Checksum(), two.Checksum());
    }
}
