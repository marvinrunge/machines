using Machines.Sim.Survival;
using Machines.Sim.World;

namespace Machines.Game;

/// <summary>A building of an arena on the HUD: what is left of it, whether it can be hurt now and whether it is being hit.</summary>
public sealed record ArenaBuildingReadout(ArenaKind Kind, int Lane, int Place, float Left, bool Down, bool Open, bool Struck, int Id);

/// <summary>A point: how far it is the player's team's (1 wholly) or the other's (-1), whose it is, and who is at it.</summary>
/// <param name="Owner">1 the player's team, -1 the other, 0 nobody.</param>
/// <param name="Taking">Who takes it at the moment, as <paramref name="Owner"/>.</param>
public sealed record ArenaPointReadout(string Name, float Held, int Owner, int Taking, bool Contested);

/// <summary>A side of an arena on the HUD: kills, points, its buildings, the boss' help and what its heroes have grown to.</summary>
public sealed record ArenaSideReadout(int Team, int Kills, int Points, IReadOnlyList<ArenaBuildingReadout> Buildings, float? BoostLeft, IReadOnlyDictionary<PlayerId, int> Levels)
{
    public ArenaBuildingReadout Core => Buildings.First(b => b.Kind == ArenaKind.Core);

    /// <summary>What stands in a lane, the tower furthest out first and the gate last.</summary>
    public IEnumerable<ArenaBuildingReadout> InLane(int lane) => Buildings.Where(b => b.Lane == lane).OrderBy(b => b.Kind == ArenaKind.Gate).ThenBy(b => b.Place);
}

/// <summary>
/// What the HUD, the corner map and the shop of an arena read off the world at one moment, for one player, as plain figures,
/// beside the battle's own (<see cref="BattleReadout"/>). Free of Godot so that a test can hold each figure against the
/// simulation. Arena is the remake's own addition.
/// </summary>
public sealed record ArenaReadout
{
    /// <summary>Seconds the match has lasted since the opening.</summary>
    public required int Elapsed { get; init; }

    public required ArenaSideReadout Ours { get; init; }

    public required ArenaSideReadout Theirs { get; init; }

    public required IReadOnlyList<string> Lanes { get; init; }

    public required IReadOnlyList<ArenaPointReadout> Points { get; init; }

    /// <summary>What is left of the boss, armour and all, while it stands; else null.</summary>
    public required float? Boss { get; init; }

    /// <summary>Seconds until it comes, whole and rounded up, while it does not stand.</summary>
    public required int? BossIn { get; init; }

    /// <summary>Seconds until the next troops set out.</summary>
    public required int WaveIn { get; init; }

    public required int Wave { get; init; }

    public required int Level { get; init; }

    /// <summary>How far the hero is towards the next level, 0 to 1; 1 at the top.</summary>
    public required float Towards { get; init; }

    public required bool TopLevel { get; init; }

    public required int Bank { get; init; }

    public required int Assists { get; init; }

    public required int Troops { get; init; }

    /// <summary>The hero stands at its own core, where it mends.</summary>
    public required bool AtHome { get; init; }

    /// <summary>The shop opens now: at the own core, or while the hero is down.</summary>
    public required bool ShopHere { get; init; }

    /// <summary>Seconds left on the way home, and how far along it is, while it is being called.</summary>
    public required float? RecallLeft { get; init; }

    /// <summary>Seconds until the way home can be called again; 0 when it can.</summary>
    public required float RecallWait { get; init; }

    /// <summary>The player's own core or gate lies under fire.</summary>
    public required bool HomeStruck { get; init; }

    /// <summary>How long ago a building may have been hit and still show as under fire.</summary>
    private const float Fresh = 3;

    public static ArenaReadout? Of(GameWorld world, PlayerId player)
    {
        if (world.Arena is not { } arena || world.Battle is not { } run || world.Wired is not { } wired)
            return null;
        var own = run.TeamOf(player);
        if (own < 0)
            return null;
        var now = world.Time;
        var hero = arena.Heroes.GetValueOrDefault(player);
        var state = wired.Heroes.GetValueOrDefault(player);
        var sides = new[] { Side(arena, run, 0, now), Side(arena, run, 1, now) };
        int Seen(int team) => team < 0 ? 0 : team == own ? 1 : -1;
        var body = world.HeroOf(player);
        return new ArenaReadout
        {
            Elapsed = Math.Max(0, (int)(run.Options.TimeLimit - run.TimeLeft)),
            Ours = sides[own],
            Theirs = sides[1 - own],
            Lanes = arena.Map.Lanes.Select(l => l.Name).ToList(),
            Points = arena.Points.Select(p => new ArenaPointReadout(p.Place.Name, own == 0 ? -p.Held : p.Held, Seen(p.Owner), Seen(p.Taking), p.Contested)).ToList(),
            Boss = arena.Boss is { } id && world.Find<Machine>(id) is { IsDead: false } boss
                ? Math.Clamp((boss.HitPoints + boss.Armour) / (float)Math.Max(1, boss.MaxHitPoints + boss.MaxArmour), 0, 1) : null,
            BossIn = arena.Boss is null ? Math.Max(0, (int)MathF.Ceiling(arena.BossAt - now)) : null,
            WaveIn = Math.Max(0, (int)MathF.Ceiling(arena.NextWave - now)),
            Wave = arena.Wave,
            Level = hero?.Level ?? 1,
            Towards = hero is null ? 0 : hero.XpNeeded == 0 ? 1 : Math.Clamp(hero.Xp / hero.XpNeeded, 0, 1),
            TopLevel = hero is { XpNeeded: 0 },
            Bank = state is null ? 0 : (int)world.Bank(state),
            Assists = hero?.Assists ?? 0,
            Troops = hero?.Troops ?? 0,
            AtHome = state is not null && body is not null && world.AtHome(state, body),
            ShopHere = state is not null && world.WhyNoHangar(state) is null,
            RecallLeft = hero?.RecallAt is { } at ? MathF.Max(0, at - now) : null,
            RecallWait = hero is null ? 0 : MathF.Max(0, hero.RecallReadyAt - now),
            HomeStruck = arena.Buildings.Any(b => b.Team == own && !b.Down && b.Kind is ArenaKind.Core or ArenaKind.Gate && now - b.LastHitAt < Fresh),
        };
    }

    private static ArenaSideReadout Side(ArenaRun arena, BattleRun run, int team, float now) => new(team,
        run.Members[team].Sum(p => run.Tally.GetValueOrDefault(p)?.Kills ?? 0),
        arena.PointsOf(team),
        arena.Buildings.Where(b => b.Team == team).Select(b => new ArenaBuildingReadout(b.Kind, b.Lane, b.Place, b.Left, b.Down, arena.Open(b), !b.Down && now - b.LastHitAt < Fresh, b.Id)).ToList(),
        arena.Boosted(team, now) ? arena.BoostUntil[team] - now : null,
        run.Members[team].ToDictionary(p => p, p => arena.Heroes.GetValueOrDefault(p)?.Level ?? 1));

    /// <summary>A clock as the plate writes it: minutes and seconds.</summary>
    public static string Clock(int seconds) => $"{seconds / 60}:{seconds % 60:00}";
}
