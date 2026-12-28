using System.Diagnostics;
using System.Globalization;
using Godot;

namespace Machines.Game;

/// <summary>
/// For looking a map over: MACHINES_MAP_TOUR=&lt;folder&gt;;&lt;name&gt;=x,y,up,towardsX,towardsY,towardsUp;... takes one picture
/// after the other of the match begun with MACHINES_MAP, without the HUD, and quits. The eye and what it looks at stand
/// that many metres over the ground at the planet's points: 3 is a small hero's eye, 12 behind and above a hero the
/// chase camera's. Each picture's mean frame time over its last <see cref="Measured"/> frames goes to the log (run with
/// --disable-vsync, or it measures the screen).
/// </summary>
public partial class MapTour : Node
{
    /// <summary>Frames for a view to settle (light, mist, levels of detail), and those its time is measured over.</summary>
    private const int Settled = 50, Measured = 60;

    private static readonly string? Setting = System.Environment.GetEnvironmentVariable("MACHINES_MAP_TOUR") is { Length: > 0 } set ? set : null;

    public static bool Asked => Setting is not null;

    private readonly Queue<(string Name, float[] At)> _views = new();
    private string _folder = "";
    private Camera3D _camera = null!;
    private int _frames = -1;
    private long _since;

    /// <summary>Begins the tour asked for once <paramref name="game"/>'s match shows.</summary>
    public static void Begin(Node game)
    {
        if (Asked)
            game.AddChild(new MapTour { Name = "MapTour", ProcessPriority = 1000 });
    }

    public override void _Ready()
    {
        var parts = Setting!.Split(';', StringSplitOptions.RemoveEmptyEntries);
        _folder = parts[0];
        foreach (var view in parts.Skip(1))
            if (view.Split('=') is [var name, var at])
                _views.Enqueue((name, at.Split(',').Select(v => float.Parse(v, CultureInfo.InvariantCulture)).ToArray()));
        _camera = new Camera3D { Name = "TourCamera", Fov = 70, Near = 0.3f, Far = 4000 };
        AddChild(_camera);
    }

    public override void _Process(double delta)
    {
        if (LoadingScreen.Busy)
            return;
        // Whatever is drawn over the world comes back by itself now and then.
        foreach (var layer in GetParent().FindChildren("*", nameof(CanvasLayer), owned: false).OfType<CanvasLayer>())
            layer.Visible = false;
        if (_views.Count == 0)
        {
            GetTree().Quit();
            return;
        }
        _frames++;
        if (_frames == 0)
        {
            var at = _views.Peek().At;
            Vector3 Point(int i) => new(at[i], (HeightField.Current?.At(at[i], at[i + 1]) ?? 0) + at[i + 2], at[i + 1]);
            _camera.LookAtFromPosition(Point(0), Point(3), Vector3.Up);
        }
        _camera.Current = true;
        if (_frames == Settled)
            _since = Stopwatch.GetTimestamp();
        if (_frames < Settled + Measured)
            return;
        var (name, _) = _views.Dequeue();
        GD.Print($"tour: {name} {Stopwatch.GetElapsedTime(_since).TotalMilliseconds / Measured:0.0} ms a frame, "
            + $"{Performance.GetMonitor(Performance.Monitor.RenderTotalDrawCallsInFrame)} draws, {Performance.GetMonitor(Performance.Monitor.RenderTotalPrimitivesInFrame) / 1e6:0.00} M triangles");
        GetViewport().GetTexture().GetImage().SavePng(System.IO.Path.Combine(_folder, name + ".png"));
        _frames = -1;
    }
}
