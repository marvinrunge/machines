using Machines.Sim.World;
using NVector2 = System.Numerics.Vector2;

namespace Machines.Game;

// Using and hacking by looking (play test 2026-12-12, G-02: "one often only has to stand somewhere roughly to use or hack
// something"). What Use and the hack act on is the thing in reach this player looks at: the line of its look passes over
// it, or its hero stands upon it (Machines.Sim.Story.UseLook). The prompt, the key and the gold brackets round the thing
// (StoryHud.DrawAimed) all ask here, so they agree. The look is the view's own yaw, which the world does not know: the
// command names its target and the world checks the reach as before, so nothing of this is in the lockstep. In a view
// without a free look (classic driving) the nearest in reach is taken, as it was.
public partial class Game
{
    /// <summary>Where this player looks in a story, radians as the sim's facings (0 east, counter-clockwise); no number in a view without a free look.</summary>
    public static float LookYaw { get; private set; } = float.NaN;

    /// <summary>Each frame: the look for the story's prompts.</summary>
    private void FollowLook() => LookYaw = World.Story is not null && FreeLook && float.IsFinite(_aimYaw) ? _aimYaw : float.NaN;

    /// <summary>The target Use would act on for this player as it looks; null when it looks at nothing in reach.</summary>
    public static string? AimedUse(GameWorld world) => world.StoryUseAimed(Me, LookYaw)?.Target;

    /// <summary>The hack this player would plug into as it looks; null when it looks at none in reach.</summary>
    public static string? AimedHack(GameWorld world) => world.StoryHackAimed(Me, LookYaw)?.Target;

    /// <summary>Where the thing is that the hack or Use would act on now, and how large: the hack first, as the key takes it.</summary>
    public static (NVector2 At, float Radius)? AimedAt(GameWorld world) =>
        world.StoryHackAimed(Me, LookYaw) is { } hack ? (hack.At, 0)
        : world.StoryUseAimed(Me, LookYaw) is { } use ? (use.At, use.Radius) : null;
}
