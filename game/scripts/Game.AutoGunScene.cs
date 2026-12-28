using Godot;
using Machines.Sim.Combat;
using Machines.Sim.Survival;
using Machines.Sim.World;
using NVector2 = System.Numerics.Vector2;

namespace Machines.Game;

// For automated checks of the automatic mounts (GameWorld.AutoGuns.cs): MACHINES_WIRED_SCENE=<folder>,autoguns has the hero
// wear each chassis with automatic mounts in turn, pictures it in the hangar, at rest and in a fight
// it takes no part in itself, from outside and through its driver's eyes, and logs where every gun points.
public partial class Game
{
    private static readonly (string Chassis, (Mounting Mounting, string Weapon)[] Weapons)[] AutoGunRow =
    [
        ("commander7", [(Mounting.Left, "PLASMA_CANNON2"), (Mounting.Right, "PULSE_CANNON"), (Mounting.Auto1, "MULTI_LAUNCHER3"), (Mounting.Auto2, "MULTI_LAUNCHER3"), (Mounting.Auto3, "AUTO_CANNON")]),

        ("manta7", [(Mounting.Left, "PLASMA_CANNON2"), (Mounting.Right, "PLASMA_CANNON2"), (Mounting.Auto1, "MULTI_LAUNCHER3"), (Mounting.Auto2, "MULTI_LAUNCHER3"), (Mounting.Auto3, "PULSE_RIFLE")]),
        ("boss4", [(Mounting.Left, "PLASMA_CANNON1"), (Mounting.Right, "PLASMA_CANNON1"), (Mounting.Top, "HEAVY_BOLTER1"), (Mounting.Auto1, "MULTI_LAUNCHER3"), (Mounting.Auto2, "MULTI_LAUNCHER3"), (Mounting.Auto3, "AUTO_CANNON")]),
    ];

    private async Task SceneAutoGuns(string folder, WiredRun run)
    {
        var state = run.Heroes[Me];
        run.Countdown = 100_000;
        World.Races[Player].Bmu = 100000;
        _chase = true;
        var watcher = new Camera3D { Fov = 40 };
        var watched = new SubViewport { World3D = GetViewport().World3D, Size = new Vector2I(1600, 900), Msaa3D = Viewport.Msaa.Msaa4X, RenderTargetUpdateMode = SubViewport.UpdateMode.Always };
        AddChild(watched);
        watched.AddChild(watcher);
        watcher.MakeCurrent();
        foreach (var (chassis, weapons) in AutoGunRow)
        {
            GD.Print($"scene: autoguns: {chassis} shows {_assets.ModelFile(HeroDonors.Chassis[chassis], Player)}");
            await WearAllForScene(state, chassis, weapons);
            if (World.HeroOf(Me) is not { AutoGuns.Count: > 0 } hero || World.WiredPod(Me) is not { } pod)
            {
                GD.PrintErr($"scene: autoguns: {chassis} has no automatic guns");
                continue;
            }
            // As they were at the pod, where the hangar opens.
            OpenHangar();
            await Seconds(2);
            Snap(folder, $"{chassis}-hangar");
            CloseHangar();
            await Seconds(0.5);

            var away = hero.Position - pod.Position;
            away = away.LengthSquared() < 1 ? NVector2.UnitX : NVector2.Normalize(away);
            hero.Position = World.Nav.NearestFreePoint(pod.Position + away * (WiredBalance.PodReach + 45), crossesWater: false) ?? hero.Position;
            hero.Facing = MathF.Atan2(away.Y, away.X);
            (_aimYaw, _lookPitch) = (hero.Facing, 0);

            // Counted by the shots the simulation reports: WeaponMount.Shots counts rounds that fly alone, none of a cannon's that strike at once.
            var fired = new int[hero.AutoGuns.Count];
            void Count()
            {
                foreach (var shot in World.Events.Where(e => e.Kind == GameEventKind.Fired && e.Actor == hero.Id && e.Gun >= hero.Weapons.Count))
                    fired[hero.AutoGuns.ToList().FindIndex(g => g.Weapons.Contains(hero.GunAt(shot.Gun)!))]++;
            }
            Ticked += Count;

            async Task Watch(double seconds, Vector3 from, string? name = null, Func<bool>? when = null)
            {
                var until = World.Time + seconds;
                do
                {
                    await ToSignal(GetTree(), SceneTree.SignalName.ProcessFrame);
                    if (!_views.TryGetValue(hero.Id, out var view))
                        continue;
                    var turned = new Basis(Vector3.Up, -hero.Facing);
                    // At the height of its guns: one that flies stands well above its place.
                    var gun = hero.AutoGuns[0];
                    var middle = view.GlobalPosition + new Vector3(0, (view.Muzzle(gun.Mounting, gun.Weapons[0].Spec, 0)?.Y ?? 0) - view.GlobalPosition.Y - 1.5f, 0) + turned * new Vector3(3, 0, 0);
                    watcher.GlobalPosition = middle + turned * from;
                    watcher.LookAt(middle, Vector3.Up);
                }
                while (World.Time < until && when?.Invoke() != true);
                if (name is null)
                    return;
                await ToSignal(RenderingServer.Singleton, RenderingServer.SignalName.FramePostDraw);
                watched.GetTexture().GetImage().SavePng(System.IO.Path.Combine(folder, $"{chassis}-{name}.png"));
                Snap(folder, $"{chassis}-{name}-fahrer");
                foreach (var (number, gun) in hero.AutoGuns.Index())
                {
                    var muzzle = _views[hero.Id].Muzzle(gun.Mounting, gun.Weapons[0].Spec, 0) - _views[hero.Id].GlobalPosition;
                    var barrel = new Basis(Vector3.Up, hero.Facing) * (_views[hero.Id].BarrelAxis(gun.Mounting) ?? Vector3.Zero);
                    GD.Print($"scene: autoguns: {chassis} {name} {gun.Mounting} {gun.Weapons[0].Spec.TypeName}: target {gun.Target}, bearing {Mathf.RadToDeg(gun.Bearing):0}, " +
                             $"drawn {Mathf.RadToDeg(MathF.Atan2(barrel.Z, barrel.X) - _views[hero.Id].UpperBodyNow):0}, muzzle {muzzle}, shots {fired[number]}");
                }
            }

            var ahead = new Vector3(24, 9, 15);
            await Watch(1, ahead, "ruhe");
            var foes = new List<Machine>();
            foreach (var (degrees, distance) in new[] { (-50f, 26f), (40f, 24f), (5f, 30f) })
            {
                var bearing = hero.Facing + degrees * MathF.PI / 180;
                var at = hero.Position + new NVector2(MathF.Cos(bearing), MathF.Sin(bearing)) * distance;
                var foe = World.AddMachine(run.Enemy, at, "SPY_LOCATOR", null, 3, null);
                foe.Durability = foe.Durability with { HitPoints = 1_000_000 };
                foes.Add(foe);
            }
            await Watch(1.2, ahead);
            // Each picture as a round of theirs flies: a rocket just off its mount.
            bool Flying() => World.Projectiles.Any(p => p.Shooter == hero.Id && p.Mounting.IsAuto() && NVector2.Distance(p.Position, hero.Position) is > 5 and < 16);
            for (var i = 0; i < 6; i++)
            {
                await Watch(4, new Vector3(-20, 11, i < 3 ? 14 : -14), $"kampf-{i}", Flying);
                await Watch(i == 2 ? 3 : 0.1, ahead);
            }
            await Tap(KeyMap.Act.AutoGuns);
            await Watch(1.5, ahead, "halten");
            await Tap(KeyMap.Act.AutoGuns);
            Ticked -= Count;
            foreach (var foe in foes)
                foe.HitPoints = 0;
            hero.Position = pod.Position + away * 14;
            await Seconds(1);
        }
    }
}
