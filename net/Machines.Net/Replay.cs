using System.Text.Json;
using Machines.Sim;
using Machines.Sim.World;

namespace Machines.Net;

/// <summary>
/// A recorded match: how it was set up (its players included, <see cref="MatchInfo.Players"/>), every turn that held commands
/// at the tick it ran on, and who left, came back, joined late or lagged when, each by player. Because the simulation is
/// deterministic, playing the turns back into a world built the same way shows the same match, also one played online in
/// bundle mode, played back in turn mode. Saved games are recordings too, ending where the game was saved.
/// </summary>
/// <param name="Format">The protocol the recording was saved with (<see cref="NetJson.Protocol"/>); a file from before
/// <see cref="OldestFormat"/> does not load.</param>
/// <param name="State">A saved game of the story: the world as it stood at <paramref name="Ticks"/> (<see cref="WorldState"/>,
/// packed), in place of the turns that led there; null for a recording.</param>
/// <param name="Look">With it, where the first-person view looked: its heading and pitch, radians.</param>
/// <param name="Story">With it, the story's progress as it stood then (the game's StoryProgress).</param>
public sealed record Replay(MatchInfo Match, IReadOnlyList<Turn> Turns, long Ticks, IReadOnlyList<NetMessage>? Presence = null, int Format = 0,
    byte[]? State = null, string? Story = null, IReadOnlyList<float>? Look = null)
{
    public const string Extension = ".mreplay";

    /// <summary>The oldest recordings that still play: those from 13 on, whose turns and comings and goings are by player.</summary>
    public const int OldestFormat = 13;

    /// <summary>A world's state made small for <see cref="State"/>.</summary>
    public static byte[] Pack(byte[] state)
    {
        using var packed = new MemoryStream();
        using (var into = new System.IO.Compression.BrotliStream(packed, System.IO.Compression.CompressionLevel.Fastest))
            into.Write(state);
        return packed.ToArray();
    }

    /// <summary>The saved world's state as <see cref="WorldState.Load"/> takes it.</summary>
    public byte[] UnpackedState()
    {
        using var from = new System.IO.Compression.BrotliStream(new MemoryStream(State ?? []), System.IO.Compression.CompressionMode.Decompress);
        using var state = new MemoryStream();
        from.CopyTo(state);
        return state.ToArray();
    }

    /// <summary>Writes the recording, stamped with today's protocol.</summary>
    public void Save(string path) => File.WriteAllBytes(path, JsonSerializer.SerializeToUtf8Bytes(this with { Format = NetJson.Protocol }, NetJson.Options));

    /// <summary>Reads a recording or a saved game.</summary>
    /// <exception cref="RecordingTooOldException">The file is from before <see cref="OldestFormat"/>: it can no longer be played.</exception>
    /// <exception cref="JsonException">The file is no recording.</exception>
    public static Replay Load(string path)
    {
        var json = File.ReadAllBytes(path);
        // Its stamp first, so that a file from before is told apart from a broken one whatever else changed since.
        var stamp = JsonSerializer.Deserialize<Stamp>(json, NetJson.Options) ?? throw new JsonException("empty replay");
        if (stamp.Format < OldestFormat)
            throw new RecordingTooOldException();
        var replay = JsonSerializer.Deserialize<Replay>(json, NetJson.Options) ?? throw new JsonException("empty replay");
        // A match recorded before machines had fitted bodies played with the original's circles, one recorded before the
        // computers' skirmish rules, their economy, their late game or the hard ones' war with the AI as it was, one recorded before the Demon Warlord could be built without him, one recorded before carriers put down whole ore with the bank topped up for nothing (MatchOptions.WholeOre), one recorded before two labs could research the same item at once with labs that could not (MatchOptions.SharedResearch), one recorded before technicians came out of labs with technicians that stay in (MatchOptions.LeaveLabs), one recorded before machines fired from their middles with the low line of fire (MatchOptions.TallShots), one recorded before machines of one side got past each other with crowds that wait (MatchOptions.Crowds), one recorded before the computers renewed their mines and machines without that (MatchOptions.SkirmishRenewal), and a Wired run recorded before brisk waves had
        // none; each plays back so: its options lack the field, which would otherwise read as today's default.
        var options = replay.Match.Options;
        if (stamp.Match?.Options?.FittedBodies is null)
            options = options with { FittedBodies = false };
        if (stamp.Match?.Options?.SkirmishAi is null)
            options = options with { SkirmishAi = false };
        if (stamp.Match?.Options?.SkirmishEconomy is null)
            options = options with { SkirmishEconomy = false };
        if (stamp.Match?.Options?.SkirmishLateGame is null)
            options = options with { SkirmishLateGame = false };
        if (stamp.Match?.Options?.SkirmishWar is null)
            options = options with { SkirmishWar = false };
        if (stamp.Match?.Options?.WholeOre is null)
            options = options with { WholeOre = false };
        if (stamp.Match?.Options?.SharedResearch is null)
            options = options with { SharedResearch = false };
        if (stamp.Match?.Options?.LeaveLabs is null)
            options = options with { LeaveLabs = false };
        if (stamp.Match?.Options?.TallShots is null)
            options = options with { TallShots = false };
        if (stamp.Match?.Options?.Crowds is null)
            options = options with { Crowds = false };
        // Before gliders flew over rocks they went round them (MatchOptions.OverRock).
        if (stamp.Match?.Options?.OverRock is null)
            options = options with { OverRock = false };
        // Before shots started at the guns they started at the bodies' middles (MatchOptions.ShotsFromGuns).
        if (stamp.Match?.Options?.ShotsFromGuns is null)
            options = options with { ShotsFromGuns = false };
        // Before heroes could be driven in one direction the shops had nothing for it (MatchOptions.Builds).
        if (stamp.Match?.Options?.Builds is null)
            options = options with { Builds = false };
        if (stamp.Match?.Options?.SkirmishRenewal is null)
            options = options with { SkirmishRenewal = false };
        if (stamp.Match?.Options?.DemonWarlord is null)
            options = options with { DemonWarlord = false };
        if (options.Wired is { } wired && stamp.Match?.Options?.Wired?.BriskWaves is null)
            options = options with { Wired = wired with { BriskWaves = false } };
        // A recording from before the heroes' guns had their arc plays back without it, as it was played: one stamped before
        // main's protocol 16, or one whose options do not name the arcs (the story branch's 16, fitted bodies without them).
        if (stamp.Format < GunArcFormat || stamp.Match?.Options?.HeroGunArc is null)
            options = options with { HeroGunArc = false };
        return options == replay.Match.Options ? replay : replay with { Match = replay.Match with { Options = options } };
    }

    /// <summary>
    /// The first protocol whose sighted heroes' guns angle within their arcs (<see cref="MatchOptions.HeroGunArc"/>): main's
    /// 16. The story branch's 16 was fitted bodies without them, and its recordings' options do not name the arcs.
    /// </summary>
    public const int GunArcFormat = 16;

    /// <summary>
    /// The fields of a recording read before the rest: its format, and which of the options added since its options name
    /// (machines' fitted bodies, the computers' skirmish rules, their economy, their late game and the hard ones' war, the Demon Warlord, carriers' whole ore, labs' shared research, technicians leaving labs, machines' shots from their middles, machines getting past each other in a crowd, the computers' renewal, the heroes' gun arcs, and whether a Wired
    /// run's waves are brisk ones).
    /// </summary>
    private sealed record Stamp(int Format = 0, StampedMatch? Match = null);

    private sealed record StampedMatch(StampedOptions? Options = null);

    private sealed record StampedOptions(bool? FittedBodies = null, bool? SkirmishAi = null, bool? SkirmishEconomy = null, bool? SkirmishLateGame = null, bool? SkirmishWar = null, bool? DemonWarlord = null, bool? WholeOre = null, bool? SharedResearch = null, bool? LeaveLabs = null, bool? TallShots = null, bool? Crowds = null, bool? OverRock = null, bool? SkirmishRenewal = null, bool? Builds = null, bool? ShotsFromGuns = null, bool? HeroGunArc = null, StampedWired? Wired = null);

    private sealed record StampedWired(bool? BriskWaves = null);

    /// <summary>
    /// The saved games in a folder that belong to a campaign player, which go when the player does. Files that do not
    /// read, saves from before they named their player and saves too old to play stay.
    /// </summary>
    public static List<string> CampaignSaves(string folder, string extension, string player)
    {
        var saves = new List<string>();
        if (!Directory.Exists(folder))
            return saves;
        foreach (var file in Directory.EnumerateFiles(folder, "*" + extension))
        {
            try
            {
                if (Load(file).Match.Options.Campaign?.Player == player)
                    saves.Add(file);
            }
            catch (Exception e) when (e is JsonException or IOException)
            {
            }
        }
        return saves;
    }

    /// <summary>The world the match started from: the same map, settings, players (the table the match records, in its rows' order) and seed.</summary>
    public static GameWorld BuildWorld(GameData data, MatchInfo match) =>
        MatchSetup.Create(data, match.Scenario, match.Planet, match.Table(), match.Seed, match.Options);

    /// <summary>A session that plays the recording back: every turn is in from the start.</summary>
    public LockstepSession Playback(GameWorld world) => Fill(new LockstepSession(world, local: null, Match.InputDelay));

    /// <summary>
    /// A saved game carried on: the recorded turns bring the world back to where it was saved, and from there the
    /// local player plays on. With a <see cref="State"/> nothing is played again: the world stands there already.
    /// </summary>
    public LockstepSession Resume(GameWorld world, PlayerId local) => State is not null
        ? new LockstepSession(world, local, Match.InputDelay, firstLocalTurn: Ticks)
        : Fill(new LockstepSession(world, local, Match.InputDelay, firstLocalTurn: Ticks));

    private LockstepSession Fill(LockstepSession session)
    {
        // The comings and goings first, so that players who joined late are humans of the session when their turns are
        // filled (P2 design §4.5); turns are kept by tick and player, and absences only gate them, so for a recording without
        // joins the order makes no difference.
        foreach (var change in Presence ?? [])
            session.Receive(change);
        var recorded = Turns.ToLookup(t => t.Tick);
        // Ticks without a recorded turn were empty; fill them so the session never waits.
        for (var tick = 0L; tick < Ticks; tick++)
        {
            foreach (var player in session.Humans)
                session.Receive(recorded[tick].FirstOrDefault(t => t.Player == player) ?? new Turn(tick, player, []));
        }
        return session;
    }
}

/// <summary>
/// A recording or saved game from before players were told apart from races (<see cref="Replay.OldestFormat"/>): it can no
/// longer be played. A <see cref="JsonException"/>, so that whoever already passes over a file that does not read passes
/// over this one too.
/// </summary>
public sealed class RecordingTooOldException() : JsonException(Text)
{
    /// <summary>What the player is told, in English; the game shows it in the player's language.</summary>
    public const string Text = "This recording is from an older version of the game and can no longer be played.";
}
