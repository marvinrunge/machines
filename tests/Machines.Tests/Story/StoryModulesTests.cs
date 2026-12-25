using System.Numerics;
using Machines.Import.Model;
using Machines.Sim;
using Machines.Sim.Story;
using Machines.Sim.Survival;
using Machines.Sim.World;

namespace Machines.Tests.Story;

/// <summary>
/// The story's modules and abilities (Act1.Modules.cs, StoryParts): none bought, every one found, kept as a part of the trio,
/// and fitted in the pod's hangar into the chassis' module slots and the hero's two ability slots as in Wired.
/// </summary>
public class StoryModulesTests
{
    private static readonly Lazy<GameData> DataLoader = new(() => GameData.Load(RepoPaths.OriginalDataFolder()));

    private static GameData Data => DataLoader.Value;

    private static GameWorld Act(int checkpoint = 3, IReadOnlyList<string>? salvage = null, IReadOnlyList<string>? outfits = null) =>
        MatchSetup.Create(Data, StoryOptions.ScenarioOf(StoryOptions.Act1), StoryOptions.PlanetOf(StoryOptions.Act1),
            new Dictionary<Race, Controller> { [Race.Red] = Controller.Player, [Race.Blue] = Controller.Ai }, 5,
            new MatchOptions
            {
                Story = new StoryOptions { Chapter = StoryOptions.Act1, Checkpoint = checkpoint, Salvage = salvage ?? [], Outfits = outfits ?? [] },
                FogOfWar = false,
            });

    private static void Run(GameWorld world, float seconds)
    {
        for (var i = 0; i < seconds * GameWorld.TicksPerSecond; i++)
            world.Step();
    }

    private static Machine Hero(GameWorld world, int seat) => world.HeroOf(world.Story!.Seats[seat])!;

    private static HeroLoadout Loadout(GameWorld world, int seat) => world.Wired!.Heroes[world.Story!.Seats[seat]].Loadout;

    private static void Put(GameWorld world, int seat, Vector2 at)
    {
        var hero = Hero(world, seat);
        hero.Position = at;
        hero.Path.Clear();
    }

    /// <summary>The trio in the pod by the hangar's console, as fitting out asks.</summary>
    private static void InPod(GameWorld world)
    {
        Put(world, 0, Act1.Console + new Vector2(1.5f, 0));
        Put(world, 1, Act1.Console + new Vector2(4, 3));
        Put(world, 2, Act1.Console + new Vector2(4, -3));
    }

    private static StoryRefitCommand Refit(GameWorld world, int seat, string? modules = null, string? abilities = null)
    {
        var loadout = Loadout(world, seat);
        return new StoryRefitCommand(Race.Red, world.Story!.Seats[seat], loadout.Chassis.Catalogue,
            loadout.Weapon(Machines.Sim.Combat.Mounting.Left)?.Catalogue, loadout.Weapon(Machines.Sim.Combat.Mounting.Right)?.Catalogue,
            loadout.Weapon(Machines.Sim.Combat.Mounting.Top)?.Catalogue, modules, abilities);
    }

    [Fact]
    public void The_old_Locators_night_vision_is_found_on_the_graveyard_and_fitted_in_the_pod_lets_its_wearer_see_by_night()
    {
        var world = Act();
        Run(world, 1);
        var run = world.Story!;
        var find = Act1.ModuleFinds.Single(f => f.Name == Act1.NightVisionSpot);
        Assert.Contains(find.Name, run.Field.Spots.Keys);
        // Nothing to fit before it is found.
        InPod(world);
        Assert.Equal("the trio has none of that", world.WhyNotStoryRefit(run.Locator, Refit(world, 1, "nightvision")));

        Put(world, 0, find.At + new Vector2(1.5f, 0));
        world.Issue(new StoryUseCommand(Race.Red, StoryField.Target + find.Name));
        Run(world, find.Seconds + 0.5f);
        Assert.Contains(find.Kept, run.Salvage);

        InPod(world);
        Assert.False(Hero(world, 1).Stats.NightVision);
        world.Issue(Refit(world, 1, "nightvision"));
        Run(world, 0.5f);
        Assert.Equal(["nightvision"], Loadout(world, 1).Modules.Select(m => m?.Catalogue));
        Assert.True(Hero(world, 1).Stats.NightVision);
        // One there is: Bob cannot wear it as well, and Ike takes it off again with an empty slot.
        Assert.Equal("the others wear every one there is of that", world.WhyNotStoryRefit(run.Locator, Refit(world, 2, "nightvision")));
        world.Issue(Refit(world, 1, ""));
        Run(world, 0.5f);
        Assert.All(Loadout(world, 1).Modules, m => Assert.Null(m));
        Assert.Null(world.WhyNotStoryRefit(run.Locator, Refit(world, 2, "nightvision")));
    }

    [Fact]
    public void A_chassis_takes_only_as_many_modules_as_its_slots_and_one_of_each()
    {
        string[] found = [Act1.ModuleFinds[0].Kept, Act1.ModuleFinds[1].Kept, Act1.ModuleFinds[2].Kept, "chassis:grunt3@stern_chassis"];
        var world = Act(salvage: found);
        Run(world, 1);
        InPod(world);
        var run = world.Story!;
        // Ike on the pod's Grunt 2: one module slot, as in Wired.
        Assert.Single(Loadout(world, 1).Modules);
        Assert.Equal("this chassis has no room for another module", world.WhyNotStoryRefit(run.Locator, Refit(world, 1, "plates,repair")));
        Assert.Equal("no such module", world.WhyNotStoryRefit(run.Locator, Refit(world, 1, "warp")));
        world.Issue(Refit(world, 1, "plates"));
        Run(world, 0.5f);
        Assert.Equal("plates", Loadout(world, 1).Modules[0]?.Catalogue);
        // On another chassis with the slots for it the module stays.
        run.Scrap = 500;
        world.Issue(new StoryRefitCommand(Race.Red, run.Seats[1], "grunt3"));
        Run(world, 0.5f);
        Assert.Equal("grunt3", Loadout(world, 1).Chassis.Catalogue);
        Assert.Equal(2, Loadout(world, 1).Modules.Count);
        Assert.Contains(Loadout(world, 1).Modules, m => m?.Catalogue == "plates");
        Assert.Equal("one of each to a hero", world.WhyNotStoryRefit(run.Locator, Refit(world, 1, "plates,plates")));
    }

    [Fact]
    public void The_tombs_guardian_gives_Supercharge_which_mends_its_user_and_the_others_of_the_trio_near_it()
    {
        var world = Act(salvage: [Tomb.Supercharge]);
        Run(world, 1);
        InPod(world);
        var run = world.Story!;
        world.Issue(Refit(world, 0, abilities: "supercharge"));
        Run(world, 0.5f);
        Assert.Equal("supercharge", Loadout(world, 0).Abilities[0]?.Catalogue);
        // Out of the pod, Ike hurt beside the Locator: Supercharge mends him.
        Put(world, 0, Act1.DoorOutside + new Vector2(0, 6));
        Put(world, 1, Act1.DoorOutside + new Vector2(4, 6));
        var ike = Hero(world, 1);
        ike.HitPoints = ike.MaxHitPoints / 4;
        var before = ike.HitPoints;
        world.Issue(new WiredAbilityCommand(Race.Red, 0, Hero(world, 0).Position));
        Run(world, 0.2f);
        Assert.True(ike.HitPoints >= before + ike.MaxHitPoints * WiredBalance.SuperchargeHeal * 0.9f, $"Ike has {ike.HitPoints} of {ike.MaxHitPoints}");
        Assert.Equal("that is not ready yet", world.WhyNoAbility(world.Wired!.Heroes[run.Locator], 0, Hero(world, 0).Position));
    }

    [Fact]
    public void What_a_hero_wears_carries_its_modules_and_abilities_into_the_next_level()
    {
        var world = Act(salvage: [Act1.ModuleFinds[0].Kept, Tomb.Supercharge]);
        Run(world, 1);
        InPod(world);
        world.Issue(Refit(world, 0, "nightvision", "supercharge"));
        Run(world, 0.5f);
        var outfits = StoryParts.Outfits(world, world.Story!);
        Assert.EndsWith("|nightvision|supercharge,", outfits[0]);

        var next = Act(checkpoint: 4, salvage: [Act1.ModuleFinds[0].Kept, Tomb.Supercharge], outfits: outfits);
        Run(next, 1);
        Assert.Equal("nightvision", Loadout(next, 0).Modules[0]?.Catalogue);
        Assert.Equal("supercharge", Loadout(next, 0).Abilities[0]?.Catalogue);
        Assert.True(Hero(next, 0).Stats.NightVision);
        // An outfit from before the modules (four fields) still dresses.
        var old = Act(checkpoint: 4, outfits: ["geo1|||R_BOLTER"]);
        Run(old, 1);
        Assert.Equal("geo1", Loadout(old, 0).Chassis.Catalogue);
    }

    [Fact]
    public void The_canyon_store_gives_a_drive_and_the_bunkers_cannon_a_targeting_computer_also_when_taken_before()
    {
        var world = Act(salvage: [Act1.OutpostStore]);
        Run(world, 2);
        Assert.Contains(Act1.OutpostDrive, world.Story!.Salvage);
        Assert.Equal((WiredKind.Module, "drive"), StoryParts.Item(Act1.OutpostDrive));
        Assert.Equal((WiredKind.Module, "targeting"), StoryParts.Item(Bunker.Targeting));
        Assert.Equal((WiredKind.Ability, "supercharge"), StoryParts.Item(Tomb.Supercharge));
    }
}
