namespace Machines.Sim.Survival;

/// <summary>What the arena's proving ground keeps (GameWorld.ArenaProving).</summary>
public sealed class ArenaProving
{
    /// <summary>Troops there may be on it before no more are set down.</summary>
    public const int MostTroops = 15;

    /// <summary>Whether the player's abilities are ready again as soon as they are over.</summary>
    public bool Free { get; internal set; } = true;

    /// <summary>Whether nothing hurts the player.</summary>
    public bool Shield { get; internal set; } = true;

    /// <summary>The machines that are there to be shot at: they stand and hold their fire.</summary>
    public SortedSet<int> Still { get; } = [];

    /// <summary>The boss that was called and has not come yet.</summary>
    public ArenaBossKind? Called { get; internal set; }

    internal void MixInto(Action<long> mix)
    {
        mix((Free ? 1 : 0) + (Shield ? 2 : 0) + (Called is null ? 0 : 4));
        foreach (var still in Still)
            mix(still);
    }
}
