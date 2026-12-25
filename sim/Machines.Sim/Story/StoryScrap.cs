namespace Machines.Sim.Story;

/// <summary>
/// The trio's scrap after the prologue (user 2026-12-01: "Reparaturen kosten BMU, BMU sammelt man von Gegner Wracks"):
/// the wrecks of the foes it destroys lie where they fell until one of the trio drives over them, and their BMUs go into
/// one stock the three share (<see cref="StoryRun.Scrap"/>); mending a Grunt and the powered pod's mending of the
/// Locator are paid from it, by the share of hit points given back. Without BMUs nothing is mended. A Grunt's wreck pays
/// 17 (half its 35), so a whole mend costs about two. The prologue has none of it: its armoury mends for free, its wave
/// wrecks are stripped.
/// </summary>
public static class StoryScrap
{
    /// <summary>How far beyond the hero's own radius a wreck is picked up, metres.</summary>
    public const float Reach = 4;

    /// <summary>What mending a Grunt from nothing to whole costs, in BMUs (less for less).</summary>
    public const float MendCost = 30;

    /// <summary>What the pod's mending of the Locator from nothing to whole costs, in BMUs.</summary>
    public const float PodCost = 30;

    /// <summary>
    /// Set once a foe's wreck has lain on the map in this match (GameWorld.UpdateStoryScrap, before the wreck can be picked
    /// up): a chapter's script hangs on it what the trio is told at its first wreck (act 1: what its parts are and what
    /// they pay for, the view's hint <c>scrap</c>; play test 2026-12-12, A1-05: nobody had said where BMU come from).
    /// </summary>
    public const string WreckSeen = "scrap_wreck_seen";
}
