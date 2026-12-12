using System.Numerics;
using Machines.Game;
using Machines.Import.Model;
using Machines.Sim;
using Machines.Sim.Story;
using Machines.Sim.World;

namespace Machines.Tests.Story;

/// <summary>
/// Act 2's first stage (Machines.Sim.Story.Act2) on act 1's crash planet and scenario: the morning after the crater's rim at
/// the pod, the radio's word of the torn-off hull, the hull lying on the plain open only at its break (checkpoint 1), the
/// clamps of its bay hacked free into recruits (StorySquad) that follow the Locator and take its orders, the survivors'
/// team coming to update the rest, the factory's blueprint in the bay's console, and the way back to the pod with the squad
/// (checkpoint 2), where section 2 begins (Act2BaseTests).
/// </summary>
public class Act2Tests
{
    private static readonly Lazy<GameData> DataLoader = new(() => GameData.Load(RepoPaths.OriginalDataFolder()));

    private static GameData Data => DataLoader.Value;

    /// <summary>What act 1 hands on when played through: the graveyard's Bolters and fragment, the mast's log, the Dozer's blueprint.</summary>
    private static readonly string[] FromAct1 =
        ["weapon:BOLTER@grave_bolter_a", "weapon:BOLTER@grave_bolter_b", Act1.Fragment, Act1.MastKept, Act1.Blueprint];

    private static GameWorld Act(int checkpoint = 0, int seed = 5, IReadOnlyList<string>? salvage = null) =>
        MatchSetup.Create(Data, StoryOptions.ScenarioOf(StoryOptions.Act2), StoryOptions.PlanetOf(StoryOptions.Act2),
            new Dictionary<Race, Controller> { [Race.Red] = Controller.Player, [Race.Blue] = Controller.Ai }, seed,
            new MatchOptions { Story = new StoryOptions { Chapter = StoryOptions.Act2, Checkpoint = checkpoint, Salvage = salvage ?? FromAct1 }, FogOfWar = false });

    private static void Run(GameWorld world, float seconds)
    {
        for (var i = 0; i < seconds * GameWorld.TicksPerSecond; i++)
            world.Step();
    }

    private static (List<string> Cues, List<string> Lines) Watch(GameWorld world, float seconds)
    {
        var (cues, lines) = (new List<string>(), new List<string>());
        for (var i = 0; i < seconds * GameWorld.TicksPerSecond; i++)
        {
            world.Step();
            cues.AddRange(world.Events.Where(e => e.Kind == GameEventKind.StoryCue).Select(e => e.Detail!));
            lines.AddRange(world.Events.Where(e => e.Kind == GameEventKind.StoryLine).Select(e => e.Detail!));
        }
        return (cues, lines);
    }

    private static Machine Hero(GameWorld world, int seat) => world.HeroOf(world.Story!.Seats[seat])!;

    private static void Put(GameWorld world, int seat, Vector2 at)
    {
        var hero = Hero(world, seat);
        hero.Position = at;
        hero.Path.Clear();
    }

    private static string Chassis(GameWorld world, int seat) => world.Wired!.Heroes[world.Story!.Seats[seat]].Loadout.Chassis.Catalogue;

    /// <summary>The Locator at a clamp's panel plays its board's own solution until it is won; the cues and lines meanwhile.</summary>
    private static (List<string> Cues, List<string> Lines) Hack(GameWorld world, string target)
    {
        var (cues, lines) = (new List<string>(), new List<string>());
        var run = world.Story!;
        var (_, at) = run.Hacks.Find(target, world.Deck)!.Value;
        // Before the panel, on the bay's side of it.
        Put(world, 0, at + new Vector2(0, at.Y < Act2.Hull.Y ? 2.5f : -2.5f));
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
            cues.AddRange(world.Events.Where(e => e.Kind == GameEventKind.StoryCue).Select(e => e.Detail!));
            lines.AddRange(world.Events.Where(e => e.Kind == GameEventKind.StoryLine).Select(e => e.Detail!));
        }
        Assert.Contains(target, run.Hacks.Done);
        var (more, said) = Watch(world, 0.2f);
        return ([.. cues, .. more], [.. lines, .. said]);
    }

    private static (List<string> Cues, List<string> Lines) Hold(GameWorld world, string target, float seconds)
    {
        world.Issue(new StoryUseCommand(Race.Red, target));
        var watched = Watch(world, seconds);
        world.Issue(new StoryUseCommand(Race.Red, target, Held: false));
        var (cues, lines) = Watch(world, 0.2f);
        return ([.. watched.Cues, .. cues], [.. watched.Lines, .. lines]);
    }

    // ---- the morning ------------------------------------------------------------------------------------------

    [Fact]
    public void The_act_starts_the_morning_after_at_the_pod_with_its_hangar_open_and_the_camp_grown()
    {
        var world = Act();
        Run(world, 1);
        var run = world.Story!;
        Assert.Null(world.Deck);
        Assert.Equal("wrackoede", world.Planet.Name);
        Assert.Equal(Act2.Morning, world.HeldHour);
        Assert.Contains(StoryMarks.Daylight, run.Flags);
        Assert.DoesNotContain(StoryMarks.Stealth, run.Flags);
        Assert.DoesNotContain(Act1.Storm, run.Flags);
        // The pod as act 1 left it: its power on, its hangar open at its console; the trio before its door.
        Assert.Contains(Act1.PodPower, run.Flags);
        Assert.Contains(Act1.HangarOn, run.Flags);
        Assert.Contains(Act1.HangarSpot, run.Field.Spots.Keys);
        for (var seat = 0; seat < 3; seat++)
            Assert.True(Vector2.Distance(Hero(world, seat).Position, Act2.PodSpawns[seat].At) < 3, $"seat {seat} is at {Hero(world, seat).Position}");
        // Bob and Ike on Grunt 2, each with an old Bolter the story kept.
        Assert.Equal("grunt2", Chassis(world, 1));
        Assert.Equal("grunt2", Chassis(world, 2));
        Assert.Equal("BOLTER", Assert.Single(Hero(world, 1).Weapons).Spec.TypeName);
        Assert.Equal("BOLTER", Assert.Single(Hero(world, 2).Weapons).Spec.TypeName);
        // The camp round the wreck fully grown; no Schlepper, no guards.
        Assert.Equal(3, Act1.CampStage(run));
        Assert.Empty(run.Director.Cast);
        Assert.DoesNotContain(world.Machines, m => !m.IsDead && m.Race == Race.Blue && !run.Squad.Hangs(m.Id));
        // Act 1's kept finds are there, the blueprint among them.
        Assert.Contains(Act1.Blueprint, run.Salvage);
    }

    [Theory]
    [InlineData(0)]
    [InlineData(2)]
    public void The_pods_console_opens_the_hangar_each_time_it_is_used(int checkpoint)
    {
        // Play test 2026-12-12 (A2-02): the console chirped once and was gone, the hangar never opened.
        var world = Act(checkpoint);
        Run(world, 1);
        Put(world, 0, Act1.Console);
        for (var use = 1; use <= 2; use++)
        {
            var (cues, _) = Hold(world, StoryField.Target + Act1.HangarSpot, Act1.ConsoleSeconds + 0.5f);
            Assert.Empty(world.Rejected);
            Assert.True(cues.Contains("hangar"), $"use {use} from checkpoint {checkpoint} sent {string.Join(", ", cues)}");
            Assert.Contains(Act1.HangarSpot, world.Story!.Field.Spots.Keys);
            Assert.DoesNotContain(StoryMarks.Done(Act1.HangarSpot), world.Story!.Flags);
        }
    }

    [Fact]
    public void The_radio_tells_of_the_torn_off_hull_and_the_objective_points_at_its_break()
    {
        var world = Act();
        var (cues, lines) = Watch(world, 3);
        var run = world.Story!;
        Assert.Contains(Act2.Lines.Radio, lines);
        Assert.Contains("act2 morning", cues);
        Assert.DoesNotContain("landing", cues);
        var objective = StoryMarks.Objective(run);
        Assert.Equal("To the torn-off hull", objective?.Text);
        Assert.Equal(Act2.BreakOutside, StoryMarks.Locate(null, objective?.Place));
        // The line is the table's, text only, with its German.
        var table = File.ReadAllText(Path.Combine(RepoPaths.OriginalDataFolder(), "..", "..", "game", "assets", "story", "prologue.lines.json"));
        var voice = File.ReadAllText(Path.Combine(RepoPaths.OriginalDataFolder(), "..", "..", "tools", "voice", "lines.json"));
        var po = File.ReadAllText(Path.Combine(RepoPaths.OriginalDataFolder(), "..", "..", "game", "lang", "de.po"));
        foreach (var id in new[] { Act2.Lines.Radio, Act2.Lines.IkeHull, Act2.Lines.Recruit, Act2.Lines.BobTeam, Act2.Lines.Updated, Act2.Lines.Blueprint, Act2.Lines.Back })
        {
            Assert.Contains($"\"{id}\"", table);
            Assert.Contains($"\"{id}\"", voice);
        }
        Assert.Contains("msgid \"To the torn-off hull\"", po);
    }

    [Fact]
    public void Without_the_masts_log_L7_speaks_of_what_he_saw_at_the_rim_and_not_of_the_radio()
    {
        var world = Act(salvage: [.. FromAct1.Where(k => k != Act1.MastKept)]);
        var (_, lines) = Watch(world, 3);
        Assert.Contains(Act2.Lines.Seen, lines);
        Assert.DoesNotContain(Act2.Lines.Radio, lines);
        Assert.Equal("To the torn-off hull", StoryMarks.Objective(world.Story!)?.Text);
        var table = File.ReadAllText(Path.Combine(RepoPaths.OriginalDataFolder(), "..", "..", "game", "assets", "story", "prologue.lines.json"));
        Assert.Contains('"' + Act2.Lines.Seen + '"', table);
    }

    // ---- the hull -----------------------------------------------------------------------------------------------

    [Fact]
    public void The_hull_lies_on_the_plain_outside_the_crater_and_is_entered_only_at_its_break()
    {
        var world = Act();
        var nav = world.Nav;
        var start = nav.Cell(Act2.PodSpawns[0].At);
        var home = nav.Region(start.X, start.Y, false);
        Assert.NotEqual(0, home);
        // Outside the crater, off the graveyard's plain, the mast's mesa and the way down.
        Assert.False(Act1.InCrater(Act2.Hull));
        Assert.False(Act1.InGraveyard(Act2.Hull, 1.2f));
        Assert.True(Vector2.Distance(Act2.Hull, Act1.MastTower) > 500 && Vector2.Distance(Act2.Hull, Act1.WayTop) > 400 && Vector2.Distance(Act2.Hull, Act1.RampFoot) > 500);
        // Every place of the stage free ground, reached from the pod.
        var places = Act2.PodSpawns.Select(s => ("pod", s.At)).Concat(Act2.BreakSpawns.Select(s => ("break spawn", s.At)))
            .Append(("before the break", Act2.BreakOutside)).Append(("the break", Act2.Break)).Append(("the bay", Act2.Hull)).Append(("console", Act2.Console - new Vector2(3, 0)))
            .Concat(Act2.Clamps.Select(c => (c.Name, c.Terminal))).Concat(Act2.TeamFrom.Select(p => ("team", p)));
        Assert.All(places, place =>
        {
            var cell = nav.Cell(place.Item2);
            Assert.True(nav.IsFree(cell.X, cell.Y, false), $"{place.Item1} is blocked");
            Assert.True(nav.Region(cell.X, cell.Y, false) == home, $"{place.Item1} is cut off");
        });
        // Its walls hold all round but at the break: shut it, and the bay is cut off from the pod.
        foreach (var wall in new[] { new Vector2(1872, 1830), new Vector2(1872, 1858), new Vector2(1898, 1844), new Vector2(1846, 1834), new Vector2(1846, 1854) })
        {
            var cell = nav.Cell(wall);
            Assert.False(nav.IsFree(cell.X, cell.Y, false), $"the hull's wall at {wall} is open");
        }
        var bay = nav.Cell(Act2.Hull);
        var seen = new HashSet<(int, int)> { bay };
        var open = new Queue<(int X, int Y)>([bay]);
        while (open.Count > 0)
        {
            var (x, y) = open.Dequeue();
            foreach (var (nx, ny) in new[] { (x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1) })
            {
                if (nx < 0 || ny < 0 || nx >= nav.Width || ny >= nav.Depth || !nav.IsFree(nx, ny, false) || Vector2.Distance(nav.Centre(nx, ny), Act2.Break) < 9
                    || !seen.Add((nx, ny)))
                    continue;
                open.Enqueue((nx, ny));
            }
        }
        Assert.True(seen.All(c => Act2.InHull(nav.Centre(c.Item1, c.Item2))), "the bay has a way out but the break");
        Assert.True(seen.Count >= 60, $"only {seen.Count} cells of bay");
        // The bay's floor lies level (the planet levels it, wrackoede.py's HULL_BOX).
        var heights = Path.Combine(RepoPaths.OriginalDataFolder(), "..", "..", "data", "planets", "wrackoede", "heights.bin");
        var ground = Machines.Sim.Navigation.TerrainHeights.FromExport(File.ReadAllBytes(heights));
        var floor = ground.At(Act2.Hull);
        foreach (var at in new[] { Act2.BayMin, Act2.BayMax, Act2.Break, Act2.Console, new Vector2(Act2.BayMin.X, Act2.BayMax.Y) })
            Assert.True(MathF.Abs(ground.At(at) - floor) < 0.1f, $"the bay's floor at {at} is {ground.At(at) - floor:0.00} m off");
    }

    [Fact]
    public void The_break_is_checkpoint_1_once_with_Ikes_remark()
    {
        var world = Act();
        Run(world, 1);
        var run = world.Story!;
        Put(world, 0, Act2.BreakOutside + new Vector2(-12, 0));
        var (cues, lines) = Watch(world, 3);
        Assert.Equal(1, run.Checkpoint);
        Assert.Contains("hull break", cues);
        Assert.Contains(Act2.Lines.IkeHull, lines);
        Assert.StartsWith("Free the machines in their clamps (0/4)", StoryMarks.Objective(run)?.Text);
        Put(world, 0, Act2.BreakOutside + new Vector2(-80, 0));
        Run(world, 1);
        Put(world, 0, Act2.BreakOutside);
        Assert.DoesNotContain("hull break", Watch(world, 1.5f).Cues);
    }

    // ---- the recruits -----------------------------------------------------------------------------------------

    [Fact]
    public void Each_clamp_hacked_frees_a_recruit_of_the_trios_race_that_is_no_seat()
    {
        var world = Act(checkpoint: 1);
        Run(world, 1);
        var run = world.Story!;
        Assert.Equal(1, run.Checkpoint);
        // Four machines hang switched off in their clamps, the ship's, unhurt by anything; each a Grunt's board.
        Assert.Equal(Act2.Clamps.Select(c => c.Name), run.Squad.Hanging.Keys);
        foreach (var clamp in Act2.Clamps)
        {
            var hung = world.Find<Machine>(run.Squad.Hanging[clamp.Name])!;
            Assert.Equal(Race.Blue, hung.Race);
            Assert.True(world.StoryInert(hung));
            Assert.Empty(hung.Weapons);
            Assert.Equal(HackKind.Grunt, run.Hacks.Find(clamp.Name, null)!.Value.Kind);
            Assert.True(Act2.InBay(clamp.At) && Act2.InBay(clamp.Terminal));
        }
        var clampA = Act2.Clamps[0];
        var (cues, lines) = Hack(world, clampA.Name);
        var recruit = Assert.Single(world.Recruits());
        Assert.Equal(Race.Red, recruit.Race);
        Assert.Equal("AGGRESSOR GRUNT", recruit.Spec.TypeName);
        Assert.NotEmpty(recruit.Weapons);
        Assert.True(Vector2.Distance(recruit.Position, clampA.At) < 4);
        // Not a seat: the trio is still three, and nobody plays it.
        Assert.Equal(3, run.Seats.Count);
        Assert.DoesNotContain(run.Seats, s => world.HeroOf(s)?.Id == recruit.Id);
        Assert.False(recruit.DrivenByPlayer);
        Assert.False(world.StoryInert(recruit));
        Assert.Contains(clampA.Kept, run.Salvage);
        Assert.Equal("recruit:grunt1@hull_clamp_a", clampA.Kept);
        Assert.Equal("grunt1", world.RecruitOf(recruit.Id)!.Kind);
        Assert.DoesNotContain(clampA.Name, run.Squad.Hanging.Keys);
        Assert.DoesNotContain(clampA.Name, run.Hacks.Registered.Keys);
        Assert.Contains(Act2.Lines.Recruit, lines);
        Assert.Contains("hint squad", cues);
        Assert.StartsWith("Free the machines in their clamps (1/4)", StoryMarks.Objective(run)?.Text);
        // The Reaper at the back is the prize.
        Hack(world, Act2.Clamps[3].Name);
        Run(world, 0.5f);
        Assert.Contains(world.Recruits(), r => r.Spec.TypeName == "AGGRESSOR ASSASSIN");
    }

    [Fact]
    public void Recruits_follow_hold_where_told_and_attack_the_target()
    {
        // Two recruits kept, the other two clamps' machines lost: no clamp is left for the survivors to come for.
        string[] squad = [.. FromAct1, .. Act2.Clamps.Take(2).Select(c => c.Kept), .. Act2.Clamps.Skip(2).Select(c => c.Lost)];
        var world = Act(checkpoint: 1, salvage: squad);
        Run(world, 1);
        var run = world.Story!;
        Assert.Equal(2, world.Recruits().Count());
        Assert.Empty(run.Squad.Hanging);
        // Following: out of the bay after the Locator, which walks off 60 m west of the break.
        var away = Act2.BreakOutside + new Vector2(-60, 0);
        Put(world, 0, away);
        Run(world, 30);
        Assert.All(world.Recruits(), r => Assert.True(Vector2.Distance(r.Position, away) < 22, $"a recruit is {Vector2.Distance(r.Position, away):0} m behind"));
        // Told to wait: each holds where it stands as the Locator goes on.
        world.Issue(new StoryOrderCommand(Race.Red, CompanionOrder.Wait, away));
        Run(world, 0.5f);
        Assert.Empty(world.Rejected);
        var held = world.Recruits().ToDictionary(r => r.Id, r => r.Position);
        Put(world, 0, away + new Vector2(-50, 30));
        Run(world, 10);
        Assert.All(world.Recruits(), r => Assert.True(Vector2.Distance(r.Position, held[r.Id]) < 4, $"a recruit left its place by {Vector2.Distance(r.Position, held[r.Id]):0} m"));
        Assert.All(world.Recruits(), r => Assert.Equal(CompanionOrder.Wait, world.RecruitOf(r.Id)!.Order));
        // Follow again: they come.
        world.Issue(new StoryOrderCommand(Race.Red, CompanionOrder.Follow, default));
        Run(world, 35);
        Assert.All(world.Recruits(), r => Assert.True(Vector2.Distance(r.Position, Hero(world, 0).Position) < 25, $"a recruit is {Vector2.Distance(r.Position, Hero(world, 0).Position):0} m off"));
        // Attack: a machine of the ship's set down 40 m off; the recruits go for it (the Grunts keep their order).
        var target = world.AddMachine(Race.Blue, Hero(world, 0).Position + new Vector2(-40, 0), "AGGRESSOR", "GRUNT", 1, "R_BOLTER");
        world.StoryWatch(target).Blind = true;
        world.Issue(new StoryOrderCommand(Race.Red, CompanionOrder.Attack, target.Position, Target: target.Id));
        Run(world, 0.5f);
        Assert.Empty(world.Rejected);
        Assert.All(world.Recruits(), r => Assert.Equal(CompanionOrder.Attack, world.RecruitOf(r.Id)!.Order));
        Assert.All(world.Recruits(), r => Assert.IsType<AttackOrder>(r.Order));
        Assert.Equal(CompanionOrder.Follow, run.Crew.Of(run.Seats[1]).Order);
        for (var i = 0; i < 40 * GameWorld.TicksPerSecond && !target.IsDead; i++)
            world.Step();
        Assert.True(target.IsDead, "the recruits did not bring their target down");
        Run(world, 1);
        Assert.All(world.Recruits(), r => Assert.Equal(CompanionOrder.Follow, world.RecruitOf(r.Id)!.Order));
        // Nothing to attack in the sight: refused.
        world.Issue(new StoryOrderCommand(Race.Red, CompanionOrder.Attack, default, Target: Hero(world, 1).Id));
        world.Step();
        Assert.NotEmpty(world.Rejected);
    }

    // ---- the survivors ----------------------------------------------------------------------------------------

    [Fact]
    public void With_the_first_recruit_the_survivors_come_and_update_a_clamp_they_stand_at()
    {
        var world = Act(checkpoint: 1);
        Run(world, 1);
        var run = world.Story!;
        Assert.Empty(run.Director.Of(world, Act2.TeamRole));
        Run(world, 10);
        Assert.Empty(run.Director.Of(world, Act2.TeamRole));
        var (cues, lines) = Hack(world, Act2.Clamps[0].Name);
        var (more, said) = Watch(world, Act2.TeamAfter + 1);
        cues.AddRange(more);
        lines.AddRange(said);
        var team = run.Director.Of(world, Act2.TeamRole).ToList();
        Assert.Equal(3, team.Count);
        Assert.All(team, m => Assert.Equal(Race.Blue, m.Race));
        Assert.Contains(Act2.Lines.BobTeam, lines);
        Assert.Contains("survivors", cues);
        // On their way to the clamps, through the break.
        Assert.All(team, m => Assert.IsType<MoveOrder>(m.Order));
        // The trio out of their way (far off, unseen): they reach the clamps and update the nearest ones.
        Put(world, 0, new Vector2(1500, 2100));
        Put(world, 1, new Vector2(1505, 2100));
        Put(world, 2, new Vector2(1495, 2100));
        foreach (var recruit in world.Recruits())
            recruit.Position = new Vector2(1500, 2110);
        world.Issue(new StoryOrderCommand(Race.Red, CompanionOrder.Wait, default));
        var watched = new List<string>();
        for (var i = 0; i < 120 * GameWorld.TicksPerSecond && run.Squad.Updated.Count == 0; i++)
        {
            world.Step();
            watched.AddRange(world.Events.Where(e => e.Kind == GameEventKind.StoryCue).Select(e => e.Detail!));
        }
        var updated = Assert.Single(run.Squad.Updated);
        Assert.Contains($"update on {updated}", watched);
        Assert.Contains($"updated {updated}", watched);
        var clamp = Act2.ClampOf(updated)!;
        Assert.DoesNotContain(updated, run.Squad.Hanging.Keys);
        Assert.DoesNotContain(updated, run.Hacks.Registered.Keys);
        Assert.DoesNotContain(clamp.Kept, run.Salvage);
        // Its machine is the ship's now, armed, and no longer inert.
        var hostile = Assert.Single(run.Director.Of(world, Act2.UpdatedRole));
        Assert.Equal(Race.Blue, hostile.Race);
        Assert.NotEmpty(hostile.Weapons);
        Assert.False(world.StoryInert(hostile));
        Assert.True(Vector2.Distance(hostile.Position, clamp.At) < 3);
        // The objective counts what is left to free.
        Run(world, 1.5f);
        Assert.StartsWith("Free the machines in their clamps (1/3)", StoryMarks.Objective(run)?.Text);
        // A clamp left alone keeps its machine: its update starts again only with one standing by.
        Assert.True(run.Squad.Hanging.Count >= 1);
    }

    [Fact]
    public void The_squad_fights_the_survivors_at_fair_strength()
    {
        var world = Act(checkpoint: 1);
        Run(world, 1);
        var run = world.Story!;
        Hack(world, Act2.Clamps[0].Name);
        Hack(world, Act2.Clamps[1].Name);
        // The trio and its two recruits hold inside the break as the team comes on, the Locator behind them.
        Put(world, 0, Act2.Break + new Vector2(14, 0));
        Put(world, 1, Act2.Break + new Vector2(6, -5));
        Put(world, 2, Act2.Break + new Vector2(6, 5));
        world.Issue(new StoryOrderCommand(Race.Red, CompanionOrder.Wait, default));
        Run(world, Act2.TeamAfter + 1);
        var team = run.Director.Of(world, Act2.TeamRole).ToList();
        Assert.Equal(3, team.Count);
        // They come in by the break (not stuck at the walls for good) and fight; the squad holds and wins.
        for (var i = 0; i < 120 * GameWorld.TicksPerSecond && run.Director.Of(world, Act2.TeamRole).Any() && run.Ending is null; i++)
            world.Step();
        Assert.Null(run.Ending);
        Assert.Empty(run.Director.Of(world, Act2.TeamRole));
        Assert.True(Hero(world, 0).HitPoints > 0);
    }

    // ---- the blueprint and the way back ---------------------------------------------------------------------------

    [Fact]
    public void The_factorys_blueprint_is_kept_and_not_offered_again()
    {
        var world = Act(checkpoint: 1);
        Run(world, 1);
        var run = world.Story!;
        Assert.Contains(Act2.BlueprintSpot, run.Field.Spots.Keys);
        Assert.True(Act2.InBay(Act2.Console));
        Put(world, 0, Act2.Console - new Vector2(3, 0));
        world.Issue(new StoryUseCommand(Race.Red, StoryField.Target + Act2.BlueprintSpot));
        var (cues, lines) = Watch(world, Act2.BlueprintSeconds + 0.5f);
        world.Issue(new StoryUseCommand(Race.Red, StoryField.Target + Act2.BlueprintSpot, Held: false));
        Assert.Contains(Act2.Blueprint, run.Salvage);
        Assert.Equal("blueprint:factory1", Act2.Blueprint);
        Assert.Contains("kept " + Act2.Blueprint, cues);
        Assert.Contains("blueprint factory1", cues);
        Assert.Contains(Act2.Lines.Blueprint, lines);
        Assert.DoesNotContain(Act2.BlueprintSpot, run.Field.Spots.Keys);

        // Played again with it kept: the console offers nothing, and nothing is said.
        var again = Act(checkpoint: 1, salvage: [.. run.Salvage]);
        var (againCues, againLines) = Watch(again, 2);
        Assert.DoesNotContain(Act2.BlueprintSpot, again.Story!.Field.Spots.Keys);
        Assert.DoesNotContain("blueprint factory1", againCues);
        Assert.DoesNotContain(Act2.Lines.Blueprint, againLines);
    }

    [Fact]
    public void The_bay_done_sends_the_squad_back_to_the_pod_where_checkpoint_2_begins_the_base()
    {
        var world = Act(checkpoint: 1);
        Run(world, 1);
        var run = world.Story!;
        foreach (var clamp in Act2.Clamps)
            Hack(world, clamp.Name);
        Put(world, 0, Act2.Console - new Vector2(3, 0));
        var (cues, lines) = Hold(world, StoryField.Target + Act2.BlueprintSpot, Act2.BlueprintSeconds + 0.3f);
        Assert.Contains(Act2.BayDone, run.Flags);
        Assert.Contains("bay done", cues);
        Assert.Contains(Act2.Lines.Back, lines);
        Assert.Equal("Back to the pod with the squad", StoryMarks.Objective(run)?.Text);
        Assert.Equal(4, world.Recruits().Count());
        // The Locator at the pod alone is not enough: the squad must be with it.
        Put(world, 0, Act1.DoorOutside);
        Run(world, 1);
        Assert.Equal(1, run.Checkpoint);
        foreach (var (recruit, i) in world.Recruits().Select((r, i) => (r, i)))
            recruit.Position = Act1.DoorOutside + new Vector2(-12 + 6 * i, -10);
        var (home, _) = Watch(world, 1);
        Assert.Equal(2, run.Checkpoint);
        Assert.Contains("act2 pod", home);
        // Section 2 begins there, with the Dozer to build (Act2BaseTests): the act goes on.
        Assert.Equal("Build a Dozer at the pod's fabricator", StoryMarks.Objective(run)?.Text);
        Run(world, Act2.StageEnd + 0.5f);
        Assert.Null(run.Ending);
    }

    // ---- checkpoints --------------------------------------------------------------------------------------------

    [Fact]
    public void Recruits_are_kept_across_checkpoints_and_one_destroyed_stays_lost()
    {
        var world = Act(checkpoint: 1);
        Run(world, 1);
        var run = world.Story!;
        Hack(world, Act2.Clamps[0].Name);
        Hack(world, Act2.Clamps[2].Name);
        Run(world, 0.5f);
        // Again from checkpoint 1 with what the story kept: the two recruits stand with the trio, their clamps empty.
        var again = Act(checkpoint: 1, salvage: [.. run.Salvage]);
        Run(again, 1);
        var squad = again.Story!.Squad;
        Assert.Equal(2, again.Recruits().Count());
        Assert.Equal(["grunt1", "grunt2"], again.Recruits().Select(r => again.RecruitOf(r.Id)!.Kind).Order());
        Assert.All(again.Recruits(), r => Assert.True(Vector2.Distance(r.Position, Act2.BreakSpawns[0].At) < 25, $"a kept recruit stands at {r.Position}"));
        Assert.Equal([Act2.Clamps[1].Name, Act2.Clamps[3].Name], squad.Hanging.Keys);
        // From checkpoint 2, at the pod.
        var home = Act(checkpoint: 2, salvage: [.. run.Salvage]);
        Run(home, 1);
        Assert.Equal(2, home.Recruits().Count());
        Assert.All(home.Recruits(), r => Assert.True(Vector2.Distance(r.Position, Act2.PodSpawns[0].At) < 25));
        // One destroyed: lost for good, its clamp empty for the next time too.
        var fallen = again.Recruits().First(r => again.RecruitOf(r.Id)!.Kind == "grunt1");
        var cues = new List<string>();
        again.Damage(fallen, fallen.HitPoints + fallen.Armour + 1000, null);
        for (var i = 0; i < 2 * GameWorld.TicksPerSecond; i++)
        {
            again.Step();
            cues.AddRange(again.Events.Where(e => e.Kind == GameEventKind.StoryCue).Select(e => e.Detail!));
        }
        Assert.Single(again.Recruits());
        Assert.DoesNotContain(Act2.Clamps[0].Kept, again.Story!.Salvage);
        Assert.Contains(Act2.Clamps[0].Lost, again.Story!.Salvage);
        Assert.Contains("lost " + Act2.Clamps[0].Kept, cues);
        Assert.Contains("kept " + Act2.Clamps[0].Lost, cues);
        var after = Act(checkpoint: 1, salvage: [.. again.Story!.Salvage]);
        Run(after, 1);
        Assert.Single(after.Recruits());
        Assert.DoesNotContain(Act2.Clamps[0].Name, after.Story!.Squad.Hanging.Keys);
    }

    [Fact]
    public void Each_checkpoint_sets_the_act_up()
    {
        // 0: the morning before the pod's door, the bay's clamps all holding their machines.
        var start = Act(checkpoint: 0);
        Run(start, 1);
        Assert.Equal(0, start.Story!.Checkpoint);
        Assert.True(Vector2.Distance(Hero(start, 0).Position, Act2.PodSpawns[0].At) < 3);
        Assert.Equal(4, start.Story.Squad.Hanging.Count);
        Assert.Equal("To the torn-off hull", StoryMarks.Objective(start.Story)?.Text);
        // 1: before the break, the bay's objective at once.
        var hull = Act(checkpoint: 1);
        var (cues, lines) = Watch(hull, 1.5f);
        Assert.Equal(1, hull.Story!.Checkpoint);
        for (var seat = 0; seat < 3; seat++)
            Assert.True(Vector2.Distance(Hero(hull, seat).Position, Act2.BreakSpawns[seat].At) < 3, $"seat {seat} is at {Hero(hull, seat).Position}");
        Assert.DoesNotContain(Act2.Lines.Radio, lines);
        Assert.DoesNotContain("hull break", cues);
        Assert.StartsWith("Free the machines", StoryMarks.Objective(hull.Story)?.Text);
        Assert.Equal("grunt2", Chassis(hull, 1));
        // 2: back at the pod with the squad and the bay done; the base begins (3 and 4: Act2BaseTests).
        string[] done = [.. FromAct1, Act2.Blueprint, .. Act2.Clamps.Take(2).Select(c => c.Kept), .. Act2.Clamps.Skip(2).Select(c => c.Lost)];
        var pod = Act(checkpoint: 2, salvage: done);
        Run(pod, 1);
        Assert.Equal(2, pod.Story!.Checkpoint);
        Assert.True(Vector2.Distance(Hero(pod, 0).Position, Act2.PodSpawns[0].At) < 3);
        Assert.Equal(2, pod.Recruits().Count());
        Assert.Empty(pod.Story.Squad.Hanging);
        Run(pod, Act2.StageEnd);
        Assert.Null(pod.Story.Ending);
        Assert.Contains(Act2.DozerSpot, pod.Story.Field.Spots.Keys);
    }

    [Fact]
    public void The_stage_plays_the_same_on_every_peer()
    {
        static ulong Play()
        {
            var world = Act(checkpoint: 1, seed: 9);
            Run(world, 1);
            Hack(world, Act2.Clamps[0].Name);
            world.Issue(new StoryOrderCommand(Race.Red, CompanionOrder.Wait, default));
            Run(world, 12);
            world.Issue(new StoryOrderCommand(Race.Red, CompanionOrder.Follow, default));
            Run(world, 8);
            return world.Checksum();
        }

        Assert.Equal(Play(), Play());
    }

    [Fact]
    public void Act_1s_card_leads_on_into_act_2_on_the_same_planet_and_scenario()
    {
        var progress = new StoryProgress();
        progress.Finished(StoryOptions.Prologue);
        progress.Finished(StoryOptions.Act1);
        Assert.Equal((StoryOptions.Act2, 0), progress.Next);
        var options = progress.Options(StoryOptions.Act2, 0);
        Assert.Equal(StoryOptions.Act2, options.Chapter);
        Assert.Equal(StoryOptions.Act1, StoryOptions.ScenarioOf(StoryOptions.Act2));
        Assert.Equal("wrackoede", StoryOptions.PlanetOf(StoryOptions.Act2));
        Assert.Equal("Act 2 follows: Continue on the Story page.", StoryProgress.Completion(StoryOptions.Act1).Next);
    }
}
