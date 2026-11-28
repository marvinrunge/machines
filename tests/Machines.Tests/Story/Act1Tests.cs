using System.Numerics;
using Machines.Import.Model;
using Machines.Sim;
using Machines.Sim.Story;
using Machines.Sim.World;

namespace Machines.Tests.Story;

/// <summary>
/// Act 1's first two scenes (Machines.Sim.Story.Act1) on the crash planet, with no deck: the trio starts in the dark pod in
/// the night's storm with Bob broken; put together, out of the pod's door, the three cells taken from the debris while the
/// Schlepper crawls by ear, and put in at the pod's back its power comes back. The Schlepper grabs a Grunt (downed) or the
/// Locator (lost). With the power back the pod's hangar opens at its console and the Grunts are fitted out (StoryParts).
/// Then the morning (checkpoint 3): the open middle's three goals, and the graveyard with its old Bolters, old chassis and
/// the old Locator's fragment.
/// </summary>
public class Act1Tests
{
    private static readonly Lazy<GameData> DataLoader = new(() => GameData.Load(RepoPaths.OriginalDataFolder()));

    private static GameData Data => DataLoader.Value;

    private static GameWorld Act(int checkpoint = 0, int seed = 5, IReadOnlyList<string>? salvage = null, string chapter = StoryOptions.Act1) =>
        MatchSetup.Create(Data, chapter, StoryOptions.PlanetOf(chapter),
            new Dictionary<Race, Controller> { [Race.Red] = Controller.Player, [Race.Blue] = Controller.Ai }, seed,
            new MatchOptions { Story = new StoryOptions { Chapter = chapter, Checkpoint = checkpoint, Salvage = salvage ?? [] }, FogOfWar = false });

    private static void Run(GameWorld world, float seconds)
    {
        for (var i = 0; i < seconds * GameWorld.TicksPerSecond; i++)
            world.Step();
    }

    private static Machine Hero(GameWorld world, int seat) => world.HeroOf(world.Story!.Seats[seat])!;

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
        Run(world, 1);
        var run = world.Story!;

        Assert.Null(world.Deck);
        Assert.Equal("wrackoede", world.Planet.Name);
        for (var seat = 0; seat < 3; seat++)
            Assert.True(Vector2.Distance(Hero(world, seat).Position, Act1.Spawns[seat].At) < 3 && Act1.InPod(Hero(world, seat).Position), $"seat {seat} not at its spawn in the pod");
        Assert.Equal(Act1.Midnight, world.HeldHour);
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
        Assert.Single(run.Director.Of(world, Act1.SchlepperRole));
        Assert.Equal(3, Act1.Cells.Count(c => run.Field.Spots.ContainsKey(c.Name)));
        Assert.StartsWith("Find the power cells in the debris (0/3)", StoryMarks.Objective(run)?.Text);
    }

    [Fact]
    public void The_cells_put_into_the_pod_bring_its_power_back_and_end_the_night()
    {
        var world = Act(checkpoint: 1);
        Run(world, 1);
        var run = world.Story!;
        // The Schlepper kept far off for this test.
        foreach (var schlepper in run.Director.Of(world, Act1.SchlepperRole))
            schlepper.Position = new Vector2(1500, 1500);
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
        Assert.Empty(run.Director.Of(world, Act1.SchlepperRole));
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
        Assert.Null(StoryMarks.Objective(run)?.Text);
        Assert.Null(run.Ending);
        // Five seconds on the view fades to black, and in the black the morning comes: checkpoint 3, the act goes on.
        cues = Cues(world, Act1.FittedSeconds + 0.5f);
        Assert.Contains("dawn", cues);
        Assert.Equal(2, run.Checkpoint);
        cues = Cues(world, Act1.DawnSeconds + 1.5f);
        Assert.Contains("morning", cues);
        Assert.Equal(3, run.Checkpoint);
        Assert.Null(run.Ending);
        AssertMorning(world);
        // The refit kept: the Grunts go out on their Grunt 2 chassis.
        Assert.Equal("grunt2", Chassis(world, 1));
        Assert.Equal("grunt2", Chassis(world, 2));
    }

    /// <summary>The morning as checkpoint 3 has it, however it was reached.</summary>
    private static void AssertMorning(GameWorld world)
    {
        var run = world.Story!;
        Assert.Equal(Act1.Morning, world.HeldHour);
        Assert.True(world.Darkness < 0.5f, $"the morning is {world.Darkness} dark");
        Assert.DoesNotContain(Act1.Storm, run.Flags);
        Assert.DoesNotContain(StoryMarks.Stealth, run.Flags);
        Assert.Empty(run.Director.Of(world, Act1.SchlepperRole));
        Assert.DoesNotContain(world.Machines, m => m.Spec.TypeName == "CONSTRUCTOR BEHEMOTH");
        for (var seat = 0; seat < 3; seat++)
        {
            var at = Hero(world, seat).Position;
            Assert.False(Act1.InPod(at), $"seat {seat} is still in the pod");
            Assert.True(Vector2.Distance(at, Act1.DoorOutside) < 12, $"seat {seat} is not before the pod's door but at {at}");
        }
        Assert.Contains(Act1.PodPower, run.Flags);
        Assert.Contains(Act1.HangarOn, run.Flags);
        Assert.Contains(Act1.HangarSpot, run.Field.Spots.Keys);
        Assert.Equal("Explore: the graveyard, the radio mast, the wreck (0/3)", StoryMarks.Objective(run)?.Text);
        Assert.Equal(["Graveyard", "Radio mast", "Wreck"], StoryMarks.Goals(run).Select(g => g.Name));
    }

    [Fact]
    public void The_night_played_through_ends_in_the_morning_without_the_Schlepper()
    {
        var world = Act(checkpoint: 1);
        Run(world, 1);
        var run = world.Story!;
        Assert.Single(run.Director.Of(world, Act1.SchlepperRole));
        foreach (var schlepper in run.Director.Of(world, Act1.SchlepperRole))
            schlepper.Position = new Vector2(1500, 2400);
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
        Run(world, Act1.FittedSeconds + Act1.DawnSeconds + 2);
        Assert.Equal(3, run.Checkpoint);
        AssertMorning(world);
    }

    [Fact]
    public void Checkpoint_3_is_the_morning_before_the_pod_with_its_hangar_open()
    {
        var world = Act(checkpoint: 3);
        var cues = Cues(world, 1);
        var run = world.Story!;
        Assert.DoesNotContain("landing", cues);
        Assert.DoesNotContain("dawn", cues);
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

    [Fact]
    public void Each_goal_done_counts_and_only_all_three_bring_the_finale()
    {
        var world = Act(checkpoint: 3);
        Run(world, 1);
        var run = world.Story!;
        run.Flags.Add(Act1.MastDone);
        Run(world, 1.5f);
        Assert.Equal("Explore: the graveyard, the radio mast, the wreck (1/3)", StoryMarks.Objective(run)?.Text);
        Assert.Equal(["Graveyard", "Wreck"], StoryMarks.Goals(run).Select(g => g.Name));
        run.Flags.Add(Act1.WreckDone);
        Run(world, 1.5f);
        Assert.Equal("Explore: the graveyard, the radio mast, the wreck (2/3)", StoryMarks.Objective(run)?.Text);
        Assert.Equal(["Graveyard"], StoryMarks.Goals(run).Select(g => g.Name));
        Assert.Equal($"{Act1.GraveyardMiddle.X:0},{Act1.GraveyardMiddle.Y:0}", StoryMarks.Goals(run)[0].Place);
        Run(world, 5);
        Assert.Null(run.Ending);
        // The graveyard done (its finds kept, as its spots keep them): the third, and the finale.
        run.Flags.Remove(Act1.WreckDone);
        run.Salvage.Add(Act1.Fragment);
        foreach (var wreck in Act1.GraveWrecks.Where(w => w.Bolter))
            run.Salvage.Add(wreck.Kept);
        Run(world, 1);
        Assert.Contains(Act1.GraveyardDone, run.Flags);
        Assert.Null(run.Ending);
        run.Flags.Add(Act1.WreckDone);
        Run(world, 0.5f);
        Assert.Equal(StoryEnding.Escaped, run.Ending);
    }

    [Fact]
    public void The_graveyards_wrecks_give_two_old_Bolters_and_old_chassis_and_its_Locator_a_fragment()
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

        // On the plain the graveyard's mark points at the nearest find left.
        Put(world, 0, Act1.GraveWrecks[0].At + new Vector2(0, 30));
        Run(world, 1.5f);
        Assert.Equal($"{Act1.GraveWrecks[0].At.X:0},{Act1.GraveWrecks[0].At.Y:0}", StoryMarks.Goals(run)[0].Place);

        foreach (var wreck in Act1.GraveWrecks.Where(w => w.Bolter))
            Take(wreck.Name, wreck.At, Act1.StripSeconds);
        Assert.Equal(2, StoryParts.Owned(run)[StoryParts.Weapon("BOLTER")]);
        Assert.Contains(events, e => e.Kind == GameEventKind.StoryCue && e.Detail == "kept " + Act1.GraveWrecks[0].Kept);
        // The weapons alone do not finish the graveyard: its old Locator is still to be read.
        Assert.DoesNotContain(Act1.GraveyardDone, run.Flags);
        Take(Act1.FragmentSpot, Act1.OldLocator, Act1.FragmentSeconds);
        Assert.Contains(events, e => e.Kind == GameEventKind.StoryLine && e.Detail == Act1.Lines.Fragment);
        Assert.Contains(Act1.Fragment, run.Salvage);
        Run(world, 0.5f);
        Assert.Contains(Act1.GraveyardDone, run.Flags);
        Assert.Equal("Explore: the graveyard, the radio mast, the wreck (1/3)", StoryMarks.Objective(run)?.Text);
        foreach (var wreck in Act1.GraveWrecks.Where(w => !w.Bolter))
            Take(wreck.Name, wreck.At, Act1.StripSeconds);
        Assert.Equal(2, StoryParts.Owned(run)[StoryParts.Chassis(Act1.OldChassis)]);

        // Back in the pod's hangar: a Bolter for each Grunt, Ike on Grunt 2's left, Bob on the old Grunt's right.
        for (var seat = 0; seat < 3; seat++)
            Put(world, seat, Act1.Console + new Vector2(1.5f + seat * 3, 0));
        world.Issue(Refit(world, 1, "grunt2", left: "BOLTER"));
        world.Issue(new StoryRefitCommand(Race.Red, run.Seats[2], Act1.OldChassis, Right: "BOLTER"));
        Run(world, 0.5f);
        Assert.Empty(world.Rejected);
        Assert.Equal("grunt2", Chassis(world, 1));
        Assert.Equal(Act1.OldChassis, Chassis(world, 2));
        Assert.Equal("BOLTER", Assert.Single(Hero(world, 1).Weapons).Spec.TypeName);
        Assert.Equal("BOLTER", Assert.Single(Hero(world, 2).Weapons).Spec.TypeName);
        // Two there are, and both are worn.
        Assert.DoesNotContain(StoryParts.Weapon("BOLTER"), StoryParts.Free(world, run).Keys);
        // The old Grunt: Grunt 1's body, tougher and slower.
        var old = Machines.Sim.Survival.HeroBuild.Resolve(Data, world.Wired!.Heroes[run.Seats[2]].Loadout);
        var grunt1 = Machines.Sim.Survival.HeroBuild.Resolve(Data, world.Wired.Heroes[run.Seats[1]].Loadout.OnChassis(new Machines.Sim.Survival.WiredItem(-5, Machines.Sim.Survival.WiredKind.Chassis, "grunt1")));
        Assert.Equal("AGGRESSOR GRUNT", old.Spec.TypeName);
        Assert.Equal(1, old.Chassis.Level);
        Assert.True(old.Stats.HitPoints > grunt1.Stats.HitPoints, $"the old Grunt has {old.Stats.HitPoints} hit points, Grunt 1 {grunt1.Stats.HitPoints}");
        Assert.True(old.Stats.Speed < grunt1.Stats.Speed, $"the old Grunt runs {old.Stats.Speed}, Grunt 1 {grunt1.Stats.Speed}");
        // No shop or list of Wired's has it.
        Assert.DoesNotContain(Machines.Sim.Survival.WiredCatalogue.Chassis, c => c.Id == Act1.OldChassis);
    }

    [Fact]
    public void The_graveyards_finds_kept_are_not_offered_again()
    {
        var kept = Act1.GraveWrecks.Select(w => w.Kept).Append(Act1.Fragment).ToList();
        var world = Act(checkpoint: 3, salvage: kept);
        Run(world, 1.5f);
        var run = world.Story!;
        Assert.DoesNotContain(run.Field.Spots.Keys, Act1.IsGraveSpot);
        Assert.Contains(Act1.GraveyardDone, run.Flags);
        Assert.Equal(2, StoryParts.Owned(run)[StoryParts.Weapon("BOLTER")]);
        Assert.Equal("Explore: the graveyard, the radio mast, the wreck (1/3)", StoryMarks.Objective(run)?.Text);
        // Kept by their wrecks: the same find is kept once.
        Assert.Equal("weapon:BOLTER", StoryParts.Plain(Act1.GraveWrecks[0].Kept));
        Assert.Equal(kept.Count, run.Salvage.Count);
    }

    [Fact]
    public void A_refit_takes_only_what_the_trio_owns_and_only_in_the_pod()
    {
        var world = HangarOpen(salvage: [StoryParts.Weapon("ELECTRIC_CHARGE")]);
        var run = world.Story!;
        Assert.Contains(StoryParts.Weapon("ELECTRIC_CHARGE"), run.Salvage);
        // The pod has two Grunt 2 chassis and no third, and nothing else but what the story kept.
        Assert.Equal(2, StoryParts.Owned(run)[StoryParts.Chassis("grunt2")]);
        Assert.Equal("the trio has none of that", world.WhyNotStoryRefit(run.Locator, Refit(world, 1, "grunt3")));
        Assert.Equal("the trio has none of that", world.WhyNotStoryRefit(run.Locator, Refit(world, 1, "grunt2", left: "BOLTER")));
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
    public void The_Schlepper_is_a_blind_unkillable_seeker_that_grabs_Grunts_and_the_Locator()
    {
        var world = Act(checkpoint: 1);
        Run(world, 1);
        var run = world.Story!;
        var schlepper = Assert.Single(run.Director.Of(world, Act1.SchlepperRole));
        Assert.Equal("CONSTRUCTOR BEHEMOTH", schlepper.Spec.TypeName);
        var eyes = world.StoryWatch(schlepper);
        Assert.True(eyes.Searchlight);
        Assert.True(eyes.Unkillable);
        Assert.False(world.StoryLampOn(schlepper.Id));
        Assert.True(world.StoryStalks(schlepper));

        // He grabs Ike: Ike lies downed.
        Put(world, 1, schlepper.Position + new Vector2(4, 0));
        Run(world, 0.5f);
        Assert.Contains(StoryMarks.Down(run.Seats[1]), run.Flags);
        Assert.Null(run.Ending);

        // He grabs the Locator: the night starts again from its checkpoint.
        Put(world, 0, schlepper.Position + new Vector2(0, 4));
        Run(world, 0.5f);
        Assert.Equal(StoryEnding.LocatorLost, run.Ending);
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
            .Concat(Act1.RoundPlaces.Select(p => ("round " + p, new Vector2(float.Parse(p.Split(',')[0]), float.Parse(p.Split(',')[1])))))
            .Concat(Act1.MorningSpawns.Select(s => ("morning", s.At)))
            .Concat(Act1.GraveWrecks.Select(w => (w.Name, w.At))).Append(("old Locator", Act1.OldLocator))
            .Append(("graveyard", Act1.GraveyardMiddle)).Append(("ramp foot", Act1.RampFoot)).Append(("ramp top", Act1.RampTop)).Append(("radio mast", Act1.Mast));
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
    }
}
