using System.Numerics;
using Machines.Import.Model;
using Machines.Sim;
using Machines.Sim.Story;
using Machines.Sim.World;

namespace Machines.Tests.Story;

/// <summary>
/// Act 2's section 2, "Brückenkopf" (Machines.Sim.Story.Act2, Act2.Base.cs): back at the pod with the squad, the fabricator
/// builds a Dozer and, with the factory's blueprint, Grunts for scrap; the Dozer builds the sites the Locator orders, which
/// the story keeps; the watch kept brings the night and the camp's raid in three waves; the pod held, the morning after is
/// checkpoint 4, where the act stops for now with its card.
/// </summary>
public class Act2BaseTests
{
    private static readonly Lazy<GameData> DataLoader = new(() => GameData.Load(RepoPaths.OriginalDataFolder()));

    private static GameData Data => DataLoader.Value;

    /// <summary>What the story keeps back at the pod: act 1's finds, the factory's blueprint, two recruits freed and two lost.</summary>
    private static readonly string[] AtThePod =
    [
        "weapon:BOLTER@grave_bolter_a", "weapon:BOLTER@grave_bolter_b", Act1.Fragment, Act1.MastKept, Act1.Blueprint, Act2.Blueprint,
        .. Act2.Clamps.Take(2).Select(c => c.Kept), .. Act2.Clamps.Skip(2).Select(c => c.Lost),
    ];

    private static GameWorld Act(int checkpoint = 2, IReadOnlyList<string>? salvage = null, float scrap = 0, int seed = 5) =>
        MatchSetup.Create(Data, StoryOptions.ScenarioOf(StoryOptions.Act2), StoryOptions.PlanetOf(StoryOptions.Act2),
            new Dictionary<Race, Controller> { [Race.Red] = Controller.Player, [Race.Blue] = Controller.Ai }, seed,
            new MatchOptions { Story = new StoryOptions { Chapter = StoryOptions.Act2, Checkpoint = checkpoint, Salvage = salvage ?? AtThePod, Scrap = scrap }, FogOfWar = false });

    private static void Run(GameWorld world, float seconds)
    {
        for (var i = 0; i < seconds * GameWorld.TicksPerSecond; i++)
            world.Step();
    }

    private static (List<string> Cues, List<string> Lines) Watch(GameWorld world, float seconds, string? until = null)
    {
        var (cues, lines) = (new List<string>(), new List<string>());
        for (var i = 0; i < seconds * GameWorld.TicksPerSecond; i++)
        {
            world.Step();
            cues.AddRange(world.Events.Where(e => e.Kind == GameEventKind.StoryCue).Select(e => e.Detail!));
            lines.AddRange(world.Events.Where(e => e.Kind == GameEventKind.StoryLine).Select(e => e.Detail!));
            if (until is not null && cues.Contains(until))
                break;
        }
        return (cues, lines);
    }

    private static void Put(GameWorld world, Vector2 at)
    {
        var hero = world.HeroOf(world.Story!.Locator)!;
        hero.Position = at;
        hero.Path.Clear();
    }

    private static (List<string> Cues, List<string> Lines) Hold(GameWorld world, string spot, float seconds)
    {
        world.Issue(new StoryUseCommand(Race.Red, StoryField.Target + spot));
        var watched = Watch(world, seconds + 0.3f);
        world.Issue(new StoryUseCommand(Race.Red, StoryField.Target + spot, Held: false));
        var (cues, lines) = Watch(world, 0.6f);
        return ([.. watched.Cues, .. cues], [.. watched.Lines, .. lines]);
    }

    private static void Down(GameWorld world, string role)
    {
        foreach (var machine in world.Story!.Director.Of(world, role).ToList())
            world.Damage(machine, 1_000_000, Race.Red);
    }

    // ---- the fabricator -----------------------------------------------------------------------------------------

    [Fact]
    public void Back_at_the_pod_the_base_begins_with_the_Dozer_from_the_fabricator()
    {
        var world = Act();
        var (_, lines) = Watch(world, 4);
        var run = world.Story!;
        Assert.Contains(Act2.Lines.Base, lines);
        Assert.Equal("Build a Dozer at the pod's fabricator", StoryMarks.Objective(run)?.Text);
        Assert.Contains(Act2.DozerSpot, run.Field.Spots.Keys);
        // Nothing to order and no watch to keep before there is a Dozer.
        Assert.DoesNotContain(Act2.WatchSpot, run.Field.Spots.Keys);
        Assert.DoesNotContain(Act2.Sites[0].Spot, run.Field.Spots.Keys);
        Assert.True(Act1.InPod(Act2.Fabricator));

        Put(world, Act2.Fabricator - new Vector2(2.5f, 1.5f));
        var (cues, _) = Hold(world, Act2.DozerSpot, Act2.FabSeconds);
        Assert.Empty(world.Rejected);
        Assert.Contains("fab dozer", cues);
        Assert.Equal("The fabricator is building the Dozer", StoryMarks.Objective(run)?.Text);
        Assert.Equal(0, run.Base.Dozer);
        (cues, lines) = Watch(world, Act2.DozerSeconds + 1);
        Assert.Contains("dozer out", cues);
        Assert.Contains($"kept {Act2.DozerKept}", cues);
        Assert.Contains(Act2.Lines.Dozer, lines);
        Assert.Contains(Act2.Lines.IkeDozer, lines);
        var dozer = Assert.IsType<Machine>(world.FindTarget(run.Base.Dozer));
        Assert.Equal("CONSTRUCTOR", dozer.Spec.Type);
        Assert.Equal(Race.Red, dozer.Race);
        // Now the sites' posts and the watch are there, and the fabricator offers a Grunt.
        Assert.All(Act2.Sites, site => Assert.Contains(site.Spot, run.Field.Spots.Keys));
        Assert.Contains(Act2.WatchSpot, run.Field.Spots.Keys);
        Assert.DoesNotContain(Act2.DozerSpot, run.Field.Spots.Keys);
        Assert.Contains(Act2.GruntSpot, run.Field.Spots.Keys);
        Assert.Equal($"Fortify the pod (0/{Act2.Sites.Count}), then keep watch at its door", StoryMarks.Objective(run)?.Text);
    }

    [Fact]
    public void The_fabricator_builds_a_Grunt_for_scrap_with_the_factorys_blueprint()
    {
        var world = Act(salvage: [.. AtThePod, Act2.DozerKept], scrap: 50);
        Run(world, 1);
        var run = world.Story!;
        var before = world.Recruits().Count();
        Put(world, Act2.Fabricator - new Vector2(2.5f, 1.5f));
        var (cues, _) = Hold(world, Act2.GruntSpot, Act2.FabSeconds);
        Assert.Contains("fab grunt", cues);
        Assert.Equal(50 - Act2.GruntBmu, run.Scrap);
        // One at a time: nothing on offer while it builds.
        Assert.DoesNotContain(Act2.GruntSpot, run.Field.Spots.Keys);
        var (out_, lines) = Watch(world, Act2.GruntSeconds + 1);
        Assert.Contains("grunt out", out_);
        Assert.Contains(Act2.Lines.Factory, lines);
        Assert.Equal(before + 1, world.Recruits().Count());
        Assert.Contains("recruit:grunt1@fab_1", run.Salvage);
        // The next costs again, and there is not enough left.
        Assert.Contains(Act2.GruntSpot, run.Field.Spots.Keys);
        world.Issue(new StoryUseCommand(Race.Red, StoryField.Target + Act2.GruntSpot));
        world.Step();
        Assert.NotEmpty(world.Rejected);

        // Without the factory's blueprint the fabricator builds no Grunts.
        var plain = Act(salvage: [Act1.Blueprint, Act2.DozerKept], scrap: 200);
        Run(plain, 1);
        Assert.DoesNotContain(Act2.GruntSpot, plain.Story!.Field.Spots.Keys);
        // A Grunt the fabricator built stands with the squad again from a checkpoint.
        var again = Act(salvage: [.. AtThePod, Act2.DozerKept, "recruit:grunt1@fab_1"]);
        Run(again, 1);
        Assert.Equal(3, again.Recruits().Count());
    }

    // ---- the sites ------------------------------------------------------------------------------------------------

    [Fact]
    public void The_Locator_orders_a_site_and_the_Dozer_builds_it_for_good()
    {
        var world = Act(salvage: [.. AtThePod, Act2.DozerKept]);
        Run(world, 1);
        var run = world.Story!;
        Assert.NotEqual(0, run.Base.Dozer);
        var (wall, light) = (Act2.SiteOf("wall_n")!, Act2.SiteOf("light_ne")!);
        var crates = world.Artefacts.Count();
        Put(world, wall.Post);
        var (cues, _) = Hold(world, wall.Spot, Act2.SiteSeconds);
        Assert.Contains("site ordered wall_n", cues);
        Assert.DoesNotContain(wall.Spot, run.Field.Spots.Keys);
        Put(world, light.Post);
        (cues, _) = Hold(world, light.Spot, Act2.SiteSeconds);
        Assert.Contains("site ordered light_ne", cues);
        Assert.Equal(new[] { "wall_n", "light_ne" }, run.Base.Queue);
        // Out of the Dozer's way.
        Put(world, Act2.WatchPost + new Vector2(-30, 10));

        (cues, _) = Watch(world, 120, until: "site built wall_n");
        Assert.Contains("site building wall_n", cues);
        Assert.Contains("site built wall_n", cues);
        Assert.Contains(wall.Kept, run.Salvage);
        Assert.Equal(crates + 3, world.Artefacts.Count());
        Assert.All(wall.Crates, crate => Assert.False(world.Nav.IsFree(crate, crossesWater: false)));
        (cues, _) = Watch(world, 120, until: "site built light_ne");
        Assert.Contains("site built light_ne", cues);
        Assert.True(run.Base.Lit(light.Pool));
        Assert.False(run.Base.Lit(light.Post));
        Assert.Empty(run.Base.Queue);
        Run(world, 1);
        Assert.Equal($"Fortify the pod (2/{Act2.Sites.Count}), then keep watch at its door", StoryMarks.Objective(run)?.Text);

        // From a checkpoint both stand again, and their posts are gone.
        var again = Act(salvage: [.. run.Salvage]);
        Run(again, 1);
        Assert.Equal(crates + 3, again.Artefacts.Count());
        Assert.True(again.Story!.Base.Lit(light.Pool));
        Assert.DoesNotContain(wall.Spot, again.Story.Field.Spots.Keys);
        Assert.Contains(Act2.SiteOf("wall_e")!.Spot, again.Story.Field.Spots.Keys);
    }

    [Fact]
    public void Every_site_lies_on_free_ground_and_all_built_leave_the_ways_to_the_pod_open()
    {
        var bare = Act(salvage: [.. AtThePod, Act2.DozerKept]);
        Run(bare, 1);
        foreach (var site in Act2.Sites)
        {
            Assert.True(bare.Nav.IsFree(site.Post, crossesWater: false), $"{site.Name}'s post");
            if (!site.Light)
                Assert.All(site.Crates, crate => Assert.True(bare.Nav.IsFree(crate, crossesWater: false), $"{site.Name}'s crate at {crate}"));
            Assert.All(bare.Artefacts, a => Assert.True(Vector2.Distance(a.Position, site.At) > 12 || a.Type.Name == Act1.PodWall.Name, $"{a.Type.Name} lies on {site.Name}"));
        }
        Assert.True(bare.Nav.IsFree(Act2.RollOut, crossesWater: false));

        var built = Act(salvage: [.. AtThePod, Act2.DozerKept, .. Act2.Sites.Select(s => s.Kept)]);
        Run(built, 1);
        Assert.Equal(2, built.Story!.Base.Lights.Count);
        foreach (var wave in Act2.Raid)
        {
            Assert.True(built.Nav.IsFree(wave.From, crossesWater: false), $"the wave's start {wave.From}");
            Assert.NotEmpty(built.Nav.FindPath(wave.From, Act1.DoorOutside, crossesWater: false, maxExpanded: 400_000));
        }
        foreach (var site in Act2.Sites)
            Assert.NotEmpty(built.Nav.FindPath(Act1.DoorOutside, site.Post, crossesWater: false));
        Assert.Equal("Keep watch at the pod's door for the night", StoryMarks.Objective(built.Story)?.Text);
    }

    // ---- the night ------------------------------------------------------------------------------------------------

    [Fact]
    public void A_wave_grows_with_the_squad()
    {
        Assert.Equal(2, Act2.WaveUnits(0, 0).Count);
        Assert.Equal(4, Act2.WaveUnits(0, 6).Count);
        Assert.Equal(3, Act2.WaveUnits(1, 3).Count);
        Assert.Equal(3, Act2.WaveUnits(2, 4).Count);
        Assert.Equal(3, Act2.WaveUnits(2, 0)[0].Level);
    }

    [Fact]
    public void Keeping_watch_brings_the_night_and_the_raid_in_three_waves_until_the_pod_has_held()
    {
        var world = Act(salvage: [.. AtThePod, Act2.DozerKept, Act2.SiteOf("wall_n")!.Kept]);
        Run(world, 1);
        var run = world.Story!;
        Assert.Equal(Act2.Morning, world.HeldHour);
        Put(world, Act2.WatchPost);
        var (cues, _) = Hold(world, Act2.WatchSpot, Act2.WatchSeconds);
        Assert.Contains("act2 dusk", cues);
        Assert.Equal(3, run.Checkpoint);
        Assert.Contains(Act2.NightFlag, run.Flags);
        // Nothing more is built, and nothing ordered.
        Assert.All(Act2.Sites, site => Assert.DoesNotContain(site.Spot, run.Field.Spots.Keys));
        Assert.DoesNotContain(Act2.WatchSpot, run.Field.Spots.Keys);
        Assert.Equal("Night is falling: hold the pod", StoryMarks.Objective(run)?.Text);
        // The day runs out, and no wave comes before the night has fallen.
        (cues, _) = Watch(world, Act2.DuskSeconds - 3);
        Assert.DoesNotContain("raid wave 1", cues);
        Assert.InRange(world.HeldHour!.Value, Act2.Morning + 1, Act2.Night - 1);
        (cues, var lines) = Watch(world, Act2.RaidAfter + 5, until: "raid wave 1");
        Assert.Contains("raid wave 1", cues);
        Assert.Equal(Act2.Night, world.HeldHour);
        Assert.True(world.Darkness > 0.5f, $"darkness {world.Darkness}");
        var first = run.Director.Of(world, Act2.RaidRole).ToList();
        Assert.Equal(Act2.WaveUnits(0, 2).Count, first.Count);
        Assert.All(first, raider => Assert.Equal(Race.Blue, raider.Race));
        Assert.All(first, raider => Assert.True(Vector2.Distance(raider.Position, Act2.Raid[0].From) < 40));
        Run(world, 1);
        Assert.Equal("Hold the pod (wave 1/3)", StoryMarks.Objective(run)?.Text);
        // They come for the pod.
        var far = first.Min(r => Vector2.Distance(r.Position, Act1.DoorOutside));
        Run(world, 5);
        Assert.True(run.Director.Of(world, Act2.RaidRole).Min(r => Vector2.Distance(r.Position, Act1.DoorOutside)) < far - 10);

        Down(world, Act2.RaidRole);
        (cues, _) = Watch(world, Act2.WaveGap + 3, until: "raid wave 2");
        Assert.Contains("raid wave 2", cues);
        Down(world, Act2.RaidRole);
        (cues, _) = Watch(world, Act2.WaveGap + 3, until: "raid wave 3");
        Assert.Contains("raid wave 3", cues);
        Assert.Contains(run.Director.Of(world, Act2.RaidRole), raider => raider.Stats.HardwareLevel == 3);
        Assert.DoesNotContain(Act2.RaidDone, run.Flags);
        Down(world, Act2.RaidRole);
        (cues, lines) = Watch(world, 6, until: "act2 held");
        Assert.Contains("act2 held", cues);
        Assert.Contains(Act2.Lines.Held, lines);
        Assert.Null(StoryMarks.Objective(run));
        // The night runs on to the morning: checkpoint 4, and the act stops there for now, as won, with its card.
        (cues, _) = Watch(world, Act2.DawnSeconds + 2);
        Assert.Contains("act2 morning after", cues);
        Assert.Equal(4, run.Checkpoint);
        Assert.Equal(Act2.NextMorning, world.HeldHour);
        Assert.Null(run.Ending);
        Run(world, Act2.StageEnd + 0.5f);
        Assert.Equal(StoryEnding.Escaped, run.Ending);
    }

    [Fact]
    public void Checkpoint_3_is_the_night_with_the_raid_anew_and_4_the_morning_after()
    {
        string[] kept = [.. AtThePod, Act2.DozerKept, Act2.SiteOf("wall_n")!.Kept, Act2.SiteOf("light_e")!.Kept];
        var night = Act(checkpoint: 3, salvage: kept);
        var (cues, lines) = Watch(night, Act2.RaidAfter + 2);
        var run = night.Story!;
        Assert.Equal(3, run.Checkpoint);
        Assert.Equal(Act2.Night, night.HeldHour);
        Assert.Contains("raid wave 1", cues);
        Assert.DoesNotContain(Act2.Lines.Base, lines);
        Assert.NotEqual(0, run.Base.Dozer);
        Assert.Single(run.Base.Lights);
        Assert.DoesNotContain(Act2.WatchSpot, run.Field.Spots.Keys);
        Assert.DoesNotContain(Act2.SiteOf("wall_e")!.Spot, run.Field.Spots.Keys);

        var morning = Act(checkpoint: 4, salvage: kept);
        Run(morning, 1);
        Assert.Equal(4, morning.Story!.Checkpoint);
        Assert.Equal(Act2.NextMorning, morning.HeldHour);
        Assert.Empty(morning.Story.Director.Of(morning, Act2.RaidRole));
        Assert.Null(morning.Story.Ending);
        Run(morning, Act2.StageEnd);
        Assert.Equal(StoryEnding.Escaped, morning.Story.Ending);
    }

    [Fact]
    public void Every_line_and_objective_of_the_section_has_its_entries_and_its_German()
    {
        string Text(params string[] path) => File.ReadAllText(Path.Combine([RepoPaths.OriginalDataFolder(), "..", "..", .. path]));
        var (table, voice, po) = (Text("game", "assets", "story", "prologue.lines.json"), Text("tools", "voice", "lines.json"), Text("game", "lang", "de.po"));
        foreach (var id in new[] { Act2.Lines.Base, Act2.Lines.Dozer, Act2.Lines.IkeDozer, Act2.Lines.Factory, Act2.Lines.BobNight, Act2.Lines.IkeWave, Act2.Lines.BobHeavy, Act2.Lines.Held })
        {
            Assert.Contains($"\"{id}\"", table);
            Assert.Contains($"\"{id}\"", voice);
        }
        string[] objectives =
        [
            "Build a Dozer at the pod's fabricator", "The fabricator is building the Dozer", "Keep watch at the pod's door for the night", "Night is falling: hold the pod",
            .. Enumerable.Range(0, Act2.Sites.Count).Select(n => $"Fortify the pod ({n}/{Act2.Sites.Count}), then keep watch at its door"),
            .. Enumerable.Range(1, Act2.Raid.Count).Select(n => $"Hold the pod (wave {n}/{Act2.Raid.Count})"),
        ];
        Assert.All(objectives, text => Assert.Contains($"msgid \"{text}\"", po));
    }

    [Fact]
    public void The_base_plays_the_same_on_every_peer()
    {
        static ulong Play()
        {
            var world = Act(salvage: [.. AtThePod, Act2.DozerKept], scrap: 60, seed: 9);
            Run(world, 1);
            Put(world, Act2.SiteOf("wall_ne")!.Post);
            Hold(world, Act2.SiteOf("wall_ne")!.Spot, Act2.SiteSeconds);
            Run(world, 20);
            Put(world, Act2.WatchPost);
            Hold(world, Act2.WatchSpot, Act2.WatchSeconds);
            Run(world, Act2.DuskSeconds + Act2.RaidAfter + 20);
            return world.Checksum();
        }

        Assert.Equal(Play(), Play());
    }
}
