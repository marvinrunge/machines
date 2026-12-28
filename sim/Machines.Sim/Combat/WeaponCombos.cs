namespace Machines.Sim.Combat;

/// <summary>Where a weapon sits on a machine or building.</summary>
public enum Mounting
{
    Left,
    Right,
    Top,

    /// <summary>
    /// The automatic mounts of a Wired chassis, the remake's own: what stands there fires on its own (<see cref="AutoGun"/>)
    /// and never at a trigger. Only ever appended: a slot is saved and sent by its number.
    /// </summary>
    Auto1,
    Auto2,
    Auto3,
}

/// <summary>The two kinds of mountings: those a driver fires, and those that fire on their own.</summary>
public static class Mountings
{
    /// <summary>The mountings with a trigger, which the original has as well: left, right, top.</summary>
    public static readonly IReadOnlyList<Mounting> Driven = [Mounting.Left, Mounting.Right, Mounting.Top];

    /// <summary>The mountings that fire on their own, which only some of Wired's chassis have.</summary>
    public static readonly IReadOnlyList<Mounting> Auto = [Mounting.Auto1, Mounting.Auto2, Mounting.Auto3];

    public static bool IsAuto(this Mounting mounting) => mounting > Mounting.Top;

    /// <summary>
    /// The trigger of a weapon its driver fires: its own mounting's; for one on an upper mount a chassis leaves to its driver
    /// (<see cref="Survival.ChassisSlot.Driven"/>, the Paladin's) that of the gun below it, the first being on the left.
    /// </summary>
    public static Mounting Trigger(this Mounting mounting) => mounting switch
    {
        Mounting.Auto1 => Mounting.Left,
        Mounting.Auto2 => Mounting.Right,
        Mounting.Auto3 => Mounting.Top,
        _ => mounting,
    };

    /// <summary>How a combo names a mounting: L, R, T, and A1 to A3 for the automatic ones.</summary>
    public static string Token(this Mounting mounting) => mounting.IsAuto() ? $"A{mounting - Mounting.Top}" : mounting.ToString()[..1];
}

/// <summary>
/// Splits a weapon combo name into its mounted weapons, e.g.
/// <c>LR_HEAVY_BOLTER1_X2</c> → left and right <c>HEAVY_BOLTER1</c>,
/// <c>L_PULSE_RIFLE_R_SUPERCHARGE_ADVANCED</c> → left <c>PULSE_RIFLE</c>, right <c>SUPERCHARGE_ADVANCED</c>.
/// </summary>
public static class WeaponCombos
{
    private static readonly Dictionary<string, Mounting[]> Mounts = new()
    {
        ["L"] = [Mounting.Left],
        ["R"] = [Mounting.Right],
        ["T"] = [Mounting.Top],
        ["A1"] = [Mounting.Auto1],
        ["A2"] = [Mounting.Auto2],
        ["A3"] = [Mounting.Auto3],
        ["LR"] = [Mounting.Left, Mounting.Right],
        ["LRT"] = [Mounting.Left, Mounting.Right, Mounting.Top],
    };

    public static IReadOnlyList<(Mounting Mounting, string Weapon)> Split(string combo)
    {
        var result = new List<(Mounting, string)>();
        Mounting[]? mounts = null;
        var weapon = new List<string>();

        void Flush()
        {
            if (mounts is null)
                return;
            if (weapon.Count == 0)
                throw new FormatException($"weapon combo '{combo}' has a mounting without a weapon");
            foreach (var mount in mounts)
                result.Add((mount, Canonical(string.Join('_', weapon))));
            weapon.Clear();
        }

        foreach (var token in combo.Split('_'))
        {
            if (Mounts.TryGetValue(token, out var next))
            {
                Flush();
                mounts = next;
            }
            else if (token.Length >= 1 && token[0] == 'X' && token[1..].All(char.IsDigit))
            {
                // _X2/_X3 repeat what the mounting already says; a bare _X (a typo in the data) is ignored too.
            }
            else if (mounts is null)
            {
                throw new FormatException($"weapon combo '{combo}' does not start with a mounting");
            }
            else
            {
                weapon.Add(token);
            }
        }
        Flush();
        return result;
    }

    /// <summary>Combo names that differ from the weapon's parmdata name (MachLogScenario's combo table).</summary>
    private static string Canonical(string weapon) => weapon switch
    {
        "TREACHERY" => "ORB_OF_TREACHERY",
        _ => weapon,
    };
}
