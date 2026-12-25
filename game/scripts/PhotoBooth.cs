using Godot;
using Machines.Sim.Survival;

namespace Machines.Game;

/// <summary>
/// A small studio of its own world that photographs a machine's model on a clear ground, for what no bitmap shows: a run's
/// hero (<see cref="WiredPortrait"/>) and the machines the original never drew (<see cref="OwnPictures"/>).
/// </summary>
public abstract partial class PhotoBooth : Node
{
    private const int Pixels = 128;
    private const float Fov = 18;

    private SubViewport _viewport = null!;
    private Camera3D _camera = null!;
    private RigView? _view;
    private int _frames;

    /// <summary>Whether a machine stands before the camera (<see cref="Develop"/>).</summary>
    protected bool Busy => _view is not null;

    public override void _Ready()
    {
        _viewport = new SubViewport
        {
            OwnWorld3D = true,
            TransparentBg = true,
            Msaa3D = Viewport.Msaa.Msaa4X,
            Size = new Vector2I(Pixels, Pixels),
            RenderTargetUpdateMode = SubViewport.UpdateMode.Disabled,
        };
        AddChild(_viewport);
        _camera = new Camera3D { Fov = Fov, Near = 0.05f, Far = 800, Current = true };
        _viewport.AddChild(_camera);
        _viewport.AddChild(new WorldEnvironment
        {
            Environment = new Godot.Environment
            {
                BackgroundMode = Godot.Environment.BGMode.ClearColor,
                AmbientLightSource = Godot.Environment.AmbientSource.Color,
                AmbientLightColor = new Color(0.72f, 0.78f, 0.72f),
                AmbientLightEnergy = 0.8f,
            },
        });
        foreach (var (azimuth, energy) in new[] { (55f, 1.5f), (-70f, 0.6f) })
        {
            var from = new Vector3(Mathf.Cos(Mathf.DegToRad(azimuth)), 0.8f, Mathf.Sin(Mathf.DegToRad(azimuth))).Normalized();
            _viewport.AddChild(new DirectionalLight3D { Transform = new Transform3D(Basis.LookingAt(-from, Vector3.Up), from * 50), LightEnergy = energy });
        }
    }

    /// <summary>Called each frame while <see cref="Busy"/>: the picture once it is drawn, which takes the machine away; null before.</summary>
    /// <param name="done">Whether the machine is away, with a picture or, without a screen (a headless replay), none.</param>
    protected Image? Develop(out bool done)
    {
        done = false;
        // One frame for the transforms, one to draw.
        if (_view is null || ++_frames < 3)
            return null;
        done = true;
        var image = DisplayServer.GetName() == "headless" ? null : _viewport.GetTexture().GetImage();
        _viewport.RenderTargetUpdateMode = SubViewport.UpdateMode.Disabled;
        image?.Convert(Image.Format.Rgba8);
        _view.QueueFree();
        _view = null;
        return image;
    }

    /// <summary>Puts a machine before the camera, which looks at it along -<paramref name="towards"/>, from nearer the smaller <paramref name="room"/>.</summary>
    protected void Stage(Rig rig, Vector3 towards, HeroPaint? paint = null, float room = 0.9f)
    {
        var view = RigView.Create(rig);
        _viewport.AddChild(view);
        if (paint is not null)
            LackShader.Paint(view, paint);
        view.Animate(0.016f, 0, 0, 0, 0);
        var points = HeroStudio.Points(view, rig);
        if (points.Count == 0)
        {
            view.QueueFree();
            return;
        }
        var box = new Aabb(points[0], Vector3.Zero);
        foreach (var point in points)
            box = box.Expand(point);
        var radius = Math.Max(box.Size.Length() / 2, 0.2f);
        _camera.Position = box.GetCenter() + towards.Normalized() * (radius / Mathf.Sin(Mathf.DegToRad(Fov / 2)) * room);
        _camera.LookAt(box.GetCenter(), Vector3.Up);
        _viewport.RenderTargetUpdateMode = SubViewport.UpdateMode.Always;
        (_view, _frames) = (view, 0);
    }
}
