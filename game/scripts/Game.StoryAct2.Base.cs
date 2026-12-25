using Godot;
using Machines.Sim.Story;
using NVector2 = System.Numerics.Vector2;

namespace Machines.Game;

// Act 2's base at the pod (Machines.Sim.Story.Act2, Act2.Base.cs; section 2, "Brückenkopf"), as the view shows it: the
// fabricator in the pod across from the hangar's console, its light pulsing while it builds; a frame of light on the
// ground at every building place the Locator can order (cyan) or has ordered (amber, pulsing), with a dot over its post
// to be seen from afar; sparks and the welder where the Dozer builds; a mast with its beam for every searchlight that
// stands. The barricades are crates the sim puts down, shown as every artefact it sets down is (ShowPlacedArtefact). And
// the section's cues: what the fabricator builds, a site ordered and built, nightfall, the raid's waves, the pod held.
public partial class Game
{
    private Node3D? _act2Fab;
    private OmniLight3D? _act2FabLight;
    private readonly Dictionary<string, (Node3D Mark, ShaderMaterial Ink)> _act2SiteMarks = [];
    private readonly Dictionary<string, Node3D> _act2Searchlights = [];
    private double _act2WeldAt;

    private static readonly Color SiteOpen = new(0.35f, 0.9f, 1f), SiteOrdered = new(1f, 0.66f, 0.15f), BeamWhite = new(0.86f, 0.93f, 1f);

    /// <summary>Each frame of the base: the fabricator once, then its light, the places' frames, the searchlights that stand, the Dozer's welding.</summary>
    private void FollowAct2Base(StoryRun story)
    {
        _act2Fab ??= Act2Fabricator();
        var t = (float)_runTime;
        var state = story.Base;
        if (_act2FabLight is { } fab)
        {
            var offers = story.Field.Spots.ContainsKey(Act2.DozerSpot) || story.Field.Spots.ContainsKey(Act2.GruntSpot);
            fab.LightEnergy = state.Making is not null ? 1.2f + 1.2f * Mathf.Abs(Mathf.Sin(t * 7)) : offers ? 1.1f : 0.25f;
            fab.LightColor = state.Making is not null ? SiteOrdered : SiteOpen;
        }
        foreach (var site in Act2.Sites)
        {
            var ordered = state.Queue.Contains(site.Name);
            var shown = !Act2.Built(story, site) && (ordered || story.Field.Spots.ContainsKey(site.Spot));
            if (shown)
            {
                if (!_act2SiteMarks.TryGetValue(site.Name, out var mark))
                    _act2SiteMarks[site.Name] = mark = SiteMark(site);
                var colour = ordered ? SiteOrdered : SiteOpen;
                mark.Ink.SetShaderParameter("colour", colour);
                mark.Ink.SetShaderParameter("strength", ordered ? 0.55f + 0.45f * Mathf.Abs(Mathf.Sin(t * 4)) : 0.6f);
            }
            else if (_act2SiteMarks.Remove(site.Name, out var gone))
                gone.Mark.QueueFree();
            if (site.Light && Act2.Built(story, site) && !_act2Searchlights.ContainsKey(site.Name))
                _act2Searchlights[site.Name] = Searchlight(site);
        }
        // Where the Dozer builds: the welder's sparks, now and then.
        if (state.BuildingSince is not null && state.Queue.Count > 0 && Act2.SiteOf(state.Queue[0]) is { } building && _runTime >= _act2WeldAt)
        {
            _act2WeldAt = _runTime + 0.35 + 0.5 * Mathf.Abs(Mathf.Sin(t * 12.9898f));
            var along = new NVector2(Mathf.Cos(Mathf.DegToRad(building.Angle)), Mathf.Sin(Mathf.DegToRad(building.Angle)));
            var at = ActorView.World(building.At + along * (building.Light ? 0 : Act2.CrateStep * Mathf.Sin(t * 1.9f)));
            _effects.SparkShower(at + Vector3.Up * 1.5f, Vector3.Up, 14);
            StoryAudio.Play("revive_weld", at);
        }
    }

    /// <summary>The fabricator: a console of the deck's kit at its place in the pod, with a light that says what it is doing.</summary>
    private Node3D? Act2Fabricator()
    {
        if (Props.Get("core_console") is not { } model)
            return null;
        var console = new Node3D { Name = "Act2Fabricator", Position = ActorView.World(Act2.Fabricator) + Vector3.Up * 0.04f };
        console.AddChild(new MeshInstance3D { Mesh = model.Mesh, Transform = Props.Place(model, Vector3.Zero, 180, Vector3.One) });
        console.AddChild(_act2FabLight = new OmniLight3D
        {
            LightColor = SiteOpen, LightEnergy = 0.25f, OmniRange = 5, ShadowEnabled = false, Position = new Vector3(-0.8f, 1.6f, 0),
        });
        AddChild(console);
        return console;
    }

    /// <summary>
    /// A building place's mark: a frame of light lying on the ground as large as what will stand there (a barricade's three
    /// crates in their line, a searchlight's foot), and over its post a dot that reads from afar.
    /// </summary>
    private (Node3D Mark, ShaderMaterial Ink) SiteMark(Act2.Site site)
    {
        var ink = new ShaderMaterial { Shader = SiteInk.Value };
        var mark = new Node3D { Name = "Site_" + site.Name, Position = ActorView.World(site.At) + Vector3.Up * 0.25f, Rotation = new Vector3(0, -Mathf.DegToRad(site.Angle), 0) };
        var (length, width) = site.Light ? (3f, 3f) : (3 * Act2.CrateStep + 0.4f, 5f);
        void Bar(Vector3 at, Vector3 size) => mark.AddChild(new MeshInstance3D
        {
            Mesh = new BoxMesh { Size = size }, Position = at, MaterialOverride = ink, CastShadow = GeometryInstance3D.ShadowCastingSetting.Off,
        });
        Bar(new Vector3(0, 0, -width / 2), new Vector3(length, 0.12f, 0.22f));
        Bar(new Vector3(0, 0, width / 2), new Vector3(length, 0.12f, 0.22f));
        Bar(new Vector3(-length / 2, 0, 0), new Vector3(0.22f, 0.12f, width));
        Bar(new Vector3(length / 2, 0, 0), new Vector3(0.22f, 0.12f, width));
        // The post, in the mark's turned frame: a thin staff with the dot on it.
        var post = ActorView.World(site.Post) - mark.Position;
        var staff = new Node3D { Position = mark.Basis.Inverse() * post };
        staff.AddChild(new MeshInstance3D
        {
            Mesh = new BoxMesh { Size = new Vector3(0.08f, 2.4f, 0.08f) }, Position = Vector3.Up * 1.2f, MaterialOverride = ink,
            CastShadow = GeometryInstance3D.ShadowCastingSetting.Off,
        });
        staff.AddChild(Glow(SiteOpen, 1.3f, 2.6f));
        mark.AddChild(staff);
        AddChild(mark);
        return (mark, ink);
    }

    private static readonly Lazy<Shader> SiteInk = new(() => new Shader
    {
        Code = """
            shader_type spatial;
            render_mode unshaded, blend_add, depth_draw_never, shadows_disabled, cull_disabled, fog_disabled;
            uniform vec3 colour : source_color = vec3(0.35, 0.9, 1.0);
            uniform float strength = 0.6;
            void fragment() {
                ALBEDO = colour * strength;
            }
            """,
    });

    /// <summary>A searchlight that stands: a mast at its place, its lamp turned on the pool of light it throws out before the pod.</summary>
    private Node3D Searchlight(Act2.Site site)
    {
        const float tall = 9;
        var foot = ActorView.World(site.At);
        var mast = new Node3D { Name = "Searchlight_" + site.Name, Position = foot };
        mast.AddChild(new MeshInstance3D
        {
            Mesh = new CylinderMesh { TopRadius = 0.14f, BottomRadius = 0.26f, Height = tall, RadialSegments = 6 },
            Position = Vector3.Up * tall / 2, MaterialOverride = PoleMaterial.Value,
        });
        mast.AddChild(new MeshInstance3D
        {
            Mesh = new BoxMesh { Size = new Vector3(1.1f, 0.7f, 0.9f) }, Position = Vector3.Up * tall, MaterialOverride = PoleMaterial.Value,
        });
        var lamp = new SpotLight3D
        {
            LightColor = BeamWhite, LightEnergy = 14, SpotRange = Act2.LightThrow + Act2.LightRadius + 20, SpotAngle = 27, SpotAttenuation = 0.6f,
            ShadowEnabled = false, LightVolumetricFogEnergy = 30, Position = Vector3.Up * tall,
        };
        mast.AddChild(lamp);
        mast.AddChild(Glow(BeamWhite, 2.6f, tall));
        AddChild(mast);
        lamp.LookAt(ActorView.World(site.Pool), Vector3.Up);
        return mast;
    }

    /// <summary>The base's cues.</summary>
    private bool StoryCueAct2Base(string[] words, Vector3 at)
    {
        switch (words)
        {
            case ["act2", "base"]:
                GD.Print($"act 2: the base begins at {_runTime:0.0}");
                return true;
            case ["spot", var name] when name is Act2.DozerSpot or Act2.GruntSpot or Act2.WatchSpot || name.StartsWith("site_", StringComparison.Ordinal):
                StoryAudio.Play("hack_click", at);
                return true;
            case ["fab", _]:
                StoryAudio.Play("strip_work", at);
                _hud.Story?.Float(Lang.T("The fabricator is at work"));
                return true;
            case ["dozer", "out"]:
                StoryAudio.Play("mount_clunk", at);
                StoryAudio.Sting("sting_found");
                _hud.Story?.Announce(Lang.T("Built").Caps(), Lang.T("Dozer"), MenuTheme.Glow, 3);
                GD.Print($"act 2: the Dozer rolls out at {_runTime:0.0}");
                return true;
            case ["grunt", "out"]:
                StoryAudio.Play("mount_clunk", at);
                StoryAudio.Play("grunt_reboot_chirp", at);
                _hud.Story?.Announce(Lang.T("Built").Caps(), RecruitName("grunt1"), MenuTheme.Glow, 3);
                return true;
            case ["dozer", "lost"]:
                _hud.Story?.Announce(Lang.T("Dozer lost").Caps(), null, HudInk.Danger, 3);
                return true;
            case ["site", "ordered", _]:
                StoryAudio.Play("hack_connect", at);
                return true;
            case ["site", "building", _]:
                StoryAudio.Play("strip_work", at);
                return true;
            case ["site", "built", var name] when Act2.SiteOf(name) is { } site:
                StoryAudio.Play("mount_clunk", at);
                if (site.Light)
                    StoryAudio.Play("searchlight_servo", at);
                _effects.SparkShower(at + Vector3.Up * 2, Vector3.Up, 26);
                _hud.Story?.Float(site.Light ? Lang.T("Searchlight built") : Lang.T("Barricade built"), MenuTheme.Glow);
                GD.Print($"act 2: {name} built at {_runTime:0.0}");
                return true;
            case ["act2", "dusk"]:
                StoryAudio.Sting("sting_dread");
                _hud.Story?.Announce(Lang.T("Nightfall").Caps(), Lang.T("The camp will come for the stern field"), HudInk.Warning, 4.5f);
                GD.Print($"act 2: the watch kept, night falls at {_runTime:0.0}");
                return true;
            case ["raid", "wave", var wave]:
                StoryAudio.Sting("sting_alarm");
                _hud.Story?.Announce(Lang.T("Raid").Caps(), Lang.T("Wave {0} of {1}", wave, Act2.Raid.Count), HudInk.Danger, 3.5f);
                GD.Print($"act 2: raid wave {wave} at {_runTime:0.0}");
                return true;
            case ["act2", "held"]:
                StoryAudio.Sting("sting_found");
                _hud.Story?.Announce(Lang.T("The pod has held").Caps(), null, MenuTheme.Glow, 4.5f);
                GD.Print($"act 2: the raid beaten off at {_runTime:0.0}");
                return true;
            case ["act2", "morning", "after"]:
                GD.Print($"act 2: the morning after the raid at {_runTime:0.0}");
                return true;
            case ["kept", var find] when find.StartsWith(StoryBase.Kind, StringComparison.Ordinal):
                KeepForStory(find);
                return true;
        }
        return false;
    }
}
