using Machines.Import.Model;
using Machines.Sim.Survival;
using Machines.Sim.World;

namespace Machines.Sim.Story;

/// <summary>How a story chapter came to its end.</summary>
public enum StoryEnding
{
    /// <summary>The Locator fell: the chapter starts again from its last checkpoint.</summary>
    LocatorLost,

    /// <summary>The countdown ran out before the pod was away: the ship took the trio down with it (from the last checkpoint again).</summary>
    Crashed,

    /// <summary>The trio got away: the chapter is won.</summary>
    Escaped,

    /// <summary>The trio left the deck by one of its exits (<see cref="StoryRun.Exit"/>): the story goes on on another deck.</summary>
    Left,
}

/// <summary>
/// A chapter of the story under way: where it stands (its section and checkpoint), what the director has set (flags and
/// timers) and who sits where. The heroes themselves are Wired's, borrowed through a <see cref="WiredRun"/> in phase
/// <see cref="WiredPhase.Story"/>, as a battle borrows them. Everything here changes on the world's ticks or by commands,
/// so co-op peers, recordings and skipped cutscenes agree; all of it goes into the checksum (<see cref="Fingerprint"/>).
/// </summary>
public sealed class StoryRun(StoryOptions options)
{
    public StoryOptions Options { get; } = options;

    /// <summary>The checkpoint the match started from (<see cref="StoryOptions.Checkpoint"/>), and the last one reached since.</summary>
    public int Checkpoint { get; set; } = options.Checkpoint;

    /// <summary>The section of the chapter the trio is in (docs/STORY.md numbers them from 1).</summary>
    public int Section { get; set; } = 1;

    /// <summary>The seats, in order: the Locator, Ike, Bob (<see cref="StorySeats"/>).</summary>
    public List<PlayerId> Seats { get; } = [];

    /// <summary>The Locator's player: the host's person.</summary>
    public PlayerId Locator => Seats[0];

    /// <summary>
    /// The Grunts' seats the computer plays now, in id order: a bot's seat nobody joined, and one whose person left (co-op,
    /// GameWorld.StoryCoop). Their heroes are the companions' (plan WP-F); a person who joins or comes back takes theirs over.
    /// </summary>
    public SortedSet<PlayerId> Bots { get; } = [];

    /// <summary>What the director has noted (a door hacked, a scare played), by name.</summary>
    public SortedSet<string> Flags { get; } = new(StringComparer.Ordinal);

    /// <summary>The director's clocks, by name: the game time each runs out.</summary>
    public SortedDictionary<string, float> Timers { get; } = new(StringComparer.Ordinal);

    /// <summary>How the chapter ended; null while it lasts.</summary>
    public StoryEnding? Ending { get; set; }

    public bool Over => Ending is not null;

    /// <summary>The exit the trio left the deck by (<see cref="StoryEnding.Left"/>): where it leads; null until then.</summary>
    public StoryExit? Exit { get; set; }

    /// <summary>The chapter's hacks: what can be hacked, the boards under way, what is done (<see cref="HackDesk"/>).</summary>
    public HackDesk Hacks { get; } = new();

    /// <summary>The chapter's stealth: the ship's seekers and their suspicion, the heroes' signatures, lamps and lights (<see cref="StorySight"/>).</summary>
    public StorySight Sight { get; } = new();

    /// <summary>The companions: each Grunt's orders and job, rams' stuns, noises (<see cref="StoryCrew"/>; plan WP-F).</summary>
    public StoryCrew Crew { get; } = new();

    /// <summary>The trio's drives: walking pace, the sprint, its heat (<see cref="StoryDrive"/>).</summary>
    public StoryDrives Drives { get; } = new();

    /// <summary>
    /// The Grunts' radio barks, the newest last (line id, speaker, tick): only the computer's Grunts bark. The director turns
    /// those of each tick into the story's lines; <see cref="CompanionBarks.English"/> has their subtitles.
    /// </summary>
    public IReadOnlyList<StoryBark> Barks => Crew.Barks;

    /// <summary>The Notabschaltung's clocks: the Locator shut down, the cable held (<see cref="StoryReserve"/>).</summary>
    public StoryReserve Reserve { get; } = new();

    /// <summary>Stage 7's parts, each filled by its package (plan stufe7 §4): section 2's stealth, the armoury's waves, the escape's pack, hazards and harm budget.</summary>
    public StoryStealth Stealth { get; } = new();

    public StoryWaves Waves { get; } = new();

    /// <summary>The armoury's explosive barrels and what Old Iron's armour has held off (play test 2026-12-12, P-14).</summary>
    public StoryBarrels Barrels { get; } = new();

    public StoryPack Pack { get; } = new();

    public StoryHazards Hazards { get; } = new();

    public StoryBudget Budget { get; } = new();

    /// <summary>The spots to use on open ground (act 1; <see cref="StoryField"/>).</summary>
    public StoryField Field { get; } = new();

    /// <summary>Act 2's squad: the clamps still holding their machines, the recruits freed from them (<see cref="StorySquad"/>).</summary>
    public StorySquad Squad { get; } = new();

    /// <summary>The wreckage that comes down on act 1's plain by day: its clock and the pieces on their way (<see cref="StorySkyfall"/>).</summary>
    public StorySkyfall Skyfall { get; } = new();

    /// <summary>Act 2's base at the pod: the Dozer, the fabricator, the sites, the searchlights, the night's raid (<see cref="StoryBase"/>).</summary>
    public StoryBase Base { get; } = new();

    /// <summary>What the harm seam keeps (GameWorld.StoryHarm: the Thresher's counted shots).</summary>
    public StoryHarm Harm { get; } = new();

    /// <summary>The map's fog of war on the crash planet, uncovered by the Locator (<see cref="StoryFog"/>).</summary>
    public StoryFog Fog { get; } = new();

    /// <summary>
    /// What the story has seen of the crash planet's map as things stand, for the host's save and the next match's options
    /// (<see cref="StoryOptions.Seen"/>): the fog's cells on the crash planet; on a deck, which has no fog, what the options
    /// carried in (the tomb hands it on to act 1).
    /// </summary>
    public string Seen => Fog.Any ? Fog.Text : Options.Seen;

    /// <summary>
    /// What the Locator stripped and marked in the wreck (plan stufe7 §7: <c>chassis:grunt2</c>, <c>weapon:ELECTRIC_CHARGE</c>).
    /// A chapter after the prologue starts with what the host's story kept (<see cref="StoryOptions.Salvage"/>); the prologue
    /// fills it afresh, as its stash's beat counts what it holds.
    /// </summary>
    public SortedSet<string> Salvage { get; } = new(options.Chapter == StoryOptions.Prologue ? [] : options.Salvage, StringComparer.Ordinal);

    /// <summary>
    /// The BMUs the trio has gathered from the foes' wrecks and not yet spent (<see cref="StoryScrap"/>; after the prologue): a
    /// chapter after the prologue starts with what the host's story carried in (<see cref="StoryOptions.Scrap"/>).
    /// </summary>
    public float Scrap { get; set; } = options.Chapter == StoryOptions.Prologue ? 0 : MathF.Max(0, options.Scrap);

    /// <summary>
    /// Where the story goes on from here in another chapter, once a beat says so (act 1 into the tomb and out again,
    /// Then.Travel): its chapter, checkpoint and entry. The view starts it as a checkpoint is started again, with what the
    /// story kept and the BMUs carried. Null while the trio stays.
    /// </summary>
    public (string Chapter, int Checkpoint, string? Entry)? Travel { get; internal set; }

    /// <summary>
    /// Machines the story keeps from falling (the tomb's guardian): by id, the hit points no hit takes them under. A hit
    /// that would is cut to leave them so many (GameWorld.StoryHarmSeam).
    /// </summary>
    public SortedDictionary<int, int> Spared { get; } = [];

    /// <summary>The chapter's director: its script and what it keeps between ticks (<see cref="StoryDirector"/>).</summary>
    public StoryDirector Director { get; } = new(options.Unscripted ? [] : StoryScripts.Of(options.Chapter));

    /// <summary>A fingerprint of the run for the world's checksum.</summary>
    public long Fingerprint()
    {
        var hash = new WiredHash();
        hash.Mix(Options.Chapter);
        hash.Mix(Checkpoint);
        hash.Mix(Section);
        hash.Mix(Ending is { } ending ? (int)ending : -1);
        foreach (var seat in Seats)
            hash.Mix(seat.Value);
        hash.Mix(Bots.Count);
        foreach (var bot in Bots)
            hash.Mix(bot.Value);
        foreach (var flag in Flags)
            hash.Mix(flag);
        foreach (var (name, at) in Timers)
        {
            hash.Mix(name);
            hash.Mix(BitConverter.SingleToInt32Bits(at));
        }
        hash.Mix(Hacks.Fingerprint());
        hash.Mix(Sight.Fingerprint());
        hash.Mix(Crew.Fingerprint());
        hash.Mix(Drives.Fingerprint());
        hash.Mix(Director.Fingerprint());
        hash.Mix(Reserve.Fingerprint());
        hash.Mix(Stealth.Fingerprint());
        hash.Mix(Waves.Fingerprint());
        hash.Mix(Pack.Fingerprint());
        hash.Mix(Hazards.Fingerprint());
        hash.Mix(Budget.Fingerprint());
        // Only once the seam keeps anything, so a run that never uses it keeps its checksum.
        if (Harm.Any)
            hash.Mix(Harm.Fingerprint());
        if (Field.Any)
            hash.Mix(Field.Fingerprint());
        if (Squad.Any)
            hash.Mix(Squad.Fingerprint());
        if (Skyfall.Any)
            hash.Mix(Skyfall.Fingerprint());
        if (Base.Any)
            hash.Mix(Base.Fingerprint());
        if (Fog.Any)
            hash.Mix(Fog.Fingerprint());
        if (Barrels.Any)
            hash.Mix(Barrels.Fingerprint());
        foreach (var (id, floor) in Spared)
        {
            hash.Mix(id);
            hash.Mix(floor);
        }
        if (Travel is { } travel)
            hash.Mix(travel.Chapter + "@" + travel.Checkpoint + travel.Entry);
        foreach (var part in Salvage)
            hash.Mix(part);
        // Only for a run that came in by an exit or left by one, so every other keeps its checksum.
        if (Options.Entry.Length > 0)
            hash.Mix(Options.Entry);
        if (Exit is { } exit)
        {
            hash.Mix(exit.Chapter);
            hash.Mix(exit.Entry);
        }
        // Only once there is any, so a run that never gathers scrap keeps its checksum.
        if (Scrap != 0)
            hash.Mix(BitConverter.SingleToInt32Bits(Scrap));
        return hash.Value;
    }
}
