using System.Numerics;
using static Machines.Sim.Story.Then;
using static Machines.Sim.Story.When;

namespace Machines.Sim.Story;

// Act 1's finale (docs/STORY.md, Akt 1 im Detail, scene 7 "Der Kraterrand"): with the graveyard, the radio mast and the wreck
// done, the survivors' restore of the ship's core has gone far enough that the one who leads them wakes. The trio goes to
// the crater's rim: below lies the broken mothership, and round it the survivors' camp has grown (the view's, with each goal
// done: lights and stores, a smelter, a mine, watch towers), and out on the plain the torn-off hull section act 2 begins
// with. No film there any more and no card (user 2026-12-19: the Löscher's scene on the rim out "erstmal", he belongs to
// act 2; act 1 does not end there, the ship is to be built after it, "A"): after a moment on the rim the story goes on in
// act 2 at once (Then.Travel), as it goes below ground and up again. The film kraterrand.cut is kept, unplayed.
public static partial class Act1
{
    /// <summary>
    /// The place on the crater's rim the finale asks for: its crest just east of the breach the way down cuts, over the stern
    /// field, where nothing of the rim stands between the trio and the camp on the crater's floor or the wreck's bow (out of
    /// the crater, so no sneaking there, and further from the stern field than its guards go).
    /// </summary>
    public static readonly Vector2 RimView = new(2298, 1248);

    /// <summary>How near the rim's place the Locator must come for the finale's film, metres.</summary>
    public const float RimViewReach = 14;

    /// <summary>
    /// Where the Löscher stands in the film: on the bow's deck by its broken end, some 53 m over the plain (its highest
    /// point, 2351,702, lies in the smoke that rises by the break), looking up at the rim.
    /// </summary>
    public static readonly Vector2 BowTop = new(2398, 748);

    /// <summary>The finale's film (data/planets/wrackoede/kraterrand.cut), the Löscher on the bow; not played since 2026-12-19.</summary>
    public const string FinaleFilm = "kraterrand";

    /// <summary>How long the film ran on the rim before the act ended, seconds (its test keeps it in step).</summary>
    public const float FinaleSeconds = 25;

    /// <summary>How long the trio looks down from the rim before the story goes on in act 2, seconds.</summary>
    public const float RimLookSeconds = 4;

    /// <summary>The camp round the wreck as the view shows it: how far it has grown, one stage for each goal done (0 to 3).</summary>
    public static int CampStage(StoryRun run) => Math.Min(3, Goals.Count(g => run.Flags.Contains(g.Flag)));

    /// <summary>
    /// The finale's beats: with the blueprint downloaded L-7 feels the restore speeding up and the objective asks for the
    /// rim; there the trio looks down a moment, and the story goes on in act 2 from its start (act 1 done).
    /// </summary>
    private static StoryBeat[] FinaleBeats =>
    [
        new("finale", Open, new Flagged(WreckDone), [
            new Objective("To the crater's rim", At(RimView)),
            // The stern console's bar for every trio; what L-7 says depends on whether the mast told it of the restore before.
            new Say(Lines.RestoreRim),
            new Run("what L-7 makes of the bar", (world, run, director) =>
                new Say(run.Salvage.Contains(MastKept) ? Lines.Rim : Lines.RimFirst, StoryAudience.Inner, 0).Do(world, run, director)),
            new Cue("finale"),
        ], ["explore"]),
        new("crater_rim", Open, new Near(At(RimView), RimViewReach), [
            new Objective(null),
            new Cue("rim view"),
        ], ["finale"]),
        new("act_end", Open, new Since("crater_rim", RimLookSeconds), [new Travel(StoryOptions.Act2, 0)], ["crater_rim"]),
    ];
}
