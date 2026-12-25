using Machines.Import.Model;
using Machines.Sim;
using Machines.Sim.Story;
using Machines.Sim.World;
using Machines.Tests.Sim;

namespace Machines.Tests.Story;

/// <summary>
/// The decks of the chapters after the prologue (data/planets/&lt;chapter&gt;/, built by tools/deck/build.mjs from the plans
/// in tools/deck/plans): greyboxes without a script yet. Each must load as a story chapter: the trio at its spawns on
/// free floor, every door standing open so the deck can be walked (StoryScripts.SetUp), and every room the Locator's.
/// </summary>
public class GreyboxDeckTests
{
    private static readonly Lazy<GameData> DataLoader = new(() => GameData.Load(RepoPaths.OriginalDataFolder()));

    /// <summary>
    /// Every deck of the remake's own planets that has no script yet: not the prologue's, and not one a chapter plays on
    /// (the tomb of act 1, grabkammer), which keeps its doors as its script sets them and the light its own view gives it.
    /// </summary>
    public static TheoryData<string> Chapters()
    {
        var chapters = new TheoryData<string>();
        foreach (var folder in Directory.GetDirectories(DataLoader.Value.PlanetsFolder).Order())
        {
            var name = Path.GetFileName(folder);
            if (StoryScripts.Of(name).Count == 0 && File.Exists(Path.Combine(folder, name + ".deck")))
                chapters.Add(name);
        }
        return chapters;
    }

    private static GameWorld Chapter(string chapter, string entry = "") =>
        MatchSetup.Create(DataLoader.Value, chapter, chapter,
            new Dictionary<Race, Controller> { [Race.Red] = Controller.Player, [Race.Blue] = Controller.Ai }, 3,
            new MatchOptions { Story = new StoryOptions { Chapter = chapter, Entry = entry }, FogOfWar = false });

    /// <summary>
    /// The decks hang together by their exits (StoryExits: zones tagged to=, at=): each leads to a deck that is there, and
    /// the trio comes out at that deck's way in on free floor, outside every exit of it, so it does not leave again at once.
    /// </summary>
    [Theory]
    [MemberData(nameof(Chapters))]
    public void EveryExitLeadsToADeckAndItsWayIn(string chapter)
    {
        var deck = DataLoader.Value.LoadPlanet(chapter).Deck!;
        foreach (var zone in deck.Zones)
        {
            if (StoryExits.Of(zone) is not { } exit)
                continue;
            Assert.True(File.Exists(Path.Combine(DataLoader.Value.PlanetsFolder, exit.Chapter, exit.Chapter + ".deck")), $"{chapter}: {zone.Name} leads to {exit.Chapter}");
            var there = DataLoader.Value.LoadPlanet(exit.Chapter).Deck!;
            var starts = StorySeats.StartsOn(there, exit.Entry);
            for (var i = 0; i < StorySeats.Count; i++)
            {
                if (exit.Entry.Length > 0)
                    Assert.Equal($"arrive_{exit.Entry}_{StorySeats.Marks[i]}", starts[i].Name);
                Assert.True(there.CellAt(starts[i].Position) is DeckCell.Floor, $"{exit.Chapter}: {starts[i].Name} stands on {there.CellAt(starts[i].Position)}");
                Assert.Null(StoryExits.At(there, starts[i].Position));
            }
        }
    }

    /// <summary>
    /// Act 2 as it is walked: out of the torn-off bay to the wreck, from the wreck's stern bulkhead to the stern, and back
    /// from there to where the trio left the wreck. The Locator stepping into an exit ends the chapter as left, with where to.
    /// </summary>
    [Fact]
    public void TheLocatorWalksFromDeckToDeck()
    {
        Assert.Equal(new StoryExit("wrack", ""), Leave(Chapter("bucht"), "exit_recruits_zone"));
        Assert.Equal(new StoryExit("heck", ""), Leave(Chapter("wrack"), "exit_heck_zone"));
        Assert.Equal(new StoryExit("wrack", "heck"), Leave(Chapter("heck"), "exit_hub_zone"));

        // Back in the wreck the trio stands at the way in from the stern, and stays in the chapter.
        var world = Chapter("wrack", "heck");
        var story = world.Story!;
        for (var i = 0; i < StorySeats.Count; i++)
        {
            var at = world.Deck!.Marker($"arrive_heck_{StorySeats.Marks[i]}").Position;
            Assert.True((world.HeroOf(story.Seats[i])!.Position - at).Length() < 1);
        }
        for (var tick = 0; tick < 10 * 30; tick++)
            world.Step();
        Assert.False(story.Over);
    }

    /// <summary>
    /// Each deck has its own light (its .look file, game/scripts/DeckLook.cs), and the file reads: one that did not would
    /// only warn in the game and leave the deck in the ship's light.
    /// </summary>
    [Theory]
    [MemberData(nameof(Chapters))]
    public void EveryDeckHasALookThatReads(string chapter)
    {
        var file = Path.Combine(DataLoader.Value.PlanetsFolder, chapter, chapter + ".look");
        Assert.True(File.Exists(file), $"{chapter} has no look");
        var look = Machines.Game.DeckLook.Parse(File.ReadAllText(file));
        Assert.NotEqual(Machines.Game.DeckLook.Ship, look);
        Assert.True(look.FogEnd > look.FogBegin);
    }

    [Fact]
    public void ALookReadsItsLinesOverTheShipsLight()
    {
        var look = Machines.Game.DeckLook.Parse("// ice\nambient 0.1 0.2 0.3 2\nglow 0.5 0.6 0.7 // no energy given\nfog 30 200\n");
        Assert.Equal(new System.Numerics.Vector3(0.1f, 0.2f, 0.3f), look.Ambient);
        Assert.Equal(2, look.AmbientEnergy);
        Assert.Equal(1, look.GlowEnergy);
        Assert.Equal((30f, 200f), (look.FogBegin, look.FogEnd));
        Assert.Equal(Machines.Game.DeckLook.Ship.Lamp, look.Lamp);
        Assert.Throws<FormatException>(() => Machines.Game.DeckLook.Parse("ambient 0.1 0.2"));
        Assert.Throws<FormatException>(() => Machines.Game.DeckLook.Parse("fog 200 30"));
        Assert.Throws<FormatException>(() => Machines.Game.DeckLook.Parse("lamp red 0 0"));
    }

    /// <summary>Sets the Locator into an exit of the chapter's deck and tells where the chapter ended to.</summary>
    private static StoryExit? Leave(GameWorld world, string zone)
    {
        var story = world.Story!;
        var exit = world.Deck!.Zone(zone)!;
        for (var tick = 0; tick < 30; tick++)
            world.Step();
        Assert.False(story.Over);
        world.HeroOf(story.Locator)!.Position = (exit.Min + exit.Max) / 2;
        world.Step();
        Assert.Equal(StoryEnding.Left, story.Ending);
        world.Step();
        Assert.Equal(Race.Red, world.Winner);
        return story.Exit;
    }

    [Theory]
    [MemberData(nameof(Chapters))]
    public void AGreyboxLoadsAsAChapterWithItsDoorsOpen(string chapter)
    {
        var world = Chapter(chapter);
        var deck = world.Deck!;
        Assert.Equal(chapter, deck.Name);
        Assert.Empty(StoryScripts.Of(chapter));

        var story = world.Story!;
        Assert.Equal(StorySeats.Count, story.Seats.Count);
        for (var i = 0; i < StorySeats.Count; i++)
        {
            var hero = world.HeroOf(story.Seats[i])!;
            Assert.True((hero.Position - deck.Marker(StorySeats.Spawns[i]).Position).Length() < 1, $"{StorySeats.Spawns[i]} of {chapter}");
        }
        Assert.All(deck.Doors, door => Assert.False(world.DoorClosed(door.Letter), $"door {door.Letter} of {chapter}"));

        // A minute of the chapter runs: nothing of the story's parts trips over a deck that is not the prologue's.
        for (var tick = 0; tick < 60 * 30; tick++)
            world.Step();
        Assert.False(story.Over);
    }
}
