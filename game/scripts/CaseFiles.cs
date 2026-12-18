using System.Collections.Concurrent;

namespace Machines.Game;

/// <summary>
/// A file of the original game whatever the case of its name. The game's own files are spelt as Windows let them be
/// (<c>flics/Dogbar.smk</c>, <c>models/texture4/FPAD_B.BMP</c>) and the remake asks for them as the original's data
/// names them (<c>flics/dogbar.smk</c>, <c>models/texture4/fpad_b.bmp</c>); on Windows that is the same file, on Linux it
/// is not. <see cref="Resolve"/> finds the file as it lies on the disk, a folder at a time, each folder read once.
/// Nothing here needs Godot, so the tests run it.
/// </summary>
public static class CaseFiles
{
    private static readonly ConcurrentDictionary<string, Dictionary<string, string>> Folders = new();

    /// <summary>
    /// <paramref name="path"/> as it lies on the disk: unchanged where it is there as written (always on Windows, whose
    /// file names ignore case), otherwise each part of it matched regardless of case; unchanged too where nothing
    /// matches, so that the caller's own check tells it is missing.
    /// </summary>
    public static string Resolve(string path) => Resolve(path, !OperatingSystem.IsWindows());

    /// <summary><see cref="Resolve(string)"/>, matching regardless of case only where <paramref name="caseSensitive"/> (for the tests).</summary>
    public static string Resolve(string path, bool caseSensitive)
    {
        if (!caseSensitive || path.Length == 0 || File.Exists(path) || Directory.Exists(path))
            return path;
        var full = Path.GetFullPath(path);
        var root = Path.GetPathRoot(full) ?? "";
        var parts = full[root.Length..].Split(['/', '\\'], StringSplitOptions.RemoveEmptyEntries);
        var here = root;
        var i = 0;
        // The longest start of the path that is there as written, then the rest a part at a time.
        for (; i < parts.Length; i++)
        {
            var next = Path.Combine(here, parts[i]);
            if (!Directory.Exists(next))
                break;
            here = next;
        }
        for (; i < parts.Length; i++)
        {
            if (!Entries(here).TryGetValue(parts[i].ToLowerInvariant(), out var match))
                return path;
            here = match;
        }
        return here;
    }

    /// <summary>Forgets the folders read (after an unpacking changed them).</summary>
    public static void Forget() => Folders.Clear();

    private static Dictionary<string, string> Entries(string folder) => Folders.GetOrAdd(folder, at =>
    {
        var entries = new Dictionary<string, string>(StringComparer.Ordinal);
        try
        {
            if (Directory.Exists(at))
                foreach (var entry in Directory.EnumerateFileSystemEntries(at).Order(StringComparer.Ordinal))
                    entries.TryAdd(Path.GetFileName(entry).ToLowerInvariant(), entry);
        }
        catch (Exception exception) when (exception is IOException or UnauthorizedAccessException)
        {
        }
        return entries;
    });
}
