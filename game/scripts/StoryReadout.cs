using System.Numerics;
using Machines.Import.Model;
using Machines.Sim.Story;
using Machines.Sim.World;

namespace Machines.Game;

/// <summary>What a Grunt of the trio is about, for its card.</summary>
public enum GruntDoing
{
    Following,
    Waiting,
    Moving,
    /// <summary>Drawing the hunters off, loud on purpose.</summary>
    Distracting,
    /// <summary>A scrap heap until the Locator puts it together.</summary>
    Down,
    /// <summary>Still switched off in its clamp, before the Locator hacks it awake.</summary>
    Dormant,
    Idle,
}

/// <summary>
/// One of the trio beside the player's own hero: its seat, the name its card shows (<see cref="StoryReadout.CardName"/>: a
/// Grunt's with its person's behind it), its health 0 to 1, what it is about, whether a person plays it, and how far off it is.
/// </summary>
public readonly record struct GruntReadout(PlayerId Seat, string Name, float Health, GruntDoing Doing, bool Person, float? Distance)
{
    /// <summary>Its machine (the scrap heap while it is down), for its label over it in the view; null when there is none.</summary>
    public int? Actor { get; init; }

    /// <summary>Where that machine stands on the deck.</summary>
    public Vector2? Position { get; init; }
}

/// <summary>A machine the motion tracker picks up: where it is, which way it lies from the hero (radians, 0 east, counter-clockwise as the sim's angles) and how far.</summary>
public readonly record struct TrackerContact(Vector2 Position, float Bearing, float Distance);

/// <summary>What the player can do where the hero stands.</summary>
public enum StoryPromptKind
{
    /// <summary>A door, a terminal, a clamp, the core, a pod: the hacking board opens.</summary>
    Hack,
    /// <summary>The weapon on its rack.</summary>
    Take,
    /// <summary>A hatch.</summary>
    Use,
    /// <summary>A gate's switch, held down.</summary>
    Hold,
    /// <summary>A Grunt down beside the hero, put together by holding the key.</summary>
    Revive,
}

/// <summary>A prompt under the sight: what can be done and to what (a marker of the deck, or a Grunt's name), how far off.</summary>
public readonly record struct StoryPrompt(StoryPromptKind Kind, string Target, float Distance);

/// <summary>
/// What the HUD of a story chapter reads off the world at one moment, as plain figures, free of Godot so that a test can hold
/// each of them against the simulation (as <see cref="WiredReadout"/> is for Wired): the chapter and its checkpoint, the
/// player's hero, the objective and the way there through the deck, the signature, the motion tracker's contacts, the alarm
/// and the countdown, the others of the trio, what can be done where the hero stands, and how the chapter ended. What the
/// director sets it reads through <see cref="StoryMarks"/>.
/// </summary>
public sealed record StoryReadout
{
    /// <summary>The Locator's name, which the story gives it: never the name of the person who plays it.</summary>
    public const string LocatorName = "L-7";

    /// <summary>How far the motion tracker reaches, in metres.</summary>
    public const float TrackerRange = 60;

    /// <summary>How near a marker the hero must stand for its prompt, in metres; a downed Grunt is put together from a little further.</summary>
    public const float PromptReach = 3, ReviveReach = 4;

    /// <summary>The Locator's own clamp, which it hacks itself out of first.</summary>
    public const string OwnClamp = "clamp_l7";

    public required string Chapter { get; init; }

    public required int Checkpoint { get; init; }

    public required int Section { get; init; }

    /// <summary>The player's hero's name: <see cref="LocatorName"/> for the Locator's seat, else Ike or Bob (<see cref="NameOf"/>).</summary>
    public required string HeroName { get; init; }

    /// <summary>Whether the player plays the Locator.</summary>
    public required bool IsLocator { get; init; }

    /// <summary>The hero's health and armour, 0 to 1; 0 while it is down or gone.</summary>
    public required float Health { get; init; }

    public required float Armour { get; init; }

    /// <summary>The objective's line (English: the HUD translates it); null while there is none.</summary>
    public required string? Objective { get; init; }

    /// <summary>Where the objective lies, and how far it is from the hero as the crow flies.</summary>
    public required Vector2? ObjectivePlace { get; init; }

    public required float? ObjectiveDistance { get; init; }

    /// <summary>The goals an objective of several points at (<see cref="StoryMarks.Goals"/>: act 1's open middle), each its name (English) and where it lies.</summary>
    public IReadOnlyList<(string Name, Vector2 At)> Goals { get; init; } = [];

    /// <summary>
    /// Where the machines are that the survivors' radio gives away, whatever the distance: act 1's roamers once the radio mast
    /// is hacked (<see cref="Act1.MastDone"/>), which talk on the net they listen in on.
    /// </summary>
    public IReadOnlyList<Vector2> Radio { get; init; } = [];

    /// <summary>The waypoints through the deck to the objective, the next first (<see cref="DeckRoute"/>); empty when it lies in sight or there is no way.</summary>
    public required IReadOnlyList<Vector2> Waypoints { get; init; }

    /// <summary>How far the way to the objective is through the deck, in metres; null without one.</summary>
    public required int? WayLength { get; init; }

    /// <summary>How loud and visible the hero is, 0 (still, dark) to 1 (firing).</summary>
    public required float Signature { get; init; }

    /// <summary>A hunter sees the trio.</summary>
    public required bool Spotted { get; init; }

    /// <summary>What moves within <see cref="TrackerRange"/> of the hero, of the ship's machines, nearest first.</summary>
    public required IReadOnlyList<TrackerContact> Contacts { get; init; }

    public required bool Alarm { get; init; }

    /// <summary>The seconds left on the countdown to the crash, and its share left, while it runs.</summary>
    public required float? CountdownLeft { get; init; }

    public required float? CountdownShare { get; init; }

    /// <summary>The others of the trio, in seat order.</summary>
    public required IReadOnlyList<GruntReadout> Grunts { get; init; }

    /// <summary>What the hero can do where it stands, nearest first.</summary>
    public required IReadOnlyList<StoryPrompt> Prompts { get; init; }

    /// <summary>The Locator's HUD boots in its clamp (<see cref="StoryMarks.Boot"/>).</summary>
    public required bool Boot { get; init; }

    /// <summary>Seconds into the boot while it runs (game time since the director's beat <c>boot</c>, as Prologue.BootSteps counts); null otherwise.</summary>
    public float? BootSeconds { get; init; }

    /// <summary>The Locator's player skipped the boot (<see cref="StoryMarks.BootSkip"/>).</summary>
    public bool BootSkipped { get; init; }

    /// <summary>
    /// Where the Commander's squad is while it is on its way to the core chamber (<see cref="StoryMarks.Squad"/>): the HUD
    /// points at it; null otherwise.
    /// </summary>
    public Vector2? Squad { get; init; }

    /// <summary>How the chapter ended; null while it lasts.</summary>
    public required StoryEnding? Ending { get; init; }

    /// <summary>The hero's drive (<see cref="StoryDrive"/>): its heat 0 to 1, overheated, sprinting now, and whether the sprint is free at all.</summary>
    public float DriveHeat { get; init; }

    public bool DriveHot { get; init; }

    public bool Sprinting { get; init; }

    public bool SprintFree { get; init; }

    /// <summary>Whether the hero's lamp is on (GameWorld.StoryLampOn); off without a hero.</summary>
    public bool LampOn { get; init; }

    /// <summary>The game time the hero's scanner last sent out its pulse in this match; null while it never has.</summary>
    public float? PulsedAt { get; init; }

    /// <summary>How much the trio has found so far in this match (<see cref="StoryMarks.Found"/>).</summary>
    public int Found { get; init; }

    /// <summary>
    /// The figures for a player of a story; null without a story or for a player without a seat in it. With the player's
    /// <paramref name="look"/> (radians as a facing; the view's yaw) the prompts are of what it looks at only (UseLook).
    /// </summary>
    public static StoryReadout? Of(GameWorld world, PlayerId player, DeckRoute? route = null, float look = float.NaN)
    {
        if (world.Story is not { } run || !run.Seats.Contains(player))
            return null;
        var hero = world.HeroOf(player);
        var seat = run.Seats.IndexOf(player);
        var objective = StoryMarks.Objective(run);
        // On the crash planet (acts 1 and 2) on Hard nothing marks where to go: the trio searches the open ground by its
        // own eyes, the objective's words alone say what for. On Easy and Normal it is marked as on a deck (StoryOptions.MarksTheWay).
        var marked = run.Options.MarksTheWay;
        var place = marked ? StoryMarks.Locate(world.Deck, objective?.Place) : null;
        var waypoints = hero is not null && place is { } goal && route is not null ? route.Chain(hero.Position, goal) : [];
        var countdown = run.Timers.TryGetValue(StoryMarks.Countdown, out var ends) ? MathF.Max(0, ends - world.Time) : (float?)null;
        var from = run.Timers.TryGetValue(StoryMarks.CountdownFrom, out var began) ? began : (float?)null;
        return new StoryReadout
        {
            Chapter = run.Options.Chapter,
            Checkpoint = run.Checkpoint,
            Section = run.Section,
            HeroName = NameOf(run, player),
            IsLocator = seat == 0,
            Health = hero is null ? 0 : Share(hero.HitPoints, hero.MaxHitPoints),
            Armour = hero is null ? 0 : Share(hero.Armour, hero.MaxArmour),
            Objective = objective?.Text,
            ObjectivePlace = place,
            ObjectiveDistance = hero is not null && place is { } at ? Vector2.Distance(hero.Position, at) : null,
            Goals = !marked ? [] : StoryMarks.Goals(run).Select(g => (g.Name, StoryMarks.Locate(world.Deck, g.Place))).Where(g => g.Item2 is not null)
                .Select(g => (g.Name, g.Item2!.Value)).ToList(),
            Waypoints = waypoints,
            WayLength = hero is not null && waypoints.Count > 0 ? route!.Steps(hero.Position) : null,
            Signature = hero is null ? 0 : SignatureOf(world, player, hero),
            Spotted = run.Flags.Contains(StoryMarks.Spotted),
            Contacts = hero is null ? [] : ContactsOf(world, run, hero),
            Radio = !run.Flags.Contains(Act1.MastDone) ? []
                : Act1.Roamers.SelectMany(r => run.Director.Of(world, r.Role)).Where(m => !m.IsDead).Select(m => m.Position).ToList(),
            Alarm = run.Flags.Contains(StoryMarks.Alarm),
            CountdownLeft = countdown,
            CountdownShare = countdown is { } left && from is { } start && ends > start ? Math.Clamp(left / (ends - start), 0, 1) : null,
            Grunts = run.Seats.Where(s => s != player).Select(s => GruntOf(world, run, s, hero)).ToList(),
            Prompts = hero is null ? [] : PromptsOf(world, run, seat, hero, look),
            Boot = run.Flags.Contains(StoryMarks.Boot),
            BootSeconds = run.Flags.Contains(StoryMarks.Boot) && run.Director.Fired.TryGetValue("boot", out var booted) ? world.Time - booted : null,
            BootSkipped = run.Flags.Contains(StoryMarks.BootSkip),
            Ending = run.Ending,
            DriveHeat = hero is not null && world.StoryDriveOf(hero.Id) is { } heat ? heat.Heat : 0,
            DriveHot = hero is not null && world.StoryDriveOf(hero.Id) is { Blocked: true },
            Sprinting = hero is not null && world.StoryDriveOf(hero.Id) is { Sprinting: true },
            SprintFree = world.StorySprintFree,
            LampOn = hero is not null && world.StoryLampOn(hero.Id),
            PulsedAt = world.Wired?.Heroes.GetValueOrDefault(player) is { } pulser && !float.IsNegativeInfinity(pulser.LocateReadyAt)
                ? pulser.LocateReadyAt - Machines.Sim.Survival.WiredBalance.LocateCooldown : null,
            Found = StoryMarks.Found(run),
            Squad = run.Flags.Contains(StoryMarks.Squad)
                ? run.Director.Of(world, Prologue.CommanderRole).Concat(run.Director.Of(world, Prologue.ReaperRole)).FirstOrDefault()?.Position
                : null,
        };
    }

    /// <summary>
    /// A seat's hero as the story names it: the Locator is always <see cref="LocatorName"/>, the Grunts are Ike and Bob
    /// (<see cref="StorySeats.Names"/>), whoever plays them and whatever their rows are called (play test 2026-12-12, G-01:
    /// nobody names them any more). The player's own plate and the prompts say it, as the subtitles do.
    /// </summary>
    public static string NameOf(StoryRun run, PlayerId seat) => run.Seats.IndexOf(seat) switch
    {
        0 => LocatorName,
        var at and > 0 when at < StorySeats.Names.Count => StorySeats.Names[at],
        _ => seat.ToString(),
    };

    /// <summary>
    /// A seat's name on its card beside the player's own hero, and on its label in the view: the Locator's is
    /// <see cref="LocatorName"/>; a Grunt's its own with the name of the person playing it behind it, "Ike (Marvin)", so
    /// that the players of a story played together tell each other apart, and its own alone while the computer plays it
    /// (<see cref="GameWorld.StorySeatName"/>; play test 2026-12-12, decision E8).
    /// </summary>
    public static string CardName(GameWorld world, StoryRun run, PlayerId seat) =>
        run.Seats.IndexOf(seat) > 0 && world.StorySeatName(seat) is { } shown ? shown : NameOf(run, seat);

    private static GruntReadout GruntOf(GameWorld world, StoryRun run, PlayerId seat, Machine? from)
    {
        var grunt = world.HeroOf(seat);
        var doing = run.Flags.Contains(StoryMarks.Dormant(seat)) ? GruntDoing.Dormant
            : grunt is null || run.Flags.Contains(StoryMarks.Down(seat)) ? GruntDoing.Down
            : run.Flags.Contains(StoryMarks.Distracting(seat)) ? GruntDoing.Distracting
            : grunt.Order switch
            {
                FollowOrder => GruntDoing.Following,
                StandGroundOrder => GruntDoing.Waiting,
                MoveOrder or ReturnOrder or AttackMoveOrder => GruntDoing.Moving,
                _ => GruntDoing.Idle,
            };
        var person = world.Players.Contains(seat) && world.Players[seat].Kind == PlayerKind.Human;
        // Down, its machine is the scrap heap the Locator puts together again (as the revive's prompt finds it).
        var body = grunt ?? world.Find<Machine>(world.Wired?.Heroes.GetValueOrDefault(seat)?.Hero ?? -1);
        return new GruntReadout(seat, CardName(world, run, seat), grunt is null || doing == GruntDoing.Down ? 0 : Share(grunt.HitPoints, grunt.MaxHitPoints), doing, person,
            body is not null && from is not null ? Vector2.Distance(body.Position, from.Position) : null)
        {
            Actor = body?.Id,
            Position = body?.Position,
        };
    }

    /// <summary>
    /// How loud and visible a hero is: still and dark it is all but gone, moving it shows by its speed (half that, creeping),
    /// and just after a shot it is plain. The sim's own signature (GameWorld.StorySignature, by which the seekers hear and
    /// see it) adds the lamp, the scanner's pulse, a hack's alarm and the Grunts' wheels; the meter shows the higher of the
    /// two, so it answers the stick at once and the rest as the sim has it.
    /// </summary>
    public static float SignatureOf(GameWorld world, PlayerId player, Machine hero)
    {
        var level = MathF.Max(InputSignature(world, player, hero), world.StorySignature(hero.Id));
        return Math.Clamp(level, 0, 1);
    }

    private static float InputSignature(GameWorld world, PlayerId player, Machine hero)
    {
        var level = 0.05f;
        if (world.DriveInput.TryGetValue(hero.Id, out var drive))
            level += 0.5f * MathF.Max(MathF.Abs(drive.Forward), MathF.Abs(drive.Strafe)) * (drive.Slow ? 0.5f : 1);
        else if (hero.Path.Count > hero.PathIndex)
            level += 0.5f;
        // The sprint's whining drive is heard on top (StorySight.Sprint).
        if (world.StoryDriveOf(hero.Id) is { Sprinting: true })
            level += StorySight.Sprint;
        if (world.Wired?.Heroes.GetValueOrDefault(player) is { } state && world.Time - state.LastShotAt < 3)
            level = 1;
        return Math.Clamp(level, 0, 1);
    }

    /// <summary>The ship's machines moving within the tracker's reach, nearest first: the tracker hears movement, not what stands still.</summary>
    private static List<TrackerContact> ContactsOf(GameWorld world, StoryRun run, Machine hero) =>
        world.Machines
            .Where(m => !m.IsDead && m.Inside is null && m.Race != run.Options.Race && Moving(world, m))
            .Select(m => (Way: m.Position - hero.Position, Machine: m))
            .Where(c => c.Way.Length() <= TrackerRange)
            .OrderBy(c => c.Way.LengthSquared()).ThenBy(c => c.Machine.Id)
            .Select(c => new TrackerContact(c.Machine.Position, MathF.Atan2(c.Way.Y, c.Way.X), c.Way.Length()))
            .ToList();

    private static bool Moving(GameWorld world, Machine machine) =>
        machine.Path.Count > machine.PathIndex
        || world.DriveInput.TryGetValue(machine.Id, out var drive) && (drive.Forward != 0 || drive.Strafe != 0 || drive.Turn != 0);

    /// <summary>What the hero can do where it stands: markers of the deck still to be done within reach, and Grunts down beside it.</summary>
    private static List<StoryPrompt> PromptsOf(GameWorld world, StoryRun run, int seat, Machine hero, float look)
    {
        var prompts = new List<StoryPrompt>();
        if (world.Deck is { } deck)
        {
            foreach (var marker in deck.Markers)
            {
                var distance = Vector2.Distance(marker.Position, hero.Position);
                if (distance > PromptReach || run.Flags.Contains(StoryMarks.Done(marker.Name)) || KindOf(marker, seat, run, deck) is not { } kind
                    || !UseLook.Looks(hero.Position, look, marker.Position, 0, hero.Radius))
                    continue;
                prompts.Add(new StoryPrompt(kind, marker.Name, distance));
            }
        }
        // Only the Locator puts a Grunt together.
        if (seat == 0)
        {
            foreach (var other in run.Seats.Skip(1))
            {
                if (!run.Flags.Contains(StoryMarks.Down(other)) || world.Find<Machine>(world.Wired?.Heroes.GetValueOrDefault(other)?.Hero ?? -1) is not { } wreck)
                    continue;
                var distance = Vector2.Distance(wreck.Position, hero.Position);
                if (distance <= ReviveReach && UseLook.Looks(hero.Position, look, wreck.Position, wreck.Radius, hero.Radius))
                    prompts.Add(new StoryPrompt(StoryPromptKind.Revive, NameOf(run, other), distance));
            }
        }
        return prompts.OrderBy(p => p.Distance).ThenBy(p => p.Target, StringComparer.Ordinal).ToList();
    }

    /// <summary>
    /// What a marker offers to a seat: hacking is the Locator's, holding a switch anyone's. A hack done, closed for now, or
    /// broken off by the story (the core after Erwischt: its link is cut) offers nothing (the key would not take it); a hatch
    /// that is a hack offers the hack first and its use once hacked.
    /// </summary>
    private static StoryPromptKind? KindOf(DeckMarker marker, int seat, StoryRun run, Deck deck)
    {
        bool Tagged(string tag) => marker.Tags.Contains(tag);
        if (seat == 0 && run.Hacks.Find(marker.Name, deck) is not null && !run.Hacks.Done.Contains(marker.Name))
            return run.Hacks.Locked.Contains(marker.Name) || run.Hacks.Session(marker.Name) is { Broken: true } ? null : StoryPromptKind.Hack;
        if (seat == 0 && (Tagged("hack") || Tagged("terminal") || marker.Name == OwnClamp))
            return null;
        if (seat == 0 && Tagged("pickup"))
            return StoryPromptKind.Take;
        if (seat == 0 && Tagged("hatch"))
            return StoryPromptKind.Use;
        return Tagged("switch") ? StoryPromptKind.Hold : null;
    }

    private static float Share(float part, float whole) => whole <= 0 ? 0 : Math.Clamp(part / whole, 0, 1);
}

/// <summary>
/// When the story's HUD reminds the Locator's player of the scanner's pulse on open ground (play test 2026-12-12, A1-07:
/// what there is to find shows only after the pulse, and nothing said so): as the day begins, and again whenever nothing
/// has been found and no pulse sent for <see cref="Quiet"/> seconds. Each reminder starts the wait anew, so they are at
/// least that far apart, whatever comes between. Free of Godot and of the sim: it is told the moment's figures and keeps
/// the game time the quiet began. It is the HUD's own, a match long, as the sprint's hint is; nothing of it is in the sim.
/// </summary>
public sealed class PulseReminder
{
    /// <summary>How long nothing must have been found, and no pulse sent, for the reminder to come again, seconds.</summary>
    public const float Quiet = 240;

    /// <summary>How long the reminder stays if the pulse is not sent, seconds; sent, it goes at once.</summary>
    public const float Seconds = 30;

    // The game time the quiet began (the first look, the last find, the last pulse or the last reminder), and what was found by then.
    private float? _since;
    private int _found;

    /// <summary>
    /// Looks at the moment, a frame of the HUD: true when the reminder is to be shown now.
    /// </summary>
    /// <param name="now">The game time, seconds.</param>
    /// <param name="open">Whether it applies now (open ground by day, the Locator driven, something left to find); while not, none comes and the wait runs on.</param>
    /// <param name="found">How much has been found so far (<see cref="StoryReadout.Found"/>): any change is a find.</param>
    /// <param name="pulsedAt">The game time of the player's last pulse, if any (<see cref="StoryReadout.PulsedAt"/>).</param>
    /// <param name="atStart">Whether the first look itself reminds (the first morning), unless a pulse went out within <see cref="Quiet"/> of it.</param>
    public bool Due(float now, bool open, int found, float? pulsedAt, bool atStart)
    {
        if (!open)
            return false;
        if (_since is not { } since)
        {
            (_since, _found) = (now, found);
            return atStart && !(pulsedAt is { } before && now - before < Quiet);
        }
        if (found != _found)
            (since, _found) = (now, found);
        if (pulsedAt is { } pulsed && pulsed > since)
            since = pulsed;
        var due = now - since >= Quiet;
        _since = due ? now : since;
        return due;
    }
}
