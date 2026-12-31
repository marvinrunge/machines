using Godot;
using Machines.Sim.Combat;
using Machines.Sim.Survival;
using Machines.Sim.World;
using NVector2 = System.Numerics.Vector2;

namespace Machines.Game;

// For automated checks of the machines at the lines' ends that came last, Imperator, Paladin, Manta, Bumblebee and the rebuilt Phantom:
// MACHINES_WIRED_SCENE=<folder>,newmachines has the hero buy each on the tree, wear small, great and mixed weapons on every
// mount, drive, and fire every gun, seen from the hangar, from outside and through its own eyes, and logs where the shots
// start against the barrels' ends. MACHINES_SCENE_CHASSIS names one or more of them (with +), for shorter runs.
public partial class Game
{
    private static readonly (string Chassis, string Before, (Mounting Mounting, string Weapon)[] Small, (Mounting Mounting, string Weapon)[] Great)[] NewMachines =
    [
        ("commander7", "commander6",
            [(Mounting.Left, "BOLTER"), (Mounting.Right, "FLAME_THROWER2"), (Mounting.Auto1, "BOLTER"), (Mounting.Auto2, "PULSE_RIFLE"), (Mounting.Auto3, "BOLTER")],
            [(Mounting.Left, "PLASMA_CANNON2"), (Mounting.Right, "PULSE_CANNON"), (Mounting.Auto1, "MULTI_LAUNCHER3"), (Mounting.Auto2, "MULTI_LAUNCHER3"), (Mounting.Auto3, "AUTO_CANNON")]),
        ("knight6", "knight5",
            [(Mounting.Left, "MULTI_LAUNCHER4"), (Mounting.Right, "MULTI_LAUNCHER4"), (Mounting.Auto1, "MULTI_LAUNCHER4"), (Mounting.Auto2, "MULTI_LAUNCHER4")],
            [(Mounting.Left, "PLASMA_CANNON2"), (Mounting.Right, "PLASMA_CANNON2"), (Mounting.Auto1, "MULTI_LAUNCHER4"), (Mounting.Auto2, "MULTI_LAUNCHER4")]),
        ("ballista6", "ballista4",
            [(Mounting.Left, "BOLTER"), (Mounting.Right, "HEAVY_BOLTER1")],
            [(Mounting.Left, "MULTI_LAUNCHER8"), (Mounting.Right, "MULTI_LAUNCHER8")]),
        ("manta7", "reaper5",
            [(Mounting.Left, "BOLTER"), (Mounting.Right, "PULSE_RIFLE"), (Mounting.Auto1, "AUTO_CANNON"), (Mounting.Auto2, "PLASMA_RIFLE"), (Mounting.Auto3, "BOLTER")],
            [(Mounting.Left, "PLASMA_CANNON2"), (Mounting.Right, "PLASMA_CANNON2"), (Mounting.Auto1, "MULTI_LAUNCHER3"), (Mounting.Auto2, "MULTI_LAUNCHER3"), (Mounting.Auto3, "PULSE_RIFLE")]),
        ("boss4", "boss3",
            [(Mounting.Left, "BOLTER"), (Mounting.Right, "AUTO_CANNON"), (Mounting.Top, "PULSE_RIFLE"), (Mounting.Auto1, "BOLTER"), (Mounting.Auto2, "PLASMA_RIFLE"), (Mounting.Auto3, "BOLTER")],
            [(Mounting.Left, "PLASMA_CANNON1"), (Mounting.Right, "PLASMA_CANNON1"), (Mounting.Top, "HEAVY_BOLTER2"), (Mounting.Auto1, "MULTI_LAUNCHER3"), (Mounting.Auto2, "MULTI_LAUNCHER3"), (Mounting.Auto3, "AUTO_CANNON")]),
        ("phantom6", "spy5",
            [(Mounting.Left, "BOLTER"), (Mounting.Right, "ELECTRIC_CHARGE")],
            [(Mounting.Left, "PULSE_CANNON"), (Mounting.Right, "PLASMA_CANNON1")]),
    ];

    private async Task SceneNewMachines(string folder, WiredRun run)
    {
        var state = run.Heroes[Me];
        run.Countdown = 100_000;
        run.Wave = 30;
        World.Races[Player].Bmu = 100_000;
        var asked = System.Environment.GetEnvironmentVariable("MACHINES_SCENE_CHASSIS") is { Length: > 0 } names ? names.Split('+') : null;
        var watcher = new Camera3D { Fov = 40 };
        // In a view of its own: the guns aim where the game's own camera looks.
        var watched = new SubViewport { World3D = GetViewport().World3D, Size = new Vector2I(1600, 900), Msaa3D = Viewport.Msaa.Msaa4X, RenderTargetUpdateMode = SubViewport.UpdateMode.Always };
        AddChild(watched);
        watched.AddChild(watcher);
        watcher.MakeCurrent();
        foreach (var (chassis, before, small, great) in NewMachines.Where(m => asked is null || asked.Contains(m.Chassis)))
            await ShowNewMachine(folder, run, state, watched, watcher, chassis, before, small, great);
    }

    private async Task ShowNewMachine(string folder, WiredRun run, WiredState state, SubViewport watched, Camera3D watcher, string chassis, string before,
        (Mounting Mounting, string Weapon)[] small, (Mounting Mounting, string Weapon)[] great)
    {
        var entry = WiredCatalogue.FindChassis(chassis)!;
        GD.Print($"scene: new: {chassis} shows {_assets.ModelFile(HeroDonors.Chassis[chassis], Player)}");
        foreach (var race in new[] { Machines.Import.Model.Race.Red, Machines.Import.Model.Race.Blue, Machines.Import.Model.Race.Green, Machines.Import.Model.Race.Yellow })
            if (_assets.ModelFile(HeroDonors.Chassis[chassis], race) is null)
                GD.PrintErr($"scene: new: {chassis} has no model in {race}");

        // Every weapon on every mount it fits: a rig with the weapon's part under the mount.
        var (fits, bare) = (0, 0);
        foreach (var slot in entry.Slots.Where(s => s.Fixed is null))
            foreach (var weapon in WiredCatalogue.Weapons.Where(w => WiredCatalogue.WhyNotFit(entry, slot.Mounting, w) is null))
            {
                var worn = new string?[entry.Slots.Any(s => s.Mounting.IsAuto()) ? 6 : 3];
                worn[(int)slot.Mounting] = weapon.Id;
                fits++;
                if (HeroRig.Compose(_assets, Player, chassis, worn) is not { } rig || rig.Weapons.Length == 0 && rig.Nodes.Length < 3)
                {
                    bare++;
                    GD.PrintErr($"scene: new: {chassis} {slot.Mounting} {weapon.Id}: no rig");
                }
            }
        GD.Print($"scene: new: {chassis}: {fits} fits of a weapon on a mount composed, {bare} failed");

        // Bought on the tree, by the shop's own command, from the chassis before it.
        OpenHangar();
        await Seconds(0.5);
        foreach (var worn in state.Loadout.Weapons.OfType<WiredItem>().Concat(state.Loadout.Copies.SelectMany(c => c)).ToList())
            await Do(new WiredUnequipCommand(Player, worn.Id));
        await Do(new WiredChassisCommand(Player, state.Add(WiredKind.Chassis, before, 0).Id));
        HangarPage? Page() => _hangar?.FindChildren("*", "", true, false).OfType<HangarPage>().FirstOrDefault();
        Page()?.ShowShelf(HangarShelf.Tree);
        await Seconds(0.8);
        if (Page() is { } tree && tree.Cards.FirstOrDefault(c => c.Good.Item.Catalogue == chassis) is { } card)
        {
            GD.Print($"scene: new: {chassis} on the tree: '{HangarText.Name(chassis)}', price {card.Good.Price}, locked {card.Good.Locked}, card {card.GetGlobalRect()}, effect '{HangarText.ChassisEffect(chassis)}'");
            var at = card.GetGlobalRect().GetCenter();
            GetViewport().PushInput(new InputEventMouseMotion { Position = at, GlobalPosition = at });
            await Seconds(0.8);
        }
        else
            GD.PrintErr($"scene: new: no card of {chassis} on the tree");
        Snap(folder, $"{chassis}-baum");
        var bank = World.Races[Player].Bmu;
        await Do(new WiredBuyCommand(Player, chassis));
        var bought = state.Items.FirstOrDefault(i => i.Kind == WiredKind.Chassis && i.Catalogue == chassis);
        GD.Print($"scene: new: {chassis} bought for {bank - World.Races[Player].Bmu} BMU: {(bought is null ? "NO" : "yes")}");
        if (state.Loadout.Chassis.Catalogue != chassis && bought is not null)
            await Do(new WiredChassisCommand(Player, bought.Id));

        async Task Arm((Mounting Mounting, string Weapon)[] weapons, string name)
        {
            foreach (var worn in state.Loadout.Weapons.OfType<WiredItem>().Concat(state.Loadout.Copies.SelectMany(c => c)).ToList())
                await Do(new WiredUnequipCommand(Player, worn.Id));
            // Not all are on the shop's shelf at once, so they come into the inventory unbought, as in the other scenes.
            foreach (var (mounting, weapon) in weapons)
                await Do(new WiredEquipCommand(Player, state.Add(WiredKind.Weapon, weapon, 0).Id, WiredSlot.Weapon(mounting)));
            GD.Print($"scene: new: {chassis} {name} wears {string.Join(", ", weapons.Select(w => $"{w.Mounting} {state.Loadout.Weapon(w.Mounting)?.Catalogue ?? "NOTHING"}"))}");
            Page()?.ShowShelf(HangarShelf.Weapons);
            await Seconds(1.2);
            Snap(folder, $"{chassis}-hangar-{name}");
        }

        await Arm([], "leer");
        await Arm(small, "klein");
        await Arm(great, "gross");
        CloseHangar();
        await Seconds(0.8);
        if (_driven is null && World.HeroOf(Me) is { } own)
        {
            Select([own.Id]);
            EnterFirstPerson();
        }
        await Seconds(1);
        if (World.HeroOf(Me) is not { } hero || _driven is null || World.WiredPod(Me) is not { } pod)
        {
            GD.PrintErr($"scene: new: {chassis}: no hero to drive");
            return;
        }
        _chase = true;
        var away = hero.Position - pod.Position;
        away = away.LengthSquared() < 1 ? NVector2.UnitX : NVector2.Normalize(away);
        hero.Position = World.Nav.NearestFreePoint(pod.Position + away * (WiredBalance.PodReach + 45), crossesWater: false) ?? hero.Position;
        hero.Facing = MathF.Atan2(away.Y, away.X);
        (_aimYaw, _lookPitch) = (hero.Facing, 0);

        async Task Watch(double seconds, Vector3 from, string? name = null, bool seat = false)
        {
            var until = World.Time + seconds;
            do
            {
                await ToSignal(GetTree(), SceneTree.SignalName.ProcessFrame);
                if (!_views.TryGetValue(hero.Id, out var view))
                    continue;
                var turned = new Basis(Vector3.Up, -hero.Facing);
                watcher.GlobalPosition = view.Centre + turned * from * (chassis == "boss4" ? 1.5f : 1);
                watcher.LookAt(view.Centre, Vector3.Up);
            }
            while (World.Time < until);
            if (name is null)
                return;
            await ToSignal(RenderingServer.Singleton, RenderingServer.SignalName.FramePostDraw);
            watched.GetTexture().GetImage().SavePng(System.IO.Path.Combine(folder, $"{chassis}-{name}.png"));
            if (seat)
                Snap(folder, $"{chassis}-{name}-fahrer");
        }

        static void Key(KeyMap.Act act, bool down)
        {
            var key = KeyMap.Of(act);
            Input.ParseInputEvent(new InputEventKey { Keycode = key, PhysicalKeycode = key, Pressed = down });
        }

        // Driving: up to speed, seen from the side in four steps of the walk.
        var (side, quarter) = (new Vector3(2, 4, 24), new Vector3(20, 9, 15));
        await Watch(1.5, quarter, "ruhe", seat: true);
        Key(KeyMap.Act.Forward, true);
        await Watch(2.5, side);
        for (var step = 0; step < 4; step++)
        {
            var (at, began) = (hero.Position, World.Time);
            await Watch(0.3, side, $"fahrt-{step}", seat: step == 0);
            GD.Print($"scene: new: {chassis} drives at {NVector2.Distance(at, hero.Position) / MathF.Max(World.Time - began, 0.01f):0.00} m/s, its top is {hero.Stats.Speed:0.00}");
        }
        Key(KeyMap.Act.Forward, false);
        await Watch(1.5, quarter);

        // Where each gun's shot starts, against the end of its barrel, in the mount's own axes: ahead, up, to its right.
        var parts = _views[hero.Id].FindChildren("*", "", true, false).OfType<RigView>().First();
        foreach (var gun in hero.Weapons.Concat(hero.AutoGuns.SelectMany(a => a.Weapons)))
        {
            var name = gun.Mounting switch { Mounting.Left => "l_gun", Mounting.Right => "r_gun", Mounting.Top => "gun", _ => HeroDonors.AutoPart(gun.Mounting)! };
            if (parts.PartTransform(name) is not { } mount || _views[hero.Id].Muzzle(gun.Mounting, gun.Spec, 0) is not { } muzzle || parts.Find(name) is not (>= 0 and var root))
            {
                GD.PrintErr($"scene: new: {chassis} {gun.Mounting} {gun.Spec.TypeName} has no muzzle");
                continue;
            }
            var box = new Aabb();
            for (var i = 0; i < parts.Rig.Nodes.Length; i++)
            {
                if (parts.Rig.Nodes[i].Mesh is not { } mesh || !Under(parts.Rig, i, root) || parts.Rig.Nodes[i].Name.EndsWith("_turn"))
                    continue;
                var local = Below(parts, i, root) * mesh.GetAabb();
                box = box.Size == Vector3.Zero ? local : box.Merge(local);
            }
            var from = mount.AffineInverse() * muzzle;
            GD.Print($"scene: new: {chassis} {gun.Mounting} {gun.Spec.TypeName}: shot starts at {from}, barrel ends at {box.End.X:0.00}, weapon {box.Position} to {box.End}, scale {mount.Basis.X.Length():0.00}");
        }

        // Firing: every trigger held at a foe ahead, the automatic guns at two more by themselves.
        _turretLogs = true;
        var foes = new[] { (0f, 34f), (-45f, 30f), (50f, 30f) }.Select(f => TurretFoe(run.Enemy, hero, hero.Facing + f.Item1 * MathF.PI / 180, f.Item2)).ToList();
        await Watch(1.5, quarter);
        SightOn(foes[0]);
        var fired = new Dictionary<int, int>();
        void Count()
        {
            foreach (var shot in World.Events.Where(e => e.Kind == GameEventKind.Fired && e.Actor == hero.Id))
                fired[shot.Gun] = fired.GetValueOrDefault(shot.Gun) + 1;
        }
        Ticked += Count;
        void Trigger(bool down)
        {
            foreach (var button in new[] { MouseButton.Left, MouseButton.Right, MouseButton.Middle })
                Press(button, down);
        }
        for (var eyes = 0; eyes < 2; eyes++)
        {
            _chase = eyes == 0;
            await Watch(1, quarter);
            if (eyes == 1)
                await Watch(0.1, quarter, "ego", seat: true);
            SightOn(foes[0]);
            await Watch(0.3, quarter);
            Trigger(true);
            for (var i = 0; i < 8; i++)
                await Watch(i == 0 ? 0.1 : 0.45, i % 2 == 0 ? quarter : side, $"{(eyes == 0 ? "feuer" : "ego-feuer")}-{i}", seat: true);
            Trigger(false);
            await Watch(2, quarter);
        }
        Ticked -= Count;
        GD.Print($"scene: new: {chassis} shots by gun: {string.Join(", ", hero.Weapons.Concat(hero.AutoGuns.SelectMany(a => a.Weapons)).Select((g, i) => $"{g.Mounting} {g.Spec.TypeName} {fired.GetValueOrDefault(i)}"))}");
        if (chassis == "ballista6")
            await FilmSalvo();
        _turretLogs = false;
        foreach (var foe in foes)
            foe.HitPoints = 0;
        if (chassis == "phantom6")
        {
            await Watch(4.5, quarter, "schatten", seat: true);
            _chase = true;
            await Watch(1, quarter, "schatten-hinten", seat: true);
        }
        _chase = true;
        await Seconds(0.5);
        hero.Position = World.Nav.NearestFreePoint(pod.Position + away * 14, crossesWater: false) ?? hero.Position;
        await Seconds(1);

        // The salvo launcher: beside a rocket, the whole arc from the side, the ring from the driver's seat, and one at a flyer.
        async Task FilmSalvo()
        {
            var ahead = new NVector2(MathF.Cos(hero.Facing), MathF.Sin(hero.Facing));
            var beside = new Vector3(-ahead.Y, 0, ahead.X);
            Vector3 Spot(NVector2 at, float up) => new(at.X, (World.Terrain?.At(at) ?? 0) + up, at.Y);
            foreach (var foe in foes)
                foe.HitPoints = 0;
            _chase = true;
            foreach (var flying in new[] { false, true })
            {
                var name = flying ? "flieger" : "boden";
                var mark = hero.Position + ahead * 70;
                var foe = flying ? World.AddMachine(run.Enemy, mark, "ADMINISTRATOR", "BOSS", 1, "T_WASP_LIGHT_STING") : TurretFoe(run.Enemy, hero, hero.Facing, 70);
                foe.HitPoints = foe.MaxHitPoints;
                await Watch(5, quarter);
                while (hero.Weapons.Any(w => w.Reload > 0))
                    await Watch(0.2, quarter);
                // On the ground two more stand about it, and the sight rests on the ground between them.
                var about = flying ? [] : new[] { -0.17f, 0.17f }.Select(b => TurretFoe(run.Enemy, hero, hero.Facing + b, 74)).ToList();
                await Watch(0.3, quarter);
                SightOn(foe);
                if (!flying)
                {
                    // Lowered well before them, then raised until what the crosshair rests on lies right before their feet.
                    LookBy(-0.25f);
                    await Watch(0.4, quarter);
                    for (var i = 0; i < 400 && NVector2.Distance(SightPoint(hero).Point, hero.Position) < 62; i++)
                    {
                        LookBy(0.002f);
                        await ToSignal(GetTree(), SceneTree.SignalName.ProcessFrame);
                    }
                    GD.Print($"scene: new: the salvo's sight rests {NVector2.Distance(SightPoint(hero).Point, hero.Position):0.0} m off, the foes stand {string.Join(", ", about.Prepend(foe).Select(a => $"{hero.DistanceTo(a):0.0}"))} m off");
                }
                await Watch(0.5, quarter, $"salve-{name}-ziel", seat: true);
                var (hits, seen, began, shots) = (0, new HashSet<int>(), World.Time, 0);
                void Tally() => hits += World.Events.Count(e => e.Kind == GameEventKind.Hit && (e.Actor == foe.Id || about.Any(a => a.Id == e.Actor)) && e.Other == hero.Id);
                Ticked += Tally;
                Trigger(true);
                while (World.Time < began + 6.5f)
                {
                    await ToSignal(GetTree(), SceneTree.SignalName.ProcessFrame);
                    if (World.Time > began + 0.4f)
                        Trigger(false);
                    var due = World.Time - began >= 0.5f * (shots + 1);
                    var rounds = World.Projectiles.Where(p => p.Lofted && p.Shooter == hero.Id).ToList();
                    seen.UnionWith(rounds.Select(r => r.Id));
                    // Every other picture from close beside the first rocket, the rest from far to the side.
                    if (shots % 2 == 1 && rounds.Count > 0)
                    {
                        var at = new Vector3(rounds[0].Position.X, rounds[0].HeightAfter(rounds[0].Travelled), rounds[0].Position.Y);
                        watcher.GlobalPosition = at + beside * 7 + new Vector3(ahead.X, 0.25f, ahead.Y) * 3;
                        watcher.LookAt(at, Vector3.Up);
                    }
                    else
                    {
                        watcher.GlobalPosition = Spot(hero.Position + ahead * 40, 14) + beside * 62;
                        watcher.LookAt(Spot(hero.Position + ahead * 40, 14), Vector3.Up);
                    }
                    if (!due)
                        continue;
                    await ToSignal(RenderingServer.Singleton, RenderingServer.SignalName.FramePostDraw);
                    watched.GetTexture().GetImage().SavePng(System.IO.Path.Combine(folder, $"{chassis}-salve-{name}-{shots}.png"));
                    Snap(folder, $"{chassis}-salve-{name}-{shots}-fahrer");
                    shots++;
                }
                Trigger(false);
                Ticked -= Tally;
                GD.Print($"scene: new: salvo at {name}: {seen.Count} rockets, {hits} hits on the mark, hero {hero.HitPoints}/{hero.MaxHitPoints}");
                foe.HitPoints = 0;
                foreach (var other in about)
                    other.HitPoints = 0;
            }
        }

        static Transform3D Below(RigView view, int part, int root) => part == root ? Transform3D.Identity : Below(view, view.Rig.Nodes[part].Parent, root) * view[part];

        static bool Under(Rig rig, int part, int root)
        {
            for (var p = part; p >= 0; p = rig.Nodes[p].Parent)
                if (p == root)
                    return true;
            return false;
        }
    }
}
