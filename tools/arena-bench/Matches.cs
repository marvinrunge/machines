using System.Collections.Concurrent;
using System.Diagnostics;
using System.Numerics;
using Machines.Import.Model;
using Machines.Sim;
using Machines.Sim.Navigation;
using Machines.Sim.Survival;
using Machines.Sim.World;

namespace Machines.ArenaBench;

/// <summary>
/// Whole arena matches of bots alone over many seeds: how long they last, what ends them, whether a side or a machine is
/// favoured, and whether anything hangs. "log" tells one match minute by minute.
/// </summary>
internal static class Matches
{
    private sealed record Hero(PlayerId Player, int Team, string Chassis, int Kills, int Falls, int Assists, int Troops, int Level, float Earned, int Damage, int BuildingDamage, string Wears, string? Core = null);

    private sealed record Outcome(int Seed, int? Winner, BattleEnd End, float Minutes, float? FirstTower, float? FirstGate, int Bosses, int Captures,
        int Pulled, int MostTroops, int Stuck, double MeanTick, double WorstTick, List<Hero> Heroes);

    /// <summary>The machines of a match by its seed: every pairing comes up, each as often on either side.</summary>
    private static List<BattleHero> Line(int seed, ArenaMap map)
    {
        var names = Old ? ArenaCatalogue.Machines.Select(m => m.Chassis).ToList() : ArenaLines.All.Select(l => l.Chassis).ToList();
        var random = new Random(seed / 2);
        List<string> Three() => [.. names.OrderBy(_ => random.Next()).Take(3)];
        var (one, two) = (Three(), Three());
        var (a, b) = seed % 2 == 0 ? (one, two) : (two, one);
        var seats = BattleSeats.Of(new BattleOptions { TeamA = [map.TeamA], TeamB = [map.TeamB], TeamSize = 3 });
        return [.. seats.Select(s =>
        {
            var chassis = (s.Team == 0 ? a : b)[s.Place];
            var variants = ArenaLines.Starting(chassis)?.Variants;
            return new BattleHero(s.Race, $"Bot {s.Player}", chassis, [], Bot: true, Player: s.Player)
                { Variant = Old || variants is null ? null : variants[(seed / 2 + s.Place) % variants.Count].Id };
        })];
    }

    /// <summary>With ARENA_OLD set, the arena without growing heroes, as in recordings from before.</summary>
    private static readonly ConcurrentDictionary<string, double> Boss = new();

    private static readonly bool Old = Environment.GetEnvironmentVariable("ARENA_OLD") is not null;

    /// <summary>What a hero is listed under: its line with its weapons, or its machine.</summary>
    private static string NameOf(ArenaHero hero) => hero.Line is { } line ? line.Variants.Count > 1 ? $"{line.Id}/{hero.Variant!.Id}" : line.Id : hero.Machine.Chassis;

    public static GameWorld Create(GameData data, string repo, string scenario, int seed, ArenaBots bots, bool mirrored = true)
    {
        var ground = ArenaCatalogue.Ground(scenario);
        var planet = ground?.Planet ?? scenario;
        var map = ArenaMap.Load(data, scenario)!;
        var world = MatchSetup.Create(data, scenario, planet, new Dictionary<Race, Controller> { [map.TeamA] = Controller.Ai, [map.TeamB] = Controller.Ai }, seed,
            new MatchOptions
            {
                Battle = new BattleOptions { TeamA = [map.TeamA], TeamB = [map.TeamB], TeamSize = 3, Arena = new ArenaOptions { Bots = bots, Growth = !Old, TurretSize = Old ? 1 : ArenaCatalogue.TurretSize }, Heroes = mirrored ? Line(seed, map) : [] },
            });
        var heights = Path.Combine(repo, "data", "planets", planet, "heights.bin");
        if (!File.Exists(heights))
            heights = Path.Combine(repo, "classic", "planets", planet, "heights.bin");
        if (File.Exists(heights))
            world.Terrain = TerrainHeights.FromExport(File.ReadAllBytes(heights));
        return world;
    }

    public static void Run(string repo, string scenario, int seeds, ArenaBots bots)
    {
        var results = new ConcurrentBag<Outcome>();
        var clock = Stopwatch.StartNew();
        using var loaded = new ThreadLocal<GameData>(() => GameData.Load(Path.Combine(repo, "data", "original")));
        Parallel.For(1, seeds + 1, new ParallelOptions { MaxDegreeOfParallelism = Math.Max(1, Environment.ProcessorCount - 2) }, seed =>
            results.Add(Play(Create(loaded.Value!, repo, scenario, seed, bots), seed, null)));
        var all = results.OrderBy(r => r.Seed).ToList();
        var minutes = all.Select(r => r.Minutes).Order().ToList();
        Console.WriteLine($"{seeds} matches on {scenario}, bots {bots}, {clock.Elapsed.TotalSeconds:0} s");
        Console.WriteLine($"ends: {string.Join(", ", all.GroupBy(r => r.End).Select(g => $"{g.Key} {g.Count()}"))}; A {all.Count(r => r.Winner == 0)}, B {all.Count(r => r.Winner == 1)}, draw {all.Count(r => r.Winner is null)}");
        Console.WriteLine($"minutes: mean {minutes.Average():0.0}, 10 % {minutes[minutes.Count / 10]:0.0}, median {minutes[minutes.Count / 2]:0.0}, 90 % {minutes[minutes.Count * 9 / 10]:0.0}, {minutes[0]:0.0} to {minutes[^1]:0.0}");
        Console.WriteLine($"first tower {all.Average(r => r.FirstTower) / 60:0.0} min, first gate {all.Average(r => r.FirstGate) / 60:0.0} min; bosses {all.Average(r => r.Bosses):0.0}, points taken {all.Average(r => r.Captures):0.0}");
        Console.WriteLine($"set down anew {all.Average(r => r.Pulled):0.0} a match, bots standing about {all.Average(r => r.Stuck):0} s, most troops {all.Max(r => r.MostTroops)}; tick {all.Average(r => r.MeanTick):0.00} ms, worst {all.Max(r => r.WorstTick):0.0}");
        Console.WriteLine("bosses, over all matches: " + string.Join(", ", Boss.OrderBy(b => b.Key).Select(b => $"{b.Key} {b.Value:0}")));
        // The winner of the first gate wins: how much of a snowball it is.
        Console.WriteLine($"{"machine",-17} {"wins",6} {"kills",6} {"falls",6} {"assist",6} {"troops",6} {"level",6} {"earned",7} {"damage",7} {"build",7}");
        foreach (var group in all.SelectMany(r => r.Heroes.Select(h => (h, won: r.Winner == h.Team))).GroupBy(x => x.h.Chassis).OrderBy(g => g.Key))
        {
            Console.WriteLine($"{group.Key,-17} {group.Count(x => x.won) * 100.0 / group.Count(),5:0}% {group.Average(x => x.h.Kills),6:0.0} {group.Average(x => x.h.Falls),6:0.0} {group.Average(x => x.h.Assists),6:0.0} "
                + $"{group.Average(x => x.h.Troops),6:0} {group.Average(x => x.h.Level),6:0.0} {group.Average(x => x.h.Earned),7:0} {group.Average(x => x.h.Damage),7:0} {group.Average(x => x.h.BuildingDamage),7:0}  ({group.Count()})");
        }
        foreach (var group in all.SelectMany(r => r.Heroes.Where(h => h.Core is not null).Select(h => (h, won: r.Winner == h.Team))).GroupBy(x => $"{x.h.Chassis.Split('/')[0]} {x.h.Core}").OrderBy(g => g.Key))
            Console.WriteLine($"core {group.Key,-24} {group.Count(x => x.won) * 100.0 / group.Count(),5:0}% kills {group.Average(x => x.h.Kills):0.0} falls {group.Average(x => x.h.Falls):0.0} damage {group.Average(x => x.h.Damage):0}  ({group.Count()})");
        foreach (var odd in all.Where(r => r.End != BattleEnd.Core || r.Minutes is < 10 or > 28).Take(12))
            Console.WriteLine($"  seed {odd.Seed}: {odd.End} after {odd.Minutes:0.0} min, winner {odd.Winner}");
    }

    public static void Tell(GameData data, string repo, string scenario, int seed, ArenaBots bots)
    {
        var world = Create(data, repo, scenario, seed, bots);
        var outcome = Play(world, seed, Console.Out);
        Console.WriteLine($"{outcome.End} after {outcome.Minutes:0.0} min, winner {outcome.Winner}, set anew {outcome.Pulled}, stood {outcome.Stuck} s, tick {outcome.MeanTick:0.00} ms worst {outcome.WorstTick:0.0}");
        foreach (var h in outcome.Heroes)
            Console.WriteLine($"  {(h.Team == 0 ? "A" : "B")} {h.Chassis,-11} {h.Kills}/{h.Falls}/{h.Assists} troops {h.Troops} level {h.Level} earned {h.Earned:0} damage {h.Damage} buildings {h.BuildingDamage} | {h.Wears}");
    }

    private static Outcome Play(GameWorld world, int seed, TextWriter? log)
    {
        var (battle, arena) = (world.Battle!, world.Arena!);
        float? tower = null, gate = null, begun = null;
        var came = 0f;
        int bosses = 0, captures = 0, pulled = 0, most = 0, stuck = 0;
        var stood = battle.Bots.ToDictionary(b => b, _ => (Vector2.Zero, 0));
        var (total, worst) = (0.0, 0.0);
        var watch = new Stopwatch();
        var ticks = 0;
        while (!battle.Over && ticks < 70 * 60 * 20)
        {
            watch.Restart();
            world.Step();
            var took = watch.Elapsed.TotalMilliseconds;
            total += took;
            if (ticks++ > 100)
                worst = Math.Max(worst, took);
            var minute = battle.Elapsed / 60;
            foreach (var e in world.Events)
            {
                switch (e.Kind)
                {
                    case GameEventKind.ArenaBuildingFell:
                        if (e.Detail!.StartsWith("Tower"))
                            tower ??= battle.Elapsed;
                        if (e.Detail.StartsWith("Gate"))
                            gate ??= battle.Elapsed;
                        log?.WriteLine($"{minute,5:0.0}  {(e.Other == 0 ? "A" : "B")} loses {e.Detail}");
                        break;
                    case GameEventKind.ArenaBossCame:
                        came = battle.Elapsed;
                        break;
                    case GameEventKind.ArenaBossAttacks:
                        begun ??= battle.Elapsed;
                        Tell("attacks", 1);
                        break;
                    case GameEventKind.ArenaBossAway:
                        Tell("away", 1);
                        begun = null;
                        break;
                    case GameEventKind.ArenaBossBurst:
                        Tell("bursts", 1);
                        break;
                    case GameEventKind.ArenaBossFell:
                        bosses++;
                        Tell($"{e.Detail} falls", 1);
                        Tell($"{e.Detail} waits s", battle.Elapsed - came);
                        Tell($"{e.Detail} fight s", battle.Elapsed - (begun ?? battle.Elapsed));
                        begun = null;
                        log?.WriteLine($"{minute,5:0.0}  boss falls to {e.Other}");
                        break;
                    case GameEventKind.ArenaPointTaken:
                        captures++;
                        log?.WriteLine($"{minute,5:0.0}  point {e.Detail} to {e.Other}");
                        break;
                    case GameEventKind.WiredFoePulled:
                        pulled++;
                        log?.WriteLine($"{minute,5:0.0}  a troop is set anew at {e.Position}");
                        break;
                    case GameEventKind.BattleHeroKilled:
                        log?.WriteLine($"{minute,5:0.0}  {Name(e.Player!.Value)} falls{(e.By is { } by ? " to " + Name(by) : " to troops or a tower")} at {e.Position:0}");
                        break;
                }
            }
            most = Math.Max(most, arena.Troops.Count);
            if (ticks % 20 == 0 && !battle.InOpening(world.Time))
            {
                foreach (var bot in battle.Bots)
                {
                    if (world.HeroOf(bot) is not { } hero)
                        continue;
                    var (place, since) = stood[bot];
                    if (Vector2.Distance(place, hero.Position) > 3 || world.Wired!.Heroes[bot].LastShotAt > world.Time - 2 || world.Wired.Heroes[bot].LastHitAt > world.Time - 2)
                        stood[bot] = (hero.Position, 0);
                    else
                    {
                        stood[bot] = (place, since + 1);
                        if (since > 25)
                            stuck++;
                    }
                }
            }
            if (log is not null && ticks % (20 * 60) == 0)
                log.WriteLine($"{minute,5:0.0}  -- " + string.Join(" | ", arena.Heroes.Select(h => $"{Name(h.Key)} L{h.Value.Level} {world.HeroOf(h.Key)?.HitPoints ?? 0}hp {world.Wired!.Heroes[h.Key].Bank:0}cr @{world.HeroOf(h.Key)?.Position:0}"))
                    + $" | troops {arena.Troops.Count(t => t.Team == 0)}:{arena.Troops.Count(t => t.Team == 1)} | " + string.Join(" ", arena.Buildings.Where(b => !b.Down && b.Left < 1).Select(b => $"{(b.Team == 0 ? "A" : "B")}{b.Kind}{b.Lane}.{b.Place}:{b.Left * 100:0}%")));
        }
        var heroes = arena.Heroes.Select(h =>
        {
            var (tally, state) = (battle.Tally[h.Key], world.Wired!.Heroes[h.Key]);
            var wears = string.Join(" ", state.Items.Where(i => state.Loadout.Holds(i.Id)).Select(i => $"{i.Catalogue}{i.Mk}"));
            return new Hero(h.Key, battle.TeamOf(h.Key), NameOf(h.Value), tally.Kills, tally.Deaths, h.Value.Assists, h.Value.Troops, h.Value.Level, h.Value.Earned, tally.Damage, h.Value.BuildingDamage, wears, h.Value.Core);
        }).ToList();
        return new Outcome(seed, battle.Result?.Winner, battle.Result?.Reason ?? BattleEnd.Time, battle.Elapsed / 60, tower, gate, bosses, captures, pulled, most, stuck, total / ticks, worst, heroes);

        void Tell(string what, double by) => Boss.AddOrUpdate(what, by, (_, now) => now + by);

        string Name(PlayerId player) => (battle.TeamOf(player) == 0 ? "A-" : "B-") + NameOf(arena.Heroes[player]);
    }
}
