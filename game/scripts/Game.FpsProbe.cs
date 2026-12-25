using System.Globalization;
using Godot;

namespace Machines.Game;

// MACHINES_FPS_LOG=<file.csv>[,label] measures how fast the picture comes (play test 2026-12-12, G-03: "on Ultra it stutters
// badly on a PC that should manage the game easily, on High too"; first measure, then make the dear switches settable one
// by one): from 8 s into the match for 10 s it counts the frames, then appends one line to the file and quits. The line
// is the label, the frames, the mean frame time in ms, the mean frames a second, the frames a second of the slowest
// hundredth of the frames, and the window's size. tools/bench/story-fps.ps1 runs it at three places of act 1 with each
// part of the look switched off in turn and prints the table. Start Godot with --disable-vsync, or the screen's rate caps it.
public partial class Game
{
    private const double FpsProbeFrom = 8, FpsProbeFor = 10;
    private double _fpsProbeTime;
    private List<double>? _fpsProbeFrames;
    private bool _fpsProbeDone;

    private void ProbeFpsIfAsked(double delta)
    {
        if (_fpsProbeDone || System.Environment.GetEnvironmentVariable("MACHINES_FPS_LOG") is not { Length: > 0 } asked)
            return;
        _fpsProbeTime += delta;
        if (_fpsProbeTime < FpsProbeFrom)
            return;
        (_fpsProbeFrames ??= []).Add(delta);
        if (_fpsProbeTime < FpsProbeFrom + FpsProbeFor)
            return;
        _fpsProbeDone = true;
        var parts = asked.Split(',', 2);
        var frames = _fpsProbeFrames;
        var mean = frames.Average();
        var slowest = frames.OrderByDescending(f => f).Take(Math.Max(1, frames.Count / 100)).Average();
        string N(double value, string format) => value.ToString(format, CultureInfo.InvariantCulture);
        var size = GetViewport().GetVisibleRect().Size;
        var line = $"{(parts.Length > 1 ? parts[1] : "")};{frames.Count};{N(mean * 1000, "0.00")};{N(1 / mean, "0.0")};{N(1 / slowest, "0.0")};{size.X:0}x{size.Y:0}";
        System.IO.File.AppendAllText(parts[0], line + "\n");
        GD.Print("fps probe: " + line);
        GetTree().Quit();
    }
}
