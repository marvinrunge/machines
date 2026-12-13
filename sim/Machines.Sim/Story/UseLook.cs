using System.Numerics;

namespace Machines.Sim.Story;

/// <summary>
/// Whether a hero looks at a thing it could use or hack (play test 2026-12-12, G-02: "one often only has to stand somewhere
/// roughly to use or hack something"). A thing in reach is offered to a player only when the line it looks along passes
/// over it, or when it stands upon it. The look is the player's own (the view's yaw, which the world does not know), so
/// this is asked by the client with its look and never by the world's own rules: a Use or a hack arrives with its target
/// named, and the world checks the reach as before. The computer's Grunts and the scripted runs name their targets too.
/// </summary>
public static class UseLook
{
    /// <summary>How far beside a thing's middle (beyond its own radius) the line of the look may pass, metres.</summary>
    public const float Slack = 2;

    /// <summary>Within this of touching a thing, metres, the hero stands upon it: it is offered whatever way it looks.</summary>
    public const float Upon = 0.5f;

    /// <summary>
    /// Whether a hero at <paramref name="from"/> with a body of radius <paramref name="body"/>, looking along
    /// <paramref name="look"/> (radians as a facing: 0 east, counter-clockwise), looks at a thing of radius
    /// <paramref name="radius"/> at <paramref name="at"/>. A look that is not a number (a view without a free look) looks
    /// at everything.
    /// </summary>
    public static bool Looks(Vector2 from, float look, Vector2 at, float radius, float body)
    {
        if (!float.IsFinite(look))
            return true;
        var to = at - from;
        if (to.Length() <= body + radius + Upon)
            return true;
        var ahead = new Vector2(MathF.Cos(look), MathF.Sin(look));
        if (Vector2.Dot(to, ahead) <= 0)
            return false;
        return MathF.Abs(to.X * ahead.Y - to.Y * ahead.X) <= Slack + radius;
    }
}
