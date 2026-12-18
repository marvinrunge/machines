using Machines.Import.Model;
using Machines.Sim;
using Machines.Sim.Story;
using Machines.Sim.World;

namespace Machines.Tests.Story;

/// <summary>
/// The original's spoken reports in a story (Machines.Sim.Story.StoryReports): only the player's own hero near death is
/// heard, as the original warned of it, at most once in four seconds while it is hit; nothing else of the reports.
/// </summary>
public class StoryReportTests
{
    private static readonly Lazy<GameData> DataLoader = new(() => GameData.Load(RepoPaths.OriginalDataFolder()));

    private static GameWorld Act1() =>
        MatchSetup.Create(DataLoader.Value, StoryOptions.ScenarioOf(StoryOptions.Act1), StoryOptions.PlanetOf(StoryOptions.Act1),
            new Dictionary<Race, Controller> { [Race.Red] = Controller.Player, [Race.Blue] = Controller.Ai }, 5,
            new MatchOptions { Story = new StoryOptions { Chapter = StoryOptions.Act1, Checkpoint = 1 }, FogOfWar = false });

    /// <summary>The reports heard by <paramref name="player"/> while <paramref name="target"/> is hit once a tick for some seconds at the share of its hit points.</summary>
    private static List<string> Heard(GameWorld world, PlayerId player, Machine target, float share, float seconds)
    {
        var heard = new List<string>();
        for (var i = 0; i < seconds * GameWorld.TicksPerSecond; i++)
        {
            world.Step();
            target.HitPoints = Math.Max(2, (int)(target.MaxHitPoints * share));
            world.Damage(target, 1, Race.Blue);
            heard.AddRange(world.Events.Where(e => StoryReports.Heard(world, player, e)).Select(e => e.Detail!));
        }
        return heard;
    }

    [Fact]
    public void The_hero_near_death_is_heard_every_few_seconds_while_hit()
    {
        var world = Act1();
        world.Step();
        var me = world.Story!.Seats[0];
        var hero = world.HeroOf(me)!;
        var heard = Heard(world, me, hero, 0.25f, 13);
        Assert.InRange(heard.Count, 2, 4);
        Assert.All(heard, mail => Assert.EndsWith(StoryReports.NearDeath, mail));
        Assert.All(heard, mail => Assert.StartsWith("VID_", mail));
    }

    [Fact]
    public void A_merely_damaged_hero_says_nothing()
    {
        var world = Act1();
        world.Step();
        var me = world.Story!.Seats[0];
        var hero = world.HeroOf(me)!;
        Assert.Empty(Heard(world, me, hero, 0.8f, 12));
    }

    [Fact]
    public void Another_seats_hero_near_death_is_not_heard_by_this_player()
    {
        var world = Act1();
        world.Step();
        var seats = world.Story!.Seats;
        var other = seats.Skip(1).Select(world.HeroOf).FirstOrDefault(h => h is not null);
        Assert.NotNull(other);
        Assert.Empty(Heard(world, seats[0], other, 0.25f, 10));
    }
}
