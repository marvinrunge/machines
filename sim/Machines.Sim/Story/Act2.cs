using System.Numerics;
using Machines.Import.Model;
using Machines.Sim.World;
using static Machines.Sim.Story.Then;
using static Machines.Sim.Story.When;

namespace Machines.Sim.Story;

/// <summary>
/// Act 2, "Das Wrack" (docs/STORY.md, Akt 2 im Detail), its first playable stage: the chapter and its section 1,
/// "Abgerissen", with the squad. On act 1's crash planet and scenario (StoryOptions.ScenarioOf), on open ground, with what
/// act 1 kept (<see cref="StoryRun.Salvage"/>):
/// <list type="number">
/// <item>The morning after the crater's rim: the trio before the pod's door, its power on and its hangar open as act 1 left
/// it, Bob and Ike on Grunt 2 with the light weapons the story kept; the survivors' camp round the wreck fully grown. L-7
/// heard in the survivors' radio of a torn-off hull section where machines still hang in their clamps, waiting for the
/// update, and that the survivors mean to give it to them (<see cref="Lines.Radio"/>). The objective: to the hull.</item>
/// <item>The hull section (<see cref="Hull"/>), outside the crater on the plain, open at its break: checkpoint 1 before it.
/// Inside, a maintenance bay: four clamps (<see cref="Clamps"/>), each a Grunt's board to hack; hacked, its machine is a
/// recruit (<see cref="StorySquad"/>), which follows the Locator and takes its orders. With the first freed a team of the
/// survivors comes from the crater (<see cref="Team"/>) to update the rest: one that stands at a clamp for
/// <see cref="UpdateSeconds"/> turns its machine the ship's (lost as a recruit, and it fights). In the bay's fabrication
/// console lies the factory's blueprint (<see cref="Blueprint"/>).</item>
/// <item>With the blueprint taken and no clamp left holding its machine: back to the pod with the squad, checkpoint 2, the
/// start of section 2, "Brückenkopf" (Act2.Base.cs): the pod becomes a base, and holds against the camp's raid in the
/// night. With the morning after it, checkpoint 4, the act stops for now with its card, "to be continued"
/// (<see cref="StageEnd"/>), and goes on from there.</item>
/// </list>
/// Seats: 0 the Locator, 1 Ike, 2 Bob. Places are metres on the planet, as act 1's.
/// </summary>
public static partial class Act2
{
    /// <summary>The morning's hour, held: the sun some 14 degrees up and rising (act 1's first morning had it at 6), in game seconds.</summary>
    public const float Morning = 2400 + 503 - 1781;

    /// <summary>Where the trio stands at the start (checkpoint 0) and back at the pod (checkpoint 2): before its door, looking towards the hull.</summary>
    public static readonly IReadOnlyList<(Vector2 At, float Angle)> PodSpawns =
    [
        (new(608, 2480), -28),
        (new(599, 2485), -28),
        (new(617, 2485), -28),
    ];

    /// <summary>How near the pod's door the Locator must come back with its squad, metres; and how near the Locator its recruits must be.</summary>
    public const float PodReach = 26, SquadReach = 40;

    // ---- the survivors' team -----------------------------------------------------------------------------------

    /// <summary>The survivors' team that comes to update the clamps' machines: its role, and each of it, as act 1's stern guards.</summary>
    public const string TeamRole = "survivors";

    public static readonly IReadOnlyList<StoryUnit> Team =
    [
        new("AGGRESSOR", "GRUNT", 2, "L_BOLTER"),
        new("AGGRESSOR", "GRUNT", 1, "R_BOLTER"),
        new("AGGRESSOR", "GRUNT", 1, "R_BOLTER"),
    ];

    /// <summary>Where the team comes from: the plain some 120 m north-east of the hull, on the way from the crater.</summary>
    public static readonly IReadOnlyList<Vector2> TeamFrom = [new(1942, 1745), new(1935, 1751), new(1949, 1751)];

    /// <summary>How long after the first recruit is freed the team is set down, seconds.</summary>
    public const float TeamAfter = 4;

    /// <summary>How near a clamp's machine one of the team must stand to update it (metres between their middles), and for how long.</summary>
    public const float UpdateReach = 6, UpdateSeconds = 5;

    /// <summary>The role of a machine the survivors updated: the ship's now, and it fights.</summary>
    public const string UpdatedRole = "updated";

    /// <summary>The flags the view and the beats read: a recruit freed in this run, the bay done.</summary>
    public const string RecruitFreed = "recruit_freed", BayDone = "bay_done";

    /// <summary>The act's lines (game/assets/story/prologue.lines.json; text only).</summary>
    public static partial class Lines
    {
        /// <summary>The morning: what L-7 heard in the survivors' radio of the hull section and its waiting machines.</summary>
        public const string Radio = "A2_L7_RADIO";

        /// <summary>The same morning when act 1's radio mast was never hacked: L-7 saw the hull section from the crater's rim.</summary>
        public const string Seen = "A2_L7_SEEN";

        /// <summary>Ike before the break.</summary>
        public const string IkeHull = "A2_IKE_HULL";

        /// <summary>The first recruit freed: L-7 on what it is.</summary>
        public const string Recruit = "A2_L7_RECRUIT";

        /// <summary>Bob as the survivors' team comes.</summary>
        public const string BobTeam = "A2_BOB_TEAM";

        /// <summary>The HUD as a clamp's machine is updated by the survivors.</summary>
        public const string Updated = "A2_HUD_UPDATED";

        /// <summary>The factory's blueprint taken: what L-7 makes of it.</summary>
        public const string Blueprint = "A2_L7_BLUEPRINT";

        /// <summary>The bay done: back to the pod.</summary>
        public const string Back = "A2_L7_BACK";
    }

    /// <summary>How long after the morning that follows the raid the stage ends with its card, seconds (the act goes on from checkpoint 4).</summary>
    public const float StageEnd = 6;

    // ---- the script -------------------------------------------------------------------------------------------

    /// <summary>The act's beats, in order.</summary>
    public static IReadOnlyList<StoryBeat> Script => ScriptOnce.Value;

    private static readonly Lazy<IReadOnlyList<StoryBeat>> ScriptOnce = new(() =>
    [
        // The morning at the pod: what the radio said, and the way to the hull.
        new("start", 0, new Always(), [new Objective("To the torn-off hull", Act1.At(BreakOutside)), new Cue("act2 morning")]),
        Act1.PodMends(),
        Act1.RecallBeat(1),
        // The pod's console opens the hangar as it did when act 1 ended, each time it is used.
        Act1.ConsoleBeat(0),
        // From the survivors' radio if act 1's mast was hacked; else from what the crater's rim showed.
        new("radio", 0, new Since("start", 1.5f), [new Run("where the hull is known from", (world, run, director) =>
            new Say(run.Salvage.Contains(Act1.MastKept) ? Lines.Radio : Lines.Seen, StoryAudience.Inner, 0).Do(world, run, director))], ["start"]),
        // Before the break: checkpoint 1.
        new("break", 0, new Near(Act1.At(BreakOutside), BreakReach), [new Checkpoint(1), new Cue("hull break")], ["start"]),
        new("hull_remark", 0, new Since("break", 1.5f), [new Say(Lines.IkeHull, StoryAudience.Companion, 1)], ["break"]),

        // The bay: the objective kept up as the clamps are freed or lost and the blueprint taken.
        new("bay", 1, new Always(), [new BayObjective()], ["break"], Repeat: true, Every: 1),
        .. FreeBeats,
        new("first_recruit", 1, new Flagged(RecruitFreed), [new Say(Lines.Recruit, StoryAudience.Inner, 0), new Cue("hint squad")]),
        // With a recruit, freed now or kept from before, and a clamp still holding its machine: the survivors' team comes.
        new("team", 1, new AllOf(new SquadHas(), new Hanging()), [], ["break"]),
        new("team_out", 1, new Since("team", TeamAfter), [
            new Spawn(TeamRole, Team[0], [Act1.At(TeamFrom[0])]),
            new Spawn(TeamRole, Team[1], [Act1.At(TeamFrom[1])]),
            new Spawn(TeamRole, Team[2], [Act1.At(TeamFrom[2])]),
            new Run("to the clamps", (world, run, director) => TeamThink(world, run, director)),
            new Say(Lines.BobTeam, StoryAudience.Companion, 2),
            new Cue("survivors"),
        ], ["team"]),
        new("team_think", 1, new Always(), [new Run("the team at the clamps", (world, run, director) => TeamThink(world, run, director))],
            ["team_out"], Repeat: true, Every: 0.5f),
        // The factory's blueprint, taken now (one the story kept is done from the start, and quiet).
        new("blueprint", 1, new AllOf(new Flagged(StoryMarks.Done(BlueprintSpot)), new Not(new Act1.Kept(Blueprint))), [
            new Act1.Keep(Blueprint, Console),
            new Cue("blueprint factory1"),
            new Say(Lines.Blueprint, StoryAudience.Inner, 0),
        ]),
        // The bay done: back to the pod with the squad, checkpoint 2.
        new("bay_done", 1, new AllOf(new Act1.Kept(Blueprint), new Not(new Hanging())), [
            new Flag(BayDone),
            new Objective("Back to the pod with the squad", Act1.At(Act1.DoorOutside)),
            new Say(Lines.Back, StoryAudience.Inner, 0),
            new Cue("bay done"),
        ], ["break"]),
        new("pod_return", 1, new SquadHome(), [new Checkpoint(2), new Objective(null), new Cue("act2 pod")], ["bay_done"]),

        // Section 2, "Brückenkopf": the base at the pod and the night's raid (Act2.Base.cs).
        .. BaseBeats,
        // The camera drone, if act 1 left it lying in the debris before the pod (Act1.Drone.cs).
        .. Act1.DroneBeats(0, "start"),
    ]);

    /// <summary>Each clamp hacked frees its machine (<see cref="FreeClamp"/>).</summary>
    private static StoryBeat[] FreeBeats =>
        [.. Clamps.Select(c => new StoryBeat("free_" + c.Name, 1, new HackDone(c.Name), [new Run("freed", (world, run, _) => FreeClamp(world, run, c))]))];

    /// <summary>
    /// The world as the act has it at a checkpoint: the pod's walls and the hull's always; the morning held, by day (the
    /// ship's machines see as by day, <see cref="StoryMarks.Daylight"/>), the pod's power on and its hangar open at its
    /// console, both Grunts on Grunt 2 with a light weapon the story kept each, if there is one; the camp round the wreck
    /// grown as act 1 left it (its three goals' flags). Every clamp whose machine the story has not freed holds it, switched
    /// off, its board to hack; the factory's blueprint lies in its console unless kept. The trio stands before the pod's door
    /// (0 and 2) or before the hull's break (1), and each recruit the story kept stands with it.
    /// </summary>
    internal static void SetUp(GameWorld world, StoryRun run, int checkpoint)
    {
        Act1.Walls(world);
        Walls(world);
        world.HeldHour = Morning;
        // By day, and in the night of the raid too: that is an open fight, not a night to sneak through (Act2.Nightfall).
        run.Flags.Add(StoryMarks.Daylight);
        run.Flags.Add(StoryMarks.SprintFree);
        foreach (var flag in new[] { Act1.Out, Act1.PodPower, Act1.HangarOn, Act1.Fitted, Act1.GraveyardDone, Act1.MastDone, Act1.WreckDone })
            run.Flags.Add(flag);
        run.Field.Spots[Act1.HangarSpot] = new StorySpot(Act1.Console, Act1.ConsoleSeconds);
        Act1.PrologueBolters(world, run, grunts: false);
        foreach (var seat in run.Seats.Skip(1))
            world.StoryRefit(new StoryRefitCommand(run.Options.Race, seat, "grunt2", Left: Act1.KeptWeapon(world, run)) { Issuer = seat });
        var spawns = checkpoint == 1 ? BreakSpawns : PodSpawns;
        for (var seat = 0; seat < run.Seats.Count && seat < spawns.Count; seat++)
        {
            if (world.HeroOf(run.Seats[seat]) is { } hero)
            {
                world.SetHeroForStory(hero, spawns[seat].At, spawns[seat].Angle);
                world.SetStoryLamp(hero.Id, false);
            }
        }
        foreach (var clamp in Clamps)
        {
            if (Freed(run, clamp))
                continue;
            HangIn(world, run, clamp);
        }
        if (run.Salvage.Contains(Blueprint))
            run.Flags.Add(StoryMarks.Done(BlueprintSpot));
        else
            run.Field.Spots[BlueprintSpot] = new StorySpot(Console, BlueprintSeconds);
        // The recruits the story kept, behind the trio.
        var behind = spawns[0].At - 10 * new Vector2(MathF.Cos(spawns[0].Angle * MathF.PI / 180), MathF.Sin(spawns[0].Angle * MathF.PI / 180));
        foreach (var clamp in Clamps.Where(c => run.Salvage.Contains(c.Kept)))
            world.AddRecruit(clamp.Kept, UnitOf(clamp.Kind), behind, spawns[0].Angle, exact: false);
        // The old Grunts woken in act 1's workshop, behind the trio as its recruits are.
        Act1.KeptPrototypes(world, run);
        // The base as far as it stands, and from checkpoint 3 its night.
        SetUpBase(world, run, checkpoint, behind, spawns[0].Angle);
        run.Director.SkipTo(checkpoint);
    }

    /// <summary>A clamp's machine hung in it, switched off (it sees nothing, does nothing, nothing hurts it), its board to hack.</summary>
    private static void HangIn(GameWorld world, StoryRun run, Clamp clamp)
    {
        var machine = world.SpawnForStory(run.Options.Ship, clamp.At, UnitOf(clamp.Kind), exact: true);
        machine.Facing = clamp.Facing * MathF.PI / 180;
        machine.DefCon = DefCon.High;
        machine.Weapons.Clear();
        world.SendForStory(machine, new StandGroundOrder(), null);
        world.StoryWatch(machine).Blind = true;
        world.SetStoryLamp(machine.Id, false);
        run.Squad.Hanging[clamp.Name] = machine.Id;
        run.Director.Held.Add(machine.Id);
        run.Hacks.Registered[clamp.Name] = (HackKind.Grunt, clamp.Terminal);
    }

    /// <summary>A clamp hacked: its machine is the squad's, a recruit, kept by the story (and the view hears <c>freed &lt;clamp&gt;</c>).</summary>
    private static void FreeClamp(GameWorld world, StoryRun run, Clamp clamp)
    {
        if (!run.Squad.Hanging.Remove(clamp.Name, out var hung))
            return;
        run.Director.Held.Remove(hung);
        world.WithdrawForStory(hung);
        run.Hacks.Registered.Remove(clamp.Name);
        world.AddRecruit(clamp.Kept, UnitOf(clamp.Kind), clamp.At, clamp.Facing, exact: true);
        run.Flags.Add(RecruitFreed);
        new Act1.Keep(clamp.Kept, clamp.At).Do(world, run, run.Director);
        StoryEvents.Cue(world, $"freed {clamp.Name}", clamp.At);
        new BayObjective().Do(world, run, run.Director);
    }

    /// <summary>
    /// A clamp's machine updated by the survivors: it is the ship's now, armed and on the hunt, and lost as a recruit; its
    /// board goes (a Locator plugged into it is let go). The view hears <c>updated &lt;clamp&gt;</c>.
    /// </summary>
    private static void Update(GameWorld world, StoryRun run, StoryDirector director, Clamp clamp)
    {
        if (!run.Squad.Hanging.Remove(clamp.Name, out var hung))
            return;
        director.Held.Remove(hung);
        world.WithdrawForStory(hung);
        run.Hacks.Registered.Remove(clamp.Name);
        if (run.Hacks.Session(clamp.Name) is { } session)
            session.Hacker = null;
        run.Hacks.Locked.Add(clamp.Name);
        run.Squad.Updated.Add(clamp.Name);
        run.Timers.Remove(UpdateClock(clamp));
        if (!director.Cast.TryGetValue(UpdatedRole, out var ids))
            director.Cast[UpdatedRole] = ids = [];
        var machine = world.SpawnForStory(run.Options.Ship, clamp.At, UnitOf(clamp.Kind), exact: true);
        machine.Facing = clamp.Facing * MathF.PI / 180;
        machine.DefCon = DefCon.Low;
        ids.Add(machine.Id);
        StoryEvents.Cue(world, $"updated {clamp.Name}", clamp.At, machine.Id);
        if (director.Counters.TryAdd("said_updated", 1))
            new Say(Lines.Updated).Do(world, run, director);
        new BayObjective().Do(world, run, director);
    }

    /// <summary>The clock of a clamp being updated: when the update began.</summary>
    public static string UpdateClock(Clamp clamp) => "update:" + clamp.Name;

    /// <summary>
    /// The team at work (every half second): one not fighting (on the hunt, searching) drives to the nearest clamp still
    /// holding its machine and stands at its panel; with none left it goes for the Locator. A clamp with one of them
    /// standing by is updated after <see cref="UpdateSeconds"/> (its clock goes again when nobody stands by it).
    /// </summary>
    private static void TeamThink(GameWorld world, StoryRun run, StoryDirector director)
    {
        var team = director.Of(world, TeamRole).ToList();
        foreach (var machine in team)
        {
            // A fight through the hull's wall goes round by the break: the walls hold, and a hunter would stand at them for good.
            if (machine.Order is AttackOrder attack && world.FindTarget(attack.Target) is { } quarry && WallBetween(world, machine, quarry))
            {
                world.SendForStory(machine, new MoveOrder(Break), Break);
                continue;
            }
            if (machine.Order is AttackOrder or SearchOrder)
                continue;
            var next = Clamps.Where(c => run.Squad.Hanging.ContainsKey(c.Name))
                .OrderBy(c => Vector2.DistanceSquared(c.At, machine.Position)).ThenBy(c => c.Name, StringComparer.Ordinal).FirstOrDefault();
            var to = next?.Terminal ?? world.HeroOf(run.Locator)?.Position;
            if (to is not { } point)
                continue;
            if (next is not null && Vector2.Distance(machine.Position, next.At) <= UpdateReach)
            {
                if (machine.Order is not StandGroundOrder)
                    world.SendForStory(machine, new StandGroundOrder(), null);
                continue;
            }
            if (machine.Order is not MoveOrder move || Vector2.DistanceSquared(move.Target, point) > (next is null ? 64 : 1))
                world.SendForStory(machine, new MoveOrder(point), point);
        }
        foreach (var clamp in Clamps.Where(c => run.Squad.Hanging.ContainsKey(c.Name)).ToList())
        {
            var by = team.Any(m => Vector2.Distance(m.Position, clamp.At) <= UpdateReach);
            var clock = UpdateClock(clamp);
            if (!by)
            {
                if (run.Timers.Remove(clock))
                    StoryEvents.Cue(world, $"update off {clamp.Name}", clamp.At);
                continue;
            }
            if (!run.Timers.TryGetValue(clock, out var since))
            {
                run.Timers[clock] = world.Time;
                StoryEvents.Cue(world, $"update on {clamp.Name}", clamp.At);
                continue;
            }
            if (world.Time - since >= UpdateSeconds)
                Update(world, run, director, clamp);
        }
    }

    /// <summary>Whether the hull's wall stands between two: one in it and one outside, with no clear shot (through the break) between them.</summary>
    public static bool WallBetween(GameWorld world, Actor one, Actor other) =>
        InHull(one.Position) != InHull(other.Position) && !world.ClearShot(one, other);

    // ---- the act's own triggers and actions -------------------------------------------------------------------

    /// <summary>A clamp of the bay still holds its machine.</summary>
    public sealed record Hanging : StoryTrigger
    {
        internal override bool Holds(GameWorld world, StoryRun run, StoryDirector director) => run.Squad.Hanging.Count > 0;
    }

    /// <summary>The squad has a recruit: freed now, or kept from before.</summary>
    public sealed record SquadHas : StoryTrigger
    {
        internal override bool Holds(GameWorld world, StoryRun run, StoryDirector director) =>
            run.Squad.Recruits.Count > 0 || Clamps.Any(c => run.Salvage.Contains(c.Kept));
    }

    /// <summary>The Locator back before the pod's door, and every recruit with it.</summary>
    public sealed record SquadHome : StoryTrigger
    {
        internal override bool Holds(GameWorld world, StoryRun run, StoryDirector director) =>
            world.HeroOf(run.Locator) is { } locator && Vector2.Distance(locator.Position, Act1.DoorOutside) <= PodReach
            && world.Recruits().All(r => Vector2.Distance(r.Position, locator.Position) <= SquadReach);
    }

    /// <summary>
    /// The bay's objective: the clamps freed so far, pointing at the nearest panel left to the Locator; with none left, the
    /// blueprint. Set anew only when it changes; once the bay is done its own beat has the HUD.
    /// </summary>
    public sealed record BayObjective : StoryAction
    {
        internal override void Do(GameWorld world, StoryRun run, StoryDirector director)
        {
            if (run.Flags.Contains(BayDone))
                return;
            var from = world.HeroOf(run.Locator)?.Position ?? BreakOutside;
            string text;
            Vector2 at;
            if (run.Squad.Hanging.Count > 0)
            {
                var freed = Clamps.Count(c => Freed(run, c));
                text = $"Free the machines in their clamps ({freed}/{Clamps.Count - run.Squad.Updated.Count})";
                at = Clamps.Where(c => run.Squad.Hanging.ContainsKey(c.Name)).OrderBy(c => Vector2.Distance(c.Terminal, from))
                    .ThenBy(c => c.Name, StringComparer.Ordinal).First().Terminal;
            }
            else
            {
                text = "Take the factory's blueprint";
                at = Console;
            }
            var place = Act1.At(at);
            if (StoryMarks.Objective(run) is { } now && now.Text == text && now.Place == place)
                return;
            new Objective(text, place).Do(world, run, director);
        }
    }
}
