using Godot;
using Machines.Sim.Story;

namespace Machines.Game;

// The camera drone (Machines.Sim.Story.Act1, Act1.Drone.cs; play test 2026-12-12, A1-38, decision E3): third person in the
// story, explained. From act 1's first morning a small flying camera of the ship's lies in the debris before the pod, a red
// lamp blinking on it; the Locator takes it by looking at it and holding Use. From then on the trio's players may see their
// hero from behind and above on the crash planet's open ground: the view is the hero's view of runs and battles
// (Game.Chase.cs: the camera on the line of the look through the hero, so the sight, the guns, using by looking and the
// HUD's marks all stay as they are from the faceplate), let by the story's one switch (StoryMarks.ThirdPerson) and switched
// with a key of the story's own (KeyMap.Act.DroneView) or the mouse wheel. The choice is the story's own
// (GameOptions.StoryDrone), kept in the settings, so a checkpoint started again and the next chapter have it. The night, the
// prologue and the tomb stay in first person, and so does the pod's inside (Act1.DroneFlies).
public partial class Game
{
    // The drone lying in the debris, while its spot is there, and its lamp.
    private Node3D? _storyDrone;
    private OmniLight3D? _storyDroneLight;
    private StandardMaterial3D? _storyDroneLamp;

    /// <summary>How long the lying drone's lamp takes for one blink, and how long of that it is lit, seconds.</summary>
    private const double DroneBlink = 1.6, DroneLit = 0.22;

    /// <summary>
    /// The drone's key: from the faceplate to the drone's view and back. Without the drone it says so on the crash planet
    /// (where there is one to find) and does nothing elsewhere; within the pod the choice is taken, and shows outside.
    /// </summary>
    private void StoryDroneKey()
    {
        if (World.Story is not { } story || Watching)
            return;
        if (!ChaseAllowed)
        {
            if (StoryOptions.OnCrashPlanet(story.Options.Chapter))
                _hud.Message("No camera drone yet");
            return;
        }
        ToggleChase();
        if (ChaseFits && ChaseWanted && World.HeroOf(Me) is { } hero && !Act1.DroneFlies(story, hero.Position))
            _hud.Message("The camera drone waits outside the pod");
    }

    /// <summary>
    /// The drone taken (the director's <c>kept</c> of it): for the Locator's player, who took it, the view goes to it at
    /// once, so what it is for shows; the hint names the key for everybody (the director's "hint drone").
    /// </summary>
    private void StoryDroneTaken()
    {
        if (World.Story is { } story && Me == story.Locator && !Watching && ChaseFits)
            GameOptions.StoryDrone = true;
    }

    /// <summary>
    /// Each frame on the crash planet: the drone lies where its spot is, built of a few plain shapes (a flat body, four
    /// rotor rings, a lens), tipped over in the sand, its red lamp blinking so that it is found; taken, it is gone.
    /// </summary>
    private void FollowStoryDrone(StoryRun story)
    {
        if (!story.Field.Spots.TryGetValue(Act1.DroneSpot, out var spot))
        {
            _storyDrone?.QueueFree();
            (_storyDrone, _storyDroneLight, _storyDroneLamp) = (null, null, null);
            return;
        }
        _storyDrone ??= LyingDrone(spot.At);
        ShowDroneIfAsked(_storyDrone);
        var lit = _runTime % DroneBlink < DroneLit;
        if (_storyDroneLight is { } light)
            light.LightEnergy = lit ? 2.2f : 0;
        if (_storyDroneLamp is { } lamp)
            lamp.EmissionEnergyMultiplier = lit ? 6 : 0.15f;
    }

    // MACHINES_SCREENSHOT_DRONE=<degrees>[,<degrees up>]: for pictures of the drone itself it stands upright half a metre over
    // the sand, and a camera of its own looks at it from 2.2 m, that far round from its front and that far above level.
    private static readonly (float Round, float Up)? DroneShot =
        System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT_DRONE")?.Split(',') is { Length: >= 1 } asked
        && float.TryParse(asked[0], System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out var round)
            ? (round, asked.Length > 1 && float.TryParse(asked[1], System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out var up) ? up : 20f) : null;

    private Camera3D? _droneShotCamera;

    private void ShowDroneIfAsked(Node3D drone)
    {
        if (DroneShot is not { } shot)
            return;
        if (_droneShotCamera is null)
        {
            drone.Transform = new Transform3D(Basis.Identity, drone.Position + Vector3.Up * 0.5f);
            var (round, up) = (Mathf.DegToRad(shot.Round), Mathf.DegToRad(shot.Up));
            _droneShotCamera = new Camera3D { Name = "DroneShot", Fov = 30 };
            AddChild(_droneShotCamera);
            _droneShotCamera.GlobalPosition = drone.GlobalPosition + new Vector3(Mathf.Cos(round) * Mathf.Cos(up), Mathf.Sin(up), Mathf.Sin(round) * Mathf.Cos(up)) * 2.2f;
            _droneShotCamera.LookAt(drone.GlobalPosition);
        }
        _droneShotCamera.MakeCurrent();
    }

    private Node3D LyingDrone(System.Numerics.Vector2 place)
    {
        var at = ActorView.World(place);
        var drone = new Node3D { Name = "CameraDrone" };
        var hull = new StandardMaterial3D { AlbedoColor = new Color(0.2f, 0.21f, 0.23f), Metallic = 0.7f, Roughness = 0.45f };
        var dark = new StandardMaterial3D { AlbedoColor = new Color(0.06f, 0.06f, 0.07f), Metallic = 0.4f, Roughness = 0.3f };
        _storyDroneLamp = new StandardMaterial3D
        {
            AlbedoColor = new Color(0.5f, 0.05f, 0.03f),
            EmissionEnabled = true,
            Emission = new Color(1f, 0.16f, 0.08f),
            EmissionEnergyMultiplier = 0.15f,
        };
        // Its hull (user 2026-12-14: the hull alone, without a camera of its own, and one of the machines' eyes on its bare
        // front plate): the prop drone_hull, Meshy's from the approved sheet, whose fans stand out along z, so its front
        // is +x here as the plain shapes' was; without the prop, those shapes.
        if (Props.Get("drone_hull") is { } built)
        {
            drone.AddChild(new MeshInstance3D { Name = "Hull", Mesh = built.Mesh, Transform = new Transform3D(Basis.Identity, Vector3.Down * 0.3f) * Props.Place(built, Vector3.Zero, 0, Vector3.One) });
            // The eye (user 2026-12-14: "ein einfaches grunt auge an die kamera"): a machine's own eye box (the Dozer's, the one full round eye; MACHINES_DRONE_EYE=<model> tries another), taken from
            // its model, 0.25 m wide, on the hull's front plate.
            if (_assets.RigFor(System.Environment.GetEnvironmentVariable("MACHINES_DRONE_EYE") is { Length: > 0 } other ? other : "CONSTRUCTOR_1_DOZER", Machines.Import.Model.Race.Red) is { } grunt)
            {
                var rig = RigView.Create(grunt);
                if (rig.FaceplateMesh is { Mesh: { } box } plate)
                {
                    var bounds = box.GetAabb();
                    var eye = new MeshInstance3D { Name = "Eye", Mesh = box };
                    for (var surface = 0; surface < box.GetSurfaceCount(); surface++)
                        if (plate.GetSurfaceOverrideMaterial(surface) is { } own)
                            eye.SetSurfaceOverrideMaterial(surface, own);
                    var size = 0.25f / Mathf.Max(Mathf.Max(bounds.Size.X, bounds.Size.Z), 0.01f);
                    // On the bare front plate (the user's choice, 2026-12-14), which is the hull's +z end; a machine looks
                    // along +x in its model, so the box is turned a quarter round.
                    var turned = new Basis(Vector3.Up, -Mathf.Pi / 2).Scaled(Vector3.One * size);
                    eye.Transform = new Transform3D(turned, new Vector3(0, 0.03f, Mathf.Min(built.Size.X, built.Size.Z) / 2 + 0.02f) - turned * bounds.GetCenter());
                    drone.AddChild(eye);
                }
                rig.Free();
            }
        }
        else
        {
            drone.AddChild(new MeshInstance3D { Mesh = new BoxMesh { Size = new Vector3(0.9f, 0.22f, 0.6f), Material = hull } });
            // Four rotor rings on short arms, at its corners.
            foreach (var (x, z) in new[] { (-1, -1), (1, -1), (1, 1), (-1, 1) })
            {
                var corner = new Vector3(x * 0.62f, 0.04f, z * 0.5f);
                drone.AddChild(new MeshInstance3D
                {
                    Mesh = new BoxMesh { Size = new Vector3(0.5f, 0.06f, 0.08f), Material = hull },
                    Transform = new Transform3D(new Basis(Vector3.Up, -Mathf.Atan2(z * 0.5f, x * 0.62f)), corner / 2),
                });
                drone.AddChild(new MeshInstance3D
                {
                    Mesh = new TorusMesh { InnerRadius = 0.2f, OuterRadius = 0.27f, Rings = 16, RingSegments = 6, Material = dark },
                    Position = corner,
                });
            }
            drone.AddChild(new MeshInstance3D
            {
                Mesh = new SphereMesh { Radius = 0.13f, Height = 0.26f, RadialSegments = 12, Rings = 6, Material = dark },
                Position = new Vector3(0.45f, -0.02f, 0),
            });
        }
        // The lamp on its back.
        drone.AddChild(new MeshInstance3D
        {
            Mesh = new SphereMesh { Radius = 0.06f, Height = 0.12f, RadialSegments = 8, Rings = 4, Material = _storyDroneLamp },
            Position = new Vector3(-0.2f, 0.14f, 0),
            // The hull's model has a lamp of its own; the light still blinks there.
            Visible = !Props.Exists("drone_hull"),
        });
        _storyDroneLight = new OmniLight3D
        {
            LightColor = new Color(1f, 0.2f, 0.1f),
            LightEnergy = 0,
            OmniRange = 6,
            ShadowEnabled = false,
            Position = new Vector3(-0.2f, 0.5f, 0),
        };
        drone.AddChild(_storyDroneLight);
        // Tipped over where it fell, half a hand over the sand, leaning as the ground does.
        drone.Transform = new Transform3D(FilmCamera.GroundLean(at) * new Basis(Vector3.Up, 0.9f) * new Basis(Vector3.Right, 0.3f), at + Vector3.Up * 0.3f);
        AddChild(drone);
        return drone;
    }
}
