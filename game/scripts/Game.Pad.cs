using Godot;
using Machines.Sim.World;
using NVector2 = System.Numerics.Vector2;

namespace Machines.Game;

// What the gamepad (Gamepad) needs to know of the match, and its right stick turning the driven machine's view.
public partial class Game
{
    // Degrees a second the view turns with the stick right over, sideways and up and down, times the options' speed.
    private const float PadTurn = 190, PadTilt = 110;

    // Over an enemy the view turns slower, so that it can be held there: a stick is no mouse.
    private const float PadOnFoe = 0.55f;

    /// <summary>What the pad works on now.</summary>
    public Gamepad.Place PadPlace =>
        HackShown ? Gamepad.Place.Hack
        : Hidden || ScreenOver || MatchChat.Typing ? Gamepad.Place.Screen
        : InCutscene || FilmingStoryEnd ? Gamepad.Place.Film
        : _driven is not null || _heroDown || _watched is not null ? Gamepad.Place.Drive
        : Gamepad.Place.Ground;

    /// <summary>Which of the pad's layouts counts in this match.</summary>
    public PadMap.Set PadSet => World.Story is not null ? PadMap.Set.Story
        : World.Battle is not null ? PadMap.Set.Battle
        : World.Wired is not null ? PadMap.Set.Run : PadMap.Set.Drive;

    /// <summary>Whether a constructor hero's towers are up.</summary>
    public bool TowersShown => _towersUp;

    /// <summary>For automated checks: where the driven machine stands and looks, and what it holds.</summary>
    public string PadState => _driven is not { } machine ? $"hero down {_heroDown}, hangar {HangarOpen}, menu {MenuShown is not null}"
        : $"machine at {machine.Position.X:0.0},{machine.Position.Y:0.0}, hull {Mathf.RadToDeg(machine.Facing):0}, view {Mathf.RadToDeg(_aimYaw):0} up {Mathf.RadToDeg(_lookPitch):0}, " +
          $"fires {HeldWeapons(machine)}, behind {ChaseShown}, set {PadSet}";


    /// <summary>
    /// Whether the left stick steers the machine by the screen: one that steps sideways (legs, hover, flight), which has no
    /// key on the pad to turn its hull with, so that ahead would be wherever the hull happened to stand (user 2026-12-26).
    /// </summary>
    private bool PadSteers(Machine machine) => (Gamepad.InUse || Strides(machine)) && FreeLook && machine.CanStrafe && float.IsFinite(_aimYaw);

    /// <summary>
    /// Whether the keys steer a machine by the screen as the stick does: Wired's Reapers, whose legs step whichever way they
    /// go (<see cref="RigView.AgileGait"/>). With the mouse look off the keys turn it, as any other.
    /// </summary>
    private bool Strides(Machine machine) => World.Story is null && World.Wired is not null && !GameOptions.ClassicKeys && MouseLooks
        && machine.CanTurnUpperBody && machine.IsType("AGGRESSOR", "ASSASSIN");

    /// <summary>Where the stick points in the world, as long as it is pushed over; zero while it rests.</summary>
    private NVector2 PadPush()
    {
        var ahead = new NVector2(MathF.Cos(_aimYaw), MathF.Sin(_aimYaw));
        // The client shows the world mirrored: left on screen is the simulation's right.
        var push = ahead * ForwardKeys() + new NVector2(ahead.Y, -ahead.X) * (GameOptions.ClassicKeys ? -Gamepad.Move.X : SideKeys());
        return push.LengthSquared() > 1 ? NVector2.Normalize(push) : push;
    }

    /// <summary>
    /// The stick's way as the hull's own, ahead and to the left on screen: the hull as it will stand once the turns on their
    /// way are carried out. Backwards a machine is slower than sideways, so the sideways part gives way until it goes where
    /// the stick points.
    /// </summary>
    private (float Forward, float Strafe) PadWay(Machine machine)
    {
        var push = PadPush();
        var far = push.Length();
        if (far == 0)
            return (0, 0);
        DropDue();
        var facing = machine.Facing + GunPrediction.Turning(_turnsDue, World.Tick, Sighted ? NextDue : long.MinValue);
        var hull = new NVector2(MathF.Cos(facing), MathF.Sin(facing));
        var way = new NVector2(NVector2.Dot(push, hull), NVector2.Dot(push, new NVector2(hull.Y, -hull.X)));
        if (way.X < 0)
            way.X /= World.ReverseShare(machine);
        way *= far / way.Length();
        return (way.X, way.Y);
    }

    /// <summary>The hull of a machine with an upper body turns the way it goes, and stays while the stick rests; its upper body looks on where the view does.</summary>
    private float PadTurnWay(Machine machine)
    {
        var push = PadPush();
        if (push == NVector2.Zero)
            return 0;
        // Legs that step any way go off at once, and the hull comes round under the view meanwhile.
        return FollowTurn(machine, Strides(machine) ? _aimYaw : MathF.Atan2(push.Y, push.X), out _);
    }

    /// <summary>The right stick looks as the mouse does, at a rate rather than by a way.</summary>
    private void LookWithPad(double delta)
    {
        var stick = Gamepad.Look;
        if (stick == Vector2.Zero || _driven is null)
            return;
        var speed = GameOptions.PadSpeed * (_hud.Crosshair.Aim == Crosshair.Sight.Enemy ? PadOnFoe : 1);
        // A mouse's way down looks down; what the options' reversed mouse turns round is not the stick's.
        var down = -stick.Y * (GameOptions.PadInvert ? -1 : 1) * (GameOptions.ReverseMouse ? -1 : 1);
        FirstPersonInput(new InputEventMouseMotion
        {
            Relative = new Vector2(Mathf.DegToRad(PadTurn) * stick.X, Mathf.DegToRad(PadTilt) * down) * (speed * Mathf.Min((float)delta, 0.1f) / LookPerPixel),
        });
    }
}
