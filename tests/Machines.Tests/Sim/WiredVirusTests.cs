using System.Numerics;
using Machines.Import.Model;
using Machines.Sim.Combat;
using Machines.Sim.Survival;
using Machines.Sim.World;

namespace Machines.Tests.Sim;

/// <summary>The virus in Wired and in battle: the spies' weapon, offered only where the match has the Demon Warlord.</summary>
public class WiredVirusTests
{
    private static WiredWeapon Virus => WiredCatalogue.FindWeapon(VirusRules.Weapon)!;

    [Fact]
    public void It_fits_every_spy_and_nothing_else_one_to_a_slot()
    {
        Assert.Null(WiredCatalogue.WhyNotFit(WiredCatalogue.FindChassis("spy3")!, Mounting.Top, Virus));
        Assert.Null(WiredCatalogue.WhyNotFit(WiredCatalogue.FindChassis("spy5")!, Mounting.Left, Virus));
        Assert.Null(WiredCatalogue.WhyNotFit(WiredCatalogue.FindChassis("phantom6")!, Mounting.Right, Virus));
        Assert.Equal("that fits only the spies", WiredCatalogue.WhyNotFit(WiredCatalogue.FindChassis("knight5")!, Mounting.Left, Virus));
        Assert.Equal("that fits only the spies", WiredCatalogue.WhyNotFit(WiredCatalogue.FindChassis("boss3")!, Mounting.Top, Virus));
        Assert.Equal("that weapon cannot form a battery", WiredCatalogue.WhyNotCopies(WiredCatalogue.FindChassis("phantom6")!, Mounting.Left, Virus, 2));
        Assert.False(Virus.Anywhere);
    }

    [Fact]
    public void The_shop_and_the_crates_offer_it_only_where_the_match_has_the_demon_warlord()
    {
        Assert.DoesNotContain(VirusRules.Weapon, WiredCatalogue.ForSale(Virus.FromWave - 1));
        Assert.Contains(VirusRules.Weapon, WiredCatalogue.ForSale(Virus.FromWave));
        Assert.DoesNotContain(VirusRules.Weapon, WiredCatalogue.ForSale(50, virus: false));
        // Without it everything else is offered as before it, in the same order: a run recorded then draws as it did.
        Assert.Equal(WiredCatalogue.ForSale(50).Where(id => id != VirusRules.Weapon), WiredCatalogue.ForSale(50, virus: false));
        for (var seed = 0; seed < 200; seed++)
            Assert.NotEqual(VirusRules.Weapon, WiredDirector.Crate(30, [], new Random(seed), virus: false).Catalogue);
    }

    [Fact]
    public void No_bot_of_a_battle_takes_it()
    {
        foreach (var (chassis, tier) in BattleCatalogue.Tiers)
            Assert.DoesNotContain(BattleBots.Loadout(chassis, tier), item => item.Catalogue == VirusRules.Weapon);
    }

    [Fact]
    public void A_spy_hero_wearing_it_infects_what_it_attacks()
    {
        var world = WiredHeroTests.InHangar();
        WiredHeroTests.Board(world, "spy5");
        WiredHeroTests.Wear(world, VirusRules.Weapon, WiredSlot.Weapon(Mounting.Left));
        world.Issue(new WiredHangarCommand(Race.Red, false));
        world.Step();
        var hero = world.HeroOf(Race.Red)!;
        Assert.Contains(hero.Weapons, w => w.Spec.TypeName == VirusRules.Weapon);

        var enemy = world.AddMachine(Race.Blue, hero.Position + new Vector2(25, 0), "AGGRESSOR", "GRUNT", 3, "LR_HEAVY_BOLTER1_X2");
        world.Issue(new AttackCommand(Race.Red, [hero.Id], enemy.Id));
        for (var i = 0; i < 400 && !world.IsInfected(enemy) && !enemy.IsDead; i++)
            world.Step();
        Assert.True(world.IsInfected(enemy), "the spy's virus infected nothing");
    }
}
