using Machines.Import.Model;
using Machines.Sim.World;

namespace Machines.Sim.Survival;

/// <summary>How well the computer's heroes of an arena play.</summary>
public enum ArenaBots
{
    Easy,
    Normal,
    Hard,
}

/// <summary>
/// What makes a battle an arena (<see cref="BattleOptions.Arena"/>): two teams of three heroes, two lanes with troops,
/// towers and a gate each, two points and a neutral boss between them, and a core to destroy at either end.
/// </summary>
public sealed record ArenaOptions
{
    public ArenaBots Bots { get; init; } = ArenaBots.Normal;

    /// <summary>
    /// Whether the heroes grow along a line of machines (<see cref="ArenaLines"/>) with weapons chosen before the match, three
    /// abilities and choices on the way; without it each keeps one machine and buys its weapons, as in recordings from before.
    /// </summary>
    public bool Growth { get; init; }

    /// <summary>The level every hero enters at: 1, but where something is to be tried out or pictured.</summary>
    public int Level { get; init; } = 1;

    /// <summary>The boss that comes first, and that soon after the opening; null but where one is to be tried out or pictured.</summary>
    public string? Boss { get; init; }

    /// <summary>Whether this is the proving ground instead of a match (<see cref="ArenaProving"/>): the player alone, and only what is set down.</summary>
    public bool Proving { get; init; }

    /// <summary>
    /// How big the turrets of the lanes and the pods stand against the original's: <see cref="ArenaCatalogue.TurretSize"/> in
    /// every match begun since protocol 32 (user 2026-12-29), 1 in recordings from before, which do not say.
    /// </summary>
    public float TurretSize { get; init; } = 1;
}

/// <summary>A map an arena can be fought on; its places are in <see cref="ArenaMap"/>.</summary>
public sealed record ArenaGround(string Scenario, string Planet, string Name);

/// <summary>
/// A machine a hero of an arena may drive for the whole match. It keeps its chassis' slots, gait and look; how tough, fast and
/// strong it is, is the arena's own, so that six machines from all over the tree of Wired are each other's equals.
/// </summary>
/// <param name="Chassis">The chassis of <see cref="WiredCatalogue"/> it is.</param>
/// <param name="Role">What it is good at, in a word or two, for the menu (English, translated by the game).</param>
/// <param name="Repair">Points of armour that grow back a second.</param>
/// <param name="Might">What the damage of every weapon it carries is multiplied by.</param>
public sealed record ArenaMachine(string Chassis, string Role, int HitPoints, int Armour, float Repair, float Speed, float Might, int Load, int Power)
{
    /// <summary>Its size against its model's.</summary>
    public float Size { get; init; } = 1;

    /// <summary>The weapons of a line's stage, which it carries and none else; null for a machine that buys its own.</summary>
    public IReadOnlyList<ArenaKit>? Kit { get; init; }

    /// <summary>The damage a second its <see cref="Kit"/> deals, in place of <see cref="Might"/>.</summary>
    public float Fire { get; init; }

    /// <summary>What its reloads are multiplied by.</summary>
    public float Rate { get; init; } = 1;
}

/// <summary>What a troop is: a small machine of the original's, tougher or weaker by the arena's own shares.</summary>
public sealed record ArenaTroopKind(string Type, string SubType, int Level, string Combo, float Toughness, float Damage, int Xp, int Credits);

/// <summary>What of the arena a building is.</summary>
public enum ArenaKind
{
    Tower,
    Gate,
    BaseTower,
    Core,
}

/// <summary>A building of the arena as it stands: the original's, or the remake's own tower, with the arena's own strength.</summary>
public sealed record ArenaWorks(string Type, string? SubType, int Level, string? Combo, int HitPoints, int Armour, float Damage, float Range, int Credits, int Xp);

/// <summary>The arena's own tables: the maps, the machines to choose from, the troops and the buildings.</summary>
public static class ArenaCatalogue
{
    /// <summary>Heroes in a team.</summary>
    public const int TeamSize = 3;

    /// <summary>The turrets' size in the matches the game begins (<see cref="ArenaOptions.TurretSize"/>).</summary>
    public const float TurretSize = 3;

    public static readonly IReadOnlyList<ArenaGround> Maps =
    [
        new("arena", "arena", "Canyon and Shore"),
        // The same ground on other planets (tools/planet-maker/arena_worlds.py).
        new("arena_gracko", "arena_gracko", "Canyon and Shore: Gracko"),
        new("arena_moon", "arena_moon", "Canyon and Shore: Moon"),
        new("arena_desert", "arena_desert", "Canyon and Shore: Desert"),
        new("fortmult", "fortmult", "Central Dominance"),
    ];

    public static ArenaGround? Ground(string scenario) => Maps.FirstOrDefault(m => m.Scenario == scenario);

    /// <summary>
    /// The map a battle is fought on, an arena's or a battle's own; null when it is not one for it. An arena's teams are red
    /// and blue on every map, so that the relay, which has no map files, knows them too (<see cref="ArenaMap"/> says the same).
    /// </summary>
    public static BattleMap? MapFor(BattleOptions? battle, string scenario) =>
        battle?.Arena is null ? BattleCatalogue.Map(scenario)
        : Ground(scenario) is { } ground ? new BattleMap(ground.Scenario, ground.Planet, ground.Name, 0, [Race.Red], [Race.Blue])
        : null;

    /// <summary>A battle's options as an arena plays them, whatever a player or a room set beside the bots' strength: its size, one bracket, one clock.</summary>
    public static BattleOptions Settled(BattleOptions battle) => battle.Arena is not { } arena ? battle : battle with
    {
        TeamSize = TeamSize,
        Tier = 1,
        Lives = 1,
        Win = BattleWin.Both,
        TimeLimit = ArenaBalance.TimeLimit,
        Arena = arena with { Growth = arena.Growth || arena.Proving, Bots = Enum.IsDefined(arena.Bots) ? arena.Bots : ArenaBots.Normal, Level = Math.Clamp(arena.Level, 1, ArenaBalance.MostLevel),
            Boss = ArenaBosses.All.FirstOrDefault(b => b.Id == arena.Boss)?.Id, TurretSize = float.IsFinite(arena.TurretSize) ? Math.Clamp(arena.TurretSize, 1, TurretSize) : 1 },
    };

    public static readonly IReadOnlyList<ArenaMachine> Machines =
    [
        new("grunt3", "All-rounder", 245, 85, 2.0f, 14, 2.15f, 24, 18),
        new("reaper3", "Fast duellist", 185, 65, 2.0f, 17, 1.8f, 22, 18),
        new("overseer3", "Support", 215, 75, 2.3f, 15, 1.95f, 22, 26),
        new("knight3", "Bulwark", 290, 120, 2.6f, 12.5f, 1.7f, 26, 18),
        new("ballista3", "Siege", 235, 90, 2.2f, 13.5f, 2.55f, 30, 20),
        new("commander4", "Heavy weapons", 195, 70, 2.0f, 15, 1.75f, 26, 24),
    ];

    public static ArenaMachine? Machine(string? chassis) => Machines.FirstOrDefault(m => m.Chassis == chassis);

    /// <summary>What every hero starts with, on each of two mountings, or twice on the only one.</summary>
    public const string StartWeapon = WiredBalance.StartWeapon;

    public static readonly ArenaTroopKind Rifleman = new("AGGRESSOR", "GRUNT", 1, "R_BOLTER", 2f, 1.2f, 22, 16);
    public static readonly ArenaTroopKind Heavy = new("AGGRESSOR", "GRUNT", 2, "L_BOLTER", 1.6f, 1.6f, 28, 20);
    public static readonly ArenaTroopKind Gunner = new("AGGRESSOR", "ASSASSIN", 2, "L_PLASMA_RIFLE", 1.8f, 1.2f, 45, 34);
    public static readonly ArenaTroopKind Breaker = new("AGGRESSOR", "GRUNT", 3, "LR_HEAVY_BOLTER1_X2", 2.4f, 1.3f, 60, 40);

    /// <summary>Seconds after the opening at which a boss to be tried out comes (<see cref="ArenaOptions.Boss"/>).</summary>
    public const float TriedBossAfter = 8;

    /// <summary>The neutral machine in the middle, and what its fall brings each hero of the team; a growing arena has two (<see cref="ArenaBosses"/>).</summary>
    public static readonly ArenaTroopKind Boss = new("AGGRESSOR", "NINJA", 5, "L_MULTI_LAUNCHER7_T_GORILLA_PUNCH_R_MULTI_LAUNCHER7", 3.4f, 0.8f, 220, 160);

    public static ArenaWorks Works(ArenaKind kind, int place) => kind switch
    {
        ArenaKind.Tower when place == 0 => new("MISSILE_EMPLACEMENT", "TURRET", 2, "LR_HEAVY_BOLTER1_X2", 950, 40, 13, 75, 110, 120),
        ArenaKind.Tower => new("MISSILE_EMPLACEMENT", "TURRET", 2, "LR_PLASMA_RIFLE_X2", 1250, 50, 5, 75, 130, 140),
        ArenaKind.Gate => new("FACTORY", "MILITARY", 1, null, 1700, 40, 0, 0, 180, 200),
        ArenaKind.BaseTower => new("MISSILE_EMPLACEMENT", "TURRET", 2, "LR_HEAVY_BOLTER1_X2", 1700, 60, 18, 75, 120, 100),
        _ => new("POD", null, 1, null, 2900, 40, 0, 0, 0, 0),
    };

    /// <summary>What may be bought in an arena: every weapon, module and ability of Wired but what makes no sense there (nothing to turn, no wrecks to collect).</summary>
    public static bool Sells(string id) => WiredCatalogue.KindOf(id) is WiredKind.Weapon or WiredKind.Module or WiredKind.Ability
        && !BattleCatalogue.NotOffered.Contains(id) && id != "scrap" && WiredCatalogue.FindWeapon(id) is not { GliderOnly: true };

    /// <summary>
    /// What a hero of a line may buy: modules and abilities, no weapons, as its line has its own; no minefield, which is the
    /// spies' ability, and no ion call for the tactician, who has one.
    /// </summary>
    public static bool Sells(string id, ArenaLine line) => Sells(id) && WiredCatalogue.KindOf(id) != WiredKind.Weapon && id != "minefield"
        && !(id == "ionstrike" && line.Id == "tactician");

    /// <summary>
    /// The same where heroes can be driven in one direction (<see cref="MatchOptions.Builds"/>): without the modules that only
    /// turn, look or see in the dark, which nobody builds on.
    /// </summary>
    public static bool Sells(string id, ArenaLine line, bool builds) => Sells(id, line) && !(builds && id is "gyro" or "scanner" or "nightvision")
        && (WiredCatalogue.FindModule(id) is not { } module || WiredCatalogue.Offered(module, builds));

    // ---- the heroes of a match -----------------------------------------------------------------------

    /// <summary>What a bot at a place drives, in this order, leaving out what the people of its team drive.</summary>
    private static readonly string[] BotMachines = ["knight3", "reaper3", "grunt3", "overseer3", "commander4", "ballista3"];

    /// <summary>The same for lines: a bulwark, a duellist and an all-rounder first.</summary>
    private static readonly string[] BotLines = ["knight4", "reaper3", "grunt3", "overseer3", "ballista3", "spy3", "dozer1"];

    /// <summary>
    /// The options with a hero for every seat of the two teams, those given and bots for the rest; the only place that says so,
    /// for the relay, the menu and the sim alike. A player's hero names its machine and its colours; what it wears is the
    /// same for everyone, whatever the hero brought.
    /// </summary>
    public static BattleOptions Compose(BattleOptions options, IReadOnlyList<BattleHero> given)
    {
        var (a, b) = BattleSeats.Teams(options with { TeamSize = TeamSize }, null);
        var sized = options with { TeamSize = TeamSize, TeamA = a, TeamB = b };
        var seats = BattleSeats.Of(sized);
        BattleHero? Given(BattleSeat seat) => given.FirstOrDefault(h => (h.Player ?? PlayerId.Of(h.Race)) == seat.Player);
        var heroes = new List<BattleHero>();
        var growth = options.Arena is { Growth: true };
        foreach (var team in seats.GroupBy(s => s.Team))
        {
            var taken = team.Select(Given).Select(h => h?.Chassis).OfType<string>().ToHashSet();
            var free = new Queue<string>((growth ? BotLines : BotMachines).Where(m => !taken.Contains(m)));
            foreach (var seat in team)
            {
                var hero = Given(seat) ?? new BattleHero(seat.Race, BattleBots.TeamName(seat.Team, seat.Place), free.Dequeue(), [], Bot: true);
                heroes.Add(Resolved(hero with { Race = seat.Race, Player = seat.Player }, seat, growth));
            }
        }
        return sized with { Heroes = heroes.OrderBy(h => h.Player!.Value).ToList() };
    }

    /// <summary>A hero as it plays: on a machine of the arena's, with what everyone starts with.</summary>
    public static BattleHero Resolved(BattleHero hero, BattleSeat seat, bool growth = false)
    {
        if (growth)
        {
            var line = ArenaLines.Starting(hero.Chassis) ?? ArenaLines.Starting(BotLines[seat.Place % BotLines.Length])!;
            // A bot that names none takes another by its seat, so that both teams do not carry the same.
            var variant = hero.Variant is null && hero.Bot ? line.Variants[(seat.Team + seat.Place) % line.Variants.Count] : line.Variant(hero.Variant);
            return hero with { Chassis = line.Chassis, Variant = variant.Id, Items = ArenaLines.StartKit(variant), Paint = HeroPaint.Kept(hero.Paint) };
        }
        var chassis = Machine(hero.Chassis)?.Chassis ?? BotMachines[seat.Place % BotMachines.Length];
        return hero with { Chassis = chassis, Items = StartKit(chassis), Paint = HeroPaint.Kept(hero.Paint) };
    }

    /// <summary>Two bolters: one on each side, or both on the only mounting.</summary>
    public static IReadOnlyList<BattleItem> StartKit(string chassis)
    {
        var slots = WiredCatalogue.FindChassis(chassis)!.Slots.Where(s => s.Fixed is null).Take(2).ToList();
        return slots.Count == 1
            ? [new BattleItem(StartWeapon, WiredSlot.Weapon(slots[0].Mounting), 1, 2)]
            : [.. slots.Select(s => new BattleItem(StartWeapon, WiredSlot.Weapon(s.Mounting)))];
    }

    /// <returns>null if a hero may play in an arena, otherwise why not.</returns>
    public static string? WhyNot(BattleHero hero, bool growth = false) =>
        (growth ? ArenaLines.Starting(hero.Chassis) is null : Machine(hero.Chassis) is null) ? "that machine does not drive in the arena"
        : growth && hero.Variant is { } variant && ArenaLines.Starting(hero.Chassis)!.Variants.All(v => v.Id != variant) ? "that machine has no such weapons"
        : hero.Paint?.IsValid() == false ? "no such colour"
        : null;
}

/// <summary>The arena's numbers.</summary>
public static class ArenaBalance
{
    // ---- growing -----------------------------------------------------------------------------------

    public const int MostLevel = 12;

    /// <summary>XP from one level to the next.</summary>
    public static int XpFor(int level) => 100 + 60 * level;

    /// <summary>What a level adds, as a share: to hit points, armour and the armour's repair, and to the damage dealt.</summary>
    public const float ToughnessPerLevel = 0.08f, DamagePerLevel = 0.05f;

    public static float Toughness(int level) => 1 + ToughnessPerLevel * (level - 1);

    public static float Damage(int level) => 1 + DamagePerLevel * (level - 1);

    /// <summary>
    /// How far a weapon reaches in the arena: the long ones are pulled in, so that none outranges a tower and a fight stays in
    /// sight. A bolter keeps its 35 m, a plasma rifle comes to 62 and the longest launcher to 73.
    /// </summary>
    public static float Range(float range) => range <= 35 ? range : 35 + (range - 35) * 0.45f;

    // ---- credits and XP ----------------------------------------------------------------------------

    public const int StartCredits = 250;

    /// <summary>Credits a second for every hero, and more for each point its team holds.</summary>
    public const float Income = 1.6f, IncomePerPoint = 0.7f;

    /// <summary>XP a second for every hero that stands, so that nobody falls hopelessly behind.</summary>
    public const float XpIncome = 0.8f;

    /// <summary>How near a falling troop, tower or hero of the enemy's a hero must stand to learn from it.</summary>
    public const float Near = 70;

    /// <summary>The share of a troop's credits that all near it get; who dealt the last hit has the whole.</summary>
    public const float NearShare = 0.4f;

    /// <summary>For an enemy hero: credits and XP at level 1 and for each further level of the fallen; assistants get a share.</summary>
    public const int KillCredits = 120, KillCreditsPerLevel = 12, KillXp = 100, KillXpPerLevel = 25;

    public const float AssistShare = 0.5f;

    /// <summary>Seconds a hit counts towards a kill or an assist.</summary>
    public const float AssistTime = 12;

    // ---- the fallen ---------------------------------------------------------------------------------

    public static float RespawnWait(int level) => MathF.Min(30, 6 + 2 * level);

    /// <summary>The share of its hit points and armour a hero gets back a second at its own core.</summary>
    public const float Mend = 0.12f;

    /// <summary>Seconds a hero must stand unharmed to be called back to its core, and until it can be again.</summary>
    public const float RecallTime = 6, RecallWait = 20;

    // ---- troops ------------------------------------------------------------------------------------

    /// <summary>Seconds after the opening until the first troops set out, and between two waves.</summary>
    public const float FirstWave = 5, WaveEvery = 30;

    /// <summary>What a minute adds to the troops' toughness and damage, as a share, and from <see cref="LateFrom"/> on each minute more: a match must come to an end.</summary>
    public const float TroopsPerMinute = 0.09f, TroopsPerLateMinute = 0.18f, LateFrom = 8;

    /// <summary>What a troop of a wave that sets out after so many minutes is worth, against one of the first.</summary>
    public static float TroopStrength(float minutes) => 1 + TroopsPerMinute * minutes + TroopsPerLateMinute * MathF.Max(0, minutes - LateFrom);

    /// <summary>What the troops of a lane gain once the gate they march against has fallen, and while their team has beaten the boss.</summary>
    public const float GateShare = 0.35f, BossShare = 0.3f;

    /// <summary>How fast every troop goes: all alike, so that a wave stays together.</summary>
    public const float TroopSpeed = 10;

    /// <summary>How far a troop goes from its lane after an enemy.</summary>
    public const float TroopLeash = 45;

    /// <summary>The most troops of a team on the ground at once: a wave that would go beyond is left out.</summary>
    public const int MostTroops = 34;

    // ---- buildings ----------------------------------------------------------------------------------

    /// <summary>What a tower, a gate or a core takes of a hero's hit without troops of the attacker's within <see cref="GuardReach"/>.</summary>
    public const float WithoutTroops = 0.3f, GuardReach = 55;

    /// <summary>What every minute after the first few adds to the damage towers, gates and cores take: evenly matched teams must break through too.</summary>
    public const float WearPerMinute = 0.1f, WearFrom = 4, WearLatePerMinute = 0.35f, WearLateFrom = 18;

    public static float Wear(float minutes) =>
        1 + WearPerMinute * MathF.Max(0, minutes - WearFrom) + WearLatePerMinute * MathF.Max(0, minutes - WearLateFrom);

    /// <summary>Seconds a tower turns on a hero that hit one of its own heroes within its reach.</summary>
    public const float TowerAnger = 3;

    /// <summary>What a tower's rounds do more to a hero for each it has hit it with in a row, and the most.</summary>
    public const float TowerHeat = 0.1f, MostTowerHeat = 1f;

    /// <summary>The share of its hit points a core mends a second while nobody hurts it.</summary>
    public const float CoreMend = 0.0005f, CoreQuiet = 20;

    // ---- the middle ---------------------------------------------------------------------------------

    /// <summary>Seconds a lone hero needs to take a free point; every further one makes it half as fast again. An enemy's point is freed first.</summary>
    public const float CaptureTime = 8, CaptureFurther = 0.5f;

    /// <summary>What each point held adds to the damage of its team's heroes.</summary>
    public const float PointDamage = 0.05f;

    /// <summary>Seconds of fighting until the boss comes, and from its fall until it comes again.</summary>
    public const float BossFirst = 240, BossAgain = 240;

    /// <summary>Seconds the team that beat it is stronger, and by what share its heroes hit harder.</summary>
    public const float BossBoost = 90, BossDamage = 0.2f;

    /// <summary>What each further coming of the boss adds to its toughness, and the share it mends a second when left alone.</summary>
    public const float BossGrowth = 0.25f, BossMend = 0.05f;

    /// <summary>Seconds of fighting after which the arena is decided by what stands.</summary>
    public const int TimeLimit = 2400;

    /// <summary>What the computer's heroes deal and earn by how well they are to play.</summary>
    public static float BotDamage(ArenaBots bots) => bots switch { ArenaBots.Easy => 0.7f, ArenaBots.Hard => 1.1f, _ => 0.9f };

    public static float BotIncome(ArenaBots bots) => bots switch { ArenaBots.Easy => 0.75f, ArenaBots.Hard => 1.2f, _ => 1 };
}

/// <summary>What a hero of an arena has grown to: its machine and its level, worked into every <see cref="HeroBuild"/> of it.</summary>
public sealed record ArenaForm(ArenaMachine Machine, int Level)
{
    /// <summary>The core it has bought (<see cref="ArenaCores"/>), or null.</summary>
    public string? Core { get; init; }

    private static WiredChassis Row(ArenaMachine machine) =>
        WiredCatalogue.FindChassis(machine.Chassis)! with { Load = machine.Load, Power = machine.Power };

    /// <summary>The loadout as Wired works it out, with the arena's toughness, speed, damage and reach in place of the chassis' own.</summary>
    public HeroBuild Resolve(GameData data, HeroLoadout loadout)
    {
        var row = Row(Machine);
        var build = HeroBuild.Resolve(data, loadout, row);
        var level = WiredMachines.AsHero(row.TypeName, data.Parm.Machine(row.TypeName).Level(row.Level));
        var tough = ArenaBalance.Toughness(Level);
        // A kit deals what its stage is to deal, whatever its weapons do elsewhere; Mks, modules and levels come on top.
        var might = Machine.Kit is { } kit
            ? Machine.Fire / kit.Sum(k => k.Copies * HeroBuild.DamageRate(data.Parm.Weapon(k.Weapon)) / Machine.Rate)
            : Machine.Might;
        var pace = Machine.Speed / MathF.Max(1, level.Speed);
        var stats = build.Stats with
        {
            HitPoints = (int)MathF.Round(build.Stats.HitPoints * (Machine.HitPoints / (level.HitPoints * WiredBalance.HeroHitPoints)) * tough),
            Armour = (int)MathF.Round(build.Stats.Armour * (Machine.Armour / (level.Armour * WiredBalance.HeroArmour)) * tough),
            RepairRate = build.Stats.RepairRate * Machine.Repair / level.RepairRate * tough,
            Speed = build.Stats.Speed * pace,
            TaskSpeed = build.Stats.TaskSpeed * pace,
            Acceleration = build.Stats.Acceleration * MathF.Max(1, pace),
            HighClearance = build.Stats.HighClearance * Machine.Size,
            LowClearance = build.Stats.LowClearance * Machine.Size,
        };
        var reach = Core == "artillery" ? ArenaCores.ArtilleryRange : 1;
        var weapons = build.Weapons.Select(w => w with
        {
            Spec = w.Spec with
            {
                Damage = w.Spec.Damage * might,
                Range = (Machine.Kit is not null ? MathF.Max(ArenaPower.ShortReach, ArenaBalance.Range(w.Spec.Range)) : ArenaBalance.Range(w.Spec.Range)) * reach,
                ReloadTime = w.Spec.ReloadTime * Machine.Rate,
            },
            DamagePerSecond = w.DamagePerSecond * might / Machine.Rate,
        }).ToList();
        return build with
        {
            Stats = stats,
            Weapons = weapons,
            DamagePerSecond = build.DamagePerSecond * might / Machine.Rate,
            Range = weapons.Select(w => w.Spec.Range).DefaultIfEmpty(0).Max(),
        };
    }
}
