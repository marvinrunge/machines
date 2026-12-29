namespace Machines.Sim.Survival;

/// <summary>How hard a Wired run is.</summary>
public enum WiredDifficulty
{
    Normal,
    Hard,
    Hardcore,
}

/// <summary>
/// The numbers of the survival mode Wired, the remake's own addition: nothing here comes from the original game. They
/// are starting values, to be tuned with the bench; the catalogues hold the numbers of each item.
/// </summary>
public static class WiredBalance
{
    // ---- the hero ---------------------------------------------------------------------------------

    /// <summary>How much tougher the hero is than an enemy of the same type: hit points and armour on the chassis' data.</summary>
    public const float HeroHitPoints = 3, HeroArmour = 3;

    /// <summary>Items an inventory holds, not counting what the hero wears.</summary>
    public const int InventoryLimit = 24;

    public const int AbilitySlots = 2, ChipSockets = 6;

    /// <summary>The highest Mk of a weapon; a module's prices say how far it goes.</summary>
    public const int MostMk = 3;

    /// <summary>What each Mk above the first adds to a weapon's damage and takes off its reload.</summary>
    public const float DamagePerMk = 0.2f, ReloadPerMk = 0.08f;

    /// <summary>What the steps to Mk 2 and Mk 3 of a weapon cost, in percent of its price.</summary>
    public static readonly IReadOnlyList<int> WeaponUpgradePercent = [80, 130];

    /// <summary>The most load allowed, as a share of the capacity: above it the hangar refuses.</summary>
    public const float MostLoad = 1.5f;

    /// <summary>What overload costs in speed, acceleration and turning for all of the capacity it is over: 6 % for each 10 %.</summary>
    public const float OverloadCost = 0.6f;

    /// <summary>However many coolers it carries, a weapon's reload does not fall below this share.</summary>
    public const float LeastReload = 0.4f;

    /// <summary>The degrees a driven machine's rounds can stray for each point of inaccuracy: 3.2 on a Grunt 1, 2 m at 35 m.</summary>
    public const float StrayPerPoint = 0.08f;

    /// <summary>The dash's cooldown in seconds at Mk 1 to Mk 3 of the thrusters.</summary>
    public static readonly IReadOnlyList<float> DashCooldowns = [12, 9, 6];

    /// <summary>How long a dash lasts and how fast it throws the hero: about 16 m.</summary>
    public const float DashTime = 0.35f, DashSpeed = 45;

    // ---- abilities --------------------------------------------------------------------------------

    /// <summary>How long a machine turned by the hero fights for it before it goes back.</summary>
    public const float TreacheryTime = 30;

    /// <summary>How far from the aim point a machine still counts as aimed at, for the orb.</summary>
    public const float TreacheryAim = 12;

    /// <summary>The lightning of a discharge: how many arcs run out from the hero, and what each does where it ends.</summary>
    public const int DischargeArcs = 12, DischargeDamage = 40;

    /// <summary>What a supercharge gives back, as a share of each machine's hit points.</summary>
    public const float SuperchargeHeal = 0.4f;

    /// <summary>What a critical hit is multiplied by, and the most a hero can have of each value of <see cref="HeroGear"/>.</summary>
    public const float CritDamage = 1.75f, MostCrit = 0.6f, MostPierce = 0.6f, MostHaste = 0.35f, MostArea = 0.4f, MostDuration = 0.5f;

    /// <summary>The mines a minefield lays, and the most of a hero's that may lie on the ground: an open hangar holds the wave back, not the cooldown.</summary>
    public const int MinesLaid = 5, MostMines = 15;

    /// <summary>How far ahead of the hero a minefield's middle lies, and how far apart its mines are.</summary>
    public const float MinesAhead = 12, MineGap = 7;

    // ---- chips ------------------------------------------------------------------------------------

    /// <summary>However short the reloads, fire counts as unbroken with no longer between rounds than this, or this share of the slowest reload.</summary>
    public const float FireGap = 1.5f, FireGapShare = 1.25f;

    /// <summary>How long after a hit reactive armour takes something off the next.</summary>
    public const float ReactiveTime = 4;

    /// <summary>How long after the last hit the hero counts as out of fire.</summary>
    public const float OutOfFireTime = 5;

    /// <summary>How often the hero calls on the squad to cover it, in seconds.</summary>
    public const float CoverEvery = 3;

    // ---- the economy ------------------------------------------------------------------------------

    /// <summary>How near the hero comes to a wreck to collect it, in metres, and what a glider's reach is in shares of that.</summary>
    public const float PickupReach = 3, GliderPickup = 1.5f;

    /// <summary>The share of their worth that wrecks still lying bring when the next wave sweeps them up.</summary>
    public const float SweepShare = 0.5f;

    /// <summary>The share of what was paid that selling brings.</summary>
    public const int SellPercent = 50;

    /// <summary>The offers in the shop, and those of a run whose modules make a build of its own (<see cref="MatchOptions.Builds"/>): two more,
    /// so that the weapons do not grow rare among twice as many modules.</summary>
    public const int OfferSize = 8, BuildsOfferSize = 10;

    /// <summary>What another offer costs, once per intermission.</summary>
    public const int RerollCost = 25;

    /// <summary>The pod's hit points one BMU mends.</summary>
    public const int PodHitPointsPerBmu = 2;

    /// <summary>How near the pod the hero must stand for the hangar, in metres from its walls.</summary>
    public const float PodReach = 40;

    /// <summary>The free BOLTER and the chassis every hero starts with.</summary>
    public const string StartWeapon = "BOLTER", StartChassis = "grunt1";

    /// <summary>All prices in the hangar, in percent of the catalogue's, at a difficulty.</summary>
    public static int PricePercent(WiredDifficulty difficulty) => difficulty switch
    {
        WiredDifficulty.Hard => 115,
        WiredDifficulty.Hardcore => 130,
        _ => 100,
    };

    /// <summary>A catalogue price at a difficulty, to the nearest BMU.</summary>
    public static int Priced(int price, WiredDifficulty difficulty) => (price * PricePercent(difficulty) + 50) / 100;

    /// <summary>The BMUs a hero has to spend at creation, before any start chassis' price.</summary>
    public static int StartCapital(WiredDifficulty difficulty) => difficulty switch
    {
        WiredDifficulty.Hard => 110,
        WiredDifficulty.Hardcore => 80,
        _ => 150,
    };

    /// <summary>The spare bodies a run starts with.</summary>
    public static int SpareBodies(WiredDifficulty difficulty) => difficulty switch
    {
        WiredDifficulty.Hard => 1,
        WiredDifficulty.Hardcore => 0,
        _ => 2,
    };

    /// <summary>What the hero and the machines round it get back between waves near the pod, as a share of their maximum each second.</summary>
    public const float FreeRepair = 0.1f;

    /// <summary>A boss always leaves a crate, an elite this many times in a hundred.</summary>
    public const int EliteLootPercent = 15;

    /// <summary>How often a crate holds a chip, as long as there is one left to find.</summary>
    public const int CrateChipPercent = 20;

    /// <summary>The waves from which a crate's weapon or module may come a Mk higher, each time this many times in a hundred.</summary>
    public static readonly IReadOnlyList<int> CrateMkFrom = [10, 20];

    public const int CrateMkPercent = 30;

    // ---- waves ------------------------------------------------------------------------------------

    /// <summary>
    /// Seconds before the first wave and between waves. Hardly any before the first, a moment to look round after the
    /// loading screen: the hero was fitted out in the hangar of the creation, and the first group takes half a minute to
    /// get there anyway.
    /// </summary>
    public const float PrepareTime = 5, IntermissionTime = 30;

    /// <summary>What "Ready" pays for each second of an intermission saved.</summary>
    public const int ReadyBonus = 2;

    /// <summary>The budget of the first wave in machine cost, and what each wave multiplies it by.</summary>
    public const float FirstBudget = 40, BudgetGrowth = 1.17f;

    /// <summary>What a difficulty multiplies a wave's budget by.</summary>
    public static float BudgetShare(WiredDifficulty difficulty) => difficulty switch
    {
        WiredDifficulty.Hard => 1.3f,
        WiredDifficulty.Hardcore => 1.6f,
        _ => 1,
    };

    /// <summary>A wave's budget. Multiplied out step by step, as powers differ from one machine to the next.</summary>
    public static float Budget(int wave, WiredDifficulty difficulty)
    {
        var budget = FirstBudget;
        for (var i = 1; i < wave; i++)
            budget *= BudgetGrowth;
        return budget * BudgetShare(difficulty);
    }

    /// <summary>
    /// The first waves bring at least this many machines, each the weaker for it (WiredDirector.Crowded), up to this wave.
    /// The budget buys a single Grunt for each of the first four waves on Normal.
    /// </summary>
    public const int CrowdSize = 4, CrowdUntil = 4;

    /// <summary>In how many groups such a crowd arrives, and the seconds between its first and its last.</summary>
    public const int CrowdGroups = 2, CrowdSpread = 20;

    /// <summary>How strong such a crowd is together against what the budget bought: as one Grunt in the first wave, rising with each.</summary>
    public static float CrowdStrength(int wave) => 1 + 0.1f * (wave - 1);

    /// <summary>
    /// From this wave on a wave without a boss is a brisk one (<see cref="Brisk"/>): it comes as a crowd too, from nearer
    /// and closer together. A tester of 0.7.6 found Wired too slow with too few machines: waves 6 to 14 bought two or
    /// three, which came one by one from up to 1200 m off over a minute and a half, about one alive at a time and the
    /// first shot after 45 s. Waves 1 to 5 stay as they were: the fourth is a special one, often a storm, and the bench's
    /// Hard and Hardcore runs ended sooner when it came closer together.
    /// </summary>
    public const int BriskFrom = 6;

    /// <summary>
    /// Whether a wave is a brisk one: from <see cref="BriskFrom"/> on, a boss's wave keeps its long walk and its minute and
    /// a half. A run whose options say no <see cref="WiredOptions.BriskWaves"/> (one recorded before them) has none.
    /// </summary>
    public static bool Brisk(int wave, bool briskWaves = true) => briskWaves && wave >= BriskFrom && !WiredDirector.IsBossWave(wave);

    /// <summary>
    /// The fewest machines a brisk wave brings: five from wave 6, one more each four waves. What the budget bought comes
    /// as that many, together <see cref="BriskStrength"/> times as strong and worth what the bought ones were.
    /// </summary>
    public static int BriskCrowd(int wave) => 4 + (wave - 1) / 4;

    /// <summary>
    /// The same for a run of <paramref name="heroes"/> heroes: larger by the square root of what its budget is larger
    /// (<see cref="CoopFoes"/>), so that a co-op wave is crowded and thinned too and not merely quicker at full strength:
    /// six at wave 6 for two heroes, eight for four. In the bench's runs of four heroes a crowd as much larger as the budget
    /// (fourteen) lost 46 of the 71 runs that got past wave 5 in waves 6 to 9, against 17 before; with the square root 17.
    /// For one hero <see cref="BriskCrowd(int)"/>.
    /// </summary>
    public static int BriskCrowd(int wave, int heroes) =>
        heroes > 1 ? Math.Min(MostInWaveFor(heroes), (int)MathF.Round(BriskCrowd(wave) * MathF.Sqrt(CoopFoes(heroes)))) : BriskCrowd(wave);

    /// <summary>
    /// How strong a brisk wave's crowd is together against what the budget bought. In the bench's runs a crowd as strong
    /// as bought ended Normal runs one and a half waves sooner; at half of it they end where they did.
    /// </summary>
    public const float BriskCrowdStrength = 0.5f;

    /// <summary>
    /// How strong a brisk wave is together against what its budget bought, <paramref name="bought"/> machines against the
    /// <paramref name="crowd"/> it comes as at least (<see cref="BriskCrowd(int, int)"/>): <see cref="BriskCrowdStrength"/>
    /// while it bought no more than that crowd, then growing with what it bought, until at twice the crowd it is as strong
    /// as bought. A wave that already brings twice the crowd is busy enough and is not thinned, and one machine more never
    /// doubles a wave, as it did when the thinning stopped at once where the crowd was bought (wave 9: five bought came as
    /// six of 2.5 together, six bought as six of 6).
    /// </summary>
    public static float BriskStrength(int bought, int crowd) => MathF.Min(1, BriskCrowdStrength * MathF.Max(1, bought / (float)crowd));

    /// <summary>The most machines a wave's budget buys.</summary>
    public const int MostInWave = 60;

    /// <summary>
    /// What a run of <paramref name="heroes"/> heroes multiplies a wave's budget, the reinforcements' budget and
    /// <see cref="MostInWave"/> by: a starting value for co-op (online plan P5 tunes it). Only asked for more than one hero.
    /// </summary>
    public static float CoopFoes(int heroes) => 1 + 0.6f * (heroes - 1);

    /// <summary>What a run of <paramref name="heroes"/> heroes multiplies a boss's hit points by: a starting value for co-op. Only asked for more than one hero.</summary>
    public static float CoopBoss(int heroes) => 1 + 0.5f * (heroes - 1);

    /// <summary>The most machines a wave's budget buys in a run of <paramref name="heroes"/> heroes: <see cref="MostInWave"/> for one, more for more.</summary>
    public static int MostInWaveFor(int heroes) => heroes > 1 ? (int)(MostInWave * CoopFoes(heroes)) : MostInWave;

    /// <summary>The most machines that arrive together, and the groups a wave is split into if it has the machines for it.</summary>
    public const int GroupSize = 4, FewestGroups = 3;

    /// <summary>The seconds between a wave's first group and its last, at least and at most.</summary>
    public const int LeastSpread = 60, MostSpread = 90;

    /// <summary>The same for a brisk wave (<see cref="Brisk"/>): its last group is there within 25 to 40 s.</summary>
    public const int BriskLeastSpread = 25, BriskMostSpread = 40;

    /// <summary>
    /// How many tiers a wave draws on: the newest in the catalogue's order, and from the first wave of Wired's own machines
    /// on the dearest (<see cref="WiredDirector.Buy"/>).
    /// </summary>
    public const int TierSpread = 4;

    /// <summary>In how many cases out of a hundred a machine goes for the hero rather than the pod.</summary>
    public const int HunterPercent = 30;

    /// <summary>How often the idle get new orders and the director looks for machines that hang, in seconds.</summary>
    public const float OrdersEvery = 5;

    /// <summary>
    /// How long after the last group a machine that has neither moved nor been in fire may stand, in seconds, and how
    /// long after that even one that keeps busy is left to get there by itself.
    /// </summary>
    public const float StandingTime = 45, LastCall = 150;

    /// <summary>How far from the pod a machine that hung is set down.</summary>
    public const float PullDistance = 100;

    /// <summary>What a wave pays when it is cleared.</summary>
    public static int WaveBonus(int wave) => 20 + 8 * wave;

    // ---- special waves ----------------------------------------------------------------------------

    /// <summary>The first wave that can be special, and how often one is: every so many waves that have no boss.</summary>
    public const int SpecialFrom = 4, SpecialEvery = 3;

    /// <summary>The first wave a kind of special wave can come at: from then on the machines it needs are within the wave's means.</summary>
    public static int SpecialOpens(WiredSpecial special) => special switch
    {
        WiredSpecial.Spies => 6,
        WiredSpecial.Treason => 8,
        WiredSpecial.AirRaid => 9,
        WiredSpecial.Siege => 11,
        WiredSpecial.IonStorm => 12,
        _ => SpecialFrom,
    };

    /// <summary>How much darkness a night wave forces, from 0 to 1.</summary>
    public const float NightDarkness = 1;

    /// <summary>How many times as many machines a storm brings, and of how many kinds.</summary>
    public const int StormShare = 2, StormKinds = 2;

    /// <summary>The spies of a wave: the fewest, one more for each so many waves, and at most.</summary>
    public const int FewestSpies = 2, WavesPerSpy = 6, MostSpies = 5;

    /// <summary>The wave from which spies come at the higher level.</summary>
    public const int BetterSpiesFrom = 20;

    /// <summary>The seconds the spies have before the wave's fighters arrive.</summary>
    public const float SpyLead = 20;

    /// <summary>The ring of mines round the pod, in metres from its middle.</summary>
    public const float MineRingNear = 35, MineRingFar = 55;

    /// <summary>How far apart a spy lays the mines on the way, outside the ring.</summary>
    public const float MineRoadGap = 30;

    /// <summary>How many of a spy's mines in a hundred it lays on the way to the pod.</summary>
    public const int MinesOnTheWayPercent = 40;

    /// <summary>The fewest machines of an air raid and of a siege, whatever the budget.</summary>
    public const int FewestRaiders = 2, FewestBesiegers = 2;

    /// <summary>The wave from which a siege brings the bigger Ballistas, and the wave from which Colossi, which anchor at the pod.</summary>
    public const int BigSiegeFrom = 26, ColossusSiegeFrom = 50;

    /// <summary>How often an ion storm strikes, how long before each the warning stands, and how wide it is.</summary>
    public const float IonEvery = 25, IonWarning = 5, IonRadius = 40;

    /// <summary>In how many cases out of a hundred a strike goes for the hero rather than the pod.</summary>
    public const int IonOnHeroPercent = 60;

    // ---- where they come from ---------------------------------------------------------------------

    /// <summary>The least distance of a spawn point from the pod, and from another spawn point.</summary>
    public const float SpawnDistance = 250, SpawnGap = 60;

    /// <summary>How far in from the map's edge spawn points lie, and how far apart they are tried.</summary>
    public const float EdgeInset = 40, EdgeSpacing = 200;

    /// <summary>
    /// The ring of spawn points nearer the pod, so that the first waves need not walk from the map's edge (more than a
    /// kilometre on every arena, two minutes before the first shot): its radius, how many points are tried on it, and how
    /// much longer than the straight line the way from one may be.
    /// </summary>
    public const float RingRadius = 320, RingDetour = 1.8f;

    public const int RingPoints = 12;

    /// <summary>
    /// How far a wave's groups walk to the pod at most: near at first, from further with each wave, up to a ceiling.
    /// Growing by 80 m a wave the bench's runs ended a wave or two sooner; by 200 m they end about where they did.
    /// It goes by the way, not the straight line: on Oasis a place 480 m off across the river is a 1.7 km walk round it.
    /// </summary>
    public static float SpawnReach(int wave, bool briskWaves = true) => Brisk(wave, briskWaves) ? BriskSpawnReach : MathF.Min(400 + 200 * Math.Max(0, wave - 1), MostSpawnReach);

    /// <summary>The longest walk a group is given, from wave 5 on: further off, the wait for it is what the player gets.</summary>
    public const float MostSpawnReach = 1200;

    /// <summary>The longest walk a brisk wave's groups are given (<see cref="Brisk"/>); a boss's wave keeps <see cref="MostSpawnReach"/>.</summary>
    public const float BriskSpawnReach = 800;

    /// <summary>The fewest places a group chooses from, the nearest ones when the reach holds fewer.</summary>
    public const int FewestSpawnChoices = 3;

    // ---- elites and bosses ------------------------------------------------------------------------

    /// <summary>From this wave on this many in a hundred of a wave's machines are elites.</summary>
    public const int EliteFrom = 6, ElitePercent = 10;

    /// <summary>What makes an elite: its hit points and its weapons' damage multiplied by these.</summary>
    public const float EliteHitPoints = 2, EliteDamage = 1.25f;

    /// <summary>After this wave elites grow by this share with each wave.</summary>
    public const int EliteGrowthAfter = 30;

    public const float EliteGrowth = 0.04f;

    /// <summary>What a wave's elites have on top of the above.</summary>
    public static float EliteStrength(int wave) => 1 + EliteGrowth * Math.Max(0, wave - EliteGrowthAfter);

    /// <summary>Every so many waves a boss comes.</summary>
    public const int BossEvery = 5;

    /// <summary>What multiplies a boss's hit points each time the list comes round.</summary>
    public const float BossLapHitPoints = 1.6f;

    /// <summary>The most towers a boss that builds keeps standing, raised one after the other as it stands within reach of the pod.</summary>
    public const int BossTowers = 4;

    /// <summary>What a boss below half calls in: this share of the wave's budget, at least the given BMUs, in so many machines.</summary>
    public const float ReinforcementShare = 0.25f, LeastReinforcements = 80;

    public const int MostReinforcements = 6;

    // ---- death and score --------------------------------------------------------------------------

    /// <summary>Seconds from the hero's death to its new body standing at the pod.</summary>
    public const float RespawnTime = 6;

    /// <summary>What a wave cleared and a boss destroyed add to the score.</summary>
    public const int ScorePerWave = 150, ScorePerBoss = 500;

    /// <summary>The score in percent of its sum, at a difficulty.</summary>
    public static int ScorePercent(WiredDifficulty difficulty) => difficulty switch
    {
        WiredDifficulty.Hard => 150,
        WiredDifficulty.Hardcore => 200,
        _ => 100,
    };

    /// <summary>The score of a run so far: what was destroyed, waves, bosses and half of all the BMUs earned.</summary>
    public static long Score(WiredStats stats, WiredDifficulty difficulty) =>
        (stats.KillValue + (long)ScorePerWave * stats.WavesCleared + (long)ScorePerBoss * stats.BossesKilled + stats.BmusEarned / 2) * ScorePercent(difficulty) / 100;

    // ---- the squad --------------------------------------------------------------------------------

    /// <summary>The squadron bought escorts join.</summary>
    public const int EscortSquad = 1;

    /// <summary>What an escort costs, in percent of its hardware cost.</summary>
    public const int EscortPercent = 120;

    /// <summary>
    /// The wave from which the hangar sells Wired's own machines as escorts, long before the waves bring them: a Marshal
    /// may lead them, and the runs the balance aims at (to wave 20) stay as they were.
    /// </summary>
    public const int OwnEscortsFrom = 20;

    /// <summary>The escorts allowed at first, and at most.</summary>
    public const int SmallestSquad = 3, LargestSquad = 6;

    /// <summary>The waves that allow one escort more.</summary>
    public static readonly IReadOnlyList<int> SquadGrowsAt = [5, 10, 15];

    /// <summary>
    /// The escorts allowed when <paramref name="wave"/> is the wave coming or under way, with what chips add: never more than
    /// the largest squad. What the chassis adds (<paramref name="chassis"/>, the Marshal's) comes on top of that.
    /// </summary>
    public static int SquadLimit(int wave, int extra = 0, int chassis = 0) =>
        Math.Min(LargestSquad, SmallestSquad + SquadGrowsAt.Count(w => wave >= w) + extra) + chassis;

    // ---- the chassis' specials --------------------------------------------------------------------

    /// <summary>The hero's accuracy on a chassis whose machine has none in the data: the constructors and the spies.</summary>
    public const int NoAccuracy = 60;

    /// <summary>Old Iron's plough: the share of a hit from the front that it takes, and the cosine of the front's half-arc (60°).</summary>
    public const float PloughShare = 0.65f, PloughCos = 0.5f;

    /// <summary>Old Iron's ram: what it deals each machine it meets in a dash, how far beyond the overlap it pushes it, and the margin of a meeting.</summary>
    public const int RamDamage = 60;

    public const float RamPush = 2, RamMargin = 0.5f;

    /// <summary>How near its target must be for a machine of the waves, an escort or a bot on an Old Iron to dash at it.</summary>
    public const float RamReach = 16;

    /// <summary>The Harvester's kills: how near they must fall, and the share of its armour each gives back.</summary>
    public const float HarvestReach = 15, HarvestArmour = 0.06f;

    /// <summary>The Widow's lurk: seconds standing still, how far it may drift and still stand, and what its weapons' range and damage are multiplied by.</summary>
    public const float LurkStill = 1.5f, LurkDrift = 0.25f, LurkRange = 1.3f, LurkDamage = 1.4f;

    /// <summary>
    /// The Colossus' anchor: seconds to lock or release the tracks, what anchored multiplies range and reload by and divides
    /// damage taken by, and how long a machine of the waves stays anchored with nothing in reach.
    /// </summary>
    public const float AnchorTime = 2, AnchorRange = 1.4f, AnchorReload = 0.75f, AnchorArmour = 1.5f, AnchorIdle = 6;

    /// <summary>The Marshal: how near the squad must be, the accuracy and share of repair it gives, the escorts it adds, and the seconds between rallies.</summary>
    public const float FieldReach = 30, FieldAim = 15, FieldRepair = 0.3f, RallyCooldown = 40;

    public const int FieldSquad = 2;

    /// <summary>Towers: how far from the hero one is placed at most, how much faster than the original a hero builds, and how far from the pod's door none may stand.</summary>
    public const float TowerReach = 30, TowerBuildSpeed = 4, PodKeepOut = 12;

    /// <summary>The seconds between two mines a spy hero lays.</summary>
    public const float MineLayGap = 1;

    /// <summary>The Phantom: the seconds without firing after which it is hidden, and how near an enemy must come to see it all the same.</summary>
    public const float ShadowQuiet = 3, ShadowReach = 25;

    /// <summary>
    /// The geo locators' pulse: the seconds an enemy within the hero's scanner reach stays located, what a hit on it from
    /// an enemy of its is multiplied by meanwhile, and the seconds from one pulse to the next.
    /// </summary>
    public const float LocateTime = 10, LocateShare = 1.2f, LocateCooldown = 20;

    // ---- batteries --------------------------------------------------------------------------------

    /// <summary>The copies of one weapon a slot carries as a battery, by its <see cref="SlotSize"/>: whatever the weapon's own size.</summary>
    public static readonly IReadOnlyList<int> MostCopies = [1, 2, 3];

    /// <summary>The points of accuracy the hero loses for each barrel beyond the first of every battery: a knob for the balance, none for now.</summary>
    public const int BatteryAimLoss = 0;

    // ---- the gun follows the view -----------------------------------------------------------------

    /// <summary>
    /// How far a sighted driver's gun may stand off the line to where the driver looks, radians, and its round still go
    /// there: for the crumbs of float sums only, less than a pixel at the middle of the screen.
    /// </summary>
    public const float GunPlay = 0.001f;

    /// <summary>
    /// How far a Wired hero fighting on its own may have its gun line off its target when it opens fire, radians: the
    /// angle a machine turns to face its target to, so that one aiming with its hull can fire at a narrow target far off.
    /// </summary>
    public const float BotPlay = 0.05f;

    /// <summary>
    /// An automatic gun: how fast it turns on its mount, degrees a second; how far it may stand off its target and still fire,
    /// radians; how often it looks for a better target, seconds; and the share of its target's distance another must lie within.
    /// </summary>
    public const float AutoGunTurn = 150, AutoGunPlay = 0.1f, AutoGunLook = 0.5f, AutoGunNearer = 0.7f;

    /// <summary>
    /// The fastest a sighted Wired hero without an upper body turns its hull, and a hero bot without one turns to aim,
    /// degrees a second before gyros and overload: the upper bodies' BODY_TURN_RATE, so that no hull aims faster than a turret.
    /// </summary>
    public const float HullAimCap = 180;

    /// <summary>A Wired hero fighting on its own punches only what lies this close to its facing, radians (the blast's cone is 0.53).</summary>
    public const float PunchPlay = 0.35f;
}
