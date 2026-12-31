using System.Runtime.CompilerServices;
using System.Text.Json;
using System.Text.Json.Serialization;
using System.Text.Json.Serialization.Metadata;
using Machines.Sim.World;

namespace Machines.Net;

/// <summary>
/// JSON for messages and the simulation's commands. Every <see cref="Command"/> record in the simulation is
/// known by its type name, so new commands need no registration here. Floats round-trip exactly, which
/// lockstep relies on: every world must carry out bit-identical commands.
/// </summary>
public static class NetJson
{
    /// <summary>
    /// Bump when messages or commands change incompatibly; the relay refuses other versions. 11: battles (heroes in rooms, the
    /// options' Battle). 12: Wired's chassis specials (special, tower and scrap commands). 13: players apart from races (turns,
    /// checksums, leaving and coming back by player; seats with their race, several a race; recordings stamped with it).
    /// 14: relay-paced bundles (P2: the relay keeps the beat and sends a bundle a tick; lag marks, late joins, seat keys,
    /// rebuilds from the relay's log; recordings may hold joins and lag marks). 15: the story (its options in a match, story
    /// rooms of three seats, bots' seats of the trio, story commands, every <c>StoryCommand</c> found here as any other).
    /// 16: fitted bodies (the options' FittedBodies: machines stand and are hit in bodies fitted to their models in every
    /// mode, so a client of 15 would play another match; main's 15 is the same change without the story). 17: the
    /// computers' skirmish rules and the heroes' gun arcs (the options' SkirmishAi, a client of 16 would play the computers
    /// as before; and a sighted hero without an upper body angles its guns within their arcs, <see cref="MatchOptions.HeroGunArc"/>,
    /// recordings whose options do not name them play without); main's 16 is the same change without the story.
    /// 18: story stage 7 (checkpoints 0–14, the prologue's new sim: the Notabschaltung, the stage's state in the checksum),
    /// so the story relay refuses a build from before it. 19: the first play test's Thresher (his round at 0.16 of his speed,
    /// and he walks as a crab: GameWorld.Crabs), so a client of 18 would walk him otherwise. 20: the escape's Kühlschlange
    /// (four lanes east of the buried Notgang, the gas main beside Y, six minutes on the countdown) and story spawns kept on their side
    /// of a wall, so a client of 19 would play another deck. 21: the crawl ducts 3 m wide instead of 4 (only L-7 fits, a Grunt
    /// standing at a mouth plainly does not), so a client of 20 would play another deck. 22: the escape's obstacles (0.8.1:
    /// the Kühlschlange's crate walls, door P jammed by the breach and hacked open, Ike calling and shooting the gas main, the
    /// escape only after the armoury's waves), so a client of 21 would play another escape. 23: the original AI (the options'
    /// OriginalAi: a computer's factory builds on an empty bank as the 1999 game's did), so a client of 22 would play the
    /// computers without it. 24: the computers' economy (the options' SkirmishEconomy: carriers by need, smelters, mines
    /// first, locators round the pod, a hold that lets go, research by need), so a client of 23 would play the computers as before.
    /// 25: the computers' late game (the options' SkirmishLateGame: squads built again, waves, better fighters on every level,
    /// the factories they need), so a client of 24 would play the computers without it. 26: the hard computers' war (the options' SkirmishWar: one army,
    /// bands that win, a base defended, more factories), so a client of 25 would play them without it.
    /// 27: the Demon Warlord and what his virus does (the options' DemonWarlord), so a client of 26 could not build him.
    /// 28: carriers put down whole ore and the superweapons can be switched off (the options' WholeOre: a carrier waiting at a
    /// full bank no longer keeps it full on nothing; Superweapons: off, nobody has the ion cannon or the nuclear silo), so a
    /// client of 27 would play another economy and know nothing of a room without superweapons.
    /// 29: two labs may research the same item at once (the options' SharedResearch, as in the original), so a client of 28
    /// would refuse the second lab's order.
    /// 30: Wired's Imperator, Manta and Bumblebee with their automatic mounts (three more places in a hero's loadout, guns
    /// that fire by themselves, the key that holds them), so a client of 29 could neither show nor play them, and bots that
    /// pick from the longer list would be other bots there; and a hero's own colours (<see cref="Machines.Sim.Survival.HeroPaint"/>),
    /// which a relay of 29 would drop on their way to the others; and the arena (the battle options' Arena, the way home, the
    /// rooms' mode "arena"), added while no release and no relay spoke 30 yet.
    /// 31: the arena's heroes grow along a line (the arena options' Growth, a hero's Variant, the commands for its abilities and
    /// its choices), so a client of 30 would play the arena without all of it.
    /// 32: a player's technicians come out of their labs when ordered (the options' LeaveLabs), so a client of 31 would leave
    /// them inside; and machines fire from the middle of their bodies (TallShots), so that a client of 31 would hold its fire
    /// where one of 32 shoots over a ridge; machines of one side get past each other in a crowd (Crowds); an arena's
    /// turrets stand three times as big (ArenaOptions.TurretSize); and a skirmish's computers renew their mines and
    /// machines (SkirmishRenewal); gliders fly over rocks (OverRock); and the arena's abilities work as reworked on 2026-12-29
    /// (a steady beam and a recoil shot set off by the trigger, turrets that are built, walls that close the way, mines in store).
    /// 33: heroes driven in one direction (the options' Builds: modules with two values each, six places and a core in the
    /// arena, critical hits and hits past the armour) and shots from the height of the guns (ShotsFromGuns), so a client of 32 would neither sell nor work them.
    /// 34: the Hailstorm (ballista6) and the salvo launcher (MULTI_LAUNCHER8) in Wired's and Battle's catalogues, so a client of 33 could neither show nor play it.
    /// </summary>
    public const int Protocol = 34;

    public static readonly JsonSerializerOptions Options = Create();

    // A bundle or a piece of the log goes to every member of a room: encoded once, for as long as the message lives.
    private static readonly ConditionalWeakTable<NetMessage, byte[]> Encoded = new();

    /// <summary>
    /// The message as JSON. A <see cref="Bundle"/> or <see cref="LogPart"/> is encoded once and the same bytes are given to
    /// every caller after, so they must not be changed.
    /// </summary>
    public static byte[] Encode(NetMessage message) => message is Bundle or LogPart
        ? Encoded.GetValue(message, static shared => Serialize(shared))
        : Serialize(message);

    public static NetMessage Decode(ReadOnlySpan<byte> json) =>
        JsonSerializer.Deserialize<NetMessage>(json, Options) ?? throw new JsonException("empty message");

    private static byte[] Serialize(NetMessage message) => JsonSerializer.SerializeToUtf8Bytes(message, Options);

    private static JsonSerializerOptions Create()
    {
        var resolver = new DefaultJsonTypeInfoResolver();
        resolver.Modifiers.Add(info =>
        {
            if (info.Type == typeof(Turn))
            {
                // What only bundle mode fills in is left out where it is not filled in: a turn of a recording, and every turn
                // inside a bundle, reads as it did before (the defaults come back from the constructor when read).
                foreach (var property in info.Properties)
                {
                    property.ShouldSerialize = property.Name switch
                    {
                        nameof(Turn.Seen) or nameof(Turn.Asked) => static (_, value) => value is not -1L,
                        nameof(Turn.Held) => static (_, value) => value is not 0,
                        _ => property.ShouldSerialize,
                    };
                }
                return;
            }
            if (info.Type == typeof(PlayerLeft))
            {
                // A plain leave reads as before P2: in a recording's presence, and in every bundle where it is no lag or rebuild.
                foreach (var property in info.Properties.Where(p => p.Name == nameof(PlayerLeft.Why)))
                    property.ShouldSerialize = static (_, value) => value is not LeaveReason.Left;
                return;
            }
            if (info.Type == typeof(DriveCommand))
            {
                // The story's sprint goes only where it is held: every other drive reads, and is written, as before it was.
                foreach (var property in info.Properties.Where(p => p.Name == nameof(DriveCommand.Sprint)))
                    property.ShouldSerialize = static (_, value) => value is true;
                return;
            }
            if (info.Type != typeof(Command))
                return;
            info.PolymorphismOptions = new JsonPolymorphismOptions { TypeDiscriminatorPropertyName = "$command" };
            foreach (var type in typeof(Command).Assembly.GetTypes()
                         .Where(t => t.IsSubclassOf(typeof(Command)) && !t.IsAbstract)
                         .OrderBy(t => t.Name, StringComparer.Ordinal))
                info.PolymorphismOptions.DerivedTypes.Add(new JsonDerivedType(type, type.Name));
        });
        return new JsonSerializerOptions
        {
            TypeInfoResolver = resolver,
            // Vector2 keeps its coordinates in fields.
            IncludeFields = true,
            Converters = { new JsonStringEnumConverter(), new PlayerIdConverter() },
        };
    }
}

/// <summary>A <see cref="PlayerId"/> as its bare number, also where it keys a dictionary.</summary>
public sealed class PlayerIdConverter : JsonConverter<PlayerId>
{
    public override PlayerId Read(ref Utf8JsonReader reader, Type typeToConvert, JsonSerializerOptions options) => new(reader.GetInt32());

    public override void Write(Utf8JsonWriter writer, PlayerId value, JsonSerializerOptions options) => writer.WriteNumberValue(value.Value);

    public override PlayerId ReadAsPropertyName(ref Utf8JsonReader reader, Type typeToConvert, JsonSerializerOptions options) =>
        new(int.Parse(reader.GetString() ?? throw new JsonException("a player without a number"), System.Globalization.CultureInfo.InvariantCulture));

    public override void WriteAsPropertyName(Utf8JsonWriter writer, PlayerId value, JsonSerializerOptions options) =>
        writer.WritePropertyName(value.Value.ToString(System.Globalization.CultureInfo.InvariantCulture));
}
