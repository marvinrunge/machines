using Machines.Sim.World;
using static Machines.Sim.Story.Then;
using static Machines.Sim.Story.When;

namespace Machines.Sim.Story;

// What act 1 keeps of itself over a visit below (the bunker, the tomb), besides its finds (user 2026-12-19, "B"): the act is
// built anew at its entry on the way up, so the roamers and the stern field's guards the trio has beaten are noted
// (BeatenMark) and stay beaten, and the top of the way down reached once (RimReached) brings the trio up at checkpoint 4.
// The marks go in StoryRun.Salvage without a cue: they travel with the run's options down and up again and are in its saved
// games, but are no finds of the host's story (StoryProgress.Salvaged), so a chapter begun anew has its foes again.
public static partial class Act1
{
    /// <summary>The kind of the marks of foes beaten: <c>beaten:&lt;role&gt;#&lt;n&gt;</c>, one for each of the role's machines.</summary>
    public const string BeatenKind = "beaten:";

    /// <summary>The mark of the top of the way down reached (<see cref="StoryRun.Salvage"/>): act 1 comes back at checkpoint 4.</summary>
    public const string RimReached = "act1:rim";

    /// <summary>The mark of the <paramref name="n"/>th machine of a role beaten (counted from 1).</summary>
    public static string BeatenMark(string role, int n) => $"{BeatenKind}{role}#{n}";

    /// <summary>How many machines of a role the marks say are beaten.</summary>
    public static int Beaten(IEnumerable<string> kept, string role)
    {
        var set = kept as ISet<string> ?? kept.ToHashSet(StringComparer.Ordinal);
        var n = 0;
        while (set.Contains(BeatenMark(role, n + 1)))
            n++;
        return n;
    }

    /// <summary>The roles whose beaten machines stay beaten: the roamers and the stern field's guards.</summary>
    private static IEnumerable<string> RemembersBeaten => Roamers.Concat(Guards).Select(g => g.Role);

    /// <summary>
    /// The places a role's machines are set down at, but as many fewer as the run came in with beaten
    /// (<see cref="StoryOptions.Salvage"/>): those set down are the first.
    /// </summary>
    private static IReadOnlyList<string> NotBeaten(StoryRun run, string role, IReadOnlyList<string> places) =>
        [.. places.Take(Math.Max(0, places.Count - Beaten(run.Options.Salvage, role)))];

    /// <summary>The beats that note what is beaten and the rim reached.</summary>
    private static StoryBeat[] BeatenBeats =>
    [
        new("beaten", Open, new Always(), [new Run("the foes beaten noted", (world, run, director) => NoteBeaten(world, run, director))],
            ["explore"], Repeat: true, Every: 1),
    ];

    /// <summary>
    /// Each machine of a remembered role that is gone (beaten, or taken off the map) noted, on top of those the run came in
    /// with beaten.
    /// </summary>
    private static void NoteBeaten(GameWorld world, StoryRun run, StoryDirector director)
    {
        foreach (var role in RemembersBeaten)
        {
            if (!director.Cast.TryGetValue(role, out var ids) || ids.Count == 0)
                continue;
            var gone = Beaten(run.Options.Salvage, role) + ids.Count - director.Of(world, role).Count();
            for (var n = 1; n <= gone; n++)
                run.Salvage.Add(BeatenMark(role, n));
        }
    }

    /// <summary>
    /// The checkpoint act 1 is come back to from below: 4 once the top of the way down was reached (<see cref="RimReached"/>),
    /// else the one asked for.
    /// </summary>
    public static int BackAt(StoryRun run, int asked) => run.Salvage.Contains(RimReached) ? Math.Max(asked, 4) : asked;
}
