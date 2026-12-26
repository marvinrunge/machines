using Godot;
using Machines.Import.Model;
using Machines.Sim.Combat;

namespace Machines.Game;

// The remake's own machines one after the other, walking on the desert (MACHINES_CINEMATIC=parade, on the gorilla film's map,
// far from its armies): models alone, not machines of the world, as heroes are the only ones to wear most of these.
public partial class Cinematic
{
    /// <summary>The model of a hero's chassis with weapons by <see cref="Mounting"/>, in a race's paint.</summary>
    public Func<string, string?[], Race, RigView?>? Heroes { get; init; }

    /// <summary>One of the parade: its take, where it starts, seen from the parade's middle, which way it faces (degrees) and its pace.</summary>
    private sealed record Star(int Take, string Chassis, string?[] Weapons, float X, float Y, float Facing, float Pace, Race Race = Race.Red)
    {
        public RigView? View { get; set; }
        /// <summary>Half as large as it is across, and its middle's height over the ground.</summary>
        public float Size { get; set; } = 6;
        public float Middle { get; set; } = 4;
    }

    private List<Star> _stars = [];

    // Level sand between the bases.
    private const float ParadeX = 800, ParadeY = 690;

    /// <summary>
    /// Footage of the machines that came last: the Imperator, the Manta, the Bumblebee, the Titan and the old walker, each in a
    /// take of its own, then all of them with Wired's others in a wedge coming at the camera, and along its ranks.
    /// </summary>
    private Shot[] Parade(int pass)
    {
        string?[] none = [null, null, null];
        string?[] imperator = ["PLASMA_CANNON2", "PULSE_CANNON", null, "MULTI_LAUNCHER3", "MULTI_LAUNCHER3", "AUTO_CANNON"];
        string?[] manta = ["PLASMA_CANNON2", "PLASMA_CANNON2", null, "MULTI_LAUNCHER3", "MULTI_LAUNCHER3", "PULSE_RIFLE"];
        string?[] bee = ["PLASMA_CANNON1", "PLASMA_CANNON1", "HEAVY_BOLTER2", "MULTI_LAUNCHER3", "MULTI_LAUNCHER3", "AUTO_CANNON"];
        string?[] titan = [null, null, "MULTI_LAUNCHER3"];
        string?[] walker = ["MULTI_LAUNCHER5", null, "WALKER_PUNCH"];
        _stars =
        [
            new(0, "commander7", imperator, -14, 0, 0, 5),
            new(1, "manta7", manta, -14, 0, 0, 7),
            new(2, "boss4", bee, -16, 0, 0, 8),
            new(3, "titan6", titan, -14, 0, 0, 4),
            new(4, "walker_proto", walker, -14, 0, 0, 5),
        ];
        // Pictures of each from nearby.
        if (pass == 2)
            _stars =
            [
                .. new (string Chassis, string?[] Weapons)[]
                {
                    ("commander7", imperator), ("manta7", manta), ("boss4", bee), ("walker_proto", walker),
                    ("gorilla5", ["MULTI_LAUNCHER7", "MULTI_LAUNCHER7", "GORILLA_PUNCH"]), ("titan6", titan),
                    ("reaper4", ["AUTO_CANNON", "PLASMA_RIFLE", null]), ("reaper5", ["PLASMA_CANNON1", "PLASMA_CANNON1", null]),
                    ("widow6", ["PLASMA_RIFLE", "PLASMA_RIFLE", null]), ("ballista5", ["MULTI_LAUNCHER2", "MULTI_LAUNCHER2", "MULTI_LAUNCHER2"]),
                    ("boss3", ["PULSE_RIFLE", "PULSE_RIFLE", null]), ("commander6", ["PULSE_CANNON", "PULSE_CANNON", null]),
                    ("grunt3", ["HEAVY_BOLTER1", "HEAVY_BOLTER1", null]), ("knight5", ["PLASMA_CANNON2", "PLASMA_CANNON2", "PLASMA_CANNON2"]),
                    ("commander5", ["PULSE_CANNON", "PULSE_CANNON", null]), ("grunt5", ["HEAVY_BOLTER1", "HEAVY_BOLTER1", null]),
                }.Select((s, i) => new Star(i, s.Chassis, s.Weapons, 0, 0, 0, s.Chassis is "reaper4" or "reaper5" or "widow6" ? 0 : 3)),
            ];
        // The wedge, in both of its takes.
        else
        foreach (var take in new[] { 5, 6 })
            _stars.AddRange(
            [
                new(take, "commander7", imperator, 0, 0, 0, 5),
                new(take, "commander6", ["PULSE_CANNON", "PULSE_CANNON", null], -20, -17, 0, 5),
                new(take, "manta7", manta, -20, 18, 0, 5),
                new(take, "walker_proto", walker, -40, -34, 0, 5),
                new(take, "gorilla5", ["MULTI_LAUNCHER7", "MULTI_LAUNCHER7", "GORILLA_PUNCH"], -40, 36, 0, 5),
                new(take, "titan6", titan, -44, 0, 0, 5),
                new(take, "widow6", ["PLASMA_RIFLE", "PLASMA_RIFLE", null], -60, -52, 0, 5),
                new(take, "ballista5", ["MULTI_LAUNCHER2", "MULTI_LAUNCHER2", "MULTI_LAUNCHER2"], -60, 54, 0, 5),
                new(take, "boss4", bee, -64, -20, 0, 5),
                new(take, "boss3", ["PULSE_RIFLE", "PULSE_RIFLE", null], -64, 22, 0, 5),
            ]);
        foreach (var star in _stars)
        {
            star.View = Heroes?.Invoke(star.Chassis, star.Weapons, star.Race);
            if (star.View is not { } view)
            {
                GD.PrintErr($"ERROR cinematic: no model of {star.Chassis}");
                continue;
            }
            AddChild(view);
            view.Animate(0.016f, 0, 0, star.Pace, 0);
            var box = Showroom.Bounds(view);
            (star.Size, star.Middle) = (box.Size.Length() / 2, box.GetCenter().Y);
            view.Visible = false;
            GD.Print($"cinematic: parade {star.Chassis} {star.Size:0.0} m");
        }

        // A machine on its own: the camera low before it, going round to its flank.
        Shot Alone(int take, string name, float from, float to, float up, float reach = 2.35f, float length = 5) => new(name, length, u =>
        {
            var star = _stars.First(s => s.Take == take);
            var at = Parading(star, u * length) + Vector3.Up * star.Middle;
            var way = Mathf.Lerp(from, to, Ease(u));
            var eye = Lift(at + new Vector3(Mathf.Cos(way), 0, Mathf.Sin(way)) * star.Size * reach, Mathf.Max(1.2f, star.Middle + star.Size * up));
            return new Frame(eye, at, 40, eye.DistanceTo(at), 0.8f);
        });
        if (pass == 2)
            return [.. _stars.Select(s => Alone(s.Take, s.Chassis, 0.62f, 0.62f, s.Middle > 9 ? -0.45f : 0.05f, s.Chassis is "walker_proto" or "commander7" or "commander6" or "commander5" or "knight5" ? 2.3f : 1.95f, 1))];
        return
        [
            Alone(0, "imperator", 0.35f, 0.8f, -0.25f),
            Alone(1, "manta", -0.75f, -0.3f, -0.2f),
            Alone(2, "bumblebee", 0.8f, 0.3f, -0.7f),
            Alone(3, "titan", -0.3f, -0.8f, -0.2f),
            Alone(4, "walker", 0.3f, 0.7f, -0.3f),
            new("wedge", 7, u =>
            {
                var eye = Ground(ParadeX + 72 - 6 * u, ParadeY + 10 - 14 * u, Mathf.Lerp(2.5f, 9, Ease(u)));
                return new Frame(eye, Ground(ParadeX - 10 + 20 * u, ParadeY, 8), 44, Blur: 0.5f);
            }),
            new("ranks", 7, u =>
            {
                var middle = Ground(ParadeX - 34 + 35 * u, ParadeY, 7);
                var way = Mathf.Lerp(0.72f, 0.3f, u);
                return new Frame(middle + new Vector3(Mathf.Cos(way) * 105, 13, Mathf.Sin(way) * 105), middle, 44, Blur: 0.4f);
            }),
        ];
    }

    // Where one of the parade is so many seconds into its take.
    private static Vector3 Parading(Star star, float seconds)
    {
        var way = Mathf.DegToRad(star.Facing);
        return Ground(ParadeX + star.X + Mathf.Cos(way) * star.Pace * seconds, ParadeY + star.Y + Mathf.Sin(way) * star.Pace * seconds);
    }

    // Every frame: those of this take walk on, the others are not there.
    private void March(int take, float seconds)
    {
        foreach (var star in _stars)
        {
            if (star.View is not { } view)
                continue;
            view.Visible = star.Take == take;
            if (!view.Visible)
                continue;
            view.Position = Parading(star, seconds);
            view.Rotation = new Vector3(0, -Mathf.DegToRad(star.Facing), 0);
            view.Animate(_step, star.Pace, 0, Mathf.Max(star.Pace, 1), 0);
        }
    }
}
