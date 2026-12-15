using Godot;
using Machines.Sim.Story;
using NVector2 = System.Numerics.Vector2;

namespace Machines.Game;

// Act 1's finale in the view (Machines.Sim.Story.Act1.Finale): the survivors' camp on the crater's floor round the wreck,
// growing with the goals done (Act1.CampStage, from the run's flags alone, so every peer sees the same): at first a few
// work lights and the stores they have saved, then a smelter, then a mine and more lights, then watch towers whose
// searchlights sweep the crater's smoke. The crater lies dark in its gloom, so every light has a glow that reads from the
// rim and the way's top (a few pixels far off, through the smoke as the mast's beacon does) and lights the smoke round it. Nothing of it is in the sim: nobody walks there (the crater's floor is
// closed but for the stern field). The finale's film (kraterrand.cut) shows it whole.
public partial class Game
{
    /// <summary>A piece of the camp: what it is (a story prop, a model of the original's, or a lamp), where, its turn, and from which stage on it stands.</summary>
    private readonly record struct CampPiece(int Stage, string What, float X, float Y, float Turn = 0, float Size = 1);

    /// <summary>
    /// The camp, on the open floor north-east of the stern field and towards the wreck's middle (2340 to 2500 east, 880 to
    /// 1060 north): <c>lamp</c> a work light on a pole, <c>flood</c> a taller one, <c>tower</c> a watch tower (a turret of the
    /// original's on a scaffold) with its searchlight; anything else a story prop or an original's model by its id.
    /// </summary>
    private static readonly CampPiece[] CampPieces =
    [
        // 0: the survivors saved what they could from the stern: stores, a generator, work lights.
        new(0, "lamp", 2392, 1012), new(0, "lamp", 2428, 1030), new(0, "lamp", 2372, 968),
        new(0, "generator", 2398, 1022, 30, 1.6f), new(0, "crate_large", 2410, 1032, 10, 1.8f), new(0, "crate_large", 2416, 1026, 75, 1.8f),
        new(0, "crate_small", 2404, 1036, 40, 2), new(0, "barrel", 2386, 1024, 0, 1.6f), new(0, "barrel", 2388, 1028, 0, 1.6f),
        new(0, "barrel", 2383, 1027, 0, 1.6f), new(0, "crate_large", 2380, 976, 120, 1.8f),
        // 1: a smelter, its furnace glowing, and the way lit to it.
        new(1, "SMELTER_1", 2452, 992, 200), new(1, "lamp", 2448, 1018), new(1, "lamp", 2470, 970), new(1, "flood", 2420, 990),
        new(1, "crate_large", 2470, 1010, 20, 1.8f), new(1, "crate_small", 2476, 1014, 65, 2),
        // 2: a mine sunk into the floor towards the wreck's middle, more stores, more light.
        new(2, "MINE_1", 2412, 922, 160), new(2, "lamp", 2390, 930), new(2, "lamp", 2438, 910), new(2, "flood", 2360, 1000),
        new(2, "crate_large", 2434, 944, 50, 1.8f), new(2, "barrel", 2440, 950, 0, 1.6f), new(2, "barrel", 2444, 948, 0, 1.6f),
        new(2, "lamp", 2496, 960),
        // 3: watch towers at the camp's corners, their searchlights sweeping the smoke.
        new(3, "tower", 2368, 940, 230), new(3, "tower", 2492, 1030, 300), new(3, "tower", 2472, 900, 260), new(3, "tower", 2352, 1040, 250),
        new(3, "flood", 2480, 940), new(3, "lamp", 2400, 960),
    ];

    /// <summary>The camp's middle, metres on the map.</summary>
    private static readonly NVector2 CampMiddle = new(2428, 985);

    private readonly List<(CampPiece Piece, Node3D Node)> _camp = [];
    private readonly List<(SpotLight3D Beam, float Turn, float Phase)> _campBeams = [];
    private readonly List<RigView> _campWorking = [];
    private int _campStage = -1;

    /// <summary>The camp's warm work light, and the towers' cold searchlight.</summary>
    private static readonly Color CampLamp = new(1f, 0.72f, 0.38f), CampBeam = new(0.85f, 0.92f, 1f);

    /// <summary>The camp, once; each frame what stands of it (the goals done), its buildings at work and its searchlights sweeping.</summary>
    private void FollowAct1Camp(StoryRun story)
    {
        if (_camp.Count == 0)
            BuildCamp();
        var stage = Act1.CampStage(story);
        if (stage != _campStage)
        {
            _campStage = stage;
            foreach (var (piece, node) in _camp)
                node.Visible = piece.Stage <= stage;
            GD.Print($"act 1: the survivors' camp at stage {stage} ({_camp.Count(c => c.Piece.Stage <= stage)} pieces)");
        }
        var delta = (float)GetProcessDeltaTime();
        foreach (var building in _campWorking)
            if (building.Visible)
                building.Animate(delta, 0, 0, 0, 0);
        foreach (var (beam, turn, phase) in _campBeams)
        {
            // Each sweeps to and fro across the camp's side it watches, slowly.
            var yaw = turn + 55 * Mathf.Sin((float)_runTime * 0.35f + phase);
            beam.Rotation = new Vector3(Mathf.DegToRad(-14), Mathf.DegToRad(yaw - 90), 0);
        }
    }

    private void BuildCamp()
    {
        var root = new Node3D { Name = "Act1Camp" };
        AddChild(root);
        // The smoke drifts off the camp (it lies upwind of the wreck's fires): the crater's gloom (Effects.Wreck) is thinner
        // over it, so its buildings show in their own light from close by; from the rim it still lies deep in the dark.
        root.AddChild(new FogVolume
        {
            Name = "CampClearing",
            Position = ActorView.World(CampMiddle) + Vector3.Up * 20,
            Size = new Vector3(240, 90, 240),
            Shape = RenderingServer.FogVolumeShape.Ellipsoid,
            Material = new FogMaterial { Density = -0.8f * Effects.GloomDensity, EdgeFade = 0.5f },
        });
        foreach (var piece in CampPieces)
        {
            if (CampNode(piece) is not { } node)
            {
                GD.Print($"act 1: the camp has no {piece.What}");
                continue;
            }
            root.AddChild(node);
            _camp.Add((piece, node));
        }
    }

    /// <summary>A piece of the camp, standing on the ground at its place.</summary>
    private Node3D? CampNode(CampPiece piece)
    {
        var at = ActorView.World(new NVector2(piece.X, piece.Y));
        switch (piece.What)
        {
            case "lamp" or "flood":
            {
                var tall = piece.What == "flood" ? 11f : 6.5f;
                var lamp = new Node3D { Name = "CampLamp", Position = at };
                lamp.AddChild(new MeshInstance3D
                {
                    Mesh = new CylinderMesh { TopRadius = 0.12f, BottomRadius = 0.18f, Height = tall, RadialSegments = 6 },
                    Position = Vector3.Up * tall / 2,
                    MaterialOverride = PoleMaterial.Value,
                });
                lamp.AddChild(new OmniLight3D
                {
                    LightColor = CampLamp, LightEnergy = piece.What == "flood" ? 5 : 3.2f, OmniRange = piece.What == "flood" ? 30 : 18,
                    OmniAttenuation = 1.2f, ShadowEnabled = false, Position = Vector3.Up * (tall - 0.4f), LightVolumetricFogEnergy = 24,
                });
                lamp.AddChild(Glow(CampLamp, piece.What == "flood" ? 3.2f : 2.2f, tall));
                return lamp;
            }
            case "tower":
                return Tower(piece, at);
        }
        if (Props.Get(piece.What) is { } prop)
        {
            var node = new Node3D { Name = "Camp_" + piece.What, Position = at };
            node.AddChild(Props.InSand(new MeshInstance3D
            {
                Mesh = prop.Mesh, Transform = Props.Place(prop, Vector3.Down * Props.SandSink * piece.Size, piece.Turn, Vector3.One * piece.Size),
            }, at.Y));
            // Stores the survivors dragged together still stand a little out of true.
            if (piece.What.StartsWith("crate_", StringComparison.Ordinal) && node.GetChild(0) is MeshInstance3D crate)
                Props.Tip(crate, Vector3.Zero, 2, 7, at);
            return node;
        }
        if (SceneModel(piece.What) is not { } model)
            return null;
        model.Name = "Camp_" + piece.What;
        model.Transform = new Transform3D(new Basis(Vector3.Up, Mathf.DegToRad(90 - piece.Turn)), at);
        if (model is RigView rig)
        {
            rig.Working = true;
            _campWorking.Add(rig);
        }
        // A smelter's furnace and a mine's lamps glow out of the dark.
        var hot = piece.What.StartsWith("SMELTER", StringComparison.Ordinal);
        model.AddChild(new OmniLight3D
        {
            LightColor = hot ? new Color(1f, 0.45f, 0.15f) : CampLamp, LightEnergy = hot ? 6 : 3.5f, OmniRange = hot ? 28 : 22,
            ShadowEnabled = false, Position = Vector3.Up * (hot ? 6 : 8), LightVolumetricFogEnergy = 30,
        });
        model.AddChild(Glow(hot ? new Color(1f, 0.5f, 0.2f) : CampLamp, hot ? 4.5f : 3f, hot ? 9 : 10));
        return model;
    }

    /// <summary>
    /// A watch tower: a scaffold of four legs with a platform, a turret of the original's on it (Missile Emplacement 2), and
    /// a searchlight that sweeps; its lamp glows from afar.
    /// </summary>
    private Node3D Tower(CampPiece piece, Vector3 at)
    {
        const float high = 14;
        var tower = new Node3D { Name = "CampTower", Position = at };
        foreach (var (x, z) in new[] { (-2f, -2f), (2f, -2f), (2f, 2f), (-2f, 2f) })
        {
            tower.AddChild(new MeshInstance3D
            {
                Mesh = new BoxMesh { Size = new Vector3(0.35f, high + 0.6f, 0.35f) },
                Transform = new Transform3D(new Basis(new Vector3(-z, 0, x).Normalized(), 0.06f), new Vector3(x, high / 2, z)),
                MaterialOverride = PoleMaterial.Value,
            });
        }
        foreach (var y in new[] { 4.5f, 9.5f })
            tower.AddChild(new MeshInstance3D { Mesh = new BoxMesh { Size = new Vector3(4.6f, 0.25f, 4.6f) }, Position = Vector3.Up * y, MaterialOverride = PoleMaterial.Value });
        tower.AddChild(new MeshInstance3D { Mesh = new BoxMesh { Size = new Vector3(5.6f, 0.5f, 5.6f) }, Position = Vector3.Up * high, MaterialOverride = PoleMaterial.Value });
        if (SceneModel("MISSILE_EMPLACEMENT_2_TURRET_LR_AUTO_CANNON_X2") is { } turret)
        {
            turret.Transform = new Transform3D(new Basis(Vector3.Up, Mathf.DegToRad(90 - piece.Turn)).Scaled(Vector3.One * 0.6f), Vector3.Up * (high + 0.25f));
            tower.AddChild(turret);
        }
        var beam = new SpotLight3D
        {
            LightColor = CampBeam, LightEnergy = 18, SpotRange = 140, SpotAngle = 8, SpotAttenuation = 0.5f, ShadowEnabled = false,
            LightVolumetricFogEnergy = 60, Position = Vector3.Up * (high + 3.2f),
        };
        tower.AddChild(beam);
        tower.AddChild(Glow(CampBeam, 3.5f, high + 3.2f));
        _campBeams.Add((beam, piece.Turn, piece.X * 0.13f));
        return tower;
    }

    /// <summary>A lamp's glow: a dot facing the camera, its size kept a few pixels far off, so a light reads in the crater's dark.</summary>
    private static MeshInstance3D Glow(Color colour, float size, float high)
    {
        var glow = new MeshInstance3D
        {
            Name = "Glow",
            Mesh = new QuadMesh { Size = new Vector2(size, size) },
            Position = Vector3.Up * high,
            MaterialOverride = CampGlow.Value,
            CastShadow = GeometryInstance3D.ShadowCastingSetting.Off,
        };
        glow.SetInstanceShaderParameter("colour", colour);
        return glow;
    }

    private static readonly Lazy<ShaderMaterial> CampGlow = new(() => new ShaderMaterial
    {
        Shader = new Shader
        {
            Code = """
                shader_type spatial;
                render_mode unshaded, blend_add, depth_draw_never, shadows_disabled, cull_disabled, fog_disabled;
                instance uniform vec3 colour : source_color = vec3(1.0, 0.7, 0.4);
                void vertex() {
                    float far = length((MODELVIEW_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz);
                    float grow = clamp(far / 160.0, 0.5, 3.5);
                    MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0], INV_VIEW_MATRIX[1], INV_VIEW_MATRIX[2], MODEL_MATRIX[3]);
                    VERTEX *= grow;
                }
                void fragment() {
                    float d = length(UV - vec2(0.5)) * 2.0;
                    float core = smoothstep(1.0, 0.0, d);
                    ALBEDO = colour * (core * core * 1.6 + smoothstep(0.25, 0.0, d) * 1.5);
                }
                """,
        },
    });

    private static readonly Lazy<StandardMaterial3D> PoleMaterial = new(() => new StandardMaterial3D
    {
        AlbedoColor = new Color(0.16f, 0.15f, 0.14f), Roughness = 0.8f, Metallic = 0.4f,
    });

    /// <summary>The finale's cues: all three goals done (the rim asked for).</summary>
    private bool StoryCueAct1Finale(string[] words, Vector3 at)
    {
        switch (words)
        {
            case ["finale"]:
                StoryAudio.Sting("sting_dread");
                GD.Print($"act 1: the finale, the rim asked for at {_runTime:0.0}");
                return true;
        }
        return false;
    }
}
