using Godot;
using Machines.Sim.Combat;
using Machines.Sim.World;

namespace Machines.Game;

// What the run driver (WiredDriver, MACHINES_WIRED_DRIVE) sees of the match: the view, the sight and the hands, as a player
// sees them on the screen. All of it is read only; the driver plays through the input like anyone else.
public partial class Game
{
    /// <summary>The machine driven in first person, if any.</summary>
    public Machine? Driven => _driven;

    /// <summary>Whether the view waits on the static for a run's new body.</summary>
    public bool HeroDown => _heroDown;

    /// <summary>Where the view looks with the modern keys, radians anticlockwise in the original's axes.</summary>
    public float AimYaw => _aimYaw;

    /// <summary>How far up the view looks, radians.</summary>
    public float LookPitch => _lookPitch;

    /// <summary>Radians the view turns for a pixel the mouse moves.</summary>
    public static float LookStep => LookPerPixel;

    /// <summary>Where the first person camera stands.</summary>
    public Vector3 Eye => _firstPersonCamera.GlobalPosition;

    /// <summary>Whether the hero is seen from behind (Game.Chase.cs).</summary>
    public bool ChaseView => _chaseSpot is not null;

    /// <summary>
    /// The view's heading and look up and down that put the dot in the middle on <paramref name="point"/>, radians as
    /// <see cref="AimYaw"/> and <see cref="LookPitch"/>: from the faceplate straight there; from behind the heading from
    /// the hero (the camera stands on that line) and the pitch from the camera, less the chase camera's own tilt.
    /// </summary>
    public (float Yaw, float Pitch) LookTo(Vector3 point)
    {
        if (_chaseSpot is not { } spot)
        {
            var to = point - Eye;
            return (Mathf.Atan2(to.Z, to.X), Mathf.Atan2(to.Y, new Vector2(to.X, to.Z).Length()));
        }
        var from = point - spot.Pivot;
        var seen = point - spot.Camera;
        return (Mathf.Atan2(from.Z, from.X), Mathf.Atan2(seen.Y, new Vector2(seen.X, seen.Z).Length()) - ChaseCamera.StartPitch);
    }

    /// <summary>The middle of an actor's model as it is shown, if it is shown.</summary>
    public Vector3? CentreOf(int actor) => _views.TryGetValue(actor, out var view) ? view.Centre : null;

    /// <summary>The places for guns of a machine, with the triggers of each.</summary>
    public IReadOnlyList<WeaponDisplay.GunPlace> GunsOf(Machine machine) => GunPlaces(machine);

    /// <summary>Whether the game counts a trigger as held.</summary>
    public bool TriggerDown(Mounting trigger) => _hands.Down(trigger);

    /// <summary>What the crosshair rests on: for a sighted driver the gun sight, where the gun will point.</summary>
    public Crosshair.Sight CrosshairSight => _hud.Crosshair.Aim;

    /// <summary>What lies where the view looks: for a sighted driver what the dot in the middle rests on, else the crosshair's.</summary>
    public Crosshair.Sight DotSight => Sighted ? _dotSight : _hud.Crosshair.Aim;

    /// <summary>Whether the gun is on the sight as foreseen: always for a driver who is not sighted.</summary>
    public bool GunSightOn => !Sighted || _gun.On;

    /// <summary>Where on the screen the gun sight stands.</summary>
    public Vector2 GunSightAt => _hud.Crosshair.At ?? GetViewport().GetVisibleRect().Size / 2;

    /// <summary>The hangar's page while it is open.</summary>
    public HangarPage? HangarShown => !HangarOpen || ProvingOpen ? null : StoryHangarOpen ? _storyHangar!.Page : _hangar!.Page;

    /// <summary>The menu over the match, while it is open.</summary>
    public InGameMenu? MenuShown => _menu is not null && IsInstanceValid(_menu) ? _menu : null;
}
