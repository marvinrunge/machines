using System.Numerics;
using Machines.Sim.World;
using static Machines.Sim.Story.Then;
using static Machines.Sim.Story.When;

namespace Machines.Sim.Story;

/// <summary>
/// The old bunker under the graveyard (docs/STORY.md, Akt 1 im Detail, "Der Bunker"): an enclosed level of act 1's like the
/// tomb, a deck of its own (data/planets/bunker), drawn by the player in the dungeon editor (tools/dungeon/levels/bunker.json,
/// user 2026-12-17: "bunker ist fertig, bau ihn ins spiel ein"; tools/dungeon/bunker.mjs makes the deck of it): passages on
/// three floors with ramps between them, secret walls, ambushes, levers and consoles. All of that is <see cref="Dungeon"/>'s,
/// from the deck; here is only what is the bunker's own: its finds, its light, its lines, the lift. The trio comes down in the
/// lift behind the entrance's door (Act1.Bunker.cs) and goes up in it again (<see cref="StoryRun.Travel"/>).
/// Down there only a few emergency lamps and the trio's own burn, unless it feeds the generator <see cref="LightBmu"/> BMU and
/// hacks the light's console: then the lamps are lit for good. That is the view's alone (Game.FollowDeck): the sim's light
/// groups stay as they are, so nobody sees, aims or hears better or worse for it (user: "kämpfen soll nicht beeinflusst werden").
/// What is beaten or found is kept (<see cref="StoryRun.Salvage"/>). Seats: 0 the Locator, 1 Ike, 2 Bob.
/// </summary>
public static class Bunker
{
    /// <summary>Its name in what is kept (<see cref="Dungeon.Fired"/>).</summary>
    public const string Level = "bunker";

    /// <summary>The finds: the flight recorder, the old Gatling behind the hall, the old Bolter on the lowest floor.</summary>
    public const string Recorder = "lore:bunker", Weapon = "weapon:AUTO_CANNON@bunker", Bolter = "weapon:BOLTER@bunker";

    /// <summary>The targeting computer that lies with the auto cannon in the weapon store (a module, found: Act1.Modules.cs).</summary>
    public const string Targeting = "module:targeting@bunker";

    /// <summary>The generator fed; the light switched on at its console (both kept); what the generator takes, BMU, and how long Use is held at it.</summary>
    public const string Fed = "bunker:fed", Lit = "bunker:light";
    public const float LightBmu = 100, LightSeconds = 3;

    /// <summary>The spots (the deck's markers): the finds, the generator and the lift up; and the light's console, which is hacked.</summary>
    public const string RecorderSpot = "recorder", WeaponSpot = "weapon", BolterSpot = "bolter", GeneratorSpot = "generator", ExitSpot = "exit", LightTarget = "light_desk";

    /// <summary>The BMU stores' spots and what is kept of one: <c>cache_60</c> holds 60 BMU.</summary>
    public const string CachePrefix = "cache_";
    public static string CacheKept(string spot) => $"bunker:{spot}";

    /// <summary>The bunker's lines.</summary>
    public static class Lines
    {
        public const string Enter = "A1_L7_BUNKER", Recorder = "A1_HUD_BUNKER_RECORDER", RecorderL7 = "A1_L7_BUNKER_RECORDER",
            Weapon = "A1_IKE_BUNKER_WEAPON", Generator = "A1_L7_BUNKER_GENERATOR", Light = "A1_L7_BUNKER_LIGHT";
    }

    /// <summary>Whether a spot is one of the bunker's.</summary>
    public static bool IsBunkerSpot(string name) => name is RecorderSpot or WeaponSpot or BolterSpot or GeneratorSpot or ExitSpot || IsCache(name) || IsLever(name);

    public static bool IsCache(string name) => name.StartsWith(CachePrefix, StringComparison.Ordinal);

    public static bool IsLever(string name) => name.StartsWith("lever_", StringComparison.Ordinal);

    public static IReadOnlyList<StoryBeat> Script => ScriptOnce.Value;

    private static readonly Lazy<IReadOnlyList<StoryBeat>> ScriptOnce = new(() =>
    [
        new("enter", 0, new Always(), [new Run("the bunker manned", (world, run, director) => Man(world, run, director)), new Cue("bunker"),
            new Run("the squad", (world, run, _) => Act1.KeptPrototypes(world, run))]),
        new("enter_line", 0, new AllOf(new Since("enter", 2), new Not(new Act1.Kept(Lit))), [new Say(Lines.Enter, StoryAudience.Inner, 0), new BunkerObjective()], ["enter"]),
        new("objective", 0, new Always(), [new BunkerObjective()], ["enter"], Repeat: true, Every: 1),
        Workshop.Beat(["enter"]),
        new("dungeon", 0, new Always(), [new Run("what the trio sets off", (world, run, director) => Dungeon.Step(world, run, director, Level))], ["enter"], Repeat: true, Every: 0.1f),
        new("generator_near", 0, new AllOf(new Near(GeneratorSpot, 16), new Not(new Act1.Kept(Fed))), [new Say(Lines.Generator, StoryAudience.Inner, 0)], ["enter_line"]),
        new("fed", 0, Taking(GeneratorSpot, Fed), [new Tomb.Keep(Fed), new Run("the light's console lives", (world, run, _) => Desk(world, run))], ["enter"]),
        new("light", 0, new AllOf(new HackDone(LightTarget), new Not(new Act1.Kept(Lit))), [new Tomb.Keep(Lit), new Say(Lines.Light, StoryAudience.Inner, 0)], ["enter"]),
        new("recorder", 0, Taking(RecorderSpot, Recorder), [new Tomb.Keep(Recorder), new Say(Lines.Recorder), new Say(Lines.RecorderL7, StoryAudience.Inner, 0)], ["enter"]),
        new("weapon", 0, Taking(WeaponSpot, Weapon), [new Tomb.Keep(Weapon), new Say(Lines.Weapon, StoryAudience.Companion, 1)], ["enter"]),
        new("bolter", 0, Taking(BolterSpot, Bolter), [new Tomb.Keep(Bolter)], ["enter"]),
        // With the weapon store's cannon its targeting computer, also for one who took the cannon before it lay there.
        new("targeting", 0, new AllOf(new Act1.Kept(Weapon), new Not(new Act1.Kept(Targeting))), [new Tomb.Keep(Targeting)], ["enter"]),
        new("caches", 0, new Always(), [new Run("the stores emptied", (world, run, director) => Caches(world, run, director))], ["enter"], Repeat: true, Every: 0.1f),
        new("leave", 0, new Flagged(StoryMarks.Done(ExitSpot)), [new Travel(StoryOptions.Act1, 3, Act1.BunkerEntry)], ["enter"]),
    ]);

    /// <summary>The bunker as the trio comes down into it: their lamps on, the limiter off, the Grunts fitted as act 1's morning has them.</summary>
    internal static void SetUp(GameWorld world, StoryRun run, int checkpoint)
    {
        run.Flags.Add(StoryMarks.SprintFree);
        StoryParts.Dress(world, run);
        foreach (var seat in run.Seats)
        {
            if (world.HeroOf(seat) is { } hero)
                world.SetStoryLamp(hero.Id, true);
        }
        run.Director.SkipTo(checkpoint);
    }

    /// <summary>What stands down there (<see cref="Dungeon.Man"/>), and each find not kept yet, to take.</summary>
    private static void Man(GameWorld world, StoryRun run, StoryDirector director)
    {
        Dungeon.Man(world, run, director, Level);
        void Offer(string spot, string kept, float seconds, float bmu = 0)
        {
            if (run.Salvage.Contains(kept))
                run.Flags.Add(StoryMarks.Done(spot));
            else
                run.Field.Spots[spot] = new StorySpot(world.Deck!.Marker(spot).Position, seconds, Bmu: bmu);
        }

        run.Field.Spots[ExitSpot] = new StorySpot(world.Deck!.Marker(ExitSpot).Position, 1);
        Workshop.Offer(world, run);
        Offer(GeneratorSpot, Fed, LightSeconds, LightBmu);
        Offer(RecorderSpot, Recorder, 2);
        Offer(WeaponSpot, Weapon, 2);
        Offer(BolterSpot, Bolter, 2);
        foreach (var store in Stores(world))
            Offer(store.Name, CacheKept(store.Name), 2);
        Desk(world, run);
    }

    private static IEnumerable<global::Machines.Import.Model.DeckMarker> Stores(GameWorld world) => world.Deck!.Markers.Where(m => IsCache(m.Name));

    /// <summary>The light's console, to hack once the generator is fed.</summary>
    private static void Desk(GameWorld world, StoryRun run)
    {
        if (run.Salvage.Contains(Lit))
            run.Hacks.Done.Add(LightTarget);
        else if (run.Salvage.Contains(Fed))
            run.Hacks.Registered[LightTarget] = (HackKind.Door, world.Deck!.Marker(LightTarget).Position);
    }

    private static void Caches(GameWorld world, StoryRun run, StoryDirector director)
    {
        foreach (var store in Stores(world))
        {
            if (!run.Flags.Contains(StoryMarks.Done(store.Name)) || run.Salvage.Contains(CacheKept(store.Name)))
                continue;
            new Tomb.Keep(CacheKept(store.Name)).Do(world, run, director);
            run.Scrap += int.Parse(Dungeon.Tag(store.Tags, "bmu") ?? "0", System.Globalization.CultureInfo.InvariantCulture);
        }
    }

    private static StoryTrigger Taking(string spot, string find) => new AllOf(new Flagged(StoryMarks.Done(spot)), new Not(new Act1.Kept(find)));

    /// <summary>The objective inside: search the bunker for the recorder and the Gatling, then go up; set anew only when it changes.</summary>
    public sealed record BunkerObjective : StoryAction
    {
        internal override void Do(GameWorld world, StoryRun run, StoryDirector director)
        {
            var text = !run.Salvage.Contains(Recorder) || !run.Salvage.Contains(Weapon) ? "Search the old bunker" : "Take the lift back up";
            if (StoryMarks.Objective(run)?.Text != text)
                new Objective(text).Do(world, run, director);
        }
    }
}
