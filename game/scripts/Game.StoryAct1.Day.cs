using Godot;
using Machines.Import.Model;
using Machines.Sim.Story;
using NVector2 = System.Numerics.Vector2;

namespace Machines.Game;

// Act 1's day (Machines.Sim.Story.Act1, scene 4 on): the night's end, a black with its caption in which the morning comes;
// and the graveyard, a pale plain of machines centuries older than the crash: the relics the map sets there (old pods,
// leaning as Props.Lean has them; old machines, relic@<kind>, shown here by their models: the Machines demo's prototypes
// and some of the original's), the four old Grunt wrecks to strip (the Bolters lying by two of them until taken) and the old Locator, its casing empty, whose data
// fragment blinks faintly red until it is read. Everything old is dulled and dusted (Weathered).
public partial class Game
{
    // The black the night ends in, its caption, and when it began and when the morning came in it (the run's seconds).
    private ColorRect? _act1Dawn;
    private Label? _act1DawnCaption;
    private double _act1DawnAt = -1, _act1MorningAt = -1;

    /// <summary>The night's end: seconds to black; how long the black holds with its caption once the morning came; seconds to lift.</summary>
    private const double DawnFade = 1.5, MorningHold = 2.6, MorningLift = 2.2;

    // The graveyard's finds, by their spot's name: the wrecks and the old Locator; the Bolters lying by their wrecks; the
    // old Locator's blinking light while its fragment is unread.
    private readonly Dictionary<string, Node3D> _graveFinds = [];
    private readonly Dictionary<string, Node3D> _graveGuns = [];
    private OmniLight3D? _graveBlink;
    private bool _graveBuilt;

    /// <summary>The cue "dawn": the view fades to black over the trio fitted out; the hangar's screen, if open, goes.</summary>
    private void Act1Dawn()
    {
        if (StoryHangarOpen)
            CloseHangar();
        _act1DawnAt = _runTime;
        _act1MorningAt = -1;
        if (_act1Dawn is not null)
            return;
        var layer = new CanvasLayer { Layer = 8, Name = "Act1DawnLayer" };
        _act1Dawn = new ColorRect { Color = new Color(0, 0, 0, 0), MouseFilter = Control.MouseFilterEnum.Ignore, Name = "Act1Dawn" };
        _act1Dawn.SetAnchorsPreset(Control.LayoutPreset.FullRect);
        layer.AddChild(_act1Dawn);
        _act1DawnCaption = MenuTheme.Label(Lang.T("Morning").ToUpperInvariant(), 64, MenuTheme.Bright, HorizontalAlignment.Center);
        _act1DawnCaption.SetAnchorsPreset(Control.LayoutPreset.FullRect);
        _act1DawnCaption.VerticalAlignment = VerticalAlignment.Center;
        _act1DawnCaption.Modulate = new Color(1, 1, 1, 0);
        _act1DawnCaption.MouseFilter = Control.MouseFilterEnum.Ignore;
        layer.AddChild(_act1DawnCaption);
        AddChild(layer);
    }

    /// <summary>The cue "morning": in the black the night is over (the sim has set the day); its caption comes, then the black lifts.</summary>
    private void Act1Morning()
    {
        if (_act1Dawn is null)
        {
            Act1Dawn();
            _act1DawnAt = _runTime - DawnFade;
        }
        _act1MorningAt = _runTime;
        GD.Print($"act 1: the morning at {_runTime:0.0}");
    }

    private void FollowAct1Dawn()
    {
        if (_act1Dawn is not { } black || _act1DawnCaption is not { } caption)
            return;
        if (_act1MorningAt < 0)
        {
            black.Color = new Color(0, 0, 0, (float)Mathf.Clamp((_runTime - _act1DawnAt) / DawnFade, 0, 1));
            return;
        }
        var since = _runTime - _act1MorningAt;
        if (since >= MorningHold + MorningLift)
        {
            black.GetParent().QueueFree();
            (_act1Dawn, _act1DawnCaption) = (null, null);
            return;
        }
        black.Color = new Color(0, 0, 0, since < MorningHold ? 1 : 1 - (float)((since - MorningHold) / MorningLift));
        // The caption comes up out of the black and goes before it lifts.
        var shown = since < 0.7 ? since / 0.7 : since < MorningHold - 0.4 ? 1 : 1 - (since - (MorningHold - 0.4)) / 0.8;
        caption.Modulate = new Color(1, 1, 1, (float)Mathf.Clamp(shown, 0, 1));
    }

    // ---- the graveyard --------------------------------------------------------------------------------------------

    /// <summary>
    /// An old machine lying dead where the map sets <c>relic@&lt;kind&gt;</c> (grunt, grunt_quad, grunt_wheels, walker,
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
    /// its gun), the four-eyed one on tracks (grunt_quad) and on wheels (grunt_wheels), the tall walker knelt down and
    /// slumped (walker, at <see cref="WalkerRelicScale"/>); and the original's Grunt 2, Dozer, Behemoth and Geo Locator.
    /// </summary>
    private Node3D? OldMachine(string kind)
    {
        var race = Look(Player);
        var rig = kind switch
        {
            "grunt" => HeroRig.Compose(_assets, race, Act1.OldChassis, [null, null, null]),
            "grunt_quad" => _assets.RigFor("AGGRESSOR_1_GRUNT_PROTO_QUAD", race),
            "grunt_wheels" => _assets.RigFor("AGGRESSOR_1_GRUNT_PROTO_WHEELS", race),
            "walker" => _assets.RigFor("AGGRESSOR_5_NINJA_PROTO_FALLEN", race),
            "grunt2" => HeroRig.Compose(_assets, race, "grunt2", [null, null, null]),
            "dozer" => _assets.RigFor("CONSTRUCTOR_1_DOZER", race),
            "behemoth" => _assets.RigFor("CONSTRUCTOR_4_BEHEMOTH", race),
            "locator" => _assets.RigFor("GEO_LOCATOR_1", race),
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
            // The gun lies on the ground beside its wreck, not on a heap (WreckGun lays it on top of the heap it is given).
            var ground = new Node3D();
            foreach (var wreck in Act1.GraveWrecks)
            {
                if (GraveFind("grunt", wreck.At, 0.5f) is not { } body)
                    continue;
                _graveFinds[wreck.Name] = body;
                if (wreck.Bolter && !Taken(wreck.Name, wreck.Kept)
                    && WreckGun(StoryWaveKind.Bolter, Look(Player), wreck.At + new NVector2(1.2f, 0.8f), (int)(wreck.At.X * 31 + wreck.At.Y), ground) is { } gun)
                {
                    Weathered(gun);
                    AddChild(gun);
                    _graveGuns[wreck.Name] = gun;
                }
            }
            ground.Free();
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
        foreach (var wreck in Act1.GraveWrecks)
        {
            if (Taken(wreck.Name, wreck.Kept) && _graveGuns.Remove(wreck.Name, out var gun))
                StripWreckGun(gun);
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
            case ["dawn"]:
                Act1Dawn();
                return true;
            case ["morning"]:
                Act1Morning();
                return true;
            case ["spot", var name] when Act1.IsGraveSpot(name):
                // Torn loose, or the old Locator's casing opened: sparks where the find was.
                _effects.SparkShower(at + Vector3.Up * 0.8f, Vector3.Up, name == Act1.FragmentSpot ? 10 : 28);
                return true;
            case ["kept", var find]:
                if (find.StartsWith("lore:", StringComparison.Ordinal))
                    StoryAudio.Play("console_chirp", at);
                else
                {
                    StoryAudio.Play("strip_snap", at);
                    StoryAudio.Play("clamp_release", at);
                }
                // The host keeps what was found at once, not only at a checkpoint (as the prologue's stash does).
                if (World.Story is { } story && Me == story.Locator && !Watching)
                {
                    var progress = StoryProgress.Load();
                    if (progress.AddSalvaged(find))
                        progress.Save();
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
                    _ => "The wreck",
                }), MenuTheme.Glow, 3.5f);
                return true;
        }
        return false;
    }
}
