using Godot;

namespace Machines.Game;

// The Reapers' gait in a fight (user 2026-12-28: "je nachdem, in welche Richtung man läuft, die Beine dann halt sich so
// bewegen, wie es müsste"). The original's cycle only knows one way, ahead, so a Reaper stepping sideways slid. This one is
// made in code as the story's two are (RigView.Gait.cs) and from the same parts: a foot on the ground stays where it stands
// while the body goes over it, and a lifted one swings to where it will be needed, whichever way that is. Slowly it walks,
// one leg at a time; from a run on it trots, two legs across from each other at a time, with long quick strides as the
// original's bounds are, and the body leans into the way it goes.
public partial class RigView
{
    /// <summary>Whether the legs step whichever way the machine goes, quick enough for a fight (Wired's Reapers). Set once.</summary>
    public bool AgileGait
    {
        get => _gait is { Agile: true };
        set
        {
            if (value == AgileGait || HeavyGait && !value)
                return;
            _gait = value ? Gait.Of(this, light: true) : null;
            if (_gait is { } gait)
                gait.Agile = true;
            else
                foreach (var node in Enumerable.Range(0, Math.Min(_rig.Nodes.Length, _nodes.Length)))
                    _nodes[node].Transform = _rig.Nodes[node].Rest;
        }
    }

    private sealed partial class Gait
    {
        /// <summary>The gait of a fight.</summary>
        public bool Agile { get; set; }

        // Lengths are shares of the hip's height. How far a foot goes from its place at most, and how high it is lifted walking
        // and trotting; the paces (hip heights a second) between which the walk turns into the trot; the share of the cycle a
        // foot is in the air in each; and how long a cycle may take.
        private const float Furthest = 0.7f, WalkLift = 0.2f, TrotLift = 0.3f, WalkPace = 1.2f, TrotPace = 3.2f,
            WalkSwing = 0.23f, TrotSwing = 0.56f, Quickest = 0.34f, Longest = 0.95f;

        // How far the body leans with its pace and with a change of it (radians), and how far it sinks and bobs in a trot.
        private const float PaceLean = 0.07f, PushLean = 0.012f, MostLean = 0.16f, Crouch = 0.05f, Bob = 0.022f;

        private Vector3 _slow, _tilt;
        private float _trot;

        private void StepAgile(float delta, float speed, float sideways, float turnRate)
        {
            if (delta <= 0)
                return;
            var scale = _view.IsInsideTree() ? Mathf.Max(0.01f, _view.GlobalBasis.Scale.X) : 1;
            var now = new Vector3(speed, 0, sideways) / scale;
            // What the next steps are planned by is smoothed; the feet on the ground move by what the body truly did, so they do not skate.
            _velocity = _velocity.Lerp(now, 1 - Mathf.Exp(-delta * 14));
            _slow = _slow.Lerp(now, 1 - Mathf.Exp(-delta * 4));
            _turn = Mathf.Lerp(_turn, turnRate, 1 - Mathf.Exp(-delta * 10));

            var reach = _legs[0].Home with { Y = 0 };
            var pace = _velocity.Length() + Mathf.Abs(_turn) * reach.Length();
            _trot = Mathf.Lerp(_trot, Mathf.SmoothStep(WalkPace, TrotPace, pace / _height), 1 - Mathf.Exp(-delta * 8));
            var swing = Mathf.Lerp(WalkSwing, TrotSwing, _trot);
            var stance = 1 - swing;
            var furthest = Furthest * _height;
            var cycle = Mathf.Clamp(2 * furthest * Mathf.Lerp(0.7f, 0.95f, _trot) / Mathf.Max(0.01f, pace * stance), Quickest, Longest);

            var turned = new Basis(Vector3.Up, -turnRate * delta);
            var astray = false;
            foreach (var leg in _legs)
            {
                if (leg.Up)
                    continue;
                leg.At = turned * (leg.At - now * delta);
                var off = new Vector3(leg.At.X - leg.Home.X, 0, leg.At.Z - leg.Home.Z);
                // Out of reach (a push, a leap): dragged along.
                if (off.Length() > furthest * 1.25f)
                    leg.At = new Vector3(leg.Home.X, leg.At.Y, leg.Home.Z) + off.Normalized() * (furthest * 1.25f);
                astray |= off.Length() > 0.1f * _height;
            }
            var going = pace > 0.12f * _height;
            if (going || astray || AnyUp())
                _phase = (_phase + delta / cycle) % 1;

            var standing = cycle * stance;
            var flying = cycle * swing;
            var lift = Mathf.Lerp(WalkLift, TrotLift, _trot) * _height;
            foreach (var leg in _legs)
            {
                // Walking: left hind, left fore, right hind, right fore. Trotting the fore legs go with the hind ones across.
                var own = Mathf.PosMod(_phase - leg.Phase - (leg.Front ? 0.25f * _trot : 0), 1);
                var up = own < swing;
                if (up && !leg.Up)
                {
                    // A foot that stands where it belongs stays, and one whose turn is nearly over waits for the next.
                    if (own > 0.55f * swing || !going && (leg.At - leg.Home).Length() < 0.05f * _height)
                        continue;
                    (leg.From, leg.Begun) = (leg.At, own);
                }
                var drift = _velocity + new Vector3(_turn * leg.Home.Z, 0, -_turn * leg.Home.X);
                var ahead = (drift * (standing / 2)).LimitLength(furthest);
                var land = leg.Home + ahead;
                if (up)
                {
                    var u = Mathf.Clamp((own - leg.Begun) / Mathf.Max(0.01f, swing - leg.Begun), 0, 1);
                    // It leaves and meets the ground moving nearly as the ground does under the body: a swing without a jerk at either end.
                    var along = (-drift * (flying * 0.6f)).LimitLength(1.2f * _height);
                    var (u2, u3) = (u * u, u * u * u);
                    leg.At = leg.From * (2 * u3 - 3 * u2 + 1) + along * (u3 - 2 * u2 + u) + land * (3 * u2 - 2 * u3) + along * (u3 - u2);
                    // Up quickly, down a little later.
                    leg.At.Y = leg.Home.Y + lift * Mathf.Sin(Mathf.Pi * Mathf.Pow(u, 0.8f));
                }
                else if (leg.Up)
                {
                    leg.At = new Vector3(land.X, leg.Home.Y, land.Z);
                    _view.FootDown?.Invoke(new RigPlant(leg.Shin, 0, leg.Front));
                }
                leg.Up = up;
            }
            Lean(delta);
            foreach (var leg in _legs)
                Reach(leg);
        }

        private bool AnyUp()
        {
            foreach (var leg in _legs)
                if (leg.Up)
                    return true;
            return false;
        }

        // The hips lean into the way the body goes, more while it gathers pace and back as it brakes; they sink a little in a
        // trot and bob with its beat.
        private void Lean(float delta)
        {
            var top = TrotPace * 2 * _height;
            var want = (_velocity * (PaceLean / top) + (_velocity - _slow) * (PushLean / _height * 2)).LimitLength(MostLean);
            _tilt = _tilt.Lerp(want, 1 - Mathf.Exp(-delta * 9));
            _sag = Mathf.Lerp(_sag, Crouch * _trot * _height, 1 - Mathf.Exp(-delta * 8));
            var rest = Rig.Nodes[_hip].Rest;
            var lean = _tilt.Length() is > 1e-4f and var by ? new Basis(Vector3.Up.Cross(_tilt / by).Normalized(), by) : Basis.Identity;
            var shift = Vector3.Up * (Bob * _trot * _height * Mathf.Sin(_phase * 2 * Mathf.Tau) - _sag);
            var parent = Rig.Nodes[_hip].Parent;
            var parentRest = parent >= 0 ? _view._nodes[parent].Transform.Basis : Basis.Identity;
            _view._nodes[_hip].Transform = new Transform3D(parentRest.Inverse() * lean * parentRest * rest.Basis, rest.Origin + parentRest.Inverse() * shift);
        }
    }
}
