namespace Machines.Sim.Story;

/// <summary>
/// A map of the story that is not a deck: a scenario of the remake's own (<c>data/maps/&lt;scenario&gt;.scn</c>) on a planet
/// of the original, played as a mission with its own script (conditions, actions, the other side's AI script).
/// </summary>
public sealed record StoryMap(string Scenario, string Planet, string Title);

/// <summary>
/// The story's maps outdoors (<c>data/maps/story.txt</c>: scenario, planet and title a line). They are built from plans
/// (<c>tools/maps</c>) and kept apart from the skirmish menu's own maps (<c>maps.txt</c>).
/// </summary>
public static class StoryMaps
{
    public const string File = "story.txt";

    public static IReadOnlyList<StoryMap> Load(GameData data)
    {
        var file = Path.Combine(data.MapsFolder, File);
        if (!System.IO.File.Exists(file))
            return [];
        var maps = new List<StoryMap>();
        foreach (var line in System.IO.File.ReadLines(file))
        {
            var words = line.Split((char[]?)null, 3, StringSplitOptions.RemoveEmptyEntries);
            if (words.Length >= 2 && !words[0].StartsWith("//", StringComparison.Ordinal))
                maps.Add(new StoryMap(words[0], words[1], words.Length > 2 ? words[2].Trim() : words[0]));
        }
        return maps;
    }

    public static StoryMap? Of(GameData data, string scenario) =>
        Load(data).FirstOrDefault(m => m.Scenario.Equals(scenario, StringComparison.OrdinalIgnoreCase));
}
