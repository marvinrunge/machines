using System.Numerics;
using Machines.Sim.World;
using static Machines.Sim.Story.Then;
using static Machines.Sim.Story.When;

namespace Machines.Sim.Story;

/// <summary>
/// The old bunker under the graveyard (docs/STORY.md, Akt 1 im Detail, "Der Bunker"; user 2026-12-15: a door to shoot open, a
/// way in, "Alles drei" to find, and "ein Feuerturm, Gatling Turm und einer paar der alten grunts als Gegner"): an enclosed
/// level of act 1's like the tomb, a deck of its own (data/planets/bunker, drawn by tools/deck/bunker.py). The trio comes down
/// in the lift behind the entrance's door (Act1.Bunker.cs) and goes up in it again (<see cref="StoryRun.Travel"/>).
/// <list type="bullet">
/// <item>The entrance hall is held by the flame tower, the passage by two old Grunts that were never switched off.</item>
/// <item>The hall is held by the Gatling tower and two more old Grunts. With them gone the hall's lock falls, and the three
/// chambers behind it open: the first seeding's flight recorder, an old Gatling for the hangar, BMU.</item>
/// </list>
/// Down there only the emergency lamps and the trio's own burn, unless it gives the generator by the lift <see cref="LightBmu"/>
/// BMU (user 2026-12-16): then the lamps are lit for good. That is the view's alone (Game.FollowDeck): the sim's light groups
/// stay as they are, so nobody sees, aims or hears better or worse for it (user: "kämpfen soll nicht beeinflusst werden").
/// What is beaten or found is kept (<see cref="StoryRun.Salvage"/>). Seats: 0 the Locator, 1 Ike, 2 Bob.
/// </summary>
public static class Bunker
{
    /// <summary>The entrance hall with its passage, and the hall with its tower, beaten: kept, nobody stands there again.</summary>
    public const string GateTaken = "bunker:gate", HallTaken = "bunker:hall";

    /// <summary>The chambers' finds.</summary>
    public const string Recorder = "lore:bunker", Weapon = "weapon:AUTO_CANNON@bunker", Cache = "bunker:cache";

    /// <summary>What the store's cache gives, BMU.</summary>
    public const float CacheBmu = 60;

    /// <summary>The generator fed, the lamps lit (kept); what it takes, BMU, and how long Use is held at it.</summary>
    public const string Lit = "bunker:light";
    public const float LightBmu = 40, LightSeconds = 3;

    /// <summary>The old Grunts of the passage and of the hall.</summary>
    public const string GateRole = "bunker_gate", HallRole = "bunker_hall";

    /// <summary>The towers, by the markers they stand at.</summary>
    public const string FlameMark = "flame", GatlingMark = "gatling";

    /// <summary>The spots: the three finds, the generator and the lift up.</summary>
    public const string RecorderSpot = "recorder", WeaponSpot = "weapon", CacheSpot = "cache", GeneratorSpot = "generator", ExitSpot = "exit";

    /// <summary>The bunker's lines.</summary>
    public static class Lines
    {
        public const string Enter = "A1_L7_BUNKER", Open = "A1_L7_BUNKER_OPEN", Recorder = "A1_HUD_BUNKER_RECORDER", RecorderL7 = "A1_L7_BUNKER_RECORDER",
            Weapon = "A1_IKE_BUNKER_WEAPON", Generator = "A1_L7_BUNKER_GENERATOR", Light = "A1_L7_BUNKER_LIGHT";
    }

    /// <summary>Whether a spot is one of the bunker's.</summary>
    public static bool IsBunkerSpot(string name) => name is RecorderSpot or WeaponSpot or CacheSpot or GeneratorSpot or ExitSpot;

    public static IReadOnlyList<StoryBeat> Script => ScriptOnce.Value;

    private static readonly Lazy<IReadOnlyList<StoryBeat>> ScriptOnce = new(() =>
    [
        new("enter", 0, new Always(), [new Run("the bunker manned", (world, run, director) => Man(world, run, director)), new Cue("bunker"),
            new Run("the squad", (world, run, _) => Act1.KeptPrototypes(world, run))]),
        new("enter_line", 0, new AllOf(new Since("enter", 2), new Not(new Act1.Kept(Lit))), [new Say(Lines.Enter, StoryAudience.Inner, 0), new BunkerObjective()], ["enter"]),
        new("objective", 0, new Always(), [new BunkerObjective()], ["enter"], Repeat: true, Every: 1),
        new("generator_near", 0, new AllOf(new Since("enter_line", 4), new Not(new Act1.Kept(Lit))), [new Say(Lines.Generator, StoryAudience.Inner, 0)], ["enter_line"]),
        new("light", 0, Taking(GeneratorSpot, Lit), [new Tomb.Keep(Lit), new Say(Lines.Light, StoryAudience.Inner, 0)], ["enter"]),
        new("guard_wakes", 0, new Always(), [new Run("the guard goes for the trio", (world, run, director) => Wake(world, run, director))], ["enter"], Repeat: true, Every: 0.5f),
        new("gate", 0, new AllOf(new Not(new Act1.Kept(GateTaken)), new TowerDown(FlameMark), new Gone(GateRole)), [new Tomb.Keep(GateTaken)], ["enter"]),
        new("hall", 0, new AllOf(new Not(new Act1.Kept(HallTaken)), new TowerDown(GatlingMark), new Gone(HallRole)), [new Tomb.Keep(HallTaken), new OpenDoors("ABC"),
            new Run("the chambers' finds", (world, run, _) => Finds(world, run)), new Say(Lines.Open, StoryAudience.Inner, 0)], ["enter"]),
        new("recorder", 0, Taking(RecorderSpot, Recorder), [new Tomb.Keep(Recorder), new Say(Lines.Recorder), new Say(Lines.RecorderL7, StoryAudience.Inner, 0)], ["enter"]),
        new("weapon", 0, Taking(WeaponSpot, Weapon), [new Tomb.Keep(Weapon), new Say(Lines.Weapon, StoryAudience.Companion, 1)], ["enter"]),
        new("cache", 0, Taking(CacheSpot, Cache), [new Tomb.Keep(Cache), new Run("the cache's BMU", (_, run, _) => run.Scrap += CacheBmu)], ["enter"]),
        new("leave", 0, new Flagged(StoryMarks.Done(ExitSpot)), [new Travel(StoryOptions.Act1, 3, Act1.BunkerEntry)], ["enter"]),
    ]);

    /// <summary>The bunker as the trio comes down into it: their lamps on, the limiter off, the Grunts fitted as act 1's morning has them.</summary>
    internal static void SetUp(GameWorld world, StoryRun run, int checkpoint)
    {
        run.Flags.Add(StoryMarks.SprintFree);
        Act1.PrologueBolters(world, run, grunts: false);
        foreach (var seat in run.Seats.Skip(1))
            world.StoryRefit(new StoryRefitCommand(run.Options.Race, seat, "grunt2", Left: Act1.KeptWeapon(world, run)) { Issuer = seat });
        foreach (var seat in run.Seats)
        {
            if (world.HeroOf(seat) is { } hero)
                world.SetStoryLamp(hero.Id, true);
        }
        run.Director.SkipTo(checkpoint);
    }

    private static Vector2 At(GameWorld world, string marker) => world.Deck!.Marker(marker).Position;

    /// <summary>Its towers and old Grunts at their places, but where the trio has beaten them before; the hall taken, its chambers stand open.</summary>
    private static void Man(GameWorld world, StoryRun run, StoryDirector director)
    {
        run.Field.Spots[ExitSpot] = new StorySpot(At(world, ExitSpot), 1);
        if (run.Salvage.Contains(Lit))
            run.Flags.Add(StoryMarks.Done(GeneratorSpot));
        else
            run.Field.Spots[GeneratorSpot] = new StorySpot(At(world, GeneratorSpot), LightSeconds, Bmu: LightBmu);
        if (!run.Salvage.Contains(GateTaken))
        {
            Tower(world, run, director, FlameMark, 1);
            OldGrunts(world, run, director, GateRole, "grunt_a", "grunt_b");
        }
        if (!run.Salvage.Contains(HallTaken))
        {
            Tower(world, run, director, GatlingMark, 2);
            OldGrunts(world, run, director, HallRole, "grunt_c", "grunt_d");
            return;
        }
        new OpenDoors("ABC", Instant: true).Do(world, run, director);
        Finds(world, run);
    }

    /// <summary>An emplacement of the original's, finished, in the ship's hands: a Turret 1 throws flame, a Turret 2 carries Gatlings.</summary>
    private static void Tower(GameWorld world, StoryRun run, StoryDirector director, string marker, int level)
    {
        var tower = world.AddConstruction(run.Options.Ship, At(world, marker), "MISSILE_EMPLACEMENT", "TURRET", level, (int)world.Deck!.Marker(marker).Angle, complete: true);
        director.Cast[marker] = [tower.Id];
    }

    /// <summary>How near one of the trio comes to a pair of old Grunts before the pair goes for it, metres.</summary>
    public const float WakeReach = 34;

    /// <summary>
    /// A pair that stands at its post goes for the trio once one of the trio is near one of it, or one of it is hurt. (Set
    /// down going for the trio, all four were at the lift six seconds after it came down.)
    /// </summary>
    private static void Wake(GameWorld world, StoryRun run, StoryDirector director)
    {
        foreach (var role in new[] { GateRole, HallRole })
        {
            var pair = director.Of(world, role).ToList();
            if (pair.Any(g => g.DefCon == DefCon.Low) || !pair.Any(g => g.HitPoints + g.Armour < g.MaxHitPoints + g.MaxArmour
                || run.Seats.Select(world.HeroOf).OfType<Machine>().Any(h => !h.IsDead && Vector2.Distance(h.Position, g.Position) <= WakeReach)))
                continue;
            foreach (var grunt in pair)
                grunt.DefCon = DefCon.Low;
        }
    }

    /// <summary>Old Grunts as the workshop's are (<see cref="Act1.ProtoUnit"/>), awake and at their posts, the two builds by turns.</summary>
    private static void OldGrunts(GameWorld world, StoryRun run, StoryDirector director, string role, params string[] places)
    {
        new Spawn(role, Act1.ProtoUnit, places, DefCon.High).Do(world, run, director);
        var i = 0;
        foreach (var grunt in director.Of(world, role))
            grunt.ModelAs = i++ % 2 == 0 ? Act1.ProtoModel : Act1.QuadModel;
    }

    /// <summary>Each find not kept yet, to take; they are offered only once the chambers stand open.</summary>
    private static void Finds(GameWorld world, StoryRun run)
    {
        foreach (var (spot, kept) in new[] { (RecorderSpot, Recorder), (WeaponSpot, Weapon), (CacheSpot, Cache) })
        {
            if (run.Salvage.Contains(kept))
                run.Flags.Add(StoryMarks.Done(spot));
            else
                run.Field.Spots[spot] = new StorySpot(At(world, spot), 2);
        }
    }

    private static StoryTrigger Taking(string spot, string find) => new AllOf(new Flagged(StoryMarks.Done(spot)), new Not(new Act1.Kept(find)));

    /// <summary>The tower set down at a marker is destroyed.</summary>
    public sealed record TowerDown(string Mark) : StoryTrigger
    {
        internal override bool Holds(GameWorld world, StoryRun run, StoryDirector director) =>
            !director.Cast.TryGetValue(Mark, out var ids) || !ids.Any(id => world.Find<Construction>(id) is { IsDead: false });
    }

    /// <summary>Nobody of a role stands.</summary>
    public sealed record Gone(string Role) : StoryTrigger
    {
        internal override bool Holds(GameWorld world, StoryRun run, StoryDirector director) => !director.Of(world, Role).Any();
    }

    /// <summary>The objective inside: beat the guard, then empty the chambers, then go up; set anew only when it changes.</summary>
    public sealed record BunkerObjective : StoryAction
    {
        internal override void Do(GameWorld world, StoryRun run, StoryDirector director)
        {
            var text = !run.Salvage.Contains(HallTaken) ? "Break the bunker's guard"
                : !run.Salvage.Contains(Recorder) || !run.Salvage.Contains(Weapon) || !run.Salvage.Contains(Cache) ? "Search the bunker's chambers"
                : "Take the lift back up";
            if (StoryMarks.Objective(run)?.Text != text)
                new Objective(text).Do(world, run, director);
        }
    }
}
