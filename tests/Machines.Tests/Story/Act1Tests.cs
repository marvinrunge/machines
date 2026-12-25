using System.Numerics;
using Machines.Import.Model;
using Machines.Sim;
using Machines.Sim.Story;
using Machines.Sim.World;

namespace Machines.Tests.Story;

/// <summary>
/// Act 1's first two scenes (Machines.Sim.Story.Act1) on the crash planet, with no deck: the trio starts in the dark pod in
/// the night's storm with Bob broken; put together, out of the pod's door, the six cells taken from the debris while the
/// night watch drives its rounds with searchlights (three Grunts and a Reaper), and put in at the pod's back its power comes
/// back. With the power back the pod's hangar opens at its console and the Grunts are fitted out (StoryParts).
/// Then the morning (checkpoint 3): the open middle's three goals, and the graveyard with its old Bolters, old chassis and
/// the old Locator's fragment.
/// </summary>
public class Act1Tests
{
    private static readonly Lazy<GameData> DataLoader = new(() => GameData.Load(RepoPaths.OriginalDataFolder()));

    private static GameData Data => DataLoader.Value;

    private static GameWorld Act(int checkpoint = 0, int seed = 5, IReadOnlyList<string>? salvage = null, string chapter = StoryOptions.Act1) =>
        MatchSetup.Create(Data, StoryOptions.ScenarioOf(chapter), StoryOptions.PlanetOf(chapter),
            new Dictionary<Race, Controller> { [Race.Red] = Controller.Player, [Race.Blue] = Controller.Ai }, seed,
            new MatchOptions { Story = new StoryOptions { Chapter = chapter, Checkpoint = checkpoint, Salvage = salvage ?? [] }, FogOfWar = false });

    private static void Run(GameWorld world, float seconds)
    {
        for (var i = 0; i < seconds * GameWorld.TicksPerSecond; i++)
            world.Step();
    }

    private static Machine Hero(GameWorld world, int seat) => world.HeroOf(world.Story!.Seats[seat])!;

    /// <summary>The night watch taken off the map, for a test that is not about it.</summary>
    internal static void NoNightWatch(GameWorld world, StoryRun run)
    {
        foreach (var machine in Act1.NightWatch(world, run).ToList())
            world.WithdrawForStory(machine.Id);
    }

    /// <summary>Sets a hero down at a place (as a player would drive it there).</summary>
    private static void Put(GameWorld world, int seat, Vector2 at)
    {
        var hero = Hero(world, seat);
        hero.Position = at;
        hero.Path.Clear();
    }

    /// <summary>The Locator holds Use on a target until it is done (or the seconds run out).</summary>
    private static void Hold(GameWorld world, string target, float seconds)
    {
        world.Issue(new StoryUseCommand(Race.Red, target));
        Run(world, seconds);
        world.Issue(new StoryUseCommand(Race.Red, target, Held: false));
        Run(world, 0.2f);
    }

    [Fact]
    public void The_act_starts_on_open_ground_in_the_dark_pod_at_night_with_Bob_broken()
    {
        var world = Act();
        // Bob fell before the act began: he does not say so now (his "Damage critical" spoke into the landing's film).
        var barked = new List<string>();
        for (var tick = 0; tick < GameWorld.TicksPerSecond; tick++)
        {
            world.Step();
            barked.AddRange(world.Story!.Barks.Select(b => b.Line));
        }
        Assert.DoesNotContain("P_BOB_DOWN", barked);
        var run = world.Story!;

        Assert.Null(world.Deck);
        Assert.Equal("wrackoede", world.Planet.Name);
        for (var seat = 0; seat < 3; seat++)
            Assert.True(Vector2.Distance(Hero(world, seat).Position, Act1.Spawns[seat].At) < 3 && Act1.InPod(Hero(world, seat).Position), $"seat {seat} not at its spawn in the pod");
        // The sky runs from midnight, a third as fast as the game (Act1.SkyRate), held nowhere.
        Assert.Null(world.HeldHour);
        Assert.InRange(world.SkyTime, Act1.Midnight, Act1.Midnight + 1);
        Assert.True(world.Darkness > 0.9f, $"the night is {world.Darkness} dark");
        Assert.Contains(StoryMarks.Stealth, run.Flags);
        Assert.Contains(Act1.Storm, run.Flags);
        Assert.Contains(StoryMarks.Down(run.Seats[2]), run.Flags);
        Assert.Equal("Put Bob back together", StoryMarks.Objective(run)?.Text);
        // Nothing ends the act while the trio waits.
        Run(world, 30);
        Assert.Null(run.Ending);
        Assert.Null(world.Winner);
        Assert.NotNull(world.HeroOf(run.Locator));
    }

    /// <summary>The director's cues over some seconds.</summary>
    private static List<string> Cues(GameWorld world, float seconds)
    {
        var cues = new List<string>();
        for (var i = 0; i < seconds * GameWorld.TicksPerSecond; i++)
        {
            world.Step();
            cues.AddRange(world.Events.Where(e => e.Kind == GameEventKind.StoryCue).Select(e => e.Detail!));
        }
        return cues;
    }

    [Fact]
    public void The_pods_landing_opens_the_act_and_a_checkpoint_goes_without_it()
    {
        Assert.Single(Cues(Act(), 2), c => c == "landing");
        Assert.DoesNotContain("landing", Cues(Act(checkpoint: 1), 2));
    }

    [Fact]
    public void Bob_put_together_and_the_trio_out_of_the_pod_reach_the_first_checkpoint()
    {
        var world = Act();
        Run(world, 1);
        var run = world.Story!;
        Put(world, 0, Hero(world, 2).Position + new Vector2(-2, 0));
        Hold(world, GameWorld.SeatTarget + run.Seats[2].Value, 5);
        Assert.DoesNotContain(StoryMarks.Down(run.Seats[2]), run.Flags);
        Assert.Equal("Get out of the pod", StoryMarks.Objective(run)?.Text);
        Assert.Equal(0, run.Checkpoint);

        // Out of the door and on: the night begins.
        Put(world, 0, Act1.DoorOutside + new Vector2(0, -6));
        Run(world, 1);
        Assert.Contains(Act1.Out, run.Flags);
        Assert.Equal(1, run.Checkpoint);
        Assert.Equal(Act1.NightPatrols.Count, Act1.NightWatch(world, run).Count());
        Assert.Equal(6, Act1.Cells.Count(c => run.Field.Spots.ContainsKey(c.Name)));
        Assert.StartsWith("Find the power cells in the debris (0/6)", StoryMarks.Objective(run)?.Text);
    }

    [Fact]
    public void The_cells_put_into_the_pod_bring_its_power_back_and_end_the_night()
    {
        var world = Act(checkpoint: 1);
        Run(world, 1);
        var run = world.Story!;
        // The night watch kept out of this test.
        NoNightWatch(world, run);
        Assert.DoesNotContain(Act1.PowerSpot, run.Field.Spots.Keys);
        foreach (var (name, at) in Act1.Cells)
        {
            Put(world, 0, at + new Vector2(1.5f, 0));
            Hold(world, StoryField.Target + name, 4);
            Assert.Contains(StoryMarks.Done(name), run.Flags);
        }
        Assert.Equal("Put the cells into the pod", StoryMarks.Objective(run)?.Text);
        Put(world, 0, Act1.PowerBay + new Vector2(0, -1.5f));
        Hold(world, StoryField.Target + Act1.PowerSpot, 4);
        Assert.Contains(Act1.PodPower, run.Flags);
        Assert.Equal(2, run.Checkpoint);
        // The pod's power is watched coming back before its hangar is asked for; the part goes on.
        Assert.DoesNotContain(Act1.HangarSpot, run.Field.Spots.Keys);
        Run(world, Act1.PowerSeconds + 0.5f);
        Assert.Null(run.Ending);
        Assert.Equal("Open the pod's hangar", StoryMarks.Objective(run)?.Text);
        Assert.Contains(Act1.HangarSpot, run.Field.Spots.Keys);
    }

    /// <summary>From checkpoint 2, the Locator at the console holds Use: the hangar opens.</summary>
    private static GameWorld HangarOpen(IReadOnlyList<string>? salvage = null)
    {
        var world = Act(checkpoint: 2, salvage: salvage);
        Run(world, 1);
        Put(world, 0, Act1.Console + new Vector2(1.5f, 0));
        Hold(world, StoryField.Target + Act1.HangarSpot, Act1.ConsoleSeconds + 0.5f);
        return world;
    }

    private static StoryRefitCommand Refit(GameWorld world, int seat, string chassis, string? left = null) =>
        new(Race.Red, world.Story!.Seats[seat], chassis, Left: left);

    private static string Chassis(GameWorld world, int seat) => world.Wired!.Heroes[world.Story!.Seats[seat]].Loadout.Chassis.Catalogue;

    [Fact]
    public void Checkpoint_2_starts_in_the_pod_with_its_power_back_and_asks_for_the_hangar_at_once()
    {
        var world = Act(checkpoint: 2);
        var cues = Cues(world, 1);
        var run = world.Story!;
        Assert.DoesNotContain("landing", cues);
        Assert.Contains(Act1.PodPower, run.Flags);
        Assert.Contains(Act1.Out, run.Flags);
        Assert.Empty(Act1.NightWatch(world, run));
        for (var seat = 0; seat < 3; seat++)
            Assert.True(Act1.InPod(Hero(world, seat).Position), $"seat {seat} is not in the pod");
        Assert.DoesNotContain(StoryMarks.Down(run.Seats[2]), run.Flags);
        Assert.Equal("Open the pod's hangar", StoryMarks.Objective(run)?.Text);
        Assert.Contains(Act1.HangarSpot, run.Field.Spots.Keys);
        Assert.DoesNotContain(Act1.HangarOn, run.Flags);
    }

    [Fact]
    public void The_console_opens_the_hangar_and_Bob_and_Ike_on_Grunt_2_end_the_night()
    {
        var world = Act(checkpoint: 2);
        Run(world, 1);
        var run = world.Story!;
        // Before the console is used the hangar is shut.
        Assert.Equal("the pod's hangar is not open", world.WhyNotStoryRefit(run.Locator, Refit(world, 1, "grunt2")));

        Put(world, 0, Act1.Console + new Vector2(1.5f, 0));
        world.Issue(new StoryUseCommand(Race.Red, StoryField.Target + Act1.HangarSpot));
        var cues = Cues(world, Act1.ConsoleSeconds + 0.5f);
        Assert.Contains("hangar", cues);
        Assert.Contains(Act1.HangarOn, run.Flags);
        Assert.Equal("Fit out Bob and Ike", StoryMarks.Objective(run)?.Text);
        // The console stays, to open the hangar again.
        Assert.Contains(Act1.HangarSpot, run.Field.Spots.Keys);
        Assert.True(Act1.HangarFor(world, run, run.Locator));

        world.Issue(Refit(world, 1, "grunt2"));
        Run(world, 0.5f);
        Assert.Equal("grunt2", Chassis(world, 1));
        Assert.DoesNotContain(Act1.Fitted, run.Flags);
        world.Issue(Refit(world, 2, "grunt2"));
        Run(world, 0.5f);
        Assert.Equal("grunt2", Chassis(world, 2));
        Assert.Contains(Act1.Fitted, run.Flags);
        // Fitted out, the open middle opens five seconds on, by night: checkpoint 3, with no waiting for the day.
        Assert.Null(run.Ending);
        var stand = Enumerable.Range(0, 3).Select(seat => Hero(world, seat).Position).ToList();
        cues = Cues(world, Act1.FittedSeconds + 0.5f);
        Assert.Contains("morning", cues);
        Assert.Equal(3, run.Checkpoint);
        Assert.True(world.Darkness > 0.9f, $"it is {world.Darkness} dark");
        Assert.DoesNotContain(StoryMarks.Daylight, run.Flags);
        Assert.Contains(StoryMarks.Stealth, run.Flags);
        Run(world, 1.5f);
        Assert.Equal(ToTheWreck, StoryMarks.Objective(run)?.Text);
        // Nobody was set down elsewhere: the trio stands about where the night left it, in the pod.
        for (var seat = 0; seat < 3; seat++)
            Assert.True(Vector2.Distance(Hero(world, seat).Position, stand[seat]) < 4 && Act1.InPod(Hero(world, seat).Position), $"seat {seat} was moved");
        // The refit kept: the Grunts go out on their Grunt 2 chassis.
        Assert.Equal("grunt2", Chassis(world, 1));
        Assert.Equal("grunt2", Chassis(world, 2));
    }

    [Fact]
    public void The_sky_runs_from_midnight_a_third_as_fast_and_the_sun_comes_up_whatever_the_trio_does()
    {
        var world = Act(checkpoint: 1);
        Run(world, 1);
        var run = world.Story!;
        NoNightWatch(world, run);
        // No cell taken: the sky does not wait for the story.
        var stormOver = (Act1.StormEnds - Act1.Midnight) / Act1.SkyRate;
        Run(world, stormOver - 5);
        Assert.Contains(Act1.Storm, run.Flags);
        Assert.Contains(StoryMarks.Stealth, run.Flags);
        Run(world, 10);
        Assert.DoesNotContain(Act1.Storm, run.Flags);
        Assert.InRange(world.SkyTime, Act1.StormEnds, Act1.StormEnds + 10 * Act1.SkyRate);
        // The sunrise comes with the light, not with the hour the sun stands at the horizon: then it is still dark.
        Run(world, (Act1.Sunrise - world.SkyTime) / Act1.SkyRate + 1);
        Assert.True(world.Darkness > 0.9f, $"it is {world.Darkness} dark at the sun's rise");
        Assert.DoesNotContain(StoryMarks.Daylight, run.Flags);
        var cues = Cues(world, 240);
        Assert.Contains("sunrise", cues);
        Assert.True(world.Darkness < 0.5f, $"it is {world.Darkness} dark after the sunrise");
        Assert.Contains(StoryMarks.Daylight, run.Flags);
        Assert.DoesNotContain(StoryMarks.Stealth, run.Flags);
        // Day, but the night's work still to do: the cells stay, the morning (checkpoint 3) waits for the Grunts fitted out.
        Assert.Equal(1, run.Checkpoint);
        Assert.All(Act1.Cells, c => Assert.Contains(c.Name, run.Field.Spots.Keys));
    }

    /// <summary>The morning as checkpoint 3 has it, however it was reached; the trio before the pod's door when it starts there.</summary>
    private static void AssertMorning(GameWorld world, bool beforeTheDoor = true, bool day = true)
    {
        var run = world.Story!;
        Assert.Equal(3, run.Checkpoint);
        if (day)
        {
            // A start from checkpoint 3 sets the sky running from the morning's hour.
            Assert.Null(world.HeldHour);
            Assert.InRange(world.SkyTime, Act1.Morning, Act1.Morning + 5);
            Assert.True(world.Darkness < 0.5f, $"the morning is {world.Darkness} dark");
            Assert.DoesNotContain(Act1.Storm, run.Flags);
            Assert.DoesNotContain(StoryMarks.Stealth, run.Flags);
            Assert.Empty(Act1.NightWatch(world, run));
        }
        for (var seat = 0; seat < 3 && beforeTheDoor; seat++)
        {
            var at = Hero(world, seat).Position;
            Assert.False(Act1.InPod(at), $"seat {seat} is still in the pod");
            Assert.True(Vector2.Distance(at, Act1.DoorOutside) < 12, $"seat {seat} is not before the pod's door but at {at}");
        }
        Assert.Contains(Act1.PodPower, run.Flags);
        Assert.Contains(Act1.HangarOn, run.Flags);
        Assert.Contains(Act1.HangarSpot, run.Field.Spots.Keys);
        Assert.Equal(ToTheWreck, StoryMarks.Objective(run)?.Text);
        Assert.Equal(["Wreck"], StoryMarks.Goals(run).Select(g => g.Name));
    }

    [Fact]
    public void The_night_played_through_ends_in_the_morning_without_the_night_watch()
    {
        var world = Act(checkpoint: 1);
        Run(world, 1);
        var run = world.Story!;
        Assert.NotEmpty(Act1.NightWatch(world, run));
        NoNightWatch(world, run);
        foreach (var (name, at) in Act1.Cells)
        {
            Put(world, 0, at + new Vector2(1.5f, 0));
            Hold(world, StoryField.Target + name, 4);
        }
        Put(world, 0, Act1.PowerBay + new Vector2(0, -1.5f));
        Hold(world, StoryField.Target + Act1.PowerSpot, 4);
        Run(world, Act1.PowerSeconds + 0.5f);
        Put(world, 0, Act1.Console + new Vector2(1.5f, 0));
        Put(world, 1, Act1.Console + new Vector2(4, 3));
        Put(world, 2, Act1.Console + new Vector2(4, -3));
        Hold(world, StoryField.Target + Act1.HangarSpot, Act1.ConsoleSeconds + 0.5f);
        world.Issue(Refit(world, 1, "grunt2"));
        world.Issue(Refit(world, 2, "grunt2"));
        Run(world, Act1.FittedSeconds + 2);
        AssertMorning(world, beforeTheDoor: false, day: false);
    }

    [Fact]
    public void The_Locator_mends_a_hurt_Grunt_on_open_ground_by_holding_Use()
    {
        var world = Act(checkpoint: 3);
        Run(world, 1);
        var run = world.Story!;
        var ike = Hero(world, 1);
        Put(world, 0, Act1.WayTop);
        Put(world, 1, Act1.WayTop + new Vector2(3, 0));
        ike.HitPoints = ike.MaxHitPoints / 3;
        var target = GameWorld.MendTarget + run.Seats[1].Value.ToString(System.Globalization.CultureInfo.InvariantCulture);
        Assert.Equal(target, world.StoryUseTarget(run.Seats[0]));
        // Without BMUs nothing is mended (StoryScrap).
        Hold(world, target, 3);
        Assert.Equal(ike.MaxHitPoints / 3, ike.HitPoints);
        // With them it is, two thirds of a whole mend's cost paid for two thirds of its hit points.
        run.Scrap = 100;
        Hold(world, target, 12);
        Assert.Equal(ike.MaxHitPoints, ike.HitPoints);
        Assert.InRange(run.Scrap, 100 - StoryScrap.MendCost * 0.7f, 100 - StoryScrap.MendCost * 0.6f);
        // Whole, it is offered no more; and only the Locator mends.
        Assert.NotEqual(target, world.StoryUseTarget(run.Seats[0]));
    }

    [Fact]
    public void The_crash_sites_props_can_be_shot_to_pieces_and_crates_barrels_and_generators_leave_BMU()
    {
        // User 2026-12-15: "Alle Teile sollten kaputt machbar sein. Und einige davon sollen dann BMU droppen".
        var world = Act(checkpoint: 3);
        Run(world, 1);
        var run = world.Story!;
        var locator = Hero(world, 0);
        Artefact Nearest(string type) => world.Artefacts.Where(a => a.Type.Name == type && !a.IsDead)
            .MinBy(a => Vector2.Distance(a.Position, locator.Position))!;
        var paid = new Dictionary<string, int>();
        foreach (var type in new[] { "barrel@big", "crate_large@big", "generator@big", "debris_beam@big", "debris_panel@big", "pipe_run@big" })
        {
            var prop = Nearest(type);
            var before = world.Debris.Count;
            world.Damage(prop, prop.HitPoints + prop.Armour + 1, Race.Red, locator);
            Run(world, 0.2f);
            Assert.True(prop.IsDead, type);
            var wreck = world.Debris.Skip(before).FirstOrDefault(d => Vector2.Distance(d.Position, prop.Position) < 1);
            paid[type] = wreck?.Quantity ?? 0;
            if (wreck is null)
                continue;
            // Its wreck is not the trio's, so the trio picks it up, its BMUs into the stock.
            Assert.NotEqual(run.Options.Race, wreck.Race);
            var scrap = run.Scrap;
            Put(world, 1, wreck.Position + new Vector2(2, 0));
            Run(world, 0.5f);
            Assert.Null(world.FindDebris(wreck.Id));
            Assert.Equal(scrap + wreck.Quantity, run.Scrap);
        }
        Assert.Equal(2, paid["barrel@big"]);
        Assert.Equal(5, paid["crate_large@big"]);
        Assert.Equal(8, paid["generator@big"]);
        Assert.Equal(0, paid["debris_beam@big"] + paid["debris_panel@big"] + paid["pipe_run@big"]);
        // The pod's walls and the mast stand whatever hits them.
        var mast = Nearest("radio_mast");
        world.Damage(mast, 1000, Race.Red, locator);
        Assert.False(mast.IsDead);
    }

    [Fact]
    public void The_graveyard_bunkers_door_can_be_shot_open_and_the_bunker_stands()
    {
        // User 2026-12-15: "Ja, Tür abtrennen": the entrance's two leaves are an artefact of their own before its doorway.
        var world = Act(checkpoint: 3);
        Run(world, 1);
        var locator = Hero(world, 0);
        var entry = world.Artefacts.Single(a => a.Type.Name == "bunker_entry@grave");
        var door = world.Artefacts.Single(a => a.Type.Name == "bunker_door@grave");
        Assert.Equal(entry.Position, door.Position);

        world.Damage(entry, 1000, Race.Red, locator);
        world.Damage(door, door.HitPoints + door.Armour + 1, Race.Red, locator);
        Run(world, 0.2f);

        Assert.False(entry.IsDead);
        Assert.True(door.IsDead);
    }

    [Fact]
    public void The_Locator_shoots_the_bunkers_door_open_from_its_ramp()
    {
        // 30 hit points: a Bolter's round does 4, about one a second, jams included.
        var world = Act(checkpoint: 3);
        Run(world, 1);
        var locator = Hero(world, 0);
        var door = world.Artefacts.Single(a => a.Type.Name == "bunker_door@grave");
        var at = door.Position + new Vector2(0, 16);
        var start = world.Time;
        while (!door.IsDead && world.Time - start < 60)
        {
            (locator.Position, locator.Facing) = (at, -MathF.PI / 2);
            world.Issue(new DriveCommand(Race.Red, locator.Id, Driving: true, Aim: door.Position + new Vector2(0, 2), AimHeight: 2.5f));
            world.Step();
        }
        Assert.True(door.IsDead, $"the door stood with {door.HitPoints} hp after {world.Time - start:0} s");
        Assert.True(world.Time - start < 15, $"{world.Time - start:0} s");
    }

    [Fact]
    public void A_hurt_Grunt_the_trio_cannot_pay_for_does_not_keep_the_Locator_from_the_pods_console()
    {
        // The first night as it is played: Bob put together stands at half, the trio has no BMU yet, and he stands beside
        // the Locator at the hangar's console.
        var world = Act(checkpoint: 2);
        Run(world, 1);
        var run = world.Story!;
        var bob = Hero(world, 2);
        Put(world, 0, Act1.Console + new Vector2(2, 0));
        Put(world, 2, Act1.Console + new Vector2(5, 0));
        bob.HitPoints = bob.MaxHitPoints / 2;
        var mend = GameWorld.MendTarget + run.Seats[2].Value.ToString(System.Globalization.CultureInfo.InvariantCulture);
        Assert.Equal(0, run.Scrap);
        Assert.Equal(StoryField.Target + Act1.HangarSpot, world.StoryUseTarget(run.Seats[0]));
        // With BMUs to pay for him he is mended first, as ever.
        run.Scrap = 100;
        Assert.Equal(mend, world.StoryUseTarget(run.Seats[0]));
        // And with nothing else in reach the mend is still what Use names, so the HUD can say why not.
        run.Scrap = 0;
        Put(world, 0, Act1.Pod + new Vector2(6, -6));
        Put(world, 2, Act1.Pod + new Vector2(9, -6));
        Assert.Equal(mend, world.StoryUseTarget(run.Seats[0]));
    }

    [Fact]
    public void After_the_prologue_the_Locator_turns_its_head_as_a_turret_and_its_Grunts_do_not_change()
    {
        var world = Act(checkpoint: 3);
        Run(world, 1);
        var l7 = Hero(world, 0);
        Assert.True(l7.CanTurnUpperBody);
        Assert.Equal(GameWorld.StoryTurretRate, l7.Stats.BodyTurnRate);
        // Its Grunts keep what their own chassis has.
        Assert.NotEqual("head", Hero(world, 1).Stats.BodyTurnLink);
        // The prologue's Locator stays as it was made and tuned for.
        var prologue = Act(chapter: StoryOptions.Prologue);
        Run(prologue, 1);
        Assert.False(Hero(prologue, 0).CanTurnUpperBody);
    }

    [Fact]
    public void A_foes_wreck_lies_until_one_of_the_trio_drives_over_it_and_pays_its_BMUs()
    {
        var world = Act(checkpoint: 3);
        Run(world, 1);
        var run = world.Story!;
        var roamer = run.Director.Of(world, Act1.Roamers[0].Role).First();
        roamer.HitPoints = 0;
        Run(world, 1);
        var wreck = Assert.Single(world.Debris, d => d.Race == roamer.Race);
        Assert.True(wreck.Quantity > 0);
        // It does not burn out as wreckage of the original's does.
        Run(world, GameWorld.DebrisBurnTime + 5);
        Assert.Contains(wreck, world.Debris);
        Assert.Equal(0, run.Scrap);
        Put(world, 2, wreck.Position + new Vector2(2, 0));
        Run(world, 0.5f);
        Assert.DoesNotContain(wreck, world.Debris);
        Assert.Equal(wreck.Quantity, run.Scrap);
    }

    [Fact]
    public void The_powered_pod_mends_the_Locator_standing_in_it()
    {
        // Before the cells are in, the pod gives nothing back.
        var world = Act(checkpoint: 1);
        Run(world, 1);
        var l7 = Hero(world, 0);
        Put(world, 0, Act1.Pod);
        l7.HitPoints = l7.MaxHitPoints / 2;
        Run(world, 3);
        Assert.Equal(l7.MaxHitPoints / 2, l7.HitPoints);
        // With its power back it mends the Locator in it, a tenth a second, and not outside, paid from the trio's scrap.
        world = Act(checkpoint: 2);
        Run(world, 1);
        Assert.Contains(Act1.PodPower, world.Story!.Flags);
        world.Story!.Scrap = 100;
        l7 = Hero(world, 0);
        Put(world, 0, Act1.Pod + new Vector2(40, 0));
        l7.HitPoints = l7.MaxHitPoints / 2;
        Run(world, 3);
        Assert.Equal(l7.MaxHitPoints / 2, l7.HitPoints);
        Put(world, 0, Act1.Pod);
        Run(world, 3);
        Assert.InRange(l7.HitPoints, l7.MaxHitPoints * 0.7f, l7.MaxHitPoints * 0.9f);
        Run(world, 4);
        Assert.Equal(l7.MaxHitPoints, l7.HitPoints);
        Assert.InRange(world.Story!.Scrap, 100 - StoryScrap.PodCost * 0.55f, 100 - StoryScrap.PodCost * 0.45f);
        // Without BMUs the pod gives nothing back.
        world.Story!.Scrap = 0;
        l7.HitPoints = l7.MaxHitPoints / 2;
        Run(world, 3);
        Assert.Equal(l7.MaxHitPoints / 2, l7.HitPoints);
    }

    [Fact]
    public void At_sunrise_the_night_watch_drives_off_blind_and_is_gone_once_far()
    {
        var world = Act(checkpoint: 1);
        Run(world, 1);
        var run = world.Story!;
        var reaper = Assert.Single(run.Director.Of(world, "night_reaper"));
        // The Reaper near the pod, the rest of the watch away; the night run down to just before sunrise.
        foreach (var other in Act1.NightWatch(world, run).Where(m => m != reaper).ToList())
            world.WithdrawForStory(other.Id);
        while (!run.Flags.Contains(StoryMarks.Daylight) && world.Time < 1200)
        {
            reaper.Position = Act1.Pod + new Vector2(60, -60);
            Run(world, 1);
        }
        Assert.Contains(StoryMarks.Daylight, run.Flags);
        // It drives off towards the crater, seeing nothing.
        Assert.True(world.StorySeekerOf(reaper.Id)!.Blind);
        var from = reaper.Position;
        Run(world, 20);
        Assert.True(Vector2.Distance(reaper.Position, Act1.Pod) > Vector2.Distance(from, Act1.Pod), $"the Reaper stays at {reaper.Position}");
        // Far enough from the trio, it is gone.
        reaper.Position = Act1.Pod + new Vector2(300, -300);
        Run(world, 1.5f);
        Assert.Empty(Act1.NightWatch(world, run));
    }

    [Fact]
    public void Checkpoint_3_is_the_morning_before_the_pod_with_its_hangar_open()
    {
        var world = Act(checkpoint: 3);
        var cues = Cues(world, 1);
        var run = world.Story!;
        Assert.DoesNotContain("landing", cues);
        Assert.DoesNotContain("sunrise", cues);
        AssertMorning(world);
        Assert.Equal("grunt2", Chassis(world, 1));
        Assert.Equal("grunt2", Chassis(world, 2));
        Assert.DoesNotContain(StoryMarks.Down(run.Seats[2]), run.Flags);
        // The graveyard waits with its finds.
        Assert.All(Act1.GraveWrecks, w => Assert.Contains(w.Name, run.Field.Spots.Keys));
        Assert.Contains(Act1.FragmentSpot, run.Field.Spots.Keys);
        // The hangar can be used again in the pod at any time.
        Put(world, 0, Act1.Console + new Vector2(1.5f, 0));
        world.Issue(new StoryUseCommand(Race.Red, StoryField.Target + Act1.HangarSpot));
        Assert.Contains("hangar", Cues(world, Act1.ConsoleSeconds + 0.5f));
        Assert.True(Act1.HangarFor(world, run, run.Locator));
        Run(world, 30);
        Assert.Null(run.Ending);
    }

    // The open middle asks only for the main task's next step, however many preparations are done (user 2026-12-19).
    private const string ToTheWreck = "Get to the wreck's stern field";

    [Fact]
    public void The_stern_field_is_the_goal_each_preparation_counts_and_only_its_blueprint_brings_the_finale()
    {
        var world = Act(checkpoint: 3);
        Run(world, 1.5f);
        var run = world.Story!;
        Assert.Equal(ToTheWreck, StoryMarks.Objective(run)?.Text);
        Assert.Equal(["Wreck"], StoryMarks.Goals(run).Select(g => g.Name));
        run.Flags.Add(Act1.MastDone);
        Run(world, 1.5f);
        Assert.Equal(ToTheWreck, StoryMarks.Objective(run)?.Text);
        Assert.Equal(["Wreck"], StoryMarks.Goals(run).Select(g => g.Name));
        // The graveyard done (its old computer's blueprints kept, as its hack keeps them).
        foreach (var blueprint in Act1.OldBlueprints)
            run.Salvage.Add(blueprint);
        Run(world, 1.5f);
        Assert.Contains(Act1.GraveyardDone, run.Flags);
        Assert.Equal(ToTheWreck, StoryMarks.Objective(run)?.Text);
        Assert.Equal(2, Act1.CampStage(run));
        Run(world, 5);
        Assert.Null(run.Ending);
        // The blueprint alone brings the finale, whatever is prepared: the rim, and the count does not come back over it.
        run.Salvage.Add(Act1.Blueprint);
        Run(world, 1.5f);
        Assert.Contains(Act1.WreckDone, run.Flags);
        Assert.Equal(3, Act1.CampStage(run));
        Assert.Equal("To the crater's rim", StoryMarks.Objective(run)?.Text);
        Run(world, 3);
        Assert.Equal("To the crater's rim", StoryMarks.Objective(run)?.Text);
        Assert.Null(run.Ending);
    }

    [Fact]
    public void The_graveyards_wrecks_give_cores_its_old_computer_the_old_chassis_blueprints_and_its_Locator_a_fragment()
    {
        var world = Act(checkpoint: 3);
        Run(world, 1);
        var run = world.Story!;
        var events = new List<GameEvent>();
        void Take(string name, Vector2 at, float seconds)
        {
            Put(world, 0, at + new Vector2(1.5f, 0));
            world.Issue(new StoryUseCommand(Race.Red, StoryField.Target + name));
            for (var i = 0; i < (seconds + 0.5f) * GameWorld.TicksPerSecond; i++)
            {
                world.Step();
                events.AddRange(world.Events);
            }
            world.Issue(new StoryUseCommand(Race.Red, StoryField.Target + name, Held: false));
            Run(world, 0.2f);
            Assert.Contains(StoryMarks.Done(name), run.Flags);
        }

        // The graveyard is no objective: only the wreck is marked, wherever the trio stands (user 2026-12-19).
        Put(world, 0, Act1.GraveWrecks[0].At + new Vector2(0, 30));
        Run(world, 1.5f);
        Assert.Equal(["Wreck"], StoryMarks.Goals(run).Select(g => g.Name));

        // Each old Grunt's core, kept by its wreck: one for each old Grunt of the workshop. No part for the hangar.
        foreach (var wreck in Act1.GraveWrecks)
            Take(wreck.Name, wreck.At, Act1.StripSeconds);
        Assert.Equal(4, StoryUses.Unused(run, Act1.Core).Count());
        Assert.Contains(events, e => e.Kind == GameEventKind.StoryCue && e.Detail == "kept " + Act1.GraveWrecks[0].Kept);
        Assert.DoesNotContain(StoryParts.Free(world, run).Keys, k => k.StartsWith(StoryParts.ChassisKind) && k.Contains("proto"));
        Assert.DoesNotContain(Act1.GraveyardDone, run.Flags);

        // The old computer: a tower's board; hacked, the old chassis' blueprints, and the graveyard is done.
        Assert.Equal((HackKind.Tower, Act1.GraveComputerPanel), run.Hacks.Find(Act1.ComputerTarget, world.Deck));
        events.AddRange(Hack(world, Act1.ComputerTarget));
        Run(world, 1);
        Assert.All(Act1.OldBlueprints, b => Assert.Contains(b, run.Salvage));
        Assert.Contains(events, e => e.Kind == GameEventKind.StoryCue && e.Detail == "blueprint grunt_proto");
        Assert.Contains(events, e => e.Kind == GameEventKind.StoryLine && e.Detail == Act1.Lines.Computer);
        Assert.Contains(Act1.GraveyardDone, run.Flags);
        Assert.Null(run.Hacks.Find(Act1.ComputerTarget, world.Deck));
        Assert.Equal(ToTheWreck, StoryMarks.Objective(run)?.Text);

        // The old Locator's fragment is there to read still, as lore.
        Take(Act1.FragmentSpot, Act1.OldLocator, Act1.FragmentSeconds);
        Assert.Contains(events, e => e.Kind == GameEventKind.StoryLine && e.Detail == Act1.Lines.Fragment);
        Assert.Contains(Act1.Fragment, run.Salvage);
    }

    [Fact]
    public void The_graveyards_finds_kept_are_not_offered_again()
    {
        var kept = Act1.GraveWrecks.Select(w => w.Kept).Append(Act1.Fragment).Concat(Act1.OldBlueprints).ToList();
        var world = Act(checkpoint: 3, salvage: kept);
        Run(world, 1.5f);
        var run = world.Story!;
        Assert.DoesNotContain(run.Field.Spots.Keys, Act1.IsGraveSpot);
        Assert.Null(run.Hacks.Find(Act1.ComputerTarget, world.Deck));
        Assert.Contains(Act1.GraveyardDone, run.Flags);
        Assert.Equal(ToTheWreck, StoryMarks.Objective(run)?.Text);
        // Kept by their wrecks: four cores, each kept once.
        Assert.Equal(Act1.Core, StoryParts.Plain(Act1.GraveWrecks[0].Kept));
        Assert.Equal(4, StoryUses.Unused(run, Act1.Core).Count());
        Assert.Equal(kept.Count, run.Salvage.Count);
    }

    [Fact]
    public void A_refit_takes_only_what_the_trio_owns_and_only_in_the_pod()
    {
        var world = HangarOpen(salvage: [StoryParts.Weapon("ELECTRIC_CHARGE")]);
        var run = world.Story!;
        Assert.Contains(StoryParts.Weapon("ELECTRIC_CHARGE"), run.Salvage);
        // The pod has two Grunt 2 chassis and no third, the trio's three Bolters from the prologue, and nothing else but what
        // the story kept. Ike's own Bolter goes along onto his new chassis.
        Assert.Equal(2, StoryParts.Owned(run)[StoryParts.Chassis("grunt2")]);
        Assert.Equal(3, StoryParts.Owned(run)[StoryParts.Weapon("BOLTER")]);
        Assert.Equal("the trio has none of that", world.WhyNotStoryRefit(run.Locator, Refit(world, 1, "grunt3")));
        Assert.Null(world.WhyNotStoryRefit(run.Locator, Refit(world, 1, "grunt2", left: "BOLTER")));
        Assert.Equal("the Locator stays a locator", world.WhyNotStoryRefit(run.Locator, Refit(world, 0, "grunt2")));
        Assert.Equal("a Grunt is no locator", world.WhyNotStoryRefit(run.Locator, Refit(world, 1, "geo1")));
        // Grunt 1 has no left mounting.
        Assert.NotNull(world.WhyNotStoryRefit(run.Locator, Refit(world, 1, "grunt1", left: "ELECTRIC_CHARGE")));

        // The kept charge onto Ike's new chassis; then it is not there for Bob.
        world.Issue(Refit(world, 1, "grunt2", left: "ELECTRIC_CHARGE"));
        Run(world, 0.5f);
        Assert.Equal("grunt2", Chassis(world, 1));
        Assert.Single(Hero(world, 1).Weapons);
        Assert.Equal("the others wear every one there is of that", world.WhyNotStoryRefit(run.Locator, Refit(world, 2, "grunt2", left: "ELECTRIC_CHARGE")));
        // Ike goes back to Grunt 1: the charge comes off and Bob can have it.
        world.Issue(Refit(world, 1, "grunt1"));
        Run(world, 0.5f);
        Assert.Equal("grunt1", Chassis(world, 1));
        Assert.Empty(Hero(world, 1).Weapons);
        Assert.Null(world.WhyNotStoryRefit(run.Locator, Refit(world, 2, "grunt2", left: "ELECTRIC_CHARGE")));

        // Out of the pod, nothing.
        Put(world, 2, Act1.DoorOutside + new Vector2(0, -10));
        Assert.Equal("only in the pod", world.WhyNotStoryRefit(run.Locator, Refit(world, 2, "grunt2")));
        world.Issue(Refit(world, 2, "grunt2"));
        world.Step();
        Assert.Contains(world.Rejected, r => r.Reason == "only in the pod");
        Assert.Equal("grunt1", Chassis(world, 2));
    }

    [Fact]
    public void A_chassis_costs_half_its_Wired_price_in_BMU_the_first_time_it_is_put_on()
    {
        var grunt3 = StoryParts.Chassis("grunt3") + "@stern_chassis";
        var world = HangarOpen(salvage: [grunt3]);
        var run = world.Story!;
        var price = Machines.Sim.Survival.WiredCatalogue.FindChassis("grunt3")!.Price / 2;
        Assert.Equal(120, price);
        // The pod's own Grunt 2 and what the trio came on cost nothing.
        Assert.Equal(0, StoryParts.Price(run, "grunt2"));
        Assert.Equal(0, StoryParts.Price(run, "grunt1"));
        Assert.Equal(price, StoryParts.Price(run, "grunt3"));

        // Too few BMU: no.
        run.Scrap = price - 1;
        Assert.Equal($"too few BMU for this chassis ({price} BMU)", world.WhyNotStoryRefit(run.Locator, Refit(world, 1, "grunt3")));
        // Enough: paid once, and kept paid.
        run.Scrap = price + 30;
        world.Issue(Refit(world, 1, "grunt3"));
        Run(world, 0.5f);
        Assert.Equal("grunt3", Chassis(world, 1));
        Assert.Equal(30, run.Scrap, 3);
        Assert.Contains(StoryParts.Paid("grunt3"), run.Salvage);
        // Off it and on again, or onto the other Grunt: free from now on.
        world.Issue(Refit(world, 1, "grunt2"));
        Run(world, 0.5f);
        world.Issue(Refit(world, 2, "grunt3"));
        Run(world, 0.5f);
        Assert.Equal("grunt3", Chassis(world, 2));
        Assert.Equal(30, run.Scrap, 3);
        // The mark is no part on the shelves.
        Assert.DoesNotContain(StoryParts.Free(world, run).Keys, k => k.StartsWith(StoryParts.ChassisKind, StringComparison.Ordinal) && k.Contains("paid"));
    }

    [Fact]
    public void The_story_kept_parts_reach_a_chapter_after_the_prologue_and_not_the_prologue()
    {
        string[] kept = [StoryParts.Weapon("ELECTRIC_CHARGE"), StoryParts.Chassis("grunt2")];
        Assert.Equal(kept.Order(StringComparer.Ordinal), Act(salvage: kept).Story!.Salvage);
        Assert.Equal(3, StoryParts.Owned(Act(salvage: kept).Story!)[StoryParts.Chassis("grunt2")]);
        Assert.Empty(Act(salvage: kept, chapter: StoryOptions.Prologue).Story!.Salvage);
        // The options carry them by value: the same parts are the same options.
        Assert.Equal(new StoryOptions { Salvage = [.. kept] }, new StoryOptions { Salvage = kept.ToList() });
        Assert.NotEqual(new StoryOptions { Salvage = kept }, new StoryOptions());
    }

    [Fact]
    public void The_night_watch_is_three_Grunts_and_a_Reaper_with_searchlights_that_can_be_put_down()
    {
        var world = Act(checkpoint: 1);
        Run(world, 1);
        var run = world.Story!;
        var watch = Act1.NightWatch(world, run).ToList();
        Assert.Equal(3, watch.Count(m => m.Spec.TypeName == "AGGRESSOR GRUNT"));
        var reaper = Assert.Single(watch, m => m.Spec.TypeName == "AGGRESSOR ASSASSIN");
        Assert.True(reaper.CanFight);
        foreach (var machine in watch)
        {
            var eyes = world.StoryWatch(machine);
            Assert.True(eyes.Searchlight);
            Assert.False(eyes.Unkillable);
            Assert.True(world.StoryLampOn(machine.Id), $"{machine.Spec.TypeName} has its lamp off");
            Assert.True(Act1.IsNightPatrol(run, machine.Id));
        }
        // Near enough, nothing grabs anyone: the night is not lost by touch any more.
        Put(world, 0, reaper.Position + new Vector2(0, 6));
        Run(world, 0.5f);
        Assert.Null(run.Ending);
    }

    [Fact]
    public void Every_place_of_the_act_is_free_ground_reached_from_the_pod_through_its_door()
    {
        var world = Act();
        var nav = world.Nav;
        var start = nav.Cell(Act1.Spawns[0].At);
        var home = nav.Region(start.X, start.Y, false);
        Assert.NotEqual(0, home);
        var places = Act1.Spawns.Select(s => ("spawn", s.At)).Concat(Act1.Cells.Select(c => (c.Name, c.At)))
            .Append(("power bay", Act1.PowerBay)).Append(("hangar console", Act1.Console)).Append(("door", Act1.Door)).Append(("before the door", Act1.DoorOutside))
            .Concat(Act1.NightPatrols.SelectMany(g => g.Places).Distinct().Select(p => ("round " + p, Act1.Place(p))))
            .Concat(Act1.MorningSpawns.Select(s => ("morning", s.At)))
            .Concat(Act1.GraveWrecks.Select(w => (w.Name, w.At))).Append(("old Locator", Act1.OldLocator))
            .Append(("graveyard", Act1.GraveyardMiddle)).Append(("ramp foot", Act1.RampFoot)).Append(("ramp top", Act1.RampTop)).Append(("radio mast", Act1.Mast))
            .Concat(Act1.ModuleFinds.Select(f => (f.Name, f.At)))
            .Append(("way top", Act1.WayTop)).Append(("way foot", Act1.WayFoot)).Append(("stern field", Act1.FieldMiddle)).Append(("crater rim", Act1.RimView))
            .Concat(Act1.RimSpawns.Select(s => ("rim", s.At))).Concat(Act1.SternFinds.Select(f => (f.Name, f.At)))
            .Concat(Act1.Guards.Concat(Act1.Roamers).SelectMany(g => g.Places.Select(p => (g.Round + " " + p, Act1.Place(p)))))
            .Concat(Act1.Stands.Select(st => (st.Name + "'s panel", st.Panel))).Append(("old computer's panel", Act1.GraveComputerPanel))
            .Append(("old probe", Act1.Probe)).Append(("buried capsule", Act1.Capsule)).Append(("camera drone", Act1.Drone));
        Assert.All(places, place =>
        {
            var cell = nav.Cell(place.Item2);
            Assert.True(nav.IsFree(cell.X, cell.Y, false), $"{place.Item1} is blocked");
            Assert.True(nav.Region(cell.X, cell.Y, false) == home, $"{place.Item1} is cut off");
        });
        Assert.All(Act1.Spawns, s => Assert.True(Act1.InPod(s.At)));
        Assert.True(Act1.InPod(Act1.Console));
        // The pod's walls hold all round but at its door.
        foreach (var wall in new[] { new Vector2(14, 0), new Vector2(-14, 0), new Vector2(0, 14), new Vector2(10, -14), new Vector2(-10, -14) })
        {
            var cell = nav.Cell(Act1.Pod + wall);
            Assert.False(nav.IsFree(cell.X, cell.Y, false), $"the pod's wall at {wall} is open");
        }
        // The old mast stands where its tower is (the Locator hacks it from its cabinet's panel, south of it).
        var mast = nav.Cell(Act1.MastTower);
        Assert.False(nav.IsFree(mast.X, mast.Y, false), "the radio mast's tower is not in the way");
    }

    // ---- the way back to the pod, the BMUs carried ---------------------------------------------------------------

    /// <summary>Every machine of the ship's far from a place (to test what holds with no foe near).</summary>
    private static void ClearAround(GameWorld world, Vector2 at, float reach)
    {
        foreach (var machine in world.Machines.Where(m => m.Race != Race.Red && Vector2.Distance(m.Position, at) < reach).ToList())
            machine.Position = new Vector2(2700, 2700);
    }

    [Fact]
    public void Held_long_enough_far_from_foes_the_pods_beacon_fetches_the_trio_and_its_squad_back_before_its_door()
    {
        var world = Act(checkpoint: 3, salvage: [Act1.Stands[0].Kept]);
        Run(world, 1);
        var run = world.Story!;
        var far = Act1.GraveyardMiddle;
        Put(world, 0, far);
        Put(world, 1, far + new Vector2(6, 0));
        Put(world, 2, far + new Vector2(-6, 0));
        var recruit = Assert.Single(world.Recruits());
        recruit.Position = far + new Vector2(0, 8);
        ClearAround(world, far, 120);
        world.Issue(new StoryRecallCommand(Race.Red));
        world.Step();
        Assert.Empty(world.Rejected);
        Assert.NotNull(Act1.RecallShare(world, run));
        // Not before its time.
        Run(world, Act1.RecallSeconds - 1);
        Assert.True(Vector2.Distance(Hero(world, 0).Position, far) < 5);
        Run(world, 1.5f);
        Assert.Null(Act1.RecallShare(world, run));
        for (var seat = 0; seat < 3; seat++)
            Assert.True(Vector2.Distance(Hero(world, seat).Position, Act1.MorningSpawns[seat].At) < 3, $"seat {seat} not at the pod");
        Assert.True(Vector2.Distance(recruit.Position, Act1.Pod) < 70);
        // At the pod there is nowhere to go back to.
        Assert.Equal("already at the pod", Act1.WhyNoRecall(world, run));
    }

    [Fact]
    public void The_way_back_is_shut_with_foes_near_by_night_and_while_the_blueprint_downloads_and_a_hit_breaks_it_off()
    {
        var night = Act(checkpoint: 1);
        Run(night, 1);
        Assert.Equal("the pod's beacon is dark", Act1.WhyNoRecall(night, night.Story!));

        var world = Act(checkpoint: 3);
        Run(world, 1);
        var run = world.Story!;
        var far = Act1.GraveyardMiddle;
        Put(world, 0, far);
        ClearAround(world, far, 120);
        Assert.Null(Act1.WhyNoRecall(world, run));
        // A foe within reach.
        var foe = world.Machines.First(m => m.Race != Race.Red);
        foe.Position = far + new Vector2(30, 0);
        Assert.Equal("foes are near", Act1.WhyNoRecall(world, run));
        foe.Position = new Vector2(2700, 2700);
        // A beat forbidding it, the download running.
        run.Flags.Add(Act1.NoRecall);
        Assert.Equal("not now", Act1.WhyNoRecall(world, run));
        run.Flags.Remove(Act1.NoRecall);

        // Held, then hit: broken off, the trio stays where it is.
        world.Issue(new StoryRecallCommand(Race.Red));
        Run(world, 1);
        Hero(world, 0).HitPoints -= 5;
        Run(world, Act1.RecallSeconds + 1);
        Assert.Null(Act1.RecallShare(world, run));
        Assert.True(Vector2.Distance(Hero(world, 0).Position, far) < 5);
        // Let go before its time: broken off too.
        world.Issue(new StoryRecallCommand(Race.Red));
        Run(world, 1);
        world.Issue(new StoryRecallCommand(Race.Red, Held: false));
        Run(world, Act1.RecallSeconds);
        Assert.True(Vector2.Distance(Hero(world, 0).Position, far) < 5);
    }

    [Fact]
    public void A_chapter_on_the_crash_planet_starts_with_the_BMUs_the_story_carried_in_the_prologue_with_none()
    {
        var world = MatchSetup.Create(Data, StoryOptions.ScenarioOf(StoryOptions.Act1), StoryOptions.PlanetOf(StoryOptions.Act1),
            new Dictionary<Race, Controller> { [Race.Red] = Controller.Player, [Race.Blue] = Controller.Ai }, 5,
            new MatchOptions { Story = new StoryOptions { Chapter = StoryOptions.Act1, Checkpoint = 3, Scrap = 42 }, FogOfWar = false });
        Assert.Equal(42, world.Story!.Scrap);
        Assert.Equal(0, new StoryRun(new StoryOptions { Chapter = StoryOptions.Prologue, Scrap = 42 }).Scrap);
        Assert.NotEqual(new StoryOptions { Scrap = 1 }, new StoryOptions { Scrap = 2 });
    }

    [Fact]
    public void The_computers_Grunts_following_a_sprinting_Locator_keep_up_though_their_chassis_is_slower()
    {
        var world = Act(checkpoint: 3);
        Run(world, 1);
        var run = world.Story!;
        var start = new Vector2(1500, 2050);
        Put(world, 0, start);
        Put(world, 1, start + new Vector2(-5, 4));
        Put(world, 2, start + new Vector2(0, 9));
        foreach (var foe in world.Machines.Where(m => m.Race != Race.Red).ToList())
            foe.Position = new Vector2(2700, 2700);
        var locator = Hero(world, 0);
        locator.Facing = -MathF.PI / 2;
        Assert.True(Hero(world, 1).Stats.Speed < locator.Stats.Speed);
        // Six seconds of sprint over the open plain, northward: after the first three, in which the Grunts fall in behind the
        // Locator at their places, the gap no longer grows.
        var gaps = new float[3];
        for (var i = 0; i < 6 * GameWorld.TicksPerSecond; i++)
        {
            world.Issue(new DriveCommand(Race.Red, locator.Id, Driving: true, Forward: 1, Sprint: true));
            world.Step();
            if (i == 3 * GameWorld.TicksPerSecond)
                foreach (var seat in new[] { 1, 2 })
                    gaps[seat] = Vector2.Distance(Hero(world, seat).Position, locator.Position);
        }
        Assert.True(Vector2.Distance(locator.Position, start) > 70, $"the Locator went {Vector2.Distance(locator.Position, start):0} m");
        Assert.True(run.Drives.For(Hero(world, 1).Id).KeepUp > 1);
        foreach (var seat in new[] { 1, 2 })
        {
            var gap = Vector2.Distance(Hero(world, seat).Position, locator.Position);
            Assert.True(gap <= gaps[seat] + 2, $"seat {seat} fell from {gaps[seat]:0} to {gap:0} m behind");
        }
    }

    [Fact]
    public void Both_Grunts_come_along_the_ridge_to_the_radio_mast_behind_the_Locator()
    {
        var world = Act(checkpoint: 3);
        Run(world, 1);
        var start = new Vector2(2151, 1410);
        Put(world, 0, start);
        Put(world, 1, start + new Vector2(-8, 4));
        Put(world, 2, start + new Vector2(-16, 8));
        foreach (var foe in world.Machines.Where(m => m.Race != Race.Red).ToList())
            foe.Position = new Vector2(400, 400);
        // The Locator goes the planet's own way up the ridge and down to the mast at 12 m/s (set along it: the way is
        // what counts here, not who drives). Where the way bends back at the ridge's top the second Grunt, at speed, was
        // given a way that began at the middle of its cell, behind it; it stopped, turned right round for it, crept back,
        // was given the straight way, turned round again, and so for good, 350 m behind when the Locator reached the mast.
        var way = world.Nav.FindPath(start, new Vector2(2602, 1623), Machines.Sim.Navigation.Mobility.Land);
        Assert.True(way.Count >= 3, "the way to the mast no longer bends at the ridge's top");
        var (leg, at, furthest) = (0, start, 0f);
        for (var tick = 0; tick < 120 * GameWorld.TicksPerSecond && leg < way.Count; tick++)
        {
            for (var left = 12f / GameWorld.TicksPerSecond; left > 0 && leg < way.Count;)
            {
                var far = Vector2.Distance(at, way[leg]);
                if (far <= left)
                    (at, left, leg) = (way[leg], left - far, leg + 1);
                else
                    (at, left) = (at + (way[leg] - at) / far * left, 0);
            }
            Hero(world, 0).Position = at;
            world.Step();
            if (tick >= 10 * GameWorld.TicksPerSecond)
                furthest = MathF.Max(furthest, MathF.Max(Vector2.Distance(Hero(world, 1).Position, at), Vector2.Distance(Hero(world, 2).Position, at)));
        }
        Assert.Equal(way.Count, leg);
        Assert.True(furthest <= 70, $"a Grunt fell {furthest:0} m behind on the ridge");
        foreach (var seat in new[] { 1, 2 })
            Assert.True(Vector2.Distance(Hero(world, seat).Position, at) <= 30, $"seat {seat} is {Vector2.Distance(Hero(world, seat).Position, at):0} m behind at the mast");
    }

    // ---- the buried capsule -------------------------------------------------------------------------------------

    /// <summary>The Locator at a place sends out its scanner's pulse; the events of the next second.</summary>
    private static List<GameEvent> Pulse(GameWorld world, Vector2 at)
    {
        Put(world, 0, at);
        world.Step();
        world.Issue(new WiredSpecialCommand(Race.Red));
        var events = new List<GameEvent>();
        for (var i = 0; i < GameWorld.TicksPerSecond; i++)
        {
            world.Step();
            events.AddRange(world.Events);
        }
        // The next pulse ready at once (as the cooldown would have it later).
        world.Wired!.Heroes[world.Story!.Locator].LocateReadyAt = world.Time;
        return events;
    }

    [Fact]
    public void Only_the_scanners_pulse_hears_the_buried_capsule_faintly_from_afar_and_close_by_a_Grunt_digs_out_the_walkers_core()
    {
        var world = Act(checkpoint: 3, salvage: [.. Act1.OldBlueprints]);
        Run(world, 1);
        var run = world.Story!;
        // Nothing marks it, nothing is offered there.
        Assert.DoesNotContain(Act1.CapsuleSpot, run.Field.Spots.Keys);
        // Far off a pulse hears nothing.
        var events = Pulse(world, Act1.Capsule + new Vector2(-Act1.CapsuleFaint - 50, 0));
        Assert.DoesNotContain(events, e => e.Kind == GameEventKind.StoryCue && e.Detail!.StartsWith("capsule"));
        // Within reach of its faint signal: a pale bearing, L-7 hears something, still no spot.
        events = Pulse(world, Act1.Capsule + new Vector2(-Act1.CapsuleFaint + 50, 0));
        Assert.Contains(events, e => e.Kind == GameEventKind.StoryCue && e.Detail == "capsule faint");
        Assert.Contains(events, e => e.Kind == GameEventKind.StoryLine && e.Detail == Act1.CapsuleLines.Faint);
        Assert.DoesNotContain(Act1.CapsuleSpot, run.Field.Spots.Keys);
        // Close by: heard clearly, its spot opens.
        events = Pulse(world, Act1.Capsule + new Vector2(-20, 0));
        Assert.Contains(events, e => e.Kind == GameEventKind.StoryCue && e.Detail == "capsule heard");
        Assert.Contains(events, e => e.Kind == GameEventKind.StoryLine && e.Detail == Act1.CapsuleLines.Heard);
        var spot = run.Field.Spots[Act1.CapsuleSpot];
        Assert.True(spot.NeedsGrunt);
        // A Grunt digs it out: the walker's core; with its blueprint kept already, the walker is the trio's to build one day.
        Put(world, 0, Act1.Capsule + new Vector2(1.5f, 0));
        Put(world, 1, Act1.Capsule + new Vector2(-1.5f, 1));
        events.Clear();
        world.Issue(new StoryUseCommand(Race.Red, StoryField.Target + Act1.CapsuleSpot));
        for (var i = 0; i < (Act1.DigSeconds + 1) * GameWorld.TicksPerSecond; i++)
        {
            world.Step();
            events.AddRange(world.Events);
        }
        world.Issue(new StoryUseCommand(Race.Red, StoryField.Target + Act1.CapsuleSpot, Held: false));
        Run(world, 0.5f);
        events.AddRange(world.Events);
        Assert.Contains(Act1.WalkerCore, run.Salvage);
        Assert.True(Act1.WalkerReady(run));
        Assert.Contains(events, e => e.Kind == GameEventKind.StoryLine && e.Detail == Act1.CapsuleLines.Core);
        Run(world, 0.5f);
        Assert.Contains(run.Director.Fired.Keys, k => k == "walker_ready");
        // Not for the workshop's old Grunts: their cores are the graveyard's.
        Assert.Empty(StoryUses.Unused(run, Act1.Core));

        // Kept, the capsule is done from the start; pulses there hear nothing more.
        var again = Act(checkpoint: 3, salvage: [.. run.Salvage]);
        Run(again, 1);
        events = Pulse(again, Act1.Capsule + new Vector2(-20, 0));
        Assert.DoesNotContain(events, e => e.Kind == GameEventKind.StoryCue && e.Detail!.StartsWith("capsule"));
        Assert.DoesNotContain(Act1.CapsuleSpot, again.Story!.Field.Spots.Keys);
        Assert.DoesNotContain(again.Story.Director.Fired.Keys, k => k == "walker_ready");
    }

    [Fact]
    public void The_walkers_blueprint_without_its_core_sets_the_trio_on_scanning_the_planet_and_the_old_probe_tells_roughly_where()
    {
        var world = Act(checkpoint: 3);
        Run(world, 1);
        var run = world.Story!;
        var events = Hack(world, Act1.ComputerTarget);
        for (var i = 0; i < 6 * GameWorld.TicksPerSecond; i++)
        {
            world.Step();
            events.AddRange(world.Events);
        }
        var lines = events.Where(e => e.Kind == GameEventKind.StoryLine).Select(e => e.Detail).ToList();
        string[] talk = [Act1.CapsuleLines.Missing, Act1.CapsuleLines.BobLocate, Act1.CapsuleLines.WholePlanet, Act1.CapsuleLines.IkeSoBeIt];
        Assert.Equal(talk, lines.Where(talk.Contains));
        Assert.False(Act1.WalkerReady(run));

        // The probe at the canyon's end: its log, kept, says roughly where.
        Put(world, 0, Act1.Probe + new Vector2(1.5f, 0));
        events.Clear();
        world.Issue(new StoryUseCommand(Race.Red, StoryField.Target + Act1.ProbeSpot));
        for (var i = 0; i < (Act1.FragmentSeconds + 1) * GameWorld.TicksPerSecond; i++)
        {
            world.Step();
            events.AddRange(world.Events);
        }
        Assert.Contains(Act1.ProbeLog, run.Salvage);
        Assert.Contains(events, e => e.Kind == GameEventKind.StoryLine && e.Detail == Act1.CapsuleLines.ProbeLog);

        // With the core already kept the computer's blueprint brings the walker at once, and no talk of scanning.
        var found = Act(checkpoint: 3, salvage: [Act1.WalkerCore]);
        Run(found, 1);
        events = Hack(found, Act1.ComputerTarget);
        for (var i = 0; i < 6 * GameWorld.TicksPerSecond; i++)
        {
            found.Step();
            events.AddRange(found.Events);
        }
        Assert.Contains(events, e => e.Kind == GameEventKind.StoryCue && e.Detail == "walker ready");
        Assert.DoesNotContain(events, e => e.Kind == GameEventKind.StoryLine && e.Detail == Act1.CapsuleLines.Missing);
    }

    // ---- the workshop -------------------------------------------------------------------------------------------

    [Fact]
    public void The_workshops_old_Grunts_are_mended_with_a_core_and_BMU_and_hacked_awake_they_follow_as_the_squad()
    {
        var world = Act(checkpoint: 3);
        Run(world, 1);
        var run = world.Story!;
        // Four, switched off in their stands on the mine's floor, drawn as the demo's prototypes; their spots to mend them.
        Assert.Equal(4, Act1.Stands.Count);
        foreach (var each in Act1.Stands)
        {
            var held = Assert.Single(run.Director.Of(world, each.Name));
            Assert.Equal(each.Model, held.ModelAs);
            Assert.Equal(run.Options.Ship, held.Race);
            Assert.True(Vector2.Distance(held.Position, each.At) < 1);
            Assert.Contains(each.Spot, run.Field.Spots.Keys);
            Assert.Null(run.Hacks.Find(each.Name, world.Deck));
        }
        var stand = Act1.Stands[0];

        // Without a core, without a Grunt by, or without the BMU nothing is mended.
        Put(world, 0, stand.Panel);
        Put(world, 1, stand.Panel + new Vector2(0, 5));
        run.Scrap = 40;
        Hold(world, StoryField.Target + stand.Spot, Act1.ProtoMendSeconds + 1);
        Assert.Contains(stand.Spot, run.Field.Spots.Keys);
        run.Salvage.Add(Act1.GraveWrecks[0].Kept);
        Put(world, 1, stand.Panel + new Vector2(0, 30));
        Hold(world, StoryField.Target + stand.Spot, Act1.ProtoMendSeconds + 1);
        Assert.Contains(stand.Spot, run.Field.Spots.Keys);
        Put(world, 1, stand.Panel + new Vector2(0, 5));
        run.Scrap = Act1.ProtoMendBmu - 1;
        Hold(world, StoryField.Target + stand.Spot, Act1.ProtoMendSeconds + 1);
        Assert.Contains(stand.Spot, run.Field.Spots.Keys);

        // With all three: mended, the core used up and the BMU paid, its board to hack; kept mended.
        run.Scrap = 40;
        Hold(world, StoryField.Target + stand.Spot, Act1.ProtoMendSeconds + 1);
        Assert.DoesNotContain(stand.Spot, run.Field.Spots.Keys);
        Assert.Equal(40 - Act1.ProtoMendBmu, run.Scrap, 3);
        Assert.Empty(StoryUses.Unused(run, Act1.Core));
        Assert.Contains(stand.Mended, run.Salvage);
        Assert.Equal((HackKind.Grunt, stand.Panel), run.Hacks.Find(stand.Name, world.Deck));

        // Hacked: a recruit of the squad on the trio's side, with an old Bolter, drawn as its prototype, kept; the workshop is done.
        var events = Hack(world, stand.Name);
        for (var i = 0; i < 2 * GameWorld.TicksPerSecond; i++)
        {
            world.Step();
            events.AddRange(world.Events);
        }
        string[] said = [.. events.Where(e => e.Kind == GameEventKind.StoryLine).Select(e => e.Detail!)];
        Assert.Contains(Act1.Lines.Proto, said);
        Assert.Contains(Act1.Lines.ProtoAnswer, said);
        Assert.Contains(stand.Kept, run.Salvage);
        Assert.Contains(Act1.WorkshopDone, run.Flags);
        Assert.Empty(run.Director.Of(world, stand.Name));
        var woken = Assert.Single(world.Recruits());
        Assert.Equal(run.Options.Race, woken.Race);
        Assert.Equal(stand.Model, woken.ModelAs);
        Assert.Equal("BOLTER", Assert.Single(woken.Weapons).Spec.TypeName);
        Assert.Equal(stand.Kept, world.RecruitOf(woken.Id)!.Kept);
        // Sturdier than the plain Grunt 1 it is: a hero's hit points and armour, and half again for its plating.
        Assert.Equal((54, 45, 54, 45), (woken.MaxHitPoints, woken.MaxArmour, woken.HitPoints, woken.Armour));
        // It follows the Locator.
        Put(world, 0, stand.Panel + new Vector2(-60, 0));
        Run(world, 15);
        Assert.True(Vector2.Distance(woken.Position, Hero(world, 0).Position) < 30, "the woken old Grunt does not follow the Locator");
        Assert.Equal(ToTheWreck, StoryMarks.Objective(run)?.Text);
    }

    [Fact]
    public void Old_Grunts_woken_before_follow_from_a_checkpoint_and_into_act_2_and_one_mended_waits_for_its_hack()
    {
        var (a, b) = (Act1.Stands[0], Act1.Stands[1]);
        var world = Act(checkpoint: 4, salvage: [a.Kept, b.Mended]);
        Run(world, 1);
        var run = world.Story!;
        var woken = Assert.Single(world.Recruits());
        Assert.Equal(a.Model, woken.ModelAs);
        Assert.True(Vector2.Distance(woken.Position, Hero(world, 0).Position) < 20);
        Assert.Equal((54, 45), (woken.MaxHitPoints, woken.MaxArmour));
        Assert.Empty(run.Director.Of(world, a.Name));
        Assert.DoesNotContain(a.Spot, run.Field.Spots.Keys);
        // The mended one stands in its stand, its board to hack.
        Assert.Single(run.Director.Of(world, b.Name));
        Assert.DoesNotContain(b.Spot, run.Field.Spots.Keys);
        Assert.Equal((HackKind.Grunt, b.Panel), run.Hacks.Find(b.Name, world.Deck));
        Assert.Contains(Act1.WorkshopDone, run.Flags);
        // In act 2 the woken one is in the squad too, and one lost stays lost.
        var act2 = Act(checkpoint: 1, salvage: [a.Kept, Act1.Stands[2].Lost], chapter: StoryOptions.Act2);
        Run(act2, 1);
        var later = Assert.Single(act2.Recruits());
        Assert.Equal(a.Model, later.ModelAs);
        Assert.Equal((54, 45), (later.MaxHitPoints, later.MaxArmour));
    }

    [Fact]
    public void An_old_Grunt_of_the_squad_mends_itself_once_nobody_has_hurt_it_for_a_while()
    {
        var world = Act(checkpoint: 3, salvage: [Act1.Stands[0].Kept]);
        Run(world, 1);
        foreach (var foe in world.Machines.Where(m => m.Race != Race.Red).ToList())
            foe.Position = new Vector2(2700, 2700);
        var old = Assert.Single(world.Recruits());
        Assert.Equal(Act1.ProtoSelfMend, world.RecruitOf(old.Id)!.SelfMend);
        // Hurt, it stays as it is for the first seconds, then its hit points come back, and stop at their most.
        old.HitPoints = 20;
        Run(world, GameWorld.SquadMendAfter - 1);
        Assert.Equal(20, old.HitPoints);
        Run(world, 11);
        Assert.InRange(old.HitPoints, 28, 34);
        // Hurt again, it waits again.
        old.HitPoints = 10;
        Run(world, GameWorld.SquadMendAfter - 1);
        Assert.Equal(10, old.HitPoints);
        Run(world, 60);
        Assert.Equal(old.MaxHitPoints, old.HitPoints);
        // A recruit of any other kind does not (act 2's, freed from the hull's clamps).
        Assert.Equal(0, new Recruit("recruit:grunt1@hull_clamp_a").SelfMend);
    }

    [Fact]
    public void A_badly_hurt_old_Grunt_gives_way_and_fights_again_once_it_has_mended()
    {
        var world = Act(checkpoint: 3, salvage: [Act1.Stands[0].Kept]);
        Run(world, 1);
        foreach (var foe in world.Machines.Where(m => m.Race != Race.Red).ToList())
            foe.Position = new Vector2(2700, 2700);
        var old = Assert.Single(world.Recruits());
        var recruit = world.RecruitOf(old.Id)!;
        var full = old.MaxHitPoints + old.Stats.Armour;
        Assert.False(recruit.FallingBack);
        Assert.Equal(DefCon.Low, old.DefCon);
        // Hurt, but not badly: it fights on as it did.
        (old.HitPoints, old.Armour) = (old.MaxHitPoints, (int)(full * GameWorld.SquadFallBackBelow) - old.MaxHitPoints + 2);
        Run(world, 1);
        Assert.False(recruit.FallingBack);
        // Badly hurt, it gives way: it no longer goes at what it sees.
        (old.HitPoints, old.Armour) = (30, 0);
        Run(world, 1);
        Assert.True(recruit.FallingBack);
        Assert.Equal(DefCon.High, old.DefCon);
        // Nothing hurts it any more: its armour grows back, it mends itself, and with most of itself back it fights again.
        var seconds = 0;
        for (; recruit.FallingBack && seconds < 120; seconds++)
            Run(world, 1);
        Assert.False(recruit.FallingBack, "mended, it fights again");
        Assert.True(old.HitPoints + old.Armour >= full * GameWorld.SquadFightAgainFrom);
        Assert.Equal(DefCon.Low, old.DefCon);
        // A recruit that does not mend itself never gives way: it would never come back.
        var world2 = Act(checkpoint: 3, salvage: [Act1.Stands[0].Kept]);
        Run(world2, 1);
        var other = Assert.Single(world2.Recruits());
        world2.RecruitOf(other.Id)!.SelfMend = 0;
        (other.HitPoints, other.Armour) = (5, 0);
        Run(world2, 1);
        Assert.False(world2.RecruitOf(other.Id)!.FallingBack);
    }

    [Fact]
    public void A_lone_old_Grunt_comes_through_a_fight_with_two_roamers_by_giving_way_behind_the_Grunts()
    {
        // The trio and one old Grunt a hundred metres from the plain's two roamers, the Locator well behind (nobody drives
        // it here: it takes no part). Before it gave way the old Grunt went at both and was lost where they both picked it.
        var (came, gaveWay) = (0, 0);
        for (var seed = 1; seed <= 8; seed++)
        {
            var world = Act(checkpoint: 3, seed: seed, salvage: [Act1.Stands[0].Kept]);
            Run(world, 2);
            var run = world.Story!;
            var roamers = run.Director.Of(world, "roam_plain").ToList();
            Assert.Equal(2, roamers.Count);
            var at = roamers[0].Position + new Vector2(-100, 0);
            Put(world, 0, at + new Vector2(-30, 0));
            Put(world, 1, at + new Vector2(-6, 6));
            Put(world, 2, at + new Vector2(-6, -6));
            var old = Assert.Single(world.Recruits());
            old.Position = at + new Vector2(-22, 4);
            old.Path.Clear();
            var locator = Hero(world, 0);
            var fell = false;
            for (var tick = 0; tick < 120 * GameWorld.TicksPerSecond && !roamers.All(r => r.IsDead) && !locator.IsDead; tick++)
            {
                world.Step();
                fell |= world.RecruitOf(old.Id)?.FallingBack ?? false;
            }
            if (world.Recruits().Any())
                came++;
            if (fell)
                gaveWay++;
        }
        Assert.True(came >= 7, $"the old Grunt came through {came} of 8 fights");
        Assert.True(gaveWay >= 1, "in none of the fights was it hurt badly enough to give way");
    }

    [Fact]
    public void The_Grunts_and_the_old_Grunts_keep_up_with_a_Locator_that_sprints_a_long_way()
    {
        var world = Act(checkpoint: 3, salvage: [.. Act1.Stands.Select(stand => stand.Kept)]);
        Run(world, 1);
        var run = world.Story!;
        var start = new Vector2(1300, 1700);
        Put(world, 0, start);
        Put(world, 1, start + new Vector2(-5, 4));
        Put(world, 2, start + new Vector2(-5, -4));
        var recruits = world.Recruits().ToList();
        Assert.Equal(4, recruits.Count);
        for (var i = 0; i < recruits.Count; i++)
        {
            recruits[i].Position = start + new Vector2(-10 - 4 * i, 0);
            recruits[i].Path.Clear();
        }
        foreach (var foe in world.Machines.Where(m => m.Race != Race.Red).ToList())
            foe.Position = new Vector2(2900, 2900);
        var locator = Hero(world, 0);
        locator.Facing = 0;
        var drive = world.StoryDriveOf(locator.Id)!;
        // A minute over the plain eastward, weaving a little, the sprint held as a driver holds it who spares the drive
        // (let go at nine tenths of its heat, held again at three). From the twenty-fifth second on, by when all have set
        // off and fallen in, the Grunts stay within thirty metres and the line's last old Grunt within ninety, and no
        // Grunt's drive heats: heating, they overheated every seven seconds and crawled, and the line drew out over two
        // hundred metres.
        var (hold, furthestGrunt, furthestOld) = (true, 0f, 0f);
        for (var tick = 0; tick < 60 * GameWorld.TicksPerSecond; tick++)
        {
            hold = drive.Heat <= 0.9f && (hold || drive.Heat < 0.3f);
            world.Issue(new DriveCommand(Race.Red, locator.Id, Driving: true, Forward: 1, Turn: tick / (8 * GameWorld.TicksPerSecond) % 2 == 0 ? 0.08f : -0.08f, Sprint: hold));
            world.Step();
            foreach (var seat in new[] { 1, 2 })
            {
                Assert.False(world.StoryDriveOf(Hero(world, seat).Id)!.Blocked, $"seat {seat}'s drive overheated at {tick / GameWorld.TicksPerSecond} s");
                if (tick >= 25 * GameWorld.TicksPerSecond)
                    furthestGrunt = MathF.Max(furthestGrunt, Vector2.Distance(Hero(world, seat).Position, locator.Position));
            }
            if (tick >= 25 * GameWorld.TicksPerSecond)
                furthestOld = MathF.Max(furthestOld, world.Recruits().Max(old => Vector2.Distance(old.Position, locator.Position)));
        }
        Assert.True(Vector2.Distance(locator.Position, start) > 500, $"the Locator went {Vector2.Distance(locator.Position, start):0} m");
        Assert.Equal(4, world.Recruits().Count());
        Assert.True(furthestGrunt <= 30, $"a Grunt fell {furthestGrunt:0} m behind");
        Assert.True(furthestOld <= 90, $"an old Grunt fell {furthestOld:0} m behind");
        // The line begins behind the trio's Grunts, not at the spot behind the Locator the nearer of them keeps to.
        var first = Assert.IsType<FollowOrder>(recruits[0].Order);
        Assert.Contains(first.Target, new[] { Hero(world, 1).Id, Hero(world, 2).Id });
    }

    [Fact]
    public void The_old_Locators_fragment_tells_where_the_workshop_is()
    {
        var world = Act(checkpoint: 3);
        Run(world, 1);
        Put(world, 0, Act1.OldLocator + new Vector2(0, 3));
        world.Issue(new StoryUseCommand(Race.Red, StoryField.Target + Act1.FragmentSpot));
        var lines = new List<string>();
        for (var i = 0; i < 7 * GameWorld.TicksPerSecond; i++)
        {
            world.Step();
            lines.AddRange(world.Events.Where(e => e.Kind == GameEventKind.StoryLine).Select(e => e.Detail!));
        }
        Assert.Contains(Act1.Lines.Fragment, lines);
        Assert.Contains(Act1.Lines.WorkshopOrder, lines);
    }

    // ---- the radio mast ------------------------------------------------------------------------------------------

    /// <summary>The Locator at a hack's target plays its board's own solution until it is won; the world's events meanwhile.</summary>
    private static List<GameEvent> Hack(GameWorld world, string target)
    {
        var events = new List<GameEvent>();
        var run = world.Story!;
        var (_, at) = run.Hacks.Find(target, world.Deck)!.Value;
        Put(world, 0, at + new Vector2(0, 2.5f));
        world.Issue(new StoryHackOpenCommand(Race.Red, target));
        world.Step();
        Assert.Empty(world.Rejected);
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
    public void The_radio_mast_hacked_shows_the_core_restored_at_4_per_cent_and_is_kept()
    {
        var world = Act(checkpoint: 3);
        Run(world, 1);
        var run = world.Story!;
        // A tower's board at the mast's cabinet, on open ground.
        Assert.Equal((HackKind.Tower, Act1.Mast), run.Hacks.Find(Act1.MastTarget, world.Deck));
        Assert.Equal(3, HackSpec.Boards(HackKind.Tower)[0].Targets);
        var events = Hack(world, Act1.MastTarget);
        for (var i = 0; i < 1.5f * GameWorld.TicksPerSecond; i++)
        {
            world.Step();
            events.AddRange(world.Events);
        }
        string[] said = [.. events.Where(e => e.Kind == GameEventKind.StoryLine).Select(e => e.Detail!)];
        Assert.Contains(Act1.Lines.MastNet, said);
        Assert.Contains(Act1.Lines.Restore, said);
        Assert.Contains(Act1.Lines.Backup, said);
        Assert.Contains(events, e => e.Kind == GameEventKind.StoryCue && e.Detail == "kept " + Act1.MastKept);
        Assert.Contains(events, e => e.Kind == GameEventKind.StoryCue && e.Detail == "goal mast");
        Assert.Contains(Act1.MastKept, run.Salvage);
        Assert.Contains(Act1.MastDone, run.Flags);
        Assert.Equal(ToTheWreck, StoryMarks.Objective(run)?.Text);
        Assert.Equal(["Wreck"], StoryMarks.Goals(run).Select(g => g.Name));
        // A lore find: nobody wears it.
        // (The marks of places come upon are no parts either; the hangar asks for chassis and weapons by their kind.)
        Assert.Equal(StoryParts.Free(world, run).Keys.Where(k => k.StartsWith("chassis:") || k.StartsWith("weapon:")),
            StoryParts.Free(world, run).Keys.Where(k => !k.StartsWith("lore:") && !k.StartsWith(Act1.SeenKind)));
    }

    [Fact]
    public void A_mast_hacked_before_is_done_from_the_start_and_not_hacked_again()
    {
        var world = Act(checkpoint: 3, salvage: [Act1.MastKept]);
        var cues = Cues(world, 1.5f);
        var run = world.Story!;
        Assert.Contains(Act1.MastDone, run.Flags);
        Assert.DoesNotContain("goal mast", cues);
        Assert.Null(run.Hacks.Find(Act1.MastTarget, world.Deck));
        Assert.Equal(ToTheWreck, StoryMarks.Objective(run)?.Text);
    }

    // ---- the wreck ------------------------------------------------------------------------------------------------

    [Fact]
    public void The_stern_field_is_reached_from_the_pod_only_down_the_way_and_the_wreck_itself_never()
    {
        var world = Act();
        var nav = world.Nav;
        var start = nav.Cell(Act1.Spawns[0].At);
        var home = nav.Region(start.X, start.Y, false);
        var field = nav.Cell(Act1.FieldMiddle);
        Assert.Equal(home, nav.Region(field.X, field.Y, false));
        // The way shut where it goes through the rim: the field is cut off from the pod.
        var breach = Act1.WayTop + (Act1.WayFoot - Act1.WayTop) * 0.5f;
        var seen = new HashSet<(int, int)> { field };
        var open = new Queue<(int X, int Y)>([field]);
        var reached = false;
        while (open.Count > 0 && !reached)
        {
            var (x, y) = open.Dequeue();
            foreach (var (nx, ny) in new[] { (x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1) })
            {
                if (nx < 0 || ny < 0 || nx >= nav.Width || ny >= nav.Depth || !seen.Add((nx, ny)) || !nav.IsFree(nx, ny, false)
                    || Vector2.Distance(nav.Centre(nx, ny), breach) < 30)
                    continue;
                reached |= (nx, ny) == start;
                open.Enqueue((nx, ny));
            }
        }
        Assert.False(reached, "the stern field is reached from the pod but down the way");
        Assert.True(seen.Count < 2000, $"{seen.Count} cells reached from the field with the way shut");
        // The wreck: its bow, its middle and the stern's hull lie closed.
        foreach (var (name, at) in new[] { ("middle", Act1.Crater), ("bow", new Vector2(2450, 600)), ("stern", new Vector2(2150, 950)), ("hole", Act1.SternHole) })
        {
            var cell = nav.Cell(at);
            Assert.False(nav.IsFree(cell.X, cell.Y, false) && nav.Region(cell.X, cell.Y, false) == home, $"the wreck's {name} is reached");
        }
        Assert.True(Act1.InCrater(Act1.FieldMiddle) && Act1.InCrater(Act1.WayFoot) && !Act1.InCrater(Act1.WayTop));
    }

    [Fact]
    public void The_top_of_the_way_is_checkpoint_4_once()
    {
        var world = Act(checkpoint: 3);
        Run(world, 1);
        var run = world.Story!;
        Put(world, 0, Act1.WayTop);
        var lines = new List<string>();
        var cues = new List<string>();
        for (var i = 0; i < 2.5f * GameWorld.TicksPerSecond; i++)
        {
            world.Step();
            cues.AddRange(world.Events.Where(e => e.Kind == GameEventKind.StoryCue).Select(e => e.Detail!));
            lines.AddRange(world.Events.Where(e => e.Kind == GameEventKind.StoryLine).Select(e => e.Detail!));
        }
        Assert.Equal(4, run.Checkpoint);
        Assert.Contains("rim", cues);
        // Ike looking down: the mast not hacked yet, he only sees who is down there.
        Assert.Contains(Act1.Lines.IkeWreck, lines);
        Assert.DoesNotContain(Act1.Lines.IkeBackup, lines);
        Put(world, 0, Act1.WayTop + new Vector2(0, 60));
        Run(world, 1);
        Put(world, 0, Act1.WayTop);
        Assert.DoesNotContain("rim", Cues(world, 1.5f));
    }

    [Fact]
    public void Checkpoint_4_starts_at_the_rim_with_the_goals_kept_and_the_Grunts_armed_and_the_guards_on_their_rounds()
    {
        string[] kept = [.. Act1.GraveWrecks.Select(w => w.Kept), Act1.Fragment, .. Act1.OldBlueprints, Act1.MastKept];
        var world = Act(checkpoint: 4, salvage: kept);
        var cues = Cues(world, 1.5f);
        var run = world.Story!;
        Assert.DoesNotContain("landing", cues);
        Assert.DoesNotContain("rim", cues);
        Assert.DoesNotContain("goal graveyard", cues);
        Assert.Equal(4, run.Checkpoint);
        Assert.InRange(world.SkyTime, Act1.Morning, Act1.Morning + 5);
        for (var seat = 0; seat < 3; seat++)
            Assert.True(Vector2.Distance(Hero(world, seat).Position, Act1.RimSpawns[seat].At) < 3, $"seat {seat} is not at the rim but at {Hero(world, seat).Position}");
        Assert.Contains(Act1.GraveyardDone, run.Flags);
        Assert.Contains(Act1.MastDone, run.Flags);
        Assert.DoesNotContain(Act1.WreckDone, run.Flags);
        Assert.Equal("Download the Dozer's blueprint in the stern field", StoryMarks.Objective(run)?.Text);
        Assert.Equal(["Wreck"], StoryMarks.Goals(run).Select(g => g.Name));
        // Far from the pod's hangar: each Grunt on Grunt 2 with a Bolter of the pod's stock.
        Assert.Equal("grunt2", Chassis(world, 1));
        Assert.Equal("BOLTER", Assert.Single(Hero(world, 1).Weapons).Spec.TypeName);
        Assert.Equal("BOLTER", Assert.Single(Hero(world, 2).Weapons).Spec.TypeName);
        // The guards on their rounds over the stern field, each with its searchlight on; the field's finds waiting.
        foreach (var guard in Act1.Guards)
        {
            var machine = Assert.Single(run.Director.Of(world, guard.Role));
            Assert.True(Vector2.Distance(machine.Position, Act1.FieldMiddle) < 80, $"{guard.Role} is at {machine.Position}");
            Assert.True(world.StoryWatch(machine).Searchlight);
            Assert.True(world.StoryLampOn(machine.Id));
            Assert.Equal(guard.Round, run.Stealth.RoundOf[machine.Id]);
            Assert.True(Act1.IsGuard(run, machine.Id));
        }
        Assert.All(Act1.SternFinds, f => Assert.Contains(f.Name, run.Field.Spots.Keys));
        // A heavy Grunt 3 among them, by the hole in the stern.
        Assert.Equal(3, Assert.Single(run.Director.Of(world, "guard_hole")).Stats.HardwareLevel);
        // The stern field is stormed, not sneaked: no sneaking's rule in the crater.
        Put(world, 0, Act1.WayFoot);
        Run(world, 1);
        Assert.DoesNotContain(StoryMarks.Stealth, run.Flags);
    }

    /// <summary>The stern field's guards, and every wave out of the stern so far, taken far away (for a test of what else happens there).</summary>
    internal static void ClearTheField(GameWorld world)
    {
        var run = world.Story!;
        foreach (var role in Act1.Guards.Select(g => g.Role).Concat(Act1.Waves.Select(w => w.Role)))
            foreach (var machine in run.Director.Of(world, role).ToList())
                machine.Position = new Vector2(2700, 2700);
    }

    /// <summary>The Locator at the stern's console holds Use until the download begins; the events meanwhile.</summary>
    internal static List<GameEvent> StartDownload(GameWorld world)
    {
        var console = Act1.SternFinds.Single(f => f.Name == Act1.BlueprintSpot);
        Put(world, 0, console.At + new Vector2(1.5f, 0));
        world.Issue(new StoryUseCommand(Race.Red, StoryField.Target + console.Name));
        var events = new List<GameEvent>();
        for (var i = 0; i < (console.Seconds + 0.5f) * GameWorld.TicksPerSecond; i++)
        {
            world.Step();
            events.AddRange(world.Events);
        }
        world.Issue(new StoryUseCommand(Race.Red, StoryField.Target + console.Name, Held: false));
        world.Step();
        events.AddRange(world.Events);
        return events;
    }

    /// <summary>
    /// Seconds of the world with the field kept clear of all that comes for the Locator, and the Locator whole (and kept
    /// where <paramref name="at"/> says, as a player holding it there would); the events meanwhile.
    /// </summary>
    internal static List<GameEvent> HoldTheField(GameWorld world, float seconds, Vector2? at = null)
    {
        var events = new List<GameEvent>();
        for (var i = 0; i < seconds * GameWorld.TicksPerSecond; i++)
        {
            world.Step();
            events.AddRange(world.Events);
            if (i % 10 == 0)
            {
                ClearTheField(world);
                Hero(world, 0).HitPoints = Hero(world, 0).MaxHitPoints;
                if (at is { } here)
                    Put(world, 0, here);
            }
        }
        return events;
    }

    [Fact]
    public void The_download_at_the_stern_runs_only_with_the_Locator_by_the_console_while_waves_come_out_of_the_stern()
    {
        var world = Act(checkpoint: 4);
        Run(world, 1);
        var run = world.Story!;
        ClearTheField(world);
        var events = StartDownload(world);
        // The alarm: the download begun, the first wave out of the stern at once, at the Locator.
        Assert.Contains(Act1.Downloading, run.Flags);
        Assert.Contains(events, e => e.Kind == GameEventKind.StoryCue && e.Detail == "download on");
        Assert.Contains(events, e => e.Kind == GameEventKind.StoryLine && e.Detail == Act1.Lines.Download);
        Assert.DoesNotContain(Act1.Blueprint, run.Salvage);
        events.AddRange(HoldTheField(world, 0.5f));
        Assert.Equal(3, run.Director.Of(world, "wave_alarm").Count());
        Assert.Contains(events, e => e.Kind == GameEventKind.StoryCue && e.Detail == "wave wave_alarm");
        Assert.StartsWith("Stay near the console: download ", StoryMarks.Objective(run)?.Text);
        // Away from the console it waits.
        var console = Act1.SternFinds.Single(f => f.Name == Act1.BlueprintSpot).At;
        Put(world, 0, console + new Vector2(Act1.DownloadReach + 15, 0));
        var before = run.Director.Counters.GetValueOrDefault(Act1.DownloadCount);
        HoldTheField(world, 5);
        Assert.Equal(before, run.Director.Counters.GetValueOrDefault(Act1.DownloadCount));
        // By it, it runs on; twenty seconds in the second wave comes, with Ike's call.
        Put(world, 0, console + new Vector2(3, 0));
        events.AddRange(HoldTheField(world, 18, console + new Vector2(3, 0)));
        Assert.Equal(3, run.Director.Of(world, "wave_late").Count());
        Assert.Contains(events, e => e.Kind == GameEventKind.StoryLine && e.Detail == Act1.Lines.Reinforcements);
        Assert.DoesNotContain(Act1.Blueprint, run.Salvage);
        // Done: the Dozer's blueprint kept, the wreck done, the finale.
        events.AddRange(HoldTheField(world, Act1.DownloadSeconds - 15, console + new Vector2(3, 0)));
        Assert.Contains(Act1.Blueprint, run.Salvage);
        Assert.Contains(events, e => e.Kind == GameEventKind.StoryCue && e.Detail == "blueprint dozer1");
        Assert.Contains(events, e => e.Kind == GameEventKind.StoryLine && e.Detail == Act1.Lines.Blueprint);
        HoldTheField(world, 1);
        Assert.DoesNotContain(Act1.Downloading, run.Flags);
        Assert.Contains(Act1.WreckDone, run.Flags);
        Assert.Equal("To the crater's rim", StoryMarks.Objective(run)?.Text);
    }

    [Fact]
    public void With_the_radio_mast_hacked_the_first_wave_does_not_hear_the_alarm()
    {
        var world = Act(checkpoint: 4, salvage: [Act1.MastKept]);
        Run(world, 1);
        var run = world.Story!;
        ClearTheField(world);
        var events = StartDownload(world);
        events.AddRange(HoldTheField(world, 2));
        Assert.Contains(events, e => e.Kind == GameEventKind.StoryLine && e.Detail == Act1.Lines.Jammed);
        Assert.Empty(run.Director.Of(world, "wave_alarm"));
        HoldTheField(world, 20);
        Assert.Equal(3, run.Director.Of(world, "wave_late").Count());
    }

    [Fact]
    public void At_the_top_of_the_way_without_old_Grunts_L7_says_the_field_is_too_much_for_three()
    {
        foreach (var woken in new[] { false, true })
        {
            var world = Act(checkpoint: 3, salvage: woken ? [Act1.Stands[0].Kept] : []);
            Run(world, 1);
            Put(world, 0, Act1.WayTop);
            var lines = new List<string>();
            for (var i = 0; i < 4 * GameWorld.TicksPerSecond; i++)
            {
                world.Step();
                lines.AddRange(world.Events.Where(e => e.Kind == GameEventKind.StoryLine).Select(e => e.Detail!));
            }
            Assert.Contains(Act1.Lines.IkeWreck, lines);
            Assert.Equal(!woken, lines.Contains(Act1.Lines.TooMany));
        }
    }

    [Fact]
    public void Unseen_at_the_rim_the_guards_keep_to_their_rounds_and_one_drawn_off_comes_back()
    {
        var world = Act(checkpoint: 4);
        Run(world, 1);
        var run = world.Story!;
        Run(world, 20);
        Assert.Null(run.Ending);
        foreach (var guard in Act1.Guards)
        {
            var machine = run.Director.Of(world, guard.Role).First();
            Assert.True(Vector2.Distance(machine.Position, Act1.FieldMiddle) < 90, $"{guard.Role} wandered to {machine.Position}");
            Assert.True(world.StorySeekerOf(machine.Id) is not { Suspicion: >= 1 });
        }
        // One sent hunting far up the way gives up and goes back to its round.
        var far = run.Director.Of(world, Act1.Guards[1].Role).First();
        far.Position = new Vector2(2500, 1400);
        world.StoryLure(far.Position + new Vector2(0, 20), 2, "test");
        Assert.IsType<SearchOrder>(far.Order);
        Run(world, 2);
        Assert.IsType<PatrolOrder>(far.Order);
        Assert.Equal(0, world.StorySeekerOf(far.Id)!.Suspicion, 1);
    }

    [Fact]
    public void The_stern_fields_finds_are_kept_and_the_Dozers_blueprint_downloaded_finishes_the_wreck()
    {
        var world = Act(checkpoint: 4);
        Run(world, 1);
        var run = world.Story!;
        ClearTheField(world);
        var events = new List<GameEvent>();
        foreach (var find in Act1.SternFinds.Where(f => f.Name != Act1.BlueprintSpot))
        {
            Put(world, 0, find.At + new Vector2(1.5f, 0));
            world.Issue(new StoryUseCommand(Race.Red, StoryField.Target + find.Name));
            events.AddRange(HoldTheField(world, find.Seconds + 0.5f));
            world.Issue(new StoryUseCommand(Race.Red, StoryField.Target + find.Name, Held: false));
            HoldTheField(world, 0.5f);
            Assert.Contains(find.Kept, run.Salvage);
        }
        events.AddRange(StartDownload(world));
        events.AddRange(HoldTheField(world, Act1.DownloadSeconds + 2, Act1.SternFinds[0].At + new Vector2(1.5f, 0)));
        Assert.Contains(Act1.Blueprint, run.Salvage);
        Assert.Contains(events, e => e.Kind == GameEventKind.StoryCue && e.Detail == "kept " + Act1.Blueprint);
        Assert.Contains(Act1.WreckDone, run.Flags);
        // The parts are the hangar's: a Grunt 3 chassis and an electric charge (the blueprint is worn by nobody).
        var owned = StoryParts.Owned(run);
        Assert.Equal(1, owned[StoryParts.Chassis("grunt3")]);
        Assert.Equal(1, owned[StoryParts.Weapon("ELECTRIC_CHARGE")]);
        Assert.Equal("weapon:ELECTRIC_CHARGE@stern_charge", Act1.SternFinds[1].Kept);
        Assert.Equal(Act1.Blueprint, Act1.SternFinds[0].Kept);

        // Kept, they are not offered again.
        var again = Act(checkpoint: 4, salvage: [.. run.Salvage]);
        Run(again, 1);
        Assert.DoesNotContain(again.Story!.Field.Spots.Keys, n => Act1.SternFinds.Any(f => f.Name == n));
        Assert.Contains(Act1.WreckDone, again.Story.Flags);
    }

    [Fact]
    public void Down_the_way_the_wrecks_mark_points_at_the_blueprint()
    {
        var world = Act(checkpoint: 4);
        Run(world, 1);
        var run = world.Story!;
        Assert.Equal($"{Act1.WayTop.X:0},{Act1.WayTop.Y:0}", StoryMarks.Goals(run).Single(g => g.Name == "Wreck").Place);
        Put(world, 0, Act1.WayFoot);
        Run(world, 1.5f);
        var blueprint = Act1.SternFinds[0].At;
        Assert.Equal($"{blueprint.X:0},{blueprint.Y:0}", StoryMarks.Goals(run).Single(g => g.Name == "Wreck").Place);
    }

    private static readonly string[] AllGoals = [.. Act1.GraveWrecks.Select(w => w.Kept), Act1.Fragment, Act1.MastKept, Act1.Blueprint];

    [Fact]
    public void With_the_blueprint_kept_the_finale_comes_from_either_checkpoint()
    {
        foreach (var checkpoint in new[] { 3, 4 })
        {
            var world = Act(checkpoint: checkpoint, salvage: AllGoals);
            Run(world, 1);
            var run = world.Story!;
            Assert.Equal("To the crater's rim", StoryMarks.Objective(run)?.Text);
            Assert.Equal($"{Act1.RimView.X:0},{Act1.RimView.Y:0}", StoryMarks.Objective(run)?.Place);
            Assert.Null(run.Ending);
        }
        // All but the blueprint: not yet.
        var two = Act(checkpoint: 4, salvage: [.. AllGoals.Where(k => k != Act1.Blueprint)]);
        Run(two, 2);
        Assert.NotEqual("To the crater's rim", StoryMarks.Objective(two.Story!)?.Text);
        Assert.Null(two.Story!.Ending);
    }

    // ---- the finale -----------------------------------------------------------------------------------------------

    [Fact]
    public void At_the_finale_the_restore_shows_for_everyone_and_L7_speaks_of_it_as_he_knows_it()
    {
        // With the mast's log he has seen the 4 % and says it runs faster; without it the console's bar is the first he sees of it.
        var table = File.ReadAllText(Path.Combine(RepoPaths.OriginalDataFolder(), "..", "..", "game", "assets", "story", "prologue.lines.json"));
        foreach (var (salvage, said, unsaid) in new[]
                 {
                     (AllGoals, Act1.Lines.Rim, Act1.Lines.RimFirst),
                     (AllGoals.Where(k => k != Act1.MastKept).ToArray(), Act1.Lines.RimFirst, Act1.Lines.Rim),
                 })
        {
            var world = Act(checkpoint: 4, salvage: salvage);
            var lines = new List<string>();
            for (var i = 0; i < GameWorld.TicksPerSecond; i++)
            {
                world.Step();
                lines.AddRange(world.Events.Where(e => e.Kind == GameEventKind.StoryLine).Select(e => e.Detail!));
            }
            Assert.Contains(Act1.Lines.RestoreRim, lines);
            Assert.Contains(said, lines);
            Assert.DoesNotContain(unsaid, lines);
            Assert.Contains('"' + said + '"', table);
        }
        Assert.True(Act1.CoreRestoreRim > Act1.CoreRestore);
    }

    [Fact]
    public void The_finale_sends_the_trio_to_the_rim_and_on_into_act_2_with_no_film()
    {
        var world = Act(checkpoint: 4, salvage: AllGoals);
        var run = world.Story!;
        var lines = new List<string>();
        var cues = new List<string>();
        void Watch(float seconds)
        {
            for (var i = 0; i < seconds * GameWorld.TicksPerSecond; i++)
            {
                world.Step();
                cues.AddRange(world.Events.Where(e => e.Kind == GameEventKind.StoryCue).Select(e => e.Detail!));
                lines.AddRange(world.Events.Where(e => e.Kind == GameEventKind.StoryLine).Select(e => e.Detail!));
            }
        }
        Watch(1);
        Assert.Contains("finale", cues);
        Assert.Contains(Act1.Lines.Rim, lines);
        // Near is not there: the act goes on only from the rim.
        Put(world, 0, Act1.RimView + new Vector2(0, Act1.RimViewReach + 12));
        Watch(2);
        Assert.Null(run.Travel);
        Put(world, 0, Act1.RimView);
        Watch(1);
        Assert.Contains("rim view", cues);
        Assert.Null(StoryMarks.Objective(run));
        Assert.Null(run.Travel);
        Watch(Act1.RimLookSeconds);
        // On into act 2 from its start, the chapter not ended: no film, no card.
        Assert.Equal((StoryOptions.Act2, 0, (string?)null), run.Travel);
        Assert.Null(run.Ending);
        Assert.DoesNotContain(cues, c => c.StartsWith("cutscene", StringComparison.Ordinal));
    }

    [Fact]
    public void The_rims_place_is_reached_from_the_pod_out_of_the_crater_and_sees_the_camp_and_the_bow()
    {
        var world = Act();
        var nav = world.Nav;
        var start = nav.Cell(Act1.Spawns[0].At);
        var home = nav.Region(start.X, start.Y, false);
        var free = 0;
        // Its place and the ground round it within reach: free, and reached from the pod.
        for (var a = 0; a < 16; a++)
        {
            var at = Act1.RimView + (Act1.RimViewReach - 4) * new Vector2(MathF.Cos(a * MathF.Tau / 16), MathF.Sin(a * MathF.Tau / 16));
            var c = nav.Cell(at);
            free += nav.IsFree(c.X, c.Y, false) && nav.Region(c.X, c.Y, false) == home ? 1 : 0;
        }
        var cell = nav.Cell(Act1.RimView);
        Assert.True(nav.IsFree(cell.X, cell.Y, false) && nav.Region(cell.X, cell.Y, false) == home, "the rim's place is cut off");
        Assert.True(free >= 6, $"only {free} of 16 points round the rim's place are reached");
        // Out of the crater (no sneaking there) and further from the stern field than its guards go.
        Assert.False(Act1.InCrater(Act1.RimView));
        Assert.True(Vector2.Distance(Act1.RimView, Act1.FieldMiddle) > Act1.GuardLeash);
        // From it nothing of the rim stands between the eye and the camp on the crater's floor, or the bow's top.
        var heights = Path.Combine(RepoPaths.OriginalDataFolder(), "..", "..", "data", "planets", "wrackoede", "heights.bin");
        var ground = Machines.Sim.Navigation.TerrainHeights.FromExport(File.ReadAllBytes(heights));
        var eye = new Vector3(Act1.RimView.X, Act1.RimView.Y, ground.At(Act1.RimView) + 3);
        Assert.True(eye.Z > 25, $"the rim's place lies {eye.Z - 3:0} m high, not on the crest");
        foreach (var (name, target) in new[] { ("the camp", new Vector3(2430, 975, ground.At(new Vector2(2430, 975)) + 4)), ("the bow", new Vector3(Act1.BowTop.X, Act1.BowTop.Y, 56)) })
        {
            for (var i = 1; i < 200; i++)
            {
                var p = Vector3.Lerp(eye, target, i / 200f);
                Assert.True(p.Z > ground.At(new Vector2(p.X, p.Y)) + 1, $"the rim hides {name} at {p.X:0},{p.Y:0}");
            }
        }
    }

    // ---- what the trio brings, and the roamers -------------------------------------------------------------------

    [Fact]
    public void The_trio_brings_its_prologue_Bolters_and_sprints_from_the_start()
    {
        foreach (var checkpoint in new[] { 0, 2, 3, 4 })
        {
            var world = Act(checkpoint);
            Run(world, 0.5f);
            Assert.True(world.StorySprintFree, $"the limiter holds at checkpoint {checkpoint}");
            // The Locator too: its own Bolter from the armoury's rack.
            for (var seat = 0; seat < 3; seat++)
                Assert.Equal("BOLTER", Assert.Single(Hero(world, seat).Weapons).Spec.TypeName);
        }
        var act2 = Act(chapter: StoryOptions.Act2);
        Run(act2, 0.5f);
        Assert.True(act2.StorySprintFree);
        Assert.Equal("BOLTER", Assert.Single(Hero(act2, 0).Weapons).Spec.TypeName);
        Assert.Equal("BOLTER", Assert.Single(Hero(act2, 1).Weapons).Spec.TypeName);
    }

    [Fact]
    public void The_roamers_come_with_the_morning_keep_to_their_rounds_and_hunt_the_trio_seen()
    {
        var night = Act(checkpoint: 2);
        Run(night, 2);
        Assert.All(Act1.Roamers, r => Assert.Empty(night.Story!.Director.Of(night, r.Role)));

        var world = Act(checkpoint: 3);
        Run(world, 1);
        var run = world.Story!;
        Assert.Contains(StoryMarks.Daylight, run.Flags);
        foreach (var roamer in Act1.Roamers)
            Assert.NotEmpty(run.Director.Of(world, roamer.Role));
        Run(world, 20);
        foreach (var roamer in Act1.Roamers)
        {
            foreach (var machine in run.Director.Of(world, roamer.Role))
            {
                Assert.True(Vector2.Distance(machine.Position, Act1.RoundMiddle(roamer)) < Act1.RoamReach(roamer), $"{roamer.Role} wandered to {machine.Position}");
                Assert.IsType<PatrolOrder>(machine.Order);
            }
        }
        // The Locator before the mast's roamer is seen by day and hunted.
        var mast = run.Director.Of(world, "roam_mast").First();
        Put(world, 0, mast.Position + new Vector2(MathF.Cos(mast.Facing), MathF.Sin(mast.Facing)) * 25);
        var fired = false;
        for (var i = 0; i < 4 * GameWorld.TicksPerSecond; i++)
        {
            world.Step();
            fired |= mast.Weapons.Any(w => w.Reload > 0);
        }
        Assert.Equal(Hero(world, 0).Id, world.StorySeekerOf(mast.Id)!.Quarry);
        // It fights back, its hits whole: a roamer at its round's end was sent home each second and never fired.
        Assert.True(fired, "the mast's roamer never fired at the Locator");
        Assert.Equal(Act1.RoamHarm, world.StorySeekerOf(mast.Id)!.Harm);
        // Drawn far off its round it gives up and goes back.
        mast.Position = Act1.RoundMiddle(Act1.Roamers[2]) + new Vector2(-Act1.RoamReach(Act1.Roamers[2]) - 30, 0);
        Put(world, 0, Act1.Pod);
        Run(world, 2);
        Assert.IsType<PatrolOrder>(mast.Order);
    }

    [Fact]
    public void The_groups_of_roamers_drive_their_rounds_in_a_column()
    {
        var world = Act(checkpoint: 3);
        Run(world, 1);
        var run = world.Story!;
        var start = Act1.Roamers.ToDictionary(r => r.Role, r => run.Director.Of(world, r.Role).Select(m => m.Position).ToList());
        Run(world, 12);
        foreach (var roamer in Act1.Roamers)
        {
            var machines = run.Director.Of(world, roamer.Role).ToList();
            Assert.True(machines.Count >= 2, $"{roamer.Role} has {machines.Count}");
            // Set down at one place they jammed at the first waypoint and never left it.
            for (var i = 0; i < machines.Count; i++)
                Assert.True(Vector2.Distance(machines[i].Position, start[roamer.Role][i]) > 20, $"{roamer.Role} {i} stuck at {machines[i].Position}");
        }
    }

    [Fact]
    public void The_trios_Bolters_jam_now_and_then_in_the_crash_planets_sand()
    {
        var world = Act(checkpoint: 3);
        Run(world, 1);
        var run = world.Story!;
        // A minute's fight with the plain's roamers, everyone kept whole so it goes on.
        var foes = run.Director.Of(world, "roam_plain").ToList();
        for (var seat = 0; seat < 3; seat++)
            Put(world, seat, foes[0].Position + new Vector2(seat * 4 - 4, 30));
        var (jams, shots) = (0, 0);
        for (var i = 0; i < 60 * GameWorld.TicksPerSecond; i++)
        {
            foreach (var machine in foes.Concat(run.Seats.Select(s => world.HeroOf(s)!)))
                machine.HitPoints = machine.MaxHitPoints;
            world.Step();
            jams += world.Events.Count(e => e.Kind == GameEventKind.StoryCue && e.Detail?.StartsWith("jam ", StringComparison.Ordinal) == true);
            shots += run.Seats.Select(s => world.HeroOf(s)!).Count(h => h.Weapons.Any(w => w.Reload > w.Spec.ReloadTime - GameWorld.Dt / 2));
        }
        Assert.True(shots > 20, $"the trio opened fire {shots} times");
        // About one burst in twelve.
        Assert.InRange(jams, 1, shots / 4);
    }
}
