using Godot;

namespace Machines.Game;

/// <summary>
/// The pictures the game's own art is made of, each on a see-through background: MACHINES_STUDIO_POSTER=start,icon beside
/// MACHINES_STUDIO=&lt;out folder&gt;. <c>start</c> is the HD Reaper with both its auto cannons from low in front, lit by a fire behind it
/// (start-machine.png), the same with the guns firing (start-firing.png) and where their muzzles are in the picture (start.txt), for
/// tools/icon/make-start-picture.py, and the three pictures of the start's moving machine (<see cref="StartPicture"/>): reaper.webp,
/// reaper_firing.webp and guns.webp, its barrels in each place of their turn, which go to game/assets/start; <c>icon</c> is an eye box with two angry eyes and its antennas (icon-eyes.png), for
/// tools/icon/make-icon.py. MACHINES_STUDIO_POSTER_MODEL=&lt;id&gt; takes another machine, MACHINES_STUDIO_POSTER_VIEW=&lt;azimuth&gt;,&lt;elevation&gt;
/// another view.
/// </summary>
public partial class Studio
{
    private async Task Posters(string output, string wanted)
    {
        Directory.CreateDirectory(output);
        _assets = new ClassicAssets(Paths.Root, ModelLook.Hd);
        foreach (var name in wanted.Split(',', StringSplitOptions.TrimEntries | StringSplitOptions.RemoveEmptyEntries))
        {
            var start = name == "start";
            var id = System.Environment.GetEnvironmentVariable("MACHINES_STUDIO_POSTER_MODEL") is { Length: > 0 } asked ? asked
                : start ? "AGGRESSOR_3_ASSASSIN_LR_AUTO_CANNON_X2" : "AGGRESSOR_3_GRUNT_LR_HEAVY_BOLTER1_X2";
            if (Build(new Export(id, name, 0, null)) is not { } unit)
                throw new InvalidOperationException($"no rig for {id}");
            unit.View.Visible = true;
            Show(unit, i => start || unit.Face.Contains(i));
            var view = (System.Environment.GetEnvironmentVariable("MACHINES_STUDIO_POSTER_VIEW") ?? (start ? "24,-4" : "24,10")).Split(',')
                .Select(v => Mathf.DegToRad(float.Parse(v, System.Globalization.CultureInfo.InvariantCulture))).ToArray();
            var towards = Towards(view[0], view[1]);
            var points = Points(unit, i => start || unit.Face.Contains(i));
            var middle = (points.Aggregate((a, b) => a.Min(b)) + points.Aggregate((a, b) => a.Max(b))) / 2;
            var size = points.Max(p => p.DistanceTo(middle));
            _camera.Fov = start ? 30 : 18;
            _camera.Transform = new Transform3D(Basis.LookingAt(-towards, Vector3.Up), middle + towards * size * 1.06f / Mathf.Sin(Mathf.DegToRad(_camera.Fov / 2)));

            if (start)
            {
                foreach (var light in _viewport.GetChildren().OfType<DirectionalLight3D>())
                    light.QueueFree();
                _look.AmbientLightEnergy = 0.10f;
                _look.ReflectedLightSource = Godot.Environment.ReflectionSource.Disabled;
                // The fire behind its right shoulder, its glow from the other side, and a little cold light before it.
                foreach (var (azimuth, elevation, energy, colour) in new[]
                         {
                             (-128f, 24f, 5.5f, new Color(1, 0.5f, 0.16f)), (150f, 30f, 2.6f, new Color(1, 0.36f, 0.1f)),
                             (62f, 34f, 0.75f, new Color(0.75f, 0.85f, 1)), (-40f, 8f, 0.9f, new Color(1, 0.62f, 0.32f)),
                         })
                {
                    var light = Light(Mathf.DegToRad(azimuth), Mathf.DegToRad(elevation), energy, elevation > 20);
                    light.LightColor = colour;
                    _viewport.AddChild(light);
                }
            }
            var picture = start ? new Vector2I(2560, 1440) : new Vector2I(1024, 1024);
            Save(await Shoot(picture), Path.Combine(output, start ? "start-machine.png" : "icon-eyes.png"));
            var guns = Image.CreateEmpty(StartPicture.Guns.Size.X * 2, StartPicture.Guns.Size.Y * StartPicture.Turns, false, Image.Format.Rgba8);
            if (start)
            {
                await MovingMachine(unit, guns, firing: false, output);
                // Back to the picture's own size, which the muzzles are measured in.
                await Shoot(picture);
            }
            if (start)
            {
                var lines = new List<string>();
                foreach (var side in new[] { 'L', 'R' })
                {
                    // The muzzles: the foremost of the weapon's corners, their middle.
                    var gun = Points(unit, i => unit.Weapon.TryGetValue(i, out var mount) && mount == side);
                    if (gun.Count == 0)
                        continue;
                    var front = gun.Max(p => p.X);
                    var muzzle = gun.Where(p => p.X > front - 0.08f).ToList();
                    var at = muzzle.Aggregate(Vector3.Zero, (a, b) => a + b) / muzzle.Count;
                    var on = _camera.UnprojectPosition(at);
                    lines.Add(FormattableString.Invariant($"{side} {on.X:0} {on.Y:0}"));
                    _stage.AddChild(new OmniLight3D { Position = at + Vector3.Right * 0.5f, LightColor = new Color(1, 0.72f, 0.3f), LightEnergy = 9, OmniRange = 7 });
                }
                File.WriteAllLines(Path.Combine(output, "start.txt"), lines);
                Save(await Shoot(picture), Path.Combine(output, "start-firing.png"));
                await MovingMachine(unit, guns, firing: true, output);
                guns.SaveWebp(Path.Combine(output, "guns.webp"), true, 0.9f);
            }
            unit.View.QueueFree();
        }
    }

    // How large the machine is in the start picture, and where its picture's corner goes (SCALE and AT of make-start-picture.py).
    private const float StartScale = 1.42f;
    private static readonly Vector2I StartAt = new(560, 390);

    /// <summary>The machine as it stands in the start picture, and its guns' part of it in each place of the barrels' turn, into the sheet.</summary>
    private async Task MovingMachine(Unit unit, Image sheet, bool firing, string output)
    {
        var whole = new Rect2I(StartAt, (Vector2I)StartPicture.Whole);
        for (var turn = 0; turn < StartPicture.Turns; turn++)
        {
            unit.View.TurnBarrels(turn * Mathf.Pi / 3 / StartPicture.Turns);
            var shot = (await Shoot((Vector2I)(StartPicture.Whole * StartScale))).GetRegion(whole);
            shot.Convert(Image.Format.Rgba8);
            if (turn == 0)
                shot.SaveWebp(Path.Combine(output, firing ? "reaper_firing.webp" : "reaper.webp"), true, 0.9f);
            sheet.BlitRect(shot, StartPicture.Guns, new Vector2I(firing ? StartPicture.Guns.Size.X : 0, turn * StartPicture.Guns.Size.Y));
        }
        unit.View.TurnBarrels(0);
    }
}
