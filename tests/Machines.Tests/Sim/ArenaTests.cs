using System.Numerics;
using System.Text.Json;
using Machines.Import.Model;
using Machines.Net;
using Machines.Sim;
using Machines.Sim.Combat;
using Machines.Sim.Survival;
using Machines.Sim.World;

namespace Machines.Tests.Sim;

/// <summary>Arenas for the tests: three against three, all bots, or players who stand still in the seats asked for.</summary>
internal static class Arenas
{
    public static GameData Data => Battles.Data;

    /// <summary>The players of team A are red's (its own number, then the lowest free ones), those of B blue's.</summary>
    public static GameWorld New(string map = "arena", int seed = 5, bool bots = false, ArenaBots strength = ArenaBots.Normal, float turrets = 1, params string[] machines)
    {
        var options = new BattleOptions { TeamSize = 3, TeamA = [Race.Red], TeamB = [Race.Blue], Arena = new ArenaOptions { Bots = strength, TurretSize = turrets } };
        var seats = BattleSeats.Of(options);
        var heroes = seats.Select((s, i) => new BattleHero(s.Race, $"H{i}", machines.Length > 0 ? machines[i % machines.Length] : "grunt3", [], Bot: bots, Player: s.Player)).ToList();
        var ground = ArenaCatalogue.Ground(map)!;
        var table = new PlayerTable(seats.Select((s, i) => new PlayerSeat(s.Player, s.Race, bots ? PlayerKind.Bot : PlayerKind.Human, $"H{i}")));
        return MatchSetup.Create(Data, ground.Scenario, ground.Planet, table, seed, new MatchOptions { Battle = options with { Heroes = heroes }, FogOfWar = false });
    }

    /// <summary>An arena past its opening, its heroes at the wheel, so that they do nothing of themselves.</summary>
    public static GameWorld Begun(string map = "arena", float turrets = 1, params string[] machines)
    {
        var world = New(map, turrets: turrets, machines: machines);
        foreach (var player in world.Battle!.Members.SelectMany(m => m))
            world.HeroOf(player)!.DrivenByPlayer = true;
        Battles.Run(world, BattleBalance.Opening + GameWorld.Dt);
        return world;
    }

    public static PlayerId Player(GameWorld world, int team, int place) => world.Battle!.Members[team][place];

    public static Machine Hero(GameWorld world, int team, int place) => world.HeroOf(Player(world, team, place))!;

    public static ArenaBuilding Building(GameWorld world, ArenaKind kind, int team, int lane, int place = 0) =>
        world.Arena!.Buildings.Single(b => b.Kind == kind && b.Team == team && b.Lane == lane && b.Place == place);

    public static void Fell(GameWorld world, ArenaBuilding building, PlayerId? by = null)
    {
        var winners = world.Battle!.Teams[1 - building.Team][0];
        for (var i = 0; i < 40 && !building.Building.IsDead; i++)
            world.Damage(building.Building, 1_000_000, winners, player: by);
        Assert.True(building.Building.IsDead, $"{building.Kind} {building.Lane} would not fall");
        world.Step();
    }

    /// <returns>Why the command was refused, or null.</returns>
    public static string? Do(GameWorld world, PlayerId player, Command command) => Battles.Do(world, command with { Issuer = player });
}

public class ArenaTests
{
    [Theory]
    [InlineData("arena")]
    [InlineData("arena_gracko")]
    [InlineData("arena_moon")]
    [InlineData("arena_desert")]
    [InlineData("fortmult")]
    public void An_arena_stands_as_its_map_says_with_three_heroes_a_side(string map)
    {
        var world = Arenas.New(map);
        var arena = world.Arena!;
        Assert.Equal(2 * (1 + 2 + 2 * 3), arena.Buildings.Count);
        Assert.Equal(arena.Buildings.Count, world.Constructions.Count());
        Assert.All(world.Battle!.Members, team => Assert.Equal(3, team.Count));
        Assert.Equal(6, world.Battle.Members.SelectMany(m => m).Select(p => world.HeroOf(p)!.Id).Distinct().Count());
        Assert.All(arena.Heroes.Values, h => Assert.Equal(1, h.Level));
        foreach (var building in arena.Buildings.Where(b => b.Team == 0))
            Assert.Single(arena.Buildings, b => b.Team == 1 && b.Kind == building.Kind && b.Lane == building.Lane && b.Place == building.Place);
        Assert.Equal(2, arena.Points.Count);
        // The lanes are open for troops from end to end, seen from either side.
        for (var lane = 0; lane < arena.Map.Lanes.Count; lane++)
        {
            for (var step = 0; step + 1 < arena.Steps(lane); step++)
                Assert.True(world.Nav.LineOfSight(arena.WayOf(lane, 0, step), arena.WayOf(lane, 0, step + 1), Machines.Sim.Navigation.Mobility.Land), $"lane {lane}, step {step}");
        }
    }

    [Theory]
    [InlineData("arena")]
    [InlineData("arena_gracko")]
    [InlineData("arena_moon")]
    [InlineData("arena_desert")]
    [InlineData("fortmult")]
    public void Turrets_three_times_as_big_stand_clear_of_the_lanes(string map)
    {
        var (world, before) = (Arenas.New(map, turrets: ArenaCatalogue.TurretSize), Arenas.New(map));
        var arena = world.Arena!;
        foreach (var (turret, small) in arena.Buildings.Zip(before.Arena!.Buildings))
        {
            var big = turret.Kind is ArenaKind.Tower or ArenaKind.BaseTower;
            Assert.Equal((big ? 3 : 1) * small.Building.Radius, turret.Building.Radius, 0.001f);
            var ground = world.Terrain?.At(turret.Building.Position) ?? 0;
            Assert.Equal((big ? 3 : 1) * (before.AimPoint(small.Building).Z - ground), world.AimPoint(turret.Building).Z - ground, 0.001f);
        }
        // Troops and the biggest heroes still pass from end to end.
        for (var lane = 0; lane < arena.Map.Lanes.Count; lane++)
            for (var step = 0; step + 1 < arena.Steps(lane); step++)
            {
                var (from, to) = (arena.WayOf(lane, 0, step), arena.WayOf(lane, 0, step + 1));
                Assert.True(world.Nav.LineOfSight(from, to, Machines.Sim.Navigation.Mobility.Land), $"lane {lane}, step {step}");
                foreach (var turret in arena.Buildings.Where(b => b.Building.Size > 1))
                    for (var share = 0f; share <= 1; share += 0.02f)
                        Assert.True(turret.Building.DistanceFrom(Vector2.Lerp(from, to, share)) >= 5, $"{turret.Kind} {turret.Lane}/{turret.Place} is {turret.Building.DistanceFrom(Vector2.Lerp(from, to, share)):0.0} m from the way");
            }
    }

    [Fact]
    public void Every_machine_starts_alike_and_carries_what_it_starts_with()
    {
        foreach (var machine in ArenaCatalogue.Machines)
        {
            var state = WiredState.ForBattle(Arenas.Data, Race.Red, ArenaCatalogue.Resolved(new BattleHero(Race.Red, "X", machine.Chassis, []), new BattleSeat(0, 0, Race.Red, new PlayerId(0))), 1);
            var build = new ArenaForm(machine, 1).Resolve(Arenas.Data, state.Loadout);
            Assert.True(build.LoadShare <= 1 && build.PowerShare >= 1, $"{machine.Chassis}: load {build.LoadShare}, power {build.PowerShare}");
            Assert.InRange(build.Stats.HitPoints, machine.HitPoints - 1, machine.HitPoints + 1);
            Assert.InRange(build.Stats.Armour, machine.Armour - 1, machine.Armour + 1);
            Assert.Equal(2, build.Weapons.Count);
            var grown = new ArenaForm(machine, ArenaBalance.MostLevel).Resolve(Arenas.Data, state.Loadout);
            Assert.True(grown.Stats.HitPoints > build.Stats.HitPoints * 1.5f);
        }
    }

    [Fact]
    public void Teams_are_filled_up_with_bots_on_other_machines_and_a_person_keeps_theirs()
    {
        var options = ArenaCatalogue.Settled(new BattleOptions { TeamA = [Race.Red], TeamB = [Race.Blue], Arena = new ArenaOptions(), Tier = 7, Lives = 4 });
        var mine = new BattleHero(Race.Red, "Me", "knight3", [new BattleItem("ION_CANNON", WiredSlot.Weapon(Machines.Sim.Combat.Mounting.Right), 3)]);
        var composed = BattleBots.Compose(options, [mine], "arena");
        Assert.Equal(6, composed.Heroes.Count);
        Assert.Equal((1, 1), (composed.Tier, composed.Lives));
        var kept = composed.Heroes.Single(h => !h.Bot);
        Assert.Equal("knight3", kept.Chassis);
        Assert.DoesNotContain(kept.Items, i => i.Catalogue == "ION_CANNON");
        foreach (var team in BattleSeats.Of(composed).GroupBy(s => s.Team))
            Assert.Equal(3, team.Select(s => composed.Heroes.Single(h => h.Player == s.Player).Chassis).Distinct().Count());
        Assert.Null(ArenaCatalogue.WhyNot(mine));
        Assert.NotNull(ArenaCatalogue.WhyNot(mine with { Chassis = "colossus3" }));
    }

    [Fact]
    public void Buildings_open_from_the_outside_in_and_the_core_with_the_first_gate()
    {
        var world = Arenas.Begun();
        var arena = world.Arena!;
        var (outer, inner) = (Arenas.Building(world, ArenaKind.Tower, 1, 0), Arenas.Building(world, ArenaKind.Tower, 1, 0, 1));
        var gate = Arenas.Building(world, ArenaKind.Gate, 1, 0);
        var core = arena.Core(1);
        Assert.True(arena.Open(outer));
        Assert.All(new[] { inner, gate, core }, b => Assert.False(arena.Open(b)));
        // What is not open takes nothing.
        var before = core.Building.HitPoints;
        world.Damage(core.Building, 5000, Race.Red);
        Assert.Equal(before, core.Building.HitPoints);
        // Nor does anything from its own side.
        world.Damage(outer.Building, 5000, Race.Blue);
        Assert.Equal(outer.Building.MaxHitPoints, outer.Building.HitPoints);
        Arenas.Fell(world, outer);
        Assert.True(arena.Open(inner));
        Assert.False(arena.Open(gate));
        Arenas.Fell(world, inner);
        Assert.True(arena.Open(gate));
        Assert.False(arena.Open(core));
        Arenas.Fell(world, gate);
        Assert.True(arena.Open(core));
        Assert.False(arena.Open(arena.Core(0)));
        Assert.Null(world.Battle!.Result);
        Arenas.Fell(world, core);
        Assert.Equal((0, BattleEnd.Core), (world.Battle!.Result!.Winner!.Value, world.Battle.Result.Reason));
    }

    [Fact]
    public void Troops_march_down_both_lanes_meet_and_nobody_orders_them()
    {
        var world = Arenas.Begun();
        Battles.Run(world, ArenaBalance.FirstWave + 1);
        var arena = world.Arena!;
        Assert.Equal(1, arena.Wave);
        Assert.Equal(4 * 5, arena.Troops.Count);
        var troop = arena.Troops.First(t => t.Team == 0);
        Arenas.Do(world, Arenas.Player(world, 0, 0), new MoveCommand(Race.Red, [troop.Machine.Id], new Vector2(300, 300)));
        Assert.False(troop.Machine.Order is MoveOrder { Target: { X: 300, Y: 300 } }, "a player ordered a troop");
        var events = Battles.Run(world, 60);
        // They have come to the middle of their lanes and fought there.
        Assert.Contains(events, e => e.Kind == GameEventKind.Destroyed);
        foreach (var lane in new[] { 0, 1 })
            Assert.Contains(arena.Troops, t => t.Lane == lane && arena.Along(lane, t.Team, t.Machine.Position) > arena.Length(lane) * 0.4f);
        Assert.All(arena.Troops, t => Assert.True(arena.Beside(t.Lane, t.Team, t.Machine.Position) < 60, $"{t.Machine.Position} is off its lane"));
    }

    [Fact]
    public void A_fallen_gate_makes_the_lanes_waves_stronger()
    {
        var world = Arenas.Begun();
        foreach (var building in new[] { Arenas.Building(world, ArenaKind.Tower, 1, 0), Arenas.Building(world, ArenaKind.Tower, 1, 0, 1), Arenas.Building(world, ArenaKind.Gate, 1, 0) })
            Arenas.Fell(world, building);
        Battles.Run(world, ArenaBalance.FirstWave + 1);
        var troops = world.Arena!.Troops;
        Assert.Contains(troops, t => t.Team == 0 && t.Lane == 0 && t.Kind == ArenaCatalogue.Breaker);
        Assert.DoesNotContain(troops, t => (t.Team != 0 || t.Lane != 0) && t.Kind == ArenaCatalogue.Breaker);
        int Tough(int team, int lane) => troops.First(t => t.Team == team && t.Lane == lane && t.Kind == ArenaCatalogue.Rifleman).Machine.MaxHitPoints;
        Assert.True(Tough(0, 0) > Tough(0, 1));
        Assert.Equal(Tough(0, 1), Tough(1, 1));
    }

    [Theory]
    [InlineData(1)]
    [InlineData(ArenaCatalogue.TurretSize)]
    public void A_tower_prefers_troops_until_a_hero_hits_one_of_its_own_beside_it(float turrets)
    {
        var world = Arenas.Begun(turrets: turrets);
        var tower = Arenas.Building(world, ArenaKind.Tower, 1, 0);
        Battles.Run(world, ArenaBalance.FirstWave + 0.5f);
        var troop = world.Arena!.Troops.First(t => t.Team == 0 && t.Lane == 0).Machine;
        var (enemy, friend) = (Arenas.Hero(world, 0, 0), Arenas.Hero(world, 1, 0));
        Vector2 Beside(float along) => world.Arena.At(0, 1, world.Arena.Along(0, 1, tower.Building.Position) + along);
        enemy.Position = Beside(20);
        Assert.True(Seen(1.5f) == enemy.Id, "alone before it, the hero is its mark");
        troop.Position = Beside(30);
        Assert.True(Seen(1.5f) == troop.Id, "a troop comes before a hero");
        friend.Position = Beside(-10);
        world.Damage(friend, 5, Race.Red, enemy, player: Arenas.Player(world, 0, 0));
        Assert.True(Seen(0.2f) == enemy.Id, "a hero that hits its own comes before all");

        int Seen(float seconds)
        {
            foreach (var step in Enumerable.Range(0, (int)(seconds / GameWorld.Dt)))
            {
                foreach (var machine in new[] { enemy, friend, troop })
                {
                    machine.HitPoints = machine.MaxHitPoints;
                    machine.Armour = machine.MaxArmour;
                    if (machine == troop)
                        troop.Position = troop.Position is var p && Vector2.Distance(p, Beside(30)) < 40 ? Beside(30) : p;
                }
                world.Step();
            }
            return world.AimOf(tower.Id)?.Id ?? 0;
        }
    }

    [Fact]
    public void A_building_takes_much_less_from_a_hero_without_troops_beside_it()
    {
        var world = Arenas.Begun();
        var tower = Arenas.Building(world, ArenaKind.Tower, 1, 0).Building;
        tower.Armour = 0;
        var (hero, player) = (Arenas.Hero(world, 0, 0), Arenas.Player(world, 0, 0));
        int Hit()
        {
            var before = tower.HitPoints;
            world.Damage(tower, 100, Race.Red, hero, "BOLTER", player: player);
            return before - tower.HitPoints;
        }
        Assert.Equal(30, Hit());
        Battles.Run(world, ArenaBalance.FirstWave + 0.5f);
        world.Arena!.Troops.First(t => t.Team == 0).Machine.Position = tower.Position + new Vector2(20, 0);
        Assert.InRange(Hit(), 95, 100);
    }

    [Fact]
    public void A_kill_pays_whoever_hit_last_and_who_helped_and_the_fallen_come_back_with_their_purse()
    {
        var world = Arenas.Begun();
        var (killer, helper, victim) = (Arenas.Player(world, 0, 0), Arenas.Player(world, 0, 1), Arenas.Player(world, 1, 0));
        var fallen = Arenas.Hero(world, 1, 0);
        var purse = world.Wired!.Heroes[victim].Bank;
        var before = (world.Wired.Heroes[killer].Bank, world.Wired.Heroes[helper].Bank);
        world.Damage(fallen, 20, Race.Red, Arenas.Hero(world, 0, 1), player: helper);
        world.Damage(fallen, 20, Race.Red, Arenas.Hero(world, 0, 0), player: killer);
        // A tower deals the last blow; the kill is still the hero's that hit it last.
        world.Damage(fallen, 1_000_000, Race.Red);
        var told = world.Events.Single(e => e.Kind == GameEventKind.BattleHeroKilled);
        Assert.Equal((victim, killer), (told.Player!.Value, told.By!.Value));
        Assert.Equal(1, world.Battle!.Tally[killer].Kills);
        Assert.Equal(1, world.Arena!.Heroes[helper].Assists);
        Assert.Equal(before.Item1 + ArenaBalance.KillCredits, world.Wired.Heroes[killer].Bank, 1);
        Assert.Equal(before.Item2 + ArenaBalance.KillCredits * ArenaBalance.AssistShare, world.Wired.Heroes[helper].Bank, 1);
        world.Step();
        Assert.Null(world.HeroOf(victim));
        Assert.True(world.Wired.Heroes[victim].Bank >= purse);
        Battles.Run(world, ArenaBalance.RespawnWait(1) - 0.5f);
        Assert.Null(world.HeroOf(victim));
        Battles.Run(world, 1);
        Assert.NotNull(world.HeroOf(victim));
        // There is always another body.
        Assert.Null(world.Battle.Result);
    }

    [Fact]
    public void A_level_makes_the_machine_tougher_where_it_stands()
    {
        var world = Arenas.Begun();
        var player = Arenas.Player(world, 0, 0);
        var hero = Arenas.Hero(world, 0, 0);
        var (hp, id) = (hero.MaxHitPoints, hero.Id);
        for (var i = 0; i < 3; i++)
        {
            world.Damage(Arenas.Hero(world, 1, i), 5, Race.Red, hero, player: player);
            world.Damage(Arenas.Hero(world, 1, i), 1_000_000, Race.Red, hero, player: player);
        }
        Assert.True(world.Arena!.Heroes[player].Level >= 2);
        Assert.Contains(world.Events, e => e.Kind == GameEventKind.ArenaLevelUp && e.Player == player);
        Assert.Equal(id, world.HeroOf(player)!.Id);
        Assert.True(hero.MaxHitPoints > hp);
        Assert.Equal(hero.MaxHitPoints, hero.HitPoints);
        Assert.Equal(2, hero.Weapons.Count);
    }

    [Fact]
    public void A_point_is_taken_freed_first_and_held_while_contested()
    {
        var world = Arenas.Begun();
        var point = world.Arena!.Points[0];
        var (red, blue) = (Arenas.Hero(world, 0, 0), Arenas.Hero(world, 1, 0));
        var home = red.Position;
        red.Position = point.Place.Position;
        var events = Battles.Run(world, ArenaBalance.CaptureTime + 0.3f);
        Assert.Equal(0, point.Owner);
        Assert.Contains(events, e => e.Kind == GameEventKind.ArenaPointTaken && e.Other == 0);
        blue.Position = point.Place.Position + new Vector2(6, 0);
        Battles.Run(world, 3);
        Assert.True(point.Contested);
        Assert.Equal(0, point.Owner);
        red.Position = home;
        Battles.Run(world, ArenaBalance.CaptureTime + 0.3f);
        Assert.Equal(-1, point.Owner);
        Battles.Run(world, ArenaBalance.CaptureTime);
        Assert.Equal(1, point.Owner);
        Assert.Equal(1 + ArenaBalance.PointDamage, world.Arena.DamageOf(1, world.Time), 3);
    }

    [Fact]
    public void The_boss_comes_and_makes_the_team_that_fells_it_stronger_for_a_while()
    {
        var world = Arenas.Begun();
        var arena = world.Arena!;
        var events = Battles.Run(world, ArenaBalance.BossFirst + 0.2f);
        Assert.Contains(events, e => e.Kind == GameEventKind.ArenaBossCame);
        var boss = world.Find<Machine>(arena.Boss!.Value)!;
        Assert.True(world.AreEnemies(boss.Race, Race.Red) && world.AreEnemies(boss.Race, Race.Blue));
        // Left alone it stands at its lair.
        Battles.Run(world, 5);
        Assert.True(Vector2.Distance(boss.Position, arena.Map.Boss.Position) < 6);
        var player = Arenas.Player(world, 1, 2);
        world.Damage(boss, 1_000_000, Race.Blue, Arenas.Hero(world, 1, 2), player: player);
        world.Damage(boss, 1_000_000, Race.Blue, Arenas.Hero(world, 1, 2), player: player);
        events = Battles.Run(world, 0.2f);
        Assert.Contains(events, e => e.Kind == GameEventKind.ArenaBossFell && e.Other == 1 && e.By == player);
        Assert.True(arena.Boosted(1, world.Time));
        Assert.False(arena.Boosted(0, world.Time));
        Assert.Null(arena.Boss);
        Battles.Run(world, ArenaBalance.BossBoost);
        Assert.False(arena.Boosted(1, world.Time));
    }

    [Fact]
    public void The_shop_is_open_at_the_own_core_and_sells_no_chassis()
    {
        var world = Arenas.Begun();
        var player = Arenas.Player(world, 0, 0);
        var state = world.Wired!.Heroes[player];
        Assert.Null(world.WhyNoHangar(state));
        var bank = state.Bank;
        Assert.Null(Arenas.Do(world, player, new WiredBuyCommand(Race.Red, "drive", WiredSlot.Module(0))));
        Assert.True(state.Bank < bank);
        Assert.Equal("drive", state.Loadout.Modules[0]!.Catalogue);
        Assert.NotNull(Arenas.Do(world, player, new WiredBuyCommand(Race.Red, "knight4")));
        Assert.NotNull(Arenas.Do(world, player, new WiredBuyCommand(Race.Red, "scrap")));
        Assert.NotNull(Arenas.Do(world, player, new WiredReadyCommand(Race.Red)));
        // Another's purse is not touched.
        Assert.Equal(world.Wired.Heroes[Arenas.Player(world, 0, 1)].Bank, bank + 0.1f, 0);
        world.HeroOf(player)!.Position = world.Arena!.Map.Boss.Position;
        Assert.NotNull(world.WhyNoHangar(state));
        Assert.NotNull(Arenas.Do(world, player, new WiredBuyCommand(Race.Red, "plates", WiredSlot.Module(1))));
    }

    [Fact]
    public void A_hero_is_called_home_unless_it_is_hit()
    {
        var world = Arenas.Begun();
        var player = Arenas.Player(world, 0, 0);
        var hero = Arenas.Hero(world, 0, 0);
        Assert.NotNull(Arenas.Do(world, player, new WiredRecallCommand(Race.Red)));
        hero.Position = world.Arena!.Points[0].Place.Position;
        Assert.Null(Arenas.Do(world, player, new WiredRecallCommand(Race.Red)));
        Battles.Run(world, 2);
        world.Damage(hero, 5, Race.Blue, Arenas.Hero(world, 1, 0), player: Arenas.Player(world, 1, 0));
        Battles.Run(world, ArenaBalance.RecallTime);
        Assert.False(world.AtHome(world.Wired!.Heroes[player], hero));
        Assert.Null(Arenas.Do(world, player, new WiredRecallCommand(Race.Red)));
        Battles.Run(world, ArenaBalance.RecallTime + 0.2f);
        Assert.True(world.AtHome(world.Wired.Heroes[player], hero));
        Assert.True(world.Arena.Heroes[player].RecallReadyAt > world.Time);
    }

    [Fact]
    public void When_the_time_is_up_the_team_with_more_standing_wins()
    {
        var world = Arenas.Begun();
        Arenas.Fell(world, Arenas.Building(world, ArenaKind.Tower, 0, 1));
        // Without marching troops it would be the same, only slower: the clock is set, not waited for.
        typeof(BattleRun).GetField($"<{nameof(BattleRun.OpeningEnds)}>k__BackingField", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance)!
            .SetValue(world.Battle!, world.Time - ArenaBalance.TimeLimit + 1);
        Battles.Run(world, 1.5f);
        Assert.Equal((1, BattleEnd.Time), (world.Battle!.Result!.Winner!.Value, world.Battle.Result.Reason));
    }

    [Fact]
    public void The_options_of_an_arena_and_its_commands_go_over_the_wire()
    {
        var options = new MatchOptions { Battle = ArenaCatalogue.Settled(new BattleOptions { Arena = new ArenaOptions { TurretSize = 3, Bots = ArenaBots.Hard } }) };
        var back = JsonSerializer.Deserialize<MatchOptions>(JsonSerializer.Serialize(options, NetJson.Options), NetJson.Options)!;
        Assert.Equal(ArenaBots.Hard, back.Battle!.Arena!.Bots);
        Assert.Equal(ArenaCatalogue.TurretSize, back.Battle!.Arena!.TurretSize);
        // One from before the turrets grew does not say, and plays with the original's size.
        Assert.Equal(1, JsonSerializer.Deserialize<ArenaOptions>("{}", NetJson.Options)!.TurretSize);
        Command command = new WiredRecallCommand(Race.Blue, On: false);
        Assert.Equal(command, JsonSerializer.Deserialize<Command>(JsonSerializer.Serialize(command, NetJson.Options), NetJson.Options));
        // A battle that is no arena says nothing of one.
        Assert.Null(JsonSerializer.Deserialize<MatchOptions>(JsonSerializer.Serialize(new MatchOptions { Battle = new BattleOptions() }, NetJson.Options), NetJson.Options)!.Battle!.Arena);
    }

    /// <summary>What the HUD shows is seen from the player's own side: what is ours to one team is theirs to the other.</summary>
    [Fact]
    public void The_readout_shows_each_team_its_own_side()
    {
        var world = Arenas.Begun();
        var (red, blue) = (Arenas.Player(world, 0, 0), Arenas.Player(world, 1, 0));
        var tower = Arenas.Building(world, ArenaKind.Tower, 1, 0);
        Arenas.Fell(world, tower, red);
        var ours = Machines.Game.ArenaReadout.Of(world, red)!;
        var theirs = Machines.Game.ArenaReadout.Of(world, blue)!;
        Assert.True(ours.Theirs.InLane(0).First().Down);
        Assert.True(theirs.Ours.InLane(0).First().Down);
        Assert.True(ours.Theirs.InLane(0).ElementAt(1).Open, "the inner tower opens once the outer one is down");
        Assert.False(ours.Theirs.Core.Open);
        Assert.Equal([ArenaKind.Tower, ArenaKind.Tower, ArenaKind.Gate], ours.Ours.InLane(1).Select(b => b.Kind));
        Assert.Equal(ours.Elapsed, theirs.Elapsed);
        Assert.Equal((world.Arena!.Heroes[red].Level, (int)world.Bank(world.Wired!.Heroes[red])), (ours.Level, ours.Bank));

        // A point leans to whoever stands in it: to the one side it is theirs, to the other the enemy's.
        var place = world.Arena.Points[0].Place;
        world.HeroOf(red)!.Position = place.Position;
        Battles.Run(world, ArenaBalance.CaptureTime + 1);
        ours = Machines.Game.ArenaReadout.Of(world, red)!;
        theirs = Machines.Game.ArenaReadout.Of(world, blue)!;
        Assert.Equal((1, -1), (ours.Points[0].Owner, theirs.Points[0].Owner));
        Assert.True(ours.Points[0].Held > 0.99f && theirs.Points[0].Held < -0.99f);
        Assert.Equal((1, 0), (ours.Ours.Points, ours.Theirs.Points));
        Assert.Null(Machines.Game.ArenaReadout.Of(world, new PlayerId(29)));
    }

    /// <summary>Evenly matched teams must break through too: buildings take more as the match goes on.</summary>
    [Fact]
    public void Buildings_wear_as_the_match_goes_on()
    {
        Assert.Equal(1, ArenaBalance.Wear(0));
        Assert.Equal(1, ArenaBalance.Wear(ArenaBalance.WearFrom));
        Assert.True(ArenaBalance.Wear(10) < ArenaBalance.Wear(18) && ArenaBalance.Wear(18) < ArenaBalance.Wear(20));
        Assert.True(ArenaBalance.Wear(20) - ArenaBalance.Wear(19) > ArenaBalance.Wear(11) - ArenaBalance.Wear(10));
    }

    [Fact]
    public void Two_worlds_of_the_same_seed_stay_alike()
    {
        var (one, two) = (Arenas.New(bots: true, machines: ["knight3", "reaper3", "ballista3", "overseer3", "commander4"]), Arenas.New(bots: true, machines: ["knight3", "reaper3", "ballista3", "overseer3", "commander4"]));
        for (var i = 0; i < 20 * 300; i++)
        {
            one.Step();
            two.Step();
            if (i % 200 == 0)
                Assert.Equal(one.Checksum(), two.Checksum());
        }
        Assert.Equal(one.Checksum(), two.Checksum());
        Assert.Contains(one.Arena!.Heroes.Values, h => h.Troops > 0);
    }

    [Theory]
    [InlineData("arena", 2)]
    [InlineData("fortmult", 3)]
    public void Bots_play_a_match_to_a_core(string map, int seed)
    {
        var world = Arenas.New(map, seed, bots: true, machines: ["knight3", "reaper3", "grunt3", "overseer3", "commander4", "ballista3"]);
        for (var i = 0; i < 40 * 60 * 20 && !world.Battle!.Over; i++)
            world.Step();
        Assert.Equal(BattleEnd.Core, world.Battle!.Result!.Reason);
        Assert.InRange(world.Battle.Elapsed / 60, 10, 32);
        Assert.All(world.Arena!.Heroes.Values, h => Assert.True(h.Level >= 6, $"level {h.Level}"));
        Assert.All(world.Wired!.Heroes.Values, h => Assert.True(h.Loadout.Modules.Any(m => m is not null), "a bot never shopped"));
    }
}
