using System.Numerics;
using Machines.Game;
using Machines.Import.Model;
using Machines.Sim;
using Machines.Sim.Combat;
using Machines.Sim.Survival;
using Machines.Sim.World;

namespace Machines.Tests.Sim;

/// <summary>
/// What drives a hero in one direction (<see cref="MatchOptions.Builds"/>): the modules with two values, what they make of hits
/// and abilities in a run, a battle and an arena, their limits, and the arena's six places and cores.
/// </summary>
public class HeroGearTests
{
    private const string Bolter = "HEAVY_BOLTER1";

    private static HeroBuild Build(params (string Module, int Mk)[] modules)
    {
        var loadout = HeroLoadout.Bare(new WiredItem(1, WiredKind.Chassis, "commander6"));
        for (var i = 0; i < modules.Length; i++)
            loadout = loadout.With(WiredSlot.Module(i), new WiredItem(10 + i, WiredKind.Module, modules[i].Module, modules[i].Mk));
        return HeroBuild.Resolve(Arenas.Data, loadout);
    }

    private static GameWorld New(bool builds, bool bots, int seed, params (string Chassis, string? Variant)[] heroes)
    {
        var options = new BattleOptions { TeamSize = 3, TeamA = [Race.Red], TeamB = [Race.Blue], Arena = new ArenaOptions { Growth = true, TurretSize = ArenaCatalogue.TurretSize } };
        var seats = BattleSeats.Of(options);
        var given = seats.Select((s, i) => new BattleHero(s.Race, $"H{i}", heroes[i % heroes.Length].Chassis, [], Bot: bots, Player: s.Player) { Variant = heroes[i % heroes.Length].Variant }).ToList();
        var ground = ArenaCatalogue.Ground("arena")!;
        var table = new PlayerTable(seats.Select((s, i) => new PlayerSeat(s.Player, s.Race, bots ? PlayerKind.Bot : PlayerKind.Human, $"H{i}")));
        return MatchSetup.Create(Arenas.Data, ground.Scenario, ground.Planet, table, seed,
            new MatchOptions { Battle = options with { Heroes = given }, FogOfWar = false, Builds = builds });
    }

    private sealed record Field(GameWorld World, Machine Mine, Machine Foe)
    {
        public PlayerId Player => Arenas.Player(World, 0, 0);

        public ArenaHero Hero => World.Arena!.Heroes[Player];

        public WiredState State => World.Wired!.Heroes[Player];

        public string? Use(int slot, Vector2 aim) => Arenas.Do(World, Player, new ArenaSkillCommand(Race.Red, slot, aim));

        public int Hit(Machine target, Machine shooter, int damage, string? weapon = Bolter)
        {
            var before = Life(target);
            World.Damage(target, damage, shooter.Race, shooter, weapon, player: shooter.Owner);
            return before - Life(target);
        }
    }

    private static int Life(Machine machine) => machine.HitPoints + machine.Armour;

    /// <summary>Two heroes face to face on open ground, the first of a level and with what it bought at its own pod.</summary>
    private static Field Duel(string chassis, string? variant = null, int level = 5, float apart = 14, bool builds = true, params string[] bought)
    {
        var world = New(builds, false, 5, (chassis, variant), ("grunt3", null), ("grunt3", null));
        foreach (var player in world.Battle!.Members.SelectMany(m => m))
            world.HeroOf(player)!.DrivenByPlayer = true;
        Battles.Run(world, BattleBalance.Opening + GameWorld.Dt);
        var field = new Field(world, Arenas.Hero(world, 0, 0), Arenas.Hero(world, 1, 0));
        var open = world.Arena!.Map.Boss.Position;
        field.Mine.Position = open - new Vector2(apart / 2, 0);
        if (level > 1)
        {
            typeof(ArenaHero).GetProperty(nameof(ArenaHero.Xp))!.GetSetMethod(true)!.Invoke(field.Hero, [(float)Enumerable.Range(1, level - 1).Sum(l => ArenaBalance.XpFor(l))]);
            Battles.Run(world, (ArenaPower.ChangeTime + 0.3f) * 2);
            Assert.Equal(level, field.Hero.Level);
        }
        if (bought.Length > 0)
        {
            Home(field);
            foreach (var id in bought)
                Assert.Null(Buy(field, id));
        }
        field.Mine.Position = open - new Vector2(apart / 2, 0);
        field.Foe.Position = open + new Vector2(apart / 2, 0);
        (field.Mine.Facing, field.Foe.Facing) = (0, MathF.PI);
        world.Step();
        return field;
    }

    private static void Home(Field field, float bank = 9000)
    {
        field.Mine.Position = field.World.Arena!.Core(0).Building.EntranceOutside ?? field.Mine.Position;
        typeof(WiredState).GetProperty(nameof(WiredState.Bank))!.GetSetMethod(true)!.Invoke(field.State, [bank]);
    }

    private static string? Buy(Field field, string id) => Arenas.Do(field.World, field.Player,
        new WiredBuyCommand(Race.Red, id, ArenaCores.Find(id) is null ? WiredSlot.Module(field.State.Loadout.Modules.ToList().FindIndex(m => m is null)) : null));

    // ---- the values ----------------------------------------------------------------------------------

    [Fact]
    public void Each_module_that_directs_has_two_values_and_two_steps()
    {
        Assert.All(WiredCatalogue.Modules.Where(m => m.Directs), module =>
        {
            var (e, g) = (module.Effect, module.Effect.Gear);
            float[] values = [e.Damage, e.Accuracy, e.Reload, e.HitPoints, e.Armour, e.Repair, e.Speed, g.Crit, g.Pierce, g.Might, g.Haste, g.Area, g.Duration];
            Assert.Equal(2, values.Count(v => v > 0));
            Assert.Equal(2, module.Prices.Count);
            Assert.NotNull(HangarGlyphs.Of(WiredKind.Module, module.Id));
        });
    }

    [Fact]
    public void Values_add_up_with_the_mk_and_stop_at_their_limits()
    {
        Assert.Equal(default, Build(("plates", 3), ("targeting", 2)).Gear);
        var one = Build(("capacitor", 2), ("projector", 1)).Gear;
        Assert.Equal((0.35f, 0.08f, 0.12f), (one.Might, one.Haste, one.Area), new Near());
        var many = Build(("coolant", 2), ("coolant", 2), ("coolant", 2), ("projector", 2), ("projector", 2), ("fuelcell", 2)).Gear;
        Assert.Equal((WiredBalance.MostHaste, WiredBalance.MostArea, WiredBalance.MostDuration), (many.Haste, many.Area, many.Duration), new Near());
        Assert.InRange(Build(("optics", 2), ("optics", 2), ("optics", 2), ("optics", 2)).Gear.Crit, 0.59f, WiredBalance.MostCrit);
    }

    private sealed class Near : IEqualityComparer<(float, float, float)>
    {
        public bool Equals((float, float, float) a, (float, float, float) b) =>
            MathF.Abs(a.Item1 - b.Item1) + MathF.Abs(a.Item2 - b.Item2) + MathF.Abs(a.Item3 - b.Item3) < 0.001f;

        public int GetHashCode((float, float, float) value) => 0;
    }

    [Fact]
    public void Older_matches_offer_none_of_it()
    {
        Assert.DoesNotContain(WiredCatalogue.ForSale(50, builds: false), id => WiredCatalogue.FindModule(id) is { Directs: true });
        Assert.Contains("capacitor", WiredCatalogue.ForSale(50));
        var field = Duel("grunt3", builds: false);
        Home(field);
        Assert.NotNull(Buy(field, "storm"));
        Assert.NotNull(Buy(field, "capacitor"));
        Assert.Null(Buy(field, "gyro"));
        Assert.NotEqual(ArenaCores.ModulePlaces, field.State.Loadout.Modules.Count);
    }

    [Fact]
    public void Damage_and_what_goes_past_armour_count_for_weapons_alone()
    {
        var plain = Duel("ballista3");
        var driven = Duel("ballista3", bought: ["penetrator", "warheads"]);
        Assert.True(driven.Mine.Weapons[0].Spec.Damage > plain.Mine.Weapons[0].Spec.Damage * 1.1f);
        int Lost(Field field, string? weapon)
        {
            var before = field.Foe.HitPoints;
            field.Hit(field.Foe, field.Mine, 40, weapon);
            return before - field.Foe.HitPoints;
        }
        Assert.Equal(1, Lost(plain, Bolter));
        Assert.InRange(Lost(driven, Bolter), 7, 12);
        Assert.Equal(1, Lost(driven, "SKILL"));
    }

    [Fact]
    public void Critical_hits_come_by_chance_and_never_from_an_ability()
    {
        var field = Duel("reaper3", bought: ["optics", "autoloader"]);
        var (shots, abilities) = (0, 0);
        for (var i = 0; i < 200; i++)
        {
            field.Foe.HitPoints = field.Foe.MaxHitPoints;
            shots += field.Hit(field.Foe, field.Mine, 20) > 25 ? 1 : 0;
            field.Foe.HitPoints = field.Foe.MaxHitPoints;
            abilities += field.Hit(field.Foe, field.Mine, 20, null) > 25 ? 1 : 0;
        }
        Assert.InRange(shots, 12, 55);
        Assert.Equal(0, abilities);
    }

    [Fact]
    public void Abilities_are_stronger_wider_and_sooner_ready()
    {
        var plain = Duel("grunt3");
        var driven = Duel("grunt3", bought: ["capacitor", "projector", "coolant"]);
        Assert.InRange(driven.Hero.GrenadeRadius / plain.Hero.GrenadeRadius, 1.11f, 1.13f);
        Assert.InRange(driven.Hero.Skill(0).Wait / plain.Hero.Skill(0).Wait, 0.86f, 0.88f);
        int Burst(Field field)
        {
            var before = Life(field.Foe);
            Assert.Null(field.Use(0, field.Foe.Position));
            Battles.Run(field.World, ArenaPower.GrenadeFuse + 0.2f);
            return before - Life(field.Foe);
        }
        Assert.InRange(Burst(driven) / (float)Burst(plain), 1.18f, 1.24f);
    }

    [Fact]
    public void In_a_run_the_same_modules_drive_the_heros_abilities()
    {
        var plain = new HeroGear();
        Assert.Equal((10f, 5f, 3f, 2f), (plain.Strong(10), plain.Soon(5), plain.Wide(3), plain.Long(2)));
        var world = WiredHeroTests.InHangar();
        var hero = world.HeroOf(Race.Red)!;
        WiredHeroTests.Wear(world, "coolant", WiredSlot.Module(0));
        var state = world.Wired!.Heroes.Values.Single();
        Assert.InRange(state.Build(world.Data).Gear.Haste, 0.089f, 0.091f);
        var item = state.Add(WiredKind.Ability, "discharge", 0);
        state.Loadout = state.Loadout.With(WiredSlot.Ability(0), item);
        world.Issue(new WiredAbilityCommand(Race.Red, 0, hero.Position));
        world.Step();
        var wait = state.AbilityReadyAt[item.Id] - world.Time;
        var whole = WiredCatalogue.FindAbility("discharge")!.Cooldown;
        Assert.InRange(wait, whole * 0.9f, whole * 0.92f);
    }

    // ---- the arena's shop ----------------------------------------------------------------------------

    [Fact]
    public void Every_hero_of_an_arena_has_six_places_and_keeps_them_and_its_core_through_the_stages()
    {
        var field = Duel("reaper3", bought: ["shade", "plates", "frame", "capacitor", "optics"]);
        Assert.Equal(ArenaCores.ModulePlaces, field.State.Loadout.Modules.Count);
        typeof(ArenaHero).GetProperty(nameof(ArenaHero.Xp))!.GetSetMethod(true)!.Invoke(field.Hero, [(float)Enumerable.Range(5, 4).Sum(l => ArenaBalance.XpFor(l))]);
        Battles.Run(field.World, (ArenaPower.ChangeTime + 0.3f) * 2);
        Assert.Equal((9, "shade"), (field.Hero.Level, field.Hero.Core));
        Assert.Equal(ArenaCores.ModulePlaces, field.State.Loadout.Modules.Count);
        Assert.Equal(4, field.State.Loadout.Modules.Count(m => m is not null));
        Assert.True(field.Hero.Gear.Might > 0);
        Assert.DoesNotContain(WiredCatalogue.Modules, m => m.Id is "gyro" or "scanner" or "nightvision" && ArenaCatalogue.Sells(m.Id, field.Hero.Line!, true));
    }

    [Fact]
    public void A_core_comes_with_the_second_stage_is_its_lines_own_and_stands_alone()
    {
        Assert.All(ArenaLines.All, line => Assert.Equal(3, ArenaCores.Of(line).Count()));
        Assert.Equal(ArenaCores.All.Count, ArenaCores.All.Select(c => c.Id).Distinct().Count());
        Assert.All(ArenaCores.All, c => Assert.Null(WiredCatalogue.KindOf(c.Id)));
        Assert.All(ArenaCores.All, c => Assert.NotNull(HangarGlyphs.Of(WiredKind.Module, c.Id)));

        var young = Duel("grunt3", level: 1);
        Home(young);
        Assert.Equal("from the second stage on", Buy(young, "storm"));

        var field = Duel("grunt3");
        Home(field);
        Assert.NotNull(Buy(field, "shade"));
        var bank = field.State.Bank;
        Assert.Null(Buy(field, "storm"));
        Assert.InRange(bank - field.State.Bank, ArenaCores.Price - 3, ArenaCores.Price + 3);
        Assert.NotNull(Buy(field, "storm"));
        Assert.Null(Buy(field, "grenadier"));
        Assert.Equal("grenadier", field.Hero.Core);
        Home(field, 100);
        Assert.Equal("not enough BMUs", Buy(field, "storm"));
    }

    // ---- the cores -----------------------------------------------------------------------------------

    [Fact]
    public void A_storm_core_readies_the_plate_with_the_assault()
    {
        var field = Duel("grunt3", bought: "storm");
        Assert.InRange(field.Hero.Skill(2).Wait, 33, 34.5f);
        Assert.Null(field.Use(1, field.Foe.Position));
        Battles.Run(field.World, ArenaPower.PlateTime + 0.1f);
        Assert.NotNull(field.World.WhyNoSkill(field.State, 1));
        Assert.Null(field.Use(2, field.Foe.Position));
        Battles.Run(field.World, 1.5f);
        Assert.Null(field.World.WhyNoSkill(field.State, 1));
    }

    [Fact]
    public void A_grenadiers_grenade_leaves_splinters_that_hurt_and_slow()
    {
        var field = Duel("grunt3", bought: "grenadier");
        Assert.Null(field.Use(0, field.Foe.Position));
        Battles.Run(field.World, ArenaPower.GrenadeFuse + 0.15f);
        var after = Life(field.Foe);
        Assert.Contains(field.World.Arena!.Zones, z => z.Kind == "splinters");
        Battles.Run(field.World, 2);
        Assert.InRange(after - Life(field.Foe), 25, 65);
        Assert.True(field.World.Arena.Statuses[field.Foe.Id].SlowUntil > field.World.Time);
        Battles.Run(field.World, 2.5f);
        Assert.Empty(field.World.Arena.Zones);
    }

    [Fact]
    public void A_sharpshooters_fifth_hit_is_critical()
    {
        var field = Duel("grunt3", bought: "sharpshooter");
        var hits = Enumerable.Range(0, 10).Select(_ => field.Hit(field.Foe, field.Mine, 12)).ToList();
        Assert.All(hits.Where((_, i) => i % 5 != 4), h => Assert.InRange(h, hits[0] - 1, hits[0] + 1));
        Assert.All(hits.Where((_, i) => i % 5 == 4), h => Assert.InRange(h / (float)hits[0], 1.6f, 1.9f));
    }

    [Fact]
    public void An_executioner_hits_the_weakened_harder()
    {
        var field = Duel("reaper3", bought: "executioner");
        var whole = field.Hit(field.Foe, field.Mine, 20);
        field.Foe.HitPoints = field.Foe.MaxHitPoints / 3;
        Assert.InRange(field.Hit(field.Foe, field.Mine, 20) / (float)whole, 1.25f, 1.35f);
    }

    [Fact]
    public void A_blade_core_gives_back_a_third()
    {
        var field = Duel("reaper3", apart: 8, bought: "bladecore");
        field.Mine.HitPoints = 60;
        var before = Life(field.Foe);
        Assert.Null(field.Use(1, field.Foe.Position));
        field.World.Step();
        var dealt = before - Life(field.Foe);
        Assert.True(dealt > 20, $"{dealt}");
        Assert.InRange(field.Mine.HitPoints - 60, dealt * ArenaCores.BladeHeal - 3, dealt * ArenaCores.BladeHeal + 3);
    }

    [Fact]
    public void A_shade_takes_half_after_its_leap()
    {
        var field = Duel("reaper3", apart: 24, bought: "shade");
        var before = field.Hit(field.Mine, field.Foe, 20);
        Assert.Null(field.Use(2, field.Foe.Position - new Vector2(4, 0)));
        for (var i = 0; i < 60 && field.Hero.Powers.ShadeUntil <= field.World.Time; i++)
            field.World.Step();
        Assert.InRange(field.Hit(field.Mine, field.Foe, 20) / (float)before, 0.45f, 0.55f);
        Battles.Run(field.World, ArenaCores.ShadeTime + 0.1f);
        Assert.Equal(before, field.Hit(field.Mine, field.Foe, 20));
    }

    [Fact]
    public void A_bulwark_throws_a_third_back_but_never_what_an_ability_dealt()
    {
        var field = Duel("knight4", bought: "bulwark");
        Assert.Null(field.Use(1, field.Mine.Position));
        field.World.Step();
        var before = Life(field.Foe);
        field.Hit(field.Mine, field.Foe, 30);
        Assert.InRange(before - Life(field.Foe), 8, 13);
        before = Life(field.Foe);
        field.Hit(field.Mine, field.Foe, 30, "SKILL");
        Assert.Equal(before, Life(field.Foe));
    }

    [Fact]
    public void A_burner_burns_wider_and_longer()
    {
        var (plain, driven) = (Duel("knight4"), Duel("knight4", bought: "burner"));
        ArenaZone Trail(Field field)
        {
            Assert.Null(field.Use(0, field.Foe.Position));
            field.World.Step();
            return Assert.Single(field.World.Arena!.Zones);
        }
        var (one, two) = (Trail(plain), Trail(driven));
        Assert.InRange(two.Radius / one.Radius, 1.39f, 1.41f);
        Assert.InRange((two.Until - two.From) / (one.Until - one.From), 1.39f, 1.41f);
    }

    [Fact]
    public void A_reactor_gathers_in_the_mantle_for_the_great_ability()
    {
        var field = Duel("knight4", "launcher", bought: "reactorcore");
        Assert.Null(field.Use(1, field.Mine.Position));
        field.World.Step();
        field.Hit(field.Mine, field.Foe, 40);
        Assert.InRange(field.Hero.Powers.Charge, 0.2f, 0.6f);
        Assert.Null(field.Use(2, field.Foe.Position));
        Assert.Equal(0, field.Hero.Powers.Charge);
        Assert.InRange(field.Hero.Powers.OverUntil - field.World.Time, ArenaPower.OverloadTime * 1.08f, ArenaPower.OverloadTime * 1.3f);
    }

    [Fact]
    public void A_fortress_shields_who_stands_behind_it_while_anchored()
    {
        var field = Duel("ballista3", bought: "fortress");
        var ally = Arenas.Hero(field.World, 0, 1);
        ally.Position = field.Mine.Position - new Vector2(10, 0);
        field.World.Step();
        var plain = field.Hit(ally, field.Foe, 30);
        Assert.Null(field.Use(1, field.Mine.Position));
        for (var i = 0; i < 80 && field.World.AnchorPhaseOf(field.Mine) != AnchorPhase.Anchored; i++)
            field.World.Step();
        Assert.InRange(field.Hit(ally, field.Foe, 30) / (float)plain, 0.55f, 0.65f);
        ally.Position = field.Mine.Position + new Vector2(8, 0);
        Assert.Equal(plain, field.Hit(ally, field.Foe, 30));
    }

    [Fact]
    public void Artillery_reaches_further_and_lays_a_wider_carpet()
    {
        var (plain, driven) = (Duel("ballista3"), Duel("ballista3", bought: "artillery"));
        Assert.InRange(driven.Mine.Weapons[0].Spec.Range / plain.Mine.Weapons[0].Spec.Range, 1.19f, 1.21f);
        Assert.InRange(driven.Hero.Skill(2).Width / plain.Hero.Skill(2).Width, 1.32f, 1.34f);
    }

    [Fact]
    public void A_barrage_grows_while_it_stands_and_is_lost_by_driving()
    {
        var field = Duel("ballista3", bought: "barrage");
        Battles.Run(field.World, ArenaCores.BarrageTime + 0.5f);
        Assert.Equal(ArenaCores.BarrageTime, field.Hero.Powers.Stood, 3);
        var gun = field.Mine.Weapons[0];
        gun.Reload = 10;
        Battles.Run(field.World, 1);
        Assert.InRange(10 - gun.Reload, 1.4f, 1.6f);
        field.Mine.Position += new Vector2(1, 0);
        field.World.Step();
        Assert.Equal(0, field.Hero.Powers.Stood);
    }

    [Fact]
    public void A_tacticians_cores_shield_jam_and_hasten()
    {
        var engineer = Duel("overseer3", bought: "engineer");
        var ally = Arenas.Hero(engineer.World, 0, 1);
        ally.Position = engineer.Mine.Position - new Vector2(6, 0);
        engineer.World.Step();
        Assert.Null(engineer.Use(1, engineer.Mine.Position));
        Assert.True(engineer.World.Arena!.Heroes[Arenas.Player(engineer.World, 0, 1)].Powers.MantleLeft > 20);

        var disruptor = Duel("overseer3", bought: "disruptor");
        var second = Arenas.Hero(disruptor.World, 1, 1);
        second.Position = disruptor.Foe.Position + new Vector2(3, 8);
        disruptor.World.Step();
        Assert.Null(disruptor.Use(0, disruptor.Foe.Position));
        disruptor.World.Step();
        Assert.True(disruptor.World.Silenced(disruptor.Foe) && disruptor.World.Silenced(second));

        Assert.InRange(Duel("overseer3", bought: "orbital").Hero.Skill(2).Wait, 45, 46);
    }

    [Fact]
    public void A_spys_cores_infect_lay_more_and_strengthen_the_taken()
    {
        var layer = Duel("spy3", bought: "minelayer");
        Assert.Equal((5, 14), (layer.Hero.MineStore, layer.Hero.MostMines));

        var plague = Duel("spy3", "pulse", bought: "plague");
        Assert.Equal("pulse", plague.Hero.Variant!.Id);
        Assert.Null(plague.Use(0, plague.Foe.Position));
        for (var i = 0; i < 100 && !plague.World.IsInfected(plague.Foe); i++)
        {
            if (plague.World.LandMines.Count > 0)
                plague.Foe.Position = plague.World.LandMines[0].Position;
            plague.World.Step();
        }
        Assert.True(plague.World.IsInfected(plague.Foe));

        Assert.True(Duel("spy3", bought: "puppeteer").Hero.Is("puppeteer"));
    }

    [Fact]
    public void A_builders_cores_build_sooner_mend_at_the_wall_and_rouse_heroes()
    {
        var foreman = Duel("dozer1", bought: "foreman");
        Assert.Null(foreman.Use(0, foreman.Mine.Position + new Vector2(10, 0)));
        Battles.Run(foreman.World, ArenaPower.TurretBuild * ArenaCores.ForemanBuild + 0.15f);
        var turret = Assert.Single(foreman.World.Arena!.Turrets);
        Assert.True(turret.Building.Complete);
        Assert.InRange(turret.Until - foreman.World.Time, 58, 60);

        var mason = Duel("dozer1", bought: "mason");
        mason.Mine.HitPoints = 100;
        var rate = mason.Mine.Stats.RepairRate;
        Assert.Null(mason.Use(1, mason.Foe.Position));
        Battles.Run(mason.World, 2);
        Assert.True(mason.Mine.HitPoints - 100 > rate * 2 + 10, $"{mason.Mine.HitPoints}");

        var siren = Duel("dozer1", bought: "siren");
        var gun = siren.Mine.Weapons[0];
        Assert.Null(siren.Use(2, siren.Mine.Position));
        gun.Reload = 10;
        Battles.Run(siren.World, 1);
        Assert.InRange(10 - gun.Reload, 1.2f, 1.3f);
    }

    // ---- as a whole ----------------------------------------------------------------------------------

    [Fact]
    public void Bots_buy_a_core_and_follow_it_and_two_such_matches_stay_alike()
    {
        var worlds = Enumerable.Range(0, 2).Select(_ => New(true, true, 9, ("grunt3", null), ("ballista3", "plasma"), ("spy3", "pulse"), ("reaper3", null), ("knight4", null), ("overseer3", null))).ToList();
        while (worlds[0].Time < 60 * 10 && !worlds[0].Battle!.Over)
        {
            worlds.ForEach(w => w.Step());
            if (worlds[0].Tick % 400 == 0)
                Assert.Equal(worlds[0].Checksum(), worlds[1].Checksum());
        }
        var heroes = worlds[0].Arena!.Heroes;
        Assert.True(heroes.Values.Count(h => h.Core is not null) >= 4, string.Join(", ", heroes.Values.Select(h => $"{h.Line!.Id} {h.Level} {h.Core}")));
        Assert.Contains(worlds[0].Wired!.Heroes.Values, s => s.Loadout.Modules.Any(m => m is not null && WiredCatalogue.FindModule(m.Catalogue)!.Directs));
    }
}
