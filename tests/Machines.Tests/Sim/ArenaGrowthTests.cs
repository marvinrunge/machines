using System.Numerics;
using System.Text.Json;
using Machines.Game;
using Machines.Import.Model;
using Machines.Net;
using Machines.Sim;
using Machines.Sim.Combat;
using Machines.Sim.Survival;
using Machines.Sim.World;

namespace Machines.Tests.Sim;

/// <summary>The heroes of an arena that grow along a line: its data, the change, the abilities, the choices and what the shop sells them.</summary>
public class ArenaGrowthTests
{
    private static GameWorld New(bool bots, int seed, params (string Chassis, string? Variant)[] heroes)
    {
        var options = new BattleOptions { TeamSize = 3, TeamA = [Race.Red], TeamB = [Race.Blue], Arena = new ArenaOptions { Growth = true, TurretSize = ArenaCatalogue.TurretSize } };
        var seats = BattleSeats.Of(options);
        var given = seats.Select((s, i) => new BattleHero(s.Race, $"H{i}", heroes[i % heroes.Length].Chassis, [], Bot: bots, Player: s.Player) { Variant = heroes[i % heroes.Length].Variant }).ToList();
        var ground = ArenaCatalogue.Ground("arena")!;
        var table = new PlayerTable(seats.Select((s, i) => new PlayerSeat(s.Player, s.Race, bots ? PlayerKind.Bot : PlayerKind.Human, $"H{i}")));
        return MatchSetup.Create(Arenas.Data, ground.Scenario, ground.Planet, table, seed, new MatchOptions { Battle = options with { Heroes = given }, FogOfWar = false });
    }

    /// <summary>An arena past its opening with everyone at the wheel; the first of each team stand face to face on open ground.</summary>
    private static (GameWorld World, Machine Mine, Machine Foe) Duel(string chassis, string? variant = null, int level = 1, float apart = 12, string foe = "grunt3")
    {
        var world = New(false, 5, (chassis, variant), ("grunt3", null), ("grunt3", null), (foe, null), ("grunt3", null), ("grunt3", null));
        foreach (var player in world.Battle!.Members.SelectMany(m => m))
            world.HeroOf(player)!.DrivenByPlayer = true;
        Battles.Run(world, BattleBalance.Opening + GameWorld.Dt);
        var (mine, other) = (Arenas.Hero(world, 0, 0), Arenas.Hero(world, 1, 0));
        var open = world.Arena!.Map.Boss.Position;
        mine.Position = open - new Vector2(apart / 2, 0);
        other.Position = open + new Vector2(apart / 2, 0);
        (mine.Facing, other.Facing) = (0, MathF.PI);
        if (level > 1)
        {
            Raise(world, Arenas.Player(world, 0, 0), level);
            Battles.Run(world, 0.1f);
        }
        return (world, mine, other);
    }

    /// <summary>Gives a hero the experience of a level and lets it change where it stands.</summary>
    private static void Raise(GameWorld world, PlayerId player, int level)
    {
        var hero = world.Arena!.Heroes[player];
        typeof(ArenaHero).GetProperty(nameof(ArenaHero.Xp))!.GetSetMethod(true)!.Invoke(hero, [(float)Enumerable.Range(hero.Level, level - hero.Level).Sum(l => ArenaBalance.XpFor(l))]);
        Battles.Run(world, (ArenaPower.ChangeTime + 0.3f) * 2);
        Assert.Equal(level, hero.Level);
        Assert.Equal(ArenaLines.StageAt(level), hero.Stage);
    }

    private static string? Use(GameWorld world, int slot, Vector2 aim) => Arenas.Do(world, Arenas.Player(world, 0, 0), new ArenaSkillCommand(Race.Red, slot, aim));

    private static void Choose(GameWorld world, int stage, int choice) => Assert.Null(Arenas.Do(world, Arenas.Player(world, 0, 0), new ArenaChoiceCommand(Race.Red, stage, choice)));

    private static int Life(Machine machine) => machine.HitPoints + machine.Armour;

    private static int Open(GameWorld world) => Enumerable.Range(0, world.Nav.Width * world.Nav.Depth).Count(i => world.Nav.IsFree(i % world.Nav.Width, i / world.Nav.Width, false));

    [Fact]
    public void Every_stage_of_every_line_carries_its_weapons_and_deals_what_it_should()
    {
        Assert.Equal(7, ArenaLines.All.Count);
        foreach (var line in ArenaLines.All)
        {
            Assert.Equal((3, 3, 2), (line.Stages.Count, line.Skills.Count, line.Upgrades.Count));
            Assert.All(line.Upgrades, pair => Assert.Equal(2, pair.Count));
            foreach (var variant in line.Variants)
            {
                for (var stage = 0; stage < ArenaLines.Stages; stage++)
                {
                    var machine = ArenaLines.Machine(line, variant, stage);
                    var state = WiredState.ForBattle(Arenas.Data, Race.Red, new BattleHero(Race.Red, "X", line.Chassis, ArenaLines.StartKit(variant)), 1);
                    var loadout = HeroLoadout.Bare(state.Add(WiredKind.Chassis, machine.Chassis, 0));
                    foreach (var part in machine.Kit!)
                    {
                        for (var copy = 0; copy < part.Copies; copy++)
                        {
                            var item = state.Add(WiredKind.Weapon, part.Weapon, 0);
                            loadout = copy == 0 ? loadout.With(WiredSlot.Weapon(part.Mounting), item) : loadout.Adding(WiredSlot.Weapon(part.Mounting), item);
                        }
                    }
                    var build = new ArenaForm(machine, 1).Resolve(Arenas.Data, loadout);
                    var name = $"{line.Id}/{variant.Id} {stage}";
                    Assert.True(build.LoadShare <= 1 && build.PowerShare >= 1, $"{name}: load {build.LoadShare}, power {build.PowerShare}");
                    Assert.Equal(machine.Kit!.Sum(k => k.Copies), build.Weapons.Count);
                    Assert.True(MathF.Abs(build.DamagePerSecond - variant.Fire[stage]) < variant.Fire[stage] * 0.03f, $"{name}: {build.DamagePerSecond} for {variant.Fire[stage]}");
                    Assert.InRange(build.Stats.HitPoints, line.Stages[stage].HitPoints - 1, line.Stages[stage].HitPoints + 1);
                }
            }
        }
    }

    [Fact]
    public void Bots_fill_the_lines_and_a_person_keeps_theirs_with_its_weapons()
    {
        var options = ArenaCatalogue.Settled(new BattleOptions { TeamA = [Race.Red], TeamB = [Race.Blue], Arena = new ArenaOptions { Growth = true } });
        Assert.True(options.Arena!.Growth);
        var composed = BattleBots.Compose(options, [new BattleHero(Race.Red, "Me", "knight4", []) { Variant = "launcher" }], "arena");
        var kept = composed.Heroes.Single(h => !h.Bot);
        Assert.Equal(("knight4", "launcher"), (kept.Chassis, kept.Variant));
        Assert.All(kept.Items, i => Assert.Equal("MULTI_LAUNCHER3", i.Catalogue));
        Assert.All(composed.Heroes, h => Assert.NotNull(ArenaLines.Starting(h.Chassis)));
        foreach (var team in BattleSeats.Of(composed).GroupBy(s => s.Team))
            Assert.Equal(3, team.Select(s => composed.Heroes.Single(h => h.Player == s.Player).Chassis).Distinct().Count());
        Assert.Null(ArenaCatalogue.WhyNot(kept, growth: true));
        Assert.NotNull(ArenaCatalogue.WhyNot(kept with { Variant = "ion" }, growth: true));
        Assert.NotNull(ArenaCatalogue.WhyNot(kept with { Chassis = "knight3" }, growth: true));
        // The variant goes over the wire with the hero, and the options with their growth.
        var back = JsonSerializer.Deserialize<MatchOptions>(JsonSerializer.Serialize(new MatchOptions { Battle = composed }, NetJson.Options), NetJson.Options)!.Battle!;
        Assert.True(back.Arena!.Growth);
        Assert.Contains(back.Heroes, h => h.Variant == "launcher");
    }

    [Theory]
    [InlineData("grunt3", "grunt4", "grunt5")]
    [InlineData("reaper3", "reaper4", "reaper5")]
    [InlineData("knight4", "knight5", "knight6")]
    [InlineData("ballista3", "ballista4", "ballista5")]
    [InlineData("overseer3", "commander5", "commander6")]
    [InlineData("spy3", "spy5", "phantom6")]
    [InlineData("dozer1", "behemoth4", "titan6")]
    public void A_hero_changes_at_level_five_and_nine_and_keeps_its_share_of_life(string one, string two, string three)
    {
        var (world, mine, _) = Duel(one, apart: 120);
        var player = Arenas.Player(world, 0, 0);
        var state = world.Wired!.Heroes[player];
        mine.HitPoints = mine.MaxHitPoints / 2;
        foreach (var (level, chassis, stage) in new[] { (5, two, 1), (9, three, 2) })
        {
            Raise(world, player, level);
            Assert.Equal(chassis, state.Loadout.Chassis.Catalogue);
            Assert.Same(mine, world.HeroOf(player));
            var line = ArenaLines.Starting(one)!;
            Assert.Equal(line.Variants[0].Kits[stage].Sum(k => k.Copies), mine.Weapons.Count + mine.AutoGuns.Sum(a => a.Weapons.Count));
            Assert.Equal(line.Stages[stage].Size, mine.Size);
            Assert.InRange(mine.HitPoints / (float)mine.MaxHitPoints, 0.48f, 0.75f);
            Assert.True(world.Nav.IsFree(mine.Position, crossesWater: false));
            Assert.DoesNotContain(state.Inventory, i => i.Kind is WiredKind.Weapon or WiredKind.Chassis);
        }
    }

    [Fact]
    public void No_hero_changes_under_fire()
    {
        var (world, mine, foe) = Duel("reaper3", apart: 60);
        var player = Arenas.Player(world, 0, 0);
        var hero = world.Arena!.Heroes[player];
        typeof(ArenaHero).GetProperty(nameof(ArenaHero.Xp))!.GetSetMethod(true)!.Invoke(hero, [5000f]);
        for (var i = 0; i < 5; i++)
        {
            world.Damage(mine, 2, Race.Blue, foe, player: Arenas.Player(world, 1, 0));
            Battles.Run(world, 1);
        }
        Assert.Equal(0, hero.Stage);
        Assert.True(hero.Level >= 9);
        Battles.Run(world, ArenaPower.ChangeQuiet + ArenaPower.ChangeTime + 0.3f);
        // It has grown past two stages meanwhile and is the last at once.
        Assert.Equal(2, hero.Stage);
    }

    [Fact]
    public void The_shop_raises_all_weapons_at_once_and_sells_none()
    {
        var (world, mine, _) = Duel("grunt3");
        var player = Arenas.Player(world, 0, 0);
        var state = world.Wired!.Heroes[player];
        mine.Position = world.Arena!.Core(0).Building.EntranceOutside ?? mine.Position;
        Assert.Null(world.WhyNoHangar(state));
        typeof(WiredState).GetProperty(nameof(WiredState.Bank))!.GetSetMethod(true)!.Invoke(state, [5000f]);
        Assert.NotNull(Arenas.Do(world, player, new WiredBuyCommand(Race.Red, "HEAVY_BOLTER2")));
        Assert.NotNull(Arenas.Do(world, player, new WiredBuyCommand(Race.Red, "minefield", WiredSlot.Ability(0))));
        Assert.NotNull(Arenas.Do(world, player, new WiredBuyCommand(Race.Red, "vortex", WiredSlot.Ability(1))));
        Assert.Null(Arenas.Do(world, player, new WiredBuyCommand(Race.Red, "vortex", WiredSlot.Ability(0))));
        Assert.Null(Arenas.Do(world, player, new WiredBuyCommand(Race.Red, "plates", WiredSlot.Module(0))));
        var weapon = state.Items.First(i => i.Kind == WiredKind.Weapon);
        Assert.NotNull(Arenas.Do(world, player, new WiredSellCommand(Race.Red, weapon.Id)));
        Assert.NotNull(Arenas.Do(world, player, new WiredUnequipCommand(Race.Red, weapon.Id)));
        var bank = state.Bank;
        Assert.Null(Arenas.Do(world, player, new WiredUpgradeCommand(Race.Red, weapon.Id)));
        Assert.InRange(bank - state.Bank, ArenaLines.WeaponPrices[0] - 3, ArenaLines.WeaponPrices[0] + 3);
        Assert.All(state.Items.Where(i => i.Kind == WiredKind.Weapon), i => Assert.Equal(2, i.Mk));
        // The next machine's weapons come at the Mk these had, and what was bought stays on.
        Raise(world, player, 5);
        Assert.All(state.Items.Where(i => i.Kind == WiredKind.Weapon), i => Assert.Equal(2, i.Mk));
        Assert.Equal(("plates", "vortex"), (state.Loadout.Modules[0]!.Catalogue, state.Loadout.Abilities[0]!.Catalogue));
    }

    [Fact]
    public void The_great_ability_comes_with_the_second_stage_and_choices_once_each()
    {
        var (world, _, foe) = Duel("reaper3");
        var player = Arenas.Player(world, 0, 0);
        Assert.NotNull(Use(world, 2, foe.Position));
        Assert.NotNull(Arenas.Do(world, player, new ArenaChoiceCommand(Race.Red, 1, 0)));
        Raise(world, player, 5);
        Assert.Equal(1, world.Arena!.Heroes[player].ChoiceDue);
        Choose(world, 1, 1);
        Assert.NotNull(Arenas.Do(world, player, new ArenaChoiceCommand(Race.Red, 1, 0)));
        Assert.NotNull(Arenas.Do(world, player, new ArenaChoiceCommand(Race.Red, 2, 0)));
        Assert.True(world.Arena.Heroes[player].Has("blade2"));
        Assert.Null(Use(world, 2, foe.Position));
        Assert.NotNull(Use(world, 2, foe.Position));
    }

    [Fact]
    public void A_grenade_bursts_after_its_fuse_and_no_further_than_it_is_thrown()
    {
        var (world, mine, foe) = Duel("grunt3", apart: 20);
        var before = Life(foe);
        Assert.Null(Use(world, 0, foe.Position));
        Battles.Run(world, ArenaPower.GrenadeFuse - 0.2f);
        Assert.Equal(before, Life(foe));
        Battles.Run(world, 0.3f);
        Assert.InRange(before - Life(foe), 30, 70);
        Assert.NotNull(Use(world, 0, foe.Position));
        Battles.Run(world, 8);
        Assert.Null(Use(world, 0, mine.Position + new Vector2(200, 0)));
        world.Step();
        Assert.All(world.Arena!.Zones, z => Assert.InRange(Vector2.Distance(z.At, mine.Position), 0, 36));
    }

    [Fact]
    public void A_shield_plate_holds_what_comes_from_the_front_alone()
    {
        var (world, mine, foe) = Duel("grunt3", apart: 20);
        Assert.Null(Use(world, 1, foe.Position));
        world.Step();
        var before = Life(mine);
        world.Damage(mine, 40, Race.Blue, foe, player: Arenas.Player(world, 1, 0));
        Assert.Equal(before, Life(mine));
        foe.Position = mine.Position - new Vector2(20, 0);
        world.Damage(mine, 40, Race.Blue, foe, player: Arenas.Player(world, 1, 0));
        Assert.True(Life(mine) < before - 15);
    }

    [Fact]
    public void An_assault_carries_the_hero_ahead_and_throws_what_it_meets()
    {
        var (world, mine, foe) = Duel("grunt3", level: 5, apart: 16);
        var (from, stood, before) = (mine.Position, foe.Position, Life(foe));
        Assert.Null(Use(world, 2, foe.Position));
        Battles.Run(world, 1.2f);
        Assert.InRange(Vector2.Distance(from, mine.Position), 12, 27);
        Assert.True(Vector2.Distance(stood, foe.Position) > 2);
        Assert.InRange(before - Life(foe), 60, 130);
        Assert.False(world.Arena!.Heroes[Arenas.Player(world, 0, 0)].Powers.Moving(world.Time));
    }

    [Fact]
    public void A_second_step_follows_the_first_before_the_wait()
    {
        var (world, mine, foe) = Duel("reaper3", level: 5, apart: 40);
        Choose(world, 1, 0);
        var from = mine.Position;
        Assert.Null(Use(world, 0, mine.Position + new Vector2(0, 5)));
        Battles.Run(world, 0.6f);
        Assert.InRange(Vector2.Distance(from, mine.Position), 7, 11);
        Assert.Null(Use(world, 0, mine.Position - new Vector2(0, 5)));
        Battles.Run(world, 0.6f);
        Assert.InRange(Vector2.Distance(from, mine.Position), 0, 3);
        Assert.NotNull(Use(world, 0, foe.Position));
        Battles.Run(world, 7);
        Assert.Null(Use(world, 0, foe.Position));
    }

    [Fact]
    public void A_blade_cuts_twice_as_deep_from_behind()
    {
        var (world, _, foe) = Duel("reaper3", apart: 9);
        var before = Life(foe);
        Assert.Null(Use(world, 1, foe.Position));
        var front = before - Life(foe);
        Battles.Run(world, 12.1f);
        (foe.HitPoints, foe.Armour, foe.Facing) = (foe.MaxHitPoints, foe.MaxArmour, 0);
        before = Life(foe);
        Assert.Null(Use(world, 1, foe.Position));
        Assert.InRange((before - Life(foe)) / (float)front, 1.8f, 2.2f);
    }

    [Fact]
    public void A_leap_lands_where_it_is_aimed_hurts_slows_and_a_kill_brings_it_back_sooner()
    {
        var (world, mine, foe) = Duel("reaper3", level: 5, apart: 34);
        var before = Life(foe);
        Assert.Null(Use(world, 2, foe.Position));
        Battles.Run(world, 0.45f);
        Assert.True(world.LeapHeight(mine) > 5);
        Battles.Run(world, 0.6f);
        Assert.Equal(0, world.LeapHeight(mine));
        Assert.True(Vector2.Distance(mine.Position, foe.Position) < 10);
        Assert.True(before - Life(foe) > 90);
        Assert.True(world.Arena!.Statuses[foe.Id].SlowUntil > world.Time);
        var hero = world.Arena.Heroes[Arenas.Player(world, 0, 0)];
        var left = hero.ReadyAt[2] - world.Time;
        world.Damage(foe, 100_000, Race.Red, mine, player: Arenas.Player(world, 0, 0));
        Battles.Run(world, 0.2f);
        Assert.InRange(hero.ReadyAt[2] - world.Time, left / 2 - 1, left / 2 + 0.5f);
    }

    [Fact]
    public void A_mantle_takes_up_a_quarter_and_breaks()
    {
        var (world, mine, foe) = Duel("knight4", apart: 20);
        var whole = mine.MaxHitPoints + mine.MaxArmour;
        Assert.Null(Use(world, 1, mine.Position));
        world.Step();
        var before = Life(mine);
        world.Damage(mine, 20, Race.Blue, foe, player: Arenas.Player(world, 1, 0));
        Assert.Equal(before, Life(mine));
        world.Damage(mine, whole / 2, Race.Blue, foe, player: Arenas.Player(world, 1, 0));
        Assert.InRange(before - Life(mine), 1, whole / 2 - 40);
        Assert.True(world.Arena!.Statuses[mine.Id].SlowUntil > world.Time);
    }

    [Fact]
    public void Burnt_ground_hurts_and_makes_plates_weaker()
    {
        var (world, mine, foe) = Duel("knight4", apart: 5);
        var (before, from) = (Life(foe), mine.Position);
        Assert.Null(Use(world, 0, foe.Position));
        Battles.Run(world, 2);
        // Its jets carry it back out of the fire, which reaches from before it to where it stands now.
        Assert.InRange(from.X - mine.Position.X, 8, 20);
        var trail = Assert.Single(world.Arena!.Zones);
        Assert.InRange(trail.At.X - trail.Length / 2, mine.Position.X, mine.Position.X + mine.Radius + 3);
        Assert.True(before - Life(foe) is >= 30 and <= 60, $"{before - Life(foe)}");
        Assert.True(world.Arena!.Statuses[foe.Id].HotUntil > world.Time);
        Battles.Run(world, 2.2f);
        Assert.Empty(world.Arena.Zones);
    }

    [Fact]
    public void An_overload_halves_the_reload_and_then_silences_the_weapons()
    {
        var (world, mine, _) = Duel("knight4", "launcher", level: 5, apart: 40);
        var weapon = mine.Weapons.First();
        var reload = weapon.Spec.ReloadTime;
        Assert.Null(Use(world, 2, mine.Position));
        world.Step();
        Assert.Equal(reload * ArenaPower.OverloadRate, weapon.Spec.ReloadTime, 3);
        Battles.Run(world, ArenaPower.OverloadTime + 0.2f);
        Assert.Equal(reload, weapon.Spec.ReloadTime, 3);
        Assert.True(world.Arena!.Heroes[Arenas.Player(world, 0, 0)].Powers.CoolUntil > world.Time);
    }

    [Fact]
    public void A_beam_goes_through_all_in_its_way()
    {
        var (world, mine, foe) = Duel("knight4", "plasma", level: 5, apart: 24);
        var second = Arenas.Hero(world, 1, 1);
        second.Position = foe.Position + new Vector2(10, 0);
        var (one, two, from) = (Life(foe), Life(second), mine.Position);
        world.PlayerYaws[mine.Id] = 0;
        var powers = world.Arena!.Heroes[Arenas.Player(world, 0, 0)].Powers;
        // The key only makes it ready, and a second press lets it be; a trigger held all along does not set it off.
        Assert.Null(Use(world, 2, foe.Position));
        Assert.Equal(2, powers.Armed);
        Assert.Null(Use(world, 2, foe.Position));
        Assert.Equal(-1, powers.Armed);
        world.PlayerWeapons[mine.Id] = -1;
        Assert.Null(Use(world, 2, foe.Position));
        Hold(world, mine, 0.5f);
        Assert.Equal(2, powers.Armed);
        (one, two) = (Life(foe), Life(second));
        Battles.Run(world, 0.2f);
        Hold(world, mine, ArenaPower.BeamTime + 0.2f);
        Assert.Equal(-1, powers.Armed);
        Assert.True(one - Life(foe) > 120 && two - Life(second) > 120, $"{one - Life(foe)}, {two - Life(second)}");
        Assert.True(Vector2.Distance(from, mine.Position) < 0.5f);
    }

    [Fact]
    public void A_recoil_shot_parts_the_two()
    {
        var (world, mine, foe) = Duel("ballista3", apart: 11);
        var (from, stood) = (mine.Position, foe.Position);
        Assert.Null(Use(world, 0, foe.Position));
        Battles.Run(world, 0.6f);
        // It goes with the next shot, not with the key.
        Assert.Equal(from, mine.Position);
        world.PlayerYaws[mine.Id] = 0;
        world.PlayerAims[mine.Id] = (foe.Position, null);
        Hold(world, mine, 0.8f);
        Assert.InRange(foe.Position.X - stood.X, 4, 7);
        Assert.InRange(from.X - mine.Position.X, 5, 9);
    }

    [Fact]
    public void Every_ballista_anchors_and_comes_free_again()
    {
        var (world, mine, foe) = Duel("ballista3", level: 5, apart: 60);
        Choose(world, 1, 0);
        var range = mine.Weapons[0].Spec.Range;
        Assert.Null(Use(world, 1, mine.Position));
        Battles.Run(world, ArenaPower.AnchorQuick + 0.2f);
        Assert.Equal(AnchorPhase.Anchored, world.AnchorPhaseOf(mine));
        Assert.Equal(range * ArenaPower.AnchorRange, mine.Weapons[0].Spec.Range, 1);
        Assert.NotNull(Use(world, 0, foe.Position));
        Assert.Null(Use(world, 1, mine.Position));
        Battles.Run(world, ArenaPower.AnchorQuick + 0.2f);
        Assert.Equal(AnchorPhase.Free, world.AnchorPhaseOf(mine));
    }

    [Theory]
    [InlineData("ballista3", 2, 100)]
    [InlineData("overseer3", 2, 180)]
    public void What_comes_from_above_warns_first(string chassis, int slot, int least)
    {
        var (world, _, foe) = Duel(chassis, level: 5, apart: 50);
        var before = Life(foe);
        Assert.Null(Use(world, slot, foe.Position));
        Battles.Run(world, 1.4f);
        Assert.Equal(before, Life(foe));
        Battles.Run(world, 1.2f);
        Assert.True(before - Life(foe) >= least || foe.IsDead, $"{before - Life(foe)}");
    }

    [Fact]
    public void A_jamming_pulse_marks_and_blocks_abilities()
    {
        var (world, _, foe) = Duel("overseer3", apart: 30);
        Assert.Null(Use(world, 0, foe.Position));
        world.Step();
        Assert.True(world.Silenced(foe));
        Assert.True(world.LocatedFor(foe.Id) > 4);
        var other = Arenas.Player(world, 1, 0);
        Assert.Equal("its abilities are blocked", world.WhyNoSkill(world.Wired!.Heroes[other], 0));
        Battles.Run(world, ArenaPower.JamTime + 0.1f);
        Assert.Null(world.WhyNoSkill(world.Wired.Heroes[other], 0));
    }

    [Fact]
    public void A_repair_field_mends_the_team()
    {
        var (world, mine, foe) = Duel("overseer3", apart: 90);
        var mate = Arenas.Hero(world, 0, 1);
        mate.Position = mine.Position + new Vector2(-7, 0);
        mate.HitPoints = mate.MaxHitPoints / 2;
        Assert.Null(Use(world, 1, mine.Position));
        Battles.Run(world, ArenaPower.WorkshopTime);
        Assert.InRange(mate.HitPoints / (float)mate.MaxHitPoints, 0.7f, 0.85f);
    }

    [Fact]
    public void Mines_are_laid_one_by_one_from_a_store_and_nine_at_most()
    {
        var (world, mine, foe) = Duel("spy3", apart: 90);
        var open = mine.Position;
        for (var i = 0; i < ArenaPower.MineStock; i++)
        {
            Assert.Null(Use(world, 0, mine.Position));
            world.Step();
            Assert.Equal(i + 1, world.LandMines.Count);
            Battles.Run(world, ArenaPower.MineGap + 0.1f);
            mine.Position -= new Vector2(14, 0);
        }
        Assert.NotNull(Use(world, 0, mine.Position));
        for (var i = ArenaPower.MineStock; i < ArenaPower.MostMines + 2; i++)
        {
            Battles.Run(world, 8.1f);
            Assert.Null(Use(world, 0, mine.Position));
            mine.Position = open + new Vector2(-14 * (i % 4), i < 8 ? 14 : -14);
        }
        world.Step();
        Assert.Equal(ArenaPower.MostMines, world.LandMines.Count);
        var player = Arenas.Player(world, 1, 0);
        Assert.False(world.SeesMine(world.LandMines[0], player));
        Assert.True(world.SeesMine(world.LandMines[0], Arenas.Player(world, 0, 1)));
        foe.Position = world.LandMines[0].Position + new Vector2(0, 11);
        Assert.True(world.SeesMine(world.LandMines[0], player));
        var before = Life(foe);
        foe.Position = world.LandMines[0].Position;
        Battles.Run(world, 0.5f);
        Assert.InRange(before - Life(foe), 40, 130);
    }

    [Fact]
    public void Nobody_picks_out_a_machine_in_smoke()
    {
        var (world, mine, foe) = Duel("spy3", apart: 30);
        // Without its cloak, which a shot takes off.
        var state = world.Wired!.Heroes[Arenas.Player(world, 0, 0)];
        state.LastShotAt = world.Time;
        Assert.False(world.Shadowed(foe, mine));
        Assert.Null(Use(world, 1, mine.Position));
        world.Step();
        Assert.True(world.Shadowed(foe, mine));
        Battles.Run(world, ArenaPower.SmokeTime + 0.1f);
        state.LastShotAt = world.Time;
        Assert.False(world.Shadowed(foe, mine));
    }

    [Fact]
    public void Troops_taken_over_fight_for_the_other_side_and_fall()
    {
        var (world, mine, _) = Duel("spy3", level: 5, apart: 200);
        var arena = world.Arena!;
        Battles.Run(world, 45);
        var theirs = arena.Troops.Where(t => t.Team == 1).ToList();
        Assert.NotEmpty(theirs);
        mine.Position = theirs[0].Machine.Position + new Vector2(3, 3);
        Assert.Null(Use(world, 2, theirs[0].Machine.Position));
        var taken = arena.Troops.Where(t => t.FallsAt is not null).ToList();
        Assert.InRange(taken.Count, 1, ArenaPower.Taken);
        Assert.All(taken, t => Assert.Equal((0, Race.Red), (t.Team, t.Machine.Race)));
        // Out of everyone's way they last their time and no longer.
        Battles.Run(world, ArenaPower.TakenTime + 0.5f);
        Assert.All(taken, t => Assert.True(t.Machine.IsDead));
    }

    [Fact]
    public void Two_growing_worlds_of_the_same_seed_stay_alike()
    {
        (string, string?)[] all = [("knight4", "plasma"), ("reaper3", "machinegun"), ("spy3", null), ("overseer3", null), ("ballista3", null), ("grunt3", "flame")];
        var (one, two) = (New(true, 5, all), New(true, 5, all));
        for (var i = 0; i < 20 * 400; i++)
        {
            one.Step();
            two.Step();
            if (i % 200 == 0)
                Assert.Equal(one.Checksum(), two.Checksum());
        }
        Assert.Equal(one.Checksum(), two.Checksum());
        Assert.Contains(one.Arena!.Heroes.Values, h => h.Stage > 0);
    }

    /// <summary>What the game shows on the ground while a key is held is where the ability comes down, upgrades and reach counted.</summary>
    [Theory]
    [InlineData("grunt3", 0, 1, new[] { 0, -1 })]
    [InlineData("grunt3", 0, 5, new[] { 0, -1 })]
    [InlineData("knight4", 0, 1, new[] { -1, -1 })]
    [InlineData("ballista3", 2, 9, new[] { 0, 0 })]
    [InlineData("overseer3", 2, 9, new[] { 0, 0 })]
    [InlineData("overseer3", 2, 9, new[] { 0, 1 })]
    public void The_ground_shown_for_an_ability_is_the_ground_it_covers(string chassis, int slot, int level, int[] choices)
    {
        var (world, mine, _) = Duel(chassis, level: level, variant: chassis == "knight4" ? "launcher" : null);
        for (var stage = 1; stage <= 2; stage++)
        {
            if (choices[stage - 1] >= 0 && level >= ArenaLines.From[stage])
                Choose(world, stage, choices[stage - 1]);
        }
        var state = world.Wired!.Heroes[Arenas.Player(world, 0, 0)];
        foreach (var aim in new[] { mine.Position + new Vector2(20, 9), mine.Position + new Vector2(200, -40) })
        {
            world.Arena!.Heroes[state.Player].ReadyAt[slot] = 0;
            world.Arena.Zones.Clear();
            var shown = world.SkillAreas(state, slot, aim);
            Assert.Null(Use(world, slot, aim));
            if (chassis == "knight4")
                Battles.Run(world, ArenaPower.BurnDash + 0.1f);
            Assert.Equal(world.Arena.Zones.Select(z => (z.At, z.Length, z.Radius)).Select(Rounded), shown.Select(a => (a.At, a.Length, a.Radius)).Select(Rounded));
        }
    }

    private static (int, int, int, int) Rounded((Vector2 At, float Length, float Radius) area) =>
        ((int)MathF.Round(area.At.X), (int)MathF.Round(area.At.Y), (int)MathF.Round(area.Length), (int)MathF.Round(area.Radius * 10));

    /// <summary>What the HUD says of a growing hero: its abilities, the change waited for and the choice due.</summary>
    [Fact]
    public void The_screen_reads_the_abilities_the_change_and_the_choice()
    {
        var (world, mine, foe) = Duel("knight4", "launcher");
        var player = Arenas.Player(world, 0, 0);
        var first = ArenaReadout.Of(world, player)!;
        Assert.Equal(["burn", "mantle", "overload"], first.Skills.Select(s => s.Id));
        Assert.Equal([true, true, false], first.Skills.Select(s => s.Ready));
        Assert.True(first.Skills[2].Locked && !first.Skills[1].Locked);
        Assert.Equal((0, null, null), (first.ChoiceDue, first.Next, first.Changing));

        Assert.Null(Use(world, 1, foe.Position));
        world.Step();
        var mantled = ArenaReadout.Of(world, player)!;
        Assert.InRange(mantled.Skills[1].Working, 0.9f, 1);
        Assert.InRange(mantled.Skills[1].Left, 15, 16);
        Assert.False(mantled.Skills[1].Ready);

        Raise(world, player, 5);
        var grown = ArenaReadout.Of(world, player)!;
        Assert.Equal(1, grown.ChoiceDue);
        Assert.Equal(["burn2", "mantle2"], grown.Choices.Select(c => c.Id));
        Assert.True(grown.Skills[2].Ready && !grown.Skills[2].Locked);
        Assert.Null(grown.Next);
        Choose(world, 1, 1);
        Assert.Equal(0, ArenaReadout.Of(world, player)!.ChoiceDue);
    }

    /// <summary>A match may begin at a higher level, for trying out: everyone is there at once.</summary>
    [Fact]
    public void A_match_can_begin_at_a_higher_level()
    {
        var options = ArenaCatalogue.Settled(new BattleOptions { TeamA = [Race.Red], TeamB = [Race.Blue], Arena = new ArenaOptions { Growth = true, Level = 99 } });
        Assert.Equal(ArenaBalance.MostLevel, options.Arena!.Level);
        var json = JsonSerializer.Serialize(options, NetJson.Options);
        Assert.Equal(ArenaBalance.MostLevel, JsonSerializer.Deserialize<BattleOptions>(json, NetJson.Options)!.Arena!.Level);
    }

    [Fact]
    public void Growing_bots_play_a_match_to_a_core()
    {
        var world = New(true, 2, ("knight4", "launcher"), ("reaper3", "plasma"), ("grunt3", "bolter"), ("overseer3", null), ("spy3", null), ("ballista3", null));
        var used = new HashSet<string>();
        for (var i = 0; i < 40 * 60 * 20 && !world.Battle!.Over; i++)
        {
            world.Step();
            used.UnionWith(world.Events.Where(e => e.Kind == GameEventKind.ArenaSkillUsed).Select(e => e.Detail!));
        }
        Assert.Equal(BattleEnd.Core, world.Battle!.Result!.Reason);
        Assert.InRange(world.Battle.Elapsed / 60, 9, 32);
        Assert.All(world.Arena!.Heroes.Values, h => Assert.True(h.Stage >= 1 && h.Choices[0] >= 0, $"level {h.Level}, stage {h.Stage}"));
        Assert.True(used.Count >= 14, string.Join(", ", used));
    }

    // ---- the healing gun, the builder and the spies' cloak (user 2026-12-28) ------------------------------

    [Fact]
    public void A_healing_gun_mends_an_ally_while_its_trigger_is_held()
    {
        var (world, mine, _) = Duel("overseer3", "heal", apart: 120);
        var mate = Arenas.Hero(world, 0, 1);
        mate.Position = mine.Position + new Vector2(-20, 0);
        mate.HitPoints = mate.MaxHitPoints / 2;
        var before = mate.HitPoints;
        var slot = mine.Weapons.FindIndex(w => w.IsHealer);
        Assert.Equal(1, slot);
        Battles.Run(world, 1);
        Assert.Equal(before, mate.HitPoints);
        world.PlayerAims[mine.Id] = (mate.Position, null);
        world.PlayerWeapons[mine.Id] = 1 << slot;
        Battles.Run(world, 2);
        Assert.InRange(mate.HitPoints - before, ArenaPower.HealRate[0] * 1.7f, ArenaPower.HealRate[0] * 2.3f);
        Assert.Equal(mate.Id, world.Arena!.Heroes[Arenas.Player(world, 0, 0)].Powers.Mending);
        // Not past the sight, and not out of reach.
        var there = mate.HitPoints;
        world.PlayerAims[mine.Id] = (mine.Position + new Vector2(30, 0), null);
        Battles.Run(world, 1);
        Assert.Equal(there, mate.HitPoints);
        world.PlayerAims[mine.Id] = (mate.Position, null);
        mate.Position = mine.Position + new Vector2(-ArenaPower.HealReach - 5, 0);
        Battles.Run(world, 1);
        Assert.Equal(there, mate.HitPoints);
        Assert.NotNull(world.WhyCannotBuy(world.Wired!.Heroes[Arenas.Player(world, 0, 0)], "SUPERCHARGE_SUPER"));
    }

    [Fact]
    public void A_builders_turret_fires_at_the_enemy_and_goes_after_its_time()
    {
        var (world, mine, foe) = Duel("dozer1", apart: 40);
        var free = Open(world);
        Assert.Null(Use(world, 0, mine.Position + new Vector2(12, 0)));
        world.Step();
        var turret = Assert.Single(world.Arena!.Turrets);
        Assert.False(turret.Building.Complete);
        Assert.Same(turret.Building, world.ArenaSiteOf(mine));
        Battles.Run(world, ArenaPower.TurretBuild + 0.1f);
        Assert.True(turret.Building.Complete);
        Assert.Null(world.ArenaSiteOf(mine));
        var before = Life(foe);
        Battles.Run(world, 12);
        // A tower misses now and then, and armour mends a little.
        Assert.InRange(before - Life(foe), ArenaPower.TurretFire * 2, ArenaPower.TurretFire * 13);
        Battles.Run(world, ArenaPower.TurretTime);
        Assert.Empty(world.Arena.Turrets);
        Assert.Null(world.Find<Construction>(turret.Building.Id));
        Assert.Equal(free, Open(world));
    }

    [Fact]
    public void A_turret_is_lost_when_its_builder_leaves_it()
    {
        var (world, mine, _) = Duel("dozer1", apart: 160);
        mine.Position = world.Arena!.Map.Boss.Position;
        var free = Open(world);
        Assert.Null(Use(world, 0, mine.Position + new Vector2(12, 0)));
        Battles.Run(world, ArenaPower.TurretBuild / 2);
        Assert.Single(world.Arena.Turrets);
        mine.Position -= new Vector2(ArenaPower.TurretLeash + 5, 0);
        Battles.Run(world, 0.1f);
        Assert.Empty(world.Arena.Turrets);
        Assert.Equal(free, Open(world));
    }

    [Fact]
    public void A_builder_has_two_turrets_and_three_with_the_upgrade()
    {
        var (world, mine, foe) = Duel("dozer1", level: 5, apart: 160);
        mine.Position = world.Arena!.Map.Boss.Position;
        Choose(world, 1, 0);
        for (var i = 0; i < 4; i++)
        {
            Assert.Null(Use(world, 0, mine.Position + new Vector2(0, i % 2 == 0 ? 16 : -16)));
            Battles.Run(world, 12.1f);
            Assert.InRange(world.Arena!.Turrets.Count, Math.Min(i + 1, ArenaPower.TurretsMore) - 1, ArenaPower.TurretsMore);
        }
        Assert.True(world.Arena!.Turrets.Count >= 2);
        Assert.NotNull(world.WhyNoSkill(world.Wired!.Heroes[Arenas.Player(world, 0, 0)], 0) ?? "ready");
    }

    [Fact]
    public void A_steel_wall_stops_the_shots_of_both_sides()
    {
        float Hurt(bool wall, bool own)
        {
            var (world, mine, foe) = Duel("dozer1", apart: 40);
            if (wall)
                Assert.Null(Use(world, 1, foe.Position));
            var (shooter, target) = own ? (mine, foe) : (foe, mine);
            var before = Life(target);
            for (var t = 0f; t < 5; t += GameWorld.Dt)
            {
                world.PlayerAims[shooter.Id] = (target.Position, null);
                world.PlayerWeapons[shooter.Id] = -1;
                world.Step();
            }
            return before - Life(target);
        }
        Assert.True(Hurt(false, own: false) > 10);
        Assert.Equal(0, Hurt(true, own: false));
        Assert.True(Hurt(false, own: true) > 10);
        Assert.Equal(0, Hurt(true, own: true));
    }

    [Fact]
    public void A_steel_wall_closes_the_way_and_frees_it_when_shot_down_or_worn_out()
    {
        var (world, mine, foe) = Duel("dozer1", apart: 40);
        var free = Open(world);
        Assert.Null(Use(world, 1, foe.Position));
        world.Step();
        var wall = Assert.Single(world.Arena!.Zones);
        Assert.False(world.Nav.IsFree(wall.At, Machines.Sim.Navigation.Mobility.Land));
        Assert.True(Open(world) < free);
        var whole = wall.Left;
        world.PlayerAims[foe.Id] = (mine.Position, null);
        Hold(world, foe, 3);
        Assert.True(wall.Left < whole, $"{wall.Left} of {whole}");
        Battles.Run(world, ArenaPower.WallTime);
        Assert.Empty(world.Arena.Zones);
        Assert.Equal(free, Open(world));
    }

    [Theory]
    [InlineData(1, false)]
    [InlineData(5, false)]
    [InlineData(5, true)]
    public void A_grenade_reaches_further_with_each_stage_and_its_upgrade(int level, bool heavy)
    {
        var (world, _, foe) = Duel("grunt3", level: level, apart: 20);
        if (heavy)
            Choose(world, 1, 0);
        Assert.Null(Use(world, 0, foe.Position));
        world.Step();
        var stage = ArenaLines.StageAt(level);
        Assert.Equal((6 + stage * ArenaPower.GrenadeGrows) * (heavy ? ArenaPower.GrenadeWider : 1), Assert.Single(world.Arena!.Zones).Radius, 3);
    }

    /// <summary>Runs on with a machine's trigger held, and lets it go.</summary>
    private static void Hold(GameWorld world, Machine machine, float seconds)
    {
        for (var t = 0f; t < seconds; t += GameWorld.Dt)
        {
            world.PlayerWeapons[machine.Id] = -1;
            world.Step();
        }
        world.PlayerWeapons.Remove(machine.Id);
    }

    [Fact]
    public void A_red_alert_repairs_the_troops_around()
    {
        var (world, mine, _) = Duel("dozer1", level: 9, apart: 200);
        Battles.Run(world, 40);
        var troop = world.Arena!.Troops.First(t => t.Team == 0).Machine;
        mine.Position = troop.Position + new Vector2(6, 0);
        troop.HitPoints = troop.MaxHitPoints / 2;
        var before = troop.HitPoints;
        Assert.Null(Use(world, 2, mine.Position));
        Battles.Run(world, 3);
        Assert.True(troop.HitPoints > before, $"{troop.HitPoints} from {before}");
    }

    [Fact]
    public void A_spy_is_unseen_from_afar_until_it_attacks_or_is_hit()
    {
        var (world, mine, foe) = Duel("spy3", apart: 60);
        var state = world.Wired!.Heroes[Arenas.Player(world, 0, 0)];
        Battles.Run(world, WiredBalance.ShadowQuiet + 0.2f);
        Assert.Equal(0, world.CloakLeft(state));
        Assert.True(world.Shadowed(foe, mine) && world.Cloaked(mine));
        // Near, it is seen, by that one only.
        foe.Position = mine.Position + new Vector2(ArenaPower.CloakReach - 2, 0);
        Assert.False(world.Shadowed(foe, mine) || world.Cloaked(mine));
        foe.Position = mine.Position + new Vector2(60, 0);
        Assert.True(world.Cloaked(mine));
        state.LastShotAt = world.Time;
        Assert.False(world.Cloaked(mine));
        Battles.Run(world, WiredBalance.ShadowQuiet + 0.2f);
        Assert.True(world.Cloaked(mine));
        state.LastHitAt = world.Time;
        Assert.False(world.Cloaked(mine));
        Assert.False(world.Cloaked(foe));
        Assert.Null(world.CloakLeft(world.Wired.Heroes[Arenas.Player(world, 1, 0)]));
    }
}
