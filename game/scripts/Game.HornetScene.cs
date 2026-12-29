using Godot;
using Machines.Sim.Combat;
using Machines.Sim.Survival;
using Machines.Sim.World;
using NVector2 = System.Numerics.Vector2;

namespace Machines.Game;

// For automated checks of the Hornet's tilting engines (LocomotionView): MACHINES_WIRED_SCENE=<folder>,hornet has the hero
// wear it, drives it by its keys (setting off, flying on, slowing down, turning on the spot, thrown by its thrusters
// ahead, back and aside, firing) and pictures it from outside, logging how far each engine is tilted.
public partial class Game
{
    private async Task SceneHornet(string folder, WiredRun run)
    {
        var state = run.Heroes[Me];
        run.Countdown = 100_000;
        World.Races[Player].Bmu = 100000;
        _chase = true;
        // MACHINES_WIRED_SCENE_CHASSIS=commander5 (another chassis of WiredCatalogue with a gun at either side): that machine
        // instead, to the end of its flying backwards.
        var chassis = System.Environment.GetEnvironmentVariable("MACHINES_WIRED_SCENE_CHASSIS");
        await WearAllForScene(state, chassis ?? "boss3", chassis is null
            ? [(Mounting.Left, "PLASMA_RIFLE"), (Mounting.Right, "PLASMA_RIFLE"), (Mounting.Top, "HEAVY_BOLTER1")]
            : [(Mounting.Left, "PLASMA_RIFLE"), (Mounting.Right, "PLASMA_RIFLE")]);
        if (World.HeroOf(Me) is not { } hero || _driven is null || World.WiredPod(Me) is not { } pod)
        {
            GD.PrintErr("scene: hornet: no hero to drive");
            return;
        }
        var away = hero.Position - pod.Position;
        away = away.LengthSquared() < 1 ? NVector2.UnitX : NVector2.Normalize(away);
        var watcher = new Camera3D { Fov = 40 };
        // In a view of its own: the guns aim where the game's own camera looks.
        var watched = new SubViewport { World3D = GetViewport().World3D, Size = new Vector2I(1600, 900), Msaa3D = Viewport.Msaa.Msaa4X, RenderTargetUpdateMode = SubViewport.UpdateMode.Always };
        AddChild(watched);
        watched.AddChild(watcher);
        watcher.MakeCurrent();

        async Task Home()
        {
            hero.Position = World.Nav.NearestFreePoint(pod.Position + away * (WiredBalance.PodReach + 45), crossesWater: false) ?? hero.Position;
            hero.Facing = MathF.Atan2(away.Y, away.X);
            (_aimYaw, _lookPitch) = (hero.Facing, 0);
            await Watch(2, Side);
        }

        // Goes along with the hero for a while, seen from (ahead, up, to its right) of how it faced as this began.
        async Task Watch(double seconds, Vector3 from, string? name = null, float ahead = 0)
        {
            var until = World.Time + seconds;
            var yaw = -hero.Facing;
            var (began, at) = (World.Time, hero.Position);
            do
            {
                await ToSignal(GetTree(), SceneTree.SignalName.ProcessFrame);
                if (!_views.TryGetValue(hero.Id, out var view))
                    continue;
                var middle = view.Centre + Low + new Basis(Vector3.Up, yaw) * new Vector3(ahead, 0, 0);
                watcher.GlobalPosition = middle + new Basis(Vector3.Up, yaw) * from;
                watcher.LookAt(middle, Vector3.Up);
            }
            while (World.Time < until);
            if (name is null)
                return;
            await ToSignal(RenderingServer.Singleton, RenderingServer.SignalName.FramePostDraw);
            watched.GetTexture().GetImage().SavePng(System.IO.Path.Combine(folder, name + ".png"));
            var speed = NVector2.Distance(at, hero.Position) / MathF.Max(World.Time - began, 0.01f);
            GD.Print($"scene: hornet: {name}: engines left {Tilted("l_wing"):0.0} right {Tilted("r_wing"):0.0} degrees forward, speed {speed:0.0}, move {World.MoveOf(hero.Id)?.Kind}, time {World.Time:0.00}");
        }

        // How far ahead of the hero and to its left a spot is.
        string Ahead(NVector2 at)
        {
            var (way, to) = (new NVector2(MathF.Cos(hero.Facing), MathF.Sin(hero.Facing)), at - hero.Position);
            return $"{NVector2.Dot(to, way):0.0}/{way.X * to.Y - way.Y * to.X:0.0}";
        }

        float Tilted(string part)
        {
            var rig = _views[hero.Id].FindChildren("*", "", true, false).OfType<RigView>().First();
            var node = rig.Find(part);
            if (node < 0)
                node = rig.Find(part == "l_wing" ? "l_hv" : "r_hv");
            if (node < 0)
                return 0;
            var turned = rig.Rig.Nodes[node].Rest.Basis.Orthonormalized().Inverse() * rig[node].Basis.Orthonormalized();
            return -Mathf.RadToDeg(turned.GetEuler().Z);
        }

        static void Key(KeyMap.Act act, bool down)
        {
            var key = KeyMap.Of(act);
            Input.ParseInputEvent(new InputEventKey { Keycode = key, PhysicalKeycode = key, Pressed = down });
        }

        await Home();
        await Watch(0.5, Side, "0-ruhe");
        Key(KeyMap.Act.Forward, true);
        await Watch(0.3, Side, "1-anfahrt-03");
        await Watch(0.5, Side, "1-anfahrt-08");
        await Watch(2.2, Side, "2-flug-30");
        await Watch(0.1, Quarter, "2-flug-schraeg");
        Key(KeyMap.Act.Forward, false);
        await Watch(0.45, Side, "3-bremsen-045");
        await Watch(1.5, Side, "3-steht");
        await Home();
        Key(KeyMap.Act.Back, true);
        await Watch(0.8, Side, "4-rueckwaerts-08");
        Key(KeyMap.Act.Back, false);
        if (chassis is not null)
            return;
        await Home();
        for (var i = 0; i < 2; i++)
        {
            var side = i == 0 ? 1 : -1;
            var before = hero.Facing;
            _aimYaw = Mathf.Wrap(hero.Facing + side * 2.6f, -MathF.PI, MathF.PI);
            await Watch(0.5, Quarter, i == 0 ? "5-drehen-plus" : "5-drehen-minus");
            await Watch(2.5, Quarter);
            GD.Print($"scene: hornet: turned {Mathf.RadToDeg(Mathf.AngleDifference(before, hero.Facing)):0} degrees");
        }
        await Home();
        Key(KeyMap.Act.Dash, true);
        await Watch(0.25, Side, "6-schub-vor-025");
        Key(KeyMap.Act.Dash, false);
        await Watch(1.5, Side, "6-schub-danach");
        await Watch(9, Side);
        await Home();
        Key(KeyMap.Act.Forward, true);
        await Watch(3, Side);
        Key(KeyMap.Act.Dash, true);
        await Watch(0.25, Side, "7-schub-im-flug-025");
        Key(KeyMap.Act.Dash, false);
        await Watch(1.5, Side, "7-schub-im-flug-danach");
        Key(KeyMap.Act.Forward, false);
        await Watch(9, Side);
        await Home();
        Key(KeyMap.Act.Back, true);
        await Watch(0.05, Side);
        Key(KeyMap.Act.Dash, true);
        await Watch(0.35, Side, "8-schub-zurueck-035");
        Key(KeyMap.Act.Dash, false);
        Key(KeyMap.Act.Back, false);

        await Home();
        _turretLogs = true;
        var foe = TurretFoe(run.Enemy, hero, hero.Facing, 30);
        await Watch(0.5, Side);
        foreach (var (button, name) in new[] { (MouseButton.Left, "links"), (MouseButton.Right, "rechts"), (MouseButton.Middle, "mitte") })
        {
            await ChaseSightOn(foe);
            Press(button, true);
            for (var i = 0; i < 24; i++)
                {
                await Watch(0.01, Side, $"9-schuss-{name}-{i:00}", ahead: 11);
                foreach (var shot in World.Projectiles.Where(p => p.Shooter == hero.Id))
                    GD.Print($"scene: hornet: shot {shot.Id} {shot.Mounting} from {Ahead(shot.Start)} height {shot.StartHeight:0.0}, aimed at {Ahead(shot.Aim)} height {shot.AimHeight:0.0}, foe at {Ahead(foe.Position)}");
            }
            Press(button, false);
            await Watch(1.5, Side, ahead: 11);
        }
        _turretLogs = false;
        foe.HitPoints = 0;
    }

    private static readonly Vector3 Side = new(0, 0, 32), Quarter = new(20, 7, 25), Low = Vector3.Down * 4;
}
