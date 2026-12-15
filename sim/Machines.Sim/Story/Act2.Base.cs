using System.Numerics;
using Machines.Sim.World;
using static Machines.Sim.Story.Then;
using static Machines.Sim.Story.When;

namespace Machines.Sim.Story;

// Act 2's section 2, "Brückenkopf" (docs/STORY.md, Akt 2 im Detail): back at the pod with the squad, the pod becomes a
// base. No real RTS (that waits for act 4): the hero stays in the fight, and the base grows on fixed places.
//
//   1. The pod's fabricator builds a Dozer by act 1's blueprint (Use held at the fabricator; it costs nothing, the pod has
//      the parts for one). With the factory's blueprint of section 1 it then builds recruits from scrap, a Grunt at a time.
//   2. Round the pod lie six building places (Sites): four barricades of the crash's crates and two searchlights. The
//      Locator orders one at its post (Use held), the Dozer drives there and builds it; what stands the story keeps
//      (base:…), so it stands again from every checkpoint and in the sections to come.
//   3. When the Locator keeps watch at the pod's door, the day runs out (the held hour moves on to midnight): checkpoint 3.
//      The survivors' camp sends its raid for the stern field in three waves, from the north-east, the east and the north.
//      A machine in a searchlight's pool is aimed at as by day. With the last wave down the pod has held: the night runs on
//      to the morning, checkpoint 4, and the act stops there for now with its card.
public static partial class Act2
{
    // ---- the fabricator -----------------------------------------------------------------------------------------

    /// <summary>The pod's fabricator, on its east side towards the back, across from the hangar's console.</summary>
    public static readonly Vector2 Fabricator = Act1.Pod + new Vector2(8, 6);

    /// <summary>The fabricator's spots: to build the Dozer, and to build a recruit. And the spot to keep watch for the night.</summary>
    public const string DozerSpot = "fab_dozer", GruntSpot = "fab_grunt", WatchSpot = "watch";

    /// <summary>How long Use is held at the fabricator, at a site's post, and to keep watch.</summary>
    public const float FabSeconds = 2, SiteSeconds = 1, WatchSeconds = 2;

    /// <summary>How long the fabricator takes for the Dozer and for a Grunt, seconds; what a Grunt costs, BMU; how many of its Grunts may stand at once.</summary>
    public const float DozerSeconds = 8, GruntSeconds = 10, GruntBmu = 40;

    public const int FabGrunts = 3;

    /// <summary>The Dozer: the original's first constructor, which builds and does not fight.</summary>
    public static readonly StoryUnit DozerUnit = new("CONSTRUCTOR", "DOZER", 1, null);

    /// <summary>The Dozer as the story keeps it: one has been built.</summary>
    public const string DozerKept = StoryBase.Kind + "dozer";

    /// <summary>Where what the fabricator built rolls out: before the pod's door, a little to the west; and where the Locator keeps watch.</summary>
    public static readonly Vector2 RollOut = Act1.DoorOutside + new Vector2(-12, -4), WatchPost = Act1.DoorOutside;

    /// <summary>The slot of a recruit the fabricator built, as its clamp's name stands for a freed one: <c>recruit:grunt1@fab_1</c>.</summary>
    public const string FabSlot = "fab_";

    // ---- the building places ------------------------------------------------------------------------------------

    /// <summary>
    /// A building place of the base: its name, its middle, which way its line runs (degrees) and whether it is a searchlight
    /// (else a barricade).
    /// </summary>
    public sealed record Site(string Name, Vector2 At, float Angle, bool Light = false)
    {
        /// <summary>The way from it to the pod's door, a step of one metre.</summary>
        public Vector2 Inward => Vector2.Normalize(Act1.DoorOutside - At);

        /// <summary>Where the Locator orders it, and where the Dozer drives to build it: behind it, on the pod's side.</summary>
        public Vector2 Post => At + 6 * Inward;

        public string Spot => "site_" + Name;

        /// <summary>The site built, as the story keeps it: <c>base:wall_n</c>.</summary>
        public string Kept => StoryBase.Kind + Name;

        /// <summary>A searchlight's pool of light on the ground: out from the pod, <see cref="LightThrow"/> before it.</summary>
        public Vector2 Pool => At - LightThrow * Inward;

        /// <summary>A barricade's crates, their middles along its line.</summary>
        public IEnumerable<Vector2> Crates
        {
            get
            {
                var along = new Vector2(MathF.Cos(Angle * MathF.PI / 180), MathF.Sin(Angle * MathF.PI / 180));
                for (var i = -1; i <= 1; i++)
                    yield return At + i * CrateStep * along;
            }
        }
    }

    /// <summary>The crate a barricade is made of (the crash's, akt1.scn), and how far its crates lie apart along the line.</summary>
    public const string Crate = "crate_large@big";

    public const float CrateStep = 6.4f;

    /// <summary>How far before a searchlight its pool lies, and the pool's radius, metres.</summary>
    public const float LightThrow = 26, LightRadius = 16;

    /// <summary>
    /// The six places: an arc of four barricades north and east of the pod's door, where the camp's raid comes from, with
    /// gaps some 14 m wide between them, and a searchlight behind each of the two gaps towards the crater.
    /// </summary>
    public static readonly IReadOnlyList<Site> Sites =
    [
        new("wall_n", new(608, 2451), 0),
        new("wall_ne", new(638, 2461), 45),
        new("wall_e", new(646, 2491), 90),
        new("wall_nw", new(578, 2461), -45),
        new("light_ne", new(624, 2460), 0, Light: true),
        new("light_e", new(640, 2475), 0, Light: true),
    ];

    public static Site? SiteOf(string name) => Sites.FirstOrDefault(s => s.Name == name);

    /// <summary>Whether a site stands.</summary>
    public static bool Built(StoryRun run, Site site) => run.Salvage.Contains(site.Kept);

    /// <summary>How near a site's middle the Dozer builds it, metres; and how long it takes, seconds.</summary>
    public const float BuildReach = 12, BuildSeconds = 10;

    // ---- the night and the raid ---------------------------------------------------------------------------------

    /// <summary>The night's hour, held: the midnight after act 2's morning (the sun's day is 2400 s).</summary>
    public const float Night = Act1.Midnight + 2400;

    /// <summary>The hour of the morning after the raid.</summary>
    public const float NextMorning = Morning + 2400;

    /// <summary>How long the day takes to run out once the watch is kept, and the night to run on to the morning once the pod has held, seconds.</summary>
    public const float DuskSeconds = 20, DawnSeconds = 15;

    /// <summary>The raid's role; the flags of the night under way and of the raid beaten off; the flag of the morning after.</summary>
    public const string RaidRole = "raid", NightFlag = "base_night", RaidDone = "raid_done", BaseMorning = "base_morning";

    /// <summary>How long after night has fallen the first wave is set down; how long after a wave the next comes at the latest, and with the wave down, at the earliest.</summary>
    public const float RaidAfter = 6, WaveEvery = 70, WaveGap = 8;

    /// <summary>
    /// A wave of the raid: where it is set down (some 240 m off, out of sight in the night), its machines, and the kind one
    /// more of it comes of for every so many recruits the squad had at nightfall (a bigger squad meets a bigger raid).
    /// </summary>
    public sealed record RaidWave(Vector2 From, IReadOnlyList<StoryUnit> Units, StoryUnit More, int Per);

    private static readonly StoryUnit Grunt1 = new("AGGRESSOR", "GRUNT", 1, "R_BOLTER"), Grunt2 = new("AGGRESSOR", "GRUNT", 2, "L_BOLTER"),
        Grunt3 = new("AGGRESSOR", "GRUNT", 3, "LR_HEAVY_BOLTER1_X2");

    /// <summary>The raid: light Grunts from the north-east, a heavier one with them from the east, and from the north the camp's heavy Grunt with its guard.</summary>
    public static readonly IReadOnlyList<RaidWave> Raid =
    [
        new(new(752, 2293), [Grunt1, Grunt1], Grunt1, 3),
        new(new(858, 2455), [Grunt2, Grunt1], Grunt1, 3),
        new(new(568, 2235), [Grunt3, Grunt2], Grunt1, 3),
    ];

    /// <summary>The machines of a wave for a squad of that many recruits.</summary>
    public static IReadOnlyList<StoryUnit> WaveUnits(int wave, int strength) =>
        [.. Raid[wave].Units, .. Enumerable.Repeat(Raid[wave].More, strength / Raid[wave].Per)];

    /// <summary>How near the pod's door a raider drives before it goes for whoever is left, metres.</summary>
    public const float RaidReach = 24;

    /// <summary>The section's lines (text only).</summary>
    public static partial class Lines
    {
        /// <summary>Back at the pod: L-7 on making it a base.</summary>
        public const string Base = "A2_L7_BASE";

        /// <summary>The Dozer rolls out: L-7 on what it does, and Ike on it.</summary>
        public const string Dozer = "A2_L7_DOZER", IkeDozer = "A2_IKE_DOZER";

        /// <summary>The first Grunt from the fabricator.</summary>
        public const string Factory = "A2_L7_FACTORY";

        /// <summary>Night falls: Bob sees the camp move.</summary>
        public const string BobNight = "A2_BOB_NIGHT";

        /// <summary>The second and the third wave.</summary>
        public const string IkeWave = "A2_IKE_WAVE", BobHeavy = "A2_BOB_HEAVY";

        /// <summary>The raid beaten off.</summary>
        public const string Held = "A2_L7_HELD";
    }

    // ---- the script ---------------------------------------------------------------------------------------------

    /// <summary>The section's beats, after section 1's.</summary>
    private static StoryBeat[] BaseBeats =>
    [
        // Back at the pod: the base begins. (From checkpoint 2 the beat pod_return counts as fired at the start.)
        new("base", 2, new Since("pod_return", 3), [new Say(Lines.Base, StoryAudience.Inner, 0), new Cue("act2 base")], ["pod_return"]),
        // The base at work, twice a second from then on: the fabricator, the sites, the Dozer, the watch, the night's raid.
        new("base_think", 2, new Always(), [new Run("the base", BaseThink)], ["pod_return"], Repeat: true, Every: 0.5f),
        // The raid beaten off, and the morning after it: checkpoint 4. Section 3, "Der Riss", is not built yet: the stage
        // ends here with its card, and the act goes on from checkpoint 4.
        new("raid_held", 3, new Flagged(RaidDone), [new Objective(null), new Say(Lines.Held, StoryAudience.Inner, 0), new Cue("act2 held")], ["pod_return"]),
        new("base_morning", 3, new Flagged(BaseMorning), [new Checkpoint(4), new Cue("act2 morning after")], ["pod_return"]),
        new("stage_end", 4, new Since("base_morning", StageEnd), [new End(StoryEnding.Escaped)], ["base_morning"]),
    ];

    /// <summary>
    /// The base as a checkpoint has it: every site the story keeps stands, the Dozer it keeps waits before the door, the
    /// fabricator's recruits stand behind the trio with the others. From checkpoint 3 it is night and the raid comes anew;
    /// from checkpoint 4 it is the morning after it.
    /// </summary>
    private static void SetUpBase(GameWorld world, StoryRun run, int checkpoint, Vector2 behind, float angle)
    {
        foreach (var site in Sites.Where(s => Built(run, s)))
            Raise(world, run, site);
        if (run.Salvage.Contains(DozerKept))
            SetDozer(world, run, RollOut);
        foreach (var kept in run.Salvage.Where(f => f.StartsWith(StorySquad.RecruitKind, StringComparison.Ordinal) && f.Contains("@" + FabSlot, StringComparison.Ordinal)).ToList())
            world.AddRecruit(kept, Grunt1, behind, angle, exact: false);
        if (checkpoint >= 4)
        {
            (run.Base.NightAt, run.Base.HeldAt) = (-DuskSeconds - DawnSeconds, -DawnSeconds);
            run.Base.Waves = Raid.Count;
            world.HeldHour = NextMorning;
            run.Flags.Add(RaidDone);
            run.Flags.Add(BaseMorning);
        }
        else if (checkpoint == 3)
        {
            run.Base.NightAt = -DuskSeconds;
            run.Base.Strength = world.Recruits().Count();
            world.HeldHour = Night;
            run.Flags.Add(NightFlag);
            Lamps(world, run, true);
        }
    }

    /// <summary>The lamps of the trio, its squad and its Dozer: on for the night, off by day.</summary>
    private static void Lamps(GameWorld world, StoryRun run, bool on)
    {
        foreach (var seat in run.Seats)
        {
            if (world.HeroOf(seat) is { } hero)
                world.SetStoryLamp(hero.Id, on);
        }
        foreach (var recruit in world.Recruits())
            world.SetStoryLamp(recruit.Id, on);
        if (run.Base.Dozer != 0)
            world.SetStoryLamp(run.Base.Dozer, on);
    }

    /// <summary>The Dozer set down: a machine of the trio's race that does not follow and does not fight.</summary>
    private static Machine SetDozer(GameWorld world, StoryRun run, Vector2 at)
    {
        var dozer = world.SpawnForStory(run.Options.Race, at, DozerUnit);
        dozer.Facing = -MathF.PI / 2;
        world.SetStoryLamp(dozer.Id, false);
        run.Base.Dozer = dozer.Id;
        return dozer;
    }

    /// <summary>A site set up: a barricade's crates put down on the map, a searchlight's pool lit.</summary>
    private static void Raise(GameWorld world, StoryRun run, Site site)
    {
        if (site.Light)
            run.Base.Lights.Add((site.Pool, LightRadius));
        else
        {
            // The crash's crates can be shot to pieces for their BMUs (akt1.scn); a barricade's stand whatever hits them,
            // as they did before, or one could be raised and shot down again for scrap.
            foreach (var crate in site.Crates)
            {
                if (world.PlaceArtefact(Crate, crate, site.Angle) is { } placed)
                    run.Director.Floors[placed.Id] = placed.MaxHitPoints;
            }
        }
    }

    /// <summary>The fabricator's recruits that stand.</summary>
    private static int FabStanding(GameWorld world) =>
        world.Recruits().Count(m => world.RecruitOf(m.Id) is { } recruit && recruit.Clamp.StartsWith(FabSlot, StringComparison.Ordinal));

    /// <summary>The next free slot of the fabricator's recruits: one neither standing nor lost.</summary>
    private static string NextFabSlot(StoryRun run)
    {
        for (var n = 1; ; n++)
        {
            var slot = FabSlot + n;
            if (!run.Salvage.Contains($"{StorySquad.RecruitKind}grunt1@{slot}") && !run.Salvage.Contains(StorySquad.LostKind + slot))
                return slot;
        }
    }

    private static bool Took(StoryRun run, string spot) => run.Flags.Remove(StoryMarks.Done(spot));

    /// <summary>The base, a look at it (twice a second from the squad's return to the pod on).</summary>
    private static void BaseThink(GameWorld world, StoryRun run, StoryDirector director)
    {
        var state = run.Base;
        if (run.Flags.Contains(BaseMorning))
            return;
        if (state.HeldAt is { } held)
        {
            // The pod has held: the night runs on to the morning.
            var share = Math.Clamp((world.Time - held) / DawnSeconds, 0, 1);
            world.HeldHour = Night + (NextMorning - Night) * share;
            if (share >= 1)
            {
                run.Flags.Add(BaseMorning);
                Lamps(world, run, false);
            }
            return;
        }
        var dozer = world.FindTarget(state.Dozer) as Machine;
        if (state.Dozer != 0 && dozer is not { IsDead: false })
        {
            (state.Dozer, state.BuildingSince, dozer) = (0, null, null);
            state.Queue.Clear();
            StoryEvents.Cue(world, "dozer lost", RollOut);
        }
        Fabricate(world, run, director, state);
        if (state.NightAt is null)
        {
            Order(world, run, state);
            Build(world, run, state, world.FindTarget(state.Dozer) as Machine);
            if (run.Salvage.Contains(DozerKept))
                run.Field.Spots.TryAdd(WatchSpot, new StorySpot(WatchPost, WatchSeconds));
            if (Took(run, WatchSpot))
                Nightfall(world, run, director, state);
        }
        else
            RaidThink(world, run, director, state);
        BaseObjective(world, run, director, state);
    }

    /// <summary>
    /// The fabricator: what it was making rolls out when done; Use held at it starts the Dozer (while there is none, by day)
    /// or, with the factory's blueprint, a Grunt for scrap (while fewer than <see cref="FabGrunts"/> of its own stand).
    /// </summary>
    private static void Fabricate(GameWorld world, StoryRun run, StoryDirector director, StoryBase state)
    {
        if (state.Making is { } making && world.Time >= state.MakingDue)
        {
            state.Making = null;
            if (making == "dozer")
            {
                var dozer = SetDozer(world, run, RollOut);
                StoryEvents.Cue(world, "dozer out", RollOut, dozer.Id);
                if (run.Salvage.Add(DozerKept))
                {
                    StoryEvents.Cue(world, $"kept {DozerKept}", RollOut);
                    new Say(Lines.Dozer, StoryAudience.Inner, 0).Do(world, run, director);
                    new Say(Lines.IkeDozer, StoryAudience.Companion, 1).Do(world, run, director);
                    StoryEvents.Cue(world, "hint sites", RollOut);
                }
            }
            else
            {
                var kept = $"{StorySquad.RecruitKind}grunt1@{NextFabSlot(run)}";
                var grunt = world.AddRecruit(kept, Grunt1, RollOut + new Vector2(8, 0), -90, exact: false);
                world.SetStoryLamp(grunt.Id, state.NightAt is not null);
                new Act1.Keep(kept, RollOut).Do(world, run, director);
                StoryEvents.Cue(world, "grunt out", RollOut, grunt.Id);
                if (director.Counters.TryAdd("said_factory", 1))
                    new Say(Lines.Factory, StoryAudience.Inner, 0).Do(world, run, director);
            }
        }
        if (Took(run, DozerSpot) && state.Making is null && state.Dozer == 0)
        {
            (state.Making, state.MakingDue) = ("dozer", world.Time + DozerSeconds);
            StoryEvents.Cue(world, "fab dozer", Fabricator);
        }
        if (Took(run, GruntSpot) && state.Making is null)
        {
            (state.Making, state.MakingDue) = ("grunt", world.Time + GruntSeconds);
            StoryEvents.Cue(world, "fab grunt", Fabricator);
        }
        var wantsDozer = state.Making is null && state.Dozer == 0 && state.NightAt is null;
        var wantsGrunt = state.Making is null && !wantsDozer && run.Salvage.Contains(Blueprint) && FabStanding(world) < FabGrunts;
        Offer(run, DozerSpot, wantsDozer, new StorySpot(Fabricator, FabSeconds));
        Offer(run, GruntSpot, wantsGrunt, new StorySpot(Fabricator, FabSeconds, Bmu: GruntBmu));
    }

    /// <summary>A spot there while it is on offer, and gone while it is not.</summary>
    private static void Offer(StoryRun run, string name, bool on, StorySpot spot)
    {
        if (on)
            run.Field.Spots.TryAdd(name, spot);
        else
            run.Field.Spots.Remove(name);
    }

    /// <summary>The sites' posts: Use held at one orders its site (the Dozer's queue); a post is there while the Dozer stands and its site is neither built nor ordered.</summary>
    private static void Order(GameWorld world, StoryRun run, StoryBase state)
    {
        foreach (var site in Sites)
        {
            if (Took(run, site.Spot) && state.Dozer != 0 && !Built(run, site) && !state.Queue.Contains(site.Name))
            {
                state.Queue.Add(site.Name);
                StoryEvents.Cue(world, $"site ordered {site.Name}", site.At);
            }
            Offer(run, site.Spot, state.Dozer != 0 && !Built(run, site) && !state.Queue.Contains(site.Name), new StorySpot(site.Post, SiteSeconds));
        }
    }

    /// <summary>The Dozer at work: to the first site of its queue, and there for <see cref="BuildSeconds"/>; then the site stands and the story keeps it.</summary>
    private static void Build(GameWorld world, StoryRun run, StoryBase state, Machine? dozer)
    {
        if (dozer is null || state.Queue.Count == 0 || SiteOf(state.Queue[0]) is not { } site)
            return;
        if (Vector2.Distance(dozer.Position, site.At) > BuildReach)
        {
            state.BuildingSince = null;
            if (dozer.Order is not MoveOrder move || Vector2.DistanceSquared(move.Target, site.Post) > 1)
                world.SendForStory(dozer, new MoveOrder(site.Post), site.Post);
            return;
        }
        if (state.BuildingSince is not { } since)
        {
            state.BuildingSince = world.Time;
            world.SendForStory(dozer, new StandGroundOrder(), null);
            StoryEvents.Cue(world, $"site building {site.Name}", site.At, dozer.Id);
            return;
        }
        if (world.Time - since < BuildSeconds)
            return;
        Raise(world, run, site);
        if (run.Salvage.Add(site.Kept))
            StoryEvents.Cue(world, $"kept {site.Kept}", site.At);
        StoryEvents.Cue(world, $"site built {site.Name}", site.At);
        state.Queue.RemoveAt(0);
        state.BuildingSince = null;
    }

    /// <summary>
    /// The watch kept: the day runs out. Nothing more is built (the Dozer goes back before the door), the posts go;
    /// checkpoint 3. The fight that follows is an open one, with the pod's lights on, no sneaking: the machines see one
    /// another as by day (<see cref="StoryMarks.Daylight"/> stays), while the dark shortens every scanner and spoils every
    /// aim (GameWorld.Night), but not at what stands in a searchlight's pool.
    /// </summary>
    private static void Nightfall(GameWorld world, StoryRun run, StoryDirector director, StoryBase state)
    {
        state.NightAt = world.Time;
        state.Strength = world.Recruits().Count();
        state.Queue.Clear();
        state.BuildingSince = null;
        foreach (var site in Sites)
            run.Field.Spots.Remove(site.Spot);
        run.Field.Spots.Remove(WatchSpot);
        if (world.FindTarget(state.Dozer) is Machine dozer)
            world.SendForStory(dozer, new MoveOrder(RollOut), RollOut);
        run.Flags.Add(NightFlag);
        Lamps(world, run, true);
        new Checkpoint(3).Do(world, run, director);
        StoryEvents.Cue(world, "act2 dusk", WatchPost);
    }

    /// <summary>
    /// The night: the held hour moves on to midnight; then the raid, a wave at a time (the next when the last is down, or
    /// after <see cref="WaveEvery"/> at the latest). A raider not in a fight drives for the pod's door, and from there at
    /// whoever of the trio is left. With the last wave down the pod has held.
    /// </summary>
    private static void RaidThink(GameWorld world, StoryRun run, StoryDirector director, StoryBase state)
    {
        var since = world.Time - state.NightAt!.Value;
        world.HeldHour = Morning + (Night - Morning) * Math.Clamp(since / DuskSeconds, 0, 1);
        var raiders = director.Of(world, RaidRole).ToList();
        foreach (var raider in raiders)
        {
            if (raider.Order is AttackOrder or SearchOrder)
                continue;
            if (Vector2.Distance(raider.Position, Act1.DoorOutside) > RaidReach)
            {
                if (raider.Order is not MoveOrder)
                    world.SendForStory(raider, new MoveOrder(Act1.DoorOutside), Act1.DoorOutside);
            }
            else if (Nearest(world, run, raider.Position) is { } quarry)
                world.SendForStory(raider, new AttackOrder(quarry.Id), quarry.Position);
        }
        if (since < DuskSeconds + RaidAfter)
            return;
        var sinceWave = world.Time - state.WaveAt;
        if (state.Waves < Raid.Count)
        {
            if (state.Waves == 0 || sinceWave >= WaveEvery || (raiders.Count == 0 && sinceWave >= WaveGap))
                SendWave(world, run, director, state);
        }
        else if (raiders.Count == 0 && sinceWave >= 3)
        {
            state.HeldAt = world.Time;
            run.Flags.Remove(NightFlag);
            run.Flags.Add(RaidDone);
        }
    }

    /// <summary>Whoever of the base stands nearest a place: one of the trio that is up, a recruit, the Dozer. The raid is after the pod, not after the Locator alone.</summary>
    private static Machine? Nearest(GameWorld world, StoryRun run, Vector2 from)
    {
        var standing = run.Seats.Select(world.HeroOf).OfType<Machine>().Where(hero => !hero.IsDead && !world.StoryInert(hero))
            .Concat(world.Recruits());
        if (world.FindTarget(run.Base.Dozer) is Machine { IsDead: false } dozer)
            standing = standing.Append(dozer);
        return standing.OrderBy(m => Vector2.DistanceSquared(m.Position, from)).ThenBy(m => m.Id).FirstOrDefault();
    }

    /// <summary>The next wave set down where it comes from, in a line, on its way to the pod's door.</summary>
    private static void SendWave(GameWorld world, StoryRun run, StoryDirector director, StoryBase state)
    {
        var wave = Raid[state.Waves];
        if (!director.Cast.TryGetValue(RaidRole, out var ids))
            director.Cast[RaidRole] = ids = [];
        var units = WaveUnits(state.Waves, state.Strength);
        var way = Vector2.Normalize(Act1.DoorOutside - wave.From);
        var across = new Vector2(-way.Y, way.X);
        for (var i = 0; i < units.Count; i++)
        {
            var machine = world.SpawnForStory(run.Options.Ship, wave.From + (i - (units.Count - 1) / 2f) * 8 * across, units[i]);
            machine.Facing = MathF.Atan2(way.Y, way.X);
            machine.DefCon = DefCon.Low;
            world.SetStoryLamp(machine.Id, true);
            ids.Add(machine.Id);
            world.SendForStory(machine, new MoveOrder(Act1.DoorOutside), Act1.DoorOutside);
        }
        state.Waves++;
        state.WaveAt = world.Time;
        StoryEvents.Cue(world, $"raid wave {state.Waves}", wave.From);
        var line = state.Waves switch { 1 => (Lines.BobNight, 2), 2 => (Lines.IkeWave, 1), _ => (Lines.BobHeavy, 2) };
        new Say(line.Item1, StoryAudience.Companion, line.Item2).Do(world, run, director);
    }

    /// <summary>The section's objective, set anew only when it changes.</summary>
    private static void BaseObjective(GameWorld world, StoryRun run, StoryDirector director, StoryBase state)
    {
        string text;
        Vector2 at;
        if (state.HeldAt is not null)
            return;
        if (state.NightAt is not null)
            (text, at) = (state.Waves == 0 ? "Night is falling: hold the pod" : $"Hold the pod (wave {state.Waves}/{Raid.Count})", WatchPost);
        else if (state.Making == "dozer")
            (text, at) = ("The fabricator is building the Dozer", RollOut);
        else if (state.Dozer == 0)
            (text, at) = ("Build a Dozer at the pod's fabricator", Fabricator);
        else
        {
            var built = Sites.Count(s => Built(run, s));
            var from = world.HeroOf(run.Locator)?.Position ?? WatchPost;
            var open = Sites.Where(s => !Built(run, s) && !state.Queue.Contains(s.Name)).OrderBy(s => Vector2.Distance(s.Post, from))
                .ThenBy(s => s.Name, StringComparer.Ordinal).FirstOrDefault();
            (text, at) = built == Sites.Count ? ("Keep watch at the pod's door for the night", WatchPost)
                : ($"Fortify the pod ({built}/{Sites.Count}), then keep watch at its door", open?.Post ?? WatchPost);
        }
        var place = Act1.At(at);
        if (StoryMarks.Objective(run) is { } now && now.Text == text && now.Place == place)
            return;
        new Objective(text, place).Do(world, run, director);
    }
}
