using System.Numerics;
using Machines.Import.Model;
using Machines.Sim;
using Machines.Sim.Story;
using Machines.Sim.World;

namespace Machines.Tests.Story;

/// <summary>
/// The old bunker under the graveyard (Machines.Sim.Story.Bunker) and its way in on the crash planet (Act1.Bunker.cs): the
/// door shot open, the lift cabin behind it driven into and taken down, its three floors gone
/// through from the weak doors to the armoury's ambush, and the lift back up.
/// </summary>
public class BunkerTests
{
    private static readonly Lazy<GameData> DataLoader = new(() => GameData.Load(RepoPaths.OriginalDataFolder()));

    private static GameWorld Chapter(string chapter, int checkpoint, IReadOnlyList<string>? salvage = null, string? entry = null) =>
        MatchSetup.Create(DataLoader.Value, StoryOptions.ScenarioOf(chapter), StoryOptions.PlanetOf(chapter),
            new Dictionary<Race, Controller> { [Race.Red] = Controller.Player, [Race.Blue] = Controller.Ai }, 5,
            new MatchOptions { Story = new StoryOptions { Chapter = chapter, Checkpoint = checkpoint, Salvage = salvage ?? [], Entry = entry ?? "" }, FogOfWar = false });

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

    private static void Use(GameWorld world, string spot, float seconds)
    {
        world.Issue(new StoryUseCommand(Race.Red, StoryField.Target + spot));
        Run(world, seconds + 0.5f);
        world.Issue(new StoryUseCommand(Race.Red, StoryField.Target + spot, Held: false));
        Run(world, 0.3f);
    }

    /// <summary>The Locator driven straight north (towards the bunker's back) for some seconds, as its player would.</summary>
    private static void DriveNorth(GameWorld world, float seconds)
    {
        var hero = Hero(world, 0);
        for (var i = 0; i < seconds * GameWorld.TicksPerSecond; i++)
        {
            hero.Facing = -MathF.PI / 2;
            world.Issue(new DriveCommand(Race.Red, hero.Id, Driving: true, Forward: 1));
            world.Step();
        }
        world.Issue(new DriveCommand(Race.Red, hero.Id, Driving: true));
        world.Step();
    }

    [Fact]
    public void Behind_the_shot_door_the_Locator_drives_into_the_lift_and_takes_it_down()
    {
        var world = Chapter(StoryOptions.Act1, 3);
        Run(world, 1);
        var run = world.Story!;
        // Shut, the door stops it on the ramp.
        Put(world, 0, Act1.BunkerOutside);
        DriveNorth(world, 6);
        Assert.True(Hero(world, 0).Position.Y > Act1.BunkerEntrance.Y + 1.5f, $"stood at {Hero(world, 0).Position}");
        Assert.DoesNotContain(Act1.LiftSpot, run.Field.Spots.Keys);
        // Shot open it drives in, as far as the cabin goes and no further.
        var door = world.Artefacts.Single(a => a.Type.Name == Act1.BunkerDoor);
        world.Damage(door, 1000, Race.Red, Hero(world, 0));
        Run(world, 0.5f);
        Assert.Contains(Act1.BunkerOpen, run.Salvage);
        DriveNorth(world, 4);
        var at = Hero(world, 0).Position;
        Assert.InRange(at.Y, Act1.BunkerEntrance.Y - 5, Act1.BunkerEntrance.Y - 2);
        Assert.InRange(at.X, Act1.BunkerEntrance.X - 2.9f, Act1.BunkerEntrance.X + 2.9f);
        Use(world, Act1.LiftSpot, 1);
        Assert.Equal((StoryOptions.Bunker, 0, (string?)null), run.Travel);
    }

    [Theory]
    [InlineData(0)]
    [InlineData(0.5f)]
    [InlineData(1)]
    public void Nobody_slips_past_the_shut_door(float strafe)
    {
        // Play test 2026-12-16: aslant beside the door one got into the cabin, where no lift waited.
        var world = Chapter(StoryOptions.Act1, 3);
        Run(world, 1);
        var hero = Hero(world, 0);
        foreach (var x in new[] { -3f, -1.5f, 0, 1.5f, 3 })
            foreach (var degrees in new[] { -140f, -115, -90, -65, -40, 90 })
            {
                Put(world, 0, Act1.BunkerEntrance + new Vector2(x, 7));
                for (var i = 0; i < 100; i++)
                {
                    hero.Facing = degrees * MathF.PI / 180;
                    world.Issue(new DriveCommand(Race.Red, hero.Id, Driving: true, Forward: degrees > 0 ? -1 : 1, Strafe: i % 40 < 20 ? strafe : -strafe));
                    world.Step();
                    var at = hero.Position - Act1.BunkerEntrance;
                    Assert.False(MathF.Abs(at.X) < 4 && at.Y is > -5 and < 2, $"in at {at} from {x}, {degrees} degrees");
                }
            }
    }

    [Fact]
    public void Come_up_again_the_trio_stands_before_the_entrance_and_its_door_is_gone()
    {
        var world = Chapter(StoryOptions.Act1, 3, [Act1.BunkerOpen], Act1.BunkerEntry);
        Run(world, 1);
        Assert.True(Vector2.Distance(Hero(world, 0).Position, Act1.BunkerOutside) < 3);
        Assert.DoesNotContain(world.Artefacts, a => a.Type.Name == Act1.BunkerDoor);
        Assert.Contains(Act1.LiftSpot, world.Story!.Field.Spots.Keys);
    }

    /// <summary>Whether a place lies in one of the ways that are too narrow for Ike and Bob.</summary>
    private static bool Narrow(GameWorld world, Vector2 at) => world.Deck!.Zones.Any(z => z.Tags.Contains("nogrunt") && z.Contains(at));

    /// <summary>Whether the Locator, and Ike where the ways are not too narrow for him, can drive from one place of the bunker to another as its doors stand now.</summary>
    private static bool Way(GameWorld world, Vector2 from, Vector2 to) =>
        new[] { Hero(world, 0), Hero(world, 1) }.Take(Narrow(world, from) || Narrow(world, to) ? 1 : 2).All(h => world.Nav.FindPath(from, to, GameWorld.MobilityOf(h), 400_000) is { Count: > 0 } path && Vector2.Distance(path[^1], to) < 2);

    private static Vector2 Mark(GameWorld world, string name) => world.Deck!.Marker(name).Position;

    private static string Shut(GameWorld world) => new([.. world.Deck!.Doors.Select(d => d.Letter).Where(world.DoorClosed).Order()]);

    private static void Beat(GameWorld world, params string[] roles)
    {
        foreach (var id in roles.SelectMany(r => world.Story!.Director.Cast[r]).ToList())
            if (world.Find<Actor>(id) is { IsDead: false } enemy)
                world.Damage(enemy, 100_000, Race.Red, Hero(world, 0));
        Run(world, 0.5f);
    }

    /// <summary>The trio kept whole, as the test is about the way and not the fight.</summary>
    private static void Mend(GameWorld world)
    {
        foreach (var seat in Enumerable.Range(0, 3))
            (Hero(world, seat).HitPoints, Hero(world, seat).Armour) = (Hero(world, seat).MaxHitPoints, Hero(world, seat).MaxArmour);
    }

    [Fact]
    public void Its_floors_lie_at_three_heights_and_the_ramps_join_them()
    {
        var world = Chapter(StoryOptions.Bunker, 0);
        var deck = world.Deck!;
        Assert.Equal("bunker", deck.Name);
        Assert.Equal(0, deck.FloorAt(Mark(world, "spawn_l7")));
        Assert.Equal(-18, deck.FloorAt(Mark(world, Bunker.GeneratorSpot)));
        Assert.Equal(-36, deck.FloorAt(Mark(world, Bunker.BolterSpot)));
        Assert.Equal(-36, world.Terrain!.At(Mark(world, Bunker.BolterSpot)));
        // No step anywhere where one can drive: from a cell's middle to the next the floor rises as much as its ramp does.
        for (var y = 0; y < deck.Depth - 1; y++)
            for (var x = 0; x < deck.Width - 1; x++)
                foreach (var (nx, ny) in new[] { (x + 1, y), (x, y + 1) })
                    if (deck.Cell(x, y) != DeckCell.Wall && deck.Cell(nx, ny) != DeckCell.Wall)
                        Assert.True(MathF.Abs(deck.FloorAt(new(x + 0.5f, y + 0.5f)) - deck.FloorAt(new(nx + 0.5f, ny + 0.5f))) < 0.6f, $"a step at {x}, {y}");
    }

    [Fact]
    public void The_generator_takes_BMU_then_its_console_lights_the_bunker_and_the_sims_light_stays()
    {
        var world = Chapter(StoryOptions.Bunker, 0);
        Run(world, 1);
        var run = world.Story!;
        var lights = world.Deck!.Lights.Select(l => world.StoryLightState(l.Name)).ToList();
        Beat(world, [.. Dungeon.Enemies(world.Deck).Select(m => m.Name)]);
        // Driven, as its player has it.
        world.Issue(new DriveCommand(Race.Red, Hero(world, 0).Id, Driving: true));
        Put(world, 0, run.Field.Spots[Bunker.GeneratorSpot].At);
        Assert.DoesNotContain(Bunker.LightTarget, run.Hacks.Registered.Keys);
        // Not without the BMU.
        run.Scrap = Bunker.LightBmu - 1;
        Use(world, Bunker.GeneratorSpot, Bunker.LightSeconds);
        Assert.DoesNotContain(Bunker.Fed, run.Salvage);
        run.Scrap = Bunker.LightBmu + 5;
        Use(world, Bunker.GeneratorSpot, Bunker.LightSeconds);
        Assert.Contains(Bunker.Fed, run.Salvage);
        Assert.Equal(5, run.Scrap);
        Assert.DoesNotContain(Bunker.Lit, run.Salvage);
        Assert.Contains(Bunker.LightTarget, run.Hacks.Registered.Keys);
        run.Hacks.Done.Add(Bunker.LightTarget);
        Run(world, 0.5f);
        Assert.Contains(Bunker.Lit, run.Salvage);
        Assert.Equal(lights, world.Deck.Lights.Select(l => world.StoryLightState(l.Name)));
        // The stores hold enough for it.
        Assert.True(world.Deck.Markers.Where(m => Bunker.IsCache(m.Name)).Sum(m => int.Parse(Dungeon.Tag(m.Tags, "bmu")!)) >= Bunker.LightBmu);
        // Come down again it burns and asks for nothing.
        var again = Chapter(StoryOptions.Bunker, 0, [Bunker.Fed, Bunker.Lit]);
        Run(again, 1);
        Assert.DoesNotContain(Bunker.GeneratorSpot, again.Story!.Field.Spots.Keys);
        Assert.DoesNotContain(Bunker.LightTarget, again.Story.Hacks.Registered.Keys);
    }

    [Fact]
    public void The_way_through_the_whole_bunker_goes_as_it_was_drawn()
    {
        var world = Chapter(StoryOptions.Bunker, 0);
        Run(world, 1);
        var (run, at, ike) = (world.Story!, Mark(world, "spawn_l7"), Mark(world, "spawn_l7"));
        void Go(string spot)
        {
            Assert.True(Way(world, at, Mark(world, spot)), $"no way to {spot}, shut: {Shut(world)}");
            at = Mark(world, spot);
            if (!Narrow(world, at))
            {
                Assert.True(Way(world, ike, at), $"no way for Ike to {spot}, shut: {Shut(world)}");
                ike = at;
            }
            Put(world, 0, at);
            Mend(world);
        }
        void Take(string spot)
        {
            Go(spot);
            world.Issue(new DriveCommand(Race.Red, Hero(world, 0).Id, Driving: true));
            Use(world, spot, 2.5f);
            Assert.True(run.Flags.Contains(StoryMarks.Done(spot)), $"{spot} not taken");
        }
        void Hack(string console)
        {
            Go(console);
            Assert.Contains(console, run.Hacks.Registered.Keys);
            run.Hacks.Done.Add(console);
            Run(world, 0.5f);
        }
        void Shoot(char letter)
        {
            foreach (var leaf in world.DoorLeaves(letter).ToList())
                world.Damage(leaf, 400, Race.Red, Hero(world, 0));
            Run(world, 0.5f);
            Assert.False(world.DoorClosed(letter), $"{letter} stands");
        }

        Assert.Equal("ABCDFGIJKLMNOPQ", Shut(world));
        Assert.False(Way(world, at, Mark(world, "lever_35")));
        // Down the first ramp, one of the two weak doors shot: the lowest floor with the lever, 20 BMU and the old Bolter.
        Shoot('F');
        Take("bolter");
        Assert.Contains(Bunker.Bolter, run.Salvage);
        Take("cache_20");
        Assert.Equal(20, run.Scrap);
        Take("lever_35");
        Assert.False(world.DoorClosed('D'));
        // The other weak door, and through the lever's the generator's room, where the two flame towers come out of the walls.
        Shoot('G');
        Assert.True(world.DoorClosed('J') && world.DoorClosed('K'));
        Go(Bunker.GeneratorSpot);
        Run(world, 1);
        Assert.False(world.DoorClosed('J') || world.DoorClosed('K'));
        Beat(world, "flame_25", "flame_28");
        // Up the other ramp into the long passage: the ambush of the two Reapers.
        var ambush = world.Deck!.Zone("reaper_ambush")!;
        at = (ambush.Min + ambush.Max) / 2;
        Assert.True(Way(world, Mark(world, Bunker.GeneratorSpot), at));
        Put(world, 0, at);
        Run(world, 1);
        Assert.False(world.DoorClosed('P'));
        Assert.Equal(DefCon.Low, run.Director.Of(world, "reaper2_272").Single().DefCon);
        Beat(world, "reaper2_272", "reaper2_275", "grunt2f_2f73", "grunt1_174");
        // The console behind it shuts its door, the way on stays.
        Hack("console_78");
        Run(world, 5);
        Assert.True(world.DoorClosed('H'));
        // The hall: its side walls open, the two levers open the archive and the store, the two consoles together the armoury.
        foreach (var name in new[] { "trigger_60", "trigger_61" })
        {
            var zone = world.Deck.Zone(name)!;
            Put(world, 0, (zone.Min + zone.Max) / 2);
            Run(world, 1);
        }
        Assert.False(world.DoorClosed('L') || world.DoorClosed('M'));
        Beat(world, "grunt1_155", "grunt1_156", "flame_17", "flame_41", "grunt1_118", "grunt1_119");
        Take("lever_44");
        Take("recorder");
        Take("lever_43");
        Take("cache_60");
        Assert.True(run.Scrap >= 80);
        Hack("console_53");
        Assert.True(world.DoorClosed('B'));
        Hack("console_54");
        Assert.False(world.DoorClosed('B'));
        // The armoury: the Gatling taken, the door shuts, the pulse towers come out, and it opens once both are down.
        Take("cache_50");
        Assert.True(world.DoorClosed('N') && world.DoorClosed('O') && !world.DoorClosed('E'));
        Take("weapon");
        // Two pulse towers are too much for a Locator that stands still.
        for (var i = 0; i < 5 * GameWorld.TicksPerSecond; i++)
        {
            Mend(world);
            world.Step();
        }
        Assert.True(world.DoorClosed('E'));
        Assert.False(world.DoorClosed('N') || world.DoorClosed('O') || world.DoorClosed('H'));
        Mend(world);
        Beat(world, "pulse_65");
        Assert.True(world.DoorClosed('E'));
        Beat(world, "pulse_66");
        Assert.False(world.DoorClosed('E'));
        Assert.True(StoryLog.Of(run).Single().Done);
        Assert.True(run.Scrap >= 130);
        // The short way back: the secret wall beside the first room, and the lift.
        var shortcut = world.Deck.Zone("shortcut")!;
        Assert.True(Way(world, at, (shortcut.Min + shortcut.Max) / 2));
        Put(world, 0, (shortcut.Min + shortcut.Max) / 2);
        Run(world, 1);
        Assert.False(world.DoorClosed('Q'));
        at = (shortcut.Min + shortcut.Max) / 2;
        Take(Bunker.ExitSpot);
        Assert.Equal((StoryOptions.Act1, 3, (string?)Act1.BunkerEntry), run.Travel);
        // Come down again: nobody stands there, what was opened is open, nothing that shut is shut; only the door that opens by itself, the generator and the workshop are left.
        var again = Chapter(StoryOptions.Bunker, 0, [.. run.Salvage]);
        Run(again, 1);
        Assert.Empty(again.Constructions);
        Assert.Equal([Bunker.ExitSpot, Bunker.GeneratorSpot, Workshop.Spot], again.Story!.Field.Spots.Keys.Order());
        Assert.Equal("I", Shut(again));
    }

    [Theory]
    [InlineData("flame_17", -4, -10)]
    [InlineData("pulse_65", -14, -6)]
    public void Its_towers_hurt_who_stands_before_them(string tower, float x, float y)
    {
        var world = Chapter(StoryOptions.Bunker, 0);
        Run(world, 1);
        // Nothing reaches the trio where it comes down.
        Run(world, 10);
        Assert.All(Enumerable.Range(0, 3), seat => Assert.Equal(Hero(world, seat).MaxHitPoints, Hero(world, seat).HitPoints));
        world.OpenDoor('N', instant: true);
        world.OpenDoor('O', instant: true);
        Beat(world, [.. Dungeon.Enemies(world.Deck!).Select(m => m.Name).Where(n => n != tower)]);
        var ike = Hero(world, 1);
        var hit = false;
        for (var i = 0; i < 30 * GameWorld.TicksPerSecond && !hit; i++)
        {
            // He mends by himself, so a hit is a drop from one tick to the next.
            var before = ike.HitPoints + ike.Armour;
            Put(world, 1, Mark(world, tower) + new Vector2(x, y));
            world.Step();
            hit = ike.HitPoints + ike.Armour < before;
        }
        Assert.True(hit, $"{tower} did nothing");
    }

    /// <summary>
    /// What the trio did in the bunker survives a saved game (WorldState) and the way up and down again: the doors it shot
    /// and opened, the towers it beat, the finds and BMU it took, the generator fed and the light hacked, where it stands. And
    /// act 1's own finds go down with it and come up again.
    /// </summary>
    [Fact]
    public void What_was_done_in_the_bunker_is_kept_by_a_save_and_by_the_way_up_and_down()
    {
        var world = MatchSetup.Create(DataLoader.Value, StoryOptions.ScenarioOf(StoryOptions.Bunker), StoryOptions.PlanetOf(StoryOptions.Bunker),
            new Dictionary<Race, Controller> { [Race.Red] = Controller.Player, [Race.Blue] = Controller.Ai }, 5,
            new MatchOptions { Story = new StoryOptions { Chapter = StoryOptions.Bunker, Salvage = [Act1.BunkerOpen, Act1.OutpostStore], Scrap = 100 }, FogOfWar = false });
        Run(world, 1);
        var run = world.Story!;
        void Take(string spot)
        {
            Put(world, 0, Mark(world, spot));
            Mend(world);
            world.Issue(new DriveCommand(Race.Red, Hero(world, 0).Id, Driving: true));
            Use(world, spot, 3.5f);
            Assert.True(run.Flags.Contains(StoryMarks.Done(spot)), $"{spot} not taken");
        }
        foreach (var letter in "FG")
        {
            foreach (var leaf in world.DoorLeaves(letter).ToList())
                world.Damage(leaf, 400, Race.Red, Hero(world, 0));
            Run(world, 0.5f);
        }
        Take("bolter");
        Take("cache_20");
        Take("lever_35");
        Put(world, 0, Mark(world, Bunker.GeneratorSpot));
        Run(world, 1);
        Beat(world, "flame_25", "flame_28");
        Take(Bunker.GeneratorSpot);
        run.Hacks.Done.Add(Bunker.LightTarget);
        Run(world, 0.5f);
        Put(world, 0, Mark(world, Bunker.GeneratorSpot) + new Vector2(2, 1));
        Mend(world);
        Run(world, 0.5f);
        string[] did = [Bunker.Bolter, Bunker.CacheKept("cache_20"), Bunker.Fed, Bunker.Lit, Dungeon.Fired(Bunker.Level, "lever_35"), Dungeon.Fired(Bunker.Level, "flame_25")];
        Assert.All(did, kept => Assert.Contains(kept, run.Salvage));
        var shut = Shut(world);
        Assert.DoesNotContain('D', shut);
        Assert.DoesNotContain('F', shut);
        Assert.DoesNotContain('G', shut);

        // Saved and put back into a bunker built anew, as Continue does.
        var back = MatchSetup.Create(DataLoader.Value, StoryOptions.ScenarioOf(StoryOptions.Bunker), StoryOptions.PlanetOf(StoryOptions.Bunker),
            new Dictionary<Race, Controller> { [Race.Red] = Controller.Player, [Race.Blue] = Controller.Ai }, 5,
            new MatchOptions { Story = run.Options, FogOfWar = false });
        WorldState.Load(back, WorldState.Save(world));
        var again = back.Story!;
        Assert.Equal(world.Checksum(), back.Checksum());
        Assert.Equal(shut, Shut(back));
        Assert.Equal(run.Salvage, again.Salvage);
        Assert.Equal(run.Scrap, again.Scrap);
        Assert.Equal(run.Hacks.Done.Order(), again.Hacks.Done.Order());
        Assert.Equal(run.Field.Spots.Keys.Order(), again.Field.Spots.Keys.Order());
        Assert.Equal(Hero(world, 0).Position, Hero(back, 0).Position);
        // The two flame towers beaten stay beaten.
        var fresh = Chapter(StoryOptions.Bunker, 0);
        Run(fresh, 1);
        Assert.Equal(fresh.Constructions.Count(c => !c.IsDead) - 2, back.Constructions.Count(c => !c.IsDead));
        for (var i = 0; i < 30; i++)
        {
            Run(world, 0.2f);
            Run(back, 0.2f);
            Assert.True(world.Checksum() == back.Checksum(), $"apart after {(i + 1) * 0.2f:0.0} s");
        }

        // Up the lift: act 1 before the entrance, with its own finds and the bunker's.
        Put(back, 0, Mark(back, Bunker.ExitSpot));
        back.Issue(new DriveCommand(Race.Red, Hero(back, 0).Id, Driving: true));
        Use(back, Bunker.ExitSpot, 1);
        Assert.Equal((StoryOptions.Act1, 3, (string?)Act1.BunkerEntry), again.Travel);
        var travel = again.Travel!.Value;
        var up = MatchSetup.Create(DataLoader.Value, StoryOptions.ScenarioOf(travel.Chapter), StoryOptions.PlanetOf(travel.Chapter),
            new Dictionary<Race, Controller> { [Race.Red] = Controller.Player, [Race.Blue] = Controller.Ai }, 5,
            new MatchOptions { Story = again.Options with { Chapter = travel.Chapter, Checkpoint = travel.Checkpoint, Entry = travel.Entry ?? "", Salvage = [.. again.Salvage], Scrap = again.Scrap, Seen = again.Seen, Outfits = StoryParts.Outfits(back, again) }, FogOfWar = false });
        Run(up, 1);
        Assert.True(Vector2.Distance(Hero(up, 0).Position, Act1.BunkerOutside) < 3);
        Assert.Contains(Act1.OutpostStore, up.Story!.Salvage);
        Assert.All(did, kept => Assert.Contains(kept, up.Story.Salvage));
        Assert.Equal(again.Scrap, up.Story.Scrap);
        Assert.DoesNotContain(up.Artefacts, a => a.Type.Name == Act1.BunkerDoor);

        // And down again: the doors stand open, the beaten towers are gone, the finds and the light are not offered again.
        var down = Chapter(StoryOptions.Bunker, 0, [.. up.Story.Salvage]);
        Run(down, 1);
        Assert.Equal(shut, Shut(down));
        Assert.DoesNotContain("flame_25", down.Story!.Director.Cast.Keys);
        Assert.DoesNotContain("flame_28", down.Story.Director.Cast.Keys);
        foreach (var spot in new[] { "bolter", "cache_20", "lever_35", Bunker.GeneratorSpot })
            Assert.DoesNotContain(spot, down.Story.Field.Spots.Keys);
        Assert.Contains(Bunker.LightTarget, down.Story.Hacks.Done);
    }
    /// <summary>
    /// Act 1 keeps of itself over a visit below (user 2026-12-19, "B"): the roamers and guards beaten stay beaten, and the
    /// top of the way down reached once brings the trio up at checkpoint 4, out of the bunker all the same. The marks are no
    /// finds: a chapter begun anew has its foes again.
    /// </summary>
    [Fact]
    public void Act_1_keeps_its_beaten_foes_and_the_rim_over_a_visit_to_the_bunker()
    {
        var act1 = Chapter(StoryOptions.Act1, 3, [Act1.BunkerOpen]);
        Run(act1, 1);
        var run = act1.Story!;
        var grave = run.Director.Cast["roam_grave"].Count;
        Assert.Equal(2, grave);
        var first = act1.Find<Machine>(run.Director.Cast["roam_grave"][0])!;
        act1.Damage(first, 100_000, Race.Red, Hero(act1, 0));
        foreach (var id in run.Director.Cast["guard_hole"].ToList())
            act1.Damage(act1.Find<Machine>(id)!, 100_000, Race.Red, Hero(act1, 0));
        Put(act1, 0, Act1.WayTop);
        Mend(act1);
        Run(act1, 2);
        Assert.Equal(4, run.Checkpoint);
        Assert.Contains(Act1.RimReached, run.Salvage);
        Assert.Contains(Act1.BeatenMark("roam_grave", 1), run.Salvage);
        Assert.DoesNotContain(Act1.BeatenMark("roam_grave", 2), run.Salvage);
        Assert.Contains(Act1.BeatenMark("guard_hole", 1), run.Salvage);

        // Down into the bunker with all the run kept, and up again by its lift: at checkpoint 4, before the bunker.
        var down = Chapter(StoryOptions.Bunker, 0, [.. run.Salvage]);
        Run(down, 1);
        Put(down, 0, Mark(down, Bunker.ExitSpot));
        down.Issue(new DriveCommand(Race.Red, Hero(down, 0).Id, Driving: true));
        Use(down, Bunker.ExitSpot, 1);
        Assert.Equal((StoryOptions.Act1, 4, (string?)Act1.BunkerEntry), down.Story!.Travel);
        var up = Chapter(StoryOptions.Act1, 4, [.. down.Story.Salvage], Act1.BunkerEntry);
        Run(up, 1);
        Assert.Equal(4, up.Story!.Checkpoint);
        Assert.True(Vector2.Distance(Hero(up, 0).Position, Act1.BunkerOutside) < 3);
        Assert.Single(up.Story.Director.Of(up, "roam_grave"));
        Assert.Empty(up.Story.Director.Of(up, "guard_hole"));
        Assert.Equal(2, up.Story.Director.Of(up, "roam_plain").Count());
        // The one left beaten as well: both are noted now.
        foreach (var machine in up.Story.Director.Of(up, "roam_grave").ToList())
            up.Damage(machine, 100_000, Race.Red, Hero(up, 0));
        Run(up, 1.5f);
        Assert.Contains(Act1.BeatenMark("roam_grave", 2), up.Story.Salvage);

        // Begun anew (the host's finds only), act 1 has its foes again.
        var anew = Chapter(StoryOptions.Act1, 3, [Act1.BunkerOpen]);
        Run(anew, 1);
        Assert.Equal(2, anew.Story!.Director.Of(anew, "roam_grave").Count());
        Assert.Single(anew.Story.Director.Of(anew, "guard_hole"));
    }
}
