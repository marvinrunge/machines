using Machines.Sim.Combat;
using Machines.Sim.Story;

namespace Machines.Sim.World;

/// <summary>
/// The crash planet's sand in the trio's guns (acts 1 and 2, docs/STORY.md: the old weapons "klemmen"): now and then a
/// Bolter of the trio's jams as its trigger is pulled. The burst does not go off and the reload runs that much longer; the
/// view clicks and the HUD says so (the cue <c>jam &lt;machine&gt;</c>). The chance is drawn from the tick, the machine and the
/// mounting, not from the world's random numbers, so nothing else's draws move.
/// </summary>
public sealed partial class GameWorld
{
    /// <summary>The share of a trio's Bolter's bursts that jam on the crash planet.</summary>
    public const float StoryJamChance = 0.08f;

    /// <summary>How much longer a jammed Bolter's reload runs, seconds.</summary>
    public const float StoryJamSeconds = 1.6f;

    /// <summary>Whether the burst a trio's Bolter opens now jams (and the cue for it, when it does).</summary>
    private bool StoryJams(Actor shooter, WeaponMount weapon)
    {
        if (Story is not { } run || !StoryOptions.OnCrashPlanet(run.Options.Chapter) || weapon.Spec.TypeName != StoryWaves.Bolter
            || shooter is not Machine machine || !run.Seats.Any(s => HeroOf(s)?.Id == machine.Id))
            return false;
        var mixed = unchecked((uint)Tick * 2654435761u ^ (uint)machine.Id * 2246822519u ^ (uint)weapon.Mounting * 3266489917u);
        mixed ^= mixed >> 15;
        mixed *= 0x2c1b3c6du;
        mixed ^= mixed >> 12;
        if (mixed % 10000 >= StoryJamChance * 10000)
            return false;
        StoryEvents.Cue(this, $"jam {machine.Id}", machine.Position, machine.Id);
        return true;
    }
}
