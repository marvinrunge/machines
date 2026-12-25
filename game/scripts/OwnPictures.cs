using Godot;
using Machines.Import.Model;
using Machines.Sim.Combat;
using Machines.Sim.World;

namespace Machines.Game;

/// <summary>
/// The panel's and the goggles' pictures of the Demon Warlord (<see cref="VirusRules.Demon"/>), which the original never drew:
/// photographed once for each colour in the match, once it is <paramref name="ready"/>, made as the original's are (38 pixels on the colour's
/// ground, 50 pixels of green on a grid), and put where the bitmaps would be (<see cref="ClassicGui.Supply"/>).
/// </summary>
public partial class OwnPictures(ClassicAssets assets, IEnumerable<Race> colours, Func<bool> ready) : PhotoBooth
{
    private const int PanelSize = 38, GogglesSize = 50;

    private readonly Queue<Race> _wanted = new(colours.Distinct().Where(c => ClassicGui.Bitmap(PanelPath(c)) is null));
    private Race _now;

    private static string FileName => $"{ClassicPanel.MachinePrefix(VirusRules.Demon.Type, VirusRules.Demon.SubType)}{VirusRules.Demon.HardwareLevel}{ClassicPanel.WeaponSuffix(VirusRules.Demon.WeaponCombo)}.bmp";

    private static string PanelPath(Race colour) => $"machines/{colour.ToString().ToLowerInvariant()}/{FileName}";

    public override void _Process(double delta)
    {
        if (!ready())
            return;
        if (Busy)
        {
            if (Develop(out _) is not { } photo)
                return;
            ClassicGui.Supply(PanelPath(_now), ImageTexture.CreateFromImage(Panel(photo, _now)));
            ClassicGui.Supply($"fstpersn/machines/{FileName}", ImageTexture.CreateFromImage(Goggles(photo)));
        }
        else if (_wanted.TryDequeue(out _now))
        {
            var key = VirusRules.Demon;
            if (assets.RigFor($"{key.Type}_{key.HardwareLevel}_{key.SubType}_{key.WeaponCombo}", _now) is { } rig)
                Stage(rig, new Vector3(0.93f, 0.16f, 0.3f), room: 0.62f);
        }
        else
            QueueFree();
    }

    /// <summary>The grounds behind the original's commanders, by the machine's colour.</summary>
    private static Color Ground(Race colour) => colour switch
    {
        Race.Red => new Color(0.76f, 0.46f, 0.06f),
        Race.Blue => new Color(0.1f, 0.3f, 0.1f),
        Race.Green => new Color(0.32f, 0.44f, 0.6f),
        _ => new Color(0.86f, 0.02f, 0.02f),
    };

    private static Image Panel(Image photo, Race colour)
    {
        var small = Shrunk(photo, PanelSize);
        var ground = Ground(colour);
        for (var y = 0; y < PanelSize; y++)
            for (var x = 0; x < PanelSize; x++)
            {
                // A little darker towards the corners, as the original's are.
                var (u, v) = (x / (PanelSize - 1f) * 2 - 1, y / (PanelSize - 1f) * 2 - 1);
                var machine = small.GetPixel(x, y);
                // Deeper and more colourful than photographed, beside the original's few and strong colours.
                machine = Color.FromHsv(machine.H, Mathf.Min(1, machine.S * 1.35f), Mathf.Pow(machine.V, 1.6f), machine.A);
                small.SetPixel(x, y, ground.Darkened(0.28f * Mathf.Min(1, (u * u + v * v) / 2)).Lerp(new Color(machine.R, machine.G, machine.B), machine.A));
            }
        return small;
    }

    private static Image Goggles(Image photo)
    {
        var small = Shrunk(photo, GogglesSize);
        for (var y = 0; y < GogglesSize; y++)
            for (var x = 0; x < GogglesSize; x++)
            {
                var ground = x % 10 == 5 || y % 10 == 5 ? new Color(0.06f, 0.2f, 0.02f) : new Color(0.04f, 0.1f, 0);
                var machine = small.GetPixel(x, y);
                var light = machine.Luminance;
                // Its brightest shows white, as the pulse cannons' muzzles do.
                var green = light > 0.8f ? new Color(0.9f, 1, 0.85f) : new Color(light * 0.35f, 0.12f + light * 1.05f, light * 0.15f);
                small.SetPixel(x, y, ground.Lerp(green, machine.A));
            }
        return small;
    }

    private static Image Shrunk(Image photo, int size)
    {
        var small = (Image)photo.Duplicate();
        small.Resize(size, size, Image.Interpolation.Lanczos);
        return small;
    }
}
