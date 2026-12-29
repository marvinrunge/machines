using System.Diagnostics;
using System.Runtime.CompilerServices;
using Godot;

namespace Machines.Game;

/// <summary>
/// Chooses the graphics quality for this computer while the player has not (user 2026-12-25): before the main menu it
/// draws a fixed test picture for about a second and lets the processor do a fixed sum, and compares both with the
/// computer the qualities were measured on. The best quality expected to hold <see cref="Aim"/> is kept
/// (<see cref="GraphicsSettings.Measured"/>), Ultra too where the computer is as good as the one the user plays it on (user
/// 2026-12-29: "Meine aktuellen Grafikeinstellungen sollten der Default sein für gute Rechner"). It measures again when the graphics card
/// is another one. Automated runs (any MACHINES_* switch) are left alone; MACHINES_QUALITY_PROBE=1 measures and prints,
/// and keeps nothing.
/// </summary>
public partial class QualityProbe : CanvasLayer
{
    /// <summary>
    /// The mean frames a second aimed at in a big fight, from Fastest to Ultra: some way over the 60 most screens show, for the slower
    /// moments, but less for the qualities one takes for their looks.
    /// </summary>
    private static readonly double[] Aim = [90, 90, 90, 60, 50];

    // The computer the figures below come from (RTX 3060 Laptop, 2026-12-25): what the test took it.
    private const double ReferenceGpu = 7.28, ReferenceCpu = 11;

    /// <summary>
    /// What a frame of each quality took there, from Fastest to Ultra (whose card's time is High's times what it took more on an RTX
    /// 2070 Super in the arena, 2026-12-29: 19.3 ms to 13.8): the graphics card in the arena at 1920 x 1080, HD
    /// look, and the processor in a battle of ten against ten.
    /// </summary>
    private static readonly double[] GpuMs = [4.2, 6.6, 10.1, 14.1, 19.7], CpuMs = [6.2, 6.8, 7.5, 8.2, 8.6];

    /// <summary>The share of the graphics card's time that goes with the picture's size; the rest (shadow maps, the haze) does not.</summary>
    private const double PixelShare = 0.75;

    // The first part of the time the card only wakes up from its slow idle clock.
    private const double Settle = 0.5, Least = 1.1, Most = 4;
    private const int LeastFrames = 10;

    private static bool _asked;

    private readonly Action _done;
    private readonly SubViewport _picture = new() { Size = new Vector2I(1280, 720), RenderTargetUpdateMode = SubViewport.UpdateMode.Always, Disable3D = true };
    private readonly List<double> _times = [];
    private readonly DisplayServer.VSyncMode _sync = DisplayServer.WindowGetVsyncMode();
    private Task<double>? _sum;
    private double _time;

    private static bool Forced => System.Environment.GetEnvironmentVariable("MACHINES_QUALITY_PROBE") == "1";

    private QualityProbe(Action done) => _done = done;

    /// <summary>The measurement, if one is due, which calls <paramref name="done"/> at its end; null if not.</summary>
    public static QualityProbe? Create(Action done)
    {
        if (_asked)
            return null;
        _asked = true;
        if (DisplayServer.GetName() == "headless")
            return null;
        var automated = System.Environment.GetEnvironmentVariables().Keys.Cast<string>()
            .Any(k => k.StartsWith("MACHINES_", StringComparison.OrdinalIgnoreCase) && !k.Equals("MACHINES_HD_MODELS", StringComparison.OrdinalIgnoreCase));
        return Forced || !automated && GraphicsSettings.MeasureDue(RenderingServer.GetVideoAdapterName()) ? new QualityProbe(done) : null;
    }

    public override void _Ready()
    {
        Layer = 110;
        var black = new ColorRect { Color = Colors.Black };
        black.SetAnchorsAndOffsetsPreset(Control.LayoutPreset.FullRect);
        AddChild(black);
        var label = MenuTheme.Label("Choosing the graphics quality for this computer ...", 26, MenuTheme.Text, HorizontalAlignment.Center);
        label.VerticalAlignment = VerticalAlignment.Center;
        label.SetAnchorsAndOffsetsPreset(Control.LayoutPreset.FullRect);
        AddChild(label);

        var test = new ColorRect { Material = Test(), Size = _picture.Size };
        _picture.AddChild(test);
        AddChild(_picture);
        RenderingServer.ViewportSetMeasureRenderTime(_picture.GetViewportRid(), true);
        // Held to the screen the card would rest between the frames, at a slow clock.
        DisplayServer.WindowSetVsyncMode(DisplayServer.VSyncMode.Disabled);
        _sum = Task.Run(SumMs);
    }

    public override void _Process(double delta)
    {
        _time += delta;
        if (_time > Settle)
        {
            // A driver that cannot time the card leaves the whole frame's time, which this picture makes up nearly all of.
            var gpu = RenderingServer.ViewportGetMeasuredRenderTimeGpu(_picture.GetViewportRid());
            _times.Add(gpu > 0 ? gpu : delta * 1000);
        }
        if (_time < Least || _time < Most && (_times.Count < LeastFrames || !_sum!.IsCompleted))
            return;
        SetProcess(false);
        DisplayServer.WindowSetVsyncMode(_sync);
        _times.Sort();
        // The quicker frames: what else the computer does at the start only ever slows them.
        var picture = _times.Count > 0 ? _times[_times.Count / 4] : double.MaxValue;
        var sum = _sum!.IsCompletedSuccessfully ? _sum.Result : ReferenceCpu * 4;
        var size = DisplayServer.WindowGetSize();
        var quality = Choose(picture / ReferenceGpu, sum / ReferenceCpu, (double)size.X * size.Y);
        GD.Print($"quality probe: picture {picture:F2} ms ({picture / ReferenceGpu:F2}x), sum {sum:F2} ms ({sum / ReferenceCpu:F2}x), window {size.X}x{size.Y}, {_times.Count} frames, {_time:F1} s: {quality}");
        if (!Forced)
            GraphicsSettings.Measured(quality, RenderingServer.GetVideoAdapterName());
        _done();
        QueueFree();
    }

    /// <summary>
    /// The best quality whose frame stays within the aim on a computer whose graphics card and processor take
    /// <paramref name="gpu"/> and <paramref name="cpu"/> times as long as the reference, at <paramref name="pixels"/>.
    /// </summary>
    public static GraphicsQuality Choose(double gpu, double cpu, double pixels)
    {
        var size = 1 - PixelShare + PixelShare * pixels / (1920.0 * 1080);
        for (var q = GraphicsQuality.Ultra; q > GraphicsQuality.Fastest; q--)
            if (Math.Max(GpuMs[(int)q] * gpu * size, CpuMs[(int)q] * cpu) <= 1000 / Aim[(int)q])
                return q;
        return GraphicsQuality.Fastest;
    }

    /// <summary>Arithmetic and scattered reads of a picture larger than the card's cache, as the game's own pictures ask for both.</summary>
    private static ShaderMaterial Test()
    {
        const int side = 2048;
        var bytes = new byte[side * side * 4];
        new Random(1).NextBytes(bytes);
        using var noise = Image.CreateFromData(side, side, false, Image.Format.Rgba8, bytes);
        var material = new ShaderMaterial
        {
            Shader = new Shader
            {
                Code = """
                    shader_type canvas_item;
                    uniform sampler2D noise : filter_linear, repeat_enable;
                    void fragment() {
                        vec4 sum = vec4(UV, UV.yx);
                        for (int i = 0; i < 40; i++) {
                            vec2 at = UV * (1.0 + float(i) * 0.37) + sum.xy * 0.06;
                            sum = fract(sum * 1.7 + textureLod(noise, at, 0.0));
                            for (int k = 0; k < 6; k++)
                                sum = sin(sum * 2.1 + sum.wxyz * 0.7) * 0.5 + 0.5;
                        }
                        COLOR = vec4(sum.rgb, 1.0);
                    }
                    """,
            },
        };
        material.SetShaderParameter("noise", ImageTexture.CreateFromImage(noise));
        return material;
    }

    /// <summary>The processor's fixed sum, in milliseconds: arithmetic and jumps through 8 MiB, the quickest of its rounds.</summary>
    private static double SumMs()
    {
        // One ring through the whole array (Sattolo), so that every step waits for the last.
        var next = new int[2 << 20];
        for (var i = 0; i < next.Length; i++)
            next[i] = i;
        var random = new Random(1);
        for (var i = next.Length - 1; i > 0; i--)
        {
            var j = random.Next(i);
            (next[i], next[j]) = (next[j], next[i]);
        }
        var best = double.MaxValue;
        for (var round = 0; round < 12; round++)
        {
            var start = Stopwatch.GetTimestamp();
            if (double.IsNaN(Sum(next)))
                return best;
            best = Math.Min(best, Stopwatch.GetElapsedTime(start).TotalMilliseconds);
        }
        return best;
    }

    [MethodImpl(MethodImplOptions.AggressiveOptimization | MethodImplOptions.NoInlining)]
    private static double Sum(int[] next)
    {
        var (at, value) = (0, 1.0);
        for (var i = 0; i < 200_000; i++)
        {
            at = next[at];
            for (var k = 0; k < 8; k++)
                value = Math.Sqrt(value * 1.01 + (at & 7));
        }
        return value;
    }
}
