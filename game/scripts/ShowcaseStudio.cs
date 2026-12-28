using System;
using System.IO;
using System.Linq;
using System.Threading.Tasks;
using Godot;
using Machines.Sim.Combat;
using Machines.Import.Model;

namespace Machines.Game;

/// <summary>
/// Takes the pictures of the website's showcase (site/machines.html) from the HD models: run res://scenes/ShowcaseStudio.tscn
/// with MACHINES_SHOWCASE=&lt;folder&gt;[,&lt;part of a model id&gt; ...]. Each model turns once on the spot, <see cref="Turns"/> pictures
/// of it on one sheet, <see cref="Across"/> beside each other: the page shows one after the other as a finger drags. The page
/// carries pictures only, no model.
/// </summary>
public partial class ShowcaseStudio : Node
{
    private const int Turns = 24, Across = 6, Size = 480, Measure = 160;
    private const float Fov = 24, Quality = 0.65f;

    private readonly Node3D _lamps = new();
    private SubViewport _viewport = null!;
    private Camera3D _camera = null!;
    private ClassicAssets _assets = null!;

    public override async void _Ready()
    {
        var failed = false;
        try
        {
            await Take();
        }
        catch (Exception e)
        {
            GD.PrintErr($"ERROR showcase: {e}");
            failed = true;
        }
        GetTree().Quit(failed ? 1 : 0);
    }

    private async Task Take()
    {
        var spec = (System.Environment.GetEnvironmentVariable("MACHINES_SHOWCASE") ?? "").Split(',', StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries);
        if (spec.Length == 0)
            throw new InvalidOperationException("set MACHINES_SHOWCASE=<folder>[,<part of a model id> ...]");
        var folder = Directory.CreateDirectory(spec[0]).FullName;
        System.Environment.SetEnvironmentVariable("MACHINES_HD_MODELS", "1");
        _assets = new ClassicAssets(Paths.Root, ModelLook.Hd);
        BuildStage();
        var taken = 0;
        foreach (var file in Directory.EnumerateFiles(Path.Combine(Paths.Classic, "built", "models", "red"), "*.json").Order(StringComparer.Ordinal))
        {
            var id = Path.GetFileNameWithoutExtension(file);
            // The story's own shapes stay the story's.
            if (id.EndsWith("_WIRED", StringComparison.Ordinal) || id.Contains("GRUNT_PROTO", StringComparison.Ordinal)
                || spec.Length > 1 && !spec.Skip(1).Any(part => id.Contains(part, StringComparison.OrdinalIgnoreCase)))
                continue;
            if (_assets.RigFor(id, Race.Red) is not { } rig)
            {
                GD.PrintErr($"ERROR showcase: no rig for {id}");
                continue;
            }
            var view = RigView.Create(rig);
            _viewport.AddChild(view);
            view.ProcessMode = ProcessModeEnum.Disabled;
            view.Dome(true);
            view.Animate(0.016f, 0, 0, 0, 0);
            for (var i = 0; i < rig.Nodes.Length; i++)
                if (PadPrint.IsPad(rig.Nodes[i].Name) && view.FindChild($"Part{i}", true, false) is Node3D pad)
                    pad.Visible = false;
            await Turn(view, BuildingColours.PartOf(File.ReadAllText(file)) is not null ? 24 : 12, Path.Combine(folder, id + ".webp"));
            view.QueueFree();
            await Frames(1);
            taken++;
        }
        GD.Print($"showcase: {taken} taken");
    }

    private async Task Turn(Node3D view, float elevation, string file)
    {
        _viewport.Size = new Vector2I(Measure, Measure);
        await Frames(2);
        var box = Showroom.Bounds(view);
        var tan = Mathf.Tan(Mathf.DegToRad(Fov / 2));
        var (middle, away) = (box.GetCenter(), box.Size.Length() / 2 / tan * 1.15f);
        // It turns about its own middle, so the camera stays as high and as far for the whole turn: as near as the widest picture lets it.
        for (var step = 0; step < 2; step++)
        {
            var (side, top, bottom) = (0f, 1f, 0f);
            for (var turn = 0; turn < Turns; turn += 2)
            {
                Aim(middle, away, turn, elevation);
                await Frames(2);
                using var small = _viewport.GetTexture().GetImage();
                for (var y = 0; y < Measure; y++)
                    for (var x = 0; x < Measure; x++)
                        if (small.GetPixel(x, y).A > 0.2f)
                            (side, top, bottom) = (Math.Max(side, Math.Abs((x + 0.5f) / Measure - 0.5f)), Math.Min(top, (float)y / Measure), Math.Max(bottom, (y + 1f) / Measure));
            }
            if (bottom <= top)
                throw new InvalidOperationException($"nothing to be seen of {file}");
            var metres = 2 * away * tan;
            middle += Vector3.Down * (((top + bottom) / 2 - 0.5f) * metres / Mathf.Cos(Mathf.DegToRad(elevation)));
            away *= Math.Max(2 * side, bottom - top) / 0.94f;
        }

        _viewport.Size = new Vector2I(Size, Size);
        using var sheet = Image.CreateEmpty(Size * Across, Size * (Turns / Across), false, Image.Format.Rgba8);
        for (var turn = 0; turn < Turns; turn++)
        {
            Aim(middle, away, turn, elevation);
            await Frames(turn == 0 ? 4 : 2);
            using var picture = _viewport.GetTexture().GetImage();
            picture.Convert(Image.Format.Rgba8);
            sheet.BlitRect(picture, new Rect2I(0, 0, Size, Size), new Vector2I(turn % Across * Size, turn / Across * Size));
        }
        if (sheet.SaveWebp(file, true, Quality) is not Error.Ok and var error)
            throw new IOException($"{file}: {error}");
        using var card = sheet.GetRegion(new Rect2I(0, 0, Size, Size));
        card.Resize(320, 320, Image.Interpolation.Lanczos);
        card.SaveWebp(Path.ChangeExtension(file, null) + "-card.webp", true, Quality);
    }

    /// <summary>The first picture stands three quarters to the front, as in the studio.</summary>
    private void Aim(Vector3 middle, float away, int turn, float elevation)
    {
        var (a, e) = (Mathf.DegToRad(35 + 360f * turn / Turns), Mathf.DegToRad(elevation));
        _camera.Position = middle + new Vector3(Mathf.Cos(e) * Mathf.Cos(a), Mathf.Sin(e), Mathf.Cos(e) * Mathf.Sin(a)) * away;
        _camera.LookAt(middle, Vector3.Up);
        // The light goes round with the camera: every side is seen as well as the first.
        _lamps.Rotation = new Vector3(0, -Mathf.DegToRad(360f * turn / Turns), 0);
    }

    private void BuildStage()
    {
        _viewport = new SubViewport
        {
            OwnWorld3D = true, TransparentBg = true, Msaa3D = Viewport.Msaa.Msaa8X, Size = new Vector2I(Size, Size),
            RenderTargetUpdateMode = SubViewport.UpdateMode.Always,
        };
        AddChild(_viewport);
        _camera = new Camera3D { Fov = Fov, Near = 0.05f, Far = 1000, Current = true };
        _viewport.AddChild(_camera);
        _viewport.AddChild(_lamps);
        // The studio's light (Studio.BuildStage) without its glow, which a see-through picture cannot carry.
        _viewport.AddChild(new WorldEnvironment
        {
            Environment = new Godot.Environment
            {
                BackgroundMode = Godot.Environment.BGMode.ClearColor,
                Sky = new Sky
                {
                    SkyMaterial = new ProceduralSkyMaterial
                    {
                        SkyTopColor = new Color(0.78f, 0.82f, 0.88f), SkyHorizonColor = new Color(0.93f, 0.93f, 0.93f),
                        GroundHorizonColor = new Color(0.85f, 0.85f, 0.85f), GroundBottomColor = new Color(0.45f, 0.45f, 0.45f),
                    },
                },
                AmbientLightSource = Godot.Environment.AmbientSource.Sky, AmbientLightEnergy = 0.8f,
                ReflectedLightSource = Godot.Environment.ReflectionSource.Sky,
                TonemapMode = Godot.Environment.ToneMapper.Agx,
                AdjustmentEnabled = true, AdjustmentSaturation = 1.1f, AdjustmentContrast = 1.12f,
                SsaoEnabled = true, SsaoRadius = 1.2f, SsaoIntensity = 1.6f, SsaoPower = 1.4f, SsaoDetail = 0.8f, SsaoLightAffect = 0.2f,
            },
        });
        foreach (var (azimuth, elevation, energy, shadow) in new[] { (60f, 50f, 1.6f, true), (-70f, 20f, 0.45f, false) })
        {
            var (a, e) = (Mathf.DegToRad(azimuth), Mathf.DegToRad(elevation));
            var from = new Vector3(Mathf.Cos(e) * Mathf.Cos(a), Mathf.Sin(e), Mathf.Cos(e) * Mathf.Sin(a));
            _lamps.AddChild(new DirectionalLight3D
            {
                Transform = new Transform3D(Basis.LookingAt(-from, Vector3.Up), from * 50),
                LightEnergy = energy, ShadowEnabled = shadow, ShadowBlur = 1.5f, DirectionalShadowMaxDistance = 300,
            });
        }
    }

    private async Task Frames(int count)
    {
        for (var i = 0; i < count; i++)
            await ToSignal(RenderingServer.Singleton, RenderingServer.SignalName.FramePostDraw);
    }
}
