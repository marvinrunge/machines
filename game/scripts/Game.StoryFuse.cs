using System.Globalization;
using Godot;
using Machines.Sim.Story;

namespace Machines.Game;

// The switch room's fuse, to be seen (Machines.Sim.Story.Prologue.Section2Fuse.cs; play test 2026-12-12, P-07: "Die
// Sicherung sieht man nicht", taken "komplett random an irgendeiner Kiste"). The spare stands in the store where its spot
// is, a glass tube with a glowing filament and a warm light about it; in the switch room the empty holder stands where
// the fuse goes, its lamp red, with the burnt-out fuse lying before it. Taken, the spare is gone from the store; put in,
// it stands in the holder and glows, and the holder's lamp is out. The models are props (fuse, fuse_blown, fuse_socket),
// drawn by Gemini and built by Meshy from the sheet the user approved on 2026-12-14.
public partial class Game
{
    private Node3D? _fuseSpare, _fuseHolder, _fuseSet;
    private OmniLight3D? _fuseHolderLamp;

    private void FollowStoryFuse()
    {
        if (World.Story is not { } story || story.Options.Chapter != StoryOptions.Prologue)
            return;
        var (carried, set) = (story.Flags.Contains(Prologue.FuseCarried), story.Flags.Contains(Prologue.FuseIn));
        if (_fuseHolder is null && FusePlace(Prologue.FuseSlotAt) is { } slot)
        {
            _fuseHolder = new Node3D { Name = "FuseHolder", Position = slot };
            AddChild(_fuseHolder);
            FuseProp(_fuseHolder, "fuse_socket", Vector3.Zero, Basis.Identity);
            // The old one, burnt out, lying on the floor before it.
            FuseProp(_fuseHolder, "fuse_blown", new Vector3(0.9f, 0.2f, 0.7f), new Basis(Vector3.Up, 0.5f) * new Basis(Vector3.Right, Mathf.Pi / 2));
            _fuseHolderLamp = new OmniLight3D { LightColor = new Color(1, 0.15f, 0.08f), LightEnergy = 1.2f, OmniRange = 5, ShadowEnabled = false, Position = new Vector3(0, 1.5f, 0.8f) };
            _fuseHolder.AddChild(_fuseHolderLamp);
            _fuseSet = new Node3D { Name = "FuseSet", Position = new Vector3(0, 0.3f, 0.62f), Visible = false };
            _fuseHolder.AddChild(_fuseSet);
            FuseProp(_fuseSet, "fuse", Vector3.Zero, Basis.Identity);
            _fuseSet.AddChild(FuseGlow());
        }
        if (_fuseSpare is null && FusePlace(Prologue.FuseAt) is { } store)
        {
            _fuseSpare = new Node3D { Name = "FuseSpare", Position = store };
            AddChild(_fuseSpare);
            FuseProp(_fuseSpare, "fuse", Vector3.Zero, Basis.Identity);
            _fuseSpare.AddChild(FuseGlow());
        }
        if (_fuseSpare is not null)
            _fuseSpare.Visible = !carried && !set;
        if (_fuseSet is not null)
            _fuseSet.Visible = set;
        if (_fuseHolderLamp is not null)
            _fuseHolderLamp.LightEnergy = set ? 0 : 0.7f + 0.5f * Mathf.Sin((float)_runTime * 4);
    }

    private Vector3? FusePlace(string place)
    {
        if (StoryMarks.Locate(World.Deck, place) is { } found)
            return ActorView.World(found);
        return place.Split(',') is [var x, var y]
            && float.TryParse(x, NumberStyles.Float, CultureInfo.InvariantCulture, out var px)
            && float.TryParse(y, NumberStyles.Float, CultureInfo.InvariantCulture, out var py) ? ActorView.World(new System.Numerics.Vector2(px, py)) : null;
    }

    private static void FuseProp(Node3D under, string name, Vector3 at, Basis turned)
    {
        if (Props.Get(name) is not { } model)
            return;
        under.AddChild(new MeshInstance3D { Name = name, Mesh = model.Mesh, Transform = new Transform3D(turned, at) * Props.Place(model, Vector3.Zero, 0, Vector3.One) });
    }

    // The filament's light: warm, and far enough to be found by in the store's gloom.
    private static OmniLight3D FuseGlow() => new() { LightColor = new Color(1, 0.62f, 0.2f), LightEnergy = 2.2f, OmniRange = 7, OmniAttenuation = 1.4f, ShadowEnabled = false, Position = new Vector3(0, 0.7f, 0.3f) };
}
