using System.Numerics;
using Machines.Import.Model;
using Machines.Sim.Survival;
using Machines.Sim.World;

namespace Machines.Sim.Story;

/// <summary>
/// A hack under way or left off, at one target: its boards, the one being played, who is at it (null while nobody is) and
/// with which hero, and when the firewall steps next. A hack walked away from keeps its board and its trace-back, so it
/// goes on where it was left; one traced (the alarm) starts again on a new board.
/// </summary>
public sealed class HackSession(string target, HackKind kind)
{
    public string Target { get; } = target;

    public HackKind Kind { get; } = kind;

    public IReadOnlyList<HackSpec> Boards { get; } = HackSpec.Boards(kind);

    /// <summary>The board being played, from 0.</summary>
    public int Stage { get; internal set; }

    /// <summary>The board being played; null until the hack is first opened, and again after an alarm.</summary>
    public HackPuzzle? Puzzle { get; internal set; }

    /// <summary>The player at the board, or null while nobody is.</summary>
    public PlayerId? Hacker { get; internal set; }

    /// <summary>The hacking hero's actor id, while someone is at it.</summary>
    public int Hero { get; internal set; }

    /// <summary>The world's tick of the firewall's next step.</summary>
    public int NextPulse { get; internal set; }

    /// <summary>The story broke the hack off (the Reapers bursting into the core chamber): the board stands, no turn goes in.</summary>
    public bool Broken { get; internal set; }

    /// <summary>
    /// The target holds its board (<see cref="HackSpec.HoldAt"/>: the core's last from 90 % on): no turn goes in that would
    /// win it, and it fights back, turning a tile out of place every <see cref="GameWorld.KnockTicks"/> the board lies at its
    /// hold; the hacker's turns mend it at no trace-back, and while it lies at its hold the probe pulls data
    /// (<see cref="Pulled"/>), until the story breaks the hack off.
    /// </summary>
    public bool Held { get; internal set; }

    /// <summary>How much of what lies past the hold the probe has pulled while the board lay at it: 0 to 1, never quite there.</summary>
    public float Pulled { get; internal set; }

    /// <summary>The world's tick of the held board's next knock.</summary>
    public int NextKnock { get; internal set; }

    /// <summary>The tile the target last turned out of place, -1 before any, and the world's tick it did.</summary>
    public int Knocked { get; internal set; } = -1;

    public int KnockedTick { get; internal set; }

    /// <summary>How many times its trace-back ran full.</summary>
    public int Alarms { get; internal set; }

    public bool Open => Hacker is not null;

    /// <summary>
    /// How far the whole hack has come, its boards counted: 0 to 1; a held board counts as far as its hold and what was
    /// pulled past it.
    /// </summary>
    public float Progress => Math.Clamp((Stage + (Held ? Boards[Stage].HoldAt + (1 - Boards[Stage].HoldAt) * Pulled : Puzzle?.Progress ?? 0)) / Boards.Count, 0, 1);

    /// <summary>
    /// Whether the board lies as far as its hold: solved as far as <see cref="HackSpec.HoldAt"/>, and once held, with nothing
    /// left to turn but what would win it (a held board at its hold pulls, and is knocked).
    /// </summary>
    public bool AtHold => Puzzle is { } puzzle && Boards[Stage].HoldAt is > 0 and var hold
        && (Held ? NextTurn() is null : puzzle.Progress >= hold);

    /// <summary>
    /// The next turn of the board's own solution that the world takes: on a held board not the one that would win it. Null
    /// when there is none (a held board lying at its hold, waiting for the next knock).
    /// </summary>
    public (int Cell, bool Clockwise)? NextTurn()
    {
        if (Puzzle is not { } puzzle)
            return null;
        foreach (var turn in puzzle.SolutionTurns())
            if (!Held || puzzle.Copy().Turn(turn.Cell, turn.Clockwise) is not { Complete: true })
                return turn;
        return null;
    }

    internal long Fingerprint()
    {
        var hash = new WiredHash();
        hash.Mix(Target);
        hash.Mix((int)Kind);
        hash.Mix(Stage);
        hash.Mix(Puzzle?.Fingerprint() ?? -1);
        hash.Mix(Hacker?.Value ?? -1);
        hash.Mix(Hero);
        hash.Mix(NextPulse);
        hash.Mix((Broken ? 1 : 0) | (Held ? 2 : 0));
        hash.Mix(BitConverter.SingleToInt32Bits(Pulled));
        hash.Mix(NextKnock);
        hash.Mix(Knocked);
        hash.Mix(KnockedTick);
        hash.Mix(Alarms);
        return hash.Value;
    }
}

/// <summary>
/// The hacks of a story chapter (docs/STORY.md, Hacken): what can be hacked and what it is (the deck's markers by their
/// names and tags, or what the director registers), the hacks under way, those done, and the last alarm, which raises the
/// hacker's signature (plan WP-D). Kept in the <see cref="StoryRun"/>, changed only on the world's ticks and by the story's
/// hack commands, so co-op peers, recordings and saves agree.
/// </summary>
public sealed class HackDesk
{
    /// <summary>The prologue's targets by their deck markers' names (data/planets/prolog/prolog.deck).</summary>
    public static readonly IReadOnlyDictionary<string, HackKind> Prologue = new Dictionary<string, HackKind>(StringComparer.Ordinal)
    {
        ["clamp_l7"] = HackKind.Clamp,
        ["terminal_ike"] = HackKind.Grunt,
        ["terminal_bob"] = HackKind.Grunt,
        ["hack_s"] = HackKind.Door,
        ["hack_h"] = HackKind.Door,
        // Section 2's noise terminal in the switch room (design-stealth §2.2): a 3×3 board, F rattles when it is done.
        ["hack_noise"] = HackKind.Door,
        ["hack_d5"] = HackKind.Door,
        ["hack_core"] = HackKind.Core,
        // The shutter X's panel in the gallery (design-escape §3 C3): open only once it came down on one of the trio.
        ["hack_x"] = HackKind.Door,
        // Door P's panel in the Notgang (play test 2026-11-25): the breach jams P, and the Locator hacks it open with the pack behind.
        ["hack_p"] = HackKind.Door,
        ["pod_3_hatch"] = HackKind.Pod,
    };

    /// <summary>Targets the director added or changed, with where they are; they win over the deck's markers.</summary>
    public SortedDictionary<string, (HackKind Kind, Vector2 Position)> Registered { get; } = new(StringComparer.Ordinal);

    /// <summary>Targets the director has closed for now (a door already open, a Grunt not yet reachable).</summary>
    public SortedSet<string> Locked { get; } = new(StringComparer.Ordinal);

    public SortedDictionary<string, HackSession> Sessions { get; } = new(StringComparer.Ordinal);

    /// <summary>The targets hacked, in the order of their names.</summary>
    public SortedSet<string> Done { get; } = new(StringComparer.Ordinal);

    /// <summary>The world's tick of the last alarm (a trace-back run full), -1 before any.</summary>
    public int LastAlarmTick { get; internal set; } = -1;

    /// <summary>Who set off the last alarm.</summary>
    public PlayerId? LastAlarmBy { get; internal set; }

    /// <summary>The hack a player is at, if any.</summary>
    public HackSession? OpenBy(PlayerId player) => Sessions.Values.FirstOrDefault(s => s.Hacker == player);

    public HackSession? Session(string target) => Sessions.GetValueOrDefault(target);

    /// <summary>What a target is and where, or null when it is none (registered first, then the prologue's markers on the deck).</summary>
    public (HackKind Kind, Vector2 Position)? Find(string target, Deck? deck)
    {
        if (Registered.TryGetValue(target, out var known))
            return known;
        if (deck is null || !Prologue.TryGetValue(target, out var kind) || deck.Markers.FirstOrDefault(m => m.Name == target) is not { } marker)
            return null;
        return (kind, marker.Position);
    }

    /// <summary>Every target there is to hack on the deck, with where it is: for the client's prompt and its scripted checks.</summary>
    public IEnumerable<(string Target, HackKind Kind, Vector2 Position)> Targets(Deck? deck)
    {
        var names = new SortedSet<string>(Registered.Keys, StringComparer.Ordinal);
        if (deck is not null)
            names.UnionWith(Prologue.Keys.Where(name => deck.Markers.Any(m => m.Name == name)));
        foreach (var name in names)
            if (Find(name, deck) is { } found)
                yield return (name, found.Kind, found.Position);
    }

    internal long Fingerprint()
    {
        var hash = new WiredHash();
        foreach (var (name, (kind, at)) in Registered)
        {
            hash.Mix(name);
            hash.Mix((int)kind);
            hash.Mix(BitConverter.SingleToInt32Bits(at.X));
            hash.Mix(BitConverter.SingleToInt32Bits(at.Y));
        }
        foreach (var name in Locked)
            hash.Mix(name);
        foreach (var session in Sessions.Values)
            hash.Mix(session.Fingerprint());
        foreach (var name in Done)
            hash.Mix(name);
        hash.Mix(LastAlarmTick);
        hash.Mix(LastAlarmBy?.Value ?? -1);
        return hash.Value;
    }
}
