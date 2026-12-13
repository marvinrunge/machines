using Godot;
using Machines.Import.Model;
using Machines.Sim.Story;
using Machines.Sim.World;

namespace Machines.Game;

// The story's companions on the client (plan WP-F): the Locator's orders to the Grunts, the Use key held for a revive, a
// switch, a weapon or the pod's hatch, a Grunt's person ramming, and the crates the Grunts carry shown where the world set
// them down. The world decides everything (GameWorld.Companions); here it is only asked and shown.
public partial class Game
{
    /// <summary>The Grunts' order as the story's command, with the point the Locator's sight rests on (the distraction's).</summary>
    partial void SendGruntOrder(KeyMap.Act act, System.Numerics.Vector2 point)
    {
        // The order to carry a barrel rides on the distraction's, which every relay knows (StoryBarrels.OrderTarget).
        if (act == KeyMap.Act.GruntCarry)
        {
            Issue(new StoryOrderCommand(Player, CompanionOrder.Distract, point, Target: StoryBarrels.OrderTarget));
            return;
        }
        var order = act switch
        {
            KeyMap.Act.GruntWait => CompanionOrder.Wait,
            KeyMap.Act.GruntDistract => CompanionOrder.Distract,
            _ => CompanionOrder.Follow,
        };
        Issue(new StoryOrderCommand(Player, order, point));
    }

    // Whether this player holds Use down on something the world took up.
    private bool _storyUseHeld;

    /// <summary>
    /// The Use key in a story, beside the hack's (HackKey): pressed where nothing is to be hacked but something to be used
    /// (a downed Grunt, a switch, a rack, the hatch), it holds Use down in the world until the key comes up. True when the
    /// event was the key's.
    /// </summary>
    private bool StoryUse(InputEvent @event)
    {
        if (World.Story is not { } story || Watching || MatchOver)
            return false;
        if (KeyMap.IsUp(@event, KeyMap.Act.Use))
        {
            if (!_storyUseHeld)
                return false;
            _storyUseHeld = false;
            Issue(new StoryUseCommand(Player, Held: false));
            return true;
        }
        if (!KeyMap.Is(@event, KeyMap.Act.Use) || HackShown || World.HeroOf(Me) is not { } hero || HackInReach(story, hero)
            || AimedUse(World) is not { } target)
            return false;
        _storyUseHeld = true;
        Issue(new StoryUseCommand(Player, target));
        return true;
    }

    private bool _storyRecallHeld;

    /// <summary>
    /// The way back to the pod's key (acts 1 and 2, the Locator's): held, it calls the pod (Act1.Recall), let go it breaks
    /// the call off; refused, the HUD says why.
    /// </summary>
    private bool StoryRecall(InputEvent @event)
    {
        if (World.Story is not { } story || Watching || MatchOver || !StoryOptions.OnCrashPlanet(story.Options.Chapter))
            return false;
        if (KeyMap.IsUp(@event, KeyMap.Act.Recall))
        {
            if (!_storyRecallHeld)
                return false;
            _storyRecallHeld = false;
            Issue(new StoryRecallCommand(Player, Held: false));
            return true;
        }
        if (!KeyMap.Is(@event, KeyMap.Act.Recall) || Me != story.Locator)
            return false;
        if (Act1.WhyNoRecall(World, story) is { } why)
        {
            RunRefused(why switch
            {
                "foes are near" => Lang.T("Not with foes near"),
                "already at the pod" => Lang.T("Already at the pod"),
                "the pod's beacon is dark" => Lang.T("The pod's beacon is dark"),
                "the hero is down" => HangarText.Reason(why),
                _ => Lang.T("Not now"),
            });
            return true;
        }
        _storyRecallHeld = true;
        Issue(new StoryRecallCommand(Player));
        return true;
    }

    /// <summary>Whether a target still to be hacked is in reach: then the key is the hack's (<see cref="TryOpenHack"/>).</summary>
    private bool HackInReach(StoryRun story, Machine hero) => AimedHack(World) is not null;

    /// <summary>A Grunt's person rams with the dash's key (a Grunt has no thrusters); the Locator dashes as a hero does.</summary>
    private void StoryDash()
    {
        if (World.Story is { } story && story.Seats.IndexOf(Me) > 0)
            Issue(new StoryRamCommand(Player));
        else
            Dash();
    }

    // The crates set down again whose model is made, by their place in the scenario and where they stand.
    private readonly HashSet<(int Placement, System.Numerics.Vector2 At)> _cratesShown = [];

    /// <summary>Whether a point is one of the deck's barricade slots (markers barricade_&lt;door&gt;_&lt;n&gt;).</summary>
    private bool InBarricadeSlot(System.Numerics.Vector2 at) => World.Deck?.Markers.Any(m =>
        m.Name.StartsWith("barricade_", StringComparison.Ordinal) && System.Numerics.Vector2.DistanceSquared(m.Position, at) < 0.25f) == true;

    /// <summary>
    /// A crate set down in a barricade slot stands as a stack of two (play test 2026-11-24: one crate was so low the Reapers
    /// looked to shoot over it; the sim lets no fire through a crate whatever its height, so only the look changes): a second
    /// copy of its model on top, turned a little, which goes with it when it is taken off or shot.
    /// </summary>
    private static void StackCrate(MeshInstance3D crate, int id)
    {
        if (crate.Mesh is not { } mesh)
            return;
        var box = mesh.GetAabb();
        var turn = Mathf.DegToRad(((id * 37) % 13) - 6);
        crate.AddChild(new MeshInstance3D
        {
            Mesh = mesh,
            Name = "Stacked",
            MaterialOverride = crate.MaterialOverride,
            Transform = new Transform3D(new Basis(Vector3.Up, turn), new Vector3(0, box.Size.Y, 0)),
        });
    }

    /// <summary>
    /// Each frame of a story: a crate the Grunts carried off is taken off the view with the world's ArtefactRemoved; where the
    /// world sets it down again (a barricade's slot, back on the pile) it gets its model anew, as the deck's artefacts have.
    /// </summary>
    private void FollowCrates()
    {
        CompanionTestIfAsked();
        // Crates taken off whole that no "thrown" cue sent flying went with the frame they were taken in.
        foreach (var gone in _justRemoved.Values)
            gone.QueueFree();
        _justRemoved.Clear();
        if (World.Story is null || GetNodeOrNull<Node3D>("Artefacts") is not { } root)
            return;
        foreach (var artefact in World.Artefacts)
        {
            if (artefact.IsDead || _artefactModels.ContainsKey(artefact.Placement) || !_cratesShown.Add((artefact.Placement, artefact.Position)))
                continue;
            var placement = new ArtefactPlacement(artefact.Type.Name, new System.Numerics.Vector3(artefact.Position, 0), 0, artefact.Tag, 0);
            if (Props.Artefact(artefact.Type, placement, new Vector3(artefact.Position.X, 0, artefact.Position.Y)) is not { } model)
                continue;
            if (InBarricadeSlot(artefact.Position))
                StackCrate(model, artefact.Id);
            root.AddChild(model);
            _artefactModels[artefact.Placement] = model;
        }
    }
}
