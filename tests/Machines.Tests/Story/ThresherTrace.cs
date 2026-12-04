using System.Globalization;
using System.Numerics;
using System.Text;
using Machines.Import.Model;
using Machines.Sim;
using Machines.Sim.Navigation;
using Machines.Sim.Story;
using Machines.Sim.World;

namespace Machines.Tests.Story;

/// <summary>
/// A trace of the prologue's sneaking section for a 2D playback (tools/thresher-trace): MACHINES_THRESHER_TRACE=&lt;file.json&gt;
/// runs it from checkpoint 1 twice and writes where the Thresher, the trio and the Locator's target went every half second,
/// with the Thresher's suspicion and what he does: once with the Locator driving straight along the objective's waypoints
/// (hacking where they ask it), once with the trio standing still, so his rounds show undisturbed. Without the variable it
/// does nothing.
/// </summary>
public class ThresherTrace
{
    private static readonly string[] Waypoints = ["enter_deckA", "hack_s", "hack_h", "R8"];

    [Fact]
    public void Trace_the_Thresher_for_a_2D_playback()
    {
        if (Environment.GetEnvironmentVariable("MACHINES_THRESHER_TRACE") is not { Length: > 0 } file)
            return;
        var data = GameData.Load(RepoPaths.OriginalDataFolder());
        var json = new StringBuilder("{");
        var world = Start(data);
        json.Append("\"deck\":{\"width\":").Append(world.Deck!.Width).Append(",\"depth\":").Append(world.Deck.Depth).Append("},");
        json.Append("\"markers\":[");
        json.Append(string.Join(",", world.Deck.Markers.Where(m => m.Tags.Contains("patrol") || Waypoints.Contains(m.Name) || m.Name.StartsWith("spawn_"))
            .Select(m => $"{{\"name\":\"{m.Name}\",\"x\":{F(m.Position.X)},\"y\":{F(m.Position.Y)}}}")));
        json.Append("],\"runs\":{");
        json.Append("\"direct\":").Append(Run(world, drive: true, minutes: 10)).Append(',');
        json.Append("\"still\":").Append(Run(Start(data), drive: false, minutes: 8));
        json.Append("}}");
        File.WriteAllText(file, json.ToString());
    }

    private static GameWorld Start(GameData data) =>
        MatchSetup.Create(data, StoryOptions.ScenarioOf(StoryOptions.Prologue), StoryOptions.PlanetOf(StoryOptions.Prologue),
            new Dictionary<Race, Controller> { [Race.Red] = Controller.Player, [Race.Blue] = Controller.Ai }, 5,
            new MatchOptions { Story = new StoryOptions { Chapter = StoryOptions.Prologue, Checkpoint = 1 }, FogOfWar = false });

    private static string F(float v) => v.ToString("0.0", CultureInfo.InvariantCulture);

    private static string Run(GameWorld world, bool drive, float minutes)
    {
        var run = world.Story!;
        var locator = world.HeroOf(run.Locator)!;
        var crawl = GameWorld.MobilityOf(locator);
        var frames = new List<string>();
        var events = new List<string>();
        var stage = 0;
        List<Vector2> path = [];
        var pathIndex = 0;
        var lastProgress = (At: locator.Position, Tick: 0);
        var lastSuspicion = 0f;
        var endAt = int.MaxValue;
        for (var tick = 0; tick < minutes * 60 * GameWorld.TicksPerSecond && tick < endAt && !run.Over; tick++)
        {
            // Driven: a quarter of a minute past the last waypoint is enough.
            if (drive && stage >= Waypoints.Length && endAt == int.MaxValue)
                endAt = tick + 15 * GameWorld.TicksPerSecond;
            if (drive && stage < Waypoints.Length)
            {
                var goal = StoryMarks.Locate(world.Deck, Waypoints[stage]) ?? locator.Position;
                var hack = Waypoints[stage].StartsWith("hack_", StringComparison.Ordinal) ? Waypoints[stage] : null;
                if (Vector2.Distance(locator.Position, goal) <= (hack is null ? 3 : GameWorld.HackReach - 0.5f))
                {
                    if (hack is not null && !run.Hacks.Done.Contains(hack))
                        HackStep(world, hack);
                    else
                    {
                        events.Add($"{{\"t\":{F(tick * GameWorld.Dt)},\"text\":\"L-7 at {Waypoints[stage]}\"}}");
                        stage++;
                        path = [];
                    }
                }
                else
                {
                    // Stuck (a shut door before it): Use, as a player opens a door, then the way anew.
                    if (tick - lastProgress.Tick == 2 * GameWorld.TicksPerSecond)
                        world.Issue(new StoryUseCommand(Race.Red));
                    if (tick - lastProgress.Tick == 2 * GameWorld.TicksPerSecond + 20)
                        world.Issue(new StoryUseCommand(Race.Red, Held: false));
                    // The way anew every two seconds: a door opened since, a Grunt in the way.
                    if (path.Count == 0 || pathIndex >= path.Count || tick % (2 * GameWorld.TicksPerSecond) == 0)
                    {
                        path = world.Nav.FindPath(locator.Position, goal, crawl);
                        pathIndex = 0;
                        lastProgress = (locator.Position, tick);
                    }
                    while (pathIndex < path.Count - 1 && Vector2.Distance(locator.Position, path[pathIndex]) < 1.2f)
                        pathIndex++;
                    if (pathIndex < path.Count)
                        Steer(world, locator, path[pathIndex]);
                    if (Vector2.Distance(locator.Position, lastProgress.At) > 2)
                        lastProgress = (locator.Position, tick);
                }
            }
            world.Step();
            var thresher = run.Director.Of(world, Prologue.ThresherRole).FirstOrDefault();
            var suspicion = thresher is not null && run.Sight.Seekers.TryGetValue(thresher.Id, out var eyes) ? eyes.Suspicion : 0;
            if (suspicion >= 1 && lastSuspicion < 1)
                events.Add($"{{\"t\":{F(tick * GameWorld.Dt)},\"text\":\"Thresher alarmed\"}}");
            lastSuspicion = suspicion;
            if (tick % (GameWorld.TicksPerSecond / 2) != 0)
                continue;
            var heroes = run.Seats.Select(s => world.HeroOf(s)).Select(h => h is null ? "null" : $"[{F(h.Position.X)},{F(h.Position.Y)}]");
            var order = thresher?.Order switch
            {
                AttackOrder => "hunt",
                SearchOrder => "search",
                null => "none",
                _ => run.Stealth.Rushing.Contains(thresher!.Id) ? "rush" : "round",
            };
            var t = thresher is null ? "null"
                : $"{{\"x\":{F(thresher.Position.X)},\"y\":{F(thresher.Position.Y)},\"f\":{F(thresher.Facing * 180 / MathF.PI)},\"s\":{F(suspicion * 100)},\"o\":\"{order}\"}}";
            frames.Add($"{{\"t\":{F(tick * GameWorld.Dt)},\"th\":{t},\"h\":[{string.Join(",", heroes)}],\"cp\":{run.Checkpoint}}}");
        }
        if (run.Over)
            events.Add($"{{\"t\":{F(world.Time)},\"text\":\"run over: {run.Ending}\"}}");
        return $"{{\"frames\":[{string.Join(",", frames)}],\"events\":[{string.Join(",", events)}]}}";
    }

    private static void Steer(GameWorld world, Machine hero, Vector2 to)
    {
        var way = to - hero.Position;
        var off = MathF.Atan2(way.Y, way.X) - hero.Facing;
        off = MathF.Atan2(MathF.Sin(off), MathF.Cos(off));
        world.Issue(new DriveCommand(Race.Red, hero.Id, Driving: true, Forward: MathF.Abs(off) < 0.6f ? 1 : 0.2f, Turn: Math.Clamp(off * 2, -1, 1)));
    }

    private static void HackStep(GameWorld world, string target)
    {
        var run = world.Story!;
        if (run.Hacks.Session(target) is not { Open: true } session)
        {
            world.Issue(new StoryHackOpenCommand(Race.Red, target));
            return;
        }
        if (session.Puzzle!.SolutionTurns().Take(1).ToList() is [var next])
            world.Issue(new StoryHackTurnCommand(Race.Red, target, next.Cell, next.Clockwise));
    }
}
