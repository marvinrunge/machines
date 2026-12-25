using Godot;

namespace Machines.Game;

/// <summary>
/// The original interface's icons, read from the player's game copy (its <c>gui</c> folder). As the
/// original renderer did, magenta is see-through. File names are matched regardless of case: the game ships
/// <c>move.BMP</c> beside <c>attack.bmp</c>.
/// </summary>
public static class ClassicGui
{
    private static string? _root;
    private static readonly Dictionary<string, Texture2D?> Bitmaps = [];
    private static readonly Dictionary<string, Dictionary<string, string>> Folders = [];

    /// <summary>Points the loader at a game copy; null leaves the interface without original bitmaps.</summary>
    public static void Use(string? gameFolder)
    {
        var root = gameFolder is null ? null : CaseFiles.Resolve(Path.Combine(gameFolder, "gui"));
        if (root == _root)
            return;
        _root = root is not null && Directory.Exists(root) ? root : null;
        Bitmaps.Clear();
        Folders.Clear();
        HudArt.Clear();
    }

    public static bool Available => _root is not null;

    /// <summary>A bitmap by its path under <c>gui/</c>, e.g. <c>commands/move.bmp</c>; null when missing.</summary>
    public static Texture2D? Bitmap(string path, bool blackIsClear = false)
    {
        if (_root is null)
            return null;
        var key = path.ToLowerInvariant() + (blackIsClear ? "|black" : "");
        if (Bitmaps.TryGetValue(key, out var cached))
            return cached;
        Texture2D? texture = null;
        if (Find(path.ToLowerInvariant()) is { } file && ClassicAssets.DecodeBmp(File.ReadAllBytes(file)) is { } image)
        {
            KeyOut(image, blackIsClear);
            texture = ImageTexture.CreateFromImage(image);
        }
        Bitmaps[key] = texture;
        return texture;
    }

    /// <summary>A picture of the remake's own under a path the game copy has no bitmap at (<see cref="OwnPictures"/>); does nothing without a game copy or where it has one.</summary>
    public static void Supply(string path, Texture2D picture)
    {
        if (_root is not null && Bitmap(path) is null)
            Bitmaps[path.ToLowerInvariant()] = picture;
    }

    /// <summary>The names of the files in a folder under <c>gui/</c>, in lower case, e.g. <c>fstpersn/machines</c>; none when it is missing.</summary>
    public static IEnumerable<string> Names(string folder) => _root is null ? [] : Files(folder.ToLowerInvariant().Trim('/')).Keys;

    private static string? Find(string relative) =>
        Files(Path.GetDirectoryName(relative)?.Replace('\\', '/') ?? "").GetValueOrDefault(Path.GetFileName(relative));

    // The files of a folder by their lower-case names, looked up once.
    private static Dictionary<string, string> Files(string folder)
    {
        if (!Folders.TryGetValue(folder, out var files))
        {
            files = [];
            var directory = _root!;
            foreach (var part in folder.Split('/', StringSplitOptions.RemoveEmptyEntries))
            {
                var match = Directory.Exists(directory)
                    ? Directory.EnumerateDirectories(directory).FirstOrDefault(d => Path.GetFileName(d).Equals(part, StringComparison.OrdinalIgnoreCase))
                    : null;
                if (match is null)
                {
                    directory = "";
                    break;
                }
                directory = match;
            }
            if (directory.Length > 0)
                foreach (var file in Directory.EnumerateFiles(directory))
                    files[Path.GetFileName(file).ToLowerInvariant()] = file;
            Folders[folder] = files;
        }
        return files;
    }

    public static void KeyOut(Image image, bool black)
    {
        for (var y = 0; y < image.GetHeight(); y++)
            for (var x = 0; x < image.GetWidth(); x++)
            {
                var c = image.GetPixel(x, y);
                if (c.R8 == 255 && c.G8 == 0 && c.B8 == 255 || black && c.R8 == 0 && c.G8 == 0 && c.B8 == 0)
                    image.SetPixel(x, y, Colors.Transparent);
            }
    }
}
