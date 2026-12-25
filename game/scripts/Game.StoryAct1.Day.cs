using Godot;
using Machines.Import.Model;
using Machines.Sim.Story;
using NVector2 = System.Numerics.Vector2;

namespace Machines.Game;

// Act 1's day (Machines.Sim.Story.Act1, scene 4 on): the night's end, the dawn running on without a cut (its cues only
// noted here; the sky follows the held hour, the storm Act1.StormLeft); and the graveyard, a pale plain of machines centuries older than the crash: the relics the map sets there (old pods,
// leaning as Props.Lean has them; old machines, relic@<kind>, shown here by their models: the Machines demo's prototypes
// and some of the original's), the four old Grunt wrecks to strip (the Bolters lying by two of them until taken) and the old Locator, its casing empty, whose data
// fragment blinks faintly red until it is read. Everything old is dulled and dusted (Weathered).
public partial class Game
{
    // The graveyard's finds, by their spot's name: the wrecks and the old Locator; the
    // old Locator's blinking light while its fragment is unread.
    private readonly Dictionary<string, Node3D> _graveFinds = [];
    private OmniLight3D? _graveBlink;
    private bool _graveBuilt;

    // ---- the graveyard --------------------------------------------------------------------------------------------

    /// <summary>
    /// An old machine lying dead where the map sets <c>relic@&lt;kind&gt;</c> (grunt, grunt_quad, walker,
    /// dozer, behemoth, locator; see <see cref="OldMachine"/>): its model, unarmed, sunk as deep as the scenario has it,
    /// leaning and dusted. Null for any other artefact.
    /// </summary>
    private Node3D? Relic(ArtefactPlacement placement, Vector3 at)
    {
        const string Prefix = "relic@";
        if (!placement.TypeName.StartsWith(Prefix, StringComparison.Ordinal) || OldMachine(placement.TypeName[Prefix.Length..]) is not { } relic)
            return null;
        relic.Name = "Relic";
        relic.Transform = new Transform3D(Props.Lean(placement.Position.X, placement.Position.Y)
            * new Basis(Vector3.Up, -Mathf.DegToRad(placement.Orientation)), at);
        return relic;
    }

    /// <summary>
    /// An old machine's model, dead and weathered. The demo's prototypes (tools/blender/recipes/grunt_proto.py and
    /// walker_proto.py, in classic/wired): the old Grunt with two eyes on tracks (grunt, the chassis the trio strip, without
    /// its gun), the four-eyed one on tracks (grunt_quad), the tall walker knelt down and
    /// slumped (walker, at <see cref="WalkerRelicScale"/>); and the original's Grunt 2, Dozer, Behemoth and Geo Locator.
    /// </summary>
    private Node3D? OldMachine(string kind)
    {
        var race = Look(Player);
        var rig = kind switch
        {
            "grunt" => HeroRig.Compose(_assets, race, Act1.OldChassis, [null, null, null]),
            "grunt_quad" => _assets.RigFor("AGGRESSOR_1_GRUNT_PROTO_QUAD", race),
            "walker" => _assets.RigFor("AGGRESSOR_5_NINJA_PROTO_FALLEN", race),
            "grunt2" => HeroRig.Compose(_assets, race, "grunt2", [null, null, null]),
            "dozer" => _assets.RigFor("CONSTRUCTOR_1_DOZER", race),
            "behemoth" => _assets.RigFor("CONSTRUCTOR_4_BEHEMOTH", race),
            "locator" => _assets.RigFor("GEO_LOCATOR_1", race),
            // Prototype 0 in the tomb's vault (Tomb.Spider): L-7's bigger spider, without a weapon.
            "spider" => HeroRig.Compose(_assets, race, "geo_spider", [null, null, null]),
            _ => null,
        };
        if (rig is null)
            return null;
        var view = RigView.Create(rig);
        if (kind == "walker")
            view.Scale = Vector3.One * WalkerRelicScale;
        Weathered(view);
        return view;
    }

    /// <summary>
    /// The walker's relic stands on the Gorilla's rig, 14 m tall; the demo's walker was some three old Grunts high, so the
    /// relic shows it at 0.6 of that (8.5 m standing, some 5 m knelt).
    /// </summary>
    private const float WalkerRelicScale = 0.6f;

    /// <summary>
    /// Centuries in the sand: every surface dulled, its paint faded towards the sand's colour, no glow left in its eyes or
    /// lamps, and a veil of pale dust over all of it.
    /// </summary>
    private static void Weathered(Node node)
    {
        foreach (var child in node.GetChildren())
            Weathered(child);
        if (node is not MeshInstance3D mesh || mesh.Mesh is null)
            return;
        for (var i = 0; i < mesh.Mesh.GetSurfaceCount(); i++)
        {
            if ((mesh.GetSurfaceOverrideMaterial(i) ?? mesh.Mesh.SurfaceGetMaterial(i)) is not StandardMaterial3D material)
                continue;
            if (!OldMaterials.TryGetValue(material, out var old))
            {
                old = (StandardMaterial3D)material.Duplicate();
                old.EmissionEnabled = false;
                old.AlbedoColor = material.AlbedoColor.Lerp(Sand, 0.15f) * new Color(0.6f, 0.5f, 0.4f);
                old.Roughness = 1;
                old.Metallic *= 0.3f;
                OldMaterials[material] = old;
            }
            mesh.SetSurfaceOverrideMaterial(i, old);
        }
        mesh.MaterialOverlay = Dust.Value;
    }

    private static readonly Color Sand = new(0.78f, 0.68f, 0.52f);

    private static readonly Dictionary<StandardMaterial3D, StandardMaterial3D> OldMaterials = [];

    private static readonly Lazy<StandardMaterial3D> Dust = new(() => new StandardMaterial3D
    {
        AlbedoColor = new Color(0.66f, 0.55f, 0.42f, 0.2f),
        Transparency = BaseMaterial3D.TransparencyEnum.Alpha,
        Roughness = 1,
        ShadingMode = BaseMaterial3D.ShadingModeEnum.PerPixel,
    });

    /// <summary>
    /// The graveyard's finds, once: an old Grunt at each wreck to strip, sunk and leaning, the Bolter lying beside the two
    /// that have one while it is not taken; the old Locator, with its fragment's light blinking faintly red until read.
    /// Each frame a find taken loses what it gave.
    /// </summary>
    private void FollowAct1Graveyard(StoryRun story)
    {
        if (!_graveBuilt)
        {
            _graveBuilt = true;
            // The old Grunts whose cores are to be taken (Act1.Core).
            foreach (var wreck in Act1.GraveWrecks)
            {
                if (GraveFind("grunt", wreck.At, 0.5f) is { } body)
                    _graveFinds[wreck.Name] = body;
            }
            // The old probe at the canyon's end (Act1.Capsule.cs): an old Locator's model, its casing broken.
            if (GraveFind("locator", Act1.Probe, 0.5f) is { } probe)
                _graveFinds[Act1.ProbeSpot] = probe;
            if (GraveFind("locator", Act1.OldLocator, 0.4f) is { } locator)
            {
                _graveFinds[Act1.FragmentSpot] = locator;
                if (!Taken(Act1.FragmentSpot, Act1.Fragment))
                    locator.AddChild(_graveBlink = new OmniLight3D
                    {
                        LightColor = new Color(1f, 0.25f, 0.15f), LightEnergy = 0, OmniRange = 3.5f, ShadowEnabled = false,
                        Position = Vector3.Up * 1.4f,
                    });
            }
        }
        if (_graveBlink is { } blink)
        {
            if (Taken(Act1.FragmentSpot, Act1.Fragment))
            {
                blink.QueueFree();
                _graveBlink = null;
            }
            else
                // A short blink every two seconds, as a device left on standby.
                blink.LightEnergy = _runTime % 2 < 0.18 ? 1.6f : 0;
        }

        bool Taken(string spot, string kept) => story.Flags.Contains(StoryMarks.Done(spot)) || story.Salvage.Contains(kept);
    }

    /// <summary>An old machine lying at a find, sunk so far and leaning, added to the level.</summary>
    private Node3D? GraveFind(string kind, NVector2 at, float sunk)
    {
        if (OldMachine(kind) is not { } body)
            return null;
        body.Name = "GraveFind";
        body.Transform = new Transform3D(Props.Lean(at.X, at.Y) * new Basis(Vector3.Up, Mathf.DegToRad(at.X * 13 % 360)),
            ActorView.World(at) + Vector3.Down * sunk);
        AddChild(body);
        return body;
    }

    /// <summary>
    /// For pictures: MACHINES_SCREENSHOT_STORY_USE=&lt;spot&gt; (a graveyard find: grave_bolter_a, grave_locator ...) has the
    /// Locator hold Use on that spot as soon as it stands at it (MACHINES_SCREENSHOT_STORY beside it), until it is done.
    /// </summary>
    private void ShootAct1Use(StoryRun story)
    {
        if (Act1UseShot is not { } spot || story.Locator != Me || Watching || _act1UseStep > 1)
            return;
        if (_act1UseStep == 0 && World.StoryUseTarget(Me) == StoryField.Target + spot)
        {
            Issue(new StoryUseCommand(Player, StoryField.Target + spot));
            _storyUseHeld = true;
            _act1UseStep = 1;
            GD.Print($"act 1 use: {spot} held at {_runTime:0.0}");
        }
        else if (_act1UseStep == 1 && story.Flags.Contains(StoryMarks.Done(spot)))
        {
            Issue(new StoryUseCommand(Player, Held: false));
            _storyUseHeld = false;
            _act1UseStep = 2;
            GD.Print($"act 1 use: {spot} done at {_runTime:0.0}");
        }
    }

    private static readonly string? Act1UseShot = System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT_STORY_USE") is { Length: > 0 } spot ? spot : null;

    private int _act1UseStep;

    /// <summary>The act's cues of the day: the night's end, a find kept, the graveyard done.</summary>
    private bool StoryCueAct1Day(string[] words, Vector3 at)
    {
        switch (words)
        {
            // The night's end has no cut: the sky runs on by itself (Act1.SkyRate), and the night watch drives off at sunrise.
            case ["sunrise"]:
                GD.Print($"act 1: sunrise at {_runTime:0.0}");
                return true;
            case ["morning"]:
                GD.Print($"act 1: the morning at {_runTime:0.0}");
                return true;
            case ["spot", var name] when Act1.IsGraveSpot(name):
            case ["spot", Act1.ProbeSpot]:
                // A find taken is simply gone, with its sound and the HUD's line: the shower of sparks that rose from where
                // it lay looked odd for something picked up (play test 2026-12-12, A1-29).
                return true;
            case ["spot", Act1.CapsuleSpot]:
                // The capsule dug out of the sand: sparks where it broke open.
                _effects.SparkShower(at + Vector3.Up * 0.5f, Vector3.Up, 40);
                StoryAudio.Play("strip_snap", at);
                return true;
            case ["capsule", var how]:
                // A pulse heard the buried capsule (StoryHud draws its bearing while the pulse shows).
                StoryAudio.Play("console_chirp", at);
                GD.Print($"act 1: the capsule heard {how} at {_runTime:0.0}");
                return true;
            case ["recall", var step]:
                // The way back to the pod (Act1.Recall): the beacon's chirp as it is called, a whine as it fetches the trio.
                if (step is "on" or "done")
                    StoryAudio.Play("console_chirp", at);
                GD.Print($"act 1: the way back to the pod {step} at {_runTime:0.0}");
                return true;
            case ["walker", "ready"]:
                StoryAudio.Play("console_chirp", at);
                _hud.Story?.Announce(Lang.T("Blueprint complete").Caps(), Lang.T("Old walker"), MenuTheme.Glow, 5f);
                return true;
            case ["spot", var mended] when Act1.StandOf(mended) is not null:
                // A workshop's old Grunt mended (Act1.Workshop.cs): welded, its core in, its power back.
                _effects.SparkShower(at + Vector3.Up * 1.2f, Vector3.Up, 36);
                StoryAudio.Play("clamp_release", at);
                return true;
            case ["proto", "woken", var stand]:
                StoryAudio.Play("console_chirp", at);
                GD.Print($"act 1: the workshop's old Grunt {stand} woken at {_runTime:0.0}");
                return true;
            case ["kept", var find]:
                if (find.StartsWith("lore:", StringComparison.Ordinal))
                    StoryAudio.Play("console_chirp", at);
                else
                {
                    StoryAudio.Play("strip_snap", at);
                    StoryAudio.Play("clamp_release", at);
                }
                if (find == Act1.DroneKept)
                    StoryDroneTaken();
                AnnounceStoryFind(find);
                // The host keeps what was found at once, not only at a checkpoint (as the prologue's stash does).
                if (World.Story is { } story && Me == story.Locator && !Watching)
                {
                    var progress = StoryProgress.Load();
                    if (progress.AddSalvaged(find))
                        progress.Save();
                    SaveStorySoon();
                }
                return true;
            case ["fragment"]:
                return true;
            case ["goal", var goal]:
                StoryAudio.Play("console_chirp", at);
                _hud.Story?.Announce(Lang.T("Goal done").Caps(), Lang.T(goal switch
                {
                    "graveyard" => "The graveyard",
                    "mast" => "The radio mast",
                    "workshop" => "The workshop",
                    _ => "The wreck",
                }), MenuTheme.Glow, 3.5f);
                // What is left of it stands in the quest log: its key, until it is opened (StoryHud.Log).
                _hud.Story?.Hint(StoryHud.LogHint);
                return true;
        }
        return false;
    }
}
