using Machines.Sim.Combat;

namespace Machines.Sim.Survival;

/// <summary>What the point a skill is given means to it, and so what the game draws on the ground while its key is held.</summary>
public enum ArenaAim
{
    /// <summary>It works on or round the hero itself, wherever it looks.</summary>
    Self,

    /// <summary>It goes the way of the point, a strip or a cone from the hero.</summary>
    Way,

    /// <summary>It comes down at the point, pulled in to its reach.</summary>
    Place,
}

/// <summary>One of a line's three abilities.</summary>
/// <param name="Reach">How far it goes or may be thrown, in metres.</param>
/// <param name="Width">Its radius at the point, half its strip, or half its cone in degrees (<paramref name="Cone"/>).</param>
public sealed record ArenaSkill(string Id, string Name, string About, float Wait, ArenaAim Aim, float Reach = 0, float Width = 0, bool Cone = false);

/// <summary>One of the two choices a transformation brings.</summary>
/// <param name="Slot">The ability it makes better: 0, 1 or 2.</param>
public sealed record ArenaUpgrade(string Id, string Name, string About, int Slot);

/// <summary>A weapon of a stage's kit: on a mounting, so many copies.</summary>
public sealed record ArenaKit(Mounting Mounting, string Weapon, int Copies = 1);

/// <summary>What a line can be armed with, chosen before the match and kept for all of it.</summary>
/// <param name="Kits">The weapons at each stage.</param>
/// <param name="Fire">The damage a second the whole kit deals at each stage, before levels and Mks.</param>
/// <param name="Rate">What the kit's reloads are multiplied by at each stage.</param>
/// <param name="Great">A great ability of its own, in place of the line's.</param>
public sealed record ArenaVariant(string Id, string Name, IReadOnlyList<IReadOnlyList<ArenaKit>> Kits, IReadOnlyList<float> Fire,
    IReadOnlyList<float>? Rate = null, ArenaSkill? Great = null);

/// <summary>A machine of a line: what the hero is from its level on.</summary>
/// <param name="Size">Its size against its model's: the arena's own, so that a line grows with its stages.</param>
public sealed record ArenaStage(string Chassis, int HitPoints, int Armour, float Repair, float Speed, float Size = 1);

/// <summary>A line of three machines a hero grows along (user 2026-12-27: "Ich möchte doch nur 3 Stufen haben").</summary>
/// <param name="Upgrades">The two choices of the second stage, then the two of the third.</param>
public sealed record ArenaLine(string Id, string Name, string Role, string About, IReadOnlyList<ArenaStage> Stages, IReadOnlyList<ArenaSkill> Skills,
    IReadOnlyList<ArenaVariant> Variants, IReadOnlyList<IReadOnlyList<ArenaUpgrade>> Upgrades)
{
    /// <summary>The chassis it begins on, by which a hero of the match names its line.</summary>
    public string Chassis => Stages[0].Chassis;

    public ArenaVariant Variant(string? id) => Variants.FirstOrDefault(v => v.Id == id) ?? Variants[0];

    /// <summary>An ability of the line as a variant has it.</summary>
    public ArenaSkill Skill(int slot, ArenaVariant variant) => slot == 2 && variant.Great is { } great ? great : Skills[slot];
}

/// <summary>
/// The lines of an arena whose heroes grow (<see cref="ArenaOptions.Growth"/>): seven of three machines each, their variants, their
/// abilities and the choices on the way (docs/KAMPF-PLAN.md, approved by the user 2026-12-27; the builder came back 2026-12-28).
/// </summary>
public static class ArenaLines
{
    /// <summary>The level each stage begins at.</summary>
    public static readonly IReadOnlyList<int> From = [1, 5, 9];

    public const int Stages = 3;

    /// <summary>The stage from which the great ability can be used.</summary>
    public const int GreatFrom = 1;

    /// <summary>What a stage's abilities deal against the first's: they keep up with the weapons.</summary>
    public static readonly IReadOnlyList<float> SkillShare = [1, 1.4f, 1.9f];

    /// <summary>The load and power a stage has beyond its weapons', for modules and an ability.</summary>
    public static readonly IReadOnlyList<int> Spare = [12, 16, 20];

    /// <summary>What raising all of a hero's weapons to Mk II and Mk III costs.</summary>
    public static readonly IReadOnlyList<int> WeaponPrices = [450, 900];

    public static int StageAt(int level) => level >= From[2] ? 2 : level >= From[1] ? 1 : 0;

    private const Mounting Left = Mounting.Left, Right = Mounting.Right, Top = Mounting.Top, Auto1 = Mounting.Auto1, Auto2 = Mounting.Auto2;

    private static ArenaKit[] Sides(string weapon, int copies = 1) => [new(Left, weapon, copies), new(Right, weapon, copies)];

    private static ArenaKit[] Topped(ArenaKit[] sides, string weapon, int copies = 1) => [.. sides, new(Top, weapon, copies)];

    /// <summary>The two upper guns on the Paladin's shoulders.</summary>
    private static ArenaKit[] Shoulders(ArenaKit[] sides, string weapon) => [.. sides, new(Auto1, weapon), new(Auto2, weapon)];

    public static readonly IReadOnlyList<ArenaLine> All =
    [
        new("grunt", "Grunt", "All-rounder", "Holds a lane, takes cover behind its plate and breaks through.",
            [new("grunt3", 245, 85, 2.0f, 14), new("grunt4", 285, 100, 2.2f, 13.5f), new("grunt5", 330, 125, 2.5f, 12.5f)],
            [
                new("grenade", "Grenade", "Bursts where it lands and hurts all enemies near. Its blast grows with each stage.", 8, ArenaAim.Place, 35, 6),
                new("plate", "Shield plate", "For 3 s nothing from the front gets through.", 14, ArenaAim.Self),
                new("charge", "Assault", "Storms ahead and throws enemies aside. Whoever hits a wall is stunned.", 45, ArenaAim.Way, 25, 3.5f),
            ],
            [
                new("bolter", "Bolters", [Sides("HEAVY_BOLTER1"), Topped(Sides("HEAVY_BOLTER2"), "BOLTER"), Topped(Sides("HEAVY_BOLTER2"), "HEAVY_BOLTER2")], [21, 31, 44]),
                new("electric", "Electric charge", [Sides("ELECTRIC_CHARGE"), Topped(Sides("ELECTRIC_CHARGE"), "ELECTRIC_CHARGE"), Topped(Sides("ELECTRIC_CHARGE", 2), "ELECTRIC_CHARGE", 2)], [27, 40, 56]),
                new("flame", "Flame throwers", [Sides("FLAME_THROWER2"), Topped(Sides("FLAME_THROWER2"), "FLAME_THROWER2"), Topped(Sides("FLAME_THROWER2", 2), "FLAME_THROWER2", 2)], [29, 43, 60]),
            ],
            [
                [new("grenade2", "Heavy grenade", "The blast reaches half as far again.", 0), new("plate2", "Wide plate", "The plate covers the sides as well.", 1)],
                [new("charge2", "Bulldozer", "The assault goes 40 m.", 2), new("charge3", "Battering ram", "Troops in the way of the assault are destroyed.", 2)],
            ]),
        new("reaper", "Reaper", "Fast duellist", "Quick on its legs, strong from behind, brings down lone enemies.",
            [new("reaper3", 185, 65, 2.0f, 17), new("reaper4", 215, 75, 2.2f, 16.5f), new("reaper5", 250, 90, 2.5f, 15.5f)],
            [
                new("step", "Side step", "Jumps 10 m the way it drives. Its weapons hit 30 % harder for 1.5 s.", 7, ArenaAim.Way, 10, 1.5f),
                new("blade", "Blade strike", "Cuts all enemies close in front, twice as hard from behind.", 12, ArenaAim.Way, 9, 50, Cone: true),
                new("leap", "Leap", "Leaps up to 40 m, hurts and slows where it lands. A kill halves the wait.", 50, ArenaAim.Place, 40, 8),
            ],
            [
                new("plasma", "Plasma guns", [Sides("PLASMA_RIFLE"), Sides("PLASMA_CANNON1"), Topped(Sides("PLASMA_CANNON2"), "PLASMA_RIFLE")], [18, 30, 42]),
                new("machinegun", "Machine guns", [Sides("AUTO_CANNON"), Sides("AUTO_CANNON", 2), Topped(Sides("AUTO_CANNON", 3), "AUTO_CANNON")], [19, 29, 41]),
            ],
            [
                [new("step2", "Second step", "A second side step right after the first.", 0), new("blade2", "Long blades", "The blade strike reaches 13 m.", 1)],
                [new("leap2", "Hunter", "A kill readies the leap at once.", 2), new("leap3", "Impact", "The leap's landing covers twice the area.", 2)],
            ]),
        new("knight", "Knight", "Bulwark", "Stands in front of its team and burns down what comes near.",
            [new("knight4", 285, 115, 2.5f, 13, 0.72f), new("knight5", 330, 135, 2.7f, 13, 1.15f), new("knight6", 385, 160, 3.0f, 12.5f)],
            [
                new("burn", "Jet burn", "Jets back and leaves a trail of fire. Hot plates take 15 % more damage.", 10, ArenaAim.Way, 16, 3),
                new("mantle", "Energy mantle", "For 4 s takes up damage worth a quarter of its life. What holds shortens the great ability's wait.", 16, ArenaAim.Self),
                new("overload", "Overload", "Fires twice as fast for 6 s, then the weapons cool down for 3 s.", 55, ArenaAim.Self),
            ],
            [
                new("plasma", "Plasma cannons", [Sides("PLASMA_CANNON2"), Topped(Sides("PLASMA_CANNON2"), "PLASMA_CANNON2"), Shoulders(Sides("PLASMA_CANNON2"), "PLASMA_CANNON2")], [16.5f, 25, 35],
                    Great: new("beam", "Steady beam", "Readies a beam through everything 45 m ahead. Hold fire to burn, for 2.5 s at most; it stands still and turns slowly.", 55, ArenaAim.Way, 45, 1.5f)),
                new("launcher", "Launchers", [Sides("MULTI_LAUNCHER3"), Topped(Sides("MULTI_LAUNCHER4"), "MULTI_LAUNCHER4"), Shoulders(Sides("MULTI_LAUNCHER4"), "MULTI_LAUNCHER4")], [14, 21.5f, 30]),
            ],
            [
                [new("burn2", "Long glow", "The fire burns for 7 s.", 0), new("mantle2", "Thick mantle", "The mantle takes up half as much again.", 1)],
                [new("great2", "Sustained fire", "The great ability lasts a third longer.", 2), new("mantle3", "Team shield", "Allies within 8 m get a mantle too.", 1)],
            ]),
        new("ballista", "Ballista", "Siege", "Hits from far away and brings turrets down. Weak up close.",
            [new("ballista3", 225, 90, 2.1f, 13), new("ballista4", 260, 105, 2.3f, 12), new("ballista5", 305, 130, 2.6f, 11)],
            [
                new("recoil", "Recoil shot", "The next shot also throws enemies close in front back 6 m and itself 8 m.", 12, ArenaAim.Way, 12, 35, Cone: true),
                new("anchor", "Anchor", "Locked down it shoots further and faster and takes less damage, but cannot move.", 0, ArenaAim.Self),
                new("carpet", "Rocket carpet", "Rockets come down on a strip of 40 m from front to back.", 55, ArenaAim.Place, 75, 6),
            ],
            [
                new("missiles", "Missiles", [[new(Top, "MULTI_LAUNCHER1")], Sides("MULTI_LAUNCHER2"), Topped(Sides("AUTO_CANNON"), "MULTI_LAUNCHER2", 2)], [19, 28, 40]),
                new("plasma", "Plasma cannons", [[new(Top, "PLASMA_CANNON2")], Sides("PLASMA_CANNON2"), Topped(Sides("AUTO_CANNON"), "PLASMA_CANNON2", 2)], [17, 25.5f, 36]),
            ],
            [
                [new("anchor2", "Quick anchor", "It locks down in 1 s.", 1), new("recoil2", "Strong push", "The recoil shot throws enemies back 10 m.", 0)],
                [new("carpet2", "Broad carpet", "The strip is 18 m wide.", 2), new("carpet3", "Second wave", "A weaker wave follows after 2 s.", 2)],
            ]),
        new("tactician", "Tactician", "Support", "Blocks the enemy's abilities and keeps its team going.",
            [new("overseer3", 215, 75, 2.3f, 15), new("commander5", 245, 85, 2.5f, 15), new("commander6", 285, 100, 2.8f, 14.5f)],
            [
                new("jam", "Jamming pulse", "Hits the first enemy in its way, marks it and blocks its abilities for 1.5 s.", 10, ArenaAim.Way, 45, 1.5f),
                new("workshop", "Repair field", "Repairs allies within 10 m for 5 s, half as much while they are hit.", 18, ArenaAim.Self, 0, 10),
                new("ion", "Ion strike", "The ion cannon comes down after 1.8 s and burns outwards, very hard in the middle.", 70, ArenaAim.Place, 60, 12),
            ],
            [
                new("pulse", "Pulse guns", [Sides("PULSE_RIFLE"), Sides("PULSE_CANNON"), Topped(Sides("PULSE_CANNON"), "PULSE_RIFLE")], [15.5f, 25, 34]),
                // User 2026-12-28: "ob man nur die Impulskanone nehmen möchte oder ob man eine Heilungskanone nimmt".
                new("heal", "Pulse gun and healing gun", [[new(Left, "PULSE_RIFLE"), new(Right, "SUPERCHARGE_ADVANCED")], [new(Left, "PULSE_CANNON"), new(Right, "SUPERCHARGE_SUPER")],
                    [new(Left, "PULSE_CANNON"), new(Right, "SUPERCHARGE_SUPER"), new(Top, "PULSE_RIFLE")]], [10, 16, 22]),
            ],
            [
                [new("jam2", "Chain pulse", "The pulse jumps to a second enemy.", 0), new("workshop2", "Mobile workshop", "The repair field moves along.", 1)],
                [new("ion2", "Double strike", "Two smaller strikes in place of one.", 2), new("workshop3", "Emergency power", "Allies in the field ready their abilities twice as fast.", 1)],
            ]),
        new("spy", "Spies", "Saboteur", "Unseen from afar until it attacks. Infects, lays mines and turns the enemy's troops.",
            [new("spy3", 175, 60, 1.9f, 17.5f), new("spy5", 200, 70, 2.1f, 18, 1.3f), new("phantom6", 230, 80, 2.4f, 17, 0.7f)],
            [
                new("mines", "Mines", "Lays a mine, up to three in store and nine on the ground. Enemies see them only from 12 m.", 8, ArenaAim.Place, 14, 5),
                new("smoke", "Smoke", "For 5 s nobody can be picked out in the cloud.", 16, ArenaAim.Self, 0, 10),
                new("takeover", "Takeover", "Up to four enemy troops fight for you for 20 s, then they fall.", 60, ArenaAim.Place, 45, 12),
            ],
            [
                new("virus", "Virus", [[new(Top, "VIRUS")], Sides("VIRUS"), Sides("VIRUS")], [7, 11, 16], Rate: [1, 1, 0.5f]),
                new("pulse", "Pulse guns", [[new(Top, "PULSE_RIFLE")], Sides("PULSE_RIFLE"), Sides("PULSE_CANNON")], [13, 20, 28]),
            ],
            [
                [new("mines2", "Sticky mines", "The mines slow what they hit.", 0), new("smoke2", "Dense smoke", "The cloud reaches 14 m.", 1)],
                [new("takeover2", "Bigger pack", "Up to six troops.", 2), new("takeover3", "Long leash", "They stay for 30 s.", 2)],
            ]),
        // User 2026-12-28: the Dozer back in the arena, "der kann halt nicht so gut kämpfen, aber ist ja nicht schlimm".
        new("dozer", "Dozer", "Builder", "Weak in a duel, strong where it has built: its own turrets, a wall and those of its team.",
            [new("dozer1", 235, 90, 2.4f, 14), new("behemoth4", 275, 105, 2.6f, 13.5f), new("titan6", 330, 130, 2.9f, 12.5f)],
            [
                new("turret", "Gun turret", "Builds a turret in 2.5 s that stands for 40 s, two at most. Drive away or be stunned and it is lost.", 12, ArenaAim.Place, 14, 4),
                new("wall", "Steel wall", "A wall 14 m wide rises for 10 s. Nobody drives or shoots through it until it is shot down.", 18, ArenaAim.Way, 8, 7),
                new("alarm", "Red alert", "For 8 s turrets and troops of its team within 40 m fire half as fast again and are repaired.", 60, ArenaAim.Self, 0, 40),
            ],
            [
                new("bolter", "Bolters", [[new(Top, "BOLTER")], [new(Top, "HEAVY_BOLTER1")], [new(Top, "HEAVY_BOLTER2")]], [13, 20, 28]),
                new("electric", "Electric charge", [[new(Top, "ELECTRIC_CHARGE")], [new(Top, "ELECTRIC_CHARGE", 2)], [new(Top, "ELECTRIC_CHARGE", 3)]], [18, 27, 38]),
            ],
            [
                [new("turret2", "Third turret", "Up to three turrets stand at once.", 0), new("wall2", "Long wall", "The wall is 22 m wide.", 1)],
                [new("turret3", "Heavy turrets", "Turrets take and deal half as much again.", 0), new("alarm2", "Long alert", "The alert lasts 12 s.", 2)],
            ]),
    ];

    public static ArenaLine? Find(string? id) => All.FirstOrDefault(l => l.Id == id);

    /// <summary>The line a chassis is a stage of, or null.</summary>
    public static ArenaLine? Of(string? chassis) => All.FirstOrDefault(l => l.Stages.Any(s => s.Chassis == chassis));

    /// <summary>The line that begins on a chassis, as a hero names it, or null.</summary>
    public static ArenaLine? Starting(string? chassis) => All.FirstOrDefault(l => l.Chassis == chassis);

    /// <summary>What a hero of a line is at a stage: the arena's machine with the stage's values, strong enough for its weapons and some more.</summary>
    public static ArenaMachine Machine(ArenaLine line, ArenaVariant variant, int stage)
    {
        var (row, kit) = (line.Stages[stage], variant.Kits[stage]);
        var weapons = kit.Select(k => (Weapon: WiredCatalogue.FindWeapon(k.Weapon)!, k.Copies)).ToList();
        return new ArenaMachine(row.Chassis, line.Role, row.HitPoints, row.Armour, row.Repair, row.Speed, 1,
            weapons.Sum(w => w.Weapon.Load * w.Copies) + Spare[stage], weapons.Sum(w => w.Weapon.Power * w.Copies) + Spare[stage])
        {
            Size = row.Size, Kit = kit, Fire = variant.Fire[stage], Rate = variant.Rate?[stage] ?? 1,
        };
    }

    /// <summary>The first stage's weapons, as every hero of the variant enters the match.</summary>
    public static IReadOnlyList<BattleItem> StartKit(ArenaVariant variant) =>
        [.. variant.Kits[0].Select(k => new BattleItem(k.Weapon, WiredSlot.Weapon(k.Mounting), 1, k.Copies))];
}

/// <summary>The numbers of the abilities; what a stage and a level add comes on top.</summary>
public static class ArenaPower
{
    public const float GrenadeFuse = 0.8f, GrenadeDamage = 55, GrenadeWider = 1.5f;

    /// <summary>How much farther a grenade's blast reaches with each stage, metres.</summary>
    public const float GrenadeGrows = 1.5f;
    public const float PlateTime = 3, PlateCos = 0.5f, WidePlateCos = -0.17f;
    public const float ChargeSpeed = 36, ChargeDamage = 70, ChargeLonger = 40, ChargePush = 6, ChargeStun = 0.8f, ChargeMargin = 1.5f;
    public const float StepTime = 0.22f, StepBoost = 0.3f, StepBoostTime = 1.5f, StepAgain = 4, StepGap = 0.35f;
    public const float BladeDamage = 80, BladeLonger = 13;
    public const float LeapTime = 0.9f, LeapDamage = 120, LeapSlow = 0.4f, LeapSlowTime = 1.5f, LeapWider = 1.414f;
    public const float BurnDash = 0.45f, BurnAhead = 5;
    public const float BurnTime = 4, BurnLonger = 7, BurnDamage = 22, Heat = 0.15f, HeatTime = 1.5f;
    public const float MantleTime = 4, MantleShare = 0.25f, MantleThicker = 1.5f, MantleSlow = 0.35f, MantleSlowTime = 1, MantleBack = 12, TeamReach = 8, TeamPart = 0.6f;
    public const float OverloadTime = 6, OverloadRate = 0.5f, OverloadCool = 3, GreatLonger = 1.333f;
    /// <summary>How long the ability made ready waits for the shot that sets it off; let go by, it costs nothing.</summary>
    public const float ArmedTime = 8;

    /// <summary>The least a beam burns, though the trigger is let go at once.</summary>
    public const float BeamLeast = 0.4f;
    public const float BeamTime = 2.5f, BeamDamage = 90, BeamTurn = 40;
    public const float RecoilDamage = 60, RecoilPush = 6, RecoilPushMore = 10, RecoilBack = 8, RecoilTime = 0.3f;
    public const float AnchorTime = 2, AnchorQuick = 1, AnchorRange = 1.15f;
    public const float CarpetDelay = 1.5f, CarpetLength = 40, CarpetWider = 9, CarpetDamage = 130, CarpetSpread = 0.8f, CarpetAgain = 2, CarpetAgainShare = 0.6f;
    public const int CarpetSteps = 5;
    public const float JamDamage = 30, JamTime = 1.5f, JamMark = 6, JamJump = 15;
    public const float WorkshopTime = 5, WorkshopMend = 0.05f, WorkshopHit = 1;
    /// <summary>How long the ion cannon's column takes to grow out to its reach; each machine is hit as it gets there.</summary>
    public const float IonGrow = 1.6f;
    public const float IonDelay = 1.8f, IonInner = 7, IonDamage = 240, IonOuterShare = 0.5f, IonTwinShare = 0.65f, IonTwinSize = 0.75f, IonTwinAfter = 0.9f, IonTwinApart = 9;
    public const int MineStock = 3, MostMines = 9;
    public const float MineDamage = 55, MineGap = 0.6f, MineSeen = 12, MineSlow = 0.4f, MineSlowTime = 2;
    public const float SmokeTime = 5, SmokeWider = 14, SmokeNear = 6;
    public const int Taken = 4, TakenMore = 6;
    public const float TakenTime = 20, TakenLonger = 30;

    /// <summary>
    /// The tactician's healing gun: what it mends a second at each stage, more with the level and each Mk, less on a machine just
    /// hit; how far it reaches, and how far beside the sight an ally may stand to be taken, and to be kept.
    /// </summary>
    public static readonly IReadOnlyList<float> HealRate = [10, 14, 19];
    public const float HealPerMk = 0.15f, HealHit = 0.6f, HealReach = 45, HealCos = 0.94f, HealKeepCos = 0.8f;

    /// <summary>The spies' cloak: how near an enemy sees through it.</summary>
    public const float CloakReach = 14;

    public const int Turrets = 2, TurretsMore = 3;
    public const float TurretTime = 40, TurretHitPoints = 210, TurretArmour = 25, TurretFire = 22, TurretRange = 42, TurretStrong = 1.5f, TurretRoom = 4, TurretFromCore = 28;
    public const int TurretCredits = 20, TurretXp = 20;
    /// <summary>How long a turret takes to build, and how far from it its builder may go meanwhile.</summary>
    public const float TurretBuild = 2.5f, TurretLeash = 20;

    /// <summary>How much bigger a turret stands with each stage of its builder.</summary>
    public const float TurretGrows = 0.25f;
    public const float WallTime = 10, WallThick = 1.5f, WallWider = 11, WallHitPoints = 420;
    public const float AlarmTime = 8, AlarmLonger = 12, AlarmHaste = 0.5f, AlarmMend = 0.03f, AlarmMendTower = 0.01f;

    /// <summary>Nobody is incapacitated longer than this at once, and then not again for a while.</summary>
    public const float MostStun = 1, StunGuard = 6;

    /// <summary>What a hero due for its next stage needs: unharmed so long, or at home; how long it changes, and how fast it drives meanwhile.</summary>
    public const float ChangeQuiet = 3, ChangeTime = 1.5f, ChangePace = 0.5f;

    /// <summary>What the virus drains of a hero in a growing arena against Wired: there it lasts all of a duel.</summary>
    public const float VirusShare = 0.5f;

    /// <summary>How far the shortest weapons reach in a growing arena, where they are a hero's only ones all match.</summary>
    public const float ShortReach = 21;
}
