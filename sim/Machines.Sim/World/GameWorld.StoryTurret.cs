using Machines.Import.Model;
using Machines.Sim.Story;
using Machines.Sim.Survival;

namespace Machines.Sim.World;

// The story's Locator turns its head as a turret (user 2026-12-01: "L7s Turm soll drehbar sein und der Bolter in Richtung
// Sicht ausgerichtet sein. Bolter an die Seite").
public sealed partial class GameWorld
{
    /// <summary>How fast the story's Locator turns its head, degrees a second: about as fast as a driver looks round.</summary>
    public const float StoryTurretRate = 240;

    /// <summary>
    /// The stats a hero is set down or refitted with: its build's, but in a chapter after the prologue the Locator (the only
    /// Geo Locator a story has: the Grunts take no locator) turns its head as an upper body, so its Bolter on the head's side
    /// looks where its driver looks rather than where its legs walk (the crab's model, tools/wired-models, has the head as
    /// its upper body). The prologue keeps its Locator as it was made and tuned for (its armoury's boss charges the trio by
    /// it, StoryChargeTests); Wired's crab aims with its hull as before.
    /// </summary>
    private MachineLevel StoryTurret(HeroBuild build, PlayerId? owner) =>
        Story is { } run && run.Options.Chapter != StoryOptions.Prologue && build.Spec.Type == "GEO_LOCATOR"
        && build.Stats.HardwareLevel == 1 && !build.TurnsUpperBody
            ? build.Stats with { BodyTurnLink = "head", BodyTurnRate = StoryTurretRate }
            : build.Stats;
}
