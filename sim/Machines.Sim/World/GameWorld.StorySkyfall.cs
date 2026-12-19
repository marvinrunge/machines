using System.Numerics;
using Machines.Sim.Story;

namespace Machines.Sim.World;

/// <summary>
/// The wreckage that comes down on act 1's plain by day (<see cref="StorySkyfall"/>): the clock that announces a piece, where
/// it is aimed, and what its strike takes from the machines it finds.
/// </summary>
public sealed partial class GameWorld
{
    /// <summary>A tick of the wreckage: the pieces due strike, the Locator's way is noted each second, and the next piece is announced when its time has come.</summary>
    private void UpdateSkyfall(StoryRun run)
    {
        // Act 1 from its morning on: the night belongs to the night watch and the storm, and act 2 has a base at the pod.
        if (run.Options.Chapter != StoryOptions.Act1 || !run.Flags.Contains(StoryMarks.Daylight) || HeroOf(run.Locator) is not { IsDead: false } locator)
            return;
        var sky = run.Skyfall;
        if (sky.NextAt == 0)
        {
            sky.Wound = Tick;
            sky.NextAt = Tick + (long)(StorySkyfall.FirstAfter * TicksPerSecond);
            sky.Is = sky.Was = locator.Position;
        }
        for (var i = sky.Falling.Count - 1; i >= 0; i--)
        {
            if (sky.Falling[i].LandsAt > Tick)
                continue;
            var piece = sky.Falling[i];
            sky.Falling.RemoveAt(i);
            SkyStrike(run, piece);
        }
        if (Tick % TicksPerSecond == 0)
        {
            sky.Was = sky.Is;
            sky.Is = locator.Position;
        }
        if (Tick < sky.NextAt)
            return;
        var number = sky.Count + 1;
        if (SkyTarget(run, locator, number) is not { } target)
        {
            // Nowhere to fall just now (the trio is at the pod, or hunted): it looks again in five seconds.
            sky.NextAt = Tick + Warning();
            return;
        }
        sky.Count = number;
        sky.Falling.Add(new StorySkyfall.Piece(number, target.At, Tick + StorySkyfall.Warning, target.Aimed));
        var gap = StorySkyfall.GapLeast + (StorySkyfall.GapMost - StorySkyfall.GapLeast) * sky.Chance(number, 0);
        sky.NextAt = Tick + (long)(gap * TicksPerSecond);
        StoryEvents.Cue(this, FormattableString.Invariant($"skyfall {number} {StorySkyfall.Warning} {StorySkyfall.Reach:0.#} {(target.Aimed ? "aimed" : "stray")}"), target.At);

        static long Warning() => StorySkyfall.Warning;
    }

    /// <summary>
    /// Where the next piece falls: before the Locator on its way, if it travels over open ground, nobody of the ship hunts the
    /// trio and the piece's chance says so; else somewhere in sight, clear of the trio. Never near the pod, never off the map;
    /// null when no such place is found.
    /// </summary>
    private (Vector2 At, bool Aimed)? SkyTarget(StoryRun run, Machine locator, int number)
    {
        var sky = run.Skyfall;
        var hunted = run.Sight.Seekers.Values.Any(s => s.Quarry != 0);
        var speed = (sky.Is - sky.Was).Length();
        if (!hunted && speed >= StorySkyfall.TravelSpeed && sky.Chance(number, 1) < StorySkyfall.AimedChance)
        {
            // Where it will be when the piece strikes, if it keeps going as it went over the last second, and a little off that.
            var (angle, off) = (MathF.Tau * sky.Chance(number, 2), StorySkyfall.Scatter * MathF.Sqrt(sky.Chance(number, 3)));
            var at = locator.Position + (sky.Is - sky.Was) * (StorySkyfall.Warning / (float)TicksPerSecond)
                + new Vector2(MathF.Cos(angle), MathF.Sin(angle)) * off;
            if (SkyMayFall(run, at))
                return (at, true);
        }
        var heroes = run.Seats.Select(HeroOf).Where(h => h is { IsDead: false }).Select(h => h!.Position).ToList();
        for (uint attempt = 0; attempt < 6; attempt++)
        {
            var angle = MathF.Tau * sky.Chance(number, 10 + attempt * 2);
            var far = StorySkyfall.StrayNear + (StorySkyfall.StrayFar - StorySkyfall.StrayNear) * sky.Chance(number, 11 + attempt * 2);
            var at = locator.Position + new Vector2(MathF.Cos(angle), MathF.Sin(angle)) * far;
            if (SkyMayFall(run, at) && heroes.All(h => Vector2.Distance(h, at) >= StorySkyfall.TrioClear))
                return (at, false);
        }
        return null;
    }

    /// <summary>Whether a piece may fall at a place: on the map, not near the pod, and not on a spot the story has to use (a core, a console).</summary>
    private bool SkyMayFall(StoryRun run, Vector2 at) =>
        at.X >= StorySkyfall.Reach && at.Y >= StorySkyfall.Reach
        && at.X <= Planet.Surface.Width - StorySkyfall.Reach && at.Y <= Planet.Surface.Depth - StorySkyfall.Reach
        && Vector2.Distance(at, Act1.Pod) >= StorySkyfall.PodClear
        && run.Field.Spots.Values.All(spot => Vector2.Distance(spot.At, at) >= StorySkyfall.SpotClear);

    /// <summary>
    /// A piece strikes: every machine within its reach loses its share (<see cref="StorySkyfall.Share"/>), the computer's
    /// Grunts and the squad's recruits a smaller one (<see cref="StorySkyfall.FollowerEase"/>); the ship's machines are
    /// struck as anyone. A machine still hanging in its clamp (the workshop's old Grunts, not yet woken) is left alone: the
    /// story needs it.
    /// </summary>
    private void SkyStrike(StoryRun run, StorySkyfall.Piece piece)
    {
        StoryEvents.Cue(this, $"skystrike {piece.Number}", piece.Target);
        foreach (var machine in Machines.Where(m => !m.IsDead && Vector2.Distance(m.Position, piece.Target) < StorySkyfall.Reach).OrderBy(m => m.Id).ToList())
        {
            if (run.Squad.Hangs(machine.Id))
                continue;
            var share = StorySkyfall.Share(Vector2.Distance(machine.Position, piece.Target));
            if (run.Squad.Recruits.ContainsKey(machine.Id) || CompanionSeat(machine) is { } seat && StoryBotPlays(seat))
                share *= StorySkyfall.FollowerEase;
            HazardHit(run, machine, share);
        }
    }
}
