using System.Globalization;
using System.IO.Compression;
using Godot;

namespace Machines.Game;

/// <summary>
/// What the Android test build needs before the menus (user 2026-12-26: "Ja mach mal"): it is a test of whether the game
/// runs on a phone and how fast, not a release. An APK's own files are no files on the disk, so the remake's data
/// (<c>data/</c>, packed by tools/release/build-android.sh into <c>res://android/data.zip</c>) is unpacked at the first start
/// into the app's folder on the shared storage (<see cref="Root"/>, which a PC sees over USB), where <see cref="Paths.Root"/>
/// then finds everything. The original's assets are not in the APK: <c>classic/</c> and <c>game-copy/</c> of an unpacked game
/// are copied there by hand, and until they are there <see cref="Missing"/> says so. <c>test.txt</c> beside them holds
/// MACHINES_* switches, one <c>NAME=value</c> a line, as an app has no environment to set them in; the first start writes
/// one that goes straight into a Wired run. <c>log.txt</c> is the run's log and <c>fps.csv</c> its frames each second.
/// On every other system none of this does anything.
/// </summary>
public static partial class AndroidStart
{
    private const string Pack = "res://android/data.zip";
    private const string FirstSwitches = """
        # Switches of the test build, one NAME=value a line; # leaves a line out.
        # Straight into a Wired run on this arena; put a # before both for the menus.
        MACHINES_MAP=m_desert,m_desert
        MACHINES_WIRED=1
        # classic or overhauled
        MACHINES_LOOK=classic
        # low, medium, high or ultra
        MACHINES_QUALITY=low

        """;

    private static string? _root;
    private static bool _begun;

    public static bool Here { get; } = OS.HasFeature("android");

    /// <summary>The app's folder on the shared storage: <c>Android/data/&lt;package&gt;/files</c>. Asking for a folder in it makes it.</summary>
    public static string Root => _root ??= Path.GetDirectoryName(OS.GetSystemDir(OS.SystemDir.Documents, sharedStorage: false).TrimEnd('/')) is { Length: > 1 } files
        ? files
        : ProjectSettings.GlobalizePath("user://").TrimEnd('/');

    /// <summary>Unpacks the data, sets the switches and shows the frame rate, once per start and before anything reads them.</summary>
    /// <returns>Null when the game can go on, otherwise what to show instead (<see cref="Missing"/>).</returns>
    public static string? Begin(SceneTree tree)
    {
        if (!Here)
            return null;
        if (!_begun)
        {
            _begun = true;
            try
            {
                Directory.CreateDirectory(Root);
                OS.AddLogger(new FileLog(Path.Combine(Root, "log.txt")));
                GD.Print($"android: {OS.GetModelName()}, Android {OS.GetVersion()}, {RenderingServer.GetVideoAdapterName()}, {RenderingServer.GetCurrentRenderingMethod()}, "
                    + $"s3tc {RenderingServer.HasOsFeature("s3tc")}, files in {Root}");
                Unpack();
                Switches();
            }
            catch (Exception exception) when (exception is IOException or UnauthorizedAccessException or InvalidDataException)
            {
                GD.PushError($"android: {exception}");
                return $"The game's folder could not be set up:\n{Root}\n\n{exception.Message}";
            }
            tree.Root.CallDeferred(Node.MethodName.AddChild, new FrameRate(Path.Combine(Root, "fps.csv")));
        }
        return Missing();
    }

    /// <summary>What of the assets is not there yet, in words for the screen; null when all is.</summary>
    private static string? Missing()
    {
        var copy = Path.Combine(Root, DiscGate.CopyFolder);
        var gone = new List<string>();
        if (!ClassicImport.Imported)
            gone.Add("classic");
        if (!Directory.Exists(copy))
            gone.Add(DiscGate.CopyFolder);
        if (gone.Count > 0)
            return $"The game's assets are missing: {string.Join(", ", gone)}\n\nCopy the folders \"classic\" and \"{DiscGate.CopyFolder}\" of the game on your PC into\n{Root}\nand start the app again.";
        // Without variant.txt the game takes its original files from where this says; a folder from a PC names a place there.
        var path = Path.Combine(Paths.Classic, "game_path.txt");
        if (!File.Exists(path) || File.ReadAllText(path) != DiscGate.CopyFolder)
            File.WriteAllText(path, DiscGate.CopyFolder);
        return null;
    }

    private static void Unpack()
    {
        var bytes = Godot.FileAccess.GetFileAsBytes(Pack);
        if (bytes.Length == 0)
            throw new InvalidDataException($"{Pack} is not in this build.");
        using var archive = new ZipArchive(new MemoryStream(bytes));
        // The files' names, sizes and checksums say whether these are the ones unpacked before.
        var print = string.Join("\n", archive.Entries.Select(e => $"{e.FullName} {e.Length} {e.Crc32:x8}"));
        var kept = Path.Combine(Root, "data.txt");
        if (File.Exists(kept) && File.ReadAllText(kept) == print)
            return;
        archive.ExtractToDirectory(Root, overwriteFiles: true);
        File.WriteAllText(kept, print);
        GD.Print($"android: {archive.Entries.Count} data files unpacked");
    }

    private static void Switches()
    {
        var file = Path.Combine(Root, "test.txt");
        if (!File.Exists(file))
            File.WriteAllText(file, FirstSwitches);
        foreach (var line in File.ReadAllLines(file).Select(l => l.Trim()))
        {
            if (!line.StartsWith("MACHINES_", StringComparison.Ordinal) || line.IndexOf('=') is not (> 0 and var at))
                continue;
            System.Environment.SetEnvironmentVariable(line[..at].Trim(), line[(at + 1)..].Trim());
            GD.Print($"android: {line}");
        }
    }

    /// <summary>The page shown instead of the game.</summary>
    public static Control Page(string text)
    {
        var label = new Label
        {
            Text = text,
            HorizontalAlignment = HorizontalAlignment.Center,
            VerticalAlignment = VerticalAlignment.Center,
            AutowrapMode = TextServer.AutowrapMode.WordSmart,
        };
        label.AddThemeFontSizeOverride("font_size", 34);
        label.SetAnchorsAndOffsetsPreset(Control.LayoutPreset.FullRect, Control.LayoutPresetMode.Minsize, 60);
        return label;
    }

    /// <summary>What Godot prints, warns of and runs into, in a file a PC can read: the app's own log is only in logcat.</summary>
    private sealed partial class FileLog(string path) : Logger
    {
        private readonly object _lock = new();
        private readonly StreamWriter _file = new(path, append: false) { AutoFlush = true };

        public override void _LogMessage(string message, bool error) => Write(message.TrimEnd('\n'));

        public override void _LogError(string function, string file, int line, string code, string rationale, bool editorNotify, int errorType, Godot.Collections.Array<ScriptBacktrace> scriptBacktraces) =>
            Write($"ERROR {code} {rationale} ({function}, {file}:{line})");

        private void Write(string text)
        {
            lock (_lock)
                _file.WriteLine($"{Time.GetTicksMsec() / 1000.0:0.000} {text}");
        }
    }

    /// <summary>The frames a second and the second's slowest frame in the corner, over every scene, and in fps.csv.</summary>
    private sealed partial class FrameRate(string path) : CanvasLayer
    {
        private readonly Label _label = new() { Position = new Vector2(24, 12) };
        private double _time, _slowest;
        private int _frames;

        public override void _Ready()
        {
            Layer = 128;
            ProcessMode = ProcessModeEnum.Always;
            _label.AddThemeFontSizeOverride("font_size", 26);
            _label.AddThemeColorOverride("font_outline_color", Colors.Black);
            _label.AddThemeConstantOverride("outline_size", 8);
            AddChild(_label);
            File.WriteAllText(path, "seconds;scene;fps;slowest_ms;video_memory_mb\n");
        }

        public override void _Process(double delta)
        {
            _time += delta;
            _slowest = Math.Max(_slowest, delta);
            _frames++;
            if (_time < 1)
                return;
            var memory = Performance.GetMonitor(Performance.Monitor.RenderVideoMemUsed) / (1 << 20);
            var line = string.Create(CultureInfo.InvariantCulture, $"{Time.GetTicksMsec() / 1000};{GetTree().CurrentScene?.Name};{_frames / _time:0.0};{_slowest * 1000:0.0};{memory:0}\n");
            _label.Text = string.Create(CultureInfo.InvariantCulture, $"{_frames / _time:0} fps   slowest {_slowest * 1000:0} ms   {memory:0} MB");
            File.AppendAllText(path, line);
            (_time, _slowest, _frames) = (0, 0, 0);
        }
    }
}
