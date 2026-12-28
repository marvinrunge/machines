using System.Numerics;
using System.Text.Json;
using System.Text.Json.Serialization;
using Machines.Import.Model;

namespace Machines.Sim.Survival;

/// <summary>A building of an arena: where its middle stands, in the simulation's metres, and its quarter turn in degrees (0: its door towards +X, 90: towards +Y).</summary>
public sealed record ArenaPlace(float X, float Y, int Turn = 0)
{
    [JsonIgnore]
    public Vector2 Position => new(X, Y);
}

/// <summary>A point of a lane's way, in the simulation's metres.</summary>
public sealed record ArenaPoint(float X, float Y)
{
    [JsonIgnore]
    public Vector2 Position => new(X, Y);
}

/// <summary>What a team has of a lane: its gate and its towers, the one furthest out first.</summary>
public sealed record ArenaLaneSide(ArenaPlace Gate, IReadOnlyList<ArenaPlace> Towers);

/// <summary>
/// A lane: the way its troops march, from before team A's base to before team B's (team B's troops go it backwards), and
/// what stands along it for each team.
/// </summary>
public sealed record ArenaLane(string Name, IReadOnlyList<ArenaPoint> Way, ArenaLaneSide A, ArenaLaneSide B);

/// <summary>A team's base: its core (a pod), the towers that guard it, and how near the core its heroes shop and mend.</summary>
public sealed record ArenaBase(ArenaPlace Core, IReadOnlyList<ArenaPlace> Towers, float ShopRadius = 55);

/// <summary>A place in the middle ground that a team takes by standing in its circle.</summary>
public sealed record ArenaCapture(string Name, float X, float Y, float Radius = 16)
{
    [JsonIgnore]
    public Vector2 Position => new(X, Y);
}

/// <summary>Where the neutral boss stands, looking <paramref name="Turn"/> degrees, and how far from there it goes after anyone.</summary>
public sealed record ArenaLair(float X, float Y, int Turn = 0, float Leash = 55)
{
    [JsonIgnore]
    public Vector2 Position => new(X, Y);
}

/// <summary>
/// The ground of an arena as data: bases, lanes, towers, gates, the points in the middle and the boss' lair on some planet.
/// It lies beside the remake's own maps as <c>data/maps/&lt;scenario&gt;.arena.json</c> (renders/concepts/arena/map-format.md
/// says how to write one), so that a new map needs no code but its line in <see cref="ArenaCatalogue.Maps"/>.
/// </summary>
public sealed record ArenaMap
{
    /// <summary>The race of each team and the one the boss belongs to; the scenario needs a section for the first two.</summary>
    public Race TeamA { get; init; } = Race.Red;

    public Race TeamB { get; init; } = Race.Blue;

    public Race Neutral { get; init; } = Race.Yellow;

    public required ArenaBase BaseA { get; init; }

    public required ArenaBase BaseB { get; init; }

    public required IReadOnlyList<ArenaLane> Lanes { get; init; }

    public required IReadOnlyList<ArenaCapture> Points { get; init; }

    public required ArenaLair Boss { get; init; }

    public ArenaBase Base(int team) => team == 0 ? BaseA : BaseB;

    private static readonly JsonSerializerOptions Format = new(JsonSerializerDefaults.Web)
    {
        Converters = { new JsonStringEnumConverter() },
        ReadCommentHandling = JsonCommentHandling.Skip,
        AllowTrailingCommas = true,
    };

    /// <summary>The arena on a scenario's ground, or null where none is written down.</summary>
    public static ArenaMap? Load(GameData data, string scenario)
    {
        var file = Path.Combine(data.MapsFolder, scenario + ".arena.json");
        return File.Exists(file) ? JsonSerializer.Deserialize<ArenaMap>(File.ReadAllText(file), Format) : null;
    }
}
