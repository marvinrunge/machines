using Machines.Sim.World;

namespace Machines.Sim.Story;

/// <summary>
/// Which of the original's spoken reports a story still lets through. The story has its own voices, so the reports (a
/// Grunt selected, moving, damaged) stay quiet there (play test 2026-11-24); only the warning that the player's own hero is
/// near death is heard, the original's <c>VID_&lt;voice&gt;_NEAR_DEATH</c> (user 2026-12-18: "keine warnung bei wenig leben
/// bzw. normale warn sound wie im original abspielen reicht"). It comes as the original gave it
/// (GameWorld.ReportHit): when a foe hits a machine at or below 35 % of its hit points, at most once in four seconds.
/// Nothing is shown for it.
/// </summary>
public static class StoryReports
{
    /// <summary>The ending of the near-death report's id.</summary>
    public const string NearDeath = "_NEAR_DEATH";

    /// <summary>Whether <paramref name="player"/> hears the voice mail <paramref name="mail"/> in a story: its own hero's near-death report only.</summary>
    public static bool Heard(GameWorld world, PlayerId player, GameEvent mail) =>
        mail.Kind == GameEventKind.VoiceMail
        && mail.Detail?.EndsWith(NearDeath, StringComparison.Ordinal) == true
        && world.HeroOf(player) is { } hero
        && hero.Id == mail.Actor;
}
