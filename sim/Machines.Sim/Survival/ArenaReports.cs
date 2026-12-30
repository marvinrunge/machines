using Machines.Sim.World;

namespace Machines.Sim.Survival;

/// <summary>
/// Which of the original's spoken reports an arena lets through. Its troops are Grunts by the dozen, and every one of them
/// near death reported it every four seconds, one after the other without end (user 2026-12-30: "Grunts spammen ihre Rufe
/// komplett viel zu viel in der Arena"). A player hears of the machines only its own hero, and all that its base says.
/// </summary>
public static class ArenaReports
{
    /// <summary>Whether <paramref name="player"/> hears the voice mail <paramref name="mail"/> of its race in an arena: no machine's but its own hero's.</summary>
    public static bool Heard(GameWorld world, PlayerId player, GameEvent mail) =>
        mail.Kind == GameEventKind.VoiceMail && (mail.Actor == 0 || world.HeroOf(player)?.Id == mail.Actor);
}
