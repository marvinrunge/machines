using Machines.Import.Model;
using Machines.Sim.World;

namespace Machines.Sim.Story;

/// <summary>
/// The settings of a story match, the remake's own: which chapter, and from which checkpoint. Part of the match options, so
/// that a recording plays the same. The chapter is the scenario and the planet: <c>data/maps/&lt;chapter&gt;.scn</c> and
/// <c>data/planets/&lt;chapter&gt;/</c> with its deck.
/// </summary>
/// <remarks>
/// The Grunts' names are no setting (play test 2026-12-12, G-01: "the names of Ike and Bob shall not be adjustable"): they
/// are Ike and Bob (<see cref="StorySeats.Names"/>). Options written while the host could name them (a room of an older
/// game, a recording, a saved game) still carry <c>IkeName</c> and <c>BobName</c> in their JSON; reading skips what this
/// record does not have, and an older game reads options written without them as "Ike" and "Bob", its own defaults.
/// So the protocol stays as it is, and two options that differ only by such names are the same options.
/// </remarks>
public sealed record StoryOptions
{
    /// <summary>The prologue, "Fehler": the Locator's escape from the mothership (docs/STORY.md, Prolog im Detail).</summary>
    public const string Prologue = "prolog";

    /// <summary>Act 1, "Gestrandet": the crash, the first night by the pod (docs/STORY.md, Akt 1 im Detail).</summary>
    public const string Act1 = "akt1";

    /// <summary>
    /// Act 2, "Das Wrack": the morning after the crater's rim, from the pod (docs/STORY.md, Akt 2 im Detail). Played on act 1's
    /// crash planet and scenario, which it shares (<see cref="ScenarioOf"/>).
    /// </summary>
    public const string Act2 = "akt2";

    /// <summary>Whether a chapter is played on the crash planet, Wracköde (acts 1 and 2).</summary>
    public static bool OnCrashPlanet(string chapter) => chapter is Act1 or Act2;

    /// <summary>
    /// The tomb of the first prototype (Machines.Sim.Story.Tomb): act 1's enclosed level at the canyon's end, a deck of its own
    /// (data/planets/grabkammer), entered from act 1 and left back into it (<see cref="StoryRun.Travel"/>). Not a chapter of
    /// the story page's list.
    /// </summary>
    public const string Tomb = "grabkammer";

    /// <summary>
    /// The old bunker under the graveyard (Machines.Sim.Story.Bunker): the other enclosed level of act 1's, a deck of its own
    /// (data/planets/bunker), entered by the lift behind the door that is shot open, and left back into act 1.
    /// </summary>
    public const string Bunker = "bunker";

    /// <summary>The planet a chapter is played on: the prologue on its deck of the same name, acts 1 and 2 on the crash planet.</summary>
    public static string PlanetOf(string chapter) => OnCrashPlanet(chapter) ? "wrackoede" : chapter;

    /// <summary>The scenario a chapter is played on: its own (data/maps/&lt;chapter&gt;.scn), act 2 act 1's.</summary>
    public static string ScenarioOf(string chapter) => chapter == Act2 ? Act1 : chapter;

    public string Chapter { get; init; } = Prologue;

    /// <summary>The checkpoint the chapter is played from: 0 is its start. A checkpoint is a fresh match, set up for it.</summary>
    public int Checkpoint { get; init; }

    /// <summary>
    /// The way the trio comes into the chapter by, when it came from another (a deck's exit, <see cref="StoryExits"/>): its
    /// heroes start at the deck's markers <c>arrive_&lt;entry&gt;_l7</c>, <c>_ike</c> and <c>_bob</c>. Empty at the chapter's
    /// own start (and for a deck that has no such markers): the spawns. On open ground, which has no markers, the chapter
    /// reads it itself: act 1's morning (checkpoint 3) with <c>tomb</c> sets the trio down before the tomb's entrance, come
    /// out of it (Act1.Tomb.cs).
    /// </summary>
    public string Entry { get; init; } = "";

    /// <summary>The trio's race; every seat of the story plays it.</summary>
    public Race Race { get; init; } = Race.Red;

    /// <summary>The ship's race: every machine that hunts the trio.</summary>
    public Race Ship { get; init; } = Race.Blue;

    /// <summary>
    /// The chapter without its director's script (tests of the sight and the companions, and checks that set their own scene
    /// up): the trio awake and free at its spawns, nothing of the ship's set down, no beats.
    /// </summary>
    public bool Unscripted { get; init; }

    /// <summary>
    /// How hard the chapter is (stufe7 §4 F item 3; design-escape's table): Normal as it always was; Easy gives the crash run
    /// <see cref="EasyCountdown"/> more at every start of its countdown. Sections read it for their own numbers (the plug's
    /// time, the deadline, the hazards). It goes to every player of a match with the rest of the options.
    /// </summary>
    public StoryDifficulty Difficulty { get; init; } = StoryDifficulty.Normal;

    /// <summary>The seconds Easy adds to the countdown at each of its starts (the Notgang and the checkpoints 12–14).</summary>
    public const float EasyCountdown = 60;

    /// <summary>
    /// Whether the HUD marks the way: the objective's place and each of its goals with a pointer and its distance, and the
    /// goals as notches on the tracker. On a deck (the prologue, the tomb) always, as it ever was, whatever the difficulty.
    /// On the crash planet (acts 1 and 2) on Easy and Normal; on Hard nothing is marked there and the objective's words
    /// alone say what for (play test 2026-12-12, A1-03, decision E4: before, the crash planet marked nothing on any
    /// difficulty, and the tester did not know where to go). The director sets the places either way.
    /// </summary>
    public bool MarksTheWay => !OnCrashPlanet(Chapter) || Difficulty != StoryDifficulty.Hard;

    /// <summary>
    /// What the host's story has kept so far (saves/story.json's Salvaged: <c>chassis:grunt2</c>, <c>weapon:ELECTRIC_CHARGE</c>
    /// ...): a chapter after the prologue starts with it in <see cref="StoryRun.Salvage"/>, its parts the trio's to wear
    /// (<see cref="StoryParts"/>). In the options, so that co-op peers and a recording start with the same.
    /// </summary>
    public IReadOnlyList<string> Salvage { get; init; } = [];

    /// <summary>
    /// The BMUs the trio carries in (saves/story.json's Scrap; user 2026-12-01: kept over checkpoints, so that gathering them
    /// for a later use, the tomb's power, is worth it): a chapter after the prologue starts with them in
    /// <see cref="StoryRun.Scrap"/>. In the options for the same reason as <see cref="Salvage"/>.
    /// </summary>
    public float Scrap { get; init; }

    /// <summary>
    /// What the host's story has seen of the crash planet's map so far (saves/story.json's Seen; <see cref="StoryFog.Text"/>):
    /// acts 1 and 2 start with it uncovered (play test 2026-12-12, A1-01: the mask belongs to the saved game). In the options
    /// for the same reason as <see cref="Salvage"/>; empty with nothing seen, and of no use to a chapter on a deck, which
    /// only carries it on (the tomb, between two visits of act 1).
    /// </summary>
    public string Seen { get; init; } = "";

    /// <summary>
    /// What each of the trio wears as it comes in, in seat order (<see cref="StoryParts.Outfit"/>: chassis and the weapon on
    /// each mounting): from another chapter's level or the host's save, so that nobody loses its kit on the way down into
    /// the tomb or the bunker and out again (play test 2026-12-16). In the options for the same reason as
    /// <see cref="Salvage"/>. Empty, and for a seat that has none: the chapter's own (<see cref="StoryParts.Dress"/>).
    /// </summary>
    public IReadOnlyList<string> Outfits { get; init; } = [];

    // The lists are compared by what it holds, not as the same list, so options that went through the net still equal the host's.
    public bool Equals(StoryOptions? other) =>
        other is not null && Chapter == other.Chapter && Checkpoint == other.Checkpoint && Race == other.Race && Ship == other.Ship
        && Unscripted == other.Unscripted && Difficulty == other.Difficulty && Salvage.SequenceEqual(other.Salvage) && Scrap == other.Scrap
        && Entry == other.Entry && Seen == other.Seen && Outfits.SequenceEqual(other.Outfits);

    public override int GetHashCode() => HashCode.Combine(Chapter, Checkpoint, Race, Ship, Unscripted, HashCode.Combine(Difficulty, Salvage.Count, Scrap, Entry, Seen, Outfits.Count));
}

/// <summary>How hard a story chapter is (<see cref="StoryOptions.Difficulty"/>).</summary>
public enum StoryDifficulty
{
    Easy,
    Normal,
    Hard,
}

/// <summary>
/// The story's three seats: the Locator first (player 1, always a person on the host), then Ike and Bob, each a person or the
/// computer (<see cref="PlayerKind.Bot"/>). They are the trio race's rows in player order.
/// </summary>
public static class StorySeats
{
    /// <summary>How many heroes a story chapter has: the Locator and the two Grunts.</summary>
    public const int Count = 3;

    /// <summary>The marker each seat starts at at checkpoint 0, in seat order.</summary>
    public static readonly IReadOnlyList<string> Spawns = ["spawn_l7", "spawn_ike", "spawn_bob"];

    /// <summary>The end of each seat's marker name, in seat order: <c>spawn_l7</c>, <c>arrive_&lt;entry&gt;_l7</c>.</summary>
    public static readonly IReadOnlyList<string> Marks = ["l7", "ike", "bob"];

    /// <summary>
    /// The marker each seat starts at on <paramref name="deck"/> when the trio comes in by <paramref name="entry"/>
    /// (<see cref="StoryOptions.Entry"/>): the deck's three arrival markers of that name, or the spawns when the entry is
    /// empty or the deck lacks one of them.
    /// </summary>
    public static IReadOnlyList<DeckMarker> StartsOn(Deck deck, string entry)
    {
        if (entry.Length > 0)
        {
            var arrivals = Marks.Select(m => deck.Markers.FirstOrDefault(k => k.Name == $"arrive_{entry}_{m}")).ToList();
            if (arrivals.All(m => m is not null))
                return arrivals!;
        }
        return Spawns.Select(deck.Marker).ToList();
    }

    /// <summary>
    /// The name each seat's hero goes by, in seat order: L-7, Ike and Bob. The Grunts' are theirs always (play test
    /// 2026-12-12, G-01): no host and no player gives them another, and the story's lines and subtitles say them whoever plays.
    /// </summary>
    public static readonly IReadOnlyList<string> Names = ["L-7", "Ike", "Bob"];

    /// <summary>
    /// A Grunt as a card of the HUD and the lobby's list show it: by its name, and while a person plays it with that
    /// person's name behind it, "Ike (Marvin)" (play test 2026-12-12, decision E8); alone when <paramref name="person"/> is
    /// null or blank, the computer's.
    /// </summary>
    public static string Shown(string grunt, string? person) => string.IsNullOrWhiteSpace(person) ? grunt : $"{grunt} ({person.Trim()})";

    /// <summary>The chassis (WiredCatalogue) each seat wears, in seat order: Geo Locator 1 (as heroes have it tuned), then Grunt 1 twice.</summary>
    public static readonly IReadOnlyList<string> Chassis = ["geo1", "grunt1", "grunt1"];

    /// <summary>The seats of the story, in order: the trio race's rows by id.</summary>
    public static IReadOnlyList<PlayerId> Of(PlayerTable players, Race race) => players.PlayersOf(race).Take(Count).ToList();

    /// <summary>
    /// The players of a story match: the given rows of the trio's race (a person or the computer each, at most three), a bot
    /// named after its Grunt (<see cref="Names"/>) for every seat no row fills, and the ship's race as the computer's; rows of
    /// other races are left out.
    /// </summary>
    /// <exception cref="ArgumentException">More than three rows of the trio's race, or none that is a person.</exception>
    public static PlayerTable Seated(PlayerTable given, StoryOptions story)
    {
        var trio = given.Rows.Where(r => r.Race == story.Race).OrderBy(r => r.Id).ToList();
        if (trio.Count > Count)
            throw new ArgumentException($"a story has {Count} seats, not {trio.Count}");
        if (trio.Count > 0 && trio[0].Kind != PlayerKind.Human)
            throw new ArgumentException("the Locator's seat is a person's");
        var rows = trio.Select(r => r with { Kind = r.Kind == PlayerKind.Ai ? PlayerKind.Bot : r.Kind }).ToList();
        var taken = given.Rows.Select(r => r.Id).ToHashSet();
        while (rows.Count < Count)
        {
            var id = rows.Count == 0 && !taken.Contains(PlayerId.Of(story.Race)) ? PlayerId.Of(story.Race) : NextFree(taken);
            taken.Add(id);
            rows.Add(new PlayerSeat(id, story.Race, rows.Count == 0 ? PlayerKind.Human : PlayerKind.Bot, Names[rows.Count]));
        }
        rows.Add(given.Rows.FirstOrDefault(r => r.Race == story.Ship) is { } ship
            ? ship with { Kind = PlayerKind.Ai }
            : new PlayerSeat(PlayerId.Of(story.Ship), story.Ship, PlayerKind.Ai, "Ship"));
        return new PlayerTable(rows);
    }

    /// <summary>The lowest id from 4 up that nobody has (ids 0 to 3 are each race's first player's).</summary>
    private static PlayerId NextFree(HashSet<PlayerId> taken)
    {
        for (var id = 4; id < PlayerId.Most; id++)
        {
            if (!taken.Contains(new PlayerId(id)))
                return new PlayerId(id);
        }
        throw new ArgumentException("no player id is left");
    }
}
