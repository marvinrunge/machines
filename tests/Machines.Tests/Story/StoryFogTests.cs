using System.Numerics;
using Machines.Import.Model;
using Machines.Net;
using Machines.Sim;
using Machines.Sim.Story;
using Machines.Sim.World;

namespace Machines.Tests.Story;

/// <summary>
/// The crash planet's fog of war (Machines.Sim.Story.StoryFog; play test 2026-12-12, A1-01): a grid of cells the Locator
/// uncovers as it goes and farther with its scanner's pulse, kept in the run (in its checksum) and carried on in the
/// story's options, so that a checkpoint started again shows the map as far as it was seen.
/// </summary>
public class StoryFogTests
{
    private static readonly Lazy<GameData> DataLoader = new(() => GameData.Load(RepoPaths.OriginalDataFolder()));

    private static GameWorld Act(int checkpoint, string seen = "", string chapter = StoryOptions.Act1, int seed = 5) =>
        MatchSetup.Create(DataLoader.Value, StoryOptions.ScenarioOf(chapter), StoryOptions.PlanetOf(chapter),
            new Dictionary<Race, Controller> { [Race.Red] = Controller.Player, [Race.Blue] = Controller.Ai }, seed,
            new MatchOptions { Story = new StoryOptions { Chapter = chapter, Checkpoint = checkpoint, Seen = seen }, FogOfWar = false });

    private static void Run(GameWorld world, float seconds)
    {
        for (var i = 0; i < seconds * GameWorld.TicksPerSecond; i++)
            world.Step();
    }

    [Fact]
    public void A_place_uncovers_the_cells_round_it_and_what_is_seen_is_read_back_from_its_text()
    {
        var fog = new StoryFog();
        Assert.False(fog.Any);
        Assert.False(fog.Uncover(new Vector2(100, 100), 200));
        Assert.Equal("", fog.Text);

        fog.Open(3000, 2000);
        Assert.Equal((63, 42), (fog.Columns, fog.Rows));
        Assert.Equal(0, fog.Count);
        Assert.Equal("", fog.Text);
        var at = new Vector2(1000, 1000);
        Assert.True(fog.Uncover(at, StoryFog.Sight));
        Assert.True(fog.SeenAt(at));
        Assert.True(fog.SeenAt(at + new Vector2(StoryFog.Sight - StoryFog.Cell, 0)));
        Assert.False(fog.SeenAt(at + new Vector2(StoryFog.Sight + StoryFog.Cell, 0)));
        Assert.False(fog.SeenAt(new Vector2(-5, 1000)));
        // Seen stays seen, and the same place again uncovers nothing new.
        Assert.False(fog.Uncover(at, StoryFog.Sight));
        // At the map's edge and beyond it nothing breaks; a place uncovers its own cell even with no reach.
        Assert.True(fog.Uncover(new Vector2(2990, 1990), 0));
        fog.Uncover(new Vector2(-400, 5000), 300);

        var again = new StoryFog();
        again.Open(3000, 2000, fog.Text);
        Assert.Equal(fog.Count, again.Count);
        Assert.Equal(fog.Fingerprint(), again.Fingerprint());
        for (var row = 0; row < fog.Rows; row++)
            for (var column = 0; column < fog.Columns; column++)
                Assert.Equal(fog.Seen(column, row), again.Seen(column, row));
        // The text is short enough for the options of a match: a whole map seen is under a kilobyte.
        fog.Uncover(new Vector2(1500, 1000), 5000);
        Assert.Equal(fog.Columns * fog.Rows, fog.Count);
        Assert.True(fog.Text.Length < 1000, $"{fog.Text.Length} characters");

        // The text of another map's grid, or a broken one, is nothing seen.
        var other = new StoryFog();
        other.Open(2000, 2000, fog.Text);
        Assert.Equal(0, other.Count);
        other.Open(3000, 2000, "63x42:not base64 at all");
        Assert.Equal(0, other.Count);
        other.Open(3000, 2000, "63x42:AAAA");
        Assert.Equal(0, other.Count);
    }

    [Fact]
    public void The_Locator_uncovers_the_map_as_it_goes_and_farther_with_its_pulse()
    {
        var world = Act(3);
        var run = world.Story!;
        Assert.True(run.Fog.Any);
        Assert.Equal(0, run.Fog.Count);
        Run(world, 1);
        var locator = world.HeroOf(run.Locator)!;
        var start = locator.Position;
        Assert.True(run.Fog.SeenAt(start));
        Assert.True(run.Fog.SeenAt(start + new Vector2(0, -(StoryFog.Sight - StoryFog.Cell))));
        // The graveyard is far off: not seen from the pod.
        Assert.False(run.Fog.SeenAt(Act1.GraveyardMiddle));
        var atPod = run.Fog.Count;

        // Only the Locator uncovers it: a Grunt set down on the graveyard shows nothing.
        var ike = world.HeroOf(run.Seats[1])!;
        ike.Position = Act1.GraveyardMiddle;
        ike.Path.Clear();
        world.Step();
        Assert.False(run.Fog.SeenAt(Act1.GraveyardMiddle));

        // Gone there, the Locator has seen the place, and the pod's ground stays seen.
        locator.Position = Act1.GraveyardMiddle;
        locator.Path.Clear();
        Run(world, 0.5f);
        Assert.True(run.Fog.SeenAt(Act1.GraveyardMiddle));
        Assert.True(run.Fog.SeenAt(start));
        var walked = run.Fog.Count;
        Assert.True(walked > atPod);

        // The scanner's pulse reaches farther than the Locator sees.
        var reach = world.ScannerReach(locator) + StoryFog.PulseBeyond;
        var far = Act1.GraveyardMiddle + new Vector2(reach - StoryFog.Cell, 0);
        Assert.False(run.Fog.SeenAt(far));
        world.Issue(new WiredSpecialCommand(Race.Red));
        Run(world, 0.5f);
        Assert.Empty(world.Rejected);
        Assert.True(run.Fog.SeenAt(far), $"the pulse (reach {world.ScannerReach(locator):0} m) left {far} dark");
        Assert.True(run.Fog.Count > walked);
    }

    [Fact]
    public void A_checkpoint_started_again_with_what_was_seen_shows_the_same_map()
    {
        var world = Act(3);
        var run = world.Story!;
        var locator = world.HeroOf(run.Locator)!;
        locator.Position = Act1.GraveyardMiddle;
        locator.Path.Clear();
        Run(world, 0.5f);
        var seen = run.Fog.Text;
        Assert.NotEqual("", seen);

        // As the host's save carries it on: in the options of the next match, act 2's too (the same planet).
        foreach (var chapter in new[] { StoryOptions.Act1, StoryOptions.Act2 })
        {
            var again = Act(chapter == StoryOptions.Act1 ? 3 : 0, seen, chapter).Story!;
            Assert.Equal(run.Fog.Count, again.Fog.Count);
            Assert.True(again.Fog.SeenAt(Act1.GraveyardMiddle));
        }
        // On a deck there is no fog, whatever the options carry (the tomb only hands it on).
        Assert.False(Act(0, seen, StoryOptions.Prologue).Story!.Fog.Any);
    }

    [Fact]
    public void The_fog_is_in_the_runs_checksum()
    {
        var plain = Act(3);
        var seen = Act(3);
        Assert.Equal(plain.Story!.Fingerprint(), seen.Story!.Fingerprint());
        seen.Story!.Fog.Uncover(Act1.Mast, StoryFog.Sight);
        Assert.NotEqual(plain.Story!.Fingerprint(), seen.Story!.Fingerprint());

        // Two matches of the same options and seed stay the same tick for tick, the fog with them.
        var text = seen.Story!.Fog.Text;
        var (a, b) = (Act(3, text), Act(3, text));
        for (var tick = 0; tick < 3 * GameWorld.TicksPerSecond; tick++)
        {
            a.Step();
            b.Step();
            Assert.Equal(a.Story!.Fingerprint(), b.Story!.Fingerprint());
        }
        Assert.Equal(a.Story!.Fog.Text, b.Story!.Fog.Text);
        // A match that starts with other things seen is another match.
        Assert.NotEqual(Act(3).Story!.Fingerprint(), Act(3, text).Story!.Fingerprint());
    }

    [Fact]
    public void What_was_seen_is_part_of_the_storys_options_and_goes_over_the_wire_with_them()
    {
        var fog = new StoryFog();
        fog.Open(3000, 3000);
        fog.Uncover(new Vector2(600, 2500), 300);
        var options = new StoryOptions { Chapter = StoryOptions.Act1, Checkpoint = 3, Seen = fog.Text };
        Assert.NotEqual(options, options with { Seen = "" });
        Assert.Equal(options, options with { Seen = new string(fog.Text.AsSpan()) });

        var match = new MatchInfo(StoryOptions.Act1, "wrackoede", new MatchOptions { Story = options, FogOfWar = false }, 3, 2,
            [new MatchPlayer(1, "Host", Race.Red, Race.Red, Ai: false, PlayerId.Of(Race.Red))]);
        var back = (MatchStarted)NetJson.Decode(NetJson.Encode(new MatchStarted(match)));
        Assert.Equal(options, back.Match.Options.Story);
        Assert.Equal(fog.Text, back.Match.Options.Story!.Seen);
    }

    [Fact]
    public void The_hosts_save_keeps_what_was_seen_and_the_next_match_starts_with_it()
    {
        var world = Act(3);
        var run = world.Story!;
        Run(world, 0.5f);
        // The view writes the run's Seen into saves/story.json (StoryHud.FollowFog, a checkpoint, a start from one).
        var progress = Machines.Game.StoryProgress.FromJson("""{ "CheckpointVersion": 2, "Chapter": "akt1", "Checkpoint": 3, "Begun": ["prolog", "akt1"] }""")!;
        Assert.Equal("", progress.Seen);
        progress.Seen = run.Seen;
        var json = System.Text.Json.JsonSerializer.Serialize(progress);
        var loaded = Machines.Game.StoryProgress.FromJson(json)!;
        Assert.Equal(run.Fog.Text, loaded.Seen);

        // Acts 1 and 2 start with it; the prologue, which comes before the planet, with nothing.
        Assert.Equal(run.Fog.Text, loaded.Options(StoryOptions.Act1, 3).Seen);
        Assert.Equal(run.Fog.Text, loaded.Options(StoryOptions.Act2, 0).Seen);
        Assert.Equal("", loaded.Options(StoryOptions.Prologue, 0).Seen);
        var again = Act(3, loaded.Options(StoryOptions.Act1, 3).Seen).Story!;
        Assert.Equal(run.Fog.Count, again.Fog.Count);

        // A deck's run has no fog of its own and hands on what it was given (the tomb, between two visits of act 1).
        var deck = new StoryRun(new StoryOptions { Chapter = StoryOptions.Tomb, Seen = run.Fog.Text });
        Assert.Equal(run.Fog.Text, deck.Seen);
        Assert.Equal(run.Fog.Text, run.Seen);
    }
}
