using Godot;

namespace Machines.Game;

/// <summary>
/// The game's own update as the menus see it (<see cref="GameUpdate"/> does the work): every start of a packaged game asks
/// once, away from the main thread, whether there is a newer version; the main menu, the CD's page and the multiplayer
/// page then offer <see cref="UpdatePage"/>. The download goes on while the player plays, and nothing is exchanged
/// before they press Restart. A computer without internet, or a server that does not answer, is no message here.
/// </summary>
public static class Updates
{
    public enum State { None, Offered, Loading, Ready }

    private static bool _asked;

    public static State Now { get; private set; }

    /// <summary>The newer version, once one is found.</summary>
    public static GameUpdate.Offer? Offer { get; private set; }

    public static GameUpdate.Progress Progress { get; private set; } = new(0, 0, 0);

    /// <summary>Why the last download stopped; null while all is well.</summary>
    public static string? Failure { get; private set; }

    private static bool Asked => System.Environment.GetEnvironmentVariable("MACHINES_UPDATES") != "0" && AssetDownload.Variant(Paths.Root) is not null;

    /// <summary>
    /// At the start, before anything else: finishes an exchange that was cut off (then the game ends and comes back by
    /// itself: true), and takes up what the last one came to (<see cref="Told"/>).
    /// </summary>
    public static bool Resume(SceneTree tree)
    {
        if (!Asked || _asked)
            return false;
        try
        {
            if (GameSwap.Finish(Paths.Root) is { } result)
                Told = result;
            // The plan is written only once everything is staged; the player had pressed Restart, or the power went.
            else if (GameSwap.Read(Paths.Root) is not null && Directory.Exists(Path.Combine(Paths.Root, GameSwap.WorkFolder, GameSwap.OldFolder)))
            {
                GameUpdate.Swap(Paths.Root);
                tree.Quit();
                return true;
            }
        }
        catch (Exception exception) when (exception is IOException or UnauthorizedAccessException or System.ComponentModel.Win32Exception)
        {
            GD.PushWarning($"update: {exception.Message}");
        }
        return false;
    }

    /// <summary>What the last exchange came to, until the main menu has said it.</summary>
    public static (bool Done, string Version, string Error)? Told { get; set; }

    /// <summary>Asks the server, once a run. For automated checks MACHINES_UPDATES=take presses Update and Restart by itself.</summary>
    public static void Ask(SceneTree tree)
    {
        if (!Asked || _asked)
            return;
        _asked = true;
        var root = Paths.Root;
        Task.Run(async () =>
        {
            try
            {
                if (await GameUpdate.Look(root, AssetDownload.Source(AssetDownload.Address)) is { } offer)
                    (Offer, Now) = (offer, State.Offered);
                if (Now != State.Offered || System.Environment.GetEnvironmentVariable("MACHINES_UPDATES") != "take")
                    return;
                Load();
                while (Now == State.Loading)
                    await Task.Delay(100);
                Callable.From(() => GD.Print($"update: {Now} {Failure ?? Restart(tree)}")).CallDeferred();
            }
            catch (Exception exception)
            {
                Callable.From(() => GD.Print($"update: {exception.Message}")).CallDeferred();
            }
        });
    }

    /// <summary>Downloads the newer version, or goes on where it stopped.</summary>
    public static void Load()
    {
        if (Now != State.Offered || Offer is not { } offer)
            return;
        (Now, Failure, Progress) = (State.Loading, null, new(0, 0, 0));
        var root = Paths.Root;
        Task.Run(async () =>
        {
            try
            {
                if (!GameUpdate.Writable(root))
                    throw new UnauthorizedAccessException(Lang.T("the game may not write into its own folder ({0})", root));
                await GameUpdate.Prepare(root, offer, AssetDownload.Source(AssetDownload.Address), progress => Progress = progress);
                Now = State.Ready;
            }
            catch (Exception exception)
            {
                (Failure, Now) = (Why(exception), State.Offered);
            }
        });
    }

    /// <summary>Ends the game; the updater exchanges the files and starts the new version. Returns why it could not begin.</summary>
    public static string? Restart(SceneTree tree)
    {
        try
        {
            GameUpdate.Swap(Paths.Root);
        }
        catch (Exception exception) when (exception is IOException or UnauthorizedAccessException or System.ComponentModel.Win32Exception)
        {
            return Lang.T("The update failed: {0}", exception.Message);
        }
        tree.Quit();
        return null;
    }

    private static string Why(Exception exception) => exception switch
    {
        AssetDownload.DownloadException { Kind: AssetDownload.Failure.Offline } => Lang.T("The download server is not reached: is this computer online?"),
        AssetDownload.DownloadException { Kind: AssetDownload.Failure.Changed } => Lang.T("There is an even newer version by now: start the game again to get it."),
        AssetDownload.DownloadException { Kind: AssetDownload.Failure.Disk, Room: var (needed, free) } when needed > 0 =>
            Lang.T("Not enough room on the disk: the update needs {0}, {1} are free. Make room and try again.", DiscGatePage.Bytes(needed), DiscGatePage.Bytes(free)),
        AssetDownload.DownloadException { Kind: AssetDownload.Failure.Disk } => Lang.T("The disk is full. Make room and try again."),
        _ => Lang.T("The update failed: {0}", exception.Message),
    };

    /// <summary>For the screenshots: a made-up version, downloading.</summary>
    public static void Sample(bool loading)
    {
        _asked = true;
        const string news = "New in 0.9.11: an example.\n- The first thing. What it does, in a sentence or two, as the notes of a release say it.\n- The second thing. A little shorter.\n- Online: 0.9.11 plays only with 0.9.11. Everyone in a room needs this version.";
        var release = new GameUpdate.Release(1, "standard", "windows", "0.9.11", "", news, "Machines.exe", []);
        Offer = new GameUpdate.Offer(release with { Version = "0.9.10" }, release, [], 214L << 20);
        (Now, Progress) = loading ? (State.Loading, new(88L << 20, 214L << 20, 9.4 * 1048576)) : (State.Offered, Progress);
    }
}
