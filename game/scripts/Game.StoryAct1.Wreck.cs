using Godot;
using Machines.Sim.Story;
using NVector2 = System.Numerics.Vector2;

namespace Machines.Game;

// Act 1's radio mast and wreck in the view (Machines.Sim.Story.Act1.Mast and .Wreck): the mast itself is a prop the map sets
// (radio_mast, tools/blender/radio_mast.py); here its cabinet's light while it waits to be hacked. Down in the crater the
// stern field's finds: the Dozer's blueprint in a console thrown out of the stern by the hole the Schlepper crawled into, its
// screen blinking; an electric charge by a crate of the ship's stores; a Grunt 3 lying where its clamp broke. The
// Schlepper's drag marks run from the top of the way down it and over the field into that hole. The guards' searchlights
// shine by day, in the crater's smoke.
public partial class Game
{
    private readonly Dictionary<string, Node3D> _sternFinds = [];
    private readonly Dictionary<string, Node3D> _sternLoose = [];
    private OmniLight3D? _blueprintBlink, _mastBlink;
    private bool _wreckBuilt;

    /// <summary>How strongly the guards' searchlights shine by day (the share of the night's), in the crater's smoke.</summary>
    private const float GuardLampByDay = 0.55f;

    /// <summary>The stern field and the mast's light, once; each frame what was taken goes and the lights blink.</summary>
    private void FollowAct1Wreck(StoryRun story)
    {
        FollowDownloadRing(story);
        if (!_wreckBuilt)
        {
            _wreckBuilt = true;
            _wreckBuiltAt = _runTime;
            // The guards carry searchlights (the sim's StoryWatch), which shine by day as well.
            ActorView.Searchlight = id => World.Story is { } run && Act1.IsGuard(run, id);
            ActorView.DayLamp = id => World.Story is { } run && Act1.IsGuard(run, id) && World.StoryLampOn(id) ? GuardLampByDay : 0;
            BuildSternFinds();
            if (DragMarks() is { } marks)
                AddChild(marks);
            AddChild(_mastBlink = new OmniLight3D
            {
                Name = "MastPanel", LightColor = new Color(0.3f, 1f, 0.6f), LightEnergy = 0, OmniRange = 3, ShadowEnabled = false,
                Position = ActorView.World(Act1.MastTower) + new Vector3(0, 1.4f, 1.2f),
            });
            AddChild(MastFromAfar());
        }
        foreach (var find in Act1.SternFinds)
        {
            if (Taken(find) && _sternLoose.Remove(find.Name, out var loose))
                StripWreckGun(loose);
            // The Grunt 3 stripped of its chassis is of no more use and goes (play test 2026-12-12, A1-42: "soll er
            // verschwinden"): it sinks into the sand; one taken before this match began is not there at all.
            if (Taken(find) && find.Name == SternChassis && _sternFinds.Remove(find.Name, out var stripped))
                SinkAway(stripped, _runTime - _wreckBuiltAt > 1);
        }
        if (_blueprintBlink is { } blueprint)
        {
            if (Taken(Act1.SternFinds[0]))
            {
                blueprint.QueueFree();
                _blueprintBlink = null;
            }
            else
                blueprint.LightEnergy = _runTime % 1.6 < 0.25 ? 2.2f : 0.25f;
        }
        if (_mastBlink is { } mast)
        {
            // The cabinet's panel blinks green while its hack waits, as a terminal of the prologue's did.
            var waiting = story.Hacks.Find(Act1.MastTarget, World.Deck) is not null && !story.Hacks.Done.Contains(Act1.MastTarget);
            mast.LightEnergy = waiting && _runTime % 2 < 0.3 ? 1.4f : 0;
        }

        bool Taken(Act1.SternFind find) => story.Flags.Contains(StoryMarks.Done(find.Name)) || story.Salvage.Contains(find.Kept);
    }

    /// <summary>
    /// The mast as it reads from afar: its lattice's beams are thinner than a pixel beyond a hundred metres or so, so there a
    /// solid tapering shaft in its red and white bands stands in its place (and its pole), drawn only from so far. Its sizes are the prop's (tools/blender/radio_mast.py: legs 2.2 m from the middle at the foot, 0.55 m at
    /// 42 m, the pole to 48 m).
    /// </summary>
    private static MeshInstance3D MastFromAfar()
    {
        var tool = new SurfaceTool();
        tool.Begin(Mesh.PrimitiveType.Triangles);
        void Shaft(float bottom, float top, float below, float above)
        {
            var corners = new[] { new Vector2(1, 1), new Vector2(-1, 1), new Vector2(-1, -1), new Vector2(1, -1) };
            for (var i = 0; i < 4; i++)
            {
                var (a, b) = (corners[i], corners[(i + 1) % 4]);
                var normal = new Vector3(a.X + b.X, 0.1f, a.Y + b.Y).Normalized();
                foreach (var (corner, half, y) in new[] { (a, below, bottom), (b, below, bottom), (b, above, top), (a, below, bottom), (b, above, top), (a, above, top) })
                {
                    tool.SetNormal(normal);
                    tool.AddVertex(new Vector3(corner.X * half, y, corner.Y * half));
                }
            }
        }
        // The lattice reads about half as wide as its legs' spread; the pole as its own thin shaft.
        Shaft(0, 42, 1.2f, 0.35f);
        Shaft(38, 48, 0.18f, 0.12f);
        var at = ActorView.World(Act1.MastTower);
        var shaft = new MeshInstance3D
        {
            Name = "MastFromAfar",
            Mesh = tool.Commit(),
            Position = at,
            MaterialOverride = new ShaderMaterial { Shader = MastBands.Value },
            CastShadow = GeometryInstance3D.ShadowCastingSetting.Off,
            VisibilityRangeBegin = 140,
            VisibilityRangeBeginMargin = 20,
        };
        // Its warning light still blinks on its top: the survivors' net runs through it. A glow through the dust, seen far off.
        shaft.AddChild(new MeshInstance3D
        {
            Name = "MastBeacon",
            Mesh = new QuadMesh { Size = new Vector2(5, 5) },
            Position = new Vector3(0, 47.7f, 0),
            MaterialOverride = new ShaderMaterial { Shader = BeaconGlow.Value },
            CastShadow = GeometryInstance3D.ShadowCastingSetting.Off,
        });
        return shaft;
    }

    /// <summary>The beacon's glow: a red dot facing the camera, its size kept on screen far off, blinking once in two seconds.</summary>
    private static readonly Lazy<Shader> BeaconGlow = new(() => new Shader
    {
        Code = """
            shader_type spatial;
            render_mode unshaded, blend_add, depth_draw_never, fog_disabled, shadows_disabled, cull_disabled;
            void vertex() {
                // A billboard, growing with distance so the dot stays a few pixels across.
                float far = length((MODELVIEW_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz);
                float grow = clamp(far / 250.0, 0.3, 4.0);
                MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0], INV_VIEW_MATRIX[1], INV_VIEW_MATRIX[2], MODEL_MATRIX[3]);
                VERTEX *= grow;
            }
            void fragment() {
                float d = length(UV - vec2(0.5)) * 2.0;
                float on = step(fract(TIME * 0.5), 0.25);
                ALBEDO = vec3(1.0, 0.15, 0.08) * smoothstep(1.0, 0.0, d) * (0.15 + 1.6 * on);
            }
            """,
    });

    /// <summary>The mast's faded red and white bands, seven metres each, by height over its foot.</summary>
    private static readonly Lazy<Shader> MastBands = new(() => new Shader
    {
        Code = """
            shader_type spatial;
            varying float height;
            void vertex() { height = VERTEX.y; }
            void fragment() {
                float band = mod(floor(height / 7.0), 2.0);
                ALBEDO = mix(vec3(0.34, 0.12, 0.08), vec3(0.50, 0.46, 0.38), band);
                ROUGHNESS = 0.9;
            }
            """,
    });

    private const string SternChassis = "stern_chassis";

    private double _wreckBuiltAt;

    /// <summary>How long a stripped wreck takes to sink into the sand, seconds, and how deep it goes before it is gone, metres.</summary>
    private const float SinkSeconds = 3.5f, SinkDepth = 5;

    /// <summary>A wreck with nothing left to take goes: at once, or (seen) sinking into the sand under a low cloud of dust.</summary>
    private void SinkAway(Node3D wreck, bool seen)
    {
        if (!seen)
        {
            wreck.QueueFree();
            return;
        }
        _effects.DustBurst(wreck.GlobalPosition, 9, Sand, 3);
        var sink = wreck.CreateTween();
        sink.TweenProperty(wreck, "position", wreck.Position + Vector3.Down * SinkDepth, SinkSeconds)
            .SetTrans(Tween.TransitionType.Sine).SetEase(Tween.EaseType.In);
        sink.TweenCallback(Callable.From(wreck.QueueFree));
    }

    /// <summary>The stern field's finds, each where its spot is, with what goes when it is taken.</summary>
    private void BuildSternFinds()
    {
        var race = Look(Player);
        foreach (var find in Act1.SternFinds)
        {
            var at = ActorView.World(find.At);
            var turn = find.At.X * 7 % 360;
            switch (find.Name)
            {
                case Act1.BlueprintSpot when Props.Get("core_console") is { } console:
                {
                    // A console of the ship's thrown out of the stern, half sunk and leaning, its screen to the field.
                    var node = new Node3D { Name = "Blueprint", Transform = new Transform3D(new Basis(new Vector3(1, 0, 0.3f).Normalized(), 0.35f), at + Vector3.Down * 0.5f) };
                    node.AddChild(new MeshInstance3D { Mesh = console.Mesh, Transform = Props.Place(console, Vector3.Zero, 0, Vector3.One * 1.1f) });
                    node.AddChild(_blueprintBlink = new OmniLight3D
                    {
                        LightColor = new Color(0.35f, 0.8f, 1f), LightEnergy = 0, OmniRange = 6, ShadowEnabled = false, Position = new Vector3(0, 1.6f, 0.8f),
                    });
                    AddChild(node);
                    _sternFinds[find.Name] = node;
                    break;
                }
                case "stern_charge" when Props.Get("crate_large") is { } crate:
                {
                    var node = new Node3D { Name = "SternCharge", Position = at };
                    node.AddChild(Props.InSand(new MeshInstance3D { Mesh = crate.Mesh, Transform = Props.Place(crate, new Vector3(-1.6f, -0.3f, -1.2f), turn, Vector3.One * 0.8f) }, at.Y));
                    AddChild(node);
                    _sternFinds[find.Name] = node;
                    var ground = new Node3D();
                    if (WreckGun(StoryWaveKind.Zap, Look(Player), find.At + new NVector2(1.0f, 0.6f), (int)find.At.X, ground) is { } gun)
                    {
                        AddChild(gun);
                        _sternLoose[find.Name] = gun;
                    }
                    ground.Free();
                    break;
                }
                case SternChassis when HeroRig.Compose(_assets, race, "grunt3", [null, null, null]) is { } rig:
                {
                    // A Grunt 3 thrown out of its clamp in the crash, lying on its side.
                    var body = RigView.Create(rig);
                    body.Name = "SternGrunt3";
                    body.Transform = new Transform3D(new Basis(new Vector3(0.2f, 0, 1).Normalized(), 0.5f) * new Basis(Vector3.Up, Mathf.DegToRad(turn)),
                        at + Vector3.Down * 0.3f);
                    AddChild(body);
                    _sternFinds[find.Name] = body;
                    break;
                }
            }
        }
    }

    /// <summary>
    /// The Schlepper's drag marks (Act1.DragMarks): two dark furrows where his arms pulled him, a smoother one between them
    /// where his hull slid, laid on the ground every two metres from the top of the way to the hole in the stern.
    /// </summary>
    private static Node3D? DragMarks()
    {
        if (HeightField.Current is not { } ground)
            return null;
        var points = new List<Vector2>();
        var marks = Act1.DragMarks;
        for (var i = 0; i + 1 < marks.Count; i++)
        {
            var (a, b) = (new Vector2(marks[i].X, marks[i].Y), new Vector2(marks[i + 1].X, marks[i + 1].Y));
            var steps = Mathf.Max(1, Mathf.CeilToInt(a.DistanceTo(b) / 2));
            for (var s = 0; s < steps; s++)
                points.Add(a.Lerp(b, s / (float)steps));
        }
        points.Add(new Vector2(marks[^1].X, marks[^1].Y));
        var node = new Node3D { Name = "DragMarks" };
        foreach (var (offset, width, alpha) in new[] { (-1.8f, 1.1f, 0.7f), (1.8f, 1.1f, 0.7f), (0f, 2.6f, 0.35f) })
        {
            var tool = new SurfaceTool();
            tool.Begin(Mesh.PrimitiveType.Triangles);
            for (var i = 0; i + 1 < points.Count; i++)
            {
                Vector3 Edge(int at, float side)
                {
                    var along = (points[Mathf.Min(at + 1, points.Count - 1)] - points[Mathf.Max(at - 1, 0)]).Normalized();
                    // The furrows wander a little, as arms reaching out do.
                    var reach = offset + (offset == 0 ? 0 : 0.5f * Mathf.Sin(at * 0.9f)) * Mathf.Sign(offset) + side * width / 2;
                    var p = points[at] + new Vector2(-along.Y, along.X) * reach;
                    return new Vector3(p.X, ground.At(p.X, p.Y) + 0.07f, p.Y);
                }
                // Two halves across: the edges fade out, the middle is darkest.
                foreach (var (s0, a0, s1, a1) in new[] { (-1f, 0f, 0f, 1f), (0f, 1f, 1f, 0f) })
                {
                    var (p00, p01) = (Edge(i, s0), Edge(i, s1));
                    var (p10, p11) = (Edge(i + 1, s0), Edge(i + 1, s1));
                    foreach (var (p, share) in new[] { (p00, a0), (p10, a0), (p01, a1), (p01, a1), (p10, a0), (p11, a1) })
                    {
                        tool.SetColor(new Color(1, 1, 1, share * alpha));
                        tool.SetNormal(Vector3.Up);
                        tool.AddVertex(p);
                    }
                }
            }
            node.AddChild(new MeshInstance3D { Mesh = tool.Commit(), CastShadow = GeometryInstance3D.ShadowCastingSetting.Off, MaterialOverride = DragMaterial.Value });
        }
        return node;
    }

    /// <summary>The drag marks' material: dark churned sand, its alpha from the vertices' (the furrows' soft edges).</summary>
    private static readonly Lazy<Shader> DragShader = new(() => new Shader
    {
        Code = """
            shader_type spatial;
            render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
            void fragment() {
                ALBEDO = vec3(0.075, 0.052, 0.034);
                ALPHA = COLOR.a;
            }
            """,
    });

    private static readonly Lazy<ShaderMaterial> DragMaterial = new(() => new ShaderMaterial { Shader = DragShader.Value });

    /// <summary>For pictures: MACHINES_HACK_SCRIPT=radio_mast plays the mast's board (Game.Hack); the act's cues of the mast and the wreck.</summary>
    private bool StoryCueAct1Wreck(string[] words, Vector3 at)
    {
        switch (words)
        {
            case ["mast"]:
                // The net's traffic in the HUD: a crackle as the Locator listens in.
                StoryAudio.Play("hud_glitch", at);
                StoryAudio.Play("console_chirp", at);
                return true;
            case ["rim"]:
                StoryAudio.Sting("sting_dread");
                return true;
            case ["spot", var name] when Act1.SternFinds.Any(f => f.Name == name):
                // Taken without a shower of sparks, as the graveyard's finds are (play test 2026-12-12, A1-29).
                return true;
            case ["blueprint", var chassis]:
                StoryAudio.Play("console_chirp", at);
                StoryAudio.Sting("sting_found");
                _hud.Story?.Announce(Lang.T("Blueprint found").Caps(), BlueprintName(chassis), MenuTheme.Glow, 5f);
                GD.Print($"act 1: blueprint {chassis} found at {_runTime:0.0}");
                return true;
            case ["download", "on"]:
                // The download begun at the stern's console: the alarm goes (Act1.Alarm).
                StoryAudio.Sting("sting_alarm");
                StoryAudio.Play("console_chirp", at);
                GD.Print($"act 1: the download begins at {_runTime:0.0}");
                return true;
            case ["wave", var wave]:
                GD.Print($"act 1: {wave} out of the stern at {_runTime:0.0}");
                return true;
        }
        return false;
    }
    /// <summary>A blueprint's name as the HUD and the story page show it (<c>dozer1</c>, <c>factory1</c>, the old chassis').</summary>
    public static string BlueprintName(string id) => id switch
    {
        "dozer1" => Lang.T("Dozer"),
        "factory1" => Lang.T("Factory"),
        _ => HangarText.Name(id),
    };
}
