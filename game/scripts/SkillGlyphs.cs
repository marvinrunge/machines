namespace Machines.Game;

/// <summary>
/// The line drawings of the arena's abilities (<see cref="Machines.Sim.Survival.ArenaLines"/>) by their ids, on the grid of
/// <see cref="HangarGlyphs"/>. Free of Godot. Arena is the remake's own addition.
/// </summary>
public static class SkillGlyphs
{
    private static float[] Ring(float x, float y, float r, int sides = 14)
    {
        var line = new float[(sides + 1) * 2];
        for (var i = 0; i <= sides; i++)
        {
            var angle = MathF.Tau * i / sides;
            (line[i * 2], line[i * 2 + 1]) = (x + r * MathF.Cos(angle), y + r * MathF.Sin(angle));
        }
        return line;
    }

    public static readonly IReadOnlyDictionary<string, float[][]> All = new Dictionary<string, float[][]>
    {
        // Grunt: a grenade with its lever, a plate held up, a ram's wedge with the way behind it.
        ["grenade"] = [Ring(7.5f, 10, 4.5f), [6, 5.5f, 6, 3, 9, 3, 9, 5.5f], [9, 3, 13, 4, 14, 8], [4, 10, 11, 10]],
        ["plate"] = [[3, 2, 13, 2, 13, 9, 8, 15, 3, 9, 3, 2], [5.5f, 4.5f, 10.5f, 4.5f], [8, 4.5f, 8, 11.5f]],
        ["charge"] = [[9, 2, 15, 8, 9, 14], [9, 2, 9, 14], [1, 4, 6, 4], [1, 8, 6, 8], [1, 12, 6, 12]],

        // Reaper: a step aside, a blade's arc, a leap.
        ["step"] = [[2, 8, 12, 8], [9, 4.5f, 13, 8, 9, 11.5f], [2, 4, 2, 12], [15, 3, 15, 13]],
        ["blade"] = [[2, 14, 6, 6, 14, 2, 11, 9, 4, 14.5f, 2, 14], [6, 10, 9, 13], [2, 14, 1, 15]],
        ["leap"] = [[2, 13, 4, 6, 8, 3, 12, 6, 13.5f, 11], [11, 9, 13.5f, 12, 15.5f, 8.5f], [1, 14.5f, 15, 14.5f]],

        // Knight: flames from a nozzle, a mantle of shells, a gun with bolts either side, a beam through a ring.
        ["burn"] = [[8, 1, 11.5f, 5.5f, 12.5f, 10, 10, 14, 6, 14, 3.5f, 10, 5, 6, 6.5f, 8, 8, 1], [8, 9, 9.5f, 11.5f, 8, 14, 6.5f, 11.5f, 8, 9]],
        ["mantle"] = [Ring(8, 8, 6.5f, 6), Ring(8, 8, 3.5f, 6), [8, 1.5f, 8, 4.5f], [8, 11.5f, 8, 14.5f]],
        ["overload"] = [[9, 1, 4, 9, 8, 9, 7, 15, 12, 7, 8, 7, 9, 1], [1, 4, 3, 4], [1, 8, 2.5f, 8], [13, 8, 15, 8], [13, 12, 15, 12]],
        ["beam"] = [[1, 7, 15, 7], [1, 9, 15, 9], Ring(5, 8, 4), [12, 3, 15, 5], [12, 13, 15, 11]],

        // Ballista: a shot with its push back, an anchor, rockets in a row.
        ["recoil"] = [[7, 8, 14, 8], [11, 5, 14.5f, 8, 11, 11], [6, 4, 2, 8, 6, 12], [6, 2, 6, 14]],
        ["anchor"] = [Ring(8, 3, 1.8f, 10), [8, 5, 8, 14.5f], [5, 7, 11, 7], [2, 9.5f, 3.5f, 13, 8, 14.5f, 12.5f, 13, 14, 9.5f]],
        ["carpet"] = [[3, 1, 3, 9], [1, 7, 3, 10, 5, 7], [8, 3, 8, 11], [6, 9, 8, 12, 10, 9], [13, 1, 13, 9], [11, 7, 13, 10, 15, 7], [1, 14.5f, 15, 14.5f]],

        // Tactician: a pulse crossed out, a spanner in a field, a beam from the sky.
        ["jam"] = [[1, 8, 4, 8, 5.5f, 3, 8, 13, 10, 5, 11.5f, 8, 15, 8], [2, 14, 14, 2]],
        ["workshop"] = [[5, 11, 10, 6], [10, 6, 9.5f, 4, 11.5f, 2.5f, 11.5f, 4.5f, 13.5f, 4.5f, 12, 6.5f, 10, 6], [4, 10, 6, 12], [1, 11, 1, 15, 5, 15], [11, 15, 15, 15, 15, 11], [1, 5, 1, 1, 5, 1]],
        ["ion"] = [[6.5f, 1, 6.5f, 10], [9.5f, 1, 9.5f, 10], [2, 13, 5, 10.5f, 11, 10.5f, 14, 13, 11, 15, 5, 15, 2, 13]],

        // Builder: a turret on its foot, a folded wall, a siren.
        ["turret"] = [[4, 14.5f, 6, 10, 10, 10, 12, 14.5f, 4, 14.5f], [5, 10, 5, 5.5f, 11, 5.5f, 11, 10], [11, 6.5f, 15, 6.5f], [11, 8.5f, 15, 8.5f], [6.5f, 5.5f, 6.5f, 3, 9.5f, 3, 9.5f, 5.5f]],
        ["wall"] = [[1, 5, 5, 3, 5, 12, 1, 14, 1, 5], [5, 3, 8, 5, 8, 14, 5, 12], [8, 5, 11, 3, 11, 12, 8, 14], [11, 3, 15, 5, 15, 14, 11, 12]],
        ["alarm"] = [[4, 12, 4, 8, 5.5f, 5.5f, 8, 4.5f, 10.5f, 5.5f, 12, 8, 12, 12], [2.5f, 12, 13.5f, 12, 13.5f, 14.5f, 2.5f, 14.5f, 2.5f, 12], [8, 1, 8, 2.8f], [2, 3, 3.6f, 4.4f], [14, 3, 12.4f, 4.4f], [8, 7.5f, 8, 9.8f]],
        // The spies' cloak: an eye struck through.
        ["cloak"] = [[1, 8, 4, 4.8f, 8, 3.6f, 12, 4.8f, 15, 8, 12, 11.2f, 8, 12.4f, 4, 11.2f, 1, 8], Ring(8, 8, 2.4f, 12), [2.5f, 14, 13.5f, 2]],

        // Spies: three mines, a cloud, a machine turned round.
        ["mines"] = [Ring(3.5f, 11, 2.3f, 10), Ring(12.5f, 11, 2.3f, 10), Ring(8, 5, 2.6f, 10), [8, 1, 8, 2.4f], [3.5f, 7.5f, 3.5f, 8.7f], [12.5f, 7.5f, 12.5f, 8.7f]],
        ["smoke"] = [[3, 12, 1.5f, 9.5f, 3, 7, 5, 7, 6, 4, 9, 3.5f, 11, 6, 13.5f, 6.5f, 14.5f, 9.5f, 13, 12, 3, 12], [4, 14.5f, 12, 14.5f]],
        ["takeover"] = [[5, 5, 11, 5, 11, 11, 5, 11, 5, 5], [2, 9, 2, 3, 8, 3], [6, 1, 8.5f, 3, 6, 5], [14, 7, 14, 13, 8, 13], [10, 11, 7.5f, 13, 10, 15]],
    };
}
