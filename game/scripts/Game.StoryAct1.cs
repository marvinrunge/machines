using Godot;
using Machines.Sim.Story;

namespace Machines.Game;

// Act 1's cues (Machines.Sim.Story.Act1): the hatch levered open, a cell taken from the debris, the Schlepper coming and
// grabbing, the pod's power coming back; each heard where it happens, some seen.
public partial class Game
{
    // The cells lying in the debris, by their spot's name, while they lie there.
    private readonly Dictionary<string, Node3D> _act1Cells = [];

    /// <summary>
    /// Each power cell left to take lies where its spot is: a junction box of the ship's, glowing green at its seams with a
    /// faint light about it, so it shows in the dark; taken, it is gone.
    /// </summary>
    private void FollowAct1()
    {
        if (World.Story is not { } story || story.Options.Chapter != StoryOptions.Act1)
            return;
        foreach (var (name, node) in _act1Cells.ToList())
        {
            if (story.Field.Spots.ContainsKey(name))
                continue;
            node.QueueFree();
            _act1Cells.Remove(name);
        }
        foreach (var (name, spot) in story.Field.Spots)
        {
            if (name == Act1.HatchSpot || _act1Cells.ContainsKey(name) || Props.Get("junction_box") is not { } model)
                continue;
            var cell = new Node3D { Name = "Cell_" + name, Position = ActorView.World(spot.At) };
            cell.AddChild(new MeshInstance3D
            {
                Mesh = model.Mesh,
                Transform = Props.Place(model, Vector3.Zero, 30, Vector3.One * 1.3f),
            });
            cell.AddChild(new OmniLight3D
            {
                LightColor = new Color(0.35f, 1f, 0.45f),
                LightEnergy = 1.2f,
                OmniRange = 5,
                ShadowEnabled = false,
                Position = Vector3.Up * 1.2f,
            });
            AddChild(cell);
            _act1Cells[name] = cell;
        }
    }

    private bool StoryCueAct1(string[] words, Vector3 at)
    {
        if (World.Story?.Options.Chapter != StoryOptions.Act1)
            return false;
        switch (words)
        {
            case ["storm", "on"]:
                return true;
            case ["pod", "hatch"]:
                StoryAudio.Play("door_jammed", ActorView.World(Act1.Hatch));
                StoryAudio.Play("metal_groan_big", ActorView.World(Act1.Hatch));
                _effects.SparkShower(ActorView.World(Act1.Hatch) + Vector3.Up * 2, null, 40);
                return true;
            case ["spot", var name] when name != Act1.HatchSpot:
                // The cell wrenched out of the debris: the clatter the Schlepper hears.
                StoryAudio.Play("strip_snap", at);
                StoryAudio.Play("pipe_far_clang", at);
                return true;
            case ["schlepper"]:
                StoryAudio.Play("sting_dread");
                return true;
            case ["schlepper", "grab"]:
                StoryAudio.Play("container_scrape", at);
                StoryAudio.Play("metal_groan_big", at);
                return true;
            case ["pod", "power"]:
                StoryAudio.Play("restart_whine", ActorView.World(Act1.Pod));
                StoryAudio.Play("lift_hum", ActorView.World(Act1.Pod));
                return true;
        }
        return false;
    }
}
