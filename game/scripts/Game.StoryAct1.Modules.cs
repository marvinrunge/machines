using Godot;
using Machines.Sim.Story;
using Machines.Sim.Survival;

namespace Machines.Game;

// Act 1's modules lying on their own (Act1.ModuleFinds): a ship's junction box torn off its wall in the crash, lying on its
// back, a faint light of the module inside pulsing until it is taken; taken, the light goes out and the box stays, empty. The
// night vision has none: it comes out of the old Locator on the graveyard, which is drawn already. A module or ability
// kept, wherever, is said on the HUD with where it goes.
public partial class Game
{
    private readonly Dictionary<string, OmniLight3D> _moduleLights = [];

    private bool _moduleFindsBuilt;

    private void FollowAct1Modules(StoryRun story)
    {
        if (!_moduleFindsBuilt)
        {
            _moduleFindsBuilt = true;
            foreach (var find in Act1.ModuleFinds.Where(f => f.Name != Act1.NightVisionSpot))
            {
                if (Props.Get("junction_box") is not { } box)
                    break;
                var node = new Node3D { Name = "Module_" + find.Name, Position = ActorView.World(find.At) + Vector3.Down * 0.15f };
                node.AddChild(new MeshInstance3D
                {
                    Mesh = box.Mesh,
                    // Torn off its wall in the crash, lying on its back in the sand, its stub of a mount sticking out.
                    Transform = new Transform3D(new Basis(Vector3.Up, Mathf.DegToRad(find.At.X * 13 % 360)) * new Basis(Vector3.Right, Mathf.DegToRad(-80)), Vector3.Up * 0.35f)
                        * Props.Place(box, Vector3.Zero, 0, Vector3.One * 1.6f),
                });
                if (!Taken(find))
                {
                    var light = new OmniLight3D
                    {
                        LightColor = new Color(0.4f, 0.85f, 1f), LightEnergy = 0, OmniRange = 3.5f, ShadowEnabled = false, Position = new Vector3(0, 0.9f, 0),
                    };
                    node.AddChild(light);
                    _moduleLights[find.Name] = light;
                }
                AddChild(node);
            }
        }
        foreach (var find in Act1.ModuleFinds)
        {
            if (!_moduleLights.TryGetValue(find.Name, out var light))
                continue;
            if (Taken(find))
            {
                light.QueueFree();
                _moduleLights.Remove(find.Name);
            }
            else
                light.LightEnergy = 0.5f + 0.4f * Mathf.Sin((float)_runTime * 2.4f);
        }

        bool Taken(Act1.ModuleFind find) => story.Flags.Contains(StoryMarks.Done(find.Name)) || story.Salvage.Contains(find.Kept);
    }

    /// <summary>A module or ability kept: the HUD says what it is and that the pod's hangar fits it (none is bought).</summary>
    private void AnnounceStoryFind(string find)
    {
        if (StoryParts.Item(find) is not { Kind: WiredKind.Module or WiredKind.Ability } item)
            return;
        StoryAudio.Play("console_chirp");
        _hud.Story?.Announce(Lang.T(item.Kind == WiredKind.Module ? "Module found" : "Ability found").Caps(),
            Lang.T("{0}: fit it in the pod's hangar", HangarText.Name(item.Id)), MenuTheme.Glow, 4);
    }
}
