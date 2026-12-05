using Machines.Sim.World;
using static Machines.Sim.Story.Then;
using static Machines.Sim.Story.When;

namespace Machines.Sim.Story;

// Act 1's radio mast (docs/STORY.md, Akt 1 im Detail, "Das Lauschen"): an old lattice mast on the mesa's top, its cabinet
// between its legs. The Locator hacks it (a tower's board: three target chips in their order) and is in the survivors' radio
// net: their traffic, and a bar it knows from the prologue's clamp, the ship's core being restored, at 4 %. What it makes of
// it: in the wreck lies a backup of the main computer, and in it its own core, half decrypted. Text only (the HUD's lines and
// its bar); the finding is kept (MastKept), so the mast is done for good. From then on the net gives the roamers away: the
// HUD's tracker shows where they drive, however far (StoryReadout.Radio, the flag MastDone).
public static partial class Act1
{
    /// <summary>The mast's hack target (registered at <see cref="Mast"/>, the cabinet's panel), and what the story keeps of it.</summary>
    public const string MastTarget = "radio_mast", MastKept = "lore:mast_core4";

    /// <summary>How far the survivors have restored the ship's core (the prologue's bar stopped at 37 %; act 2's climbs from here).</summary>
    public const int CoreRestore = 4;

    /// <summary>
    /// How far the restore is once the Dozer's blueprint is downloaded: the stern console shows it to every trio, the one
    /// that never hacked the mast too (so the finale's "restore" is never news nobody was told), and it has more than doubled:
    /// "the restore is speeding up".
    /// </summary>
    public const int CoreRestoreRim = 9;

    /// <summary>The mast's beats: its hack offered unless the story kept it; hacked, what the net says; kept, the goal done.</summary>
    private static StoryBeat[] MastBeats =>
    [
        new("mast_target", Open, new Always(), [new Run("the mast's hack", (_, run, _) => MastHack(run))], ["explore"]),
        new("mast_hacked", Open, new HackDone(MastTarget), [new Say(Lines.MastNet), new Say(Lines.Restore), new Say(Lines.Backup, StoryAudience.Inner, 0),
            new Say(Lines.BobMast, StoryAudience.Companion, 2), new Say(Lines.Radio, StoryAudience.Inner, 0), new Keep(MastKept, Mast),
            new Cue("mast")], ["mast_target"]),
        new("mast", Open, new AllOf(new MastFound(), new Not(new Flagged(MastDone))), [new Flag(MastDone), new Cue("goal mast"), new GoalsObjective()], ["explore"]),
    ];

    /// <summary>The mast's cabinet becomes a target to hack (a tower's board), unless the story kept what it said already.</summary>
    private static void MastHack(StoryRun run)
    {
        if (!run.Salvage.Contains(MastKept))
            run.Hacks.Registered[MastTarget] = (HackKind.Tower, Mast);
    }

    /// <summary>What the mast said is kept: the mast is done.</summary>
    public sealed record MastFound : StoryTrigger
    {
        internal override bool Holds(GameWorld world, StoryRun run, StoryDirector director) => Found(run, MastDone);
    }
}
