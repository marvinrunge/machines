using System.Numerics;
using Machines.Import.Model;
using Machines.Sim;
using Machines.Sim.Story;
using Machines.Sim.World;

namespace Machines.Tests.Story;

/// <summary>
/// The old bunker under the graveyard (Machines.Sim.Story.Bunker) and its way in on the crash planet (Act1.Bunker.cs): the
/// door shot open, the lift cabin behind it driven into and taken down, the towers and old Grunts beaten, the chambers'
/// finds, and the lift back up.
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

    [Fact]
    public void The_generator_lights_the_bunker_for_BMU_and_changes_nothing_in_the_sims_light()
    {
        var world = Chapter(StoryOptions.Bunker, 0);
        Run(world, 1);
        var run = world.Story!;
        var lights = world.Deck!.Lights.Select(l => world.StoryLightState(l.Name)).ToList();
        // Driven, as its player has it: left alone it would go for the tower in the middle of its hold.
        world.Issue(new DriveCommand(Race.Red, Hero(world, 0).Id, Driving: true));
        Put(world, 0, run.Field.Spots[Bunker.GeneratorSpot].At);
        // Not without the BMU.
        run.Scrap = Bunker.LightBmu - 1;
        Use(world, Bunker.GeneratorSpot, Bunker.LightSeconds);
        Assert.DoesNotContain(Bunker.Lit, run.Salvage);
        run.Scrap = Bunker.LightBmu + 5;
        Use(world, Bunker.GeneratorSpot, Bunker.LightSeconds);
        Assert.Contains(Bunker.Lit, run.Salvage);
        Assert.Equal(5, run.Scrap);
        Assert.Equal(lights, world.Deck.Lights.Select(l => world.StoryLightState(l.Name)));
        // Come down again it burns and asks for nothing.
        var again = Chapter(StoryOptions.Bunker, 0, [Bunker.Lit]);
        Run(again, 1);
        Assert.DoesNotContain(Bunker.GeneratorSpot, again.Story!.Field.Spots.Keys);
    }

    [Fact]
    public void Its_towers_fire_at_the_trio_and_once_the_guard_is_beaten_the_chambers_open_and_their_finds_are_kept()
    {
        var world = Chapter(StoryOptions.Bunker, 0);
        Run(world, 1);
        var run = world.Story!;
        Assert.Equal("bunker", world.Deck!.Name);
        Assert.Equal(2, world.Constructions.Count(c => c.Complete && c.Race == run.Options.Ship));
        Assert.Equal(4, run.Director.Of(world, Bunker.GateRole).Concat(run.Director.Of(world, Bunker.HallRole)).Count());
        Assert.DoesNotContain(Bunker.RecorderSpot, run.Field.Spots.Keys);
        // Nothing reaches the trio in its lift.
        Run(world, 10);
        Assert.All(Enumerable.Range(0, 3), seat => Assert.Equal(Hero(world, seat).MaxHitPoints, Hero(world, seat).HitPoints));
        foreach (var grunt in run.Director.Of(world, Bunker.GateRole).Concat(run.Director.Of(world, Bunker.HallRole)).ToList())
            world.Damage(grunt, 10_000, Race.Red, Hero(world, 0));
        // Each tower hurts who stands before it.
        foreach (var mark in new[] { Bunker.FlameMark, Bunker.GatlingMark })
        {
            var ike = Hero(world, 1);
            var hit = false;
            for (var i = 0; i < 30 * GameWorld.TicksPerSecond && !hit; i++)
            {
                // He mends by himself, so a hit is a drop from one tick to the next.
                var before = ike.HitPoints + ike.Armour;
                Put(world, 1, world.Deck.Marker(mark).Position + new Vector2(-10, -6));
                world.Step();
                hit = ike.HitPoints + ike.Armour < before;
            }
            Assert.True(hit, $"{mark} did nothing");
            Put(world, 1, world.Deck.Marker("spawn_ike").Position);
            var tower = world.Constructions.OrderBy(c => Vector2.Distance(c.Position, world.Deck.Marker(mark).Position)).First();
            world.Damage(tower, 10_000, Race.Red, Hero(world, 0));
            Run(world, 0.5f);
        }
        Assert.Contains(Bunker.GateTaken, run.Salvage);
        Assert.Contains(Bunker.HallTaken, run.Salvage);
        Run(world, 3);
        foreach (var (spot, kept) in new[] { (Bunker.RecorderSpot, Bunker.Recorder), (Bunker.WeaponSpot, Bunker.Weapon), (Bunker.CacheSpot, Bunker.Cache) })
        {
            Put(world, 0, run.Field.Spots[spot].At + new Vector2(0, -2));
            Use(world, spot, 2);
            Assert.Contains(kept, run.Salvage);
        }
        Assert.True(run.Scrap >= Bunker.CacheBmu);
        Assert.True(StoryLog.Of(run).Single().Done);
        Put(world, 0, run.Field.Spots[Bunker.ExitSpot].At + new Vector2(0, 2));
        Use(world, Bunker.ExitSpot, 1);
        Assert.Equal((StoryOptions.Act1, 3, (string?)Act1.BunkerEntry), run.Travel);
        // Come down again: nobody stands there, the chambers are open and empty.
        var again = Chapter(StoryOptions.Bunker, 0, [.. run.Salvage]);
        Run(again, 1);
        Assert.Empty(again.Constructions);
        Assert.Equal([Bunker.ExitSpot, Bunker.GeneratorSpot], again.Story!.Field.Spots.Keys.Order());
    }
}
