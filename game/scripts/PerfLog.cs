using Godot;

namespace Machines.Game;

/// <summary>
/// For measuring (MACHINES_PERF=<seconds>): after a few seconds to settle, logs once a second what a frame costs (its
/// time on the CPU and on the GPU, the frame rate, and the main thread's process time of the second's slowest frame, the
/// sim's ticks of that frame among it) and what is drawn (objects, draw calls, triangles), then sums it up with the parts' mean and the memory
/// the game holds and ends the game. Run it with --disable-vsync, or the frame rate stops at the screen's.
/// Each second it also says what the second's slowest frame spent its time on (the world's tick, the garbage collector's
/// pause, the path searches made in the tick and ahead of it, and whatever <see cref="Timed"/> measures), how much was
/// allocated and how often the first generation was gathered; MACHINES_PERF_SIM=1 adds the parts of the tick.
/// </summary>
public partial class PerfLog : Node
{
    /// <summary>Whether a run measures (MACHINES_PERF): the parts of a frame (<see cref="Timed"/>, <see cref="Add"/>) are timed only then.</summary>
    public static readonly bool On = System.Environment.GetEnvironmentVariable("MACHINES_PERF") is { Length: > 0 };

    // Milliseconds spent in each part of the frame going on, and the parts of the second's slowest frame.
    private static readonly Dictionary<string, double> FrameParts = [];
    private Dictionary<string, double> _slowestParts = [];
    private double _slowestFrame;
    private ulong _frameStart;
    private long _searches, _taken, _started, _expanded, _ahead;

    // The bytes each part gave out this second.
    private static readonly Dictionary<string, long> Allocated = [];

    /// <summary>
    /// Times the scope it is used in as part <paramref name="name"/> of this frame while measuring, and counts what it
    /// allocates: <c>using var _ = PerfLog.Timed("Radar");</c> at the top of a node's <c>_Process</c> or <c>_Draw</c>.
    /// </summary>
    public static Timing Timed(string name) => new(name, On ? System.Diagnostics.Stopwatch.GetTimestamp() : 0, On ? GC.GetAllocatedBytesForCurrentThread() : 0);

    public readonly struct Timing(string name, long start, long allocated) : IDisposable
    {
        public void Dispose()
        {
            if (start == 0)
                return;
            Add(name, System.Diagnostics.Stopwatch.GetElapsedTime(start).TotalMilliseconds);
            Allocated[name] = Allocated.GetValueOrDefault(name) + GC.GetAllocatedBytesForCurrentThread() - allocated;
        }
    }

    /// <summary>Adds <paramref name="milliseconds"/> to part <paramref name="name"/> of this frame while measuring.</summary>
    public static void Add(string name, double milliseconds)
    {
        if (On)
            FrameParts[name] = FrameParts.GetValueOrDefault(name) + milliseconds;
    }

    // The frame before ends as this one's processing starts (the log processes first): its parts are kept when it was
    // the second's slowest.
    private void EndFrame()
    {
        var now = Time.GetTicksUsec();
        var milliseconds = _frameStart == 0 ? 0 : (now - _frameStart) / 1000.0;
        _frameStart = now;
        if (World() is { } nav)
        {
            // The path searches of the frame: made in it, and taken from those made ahead.
            var (searches, taken, started) = (nav.Nav.Searches, nav.Nav.TakenAhead, nav.Nav.StartedAhead);
            if (searches > _searches)
                FrameParts["searches in tick"] = searches - _searches - (taken - _taken);
            if (taken > _taken)
                FrameParts["searches ahead taken"] = taken - _taken;
            if (started > _started)
                FrameParts["searches ahead started"] = started - _started;
            var (expanded, ahead) = (nav.Nav.Expanded, nav.Nav.ExpandedAhead);
            if (expanded - ahead > _expanded - _ahead)
                FrameParts["expanded in tick k"] = (expanded - ahead - (_expanded - _ahead)) / 1000.0;
            if (ahead > _ahead)
                FrameParts["expanded ahead k"] = (ahead - _ahead) / 1000.0;
            (_searches, _taken, _started, _expanded, _ahead) = (searches, taken, started, expanded, ahead);
        }
        if (World() is { Profile: { } profile })
        {
            foreach (var (part, ms) in profile)
                FrameParts["sim " + part.Trim()] = FrameParts.GetValueOrDefault("sim " + part.Trim()) + ms;
            profile.Clear();
        }
        // The garbage collector's pauses in the frame, and how much it gave out over the second.
        var paused = GC.GetTotalPauseDuration().TotalMilliseconds;
        if (paused > _paused)
            FrameParts["gc pause"] = paused - _paused;
        _paused = paused;
        if (_time >= Settle)
        {
            _frames++;
            _total["frame"] = _total.GetValueOrDefault("frame") + milliseconds;
            foreach (var (part, ms) in FrameParts)
                _total[part] = _total.GetValueOrDefault(part) + ms;
        }
        if (milliseconds > _slowestFrame)
            (_slowestFrame, _slowestParts) = (milliseconds, new Dictionary<string, double>(FrameParts));
        FrameParts.Clear();
    }

    private double _paused;
    private long _allocated;
    private long _mainAllocated;
    private int _gen0;

    private Machines.Sim.World.GameWorld? World() => GetParent() is Game { World: { } world } ? world : null;
    private const double Settle = 5;

    private double _seconds, _time, _next = Settle;
    private readonly List<(double Fps, double Cpu, double Gpu, long Objects, long Calls, long Triangles, double Process)> _samples = [];

    public static PerfLog? Create() =>
        double.TryParse(System.Environment.GetEnvironmentVariable("MACHINES_PERF"), System.Globalization.CultureInfo.InvariantCulture, out var s)
            ? new PerfLog { Name = "PerfLog", _seconds = s, ProcessMode = ProcessModeEnum.Always, ProcessPriority = int.MinValue }
            : null;

    // Every part's milliseconds over the whole run, for its mean per frame in the summary.
    private readonly Dictionary<string, double> _total = [];
    private int _frames;
    private ulong _drawStart;

    public override void _Ready()
    {
        RenderingServer.ViewportSetMeasureRenderTime(GetViewport().GetViewportRid(), true);
        // The nodes' processing as a whole ends with a node that processes last; the drawing is what the engine does after it.
        AddChild(new Last { Name = "Last", ProcessPriority = int.MaxValue, Done = () => Add("all nodes", (Time.GetTicksUsec() - _frameStart) / 1000.0) });
        RenderingServer.FramePreDraw += BeforeDraw;
        RenderingServer.FramePostDraw += AfterDraw;
    }

    public override void _ExitTree()
    {
        RenderingServer.FramePreDraw -= BeforeDraw;
        RenderingServer.FramePostDraw -= AfterDraw;
    }

    private void BeforeDraw() => _drawStart = Time.GetTicksUsec();

    private void AfterDraw() => Add("draw", (Time.GetTicksUsec() - _drawStart) / 1000.0);

    /// <summary>Processes after every other node of the frame.</summary>
    private partial class Last : Node
    {
        public Action Done { get; init; } = () => { };

        public override void _Process(double delta) => Done();
    }

    public override void _Process(double delta)
    {
        // The sim's parts are timed with MACHINES_PERF_SIM=1: timing them allocates, and so costs collections of its own.
        if (World() is { Profile: null } world && System.Environment.GetEnvironmentVariable("MACHINES_PERF_SIM") == "1")
            world.Profile = [];
        EndFrame();
        if (_time == 0)
            SwitchOff(System.Environment.GetEnvironmentVariable("MACHINES_PERF_OFF")?.Split(',') ?? []);
        _time += delta;
        if (_time < _next)
            return;
        _next += 1;
        var viewport = GetViewport().GetViewportRid();
        var sample = (
            Engine.GetFramesPerSecond(),
            RenderingServer.ViewportGetMeasuredRenderTimeCpu(viewport) + RenderingServer.GetFrameSetupTimeCpu(),
            RenderingServer.ViewportGetMeasuredRenderTimeGpu(viewport),
            (long)RenderingServer.GetRenderingInfo(RenderingServer.RenderingInfo.TotalObjectsInFrame),
            (long)RenderingServer.GetRenderingInfo(RenderingServer.RenderingInfo.TotalDrawCallsInFrame),
            (long)RenderingServer.GetRenderingInfo(RenderingServer.RenderingInfo.TotalPrimitivesInFrame),
            Performance.GetMonitor(Performance.Monitor.TimeProcess) * 1000);
        _samples.Add(sample);
        GD.Print($"perf: {sample.Item1:F0} fps, render cpu {sample.Item2:F2} ms, gpu {sample.Item3:F2} ms, slowest process {sample.Item7:F2} ms, {sample.Item4} objects, {sample.Item5} draw calls, {sample.Item6 / 1000} k triangles");
        // What the second's slowest frame spent its time on, the parts timed (Timed, Add) and the sim's ticks among them.
        GD.Print($"perf: slowest frame {_slowestFrame:F1} ms: " + string.Join(", ", _slowestParts.Where(p => p.Value >= 0.3)
            .OrderByDescending(p => p.Value).Take(12).Select(p => $"{p.Key} {p.Value:F1}"))
            + $" (allocated {(GC.GetTotalAllocatedBytes() - _allocated) / (1024.0 * 1024):F0} MiB this second, {GC.CollectionCount(0) - _gen0} gen0 collections)");
        GD.Print($"perf: main thread allocated {(GC.GetAllocatedBytesForCurrentThread() - _mainAllocated) / 1024} KiB");
        _mainAllocated = GC.GetAllocatedBytesForCurrentThread();
        if (Allocated.Count > 0)
            GD.Print("perf: allocated by " + string.Join(", ", Allocated.OrderByDescending(a => a.Value).Take(10).Select(a => $"{a.Key} {a.Value / 1024} KiB")));
        Allocated.Clear();
        (_allocated, _gen0) = (GC.GetTotalAllocatedBytes(), GC.CollectionCount(0));
        (_slowestFrame, _slowestParts) = (0, []);
        if (_time < Settle + _seconds)
            return;
        var n = _samples.Count;
        GD.Print($"perf summary: {_samples.Average(s => s.Fps):F0} fps (lowest {_samples.Min(s => s.Fps):F0}), "
            + $"render cpu {_samples.Average(s => s.Cpu):F2} ms, gpu {_samples.Average(s => s.Gpu):F2} ms (worst {_samples.Max(s => s.Gpu):F2}), "
            + $"slowest process {_samples.Average(s => s.Process):F2} ms (worst {_samples.Max(s => s.Process):F2}), "
            + $"{_samples.Average(s => s.Objects):F0} objects, {_samples.Average(s => s.Calls):F0} draw calls (most {_samples.Max(s => s.Calls)}), {_samples.Average(s => s.Triangles) / 1000:F0} k triangles over {n} s");
        GD.Print($"perf parts, mean per frame over {_frames} frames: " + string.Join(", ", _total.Select(p => (p.Key, Mean: p.Value / Math.Max(1, _frames)))
            .Where(p => p.Mean >= 0.02).OrderByDescending(p => p.Mean).Select(p => $"{p.Key} {p.Mean:F2}")));
        const double MiB = 1024 * 1024;
        GD.Print($"perf memory: process {System.Diagnostics.Process.GetCurrentProcess().WorkingSet64 / MiB:F0} MiB working set "
            + $"({System.Diagnostics.Process.GetCurrentProcess().PrivateMemorySize64 / MiB:F0} MiB private), engine {OS.GetStaticMemoryUsage() / MiB:F0} MiB "
            + $"(peak {OS.GetStaticMemoryPeakUsage() / MiB:F0}), managed heap {System.GC.GetTotalMemory(false) / MiB:F0} MiB, "
            + $"video {Performance.GetMonitor(Performance.Monitor.RenderVideoMemUsed) / MiB:F0} MiB "
            + $"(textures {Performance.GetMonitor(Performance.Monitor.RenderTextureMemUsed) / MiB:F0}, buffers {Performance.GetMonitor(Performance.Monitor.RenderBufferMemUsed) / MiB:F0})");
        GetTree().Quit();
    }

    /// <summary>
    /// To find what costs (MACHINES_PERF_OFF=ssao,shadows,...): switches off screen effects (ssao, ssil, ssr, glow,
    /// volfog, fog), the sun's shadows, the multisampling (msaa), or hides a part of the scene by its node's name
    /// (GroundScatter, Scenery, Weather, Artefacts ...); fsr1, bilinear, aa and scale50 change how the picture is made.
    /// </summary>
    private void SwitchOff(string[] parts)
    {
        var all = GetTree().Root.FindChildren("*", "", true, false);
        var environment = all.OfType<WorldEnvironment>().FirstOrDefault()?.Environment;
        foreach (var part in parts)
        {
            switch (part)
            {
                case "ssao" when environment is not null: environment.SsaoEnabled = false; break;
                case "ssil" when environment is not null: environment.SsilEnabled = false; break;
                case "ssr" when environment is not null: environment.SsrEnabled = false; break;
                case "glow" when environment is not null: environment.GlowEnabled = false; break;
                case "volfog" when environment is not null: environment.VolumetricFogEnabled = false; break;
                case "fog" when environment is not null: environment.FogEnabled = false; break;
                case "shadows":
                    foreach (var light in all.OfType<DirectionalLight3D>())
                        light.ShadowEnabled = false;
                    break;
                case "bilinear": GetViewport().Scaling3DMode = Viewport.Scaling3DModeEnum.Bilinear; break;
                case "fsr1": GetViewport().Scaling3DMode = Viewport.Scaling3DModeEnum.Fsr; break;
                case "aa": (GetViewport().UseTaa, GetViewport().ScreenSpaceAA, GetViewport().Msaa3D) = (false, Viewport.ScreenSpaceAAEnum.Disabled, Viewport.Msaa.Disabled); break;
                case var scale when scale.StartsWith("scale", StringComparison.Ordinal): GetViewport().Scaling3DScale = int.Parse(scale[5..]) / 100f; break;
                case "msaa": GetViewport().Msaa3D = Viewport.Msaa.Disabled; break;
                case "smaa":
                    GetViewport().Msaa3D = Viewport.Msaa.Disabled;
                    GetViewport().ScreenSpaceAA = Viewport.ScreenSpaceAAEnum.Smaa;
                    break;
                case "pcss":
                    foreach (var light in all.OfType<DirectionalLight3D>())
                        light.LightAngularDistance = 0;
                    break;
                default:
                    foreach (var node in all.OfType<Node3D>().Where(n => n.Name == part))
                        node.Visible = false;
                    break;
            }
            GD.Print($"perf: switched off {part}");
        }
    }
}
