using System.Text;

namespace Machines.Game;

/// <summary>
/// The original's spoken words in German: the machines' and the base's reports (<c>sounds\vemail</c>) and the missions'
/// briefings (<c>sounds\menus</c>), from a German CD 1 or a copy installed from one. The effects are the same on both
/// CDs, and the recordings bear the same names, so the German ones lie in a folder of their own beside the game and
/// are played in place of the game copy's (<see cref="Of"/>, <c>GameAudio</c>). Nothing here needs Godot, so the tests run it.
/// </summary>
public static class GameVoices
{
    private static readonly string[] Spoken = [@"sounds\vemail\", @"sounds\menus\"];

    /// <summary>A word of the original's German string table (<c>machstrg.dll</c>), which no other language has.</summary>
    private const string GermanWord = "Schmelzwerk";

    /// <summary>Where the German recordings lie, for the game in <paramref name="root"/>.</summary>
    public static string Folder(string root) => Path.Combine(root, "voices", "de");

    public static bool Has(string root) => Directory.Exists(Path.Combine(Folder(root), "sounds", "vemail"));

    /// <summary>The place of a recording such as <c>Sounds\vemail\Grunt\Gt_ATT_1.wav</c> among the German ones, or null when it speaks no words or is not there.</summary>
    public static string? Of(string root, string file)
    {
        var name = file.Replace('/', '\\').ToLowerInvariant();
        return Spoken.Any(folder => name.StartsWith(folder, StringComparison.Ordinal))
            && Path.Combine(Folder(root), name.Replace('\\', Path.DirectorySeparatorChar)) is var path && File.Exists(path) ? path : null;
    }

    /// <summary>Whether a CD, a disc image, a folder of what is on the CD or an installed copy speaks German.</summary>
    public static bool IsGerman(string source)
    {
        try
        {
            using var place = Place.Open(source);
            if (place?.Files.FirstOrDefault(f => f.Equals("machstrg.dll", StringComparison.OrdinalIgnoreCase)) is not { } table)
                return false;
            using var bytes = new MemoryStream();
            place.Copy(table, bytes);
            return bytes.ToArray().AsSpan().IndexOf(Encoding.Unicode.GetBytes(GermanWord)) >= 0;
        }
        catch (Exception exception) when (exception is IOException or UnauthorizedAccessException or InvalidDataException)
        {
            return false;
        }
    }

    /// <summary>A German CD 1 or copy on this computer: in a drive, as a disc image, as a folder of what is on it, or installed.</summary>
    public static string? Find()
    {
        var desks = new[] { "Downloads", "Desktop", "Documents" }.Select(name => Path.Combine(GameLocator.Home, name))
            .Append(Environment.GetFolderPath(Environment.SpecialFolder.DesktopDirectory))
            .Where(Directory.Exists).Distinct(StringComparer.OrdinalIgnoreCase).ToList();
        return GameDisc.Find().Concat(desks.SelectMany(GameDisc.Images)).Concat(desks.SelectMany(Discs)).Concat(GameLocator.Find())
            .Distinct(StringComparer.OrdinalIgnoreCase).FirstOrDefault(IsGerman);
    }

    /// <summary>The folders in <paramref name="folder"/> named after the game, which may hold what is on a CD.</summary>
    private static IEnumerable<string> Discs(string folder)
    {
        try
        {
            return Directory.GetDirectories(folder).Where(child => Path.GetFileName(child).Contains("machines", StringComparison.OrdinalIgnoreCase)).ToList();
        }
        catch (Exception exception) when (exception is IOException or UnauthorizedAccessException)
        {
            return [];
        }
    }

    /// <summary>
    /// Takes the German recordings from <paramref name="source"/> for the game in <paramref name="root"/> and gives how
    /// many there were; none (0) when it does not speak German. They are written beside their place and moved there once
    /// all are read, so that a CD taken out halfway leaves none.
    /// </summary>
    public static int Take(string source, string root)
    {
        if (!IsGerman(source))
            return 0;
        using var place = Place.Open(source)!;
        var target = Folder(root);
        var part = target + ".part";
        if (Directory.Exists(part))
            Directory.Delete(part, recursive: true);
        var files = place.Files.Where(f => f.EndsWith(".wav", StringComparison.OrdinalIgnoreCase)
            && Spoken.Any(folder => f.StartsWith(folder, StringComparison.OrdinalIgnoreCase))).ToList();
        foreach (var file in files)
        {
            // In small letters, so that they are found on every system (Of).
            var path = Path.GetFullPath(Path.Combine(part, file.ToLowerInvariant().Replace('\\', Path.DirectorySeparatorChar)));
            if (!path.StartsWith(Path.GetFullPath(part) + Path.DirectorySeparatorChar, StringComparison.Ordinal))
                throw new InvalidDataException($"{file} lies outside the game's folder.");
            Directory.CreateDirectory(Path.GetDirectoryName(path)!);
            using var output = File.Create(path);
            place.Copy(file, output);
        }
        if (files.Count == 0)
            return 0;
        if (Directory.Exists(target))
            Directory.Delete(target, recursive: true);
        Directory.Move(part, target);
        return files.Count;
    }

    /// <summary>The original's files by their path from its folder, packed on CD 1 or lying in an installed copy.</summary>
    private sealed class Place(IDiscFiles disc, InstallShieldCabinet? cabinet, Stream? data) : IDisposable
    {
        public static Place? Open(string source)
        {
            if (GameLocator.Holds(source))
                return new Place(new FolderDisc(source), null, null);
            if (GameDisc.Open(source) is not { } disc)
                return null;
            if (GameDisc.Which(disc) == GameDisc.Kind.One)
            {
                using var header = disc.Open("data1.hdr");
                return new Place(disc, InstallShieldCabinet.Read(header), disc.Open("data1.cab"));
            }
            disc.Dispose();
            return null;
        }

        public IEnumerable<string> Files => cabinet is not null ? cabinet.Files.Select(f => f.Path)
            : disc.Files("sounds").Concat(disc.Has("machstrg.dll") ? ["machstrg.dll"] : []);

        public void Copy(string file, Stream output)
        {
            if (cabinet?.Files.First(f => f.Path == file) is { Packed: true } packed)
                cabinet.Extract(packed, data!, output);
            else
            {
                using var loose = disc.Open(file);
                loose.CopyTo(output);
            }
        }

        public void Dispose()
        {
            data?.Dispose();
            disc.Dispose();
        }
    }
}
