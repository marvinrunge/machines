namespace Machines.Game;

/// <summary>
/// Keeps the garbage collector's pauses short in a match. Left to itself it gathers the first generation about once a
/// second, after some 12 to 20 MiB, and the pause (6 to 8 ms, more with many machines) drew that frame late; gathered after
/// every 4 MiB it pauses three or four times a second for about 2 ms each, which no frame shows. The game asks for it once a
/// frame (<see cref="Game"/>). A smaller first generation set for the runtime (DOTNET_GCgen0size) would do the same, but the
/// runtime reads that only from the environment, not from the game's runtimeconfig.
/// </summary>
public static class GarbagePacer
{
    private const long Budget = 4 * 1024 * 1024;

    private static long _gathered = GC.GetTotalAllocatedBytes();

    /// <summary>Gathers the first generation once <see cref="Budget"/> has been given out since the last time.</summary>
    public static void Pace()
    {
        var allocated = GC.GetTotalAllocatedBytes();
        if (allocated - _gathered < Budget)
            return;
        _gathered = allocated;
        GC.Collect(0, GCCollectionMode.Forced, blocking: true, compacting: false);
    }
}
