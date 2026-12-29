using System.Numerics;
using Machines.Import.Model;
using Machines.Sim.World;

namespace Machines.Sim.Ai;

/// <summary>
/// How a skirmish computer renews what it has (<see cref="MatchOptions.SkirmishRenewal"/>): it puts up smelters as its mines
/// grow in number, puts a second, better mine beside its first at a deposit that has the ore for both, and recycles
/// fighters far behind what it builds. No computer did so before: what it learnt reached new mines and machines only.
/// </summary>
public sealed partial class AiController
{
    /// <summary>Whether it plays by <see cref="MatchOptions.SkirmishRenewal"/>; set each think.</summary>
    private bool _renews;

    /// <summary>Plays without <see cref="MatchOptions.SkirmishRenewal"/> whatever the options say: for measuring the one against the other in one match.</summary>
    internal bool WithoutRenewal { get; set; }

    // ---- smelters -------------------------------------------------------------------------------

    /// <summary>The most smelters it puts up for a bank that stays full: one for each mine that digs, from three to five.</summary>
    private int SmeltersAllowed(GameWorld world) =>
        _renews ? Math.Clamp(OwnMines(world).Count(m => Yields(world, m)), MaxSmelters, MostSmelters) : MaxSmelters;

    private const int MostSmelters = 5;

    // ---- second mines ---------------------------------------------------------------------------

    /// <summary>Before this it builds no second mine at a deposit, and with so many digging none either.</summary>
    private const float SecondMineFrom = 8 * 60;
    private const int MostMines = 10;

    /// <summary>The second mine it last planned, until it is placed.</summary>
    private Planned? _secondMine;

    /// <summary>
    /// A better mine beside one it has, once every deposit it may dig has a mine: the original lets mines share a deposit
    /// (MachLogMine::validMineSite), so the old one digs on, and nothing is lost while the new one goes up. The deposit with
    /// the most ore first, one that pays for the new mine <see cref="PaysTimes"/> over, one more to a deposit; of the best
    /// level its constructors build that half its bank pays for. Not while the bank is full, when more ore brings nothing,
    /// and not with an enemy in the base. Taking the old mine down first was measured and lost more than it brought: the
    /// new one dug two to eight minutes later, and half of them never.
    /// </summary>
    private void PlanSecondMine(GameWorld world, List<Planned> plans, IReadOnlyList<ConstructionOrderEntry> buildable)
    {
        var state = world.Races[Race];
        if (_secondMine is not null && plans.Contains(_secondMine) || world.Time < SecondMineFrom || state.Hold || _fullSince >= 0
            || plans.Any(p => p.Type == "MINE" && CanPlaceMine(world, p))
            || world.Constructions.Any(c => c.Race == Race && !c.Complete && c.IsType("MINE")))
            return;
        var digging = OwnMines(world).Where(m => Yields(world, m)).ToList();
        if (digging.Count is < 2 or >= MostMines)
            return;
        var level = new[] { 5, 3, 1 }.FirstOrDefault(l => buildable.Any(e => e.Type == "MINE" && e.HardwareLevel == l)
            && world.Data.Parm.Construction("MINE").Level(l).Cost <= state.Bmu / 2);
        if (level == 0)
            return;
        var cost = world.Data.Parm.Construction("MINE").Level(level).Cost;
        foreach (var mine in digging.Where(m => digging.Count(o => o.MineralSite == m.MineralSite) == 1 && world.Sites[m.MineralSite!.Value].Ore >= cost * PaysTimes)
            .OrderByDescending(m => world.Sites[m.MineralSite!.Value].Ore).ThenBy(m => m.Id))
        {
            if (Beside(world, mine, level) is not { } spot)
                continue;
            if (Besieged(world))
                return;
            _secondMine = new Planned("MINE", null, level, [spot], MinePriority, false);
            plans.Add(_secondMine);
            return;
        }
    }

    /// <summary>How many times over a deposit must still pay for a second mine.</summary>
    private const int PaysTimes = 6;

    /// <summary>The room round a second mine for the carriers that load at it and at the first, metres.</summary>
    private const float LoadingRoom = 6;

    /// <summary>The place for another mine of a level at a mine's deposit, in its reach and as far from the first as can be.</summary>
    private (Vector2 Position, int Orientation)? Beside(GameWorld world, Construction mine, int level)
    {
        var site = world.Sites[mine.MineralSite!.Value];
        var stats = world.Data.Parm.Construction("MINE").Level(level);
        var reach = MathF.Sqrt(stats.MineralDistance ?? 900) - 2;
        ((Vector2 Position, int Orientation)? best, var most) = (null, 0f);
        foreach (var turn in new[] { 0, 90 })
        {
            var (min, max) = Construction.LocalFootprint(stats, turn);
            for (var radius = 12f; radius <= reach; radius += 4)
            {
                for (var i = 0; i < 12; i++)
                {
                    var place = site.Position + new Vector2(DetMath.Cos(i * MathF.PI / 6), DetMath.Sin(i * MathF.PI / 6)) * radius;
                    var apart = Vector2.DistanceSquared(place, mine.Position);
                    if (apart <= most || !world.Nav.IsAreaFree((place + min - new Vector2(LoadingRoom), place + max + new Vector2(LoadingRoom)))
                        || world.WhyCannotPlace(Race, "MINE", null, level, place, turn, bank: false) is not null)
                        continue;
                    // The deposit it would dig is the one nearest it.
                    if (world.Sites.Any(s => s != site && s.Ore > 0 && Vector2.DistanceSquared(s.Position, place) < radius * radius))
                        continue;
                    (best, most) = ((place, turn), apart);
                }
            }
        }
        return best;
    }

    /// <summary>Whether an armed enemy machine stands near one of its buildings.</summary>
    private bool Besieged(GameWorld world) =>
        Intruders(world, [.. world.Machines.Where(m => !m.IsDead && m.Inside is null && m.CanFight && world.AreEnemies(Race, m.Race))]).Count > 0;

    // ---- old fighters ---------------------------------------------------------------------------

    /// <summary>One fighter is recycled at most this often, seconds, and only with the bank this full and the price of its better in it.</summary>
    private const float RecycleInterval = 30, RecycleBank = 0.3f;

    /// <summary>
    /// So many levels behind what the race builds in its place a fighter is recycled: two of a hard computer's, one of a normal
    /// one's, which itself builds a level short of its best (<see cref="UpgradeLag"/>).
    /// </summary>
    private static int FarBehind(AiLevel level) => 2 - UpgradeLag(level);

    private float _nextRecycle;

    /// <summary>
    /// Recycles the fighter at rest at home that is furthest behind what a free factory of its builds for the same place now
    /// (<see cref="FarBehind"/>), for half its price; the place is then filled with the better one. Its squads once full, a normal
    /// computer's factories stood idle with a quarter of its fighters out of date. Never under attack, nor below the
    /// strength of a wave (<see cref="WaveSize"/>). An easy computer keeps its old ones.
    /// </summary>
    private void RecycleOld(GameWorld world, List<Machine> machines)
    {
        var state = world.Races[Race];
        if (world.Time < _nextRecycle || world.Options.AiLevel == AiLevel.Easy || state.Hold || state.Bmu < world.BmuCapacity(Race) * RecycleBank)
            return;
        var fighters = machines.Where(m => Fighter(KeyOf(m)) && m.CanFight).ToList();
        if (fighters.Count <= WaveSize(world.Options.AiLevel, world.Time))
            return;
        var stores = Stores(world);
        var factories = world.Constructions.Where(c => c.Race == Race && c.Complete && c.IsType("FACTORY") && c.ProductionQueue.Count < 2).ToList();
        if (stores.Count == 0 || factories.Count == 0)
            return;
        Machine? old = null;
        var furthest = FarBehind(world.Options.AiLevel) - 1;
        foreach (var fighter in fighters.OrderBy(m => m.Id))
        {
            // Only one whose squad wants another for it: the place would else stay empty.
            if (fighter.Order is not (IdleOrder or PatrolOrder) || fighter.Inside is not null || _bands.Any(b => b.Members.Contains(fighter.Id))
                || fighter.Squad is not { } squad || !_squads.TryGetValue(squad, out var of) || of.Abandoned
                || !stores.Any(s => Vector2.DistanceSquared(s.Position, fighter.Position) < HomeReach * HomeReach))
                continue;
            var better = Upgrade(world, state, factories, KeyOf(fighter));
            var behind = better.HardwareLevel - fighter.Stats.HardwareLevel;
            if (behind > furthest && world.Data.ResearchTree.Find(better) is { } item && state.Bmu >= ResearchTree.FactoryPrice(item, world.Data.Parm))
                (old, furthest) = (fighter, behind);
        }
        if (old is null || Besieged(world))
            return;
        _nextRecycle = world.Time + RecycleInterval;
        world.Issue(new RecycleCommand(Race, [old.Id]));
    }

    /// <summary>A fighter at rest this near a store is at home.</summary>
    private const float HomeReach = 400;
}
