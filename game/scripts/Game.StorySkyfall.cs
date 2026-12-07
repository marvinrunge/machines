using System.Globalization;
using Godot;
using Machines.Sim.World;

namespace Machines.Game;

// The wreckage that comes down on act 1's plain by day (the sim's StorySkyfall): each piece the sim announces is shown
// falling (SkyPiece), and the Locator's console says so when it falls close.
public partial class Game
{
    // The pieces on their way down, by their number.
    private readonly Dictionary<int, SkyPiece> _skyPieces = [];

    /// <summary>How near a piece has to fall for the console to warn of it, metres.</summary>
    private const float SkyWarnWithin = 60;

    /// <summary>The wreckage's cues: <c>skyfall number ticks reach kind</c> where a piece will strike, <c>skystrike number</c> when it does.</summary>
    private bool StoryCueSkyfall(string[] words, Vector3 at)
    {
        switch (words)
        {
            case ["skyfall", var number, var ticks, var reach, _] when int.TryParse(number, out var n) && int.TryParse(ticks, out var t)
                && float.TryParse(reach, NumberStyles.Float, CultureInfo.InvariantCulture, out var r):
            {
                var piece = new SkyPiece(at, t / (float)GameWorld.TicksPerSecond, r, _effects) { Name = $"SkyPiece{n}" };
                AddChild(piece);
                _skyPieces[n] = piece;
                // Its howl from where it will strike, and the console's warning when that is close to this screen's hero.
                StoryAudio.Play("pod_drop_wind", at, 0, 1.15f, 2);
                if (World.HeroOf(Me) is { IsDead: false } hero
                    && new Vector2(hero.Position.X - at.X, hero.Position.Y - at.Z).Length() is var far && far < SkyWarnWithin)
                    _hud.Story?.Readout(Lang.T("Wreckage coming down: {0} m", Mathf.RoundToInt(far)), HudInk.Danger);
                GD.Print($"act 1: wreckage {n} comes down at {at.X:0},{at.Z:0} in {t / (float)GameWorld.TicksPerSecond:0.#} s ({_runTime:0.0})");
                return true;
            }
            case ["skystrike", var number] when int.TryParse(number, out var n):
                if (_skyPieces.Remove(n, out var struck))
                {
                    if (IsInstanceValid(struck))
                        struck.Strike();
                }
                else
                {
                    // One whose fall this view never saw (a game loaded while it fell): its strike all the same.
                    var late = new SkyPiece(at, 0, Machines.Sim.Story.StorySkyfall.Reach, _effects) { Name = $"SkyPiece{n}" };
                    AddChild(late);
                    late.Strike();
                }
                return true;
        }
        return false;
    }

    // MACHINES_SCREENSHOT_SKYFALL=<seconds>,<metres>: that far into the match a piece is shown coming down that far before
    // this screen's hero (the view's alone, the sim knows nothing of it), for pictures of it.
    private static readonly (double At, float Ahead)? SkyfallShot =
        System.Environment.GetEnvironmentVariable("MACHINES_SCREENSHOT_SKYFALL")?.Split(',') is [var shotAt, var shotAhead]
        && double.TryParse(shotAt, NumberStyles.Float, CultureInfo.InvariantCulture, out var shotSeconds)
        && float.TryParse(shotAhead, NumberStyles.Float, CultureInfo.InvariantCulture, out var shotMetres) ? (shotSeconds, shotMetres) : null;

    private bool _skyfallShown;

    private void ShootSkyfall()
    {
        if (SkyfallShot is not { } shot || _skyfallShown || _runTime < shot.At || World.HeroOf(Me) is not { } hero)
            return;
        _skyfallShown = true;
        var ahead = hero.Position + new System.Numerics.Vector2(MathF.Cos(hero.Facing), MathF.Sin(hero.Facing)) * shot.Ahead;
        StoryCueSkyfall(["skyfall", "0", "100", "15", "aimed"], ActorView.World(ahead));
    }
}
