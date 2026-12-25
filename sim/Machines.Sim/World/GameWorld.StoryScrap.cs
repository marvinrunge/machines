using System.Numerics;
using Machines.Sim.Story;

namespace Machines.Sim.World;

// The trio's scrap after the prologue (StoryScrap): the foes' wrecks picked up for their BMUs, repairs paid from them.
public sealed partial class GameWorld
{
    /// <summary>Whether the trio gathers the foes' wrecks and pays its repairs with their BMUs: in every chapter after the prologue.</summary>
    public static bool ScrapCounts(StoryRun run) => MendsAnywhere(run);

    /// <summary>
    /// Each tick: a wreck of a foe within reach of one of the trio is picked up, its BMUs into the trio's stock, with a cue
    /// <c>scrap &lt;bmu&gt;</c> for the view. The trio's own machines leave none to pick up. The first foe's wreck of the
    /// match is noted before that (<see cref="StoryScrap.WreckSeen"/>), so one that falls at a hero's feet and is taken on
    /// the tick it fell counts too.
    /// </summary>
    private void UpdateStoryScrap(StoryRun run)
    {
        if (!ScrapCounts(run) || Debris.Count == 0)
            return;
        if (!run.Flags.Contains(StoryScrap.WreckSeen) && Debris.Any(wreck => wreck.Race != run.Options.Race))
            run.Flags.Add(StoryScrap.WreckSeen);
        foreach (var seat in run.Seats)
        {
            if (HeroOf(seat) is not { Inside: null } hero)
                continue;
            var reach = hero.Radius + StoryScrap.Reach;
            for (var i = 0; i < Debris.Count; i++)
            {
                var wreck = Debris[i];
                if (wreck.Race == hero.Race || Vector2.DistanceSquared(hero.Position, wreck.Position) > reach * reach)
                    continue;
                Debris.RemoveAt(i--);
                run.Scrap += wreck.Quantity;
                StoryEvents.Cue(this, $"scrap {wreck.Quantity}", wreck.Position, hero.Id);
            }
        }
    }

    /// <summary>Pays <paramref name="bmu"/> from the trio's stock where scrap counts; false when there is not enough (nothing is paid).</summary>
    internal bool PayStoryScrap(StoryRun run, float bmu)
    {
        if (!ScrapCounts(run))
            return true;
        if (run.Scrap + 1e-4f < bmu)
            return false;
        run.Scrap = MathF.Max(0, run.Scrap - bmu);
        return true;
    }
}
