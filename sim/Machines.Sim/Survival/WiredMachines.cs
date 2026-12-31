using Machines.Import.Model;

namespace Machines.Sim.Survival;

/// <summary>
/// A hardware level Wired adds to a machine type of the original: Sarge is Grunt 4, Thresher Reaper 4. It is the level
/// <paramref name="From"/> of the same type with its own values; what is not given here (locomotion, evasion, weapons'
/// links) stays as there. <paramref name="Size"/> is how much bigger its model is (tools/wired-models), which widens its
/// clearance and so its radius. <paramref name="Name"/> is what the game calls it, in English. Speeds and turns carry their accelerations along in proportion.
/// </summary>
public sealed record WiredLevel(string TypeName, int Level, int From, int HitPoints, int Armour, float Repair, float Speed,
    float Turn, int Accuracy, int Scanner, int Cost, float Size, string Name);

/// <summary>
/// The machines Wired adds to the original's: new levels of its types, put into the game data as it is loaded. No
/// research, factory or scenario of the original names them, so a match of the original's kind never meets them; only
/// Wired's catalogue (<see cref="WiredCatalogue"/>) does. Wired is the remake's own addition; none of these is original.
/// </summary>
public static class WiredMachines
{
    /// <summary>The values of the concept (renders/concepts/endgame), the starting point for balancing.</summary>
    public static readonly IReadOnlyList<WiredLevel> Levels =
    [
        new("AGGRESSOR GRUNT", 4, 3, 110, 70, 1.0f, 10.5f, 70, 65, 130, 200, 1.15f, "Sarge"),
        new("AGGRESSOR GRUNT", 5, 3, 380, 200, 1.6f, 9.5f, 60, 65, 130, 480, 1.5f, "Old Iron"),
        new("AGGRESSOR ASSASSIN", 4, 3, 120, 90, 1.0f, 13, 90, 50, 130, 220, 1.2f, "Thresher"),
        new("AGGRESSOR ASSASSIN", 5, 3, 330, 200, 1.4f, 12, 90, 55, 140, 550, 1.45f, "Harvester"),
        new("AGGRESSOR ASSASSIN", 6, 3, 110, 70, 0.8f, 21, 120, 90, 200, 420, 1.2f, "Widow"),
        new("AGGRESSOR BALLISTA", 5, 4, 420, 260, 2.4f, 4.5f, 60, 65, 200, 650, 1.25f, "Colossus"),
        new("ADMINISTRATOR BOSS", 3, 1, 120, 90, 0.4f, 20, 300, 60, 180, 300, 1.4f, "Hornet"),
        new("ADMINISTRATOR COMMANDER", 6, 5, 210, 130, 1.4f, 16, 360, 85, 170, 600, 1.25f, "Marshal"),
        // The ends of the constructor and the spy lines; the Titan builds as the Behemoth 5 it comes from.
        new("CONSTRUCTOR BEHEMOTH", 6, 5, 300, 100, 1.0f, 9, 30, 60, 180, 500, 1.0f, "Titan"),
        new("SPY_LOCATOR", 6, 5, 120, 60, 1.0f, 20, 720, 75, 280, 400, 2.4f, "Phantom"),
        // The ends of the Commander, the Reaper and the Boss line, with automatic mounts. The Manta goes as fast as its walk
        // was made for: at 6 m/s its feet stand still on the ground (classic/built/models/red/AGGRESSOR_7_MANTA.json).
        new("ADMINISTRATOR COMMANDER", 7, 5, 260, 160, 1.6f, 14, 330, 85, 180, 850, 1.4f, "Imperator"),
        new("AGGRESSOR ASSASSIN", 7, 3, 340, 190, 1.4f, 6, 90, 60, 160, 700, 1.6f, "Manta"),
        new("ADMINISTRATOR BOSS", 4, 2, 200, 130, 0.8f, 15, 220, 65, 190, 620, 1.3f, "Bumblebee"),
        // The earlier stages of Sarge and Old Iron, and the Hornet's lighter sister (values approved by the user, 2026-12-24).
        new("AGGRESSOR GRUNT", 6, 3, 85, 50, 0.9f, 11.5f, 75, 65, 130, 150, 1.15f, "Corporal"),
        new("AGGRESSOR GRUNT", 7, 3, 230, 130, 1.3f, 10, 65, 65, 130, 330, 1.5f, "Pig Iron"),
        new("ADMINISTRATOR BOSS", 5, 1, 90, 60, 0.4f, 24, 330, 60, 180, 300, 1.4f, "Yellowjacket"),
        // The end of the Knight line (user 2026-12-27): the toughest hoverer, slower than the Knight 5.
        new("AGGRESSOR KNIGHT", 6, 5, 360, 220, 1.6f, 11, 70, 70, 170, 700, 1.4f, "Paladin"),
        // Between the Ballista 4 and the Colossus (user 2026-12-30): lighter and quicker than the Colossus, and it does not anchor.
        new("AGGRESSOR BALLISTA", 6, 4, 340, 180, 2.4f, 7, 60, 65, 200, 480, 0.9f, "Hailstorm"),
    ];

    /// <summary>
    /// Levels of the original's that a hero wears with other values than the original's machine: the crab, Geo Locator 1,
    /// would as a hero be tougher than Grunt 1 and too slow to scout, so a hero on it gives toughness for speed and sight.
    /// Only <see cref="AsHero"/> reads them: never parmdata, never <see cref="Levels"/>, so a crab in any other place (a
    /// match of the original's kind, the computer's) and every other hero stay as they are; nor does the game take a
    /// name from them. <see cref="WiredLevel.From"/> is the level itself, <see cref="WiredLevel.Cost"/> the original's.
    /// </summary>
    public static readonly IReadOnlyList<WiredLevel> HeroTunes =
    [
        new("GEO_LOCATOR", 1, 1, 12, 5, 0.25f, 16, 90, 60, 160, 25, 1.0f, "Geo Locator 1"),
    ];

    /// <summary>
    /// The original's speed of each tuned level, which the walk of its model is made for (parmdata's SPEED, which
    /// WiredLocatorTests holds this to): the view clocks a tuned hero's walk by it (<see cref="GaitShare"/>).
    /// </summary>
    private static readonly IReadOnlyDictionary<(string TypeName, int Level), float> WalkedAt = new Dictionary<(string, int), float>
    {
        [("GEO_LOCATOR", 1)] = 6,
    };

    /// <summary>The hero's tune of a type and level, or null where a hero wears the level as it is.</summary>
    public static WiredLevel? HeroTune(string typeName, int level) => HeroTunes.FirstOrDefault(t => t.TypeName == typeName && t.Level == level);

    /// <summary>
    /// A level as a hero wears it: the very same <paramref name="level"/> where there is no tune of it, so every other
    /// hero is built as before, otherwise the tune's values, the accelerations along in proportion.
    /// </summary>
    public static MachineLevel AsHero(string typeName, MachineLevel level) =>
        HeroTune(typeName, level.HardwareLevel) is { } tune ? Made(tune, level) : level;

    /// <summary>
    /// The original's speed of a level over the speed a hero on it is tuned to: what a hero's walk is clocked by, so that
    /// the crab's legs run faster rather than skate. 1 for every level without a tune.
    /// </summary>
    public static float GaitShare(string typeName, int level) =>
        HeroTune(typeName, level) is { } tune && WalkedAt.TryGetValue((typeName, level), out var walked) ? walked / tune.Speed : 1;

    /// <summary>The specials that belong to a machine's body and go for every machine of its type and level, not for the hero alone.</summary>
    public const ChassisSpecial BodySpecials = ChassisSpecial.Plough | ChassisSpecial.Harvest | ChassisSpecial.Lurk | ChassisSpecial.Anchor;

    /// <summary>Whether a type and level is one of Wired's own, not the original's.</summary>
    public static bool IsWired(string typeName, int level) => Find(typeName, level) is not null;

    /// <summary>Wired's own level of a type, or null for one of the original's.</summary>
    public static WiredLevel? Find(string typeName, int level) =>
        Levels.FirstOrDefault(l => l.TypeName == typeName && l.Level == level);

    private static readonly Lazy<Dictionary<(string TypeName, int Level), ChassisSpecial>> Bodies = new(() => WiredCatalogue.Chassis
        .Where(c => IsWired(c.TypeName, c.Level) && (c.Special & BodySpecials) != ChassisSpecial.None)
        .ToDictionary(c => (c.TypeName, c.Level), c => c.Special & BodySpecials));

    /// <summary>
    /// The body's special of a machine type and level: that of the catalogue's chassis of Wired's own level, and none for
    /// any level of the original's, so that the original's machines never have one.
    /// </summary>
    public static ChassisSpecial SpecialOf(string typeName, int level) => Bodies.Value.GetValueOrDefault((typeName, level));

    /// <summary>The original's data with Wired's levels added to their types; a level the data has already stays as it is.</summary>
    public static ParmData Extend(ParmData parm) => parm with
    {
        Machines = parm.Machines.Select(spec =>
        {
            var added = Levels.Where(l => l.TypeName == spec.TypeName && spec.Levels.All(o => o.HardwareLevel != l.Level))
                .Select(l => Made(l, spec.Level(l.From))).ToList();
            return added.Count == 0 ? spec : spec with { Levels = [.. spec.Levels, .. added] };
        }).ToList(),
        Constructions = [.. parm.Constructions, Bunker(parm)],
        Weapons = [.. parm.Weapons, WalkerPunch(parm.Weapon("GORILLA_PUNCH")), Machines.Sim.Combat.Salvo.Spec(parm.Weapon("MULTI_LAUNCHER7"))],
    };

    /// <summary>
    /// The bunker: a small garrison that shelters two machines and mends nobody (REPAIR_RATE 0). Its measures are its model's
    /// (renders/hd-parts/bau-bunker), in the words of parmdata's garrison.
    /// </summary>
    private static ConstructionSpec Bunker(ParmData parm)
    {
        static Machines.Import.Parm.ParmLine Line(string keyword, params string[] args) => new(keyword, args, 0);
        return new ConstructionSpec(WiredTower.ShelterType, WiredTower.Bunker,
        [
            parm.Construction(WiredTower.ShelterType).Level(1) with
            {
                Cost = 120,
                HitPoints = 1000,
                Armour = 6,
                RepairRate = 0,
                Geometry =
                [
                    Line("BOUNDARY", "-10", "-9", "9", "9"),
                    Line("ENTRANCE", "16", "0", "-1", "0", "7.15", "0", "_d", "LARGE_DOOR"),
                    Line("INTERIOR_BOUNDARY", "-9", "-8", "6", "8"),
                    Line("STATION", "-4.5", "4", "PARK"),
                    Line("STATION", "-4.5", "-4", "PARK"),
                ],
            },
        ]);
    }

    /// <summary>The old walker's fist: one short blow straight ahead, on what stands within an arm's reach, and no crack in the ground.</summary>
    private static WeaponSpec WalkerPunch(WeaponSpec gorilla) => gorilla with { TypeName = "WALKER_PUNCH", Damage = 120, Range = 9, ReloadTime = 3 };

    private static MachineLevel Made(WiredLevel wired, MachineLevel basis)
    {
        var (move, turn) = (wired.Speed / basis.Speed, wired.Turn / basis.RotationSpeed);
        return basis with
        {
            HardwareLevel = wired.Level,
            Cost = wired.Cost,
            HitPoints = wired.HitPoints,
            Armour = wired.Armour,
            RepairRate = wired.Repair,
            Speed = wired.Speed,
            TaskSpeed = basis.TaskSpeed * move,
            Acceleration = basis.Acceleration * move,
            RotationSpeed = wired.Turn,
            RotationAcceleration = basis.RotationAcceleration * turn,
            Accuracy = wired.Accuracy,
            ScannerRange = wired.Scanner,
            HighClearance = basis.HighClearance * wired.Size,
            LowClearance = basis.LowClearance * wired.Size,
        };
    }
}
