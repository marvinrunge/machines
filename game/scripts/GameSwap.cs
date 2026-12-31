using System.Diagnostics;

namespace Machines.Game;

/// <summary>
/// The last step of an update (<see cref="GameUpdate"/>): puts the new files in place of the old while the game is not
/// running, and starts it again. The game writes the plan (<see cref="PlanName"/>) and starts the small program
/// tools/updater, which is only this class; it runs from a copy in the work folder, so it can be replaced itself.
/// <para>
/// Every old file is moved aside before the new one takes its place, so nothing is copied and nothing is lost: where a
/// file cannot be replaced, all are moved back and the old version starts again. Interrupted by a power cut, the plan is
/// still there, and running it again goes on where it was (the game does so at its next start). Nothing here needs Godot
/// or reflection: the program is trimmed.
/// </para>
/// </summary>
public static class GameSwap
{
    /// <summary>Beside the program: the staged files, the plan, and the old files until the new version has started.</summary>
    public const string WorkFolder = "update";

    public const string NewFolder = "new", OldFolder = "old", PlanName = "plan.txt", ResultName = "result.txt";

    /// <summary>The updater as it lies beside the game.</summary>
    public static string Program => OperatingSystem.IsWindows() ? "Machines.Updater.exe" : "Machines.Updater";

    /// <summary>What to do: the files to put in place, those to take away, and the program to start after it (paths with '/').</summary>
    public sealed record Plan(IReadOnlyList<string> Replace, IReadOnlyList<string> Delete, string Start, string Version);

    public static void Write(string root, Plan plan)
    {
        var file = Path.Combine(root, WorkFolder, PlanName);
        // Whole or not at all: a plan cut short would leave half a game.
        File.WriteAllLines(file + ".part", [$"V {plan.Version}", $"S {plan.Start}", .. plan.Replace.Select(path => $"R {path}"), .. plan.Delete.Select(path => $"D {path}"), "E"]);
        File.Move(file + ".part", file, overwrite: true);
    }

    /// <summary>The plan that waits, or null (also where it is not whole).</summary>
    public static Plan? Read(string root)
    {
        var file = Path.Combine(root, WorkFolder, PlanName);
        if (!File.Exists(file))
            return null;
        var lines = File.ReadAllLines(file);
        if (lines is not [.., "E"])
            return null;
        string[] Of(char kind) => lines.Where(line => line.Length > 2 && line[0] == kind && line[1] == ' ').Select(line => line[2..]).ToArray();
        return Of('S') is [var start] && Of('V') is [var version] ? new Plan(Of('R'), Of('D'), start, version) : null;
    }

    /// <summary>Whether a path of a list stays inside the game's folder.</summary>
    public static bool Inside(string path) =>
        path.Length > 0 && !path.Contains('\\') && !path.Contains(':') && !path.StartsWith('/') && path.Split('/').All(part => part is not ("" or "." or ".."))
        && path.All(letter => letter >= ' ');

    private static string At(string folder, string path) => Path.Combine(folder, path.Replace('/', Path.DirectorySeparatorChar));

    /// <summary>
    /// Carries out the plan in <paramref name="root"/>. Returns null, or why it did not work; then everything is as it
    /// was. <paramref name="patience"/> is how long a file held by another program (a virus scanner) is waited for.
    /// </summary>
    public static string? Run(string root, Plan plan, TimeSpan patience)
    {
        var work = Path.Combine(root, WorkFolder);
        var (fresh, old) = (Path.Combine(work, NewFolder), Path.Combine(work, OldFolder));
        // In the order done, to be undone from the end.
        List<Action> undo = [];
        try
        {
            if (plan.Replace.Concat(plan.Delete).Append(plan.Start).FirstOrDefault(path => !Inside(path)) is { } outside)
                throw new IOException($"{outside} is outside the game");
            foreach (var path in plan.Replace)
            {
                var (target, source, aside) = (At(root, path), At(fresh, path), At(old, path));
                if (!File.Exists(source))
                {
                    // Done by a run that was interrupted.
                    if (File.Exists(target) && (File.Exists(aside) || File.Exists(aside + ".none")))
                        continue;
                    throw new IOException($"{path} is missing in the update");
                }
                if (File.Exists(target))
                    Aside(target, aside);
                else if (!File.Exists(aside))
                {
                    // It was not there before: undoing takes it away again, and an interrupted run is told apart by this.
                    Directory.CreateDirectory(Path.GetDirectoryName(aside)!);
                    File.WriteAllText(aside + ".none", "");
                }
                Move(source, target, patience);
                undo.Add(() => Move(target, source, patience));
            }
            foreach (var path in plan.Delete)
                if (At(root, path) is var target && File.Exists(target))
                    Aside(target, At(old, path));
            return null;
        }
        catch (Exception exception) when (exception is IOException or UnauthorizedAccessException)
        {
            foreach (var step in Enumerable.Reverse(undo))
            {
                try
                {
                    step();
                }
                catch (Exception again) when (again is IOException or UnauthorizedAccessException)
                {
                    return $"{exception.Message} (and undoing: {again.Message})";
                }
            }
            return exception.Message;
        }

        void Aside(string target, string aside)
        {
            Move(target, aside, patience);
            undo.Add(() => Move(aside, target, patience));
        }
    }

    private static void Move(string from, string to, TimeSpan patience)
    {
        Directory.CreateDirectory(Path.GetDirectoryName(to)!);
        for (var clock = Stopwatch.StartNew(); ; Thread.Sleep(200))
        {
            try
            {
                File.Move(from, to, overwrite: true);
                return;
            }
            catch (Exception exception) when (exception is IOException or UnauthorizedAccessException && clock.Elapsed < patience)
            {
            }
        }
    }

    /// <summary>The updater's whole work: waits for the game to end, carries out the plan, notes the result, starts the game.</summary>
    /// <param name="args">The game's folder, and the game's process id (0 for none).</param>
    public static int Work(string[] args)
    {
        if (args is not [var root, var id] || !int.TryParse(id, out var process) || Read(root) is not { } plan)
            return 2;
        var work = Path.Combine(root, WorkFolder);
        string? error = null;
        try
        {
            if (process != 0)
            {
                using var game = Process.GetProcessById(process);
                if (!game.WaitForExit(TimeSpan.FromMinutes(2)))
                    error = "the game did not end";
            }
        }
        catch (ArgumentException)
        {
            // It has ended already.
        }
        error ??= Run(root, plan, TimeSpan.FromSeconds(20));
        try
        {
            File.WriteAllLines(Path.Combine(work, ResultName), [error is null ? "done" : "failed", plan.Version, error ?? ""]);
            // Undone it is not tried again at every start; the staged files stay for the next press.
            File.Delete(Path.Combine(work, PlanName));
        }
        catch (Exception exception) when (exception is IOException or UnauthorizedAccessException)
        {
        }
        if (error == "the game did not end")
            return 1;
        using var started = Process.Start(new ProcessStartInfo(At(root, plan.Start)) { WorkingDirectory = root, UseShellExecute = false });
        return error is null ? 0 : 1;
    }

    /// <summary>
    /// At the game's start: what the last update came to (null where there was none), and its old files cleared away.
    /// The updater may still be ending, so what cannot be deleted yet waits for the next start.
    /// </summary>
    public static (bool Done, string Version, string Error)? Finish(string root)
    {
        var work = Path.Combine(root, WorkFolder);
        var file = Path.Combine(work, ResultName);
        if (!File.Exists(file))
            return null;
        try
        {
            var lines = File.ReadAllLines(file);
            if (lines.Length < 3)
                return null;
            var done = lines[0] == "done";
            foreach (var folder in done ? new[] { OldFolder, NewFolder } : [OldFolder])
                if (Path.Combine(work, folder) is var path && Directory.Exists(path))
                    Directory.Delete(path, recursive: true);
            File.Delete(file);
            if (done)
            {
                try
                {
                    Directory.Delete(work, recursive: true);
                }
                catch (Exception exception) when (exception is IOException or UnauthorizedAccessException)
                {
                    // The updater itself, still ending.
                }
            }
            return (done, lines[1], lines[2]);
        }
        catch (Exception exception) when (exception is IOException or UnauthorizedAccessException)
        {
            return null;
        }
    }
}
