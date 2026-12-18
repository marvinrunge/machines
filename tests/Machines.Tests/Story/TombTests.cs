using System.Numerics;
using Machines.Import.Model;
using Machines.Sim;
using Machines.Sim.Story;
using Machines.Sim.World;

namespace Machines.Tests.Story;

/// <summary>
/// The tomb of the first prototype (Machines.Sim.Story.Tomb) and its way in on the crash planet (Act1.Tomb.cs): the big
/// charge carried from the shed and set at the buried entrance, the looters' small charges for the side passages, the
/// generator fed with BMU and the inner door hacked, the guardian fought down but spared and hacked into the squad, the
/// vault's finds, and the way out into act 1 before the entrance, where the looters wait once the guardian is down.
/// </summary>
public class TombTests
{
    private static readonly Lazy<GameData> DataLoader = new(() => GameData.Load(RepoPaths.OriginalDataFolder()));

    private static GameWorld Chapter(string chapter, int checkpoint, IReadOnlyList<string>? salvage = null, float scrap = 0, string? entry = null) =>
        MatchSetup.Create(DataLoader.Value, StoryOptions.ScenarioOf(chapter), StoryOptions.PlanetOf(chapter),
            new Dictionary<Race, Controller> { [Race.Red] = Controller.Player, [Race.Blue] = Controller.Ai }, 5,
            new MatchOptions { Story = new StoryOptions { Chapter = chapter, Checkpoint = checkpoint, Salvage = salvage ?? [], Scrap = scrap, Entry = entry ?? "" }, FogOfWar = false });

    private static void Run(GameWorld world, float seconds)
    {
        for (var i = 0; i < seconds * GameWorld.TicksPerSecond; i++)
            world.Step();
    }

    private static Machine Hero(GameWorld world, int seat) => world.HeroOf(world.Story!.Seats[seat])!;

    private static void Put(GameWorld world, int seat, Vector2 at)
    {
        var hero = Hero(world, seat);
        hero.Position = at;
        hero.Path.Clear();
    }

    /// <summary>The Locator holds Use at a spot until it is done; the events meanwhile.</summary>
    private static List<GameEvent> Use(GameWorld world, string spot, float seconds)
    {
        var at = world.Story!.Field.Spots[spot].At;
        Put(world, 0, at + new Vector2(1.5f, 0));
        world.Issue(new StoryUseCommand(Race.Red, StoryField.Target + spot));
        var events = new List<GameEvent>();
        for (var i = 0; i < (seconds + 0.5f) * GameWorld.TicksPerSecond; i++)
        {
            world.Step();
            events.AddRange(world.Events);
        }
        world.Issue(new StoryUseCommand(Race.Red, StoryField.Target + spot, Held: false));
        Run(world, 0.3f);
        return events;
    }

    private static List<GameEvent> Hack(GameWorld world, string target)
    {
        var events = new List<GameEvent>();
        var run = world.Story!;
        var (_, at) = run.Hacks.Find(target, world.Deck)!.Value;
        Put(world, 0, at + new Vector2(0, 2.5f));
        world.Issue(new StoryHackOpenCommand(Race.Red, target));
        world.Step();
        var session = run.Hacks.Session(target)!;
        for (var turns = 0; turns < 3000 && !run.Hacks.Done.Contains(target); turns++)
        {
            if (!session.Open)
                world.Issue(new StoryHackOpenCommand(Race.Red, target));
            else if (session.Puzzle!.SolutionTurns().Take(1).ToList() is [var next])
                world.Issue(new StoryHackTurnCommand(Race.Red, target, next.Cell, next.Clockwise));
            world.Step();
            events.AddRange(world.Events);
        }
        Assert.Contains(target, run.Hacks.Done);
        return events;
    }

    [Fact]
    public void The_tomb_is_a_dark_deck_of_its_own_whose_side_passages_open_with_the_looters_small_charges_and_whose_way_out_leads_back_to_act_1()
    {
        var world = Chapter(StoryOptions.Tomb, 0, salvage: [Tomb.SmallCharge + "@roam_grave"]);
        Run(world, 1);
        var run = world.Story!;
        Assert.NotNull(world.Deck);
        Assert.Equal("grabkammer", world.Deck!.Name);
        Assert.True(Vector2.Distance(Hero(world, 0).Position, world.Deck.Marker("spawn_l7").Position) < 2);
        Assert.Contains(Tomb.ChargeW, run.Field.Spots.Keys);
        Assert.DoesNotContain(Tomb.RecordSpot, run.Field.Spots.Keys);
        // One small charge: the west rubble blown with it, the east still buried.
        Use(world, Tomb.ChargeW, 3);
        Assert.Contains(Tomb.RubbleW, run.Salvage);
        Assert.Empty(StoryUses.Unused(run, Tomb.SmallCharge));
        Assert.Contains('W', run.Director.Blown);
        Put(world, 0, run.Field.Spots[Tomb.ChargeO].At + new Vector2(-1.5f, 0));
        world.Issue(new StoryUseCommand(Race.Red, StoryField.Target + Tomb.ChargeO));
        Run(world, 4);
        Assert.DoesNotContain(Tomb.RubbleO, run.Salvage);
        // The west chamber: its BMU.
        Use(world, Tomb.CacheSpot, 2);
        Assert.Equal(Tomb.CacheBmu, run.Scrap);
        // The way out: act 1 goes on before the entrance.
        Use(world, Tomb.ExitSpot, 1);
        Assert.Equal((StoryOptions.Act1, 3, (string?)Act1.TombEntry), run.Travel);
    }

    [Fact]
    public void The_generator_fed_and_the_inner_door_hacked_the_guardian_wakes_and_is_brought_down_but_never_destroyed_and_hacked_it_joins_the_squad()
    {
        var world = Chapter(StoryOptions.Tomb, 0, scrap: 80);
        Run(world, 1);
        var run = world.Story!;
        // Without power the inner door has no panel to hack.
        Assert.Null(run.Hacks.Find(Tomb.InnerTarget, world.Deck));
        Use(world, Tomb.GeneratorSpot, Tomb.PowerSeconds);
        Assert.Contains(Tomb.Powered, run.Salvage);
        Assert.Equal(80 - Tomb.PowerBmu, run.Scrap);
        Hack(world, Tomb.InnerTarget);
        Run(world, 1);
        var guardian = Assert.Single(run.Director.Of(world, Tomb.GuardianRole));
        // Hit far beyond its hit points: it stops at its floor and lies switched off.
        for (var i = 0; i < 40; i++)
        {
            world.Damage(guardian, 400, Race.Red, Hero(world, 0));
            world.Step();
        }
        Run(world, 1);
        Assert.False(guardian.IsDead);
        Assert.True(guardian.HitPoints <= Tomb.GuardianFloor && guardian.HitPoints > 0);
        Assert.Contains(guardian.Id, run.Director.Held);
        Assert.Contains(Tomb.GuardianDown, run.Salvage);
        // The vault open: its finds.
        Assert.Contains(Tomb.RecordSpot, run.Field.Spots.Keys);
        var reach = world.ScannerReach(Hero(world, 0));
        Use(world, Tomb.UpgradeSpot, 2);
        Assert.Contains(Tomb.ScannerUpgrade, run.Salvage);
        Assert.Equal(reach * Tomb.UpgradeReach, world.ScannerReach(Hero(world, 0)), 2);
        // Hacked into the squad.
        Hack(world, Tomb.GuardianTarget);
        Run(world, 1);
        Assert.Contains(Tomb.GuardianKept, run.Salvage);
        Assert.Single(world.Recruits());

        // Started again inside: down, opened and kept as it was; the guardian follows as a recruit.
        var again = Chapter(StoryOptions.Tomb, 0, salvage: [.. run.Salvage]);
        Run(again, 1);
        Assert.Empty(again.Story!.Director.Of(again, Tomb.GuardianRole));
        Assert.Single(again.Recruits());
        Assert.DoesNotContain(Tomb.UpgradeSpot, again.Story.Field.Spots.Keys);
        Assert.Contains(Tomb.RecordSpot, again.Story.Field.Spots.Keys);
    }

    [Fact]
    public void A_Grunt_carries_the_big_charge_from_the_shed_a_hit_sets_it_off_and_set_at_the_rubble_it_blows_the_way_into_the_tomb()
    {
        var world = Chapter(StoryOptions.Act1, 3);
        Run(world, 1);
        var run = world.Story!;
        foreach (var foe in world.Machines.Where(m => m.Race != Race.Red).ToList())
            foe.Position = new Vector2(2700, 2700);
        Put(world, 1, Act1.Shed + new Vector2(-2, 1));
        Use(world, Act1.ShedSpot, 2);
        Assert.Contains(Act1.Carrying, run.Flags);
        // Hit: it goes off, the Grunt downed, the charge lost, the shed offers another.
        Hero(world, 1).HitPoints -= 3;
        Run(world, 0.5f);
        Assert.DoesNotContain(Act1.Carrying, run.Flags);
        Assert.Contains(StoryMarks.Down(run.Seats[1]), run.Flags);
        Assert.Contains(Act1.ShedSpot, run.Field.Spots.Keys);
        // Bob takes one and carries it to the entrance unharmed.
        Put(world, 2, Act1.Shed + new Vector2(2, 1));
        Use(world, Act1.ShedSpot, 2);
        Assert.Contains(Act1.Carrying, run.Flags);
        Put(world, 2, Act1.TombEntrance + new Vector2(-3, 4));
        Use(world, Act1.SetChargeSpot, 3);
        Assert.Contains(Act1.ChargeSet, run.Flags);
        Put(world, 0, Act1.TombOutside + new Vector2(0, 40));
        Put(world, 2, Act1.TombOutside + new Vector2(6, 40));
        Run(world, Act1.ChargeFuse + 1);
        Assert.Contains(Act1.TombOpen, run.Salvage);
        Use(world, Act1.EnterSpot, 1);
        Assert.Equal((StoryOptions.Tomb, 0, (string?)null), run.Travel);
    }

    [Fact]
    public void Come_out_of_the_tomb_the_trio_stands_before_its_entrance_and_with_the_guardian_down_looters_wait_at_the_canyons_mouth()
    {
        var quiet = Chapter(StoryOptions.Act1, 3, salvage: [Act1.TombOpen], entry: Act1.TombEntry);
        Run(quiet, 2);
        Assert.True(Vector2.Distance(Hero(quiet, 0).Position, Act1.TombOutside) < 3);
        Assert.Empty(quiet.Story!.Director.Of(quiet, Act1.AmbushRole));
        Assert.Contains(Act1.EnterSpot, quiet.Story.Field.Spots.Keys);

        var world = Chapter(StoryOptions.Act1, 3, salvage: [Act1.TombOpen, Tomb.GuardianDown], entry: Act1.TombEntry);
        Run(world, 2);
        var run = world.Story!;
        Assert.Equal(Act1.AmbushPlaces.Count, run.Director.Of(world, Act1.AmbushRole).Count());
        Assert.Contains(Act1.NoRecall, run.Flags);
        foreach (var looter in run.Director.Of(world, Act1.AmbushRole).ToList())
            world.Damage(looter, 50000, Race.Red, Hero(world, 0));
        Run(world, 2);
        Assert.DoesNotContain(Act1.NoRecall, run.Flags);
        Assert.Contains(Act1.AmbushDone, run.Salvage);
    }

    [Fact]
    public void The_tombs_places_on_the_crash_planet_are_reached_from_the_pod()
    {
        var world = Chapter(StoryOptions.Act1, 0);
        var nav = world.Nav;
        var start = nav.Cell(Act1.Spawns[0].At);
        var home = nav.Region(start.X, start.Y, false);
        var places = new List<(string, Vector2)> { ("shed", Act1.Shed), ("entrance", Act1.TombEntrance), ("outside", Act1.TombOutside),
            ("outpost", Act1.Outpost), ("old probe", Act1.Probe) };
        places.AddRange(Act1.AmbushPlaces.Select(p => ("ambush " + p, Act1.Place(p))));
        Assert.All(places, place =>
        {
            var cell = nav.Cell(place.Item2);
            Assert.True(nav.IsFree(cell.X, cell.Y, false) && nav.Region(cell.X, cell.Y, false) == home, $"{place.Item1} is cut off");
        });
    }

    [Fact]
    public void The_tomb_workshop_opens_the_hangar_and_puts_prototype_0_on_the_locator()
    {
        var world = Chapter(StoryOptions.Tomb, 0, [Tomb.Spider]);
        Run(world, 1);
        var run = world.Story!;
        var station = world.Deck!.Marker(Workshop.Spot).Position;
        var spider = new StoryRefitCommand(Race.Red, run.Seats[0], "geo_spider");
        Assert.Equal("only at the workshop", world.WhyNotStoryRefit(run.Locator, spider));
        Assert.False(Act1.HangarFor(world, run, run.Locator));

        var cues = Use(world, Workshop.Spot, Workshop.Seconds).Where(e => e.Kind == GameEventKind.StoryCue).Select(e => e.Detail).ToList();
        Assert.Contains("hangar", cues);
        Assert.True(run.Field.Spots.ContainsKey(Workshop.Spot), "the station stays to use again");
        Assert.True(Act1.HangarFor(world, run, run.Locator));
        Assert.Null(world.WhyNotStoryRefit(run.Locator, spider));
        world.Issue(spider);
        Run(world, 0.5f);
        Assert.Equal("geo_spider", world.Wired!.Heroes[run.Seats[0]].Loadout.Chassis.Catalogue);
        Assert.True(Vector2.Distance(Hero(world, 0).Position, station) <= Workshop.Reach);
    }

    [Fact]
    public void The_bunker_has_its_workshop_in_the_armoury()
    {
        var world = Chapter(StoryOptions.Bunker, 0);
        Run(world, 1);
        Assert.NotNull(Workshop.Where(world, world.Story!));
        Assert.True(world.Story!.Field.Spots.ContainsKey(Workshop.Spot));
    }

    [Fact]
    public void The_canyon_has_the_looters_outpost_and_the_old_tower_on_its_rockfall()
    {
        var world = Chapter(StoryOptions.Act1, 3, entry: Act1.TombEntry);
        Run(world, 2);
        var run = world.Story!;
        Assert.True(Vector2.Distance(Hero(world, 0).Position, Act1.TombOutside) < 12, $"came out at {Hero(world, 0).Position}");
        Assert.True(world.Artefacts.Count(a => a.Type.Name.StartsWith("relic@") && Vector2.Distance(a.Position, Act1.Probe) < 120) >= 6, "the way of the dead machines");
        Assert.Equal(Act1.OutpostPlaces.Count, run.Director.Of(world, Act1.OutpostRole).Count());
        var tower = world.Find<Construction>(run.Director.Cast[Act1.CanyonTowerRole][0])!;
        Assert.True(Vector2.Distance(tower.Position, Act1.CanyonTower) < 4);

        var scrap = run.Scrap;
        Use(world, Act1.OutpostSpot, 2);
        Assert.Contains(Act1.OutpostStore, run.Salvage);
        Assert.Equal(scrap + Act1.OutpostBmu, run.Scrap, 1);

        foreach (var looter in run.Director.Of(world, Act1.OutpostRole).ToList())
            world.Damage(looter, 50000, Race.Red, Hero(world, 0));
        world.Damage(tower, 500000, Race.Red, Hero(world, 0));
        Run(world, 2);
        Assert.Contains(Act1.OutpostDone, run.Salvage);
        Assert.Contains(Act1.CanyonTowerDown, run.Salvage);

        // Come again: nobody stands there any more, and the store is empty.
        var again = Chapter(StoryOptions.Act1, 3, [.. run.Salvage]);
        Run(again, 2);
        Assert.Empty(again.Story!.Director.Of(again, Act1.OutpostRole));
        Assert.False(again.Story!.Director.Cast.ContainsKey(Act1.CanyonTowerRole));
        Assert.False(again.Story!.Field.Spots.ContainsKey(Act1.OutpostSpot));
    }
}
