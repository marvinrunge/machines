namespace Machines.Sim.Story;

/// <summary>How a step of the log stands: left to do, done, or not found out yet (shown as "?", its words kept back).</summary>
public enum StoryLogState
{
    Open,
    Done,
    Unknown,
}

/// <summary>
/// A step of a goal in the log: its words (English, the view translates them), how it stands, and for a step that counts
/// (the graveyard's cores, 2 of 4) how many there are and how many of them are had; <see cref="Of"/> is 0 for any other.
/// </summary>
public sealed record StoryLogStep(string Text, StoryLogState State, int Have = 0, int Of = 0)
{
    public bool Done => State == StoryLogState.Done;
}

/// <summary>
/// A goal of the log: its title (English), whether the story counts it as done (the graveyard is, once its computer's
/// blueprints are kept, though cores may still lie there: the steps say what is left), whether it is a side goal the story
/// does not ask for, and its steps. A goal not found out yet has no title to show (<see cref="Known"/> false).
/// </summary>
public sealed record StoryLogGoal(string Title, bool Done, IReadOnlyList<StoryLogStep> Steps, bool Side = false, bool Known = true)
{
    /// <summary>How many of its steps are done, a counting step by what it has.</summary>
    public int StepsDone => Steps.Count(s => s.Done);

    /// <summary>Whether nothing of it is left: every step done.</summary>
    public bool Complete => Steps.All(s => s.Done);
}

/// <summary>
/// The quest log of the crash planet (play test 2026-12-12, A1-06: "Oben steht 1 von 3, das ist nicht transparent genug"):
/// for acts 1 and 2 (and the tomb between) each goal with its steps and whether each is done. It is read from what a run
/// starts with again after a reload: the checkpoint (and the beats that count as played before it), the flags a checkpoint
/// sets, and above all what the story kept (<see cref="StoryRun.Salvage"/>, the host's save). Nothing of it is remembered
/// by the view. What the trio has not found out yet is Unknown, and the view leaves it out (user 2026-12-19: the log must
/// not give the act away; the principle is the skill .claude/skills/quest-log): the main task shows its next step, a side
/// goal is named once the trio has come upon it (Act1.Seen.cs), each of its steps once its thing was come upon.
/// </summary>
public static class StoryLog
{
    /// <summary>The log of a run: its goals in the order the story brings them; empty for a chapter that has none (the prologue).</summary>
    public static IReadOnlyList<StoryLogGoal> Of(StoryRun run) => run.Options.Chapter switch
    {
        StoryOptions.Act1 => OfAct1(run),
        StoryOptions.Act2 => OfAct2(run),
        StoryOptions.Tomb => [TombGoal(run, inside: true)],
        StoryOptions.Bunker => [BunkerGoal(run, inside: true)],
        _ => [],
    };

    private static StoryLogStep Step(string text, bool done, bool known = true) =>
        new(text, done ? StoryLogState.Done : known ? StoryLogState.Open : StoryLogState.Unknown);

    private static StoryLogStep Count(string text, int have, int of, bool known = true) =>
        new(text, have >= of ? StoryLogState.Done : known ? StoryLogState.Open : StoryLogState.Unknown, Math.Min(have, of), of);

    private static bool Reached(StoryRun run, int checkpoint, string beat) => run.Checkpoint >= checkpoint || run.Director.Has(beat);

    // ---- act 1 ----------------------------------------------------------------------------------------------------

    private static IReadOnlyList<StoryLogGoal> OfAct1(StoryRun run)
    {
        var kept = run.Salvage;
        var morning = Reached(run, 3, "morning");
        var seen = (string name) => Act1.HasSeen(run, name);
        // The main task (user 2026-12-19: only ever its next step): the night, then the wreck a step at a time.
        var rim = kept.Contains(Act1.RimReached) || run.Checkpoint >= 4 || run.Director.Has("rim");
        var blueprint = kept.Contains(Act1.Blueprint);
        var goals = new List<StoryLogGoal>
        {
            Night(run, morning),
            new("The wreck", blueprint,
            [
                Step("Get to the wreck's stern field", rim || blueprint),
                Step("Dozer's blueprint downloaded", blueprint, known: rim || blueprint),
                Step("At the crater's rim", run.Director.Has("crater_rim"), known: blueprint),
            ], Known: morning),
        };
        // The side goals are named only once the trio has come upon them or holds something of them, and each step only
        // once its thing was come upon (Act1.Seen.cs; the skill quest-log).
        var cores = Act1.GraveWrecks.Count(w => kept.Contains(w.Kept));
        var blueprints = Act1.OldBlueprints.All(kept.Contains);
        var fragment = kept.Contains(Act1.Fragment);
        goals.Add(new StoryLogGoal("Graveyard", Act1.Found(run, Act1.GraveyardDone),
        [
            Count("Old Grunts' cores taken", cores, Act1.GraveWrecks.Count, known: cores > 0 || seen("grave_core")),
            Step("Old computer hacked: the old chassis' blueprints", blueprints, known: seen("grave_computer")),
            Step("Old Locator's data fragment read", fragment, known: seen("grave_locator")),
        ], Side: true, Known: seen("graveyard") || cores > 0 || blueprints || fragment));
        var mast = kept.Contains(Act1.MastKept);
        goals.Add(new StoryLogGoal("Radio mast", Act1.Found(run, Act1.MastDone),
        [
            Step("Radio mast hacked: the survivors' radio heard", mast),
        ], Side: true, Known: seen("mast") || mast));
        var mended = Act1.Stands.Count(s => kept.Contains(s.Mended) || kept.Contains(s.Kept) || kept.Contains(s.Lost));
        var woken = Act1.Stands.Count(s => kept.Contains(s.Kept) || kept.Contains(s.Lost));
        // The cores tell of the old Grunts they fit, and the fragment of the workshop: either names it.
        goals.Add(new StoryLogGoal("Workshop", Act1.Found(run, Act1.WorkshopDone),
        [
            Count("Old Grunts mended", mended, Act1.Stands.Count),
            Count("Old Grunts woken", woken, Act1.Stands.Count, known: mended > 0),
        ], Side: true, Known: seen("workshop") || cores > 0 || fragment || mended > 0));
        var charge = Act1.SternFinds.First(f => f.Name == "stern_charge");
        var chassis = Act1.SternFinds.First(f => f.Name == "stern_chassis");
        var (chargeKept, chassisKept) = (kept.Contains(charge.Kept), kept.Contains(chassis.Kept));
        goals.Add(new StoryLogGoal("The stern field's finds", chargeKept && chassisKept,
        [
            Step("Electric charge taken", chargeKept, known: seen(charge.Name)),
            Step("Grunt 3 stripped for its chassis", chassisKept, known: seen(chassis.Name)),
        ], Side: true, Known: seen(charge.Name) || seen(chassis.Name) || chargeKept || chassisKept));
        goals.Add(Walker(run, morning));
        goals.Add(TombGoal(run, inside: false));
        goals.Add(BunkerGoal(run, inside: false));
        // The camera drone in the debris before the pod (Act1.Drone.cs): named once come upon.
        goals.Add(new StoryLogGoal("Camera drone", Act1.HasDrone(run),
        [
            Step("Camera drone taken from the debris by the pod", Act1.HasDrone(run)),
        ], Side: true, Known: Act1.HasDrone(run) || morning && seen("drone")));
        return goals;
    }

    /// <summary>The first night, to the morning: Bob, the cells, the pod's power, its hangar, the dawn.</summary>
    private static StoryLogGoal Night(StoryRun run, bool morning)
    {
        var flags = run.Flags;
        var outside = morning || flags.Contains(Act1.Out);
        var power = morning || flags.Contains(Act1.PodPower);
        var hangar = morning || flags.Contains(Act1.HangarOn);
        var fitted = morning || flags.Contains(Act1.Fitted);
        var cells = power || run.Director.Has("cells") ? Act1.Cells.Count : Act1.Cells.Count(c => flags.Contains(StoryMarks.Done(c.Name)));
        return new StoryLogGoal("The first night", morning,
        [
            Step("Bob put back together", outside || run.Director.Has("bob_up")),
            Step("Out of the pod", outside),
            Count("Power cells found in the debris", cells, Act1.Cells.Count, known: outside),
            Step("Cells put into the pod", power, known: outside),
            Step("Pod's hangar opened", hangar, known: power),
            Step("Bob and Ike fitted out", fitted, known: hangar),
            Step("Held out until morning", morning, known: fitted),
        ]);
    }

    /// <summary>
    /// The old walker, a side goal: its blueprint comes with the graveyard's computer, its core lies in a buried capsule only
    /// the scanner hears, and an old probe's log says roughly where. The capsule is named once the trio knows of it: L-7 says
    /// the core is missing when the blueprint is kept, the probe's log tells of it, or a pulse has heard it.
    /// </summary>
    private static StoryLogGoal Walker(StoryRun run, bool morning)
    {
        var kept = run.Salvage;
        var blueprint = kept.Contains(Act1.WalkerBlueprint);
        var core = kept.Contains(Act1.WalkerCore);
        var probe = kept.Contains(Act1.ProbeLog);
        var heard = run.Flags.Contains(Act1.CapsuleHeard) || run.Flags.Contains(Act1.CapsuleFaintFlag);
        var known = blueprint || core || probe || heard;
        return new StoryLogGoal("The old walker", Act1.WalkerReady(run),
        [
            Step("Blueprint from the graveyard's computer", blueprint, known: known),
            Step("Core dug out of the buried capsule", core, known: known),
            Step("Old probe's log read", probe, known: false),
        ], Side: true, Known: morning && known);
    }

    /// <summary>
    /// The tomb at the canyon's end, a side goal: unknown until the trio has stood before it or holds something of it (a
    /// looter's small charge, its entrance open). Its main way is named a step at a time, each once the one before is done;
    /// its side finds show only once taken. Inside it (the tomb's own chapter) the way in is behind the trio.
    /// </summary>
    private static StoryLogGoal TombGoal(StoryRun run, bool inside)
    {
        var kept = run.Salvage;
        var open = inside || kept.Contains(Act1.TombOpen);
        var charges = Act1.Roamers.Count(r => kept.Contains($"{Tomb.SmallCharge}@{r.Role}"));
        var power = kept.Contains(Tomb.Powered);
        var guardian = kept.Contains(Tomb.GuardianDown);
        var known = open || charges > 0 || run.Director.Has("tomb_sealed") || run.Flags.Contains(Act1.Carrying) || run.Flags.Contains(Act1.ChargeSet);
        var record = kept.Contains(Tomb.Record);
        var booster = kept.Contains(Tomb.ScannerUpgrade);
        return new StoryLogGoal("The tomb", record && booster,
        [
            Step("Entrance blown open with a big charge", open, known: known),
            Count("Looters' small charges taken", charges, Act1.Roamers.Count, known: charges > 0),
            Step("West side: rubble blown away", kept.Contains(Tomb.RubbleW), known: false),
            Step("West side: BMU cache taken", kept.Contains(Tomb.Cache), known: false),
            Step("West side: old record read", kept.Contains(Tomb.SideLore), known: false),
            Step("East side: rubble blown away", kept.Contains(Tomb.RubbleO), known: false),
            Step("East side: electric charge taken", kept.Contains(Tomb.SidePart), known: false),
            Step("Generator fed: the inner door has power", power, known: open),
            Step("Guardian defeated", guardian, known: power),
            Step("Guardian hacked: it joins the squad", kept.Contains(Tomb.GuardianKept) || kept.Contains(Tomb.GuardianLost), known: false),
            Step("Vault: the record read", record, known: guardian),
            Step("Vault: scanner booster taken", booster, known: guardian),
            Step("Looters at the canyon's mouth beaten", kept.Contains(Act1.AmbushDone), known: false),
        ], Side: true, Known: known);
    }

    /// <summary>The bunker under the graveyard, a side goal: named once the trio has stood at its door.</summary>
    private static StoryLogGoal BunkerGoal(StoryRun run, bool inside)
    {
        var kept = run.Salvage;
        var open = inside || kept.Contains(Act1.BunkerOpen);
        var known = open || run.Director.Has("bunker_shut");
        var (recorder, weapon) = (kept.Contains(Bunker.Recorder), kept.Contains(Bunker.Weapon));
        return new StoryLogGoal("The bunker", recorder && weapon,
        [
            Step("Door shot open", open, known: known),
            Step("Flight recorder read", recorder, known: inside),
            Step("Old Gatling taken", weapon, known: inside),
            Step("Old Bolter taken", kept.Contains(Bunker.Bolter), known: false),
            Step("Generator fed: the light's console has power (not needed)", kept.Contains(Bunker.Fed), known: false),
            Step("Light switched on (not needed)", kept.Contains(Bunker.Lit), known: kept.Contains(Bunker.Fed)),
        ], Side: true, Known: known);
    }

    // ---- act 2 ----------------------------------------------------------------------------------------------------

    private static IReadOnlyList<StoryLogGoal> OfAct2(StoryRun run)
    {
        var kept = run.Salvage;
        var home = Reached(run, 2, "pod_return");
        var freed = Act2.Clamps.Count(c => Act2.Freed(run, c));
        var hull = new StoryLogGoal("The torn-off hull", home,
        [
            Step("Hull reached", home || Reached(run, 1, "break")),
            Count("Machines freed from the clamps", freed, Act2.Clamps.Count),
            Step("Factory's blueprint taken", kept.Contains(Act2.Blueprint)),
            Step("Back at the pod with the squad", home),
        ]);
        var walls = Act2.Sites.Where(s => !s.Light).ToList();
        var lights = Act2.Sites.Where(s => s.Light).ToList();
        var held = run.Checkpoint >= 4 || run.Flags.Contains(Act2.RaidDone);
        var day = Reached(run, 4, "base_morning");
        var dozer = kept.Contains(Act2.DozerKept);
        var bridgehead = new StoryLogGoal("The bridgehead at the pod", day,
        [
            Step("Dozer built at the fabricator", dozer),
            Count("Barricades built", walls.Count(s => Act2.Built(run, s)), walls.Count, known: dozer),
            Count("Searchlights built", lights.Count(s => Act2.Built(run, s)), lights.Count, known: dozer),
            Step("Night raid held off", held, known: dozer),
            Step("Morning after the raid", day, known: held),
        ], Known: home);
        return [hull, bridgehead];
    }
}
