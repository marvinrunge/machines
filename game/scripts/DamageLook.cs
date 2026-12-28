using System;

/// <summary>
/// How worn the paint of a machine or building is and how much of a wreck it looks (LackShader), from how long it has stood
/// in the field and the hit points it has now. Godot-free, so the tests can check it. What was repaired looks repaired: until
/// 0.9.7 the worst damage ever taken left scars for good, and players took a machine at full strength for a damaged one.
/// </summary>
public static class DamageLook
{
    // Twenty minutes in the field wear as much as they can; a wreck's worth of damage does the rest.
    private const float WornAfter = 1200, WornByTime = 0.3f, WornByDamage = 0.5f;

    // In steps, each of which every part has to be told.
    private const float Step = 0.05f;

    /// <summary>
    /// How old the paint looks and how much of a wreck the hull, both 0 to 1 in steps: <paramref name="fresh"/> is the age of new
    /// paint, <paramref name="served"/> the seconds in the field, <paramref name="lost"/> the share of its hit points gone now.
    /// </summary>
    public static (float Age, float Wreck) Of(float fresh, float served, float lost, bool weathered = false)
    {
        lost = Math.Clamp(lost, 0, 1);
        var age = weathered ? 1 : Math.Min(1, fresh + WornByTime * Math.Min(served / WornAfter, 1) + WornByDamage * lost);
        return (Snapped(age), Snapped(Wreck(lost)));
    }

    /// <summary>How much of a wreck a machine looks with that share of its hit points gone: not at all to half of them, wholly near the end.</summary>
    private static float Wreck(float lost)
    {
        var t = Math.Clamp((lost - 0.45f) / 0.45f, 0, 1);
        return t * t * (3 - 2 * t);
    }

    private static float Snapped(float value) => MathF.Floor(value / Step + 0.5f) * Step;
}
