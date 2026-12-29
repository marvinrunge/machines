using Machines.Sim.Survival;
using Machines.Sim.World;

namespace Machines.Game;

/// <summary>A building of an arena on the HUD: what is left of it, whether it can be hurt now and whether it is being hit.</summary>
public sealed record ArenaBuildingReadout(ArenaKind Kind, int Lane, int Place, float Left, bool Down, bool Open, bool Struck, int Id);

/// <summary>A point: how far it is the player's team's (1 wholly) or the other's (-1), whose it is, and who is at it.</summary>
/// <param name="Owner">1 the player's team, -1 the other, 0 nobody.</param>
/// <param name="Taking">Who takes it at the moment, as <paramref name="Owner"/>.</param>
public sealed record ArenaPointReadout(string Name, float Held, int Owner, int Taking, bool Contested);

/// <summary>One of a growing hero's three abilities on the HUD.</summary>
/// <param name="Left">Seconds until it can be used again, 0 when it can.</param>
/// <param name="Share">How far its wait is over, 0 to 1.</param>
/// <param name="Ready">It can be used now.</param>
/// <param name="Locked">It comes with the line's next machine.</param>
/// <param name="Blocked">An enemy's pulse has blocked it.</param>
/// <param name="Working">What is left of its work while it works, 1 to 0.</param>
/// <param name="Armed">It is ready to go with the next shot.</param>
/// <param name="Store">How many of it lie in store, of how many; null where it has no store.</param>
public sealed record ArenaSkillReadout(int Slot, string Id, string Name, float Left, float Share, bool Ready, bool Locked, bool Blocked, float Working, bool Armed = false,
    (int Has, int Most)? Store = null);

/// <summary>The boss of a growing arena while it is there.</summary>
/// <param name="Patience">What is left before it goes home, 1 to 0.</param>
/// <param name="Weak">Its weak spot while it is open: <c>core</c>, <c>ball</c>, <c>landed</c> or <c>slumped</c>; else null.</param>
/// <param name="Load">How much of what bursts the core or the ball has gone in, 0 to 1.</param>
public sealed record ArenaBossReadout(string Id, string Name, float Patience, bool GoesHome, string? Weak, float Load);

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

    /// <summary>On the proving ground, how many machines stand there beside the player's; null in a match.</summary>
    public int? Standing { get; init; }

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

    /// <summary>The three abilities of the hero's line; none in an arena without growth.</summary>
    public IReadOnlyList<ArenaSkillReadout> Skills { get; init; } = [];

    /// <summary>How far the own spy's cloak is, 1 when it is on; null for a hero without one.</summary>
    public float? Cloak { get; init; }

    /// <summary>The stage, 1 or 2, an upgrade is still to be chosen for, and the two there are; 0 and none otherwise.</summary>
    public int ChoiceDue { get; init; }

    public IReadOnlyList<ArenaUpgrade> Choices { get; init; } = [];

    /// <summary>The boss of a growing arena, while it is there, and the name of the one that comes next; null in any other.</summary>
    public ArenaBossReadout? BossFight { get; init; }

    public string? NextBoss { get; init; }

    /// <summary>The chassis the hero changes into or waits to, or null.</summary>
    public string? Next { get; init; }

    /// <summary>How far the change is, 0 to 1, while it is under way; null while it is only waited for.</summary>
    public float? Changing { get; init; }

    /// <summary>Seconds without a hit still needed before the change begins.</summary>
    public float QuietLeft { get; init; }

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
        var due = hero?.ChoiceDue ?? 0;
        var next = hero?.Line is { } line && body is not null && ArenaLines.StageAt(hero.Level) > hero.Stage ? line.Stages[ArenaLines.StageAt(hero.Level)].Chassis : null;
        return new ArenaReadout
        {
            BossFight = arena.Fight is { } fight ? new ArenaBossReadout(fight.Kind.Id, fight.Kind.Name, fight.Patience, fight.GoesHome,
                fight.Slumped(now) ? "slumped" : fight.CoreGlows(now) ? "core" : fight.BallCharges(now) ? "ball" : fight.Landed(now) ? "landed" : null,
                fight.CoreGlows(now) ? fight.CoreLoad : fight.BallCharges(now) ? fight.BallLoad : 0) : null,
            NextBoss = arena.Options.Growth ? arena.NextBoss.Name : null,
            Skills = hero?.Line is null || state is null ? [] : [.. Enumerable.Range(0, 3).Select(slot => Skill(world, state, hero, body, slot))],
            Cloak = state is not null && body is not null && world.CloakLeft(state) is { } wait ? Math.Clamp(1 - wait / WiredBalance.ShadowQuiet, 0, 1) : null,
            ChoiceDue = due,
            Choices = due > 0 ? hero!.Line!.Upgrades[due - 1] : [],
            Next = next,
            Changing = next is not null && hero!.ChangeUntil is { } until ? Math.Clamp(1 - (until - now) / ArenaPower.ChangeTime, 0, 1) : null,
            QuietLeft = state is null ? 0 : MathF.Max(0, ArenaPower.ChangeQuiet - (now - state.LastHitAt)),
            Elapsed = Math.Max(0, (int)(run.Options.TimeLimit - run.TimeLeft)),
            Ours = sides[own],
            Theirs = sides[1 - own],
            Lanes = arena.Map.Lanes.Select(l => l.Name).ToList(),
            Points = arena.Points.Select(p => new ArenaPointReadout(p.Place.Name, own == 0 ? -p.Held : p.Held, Seen(p.Owner), Seen(p.Taking), p.Contested)).ToList(),
            Boss = arena.Boss is { } id && world.Find<Machine>(id) is { IsDead: false } boss
                ? Math.Clamp((boss.HitPoints + boss.Armour) / (float)Math.Max(1, boss.MaxHitPoints + boss.MaxArmour), 0, 1) : null,
            Standing = arena.Proving is null ? null : run.Members.SelectMany(m => m).Count(p => p != player && world.HeroOf(p) is not null) + arena.Troops.Count + (arena.Boss is null ? 0 : 1),
            BossIn = arena.Boss is null && arena.Proving is null ? Math.Max(0, (int)MathF.Ceiling(arena.BossAt - now)) : null,
            WaveIn = arena.Proving is null ? Math.Max(0, (int)MathF.Ceiling(arena.NextWave - now)) : 0,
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

    private static ArenaSkillReadout Skill(GameWorld world, WiredState state, ArenaHero hero, Machine? body, int slot)
    {
        var (skill, powers, now) = (hero.Skill(slot), hero.Powers, world.Time);
        var left = MathF.Max(0, hero.ReadyAt[slot] - now);
        float Of(float until, float whole) => Math.Clamp((until - now) / whole, 0, 1);
        var longer = hero.Has("great2") ? ArenaPower.GreatLonger : 1;
        var working = skill.Id switch
        {
            "plate" => Of(powers.PlateUntil, ArenaPower.PlateTime),
            "step" => Of(powers.BoostUntil, ArenaPower.StepBoostTime),
            "mantle" when powers.MantleUntil > now => powers.MantleLeft / MathF.Max(1, powers.MantleWhole),
            "overload" => Of(powers.OverUntil, hero.Gear.Long(ArenaPower.OverloadTime * longer) * (1 + powers.Surge * ArenaCores.ReactorSurge)),
            "beam" => Of(powers.BeamUntil, ArenaPower.BeamTime * longer),
            "anchor" when body is not null && world.AnchorPhaseOf(body) != AnchorPhase.Free => 1,
            "wall" or "alarm" when world.Arena!.Zones.Find(z => z.Owner == state.Player && z.Kind == skill.Id) is { } zone => Of(zone.Until, zone.Until - zone.From),
            "turret" => world.Arena!.Turrets.Where(t => t.Owner == state.Player).Select(t => Of(t.Until, t.Until - t.From)).DefaultIfEmpty(0).Max(),
            _ => 0f,
        };
        return new ArenaSkillReadout(slot, skill.Id, skill.Name, left, skill.Wait <= 0 ? 1 : Math.Clamp(1 - left / skill.Wait, 0, 1),
            world.WhyNoSkill(state, slot) is null, slot == 2 && hero.Stage < ArenaLines.GreatFrom, body is not null && world.Silenced(body), working,
            powers.Armed == slot, skill.Id == "mines" ? (hero.MineStock, hero.MineStore) : null);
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
