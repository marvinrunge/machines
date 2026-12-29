using Godot;
using Machines.Sim.World;
using NVector3 = System.Numerics.Vector3;

namespace Machines.Game;

// The hero's third-person view (Wired, battles and the first person of every other match, skirmish included, with the
// Modern layout): the camera stands behind and above the hero on the line of the view's heading through its pivot
// (ChaseCamera), so the mouse turns the view, the gun follows at its own rate and the keys drive the hull, exactly as from
// the faceplate; only the picture is taken from further back. In a run its key (F by default) or the mouse wheel switches
// between the two, elsewhere the wheel alone (F leaves first person there); the choice is kept in the options. Inside a
// building, or with the Classic layout, it is first person. The commands are the same in both views. A story has this view
// only once its hero has found the camera drone, with a key and a choice of its own (Game.StoryDrone.cs).
public partial class Game
{
    // Whether the driver wants the view from behind, which wheel step it stands at, and the arm and pivot height as they
    // are drawn (the arm lengthens slowly and shortens at once, the pivot leaves out a walker's bobbing).
    private bool _chase = GameOptions.ThirdPerson;
    private int _chaseZoom = 1;
    private float _chaseArm = -1, _chasePivotY;
    private int _chaseFor = -1;

    // Where the camera stood this frame and its pivot, for the aim and the marks; null while the view is first person.
    private (Vector3 Camera, Vector3 Pivot, float Arm)? _chaseSpot;

    // The ears stay with the hero, so what is heard is what first person hears.
    private AudioListener3D? _chaseEar;

    /// <summary>
    /// Whether the hero may be seen from behind in this match: not in a story until it lets its hero out of the faceplate
    /// (<see cref="ChaseCamera.Allowed"/>); there the Hero view option, the view's key and the mouse wheel do nothing.
    /// </summary>
    private bool ChaseAllowed => ChaseCamera.Allowed(World.Story);

    /// <summary>
    /// Whether the view may stand behind the driven machine: the Modern layout, whose view looks along a heading of its own
    /// (<see cref="_aimYaw"/>) that the camera stands on the line of; in Wired the view is sighted as well, elsewhere (a
    /// skirmish's first person) the hull or upper body follows that heading as from the faceplate.
    /// </summary>
    private bool ChaseFits => FreeLook && float.IsFinite(_aimYaw);

    /// <summary>
    /// Whether the hero is seen from behind this frame: the match allows it, the driver wants it, the layout fits, and the
    /// hero is out in the open.
    /// </summary>
    private bool ChaseShown => ChaseAllowed && ChaseWanted && ChaseFits && _driven is { Inside: null } machine && ChaseCamera.Allowed(World.Story, machine.Position)
        && _views.TryGetValue(machine.Id, out var view) && view.Floor is null;

    /// <summary>
    /// Whether the driver wants the view from behind: the options' Hero view as last used, and in a story its own choice,
    /// the camera drone's (<see cref="GameOptions.StoryDrone"/>, Game.StoryDrone.cs), so that neither changes the other.
    /// </summary>
    private bool ChaseWanted => World.Story is null ? _chase : GameOptions.StoryDrone;

    /// <summary>The hero's key: from the faceplate to behind and back; with the Classic layout there is no view from behind.</summary>
    private void ToggleChase()
    {
        if (!ChaseFits)
        {
            _hud.Message(Lang.T("Third person needs the Modern layout (Options, Classic F.P. Keys off)"));
            return;
        }
        SetChase(!ChaseWanted);
    }

    /// <summary>For a film of an ability (ArenaDriver's "side"): where the camera stands about the hero, degrees round from its sight, degrees up, metres away.</summary>
    public static (float Turn, float Up, float Away)? FilmFrom { get; set; }

    /// <summary>The film looks at the nearest of its own lanes' towers instead ("tower=1").</summary>
    public static bool FilmTower { get; set; }

    private void SetChase(bool chase)
    {
        if (ChaseWanted == chase)
            return;
        if (World.Story is null)
        {
            _chase = chase;
            GameOptions.ThirdPerson = chase;
        }
        else
        {
            GameOptions.StoryDrone = chase;
            // The drone's hint has done its work (StoryHud.Console).
            _hud.Story?.Heeded(StoryHud.DroneHint);
        }
        _audio.PlayGui("gui/sounds/weapchng.wav");
    }

    /// <summary>
    /// The mouse wheel: out steps the arm longer, from first person into third; in steps it shorter, and past the shortest
    /// into first person, as in a tank game. True if it was taken.
    /// </summary>
    private bool ChaseWheel(InputEventMouseButton wheel)
    {
        if (!ChaseAllowed || !ChaseFits || _towersUp || wheel.ButtonIndex is not (MouseButton.WheelUp or MouseButton.WheelDown))
            return false;
        if (wheel.ButtonIndex == MouseButton.WheelDown)
        {
            if (!ChaseWanted)
            {
                _chaseZoom = 0;
                SetChase(true);
            }
            else
                _chaseZoom = Math.Min(_chaseZoom + 1, ChaseCamera.Zooms.Length - 1);
        }
        else if (ChaseWanted)
        {
            if (_chaseZoom > 0)
                _chaseZoom--;
            else
                SetChase(false);
        }
        return true;
    }

    /// <summary>The pitch the chase camera looks at for the driver's look up and down: a level look is a little downwards from behind.</summary>
    private float ChasePitch => ChaseCamera.Pitch(_lookPitch + ChaseCamera.StartPitch);

    /// <summary>
    /// Puts the camera behind the hero, looking where the driver looks: the arm by the hero's size and the options' distance,
    /// shortened by buildings (as the battle watch camera's, <see cref="Arm"/>) and hills, the camera kept over the ground.
    /// Near enough to stand in the model, the model is left out of the picture.
    /// </summary>
    private void PlaceChaseCamera(Machine machine, ActorView view, double delta)
    {
        if (_chaseFor != machine.Id)
            (_chaseArm, _chaseFor) = (-1, machine.Id);
        var radius = machine.Radius;
        // An arena's machines grow far beyond their tracks: the camera stands back as far as they are high.
        var bulk = World.Growing ? Mathf.Max(radius, view.Bounds.Size.Y * view.Scale.X * 0.6f) : radius;
        var wanted = ChaseCamera.Arm(bulk, GameOptions.ChaseDistance * ChaseCamera.Zooms[_chaseZoom]);
        var pitch = ChasePitch;
        var centre = view.Centre;
        var top = view.Top - centre.Y;
        var fresh = _chaseArm < 0;
        var ahead = ChaseCamera.Ahead(_aimYaw, pitch);
        // The buildings are tested on the ground plan, where the arm is shorter by the pitch.
        var flat = Mathf.Max(0.2f, Mathf.Cos(pitch));
        var ground = HeightField.Current;
        ChaseCamera.Spot Out(float pivotY, float arm)
        {
            var from = new Vector3(view.GlobalPosition.X, pivotY, view.GlobalPosition.Z);
            var walls = Arm(from, new Vector3(-ahead.X, 0, -ahead.Z).Normalized(), arm * flat, pivotY + Mathf.Min(0, -ahead.Y * arm), 0.5f) / flat;
            return ChaseCamera.Place(Of(from), _aimYaw, pitch, arm, Mathf.Min(ChaseCamera.ShortestArm(radius), walls), walls,
                ground is null ? null : (x, z) => ground.At(x, z), ground is null ? null : at => GroundNear(ground, at.X, at.Z));
        }
        // How far the arm comes out from the pivot at its full height; where a wall or hill brings it in, the pivot comes
        // down with it and the arm is tried again from there.
        var spot = Out(centre.Y + ChaseCamera.Lift(wanted, top), wanted);
        if (spot.Arm < wanted - 0.01f)
            spot = Out(centre.Y + ChaseCamera.Lift(spot.Arm, top), wanted);
        // Shorter at once (a wall or hill came between), longer slowly; the pivot follows the arm, leaving out a walker's bobbing.
        _chaseArm = _chaseArm < 0 || spot.Arm < _chaseArm ? spot.Arm : Mathf.Lerp(_chaseArm, spot.Arm, 1 - Mathf.Exp(-4 * (float)delta));
        var pivotY = centre.Y + ChaseCamera.Lift(_chaseArm, top);
        _chasePivotY = fresh ? pivotY : Mathf.Lerp(_chasePivotY, pivotY, 1 - Mathf.Exp(-8 * (float)delta));
        var pivot = new Vector3(view.GlobalPosition.X, _chasePivotY, view.GlobalPosition.Z);
        var placed = Out(_chasePivotY, _chaseArm);
        var camera = new Vector3(placed.Camera.X, placed.Camera.Y, placed.Camera.Z);
        _firstPersonCamera.GlobalPosition = camera;
        // Raised over a hill behind a small hero, the camera tips down as far as keeps the hero in the picture.
        _firstPersonCamera.GlobalRotation = new Vector3(ChaseCamera.Tipped(pitch, Of(camera), Of(new Vector3(centre.X, Mathf.Max(centre.Y, view.Top - 1), centre.Z)), _firstPersonCamera.Fov * Mathf.Pi / 180),
            -_aimYaw - Mathf.Pi / 2, 0);
        _firstPersonCamera.Basis *= CameraRig.ShakeAt(camera);
        // With its back to a wall the arm is short: the camera then looks from just over the hero, never out of the wall.
        var inside = World.Growing ? view.Bounds.Grow(0.4f / view.Scale.X).HasPoint(view.ToLocal(camera)) : ChaseCamera.InsideHero(Of(camera), Of(centre), radius);
        _firstPersonCamera.CullMask = inside ? ~ActorView.DrivenLayer & 0xFFFFF : 0xFFFFF;
        _chaseSpot = (camera, pivot, placed.Arm);
        if (FilmFrom is { } film)
        {
            var round = _aimYaw + Mathf.DegToRad(film.Turn);
            var low = Mathf.DegToRad(film.Up);
            var centred = FilmTower && World.Arena?.Buildings.FirstOrDefault(b => b.Kind == Machines.Sim.Survival.ArenaKind.Tower && b.Building.Owner == machine.Owner) is { } tower
                && _views.TryGetValue(tower.Building.Id, out var standing) ? standing.Centre : view.Centre;
            _firstPersonCamera.GlobalPosition = centred + new Vector3(MathF.Cos(round) * MathF.Cos(low), MathF.Sin(low), MathF.Sin(round) * MathF.Cos(low)) * film.Away;
            _firstPersonCamera.LookAt(centred, Vector3.Up);
            _firstPersonCamera.CullMask = 0xFFFFF;
        }
        // The cabin's hum is a sound from inside; from behind the engine is heard instead.
        view.LeaveCabinSound();
        // The ears at the faceplate, facing where the view looks.
        if (_chaseEar is null)
        {
            _chaseEar = new AudioListener3D { Name = "ChaseEar" };
            AddChild(_chaseEar);
        }
        _chaseEar.GlobalTransform = new Transform3D(_firstPersonCamera.GlobalBasis, view.Eye);
        if (!_chaseEar.IsCurrent())
            _chaseEar.MakeCurrent();
    }

    /// <summary>Back to the faceplate's picture: the hero out of it, the ears back with the camera.</summary>
    private void DropChaseCamera()
    {
        _chaseSpot = null;
        _firstPersonCamera.CullMask = ~ActorView.DrivenLayer & 0xFFFFF;
        if (_watched is null)
            GroundBlast.Onlooker = false;
        if (_chaseEar is not null && _chaseEar.IsCurrent())
            _chaseEar.ClearCurrent();
    }

    private static NVector3 Of(Vector3 v) => new(v.X, v.Y, v.Z);

    /// <summary>
    /// The highest ground under the camera and a metre round it, where its picture would cut into the ground (the battle
    /// watch camera's three metres would lift it high above a hero at the foot of a slope, the hero below the picture).
    /// </summary>
    private static float GroundNear(HeightField ground, float x, float z)
    {
        var most = ground.At(x, z);
        for (var k = 0; k < 4; k++)
            most = Mathf.Max(most, ground.At(x + Mathf.Cos(k * Mathf.Pi / 2), z + Mathf.Sin(k * Mathf.Pi / 2)));
        return most;
    }

    /// <summary>
    /// How far along a line of sight from the camera the aim begins: from behind, past the hero's pivot, so that the ground
    /// or a machine between the camera and the hero is never aimed at; from the faceplate at once.
    /// </summary>
    private float AimSkip(Vector3 from, Vector3 direction) =>
        _chaseSpot is { } spot ? ChaseCamera.AimFrom(Of(from), Of(direction), Of(spot.Pivot)) : 0;
}
