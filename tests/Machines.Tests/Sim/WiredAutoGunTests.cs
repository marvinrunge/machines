using System.Numerics;
using System.Reflection;
using Machines.Game;
using Machines.Import.Model;
using Machines.Sim;
using Machines.Sim.Combat;
using Machines.Net;
using Machines.Sim.Survival;
using Machines.Sim.World;
using Xunit;

namespace Machines.Tests.Sim;

/// <summary>
/// The automatic mounts of a Wired hero: up to three slots whose weapons look for their own targets, turn within their arc and
/// fire by themselves, chosen in the hangar like any weapon and weighed and powered like one.
/// </summary>
public class WiredAutoGunTests
{
    private static readonly Lazy<GameData> DataLoader = new(() => GameData.Load(RepoPaths.OriginalDataFolder()));

    private static GameData Data => DataLoader.Value;

    private static readonly WiredSlot Left = WiredSlot.Weapon(Mounting.Left), Right = WiredSlot.Weapon(Mounting.Right), Auto1 = WiredSlot.Weapon(Mounting.Auto1),
        Auto2 = WiredSlot.Weapon(Mounting.Auto2), Auto3 = WiredSlot.Weapon(Mounting.Auto3);

    private static WiredState Red(GameWorld world) => world.Wired!.Heroes[Race.Red];

    private static Machine Hero(GameWorld world) => world.HeroOf(Race.Red)!;

    /// <returns>Why the command was refused, or null.</returns>
    private static string? Do(GameWorld world, Command command)
    {
        world.Issue(command);
        world.Step();
        return world.Rejected.FirstOrDefault()?.Reason;
    }

    private static WiredItem Gun(int id, string weapon) => new(id, WiredKind.Weapon, weapon);

    /// <summary>A run without waves whose hangar stands open to a hero on that chassis, with nothing on it.</summary>
    private static GameWorld InHangar(string chassis, WiredOptions? options = null)
    {
        var world = MatchSetup.Create(Data, "m_desert", "m_desert",
            new Dictionary<Race, Controller> { [Race.Red] = Controller.Player, [Race.Blue] = Controller.Ai }, 7, new MatchOptions { Wired = options ?? new WiredOptions() });
        world.Wired!.Countdown = 100_000;
        world.Races[Race.Red].Bmu = 100000;
        Assert.Null(Do(world, new WiredHangarCommand(Race.Red, true)));
        var state = Red(world);
        foreach (var weapon in state.Loadout.Weapons.OfType<WiredItem>().ToList())
            Assert.Null(Do(world, new WiredUnequipCommand(Race.Red, weapon.Id)));
        Assert.Null(Do(world, new WiredChassisCommand(Race.Red, state.Add(WiredKind.Chassis, chassis, 0).Id)));
        return world;
    }

    private static Vector2 OpenGround(GameWorld world) => Enumerable.Range(0, 400).Select(i => new Vector2(200 + i % 20 * 60, 200 + i / 20 * 60))
        .First(p => world.Constructions.All(c => Vector2.Distance(p, c.Position) > 200) && world.Nav.IsAreaFree((p - new Vector2(70, 70), p + new Vector2(70, 70))));

    /// <summary>That hero out on open ground, facing along x, at the wheel with no trigger held.</summary>
    private static GameWorld OutOn(string chassis, params (WiredSlot Slot, string Weapon)[] parts)
    {
        var world = InHangar(chassis);
        foreach (var (slot, weapon) in parts)
            Assert.Null(Do(world, new WiredEquipCommand(Race.Red, Red(world).Add(WiredKind.Weapon, weapon, 0).Id, slot)));
        Assert.Null(Do(world, new WiredHangarCommand(Race.Red, false)));
        var hero = Hero(world);
        typeof(GameWorld).GetMethod("StartAfresh", BindingFlags.Instance | BindingFlags.NonPublic)!.Invoke(world, [hero]);
        hero.Doorway = null;
        hero.Position = OpenGround(world);
        hero.Facing = 0;
        Drive(world);
        world.Step();
        return world;
    }

    private static void Drive(GameWorld world, int weapons = 0) => world.Issue(new DriveCommand(Race.Red, Hero(world).Id, true, Aim: Hero(world).Position + new Vector2(40, 0), Weapons: weapons, Buttons: true));

    /// <summary>A machine at a bearing (degrees from the hero's facing) and distance, tough enough to stand there; a spy never shoots back.</summary>
    private static Machine Place(GameWorld world, float degrees, float distance, Race race = Race.Blue, bool armed = false)
    {
        var (sin, cos) = MathF.SinCos(degrees * MathF.PI / 180);
        var at = Hero(world).Position + new Vector2(cos, sin) * distance;
        var machine = armed ? world.AddMachine(race, at, "AGGRESSOR", "GRUNT", 1, "R_BOLTER") : world.AddMachine(race, at, "SPY_LOCATOR", null, 3, null);
        machine.Durability = machine.Durability with { HitPoints = 1_000_000 };
        return machine;
    }

    /// <summary>Runs and gathers what the hero fired: the gun's number and whom it fired at.</summary>
    private static List<GameEvent> Fired(GameWorld world, float seconds)
    {
        var fired = new List<GameEvent>();
        for (var i = 0; i < seconds * GameWorld.TicksPerSecond; i++)
        {
            world.Step();
            fired.AddRange(world.Events.Where(e => e.Kind == GameEventKind.Fired && e.Actor == Hero(world).Id));
        }
        return fired;
    }

    [Fact]
    public void The_paladins_four_guns_are_its_drivers_two_to_a_trigger()
    {
        var world = OutOn("knight6", (Left, "PLASMA_CANNON2"), (Right, "PLASMA_CANNON2"), (Auto1, "BOLTER"), (Auto2, "BOLTER"));
        var hero = Hero(world);
        Assert.Empty(hero.AutoGuns);
        Assert.Equal([Mounting.Left, Mounting.Right, Mounting.Auto1, Mounting.Auto2], hero.Weapons.Select(w => w.Mounting));
        Place(world, 0, 20);
        Assert.Empty(Fired(world, 3));

        foreach (var (trigger, guns) in new[] { (Mounting.Left, new[] { 0, 2 }), (Mounting.Right, [1, 3]) })
        {
            var mask = Machines.Game.WeaponTriggers.Mask(hero.Weapons, held => held == trigger);
            Drive(world, mask);
            Assert.Equal(guns, Fired(world, 6).Select(e => e.Gun).Distinct().Order());
            Drive(world);
            Fired(world, 1);
        }
    }

    // ---- the hangar -------------------------------------------------------------------------------

    [Fact]
    public void Only_the_imperator_the_manta_and_the_bumblebee_have_automatic_mounts_and_the_shop_sells_them()
    {
        var automatic = WiredCatalogue.Chassis.Concat(WiredCatalogue.StoryChassis).Where(c => c.Slots.Any(s => s.Automatic)).ToList();

        Assert.Equal([("commander7", "Imperator", 5200), ("manta7", "Manta", 4600), ("boss4", "Bumblebee", 4200)],
            automatic.Select(c => (c.Id, WiredMachines.Find(c.TypeName, c.Level)!.Name, c.Price)));
        Assert.All(automatic, c =>
        {
            Assert.InRange(c.Slots.Count(s => s.Mounting.IsAuto()), 1, 3);
            Assert.Equal(BattleCatalogue.MostTier, BattleCatalogue.Tier(c.Id));
            // Only the HD look has their models: each has another's in the other looks.
            Assert.Contains(HeroDonors.StandIns[HeroDonors.Chassis[c.Id]], HeroDonors.Chassis.Values);
            // Guns at rest look ahead, which every arc has to allow.
            Assert.All(c.Slots.Where(s => s.Mounting.IsAuto()), s => Assert.True(MathF.Abs(s.Facing) <= s.Arc));
        });
    }

    [Theory]
    [InlineData("commander7", 260, 160, 14f)]
    [InlineData("manta7", 340, 190, 6f)]
    [InlineData("boss4", 200, 130, 15f)]
    [InlineData("knight6", 360, 220, 11f)]
    public void Each_is_as_tough_and_as_fast_as_its_row_says(string id, int hitPoints, int armour, float speed)
    {
        var chassis = WiredCatalogue.FindChassis(id)!;
        var stats = Data.Parm.Machine(chassis.TypeName).Level(chassis.Level);

        Assert.Equal((hitPoints, armour, speed), (stats.HitPoints, stats.Armour, stats.Speed));
    }

    [Fact]
    public void A_bot_of_the_top_tier_fills_every_mount_of_them_and_may_fight_so()
    {
        foreach (var chassis in BattleCatalogue.OfTier(BattleCatalogue.MostTier).Where(c => c.Slots.Any(s => s.Mounting.IsAuto())))
        {
            var items = BattleBots.Loadout(chassis, BattleCatalogue.MostTier);

            Assert.Equal(chassis.Slots.Select(s => WiredSlot.Weapon(s.Mounting)), items.Where(i => i.Slot is { Kind: WiredSlotKind.Weapon }).Select(i => i.Slot!));
            Assert.Null(BattleBots.WhyNot(new BattleHero(Race.Red, "Bot", chassis.Id, items, Bot: true), BattleCatalogue.MostTier));
        }
    }

    [Fact]
    public void Another_chassis_has_no_such_slot_and_its_loadout_is_as_long_as_ever()
    {
        var plain = HeroLoadout.Bare(new WiredItem(1, WiredKind.Chassis, "commander6"));
        Assert.Equal(3, plain.Weapons.Count);
        Assert.NotNull(plain.WhyNotFit(Gun(2, "BOLTER"), Auto1));
        Assert.Null(plain.At(Auto1));
        Assert.Null(plain.Weapon(Mounting.Auto3));

        var world = InHangar("commander6");
        var gun = Red(world).Add(WiredKind.Weapon, "BOLTER", 0);
        Assert.NotNull(Do(world, new WiredEquipCommand(Race.Red, gun.Id, Auto1)));
        Assert.Empty(Hero(world).AutoGuns);
    }

    [Fact]
    public void A_slot_takes_no_weapon_above_its_size()
    {
        var bare = HeroLoadout.Bare(new WiredItem(1, WiredKind.Chassis, "commander7"));
        Assert.Equal(6, bare.Weapons.Count);
        Assert.Null(bare.WhyNotFit(Gun(2, "PLASMA_CANNON1"), Auto1));
        Assert.NotNull(bare.WhyNotFit(Gun(2, "PLASMA_CANNON1"), Auto3));
        Assert.NotNull(bare.WhyNotFit(Gun(2, "PLASMA_CANNON2"), Auto1));
        Assert.Null(bare.WhyNotFit(Gun(2, "PLASMA_CANNON2"), Left));
        Assert.Null(bare.WhyNotFit(Gun(2, "BOLTER"), Auto3));
    }

    [Fact]
    public void An_automatic_gun_weighs_and_draws_as_a_driven_one()
    {
        var bare = HeroLoadout.Bare(new WiredItem(1, WiredKind.Chassis, "commander7"));
        var driven = HeroBuild.Resolve(Data, bare.With(Left, Gun(2, "PLASMA_CANNON1")));
        var auto = HeroBuild.Resolve(Data, bare.With(Auto1, Gun(2, "PLASMA_CANNON1")));
        Assert.Equal((driven.Load, driven.PowerDraw), (auto.Load, auto.PowerDraw));
        Assert.True(auto.Load > HeroBuild.Resolve(Data, bare).Load);

        // Past what the chassis carries it slows the hero down, as any weight does.
        var laden = bare.With(Left, Gun(2, "PLASMA_CANNON2")).With(Right, Gun(3, "PLASMA_CANNON2"));
        foreach (var id in new[] { 4, 5 })
            laden = laden.Adding(Left, Gun(id, "PLASMA_CANNON2")).Adding(Right, Gun(id + 10, "PLASMA_CANNON2"));
        var overladen = laden.With(Auto1, Gun(6, "PLASMA_CANNON1")).With(Auto2, Gun(7, "PLASMA_CANNON1"));
        Assert.True(HeroBuild.Resolve(Data, overladen).Load > HeroBuild.Resolve(Data, overladen).LoadCapacity);
        Assert.True(HeroBuild.Resolve(Data, overladen).Stats.Speed < HeroBuild.Resolve(Data, laden).Stats.Speed);
    }

    [Fact]
    public void The_hangar_puts_it_on_apart_from_the_drivers_weapons_and_a_smaller_chassis_takes_it_off()
    {
        var world = InHangar("commander7");
        var state = Red(world);
        WiredItem Wear(string weapon, WiredSlot slot, bool add = false)
        {
            var item = state.Add(WiredKind.Weapon, weapon, 0);
            Assert.Null(Do(world, new WiredEquipCommand(Race.Red, item.Id, slot, add)));
            return item;
        }
        var cannon = Wear("PLASMA_CANNON1", Left);
        var first = Wear("BOLTER", Auto1);
        var second = Wear("BOLTER", Auto1, add: true);
        var third = Wear("BOLTER", Auto3);

        Assert.Equal([Mounting.Left], Hero(world).Weapons.Select(w => w.Mounting));
        Assert.Equal([Mounting.Auto1, Mounting.Auto3], Hero(world).AutoGuns.Select(g => g.Mounting));
        Assert.Equal([0, 1], Hero(world).AutoGuns[0].Weapons.Select(w => w.Copy));
        Assert.Same(Hero(world).AutoGuns[1].Weapons[0], Hero(world).GunAt(3));
        Assert.Equal([first, second], state.Loadout.Battery(Mounting.Auto1));
        Assert.Equal(Auto3, state.Loadout.SlotOf(third.Id));

        Assert.Null(Do(world, new WiredChassisCommand(Race.Red, state.Add(WiredKind.Chassis, "reaper3", 0).Id)));
        Assert.Empty(Hero(world).AutoGuns);
        Assert.Equal(3, state.Loadout.Weapons.Count);
        // What found a free driven slot is worn there, the rest lies in the inventory: nothing is lost.
        Assert.All(new[] { cannon, first, second, third }, item => Assert.True(state.Loadout.Holds(item.Id) || state.Inventory.Contains(item)));
    }

    // ---- the targets ------------------------------------------------------------------------------

    [Fact]
    public void It_fires_by_itself_at_the_nearest_enemy_while_the_drivers_guns_stay_silent()
    {
        var world = OutOn("commander7", (Left, "BOLTER"), (Auto1, "BOLTER"));
        var far = Place(world, -20, 35);
        var near = Place(world, 10, 20);
        var friend = Place(world, 90, 8, Race.Red);

        var fired = Fired(world, 4);

        Assert.NotEmpty(fired);
        Assert.All(fired, shot => Assert.Equal((1, near.Id), (shot.Gun, shot.Other)));
        Assert.Equal(near.Id, Hero(world).AutoGuns[0].Target);
        Assert.False(far.IsDead);
        Assert.True(friend.HitPoints >= 1_000_000);
    }

    /// <summary>As the picture scene has them (Game.AutoGunScene.cs): the cannon beside two launchers, its foe 24 m off at 40 degrees.</summary>
    [Theory]
    [InlineData("commander7")]
    [InlineData("boss4")]
    public void A_cannon_whose_rounds_strike_at_once_fires_and_hits_beside_the_launchers(string chassis)
    {
        var world = OutOn(chassis, (Left, "PLASMA_CANNON1"), (Auto1, "MULTI_LAUNCHER3"), (Auto2, "MULTI_LAUNCHER3"), (Auto3, "AUTO_CANNON"));
        Place(world, -50, 26);
        var foe = Place(world, 40, 24);
        Place(world, 5, 30);

        var fired = Fired(world, 8);

        // Gun 0 is the driver's, 1 and 2 are the launchers.
        Assert.Equal([1, 2, 3], fired.Select(shot => shot.Gun).Distinct().Order());
        Assert.All(fired, shot => Assert.Equal(foe.Id, shot.Other));
        // The count kept for rounds that fly leaves a cannon out: it is no sign of whether it fires.
        Assert.Equal(0, Hero(world).AutoGuns[2].Weapons[0].Shots);
    }

    [Fact]
    public void A_cannon_whose_rounds_strike_at_once_does_damage()
    {
        var world = OutOn("boss4", (Auto3, "AUTO_CANNON"));
        var foe = Place(world, 40, 24);
        var before = foe.HitPoints;

        Assert.NotEmpty(Fired(world, 8));
        Assert.True(foe.HitPoints < before);
    }

    [Fact]
    public void It_holds_its_fire_while_a_friend_stands_in_the_way()
    {
        var world = OutOn("commander7", (Auto1, "BOLTER"));
        Place(world, 0, 20);
        var friend = Place(world, 0, 8, Race.Red);
        Assert.Empty(Fired(world, 3));

        friend.Position = Hero(world).Position + new Vector2(0, 30);
        Assert.NotEmpty(Fired(world, 3));
        Assert.True(friend.HitPoints >= 1_000_000);
    }

    [Fact]
    public void An_armed_machine_comes_before_a_nearer_one_that_is_not()
    {
        var world = OutOn("commander7", (Auto1, "BOLTER"));
        Place(world, 10, 15);
        var armed = Place(world, -20, 30, armed: true);

        Fired(world, 1);

        Assert.Equal(armed.Id, Hero(world).AutoGuns[0].Target);
    }

    [Fact]
    public void It_keeps_its_target_until_another_is_a_good_deal_nearer_and_looks_for_the_next_when_it_is_gone()
    {
        var world = OutOn("commander7", (Auto1, "BOLTER"));
        var first = Place(world, 10, 30);
        Fired(world, 1);
        var gun = Hero(world).AutoGuns[0];
        Assert.Equal(first.Id, gun.Target);

        var alike = Place(world, -20, 26);
        Fired(world, 1.5f);
        Assert.Equal(first.Id, gun.Target);

        var close = Place(world, -5, 12);
        Fired(world, 1);
        Assert.Equal(close.Id, gun.Target);

        close.Position = Hero(world).Position + new Vector2(-400, 0);
        world.Step();
        world.Step();
        Assert.Equal(alike.Id, gun.Target);
    }

    [Fact]
    public void It_never_turns_or_fires_beyond_its_arc()
    {
        // The Commander's first mount reaches from 135 degrees on the left to 65 on the right, the chest's 50 either way.
        var world = OutOn("commander7", (Auto1, "BOLTER"), (Auto2, "BOLTER"), (Auto3, "BOLTER"));
        var aside = Place(world, 110, 20);

        var fired = Fired(world, 4);

        Assert.NotEmpty(fired);
        Assert.All(fired, shot => Assert.Equal(1, shot.Gun));
        Assert.Equal(new int?[] { null, aside.Id, null }, Hero(world).AutoGuns.Select(g => g.Target));
        Assert.All(Hero(world).AutoGuns, gun => Assert.True(gun.TurnsRound || MathF.Abs(gun.Turned) <= gun.Arc + 0.001f));

        aside.Position = Hero(world).Position + new Vector2(-20, 0);
        Assert.Empty(Fired(world, 3).Skip(1));
        // With nothing to fire at they turn back to looking ahead.
        Assert.All(Hero(world).AutoGuns, gun => Assert.Equal(0, gun.Bearing, 0.001f));
    }

    [Fact]
    public void One_that_turns_all_the_way_round_fires_behind()
    {
        var world = OutOn("manta7", (Auto3, "BOLTER"));
        var behind = Place(world, 180, 20);

        var fired = Fired(world, 3);

        Assert.NotEmpty(fired);
        Assert.All(fired, shot => Assert.Equal(behind.Id, shot.Other));
    }

    [Fact]
    public void Nothing_beyond_the_weapons_reach_or_hidden_is_fired_at()
    {
        var world = OutOn("commander7", (Auto1, "BOLTER"));
        Place(world, 0, Data.Parm.Weapons.First(w => w.TypeName == "BOLTER").Range + 5);
        Assert.Empty(Fired(world, 2));
        Assert.Null(Hero(world).AutoGuns[0].Target);
    }

    [Fact]
    public void Held_they_fall_silent_and_the_drivers_guns_go_on()
    {
        var world = OutOn("commander7", (Left, "BOLTER"), (Auto1, "BOLTER"));
        Place(world, 0, 20);
        Drive(world, AutoGun.HoldBit | 1);
        world.Step();
        var held = Fired(world, 3);
        Assert.NotEmpty(held);
        Assert.All(held, shot => Assert.Equal(0, shot.Gun));
        Assert.Null(Hero(world).AutoGuns[0].Target);

        Drive(world);
        world.Step();
        Assert.Contains(Fired(world, 3), shot => shot.Gun == 1);

        Assert.False(AutoGun.Holds(-1));
        Assert.True(AutoGun.Holds(int.MaxValue));
    }

    // ---- lockstep, saves and the wire -------------------------------------------------------------

    [Fact]
    public void Two_worlds_with_the_same_orders_stay_the_same_and_the_checksum_sees_the_guns()
    {
        GameWorld Fight()
        {
            var world = OutOn("boss4", (Left, "PLASMA_RIFLE"), (Auto1, "MULTI_LAUNCHER3"), (Auto2, "HEAVY_BOLTER1"), (Auto3, "AUTO_CANNON"));
            for (var i = 0; i < 6; i++)
                Place(world, -120 + i * 48, 20 + i * 3, armed: i % 2 == 0);
            return world;
        }
        var (a, b) = (Fight(), Fight());
        var shots = 0;
        for (var tick = 0; tick < 400; tick++)
        {
            a.Step();
            b.Step();
            shots += a.Events.Count(e => e.Kind == GameEventKind.Fired && e.Actor == Hero(a).Id && e.Gun >= Hero(a).Weapons.Count);
            Assert.Equal(a.Checksum(), b.Checksum());
        }
        Assert.True(shots > 20, $"{shots}");

        Hero(b).AutoGuns[0].Weapons[0].Reload += 0.5f;
        Assert.NotEqual(a.Checksum(), b.Checksum());
    }

    [Fact]
    public void The_orders_for_an_automatic_slot_and_the_hold_go_over_the_wire_as_they_are()
    {
        Command[] orders = [new WiredEquipCommand(Race.Red, 12, Auto3, Add: true), new DriveCommand(Race.Red, 5, true, Weapons: AutoGun.HoldBit | 3, Buttons: true)];
        var sent = NetJson.Decode(NetJson.Encode(new Bundle(0, [new Turn(0, PlayerId.Of(Race.Red), orders, Asked: 0)])));
        Assert.Equal(orders, Assert.IsType<Bundle>(sent).Turns[0].Commands);
    }

    // ---- the model and the hangar's stage ---------------------------------------------------------

    [Fact]
    public void A_weapon_is_grafted_onto_its_automatic_mount_and_nothing_else_moves()
    {
        RigPart[] chassis = [new(-1, "root"), new(0, "body"), new(1, "l_gun"), new(1, "r_gun"), new(1, "auto1"), new(4, "rockets"), new(1, "auto3")];
        RigPart[] donor = [new(-1, "root"), new(0, "l_gun"), new(1, "recoil")];
        var graft = new RigGraft(chassis, new Dictionary<Mounting, RigGraft.Source?> { [Mounting.Auto1] = new(donor, 1), [Mounting.Auto3] = null });

        Assert.Equal(["root", "body", "l_gun", "r_gun", "auto1", "auto3", "recoil"], graft.Nodes.Select(n => n.Name));
        Assert.Equal(4, graft.Mount(Mounting.Auto1));
        Assert.Equal(4, graft.Nodes[graft.Weapon(Mounting.Auto1, 2)].Parent);
        Assert.Equal(-1, graft.Mount(Mounting.Auto2));
        Assert.Equal("auto3", HeroDonors.AutoPart(Mounting.Auto3));
        Assert.Null(HeroDonors.AutoPart(Mounting.Top));
        // A weapon that leans to one side is never turned over there.
        Assert.False(HeroDonors.For("FLAME_THROWER2", Mounting.Auto2)!.Mirrored);
    }

    [Theory]
    [InlineData(978, 810)]
    [InlineData(1500, 1100)]
    [InlineData(708, 810)]
    [InlineData(822, 672)]
    [InlineData(634, 672)]
    [InlineData(502, 540)]
    [InlineData(394, 540)]
    public void The_stage_has_room_for_the_automatic_slots_too(float width, float height)
    {
        foreach (var modules in new[] { 0, 3, 5, 6 })
            foreach (var top in new[] { false, true })
            {
                Assert.Equal(HangarLayout.For(width, height, top, modules).Boxes, HangarLayout.For(width, height, top, modules, 0).Boxes);
                for (var autos = 1; autos <= 3; autos++)
                {
                    var layout = HangarLayout.For(width, height, top, modules, autos);
                    var boxes = layout.Boxes.ToList();
                    Assert.Equal(2 + (top ? 1 : 0) + autos + 2 + modules + 3, boxes.Count);
                    Assert.All(boxes, box => Assert.True(box.X >= 0 && box.Y >= 0 && box.Right <= width && box.Bottom <= height && box.Width > 0, $"{width}x{height} {autos} {box}"));
                    for (var a = 0; a < boxes.Count; a++)
                        for (var b = a + 1; b < boxes.Count; b++)
                            Assert.False(boxes[a].Meets(boxes[b]), $"{width}x{height}, {modules} modules, top {top}, {autos} autos: {boxes[a]} and {boxes[b]}");
                }
            }
    }
}
