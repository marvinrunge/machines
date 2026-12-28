using Godot;
using Machines.Import.Model;
using Machines.Sim.Survival;
using Machines.Sim.World;

namespace Machines.Game;

/// <summary>
/// The picture of a run's hero for the radar and the control panel. The original's bitmaps go by machine and weapon, and a
/// hero's combination of the two is made up: there is none, so it is photographed as it stands, anew whenever it wears
/// something else. Wired is the remake's own addition.
/// </summary>
public partial class WiredPortrait(ClassicAssets assets) : PhotoBooth
{
    private string? _worn;

    /// <summary>The hero as it was last photographed; null until there is a picture.</summary>
    public Texture2D? Picture { get; private set; }

    /// <summary>Has the hero photographed if it wears something else than in the picture.</summary>
    public void Follow(Race race, HeroLoadout loadout, HeroPaint? paint = null)
    {
        if (Busy)
        {
            if (Develop(out _) is { } image)
                Picture = ImageTexture.CreateFromImage(image);
            return;
        }
        var worn = HeroDonors.Worn(race, loadout) + "|" + paint;
        if (worn == _worn)
            return;
        _worn = worn;
        if (HeroRig.Compose(assets, race, loadout) is { } rig)
            Stage(rig, new Vector3(0.78f, 0.34f, 0.5f), paint);
    }
}
