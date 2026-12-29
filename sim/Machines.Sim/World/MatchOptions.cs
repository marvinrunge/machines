using System.Text.Json.Serialization;
using Machines.Import.Model;
using Machines.Sim.Story;
using Machines.Sim.Survival;

namespace Machines.Sim.World;

/// <summary>Starting BMUs for every race (MachLog::StartingResources); <see cref="Default"/> keeps the scenario's NBMU.</summary>
public enum StartingBmu
{
    Default,
    Low,
    Medium,
    High,
    VeryHigh,
    SuperHigh,
}

/// <summary>Which research file of the scenario's RESEARCH_ITEMS line is used (MachLog::TechnologyLevel).</summary>
public enum TechLevel
{
    Default,
    Low,
    Medium,
    High,
}

/// <summary>How a skirmish is won (MachLog::VictoryCondition).</summary>
public enum VictoryCondition
{
    /// <summary>The last race with anything left wins.</summary>
    Annihilation,
    /// <summary>A race that loses all its pods is out.</summary>
    Pod,
    /// <summary>When the time is up, the highest score wins.</summary>
    Timer,
    /// <summary>A campaign mission: its script alone says who won or lost (WON and LOST actions).</summary>
    Scripted,
    /// <summary>
    /// The menu's Default (VICTORY_DEFAULT): a scenario's own CONDITIONS decide it as they do a campaign mission, and
    /// without any it is <see cref="Annihilation"/> (MachLogScenario::load).
    /// </summary>
    Default,
    /// <summary>The remake's survival mode: nobody wins, the run ends when the pod is gone or the hero out of bodies.</summary>
    Wired,
    /// <summary>The remake's team mode: a team wins by wiping out the other or taking its pod; when the time is up it is a draw.</summary>
    Battle,
    /// <summary>The remake's story: nobody wins by fighting; the story's run says when it is over (GameWorld.Story).</summary>
    Story,
}

/// <summary>How well the AIs play (<see cref="MatchOptions.AiLevel"/>).</summary>
public enum AiLevel
{
    Easy,
    Normal,
    Hard,
}

/// <summary>The skirmish menu's settings, as the original applied them when it created the match.</summary>
public sealed record MatchOptions
{
    public StartingBmu StartingBmu { get; init; } = StartingBmu.Default;
    /// <summary>Mineral sites marked with this level appear, as well as the unmarked ones.</summary>
    public ResourceLevel Resources { get; init; } = ResourceLevel.Default;
    public TechLevel TechLevel { get; init; } = TechLevel.Default;
    public VictoryCondition Victory { get; init; } = VictoryCondition.Annihilation;
    /// <summary>Game length for <see cref="VictoryCondition.Timer"/>, in seconds.</summary>
    public int TimeLimit { get; init; } = 1800;

    /// <summary>Whether what the player has not seen stays dark (MachContinentMap::fogOfWarOn). Only the clients read it.</summary>
    public bool FogOfWar { get; init; } = true;

    /// <summary>
    /// Whether the start positions of a single-player skirmish were drawn at random, so that a restart draws them anew
    /// (<see cref="StartPositions.Redrawn"/>). Only the client reads it; a saved game keeps it.
    /// </summary>
    public bool RandomStarts { get; init; }

    /// <summary>In a network game, whether everyone hears of every alliance, not just the two players it is between (MachGuiDispositionChangeNotifiable).</summary>
    public bool BroadcastAlliances { get; init; }

    /// <summary>In a network game, whether nobody may drive a machine in first person (MachInGameScreen::isFirstPersonDisabled).</summary>
    public bool DisableFirstPerson { get; init; }

    /// <summary>
    /// Whether active artefacts can be shot and destroyed, as in the original. Recordings made before they could be
    /// say false, so they play back as they were played.
    /// </summary>
    public bool DestructibleArtefacts { get; init; } = true;

    /// <summary>
    /// Whether machines move as in the original: they turn on the spot and speed up before they drive off, give way
    /// to one another and keep their places in a group (MachLogMachineMotionSequencer, MachLogGroupMoveInfo), and a
    /// machine driven in first person speeds up, coasts and slows on hills (MachPhys1stPersonDriver). Recordings
    /// made before say false, so they play back as they were played.
    /// </summary>
    public bool OriginalMotion { get; init; } = true;

    /// <summary>
    /// Whether machines are hit in bodies fitted to their models (<see cref="MachineBodies"/>, GameWorld.Bodies): a round
    /// meets a machine where it meets its body, a burst is measured to it, and a machine driven in first person stops
    /// where its body would meet another's. Without it, as in the original, a machine is hit in the square box round its
    /// circle. This is the remake's own, chosen over the original's shapes for every mode; it does not go with
    /// <see cref="OriginalMotion"/>, whose sequencer keeps machines on orders apart by their circles either way.
    /// Recordings and saved games made before say false (<c>Replay.Load</c> reads a file without it so), so they play
    /// back as they were played.
    /// </summary>
    public bool FittedBodies { get; init; } = true;

    /// <summary>
    /// Whether a captured building changes hands as in the original (MachLogSmelter/MachLogPod::assignToDifferentRace,
    /// MachLogCaptureOperation): a smelter or pod brings its share of the loser's BMUs, a factory pays back what was
    /// spent on the machine it was building, and carriers stop serving a mine or smelter that changed sides
    /// (MachLogResourceCarrier::beNotified). Recordings made before say false, so they play back as they were played.
    /// </summary>
    public bool OriginalCapture { get; init; } = true;

    /// <summary>
    /// Whether the BMU bank keeps the original's rules: a finished smelter or pod an enemy destroys takes its share of
    /// the bank with it, one its own race brings down leaves only what no longer fits (MachLogSmelter/MachLogPod::beHit,
    /// MachLogRaces::reduceCapacityWithPenalty/NoPenalty), and a machine cancelled in the factory pays back three
    /// quarters of what it had cost so far (MachLogFactory::cancelProductionUnit). Recordings made before say false,
    /// so they play back as they were played.
    /// </summary>
    public bool OriginalBank { get; init; } = true;

    /// <summary>
    /// Whether the match has the superweapons (the skirmish menu's Superweapons, the remake's own; a tester of 0.9.2 asked for
    /// it): the pod's ion cannon (T_ION_ORBITAL_CANNON) and the nuclear silo (MISSILE_EMPLACEMENT ICBM), the two the original
    /// warned every race of (MachLogRaces::builtIonCannon, builtNuclearWeapon). Off, no race can research or build either, the
    /// computers no more than the players: a map's silos are not put up, its pods get no cannon, the labs do not offer them
    /// and no constructor builds a silo (<see cref="GameWorld.IsSuperweapon(ResearchKey)"/>). On at first, as every match was
    /// before, so recordings and saved games that say nothing have them.
    /// </summary>
    public bool Superweapons { get; init; } = true;

    /// <summary>
    /// Whether a carrier puts down only whole ore, as much as the bank has room for, as the original's bank of whole BMUs
    /// took it (MachLogRaces::smartAddBMUs). Before 0.9.3 a carrier waiting at a full bank topped up each tick's sliver of
    /// room the factories and labs drew, while only whole BMUs came off its cargo, so the bank stood full on nothing for as
    /// long as one waited there (a tester: "getting max and than never drop down"). Recordings and saved games made before
    /// say nothing and play without it.
    /// </summary>
    public bool WholeOre { get; init; } = true;

    /// <summary>
    /// Whether two labs of a race may research the same item at once, as in the original: a lab refuses only what its own
    /// queue holds (MachLogHardwareLab::addResearchItem), and as the item's progress is the race's, both labs work on it
    /// together; once it is done, it leaves every lab's queue wherever it stands there (MachLogHardwareLab::update). Before
    /// 0.9.4 a lab refused an item that any lab of the race had queued (a player: "in original it was possible to parallel
    /// tech discovering"). Recordings made before say nothing and play without it.
    /// </summary>
    public bool SharedResearch { get; init; } = true;

    /// <summary>
    /// Whether a player's order brings a technician out of the lab it works in, by the door, as it always brought machines
    /// out of a garrison. Until 0.9.7 a technician in a lab took no order at all, not even to be recycled (a player: "I
    /// can't get units out of buildings"). A squadron's order still leaves its technicians at work, and so do the computers.
    /// Recordings and saved games made before say nothing and play without it.
    /// </summary>
    public bool LeaveLabs { get; init; } = true;

    /// <summary>
    /// Whether machines fire from the middle of their bodies at the middle of others' (<see cref="GameWorld.ShotPoint"/>), as
    /// the original did, in the original's own matches. Until 0.9.7 the line of fire ran by the machines' radius, 1.2 m over
    /// the ground for a Commander 5 of 9 m, and a low ridge stopped it (a player: "machines can't shoot over a small ridge").
    /// Recordings and saved games made before say nothing and play without it.
    /// </summary>
    public bool TallShots { get; init; } = true;

    /// <summary>
    /// Whether shots start as high as the guns stand (<see cref="GunHeights"/>), where they are seen to leave, instead of at
    /// the middle of the body, or in Wired and battles at the aim point: drawn over a ridge, a round ended in the air above
    /// it (a player, 2026-12-29: "the projectiles still bump into invisible walls above the ground"). In a story
    /// too (user, the same day), in place of the wave units' estimate (GameWorld.StoryGunPoint). Flyers are met
    /// where they are seen as well, not 10 m up (<see cref="GunHeights.Flight"/>; user, the same day). Recordings and saved
    /// games made before say nothing and play without it.
    /// </summary>
    public bool ShotsFromGuns { get; init; } = true;

    /// <summary>
    /// Whether gliders fly over rocks, ridges and all else of the ground that stops what drives (<see cref="Navigation.NavGrid.OverRock"/>;
    /// user 2026-12-29: "Flugeinheiten können nicht über unebenes Gelände fliegen"), in a skirmish and the campaign. A hero of
    /// Wired or a battle keeps to where the others can follow. Recordings and saved games made before say nothing and play without it.
    /// </summary>
    public bool OverRock { get; init; } = true;

    /// <summary>
    /// Whether machines of one side get past each other where many are in one place (GameWorld.Crowds), in the original's own
    /// matches. Until 0.9.7 they waited for one another, and a group sent through another stood for minutes (a player:
    /// "machines bump into each other and jumble when many are in one place"). Recordings and saved games made before say
    /// nothing and play without it.
    /// </summary>
    public bool Crowds { get; init; } = true;

    /// <summary>
    /// Whether a hero can be driven in one direction (user 2026-12-29: "eigene builds einbauen"): the shops offer the modules
    /// with two values each (<see cref="Survival.WiredModule.Directs"/>), and a growing arena six places for modules and a
    /// core for each hero (<see cref="Survival.ArenaCores"/>). Recordings and saved games made before say nothing and play without it.
    /// </summary>
    public bool Builds { get; init; } = true;

    /// <summary>
    /// Whether the scenario's RESTRICT_CONSTRUCTION lines keep their building from a race, as in the original
    /// (MachLogScenario::parseRestrictConstruction, MachLogConstructionItem::activationLocked): neither its
    /// constructors' menu nor its AI offers it. Recordings made before say false, so they play back as they were played.
    /// </summary>
    public bool RestrictConstruction { get; init; } = true;

    /// <summary>
    /// Whether, in a Wired run or a battle, the guns of a sighted hero without an upper body angle within each weapon's
    /// own DEVIATION_ANGLES of its facing (MachPhysWeaponData's horizontal deviation angle, as the original's first person let
    /// them, MachPhys1stPersonDriver::targetPointAnglesValid), so that its rounds go where the driver looks without the hull
    /// turning all the way, as a World of Tanks gun has its arc. Recordings made before say false, so they play back as they
    /// were played; any other match has no sighted hero.
    /// </summary>
    public bool HeroGunArc { get; init; } = true;

    /// <summary>
    /// How well the AIs play; the original's played their scripts one way only. Easy ones think every other second,
    /// get two thirds of the BMUs for their ore and their pods' trickle, and attack and patrol half as late again;
    /// hard ones get half as much again and set out at three fifths of the scripts' delays. Normal plays the scripts
    /// as they are, as every recording made before the choice did.
    /// </summary>
    public AiLevel AiLevel { get; init; } = AiLevel.Normal;

    /// <summary>
    /// Whether the computers of a skirmish play as since 0.7.7 (<see cref="TunedAi"/>): a machine joins the squad that
    /// still lacks its kind, as the original put a new machine into the squad that ordered it, so no squad orders the
    /// same machine over and over; a geo locator drives straight to the nearest deposit it has not found, as the
    /// original's did (MachLogTaskLocateOperation), and gives up on one it cannot reach; a computer without a mine
    /// working holds its factories and labs to save for one; each computer goes for a rival of its own rather than the
    /// nearest of all, so that no two fall upon one race together; and its labs research on an empty bank, as the
    /// original's did for everyone (hwlab.cpp). Campaign missions keep the computers as they were. Recordings made
    /// before say false, so they play back as they were played.
    /// </summary>
    public bool SkirmishAi { get; init; } = true;

    /// <summary>Whether the computers play as <see cref="SkirmishAi"/> says: in a skirmish, never in a campaign mission.</summary>
    [JsonIgnore]
    public bool TunedAi => SkirmishAi && Victory != VictoryCondition.Scripted;

    /// <summary>
    /// Whether the computers of a skirmish see to their money as since 0.8.2 (<see cref="EconomyAi"/>), on top of
    /// <see cref="SkirmishAi"/>: a carrier whose mine has run dry goes to the mine that needs it most; a computer builds
    /// as many carriers as its mines and their way to the smelter need, of the level that carries most for its price; it
    /// puts up a smelter when its bank stays full or a mine lies far from a store, and gets a constructor that can where
    /// it has none; it builds its first two mines before the scenario's plans however rich it starts, and keeps the
    /// constructors and the BMUs they want; its geo locators look round its pod and leave deposits nearer another race's
    /// pod alone; saving for a mine counts only a mine it can place and lets go after a minute and a half in which no mine
    /// went on being built; and its labs take two items at a time, first what its squads and its money want. Recordings
    /// and saved games made before say nothing and play without it.
    /// </summary>
    public bool SkirmishEconomy { get; init; } = true;

    /// <summary>Whether the computers see to their money as <see cref="SkirmishEconomy"/> says: in a skirmish, never in a campaign mission.</summary>
    [JsonIgnore]
    public bool EconomyAi => SkirmishEconomy && TunedAi;

    /// <summary>
    /// Whether the computers of a skirmish play on into the late game as since 0.8.2 (<see cref="LateGameAi"/>), on top of
    /// <see cref="SkirmishEconomy"/>: a squad whose script's DO is spent is built again after a pause, shorter the harder
    /// the computer; squads that are ready set out together once the wave, growing with the time played, is strong enough;
    /// a computer of any level researches the next level of its squads' fighters and builds better ones than its script
    /// asks for, a normal one a level short of its best and an easy one two; it puts up the factory a machine it wants
    /// needs where it has none, and the technician its research needs; with its bank full it builds another factory, a lab
    /// of level 3 and technicians for the labs' free stations; and a race with a squad told to use the ion cannon or nukes
    /// researches the one and builds a silo for the other in time. Recordings and saved games made before say nothing and
    /// play without it.
    /// </summary>
    public bool SkirmishLateGame { get; init; } = true;

    /// <summary>Whether the computers play on as <see cref="SkirmishLateGame"/> says: with their economy, in a skirmish.</summary>
    [JsonIgnore]
    public bool LateGameAi => SkirmishLateGame && EconomyAi;

    /// <summary>
    /// Whether the hard computers of a skirmish make war as since 0.9.1 (<see cref="WarAi"/>), on top of
    /// <see cref="SkirmishLateGame"/>: their fighters are one army, which sets out only in a band stronger than the guard of
    /// what it goes for, badly guarded mines and carriers first, breaks off a fight it is losing, and comes home when the
    /// base is attacked; they want more fighters than their scripts as the match goes on, and a military factory for each
    /// mine that digs and one more. Easy and normal computers play as before. Recordings and saved games made before say
    /// nothing and play without it.
    /// </summary>
    public bool SkirmishWar { get; init; } = true;

    /// <summary>Whether the computers make war as <see cref="SkirmishWar"/> says: the hard ones, with their late game, in a skirmish.</summary>
    [JsonIgnore]
    public bool WarAi => SkirmishWar && LateGameAi && AiLevel == AiLevel.Hard;

    /// <summary>
    /// Whether the computers of a skirmish renew what they have (<see cref="RenewalAi"/>), on top of
    /// <see cref="SkirmishLateGame"/>: up to five smelters as their mines grow in number, a second mine beside the first at a
    /// deposit rich enough, and fighters far behind what they build recycled, but by an easy one. Recordings and saved games made before
    /// say nothing and play without it.
    /// </summary>
    public bool SkirmishRenewal { get; init; } = true;

    /// <summary>Whether the computers renew what they have as <see cref="SkirmishRenewal"/> says: with their late game, in a skirmish.</summary>
    [JsonIgnore]
    public bool RenewalAi => SkirmishRenewal && LateGameAi;

    /// <summary>
    /// Whether the Demon Warlord (<see cref="Combat.VirusRules.Demon"/>), the remake's own addition, can be researched and built
    /// (<see cref="HasDemon"/>): by every race whose scenario lets it have the commander of his level with two pulse
    /// cannons. Recordings and saved games made before say nothing and play without him.
    /// </summary>
    public bool DemonWarlord { get; init; } = true;

    /// <summary>Whether the match offers the Demon Warlord as <see cref="DemonWarlord"/> says: never in a campaign mission, which stays the original's.</summary>
    [JsonIgnore]
    public bool HasDemon => DemonWarlord && Victory != VictoryCondition.Scripted;

    /// <summary>
    /// Whether the computers get the one help the 1999 game gave them (the menu's "Original AI"): a factory of a race its
    /// computer plays goes on building when the bank gives it nothing, 1 BMU of the machine each update of 2.5 s
    /// (<see cref="FreeBuildRate"/>), which the original's source calls a "cheat for the AI (since it is so stupid)"
    /// (MachLogFactory::update). It is the only one: constructors and labs pay as everyone does. A computer saving for a
    /// mine (<see cref="TunedAi"/>) leaves its bank to the mine and lets its factories go on at that rate alone. Off, the
    /// remake's AI, the computers pay for everything as the players do. Not for a stand-in playing a player who left.
    /// Recordings and saved games made before say nothing and play without it.
    /// </summary>
    public bool OriginalAi { get; init; }

    /// <summary>What an original AI's factory builds a second on an empty bank (<see cref="OriginalAi"/>): 1 BMU an update of 2.5 s.</summary>
    public const float FreeBuildRate = 1 / 2.5f;

    /// <summary>For a campaign mission: what it takes over from the missions the player won before.</summary>
    public CampaignCarry? Campaign { get; init; }

    /// <summary>For a run of the survival mode Wired, the remake's own addition; null in every other match.</summary>
    public WiredOptions? Wired { get; init; }

    /// <summary>For a battle, the remake's own team mode of heroes; null in every other match.</summary>
    public BattleOptions? Battle { get; init; }

    /// <summary>For the remake's story, a chapter played from a checkpoint; null in every other match.</summary>
    public StoryOptions? Story { get; init; }

    /// <summary>
    /// Whether the match is a battle: it has battle options, or is won as one (a battle's default options are filled in
    /// then). The one test of it, for the sim, the players' table and the relay alike. Not sent: it follows from the rest.
    /// </summary>
    [JsonIgnore]
    public bool IsBattle => Battle is not null || Victory == VictoryCondition.Battle;

    /// <summary>Whether the match is a chapter of the story: it has story options, or is won as one. Not sent: it follows from the rest.</summary>
    [JsonIgnore]
    public bool IsStory => Story is not null || Victory == VictoryCondition.Story;

    /// <summary>The BMUs an AI race gets for each it would earn, at <paramref name="level"/>.</summary>
    public static float AiIncome(AiLevel level) => level switch
    {
        AiLevel.Easy => 2 / 3f,
        AiLevel.Hard => 1.5f,
        _ => 1,
    };

    /// <summary>How fast an AI race researches, at <paramref name="level"/>, where <see cref="TunedAi"/> holds: a hard one half as fast again.</summary>
    public static float AiResearch(AiLevel level) => level == AiLevel.Hard ? 1.5f : 1;

    /// <summary>How much later than the script says an AI squad sets out, at <paramref name="level"/>.</summary>
    public static float AiDelay(AiLevel level) => level switch
    {
        AiLevel.Easy => 1.5f,
        AiLevel.Hard => 0.6f,
        _ => 1,
    };

    /// <summary>The timer choices of the original menu: 5 minutes to 3 hours.</summary>
    public static readonly IReadOnlyList<int> TimeLimits = [300, 600, 900, 1800, 2700, 3600, 5400, 7200, 10800];

    /// <summary>BMUs that replace the scenario's NBMU (MachLogScenario::startingResourcesToInt).</summary>
    public static int? BmuFor(StartingBmu level) => level switch
    {
        StartingBmu.Low => 0,
        StartingBmu.Medium => 100,
        StartingBmu.High => 500,
        StartingBmu.VeryHigh => 1000,
        StartingBmu.SuperHigh => 10000,
        _ => null,
    };
}

/// <summary>
/// What a campaign mission takes over from the missions the player has won (MachGuiDatabaseHandler): the flags they
/// set (<c>SCENARIO_FLAG name FROM scenario</c>) and the machines that survived them (<c>FROM_SCENARIO</c>).
/// Part of the match options, so recordings and saved games bring a campaign mission back exactly.
/// </summary>
public sealed record CampaignCarry
{
    /// <summary>The campaign player the mission is played for; their saved games go with them (MachGuiDatabaseHandler::deletePlayer).</summary>
    public string? Player { get; init; }

    /// <summary>The flags each won scenario set (SET_SCENARIO_FLAG), by scenario name.</summary>
    public Dictionary<string, List<string>> Flags { get; init; } = [];

    /// <summary>The machines left at the end of each won scenario that saves them (SAVE_MACHINES), by scenario name.</summary>
    public Dictionary<string, List<SurvivingMachine>> Survivors { get; init; } = [];
}

/// <summary>A machine that came through a campaign mission (MachLogProductionUnit as the database keeps it).</summary>
public sealed record SurvivingMachine(Race Race, string Type, string? SubType, int HardwareLevel, string? WeaponCombo);
