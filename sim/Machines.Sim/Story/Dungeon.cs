using System.Globalization;
using System.Numerics;
using Machines.Import.Model;
using Machines.Sim.World;

namespace Machines.Sim.Story;

/// <summary>
/// A level drawn in the dungeon editor (tools/dungeon; user 2026-12-17: "das dungeon build tool sollte dann wiederverwendbar
/// sein"), played from its deck alone: tools/dungeon/to-deck.mjs writes what stands where and what sets off what as tags.
/// <list type="bullet">
/// <item>A marker tagged <c>enemy unit=...</c> is a tower or a machine: a machine tagged <c>asleep</c> does nothing until
/// something wakes it (a tower behind a secret wall has nobody to shoot at until that opens), the others stand at their posts and go for the trio once they see it near.</item>
/// <item>What sets something off: a zone tagged <c>trigger</c> entered by one of the trio (<c>wait=</c> seconds later,
/// <c>again</c> at every entering), a lever (<c>use=lever</c>) pulled, a console (<c>use=console</c>) hacked, a find taken, an
/// enemy beaten.</item>
/// <item>What it does: <c>open=</c> and <c>shut=</c> the letters of doors and secret walls, <c>wake=</c> enemies. A door whose slot
/// zone is tagged <c>all</c> opens only once all that open it have been set off.</item>
/// </list>
/// What was beaten, pulled, hacked or entered is kept (<see cref="StoryRun.Salvage"/>, <c>level:fired:name</c>): come again, the
/// doors it opened stand open, and nothing it shut is shut, so nobody is ever shut in.
/// </summary>
public static class Dungeon
{
    /// <summary>The machines a drawing can hold, by the editor's names, and the towers' levels.</summary>
    private static readonly Dictionary<string, (StoryUnit? Unit, int Tower)> Units = new(StringComparer.Ordinal)
    {
        ["flame"] = (null, 1), ["gatling"] = (null, 2), ["pulse"] = (null, 3),
        ["grunt1"] = (Act1.ProtoUnit, 0),
        ["grunt2"] = (Prologue.Grunt2, 0),
        ["grunt2f"] = (new StoryUnit("AGGRESSOR", "GRUNT", 2, "L_FLAME_THROWER2"), 0),
        ["grunt3"] = (Prologue.Grunt3, 0),
        ["reaper2"] = (Prologue.Reaper2, 0),
    };

    /// <summary>How near one of the trio comes, in plain sight, before an enemy leaves its post and goes for it, metres.</summary>
    public const float WakeReach = 45;

    /// <summary>How near a secret wall a tower behind it stands at most, and how long it aims once the wall is down, seconds (and metres).</summary>
    public const float WallReach = 30, WallPause = 1;

    /// <summary>How long Use is held at a lever, seconds.</summary>
    public const float LeverSeconds = 0.6f;

    public static string Fired(string level, string name) => $"{level}:fired:{name}";

    /// <summary>The value of a <c>key=value</c> tag, or null.</summary>
    public static string? Tag(IReadOnlyList<string> tags, string key) =>
        tags.FirstOrDefault(t => t.StartsWith(key + "=", StringComparison.Ordinal))?[(key.Length + 1)..];

    /// <summary>The enemies of the deck, by their markers.</summary>
    public static IEnumerable<DeckMarker> Enemies(Deck deck) => deck.Markers.Where(m => m.Tags.Contains("enemy"));

    /// <summary>The level as the trio comes into it: its doors, its enemies but for those beaten before, its levers and consoles.</summary>
    internal static void Man(GameWorld world, StoryRun run, StoryDirector director, string level)
    {
        var deck = world.Deck!;
        foreach (var door in deck.Doors)
        {
            if (door.State == "closed")
                director.AutoDoors.Add(door.Letter);
            else if (deck.Zone($"slot_{door.Letter}")?.Tags.Contains("open") == true || Opened(run, deck, level, door.Letter) || run.Salvage.Contains(Fired(level, door.Name)))
                world.OpenDoor(door.Letter, instant: true);
        }
        var builds = 0;
        foreach (var marker in Enemies(deck))
        {
            if (run.Salvage.Contains(Fired(level, marker.Name)) || !Units.TryGetValue(Tag(marker.Tags, "unit") ?? "", out var kind))
                continue;
            if (kind.Unit is not { } unit)
            {
                director.Cast[marker.Name] = [world.AddConstruction(run.Options.Ship, marker.Position, "MISSILE_EMPLACEMENT", "TURRET", kind.Tower, (int)marker.Angle, complete: true).Id];
                continue;
            }
            new Then.Spawn(marker.Name, unit, [marker.Name], DefCon.High).Do(world, run, director);
            foreach (var machine in director.Of(world, marker.Name))
            {
                // The old Grunts are the workshop's two builds by turns.
                if (unit == Act1.ProtoUnit)
                    machine.ModelAs = builds++ % 2 == 0 ? Act1.ProtoModel : Act1.QuadModel;
                if (Asleep(run, deck, level, marker))
                    director.Held.Add(machine.Id);
            }
        }
        foreach (var marker in deck.Markers)
        {
            var fired = run.Salvage.Contains(Fired(level, marker.Name));
            switch (Tag(marker.Tags, "use"))
            {
                case "lever" when fired:
                    run.Flags.Add(StoryMarks.Done(marker.Name));
                    break;
                case "lever":
                    run.Field.Spots[marker.Name] = new StorySpot(marker.Position, LeverSeconds);
                    break;
                case "console" when fired:
                    run.Hacks.Done.Add(marker.Name);
                    break;
                case "console" when HasLinks(marker.Tags):
                    run.Hacks.Registered[marker.Name] = (HackKind.Door, marker.Position);
                    break;
            }
        }
    }

    private static bool HasLinks(IReadOnlyList<string> tags) => Tag(tags, "open") is not null || Tag(tags, "shut") is not null || Tag(tags, "wake") is not null;

    /// <summary>Everything that sets something off: the tagged zones and markers, by name.</summary>
    private static IEnumerable<(string Name, IReadOnlyList<string> Tags)> Sources(Deck deck) =>
        deck.Zones.Where(z => z.Tags.Contains("trigger")).Select(z => (z.Name, z.Tags)).Concat(deck.Markers.Select(m => (m.Name, m.Tags)));

    /// <summary>Whether a door has been opened by what was set off: by one of its openers, or by all of them where it wants all.</summary>
    private static bool Opened(StoryRun run, Deck deck, string level, char letter)
    {
        var openers = Sources(deck).Where(s => Tag(s.Tags, "open")?.Contains(letter) == true).Select(s => run.Salvage.Contains(Fired(level, s.Name))).ToList();
        return openers.Count > 0 && (deck.Zone($"slot_{letter}")?.Tags.Contains("all") == true ? openers.All(f => f) : openers.Any(f => f));
    }

    private static bool Asleep(StoryRun run, Deck deck, string level, DeckMarker marker) => marker.Tags.Contains("asleep")
        && !Sources(deck).Any(s => run.Salvage.Contains(Fired(level, s.Name)) && Tag(s.Tags, "wake")?.Split(',').Contains(marker.Name) == true);

    /// <summary>A few times a second: what the trio did since is set off, and the enemies that see it near leave their posts.</summary>
    internal static void Step(GameWorld world, StoryRun run, StoryDirector director, string level)
    {
        var deck = world.Deck!;
        var heroes = StoryTrigger.Heroes(world, run, StoryWho.AnyHero).Where(h => !h.IsDead).ToList();
        foreach (var zone in deck.Zones.Where(z => z.Tags.Contains("trigger")))
        {
            var (again, entered) = (zone.Tags.Contains("again"), $"dungeon:in:{zone.Name}");
            if (!again && run.Salvage.Contains(Fired(level, zone.Name)))
                continue;
            if (!heroes.Any(h => zone.Contains(h.Position)))
            {
                if (again)
                    run.Flags.Remove(entered);
            }
            else if (run.Flags.Add(entered))
            {
                var wait = float.TryParse(Tag(zone.Tags, "wait"), NumberStyles.Float, CultureInfo.InvariantCulture, out var seconds) ? seconds : 0;
                run.Timers[$"dungeon:{zone.Name}"] = world.Time + wait;
            }
            if (run.Timers.TryGetValue($"dungeon:{zone.Name}", out var due) && world.Time >= due)
            {
                run.Timers.Remove($"dungeon:{zone.Name}");
                Fire(world, run, director, level, zone.Name, zone.Tags);
            }
        }
        // A weak door shot open stays so.
        foreach (var door in deck.Doors.Where(d => d.Kind == "shot" && !world.DoorClosed(d.Letter) && !run.Salvage.Contains(Fired(level, d.Name))))
            new Tomb.Keep(Fired(level, door.Name)).Do(world, run, director);
        foreach (var marker in deck.Markers)
        {
            if (run.Salvage.Contains(Fired(level, marker.Name)))
                continue;
            var done = marker.Tags.Contains("enemy") ? director.Cast.TryGetValue(marker.Name, out var ids) && !ids.Any(id => world.Find<Actor>(id) is { IsDead: false })
                : Tag(marker.Tags, "use") is "console" ? run.Hacks.Done.Contains(marker.Name)
                : Tag(marker.Tags, "use") is not null && run.Flags.Contains(StoryMarks.Done(marker.Name));
            if (!done)
                continue;
            run.Hacks.Registered.Remove(marker.Name);
            Fire(world, run, director, level, marker.Name, marker.Tags);
        }
        foreach (var marker in Enemies(deck))
            foreach (var machine in director.Of(world, marker.Name))
            {
                if (machine.DefCon == DefCon.Low || director.Held.Contains(machine.Id))
                    continue;
                if (machine.HitPoints + machine.Armour < machine.MaxHitPoints + machine.MaxArmour
                    || heroes.Any(h => Vector2.Distance(h.Position, machine.Position) <= WakeReach && world.ClearShot(machine, h)))
                    machine.DefCon = DefCon.Low;
            }
    }

    /// <summary>
    /// The towers behind a secret wall hold their fire until it has sunk: for the sim it is gone at once, so they would fire
    /// through it while the player still sees it stand.
    /// </summary>
    private static void Pause(GameWorld world, StoryDirector director, char letter, float seconds)
    {
        var slot = world.Deck!.Zone($"slot_{letter}")!;
        foreach (var marker in Enemies(world.Deck).Where(m => Vector2.Distance(m.Position, (slot.Min + slot.Max) / 2) <= WallReach))
            foreach (var id in director.Cast.GetValueOrDefault(marker.Name) ?? [])
                if (world.Find<Construction>(id) is { } tower)
                    foreach (var weapon in tower.Weapons)
                        weapon.Reload = MathF.Max(weapon.Reload, seconds);
    }

    private static void Fire(GameWorld world, StoryRun run, StoryDirector director, string level, string name, IReadOnlyList<string> tags)
    {
        new Tomb.Keep(Fired(level, name)).Do(world, run, director);
        if (Tag(tags, "shut") is { } shut)
            new Then.CloseDoors(shut).Do(world, run, director);
        foreach (var letter in Tag(tags, "open") ?? "")
        {
            if (!Opened(run, world.Deck!, level, letter))
                continue;
            if (world.DoorClosed(letter) && world.Deck!.Door(letter) is { Kind: "secret" } wall)
                Pause(world, director, letter, GameWorld.SwingSeconds(wall.Kind) + WallPause);
            new Then.OpenDoors(letter.ToString()).Do(world, run, director);
        }
        foreach (var role in Tag(tags, "wake")?.Split(',') ?? [])
            foreach (var machine in director.Of(world, role))
            {
                director.Held.Remove(machine.Id);
                machine.DefCon = DefCon.Low;
            }
    }
}
