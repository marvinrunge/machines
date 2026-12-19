using System.Globalization;
using System.Numerics;
using Machines.Import.Model;
using Machines.Sim.World;
using static Machines.Sim.Story.Then;
using static Machines.Sim.Story.When;

namespace Machines.Sim.Story;

/// <summary>
/// Act 1, "Gestrandet" (docs/STORY.md, Akt 1 im Detail), its first three scenes as the director's script, on the crash planet
/// (data/planets/wrackoede, scenario data/maps/akt1.scn), on open ground with no deck:
/// <list type="number">
/// <item><b>Aufprall</b>: night, a sandstorm. The trio comes to in the pod, which lies leaning in the sand, dark: its power
/// is gone, its door stands open. Bob broke in the landing (he lies downed); the Locator puts him together, and the trio
/// goes out.</item>
/// <item><b>Die erste Nacht</b>: three power cells lie in the crash's debris round the pod; the Locator takes them, each
/// with a clatter that carries. The <b>Schlepper</b> crawls through the dark: a Behemoth that lost its tracks, blind,
/// hunting by ear, slow, and nothing puts him down. He grabs a Grunt (it lies downed until the Locator puts it together)
/// and he grabs the Locator (the night starts again from its checkpoint). With the three cells put in at the back of the
/// pod, its power comes back: its lights come on, its door shuts and opens again.</item>
/// <item><b>Strom</b>: with the power back the pod's hangar works. The Locator opens it at its console and fits the trio out
/// from what the pod holds and the story kept (<see cref="StoryParts"/>): Bob and Ike move up to the Grunt 2 chassis of the
/// pod's stock.</item>
/// <item><b>Der Morgen</b>: the night ends (a black with its caption, then dawn: the storm gone, the sun low, the
/// Schlepper gone with the dark); the trio stands before the pod's door (checkpoint 3). The act opens up: three goals in
/// any order, each marked on the HUD while not done (<see cref="Goals"/>): the graveyard, the radio mast on the mesa and
/// the wreck in its crater. The pod's hangar stays open to the trio all the while.</item>
/// <item><b>Der Friedhof</b>: a pale plain of machines centuries older than the crash, an earlier seeding that failed. Four
/// old Grunt wrecks to strip (<see cref="GraveWrecks"/>: two old Bolters, the Grunts' first weapons, and two old Grunt
/// chassis) and an old Locator, its casing empty, whose data fragment the Locator reads. Read, and both Bolters taken, the
/// graveyard is done (<see cref="GraveyardDone"/>). The finds are the story's to keep (<see cref="StoryRun.Salvage"/>).</item>
/// <item><b>Das Lauschen</b>: at the old radio mast on the mesa the Locator hacks the survivors' radio net (a tower's board,
/// <see cref="MastTarget"/>), hears their traffic and sees a bar it knows: the ship's core being restored, 4 %. In the wreck
/// lies a backup of the main computer, and with it its own core, half decrypted (<see cref="MastDone"/>).</item>
/// <item><b>Das Wrack</b>: one way leads down into the crater, through a breach in its south rim to the stern field
/// (checkpoint 4 at its top). The survivors patrol the field with searchlights (<see cref="Guards"/>); seen, they hunt, and
/// a guard that catches the Locator ends it. By the hole in the stern lies the first blueprint, the Dozer's
/// (<see cref="Blueprint"/>); taken, the wreck is done (<see cref="WreckDone"/>).</item>
/// <item><b>Der Kraterrand</b>: with all three goals done the trio goes to the crater's rim. Below, round the broken
/// mothership, the survivors' camp has grown; on the bow stands a single machine looking right up at them: the Löscher
/// has survived (the film <see cref="FinaleFilm"/>). The act ends (<see cref="FinaleBeats"/>).</item>
/// </list>
/// Seats: 0 the Locator, 1 Ike, 2 Bob. Places are metres on the planet (x east, y as the map runs, north up the map).
/// </summary>
public static partial class Act1
{
    // ---- the pod ----------------------------------------------------------------------------------------------------

    /// <summary>
    /// The pod's middle (the map's plan: 200, 825): the game's Pod (POD 1), as the escape pods of the prologue's bay are.
    /// It lies on a pad of the ground that leans as it came to rest (tools/planet-maker/wrackoede.py, POD_ROLL), which the
    /// view sets it on. On a corner of the nav grid's 4 m cells, so its walls lie on their lines.
    /// </summary>
    public static readonly Vector2 Pod = new(608, 2508);

    /// <summary>Which way the pod is turned, as a building's orientation: its door (the Pod's +x) to the north, towards the debris.</summary>
    public const int PodFacing = 270;

    /// <summary>The pod's door, and the point before it outside.</summary>
    public static readonly Vector2 Door = Pod + new Vector2(0, -14.6f), DoorOutside = Pod + new Vector2(0, -22.6f);

    /// <summary>
    /// The pod's walls as the nav grid holds them, metres off its middle: the ring of 4 m cells round its floor (24 m
    /// square), with the door's two cells open to the north. The Pod's own floor is 26 by 27 m and its walls under a
    /// metre and a half thick, so a machine's middle stops about where its side meets them, inside and out.
    /// </summary>
    public static readonly IReadOnlyList<(Vector2 Min, Vector2 Max)> PodWalls =
    [
        (new(-16, -16), new(-4, -12)),
        (new(4, -16), new(16, -12)),
        (new(-16, 12), new(16, 16)),
        (new(-16, -12), new(-12, 12)),
        (new(12, -12), new(16, 12)),
    ];

    /// <summary>The walls' artefacts: their places in no scenario's list, clear of every map's.</summary>
    private const int WallPlacement = 1 << 20;

    /// <summary>The walls' artefact type: in the way and in the way of sight, never seen (the view draws the Pod), never put down.</summary>
    public static readonly ArtefactType PodWall = new("pod_wall", true, 0, 1_000_000, 1000, null, 9, []);

    /// <summary>Whether a point lies within the pod's walls.</summary>
    public static bool InPod(Vector2 at) => MathF.Abs(at.X - Pod.X) < 14 && MathF.Abs(at.Y - Pod.Y) < 14;

    // ---- the places -------------------------------------------------------------------------------------------------

    /// <summary>Where the trio comes to after the landing, in the pod, and which way each looks (the door is to the north, -90).</summary>
    public static readonly IReadOnlyList<(Vector2 At, float Angle)> Spawns =
    [
        (Pod + new Vector2(0, 4), -90),
        (Pod + new Vector2(-7, -3), -60),
        (Pod + new Vector2(7, 6), -150),
    ];

    /// <summary>The six power cells in the debris (StoryField spots), and their names: round the pod, some by the Schlepper's round.</summary>
    public static readonly IReadOnlyList<(string Name, Vector2 At)> Cells =
    [
        ("cell_a", new(705, 2425)),
        ("cell_b", new(512, 2392)),
        ("cell_c", new(772, 2548)),
        ("cell_d", new(440, 2470)),
        ("cell_e", new(560, 2650)),
        ("cell_f", new(650, 2330)),
    ];

    /// <summary>The pod's power bay at its back, where the cells go in, and its spot's name.</summary>
    public static readonly Vector2 PowerBay = Pod + new Vector2(0, 9);

    public const string PowerSpot = "power";

    /// <summary>The pod's hangar console, on the west side towards its back, and its spot's name.</summary>
    public static readonly Vector2 Console = Pod + new Vector2(-8, 6);

    public const string HangarSpot = "hangar";

    /// <summary>How long Use is held at the console to open the hangar.</summary>
    public const float ConsoleSeconds = 1;

    /// <summary>
    /// What the pod's hangar holds of its own (<see cref="StoryParts.Stock"/>), beside what the story kept: two Grunt 2 chassis,
    /// one for each Grunt, so act 1 works without a prologue played before it, and the three Bolters the trio brought along
    /// from the prologue's armoury, the Locator's from its rack and the two it stripped for the Grunts (<see cref="PrologueBolters"/>).
    /// The graveyard's old Bolters are spares beside them.
    /// </summary>
    public static readonly IReadOnlyList<string> PodStock =
    [
        StoryParts.Chassis("grunt2"), StoryParts.Chassis("grunt2"),
        StoryParts.Weapon(StoryWaves.Bolter), StoryParts.Weapon(StoryWaves.Bolter), StoryParts.Weapon(StoryWaves.Bolter),
    ];

    /// <summary>
    /// The trio on the crash planet carries the Bolters of the prologue's armoury, until the hangar works
    /// (<see cref="StoryParts.Dress"/> from then on).
    /// </summary>
    internal static void PrologueBolters(GameWorld world, StoryRun run)
    {
        foreach (var seat in run.Seats)
            world.MountBolter(seat);
    }

    /// <summary>Where the Schlepper comes from, and the round he drags himself along round the debris field.</summary>
    public static readonly Vector2 SchlepperFrom = new(860, 2290);

    public const string RoundName = "schlepper";

    public static readonly IReadOnlyList<string> RoundPlaces =
        ["840,2300", "640,2270", "470,2330", "430,2520", "520,2660", "740,2660", "860,2500"];

    // ---- the cast ---------------------------------------------------------------------------------------------------

    /// <summary>The Schlepper: a Behemoth 5 (docs/STORY.md, Besetzung), no weapons.</summary>
    public static readonly StoryUnit Schlepper = new("CONSTRUCTOR", "BEHEMOTH", 5, null);

    public const string SchlepperRole = "schlepper";

    /// <summary>How near the Schlepper must come to a hero to grab it, metres between their middles.</summary>
    public const float Grab = 7;

    // ---- the flags the view reads -----------------------------------------------------------------------------------

    /// <summary>A sandstorm blows (Weather) while it is set.</summary>
    public const string Storm = "storm";

    /// <summary>The trio has gone out of the pod (the first checkpoint's).</summary>
    public const string Out = "out_of_pod";

    /// <summary>The pod has its power back: its lights burn, its door works.</summary>
    public const string PodPower = "pod_power";

    /// <summary>How long the pod's power coming back is watched before its hangar is asked for: its door shut and open again.</summary>
    public const float PowerSeconds = 9;

    /// <summary>The pod's hangar has been opened at its console: the trio can be fitted out in the pod (<see cref="StoryRefitCommand"/>).</summary>
    public const string HangarOn = "pod_hangar";

    /// <summary>Both Grunts are fitted out (each on a chassis above Grunt 1).</summary>
    public const string Fitted = "fitted_out";

    /// <summary>How long after the Grunts are fitted out the dawn begins (the beat <c>dawn</c>).</summary>
    public const float FittedSeconds = 5;

    /// <summary>
    /// The objective from the Grunts fitted out until the morning (English, the HUD translates it): the trio waits for the
    /// day at the pod, <see cref="FittedSeconds"/> and the dawn up to its sunrise, some 145 s. It names no place: the trio
    /// stands in the pod it speaks of.
    /// </summary>
    public const string UntilMorning = "Hold out at the pod until morning";

    /// <summary>
    /// How long the dawn takes, seconds: the held hour runs on from <see cref="Midnight"/> to <see cref="Morning"/> in a
    /// time-lapse (machines do not sleep; play test 2026-11-30: the sunrise may well take longer). The sun is at the
    /// horizon two thirds of the way (<see cref="Sunrise"/>): then the morning comes (the beat <c>morning</c>).
    /// </summary>
    public const float DawnSeconds = 210;

    /// <summary>The dawn is running (the held hour moving on, <see cref="DawnSeconds"/>); cleared once it is the morning's hour.</summary>
    public const string Dawning = "dawning";

    /// <summary>Where the Schlepper drags himself off to at dawn, towards the crater, blind; he is gone once far from the trio.</summary>
    public const string SchlepperOff = "1450,2050";

    /// <summary>How far from all the trio the Schlepper is taken off the map as he drags himself away, metres.</summary>
    public const float SchlepperGone = 220;

    // ---- the morning and the open middle ------------------------------------------------------------------------

    /// <summary>
    /// The first morning's hour, held: the sun six degrees over the horizon and rising, low and warm (the sun's day of
    /// 2400 s rises from -12 to 50 degrees over its first half, starting at 1781 of it: 348 s into it), in game seconds.
    /// </summary>
    public const float Morning = 2400 + 348 - 1781;

    /// <summary>The hour the sun stands at the horizon on the first morning (from 12 degrees under it to 6 over: two thirds of the way).</summary>
    public const float Sunrise = Midnight + (Morning - Midnight) * 2 / 3;

    /// <summary>The hour the dawn's storm has died down by (half the way from midnight to the morning).</summary>
    public const float StormEnds = Midnight + (Morning - Midnight) / 2;

    /// <summary>How much of the night's storm is left at the hour the sky shows: whole at midnight, none from <see cref="StormEnds"/>.</summary>
    public static float StormLeft(GameWorld world) => Math.Clamp(1 - (world.SkyTime - Midnight) / (StormEnds - Midnight), 0, 1);

    /// <summary>Where the trio stands in the morning, before the pod's door, looking towards the graveyard (checkpoint 3).</summary>
    public static readonly IReadOnlyList<(Vector2 At, float Angle)> MorningSpawns =
    [
        (new(608, 2480), -62),
        (new(599, 2485), -62),
        (new(617, 2485), -62),
    ];

    /// <summary>The graveyard's plain (the planet's GRAVEYARD): its middle and its radii east and north, metres.</summary>
    public static readonly Vector2 GraveyardMiddle = new(1094, 1581), GraveyardRadii = new(517, 350);

    /// <summary>
    /// The radio mast on the mesa's top: where the Locator hacks it, at the cabinet between its legs (the tower's middle,
    /// <see cref="MastTower"/>, 6 m north); and the way up the mesa's ramp.
    /// </summary>
    public static readonly Vector2 Mast = new(2614, 1657), MastTower = new(2614, 1651), RampFoot = new(2529, 2098), RampTop = new(2590, 1824);

    /// <summary>
    /// The crater the mothership's wreck lies in, and its radius to the rim's crest: closed but for the one way down through
    /// its south rim (tools/planet-maker/wrackoede.py, CRATER_WAY) to the stern field.
    /// </summary>
    public static readonly Vector2 Crater = new(2310, 760);

    public const float CraterRadius = 486;

    /// <summary>The way down: its top on the plain before the breach (checkpoint 4 there), and its foot on the crater's floor.</summary>
    public static readonly Vector2 WayTop = new(2204, 1373), WayFoot = new(2283, 1115);

    /// <summary>
    /// The open middle's goals are done (each sets its flag): the three preparations, and the wreck, whose blueprint brings the
    /// finale.
    /// </summary>
    public const string GraveyardDone = "graveyard_done", MastDone = "mast_done", WorkshopDone = "workshop_done", WreckDone = "wreck_done";

    /// <summary>A goal of the open middle: its name on the HUD (English), where it lies, and the flag set when it is done.</summary>
    public sealed record Goal(string Name, Vector2 At, string Flag);

    /// <summary>
    /// The open middle (user 2026-12-01: "dass die letzte Aufgabe ... am Wrack die Leute zu verkloppen und sich dann einen
    /// Dozer-Bauplan zu holen"): one goal that matters, the stern field stormed for the Dozer's blueprint, and three
    /// preparations in any order that each make the storm easier: the graveyard (the old Grunts' cores, the old chassis'
    /// blueprints), the radio mast (their alarm jammed) and the workshop (old Grunts woken as a squad).
    /// </summary>
    public static readonly IReadOnlyList<Goal> Preparations =
    [
        new("Graveyard", GraveyardMiddle, GraveyardDone),
        new("Radio mast", Mast, MastDone),
        new("Workshop", Workshop, WorkshopDone),
    ];

    /// <summary>The open middle's goals: the preparations and the wreck.</summary>
    public static readonly IReadOnlyList<Goal> Goals = [.. Preparations, new("Wreck", WayTop, WreckDone)];

    /// <summary>Whether a point lies on the graveyard's plain (<paramref name="grow"/> as a share of its radii).</summary>
    public static bool InGraveyard(Vector2 at, float grow = 1)
    {
        var d = (at - GraveyardMiddle) / (GraveyardRadii * grow);
        return d.LengthSquared() <= 1;
    }

    // ---- the graveyard ------------------------------------------------------------------------------------------

    /// <summary>A wreck of the graveyard to strip: its spot's name, where it lies, and what it gives (a core, <see cref="Core"/>).</summary>
    public sealed record GraveWreck(string Name, Vector2 At, string Part)
    {
        /// <summary>The find as the story keeps it, named for its wreck (<see cref="StoryParts.Plain"/>).</summary>
        public string Kept => $"{Part}@{Name}";
    }

    /// <summary>
    /// An old Grunt's core: its control unit, the old firmware from before the growth directive, still holding a charge in a
    /// dead wreck. The workshop's old Grunts lost theirs; each one woken takes one (<see cref="StorySpot.Uses"/>).
    /// </summary>
    public const string Core = "core:grunt_proto";

    /// <summary>The weapon the old Grunts carried: the Bolter, the Grunts' first.</summary>
    public const string OldBolter = "BOLTER";

    /// <summary>The old Grunts' chassis (WiredCatalogue.StoryChassis): tougher and slower than a Grunt 1, the Grunt 1's model for now.</summary>
    public const string OldChassis = "grunt_proto";

    /// <summary>
    /// The old Grunt wrecks to strip, on the plain's south side, the pod's: each still holds its core (user 2026-12-01: "die
    /// Wracks dort geben die Kerne"), one for each of the workshop's old Grunts.
    /// </summary>
    public static readonly IReadOnlyList<GraveWreck> GraveWrecks =
    [
        new("grave_core_a", new(1012, 1798), Core),
        new("grave_core_b", new(1184, 1726), Core),
        new("grave_core_c", new(930, 1652), Core),
        new("grave_core_d", new(1252, 1588), Core),
    ];

    /// <summary>
    /// The graveyard's old computer, in the plain's middle by the old Locator's pod: where it stands, and where the Locator
    /// hacks it (its panel, on its south side); its hack target. Hacked, it gives the old chassis' blueprints (user
    /// 2026-12-01: "nur im Friedhof an einem alten Computer kann man die alten Chassis Baupläne herunterladen").
    /// </summary>
    public static readonly Vector2 GraveComputer = new(1100, 1581), GraveComputerPanel = new(1100, 1584.5f);

    public const string ComputerTarget = "grave_computer";

    /// <summary>
    /// The old chassis' blueprints (for later: the hangar builds from blueprints from act 2): the old two-eyed Grunt, the flat
    /// four-eyed one, and the tall walker (a stand-in for now; its model is to be made anew).
    /// </summary>
    public static readonly IReadOnlyList<string> OldBlueprints =
        [BlueprintKind + "grunt_proto", BlueprintKind + "grunt_proto_quad", BlueprintKind + "walker_proto"];

    /// <summary>How long Use is held to strip a wreck.</summary>
    public const float StripSeconds = 3;

    /// <summary>The old Locator, its casing empty, lying by an old pod near the plain's middle, and its spot's name.</summary>
    public static readonly Vector2 OldLocator = new(1094, 1524);

    public const string FragmentSpot = "grave_locator";

    /// <summary>How long Use is held to read the old Locator's data fragment.</summary>
    public const float FragmentSeconds = 2;

    /// <summary>The data fragment as the story keeps it, once read (StoryRun.Salvage: worn by nobody).</summary>
    public const string Fragment = "lore:graveyard_fragment";

    /// <summary>The act's lines (game/assets/story/prologue.lines.json; text only, the HUD's).</summary>
    public static class Lines
    {
        /// <summary>The old Locator's data fragment: "Planet unsuitable. Recall requested. No answer."</summary>
        public const string Fragment = "A1_HUD_FRAGMENT";

        /// <summary>
        /// The mast hacked: the survivors' net and its traffic; the core's restore with its bar (the HUD's own, as the
        /// prologue's decryption); what L-7 makes of it; Bob's question.
        /// </summary>
        public const string Dawn = "A1_L7_DAWN";

        /// <summary>
        /// The first night, which said nothing before (review 2026-12-05): the Locator coming to after the crash and Ike on
        /// the broken Grunt; that Grunt put together, stumbling over its update (its 12 %); why the cells; Ike in the storm;
        /// the Schlepper heard, and what Ike makes of him; the pod's power back; the hangar; the Grunts fitted out.
        /// </summary>
        public const string Crash = "A1_L7_CRASH", IkeDown = "A1_IKE_DOWN", BobUp = "A1_BOB_UP", Cells = "A1_L7_CELLS", IkeStorm = "A1_IKE_STORM",
            Schlepper = "A1_L7_SCHLEPPER", IkeSchlepper = "A1_IKE_SCHLEPPER", IkePower = "A1_IKE_POWER", Hangar = "A1_L7_HANGAR",
            BobFitted = "A1_BOB_FITTED";

        /// <summary>The morning: why the stern field is the goal (the blueprints, a ship), and Ike on why they prepare first.</summary>
        public const string Plan = "A1_L7_PLAN", IkePlan = "A1_IKE_PLAN";

        public const string MastNet = "A1_HUD_MAST_NET", Restore = "A1_HUD_RESTORE", Backup = "A1_L7_BACKUP", BobMast = "A1_BOB_MAST";

        /// <summary>The mast hacked, L-7 on what the net gives away: the roamers on its tracker from now on.</summary>
        public const string Radio = "A1_L7_RADIO";

        /// <summary>Ike at the crater's rim: the backup is down there (the mast hacked first), or only who is down there.</summary>
        public const string IkeBackup = "A1_IKE_BACKUP", IkeWreck = "A1_IKE_WRECK";

        /// <summary>The Dozer's blueprint taken: what L-7 makes of it.</summary>
        public const string Blueprint = "A1_L7_BLUEPRINT";

        /// <summary>All three goals done: L-7 feels the restore speeding up and wants to see the camp from the rim.</summary>
        public const string Rim = "A1_L7_RIM";

        /// <summary>
        /// The same moment for a trio that never hacked the radio mast: the stern console's bar is the first it sees of the
        /// restore (<see cref="RestoreRim"/>, the HUD's bar, shown either way), and L-7 says what it is.
        /// </summary>
        public const string RestoreRim = "A1_HUD_RESTORE_RIM", RimFirst = "A1_L7_RIM_FIRST";

        /// <summary>The finale's film: the HUD knows the machine on the bow ("ID: ERASER. Status: active.").</summary>
        public const string Eraser = "A1_HUD_ERASER";

        /// <summary>The graveyard's old computer hacked: the old chassis' blueprints, what L-7 makes of them.</summary>
        public const string Computer = "A1_L7_COMPUTER";

        /// <summary>At the top of the way with no old Grunt woken: L-7 sees the field is too much for three.</summary>
        public const string TooMany = "A1_L7_TOO_MANY";

        /// <summary>The download begun (L-7), the survivors' radio jammed (the mast hacked), their reinforcements coming (Ike).</summary>
        public const string Download = "A1_L7_DOWNLOAD", Jammed = "A1_L7_JAMMED", Reinforcements = "A1_IKE_REINFORCEMENTS";

        /// <summary>The workshop (Act1.Workshop.cs): its work order on the fragment, L-7 seeing it, the old Grunt mended.</summary>
        public const string WorkshopOrder = "A1_L7_PIT_ORDER", Workshop = "A1_L7_PIT", ProtoMended = "A1_L7_PIT_MENDED";

        /// <summary>The old Grunt woken: what it asks (the HUD's), L-7's answer, Bob watching it drive off.</summary>
        public const string Proto = "A1_HUD_PROTO", ProtoAnswer = "A1_L7_PROTO", BobProto = "A1_BOB_PROTO";
    }

    /// <summary>Whether a spot is one of the graveyard's.</summary>
    public static bool IsGraveSpot(string name) => name == FragmentSpot || GraveWrecks.Any(w => w.Name == name);

    /// <summary>The graveyard's wreck of a spot; null for any other spot.</summary>
    public static GraveWreck? WreckOf(string name) => GraveWrecks.FirstOrDefault(w => w.Name == name);

    /// <summary>Why a hero cannot be refitted in act 1 now (<paramref name="own"/> the hero of the one who asks): the hangar must be open, both in the pod.</summary>
    internal static string? WhyNoRefit(StoryRun run, Machine own, Machine hero) =>
        !run.Flags.Contains(HangarOn) ? "the pod's hangar is not open"
        : !InPod(own.Position) || !InPod(hero.Position) ? "only in the pod" : null;

    /// <summary>
    /// Whether a player may open the hangar now: once the console has opened it, their hero in the pod (acts 1 and 2); in the
    /// tomb and the bunker, their hero at the level's workshop (<see cref="Story.Workshop"/>).
    /// </summary>
    public static bool HangarFor(GameWorld world, StoryRun run, PlayerId player) =>
        !run.Over && world.HeroOf(player) is { } hero
        && (StoryOptions.OnCrashPlanet(run.Options.Chapter) ? run.Flags.Contains(HangarOn) && InPod(hero.Position) : Story.Workshop.At(world, run, hero.Position));

    /// <summary>Whether a machine is the Schlepper of this run.</summary>
    public static bool IsSchlepper(StoryRun run, int id) =>
        run.Options.Chapter == StoryOptions.Act1 && run.Director.Cast.TryGetValue(SchlepperRole, out var ids) && ids.Contains(id);

    internal static string At(Vector2 p) => string.Create(CultureInfo.InvariantCulture, $"{p.X:0.#},{p.Y:0.#}");

    // ---- the script -------------------------------------------------------------------------------------------------

    /// <summary>
    /// The open middle's beats are of span 4: they run from the morning (checkpoint 3) and again from the crater's rim
    /// (checkpoint 4), which a chapter started there must not count as fired.
    /// </summary>
    private const int Open = 4;

    /// <summary>How far the Locator must have moved from where it came to for its first line (the landing's film over), metres.</summary>
    public const float CameToStep = 1.5f;

    /// <summary>How near the Schlepper must come to the Locator to be heard through the storm for the first time, metres.</summary>
    public const float SchlepperHeardAt = 70;

    /// <summary>Whether the Schlepper is near enough to the Locator to be heard (<see cref="SchlepperHeardAt"/>).</summary>
    private static bool SchlepperHeard(GameWorld world, StoryRun run) => world.HeroOf(run.Locator) is { } locator
        && run.Director.Of(world, SchlepperRole).Any(m => Vector2.Distance(m.Position, locator.Position) <= SchlepperHeardAt);

    /// <summary>The act's beats, in order (made once, when first asked for: the mast's and the wreck's are in files of their own).</summary>
    public static IReadOnlyList<StoryBeat> Script => ScriptOnce.Value;

    private static readonly Lazy<IReadOnlyList<StoryBeat>> ScriptOnce = new(() =>
    [
        // Scene 1, "Aufprall".
        new("dark", 0, new Always(), [new Run("night and storm", (world, run, _) => Night(world, run)), new Cue("storm on")]),
        // The pod's landing (data/planets/wrackoede/landung.cut), the prologue's drop come down: the view plays it, the
        // trio comes to in the pod after it. Only from the act's start: a checkpoint skips it.
        new("landing", 0, new Always(), [new Cue("landing")], ["dark"]),
        new("start", 0, new Always(), [new Objective("Put Bob back together", At(Spawns[2].At))], ["dark"]),
        // The Locator's first step: the landing's film is over and the player has it (the film plays while the sim runs).
        new("came_to", 0, new Not(new Near(At(Spawns[0].At), CameToStep)), [new Say(Lines.Crash, StoryAudience.Inner, 0),
            new Say(Lines.IkeDown, StoryAudience.Companion, 1)], ["start"]),
        // Whole again, he stumbles over his update for a word (his 12 %; his own player's alone while a person plays him).
        new("bob_up", 0, new AllUp(), [new SayToSeat(Lines.BobUp, 2), new Objective("Get out of the pod", At(DoorOutside))], ["start"]),
        new("why_cells", 0, new Since("bob_up", 3), [new Say(Lines.Cells, StoryAudience.Inner, 0)], ["bob_up"]),
        new("out", 0, new LocatorOut(), [new Flag(Out), new Checkpoint(1)], ["bob_up"]),

        // Scene 2, "Die erste Nacht".
        new("night", 1, new Flagged(Out), [
            new Run("cells", (world, run, _) =>
            {
                foreach (var (name, at) in Cells)
                    run.Field.Spots[name] = new StorySpot(at, 3, Loud: true);
            }),
            new Spawn(SchlepperRole, Schlepper, [At(SchlepperFrom)]),
            new Lamp(SchlepperRole, false),
            new Round(SchlepperRole, RoundName, Now: true),
            new CellsObjective(),
            new Cue("schlepper"),
        ], ["dark"]),
        new("storm_remark", 1, new Since("night", 2), [new Say(Lines.IkeStorm, StoryAudience.Companion, 1)], ["night"]),
        // The Schlepper heard for the first time, while the pod is still dark: what he is, and that the cells give the trio away.
        new("schlepper_heard", 1, new AllOf(new Not(new Flagged(PodPower)), new Check("the Schlepper is near", SchlepperHeard)),
            [new Say(Lines.Schlepper, StoryAudience.Inner, 0)], ["night"]),
        new("schlepper_remark", 1, new AllOf(new Since("schlepper_heard", 5), new Not(new Flagged(PodPower))),
            [new Say(Lines.IkeSchlepper, StoryAudience.Companion, 1)], ["schlepper_heard"]),
        .. Enumerable.Range(1, Cells.Count - 1).Select(i => new StoryBeat($"cell_{i}", 1, new CellsTaken(i), [new CellsObjective()], [i == 1 ? "night" : $"cell_{i - 1}"])),
        new("cells", 1, new CellsTaken(Cells.Count), [
            new Objective("Put the cells into the pod", At(PowerBay)),
            new Spot(PowerSpot, PowerBay, 3),
        ], [$"cell_{Cells.Count - 1}"]),
        new("power", 1, new Flagged(StoryMarks.Done(PowerSpot)), [new Flag(PodPower), new Cue("pod power"), new Say(Lines.IkePower, StoryAudience.Companion, 1),
            new Checkpoint(2)], ["cells"]),

        // Scene 3, "Strom": once the door has shut and opened again (or from its checkpoint at once), the hangar's console.
        new("console", 2, new AnyOf(new Since("power", PowerSeconds), new FromCheckpoint(2)), [
            new Objective("Open the pod's hangar", At(Console)),
            new Spot(HangarSpot, Console, ConsoleSeconds),
        ], ["power"]),
        new("hangar", 2, new Flagged(StoryMarks.Done(HangarSpot)), [new Flag(HangarOn), new Objective("Fit out Bob and Ike"),
            new Say(Lines.Hangar, StoryAudience.Inner, 0)], ["console"]),
        ConsoleBeat(2, ["hangar"]),
        // Fitted out, the trio waits for the day; the objective says so until the morning's own takes its place (the beat
        // "explore"). It was taken away here, and for the dawn's two minutes and more nothing stood at the top of the
        // screen (play test 2026-12-12, A1-04: "ein bisschen lost").
        new("fitted", 2, new GruntsFitted(), [new Flag(Fitted), new Objective(UntilMorning), new Cue("fitted"), new Say(Lines.BobFitted, StoryAudience.Companion, 2)],
            ["hangar"]),

        // Scene 4, the morning, without a cut: the held hour runs on to the morning (the dawn), the storm dies down, the
        // Schlepper drags himself off blind; with the sun at the horizon it is day (L-7 says so): checkpoint 3.
        new("dawn", 2, new Since("fitted", FittedSeconds), [new Flag(Dawning), new Cue("dawn"), new Withdraw(SchlepperRole, SchlepperOff)], ["fitted"]),
        new("dawning", 2, new Flagged(Dawning), [new Run("the dawn", (world, run, director) => Dawn(world, run, director))], ["dawn"], Repeat: true, Every: 0.25f),
        new("morning", 2, new Sunup(), [new Run("the morning", (world, run, _) => Daylight(world, run)), new Say(Lines.Dawn, StoryAudience.Inner, 0),
            new Cue("morning"), new Checkpoint(3)], ["dawn"]),
        // Why the stern field, and why not at once: said in the morning it comes with (a start from checkpoint 3 has heard it).
        new("plan", 2, new Since("morning", 4), [new Say(Lines.Plan, StoryAudience.Inner, 0)], ["morning"]),
        new("plan_remark", 2, new Since("plan", 6), [new Say(Lines.IkePlan, StoryAudience.Companion, 1)], ["plan"]),
        PodMends(),
        RecallBeat(1),
        new("schlepper_off", 2, new Always(), [new Run("the Schlepper gone", (world, run, director) => SchlepperAway(world, run, director))], ["dawn"],
            Repeat: true, Every: 1),

        // The open middle: the three goals at once, the count and the marks kept up as they are done and as the trio goes.
        new("explore", Open, new Always(), [new Run("the graveyard's spots", (_, run, _) => GraveSpots(run)), new GoalsObjective()], ["morning"]),
        new("goals", Open, new Always(), [new GoalsObjective()], ["explore"], Repeat: true, Every: 1),
        // The first foe's wreck of the match: the HUD says once what its parts are and what they pay for (the view's hint
        // "scrap"; play test 2026-12-12, A1-05). From the morning and again from the rim, as the open middle's other beats.
        new("scrap_hint", Open, new Flagged(StoryScrap.WreckSeen), [new Cue("hint scrap")], ["explore"]),
        // A find taken now (one the story kept before is done from the start, and says nothing again).
        .. GraveWrecks.Select(w => new StoryBeat("strip_" + w.Name, Open, Taking(w.Name, w.Kept), [new Keep(w.Kept, w.At)], ["explore"])),
        // The old computer hacked: the old chassis' blueprints, kept.
        new("computer", Open, new HackDone(ComputerTarget), [
            .. OldBlueprints.Select(b => (StoryAction)new Keep(b, GraveComputer)),
            .. OldBlueprints.Select(b => (StoryAction)new Cue("blueprint " + b[BlueprintKind.Length..])),
            new Run("the computer's hack done", (_, run, _) => run.Hacks.Registered.Remove(ComputerTarget)),
            new Say(Lines.Computer, StoryAudience.Inner, 0),
        ], ["explore"]),
        // The fragment carries the workshop's work order: L-7 says where (unless the old Grunt there is woken already).
        new("fragment", Open, Taking(FragmentSpot, Fragment), [new Say(Lines.Fragment), new Keep(Fragment, OldLocator), new Cue("fragment")], ["explore"]),
        new("fragment_order", Open, new AllOf(new Since("fragment", 3), new Not(new Flagged(WorkshopDone))), [new Say(Lines.WorkshopOrder, StoryAudience.Inner, 0)],
            ["fragment"]),
        // A goal is done once its finds are kept; one whose finds the story kept already is done from the start (SetUp), unannounced.
        new("graveyard", Open, new AllOf(new GraveyardFound(), new Not(new Flagged(GraveyardDone))), [new Flag(GraveyardDone), new Cue("goal graveyard"),
            new GoalsObjective()], ["explore"]),
        .. MastBeats,
        .. WreckBeats,
        .. RoamerBeats,
        // What is beaten, and the rim reached, kept over a visit below (Act1.Beaten.cs).
        .. BeatenBeats,
        // The prototypes' workshop in the old mine.
        .. WorkshopBeats,
        // The old walker's core, buried in a capsule only the scanner hears.
        .. CapsuleBeats,
        // The camera drone in the debris before the pod, from the morning on (Act1.Drone.cs).
        .. DroneBeats(Open, "explore"),
        // The canyon on the way: the looters' outpost, the rockfall with its old tower (Act1.Canyon.cs).
        .. CanyonBeats,
        // The tomb at the canyon's end: its entrance blown open with a big charge, the looters' small charges, the way out.
        .. TombBeats,
        .. BunkerBeats,
        // The blueprint downloaded, the finale: to the crater's rim, the Löscher on the wreck's bow (the film), and the act's end.
        .. FinaleBeats,

        // The Schlepper's grab, while the pod is dark: a Grunt lies downed (the Locator puts it together), the Locator is lost.
        new("grab_l7", 1, new SchlepperNear(0), [new Cue("schlepper grab"), new End(StoryEnding.LocatorLost)], ["night"]),
        new("grab_ike", 1, new SchlepperNear(1), [new Cue("schlepper grab"), new KnockSeat(1)], ["night"], Repeat: true, Every: 4),
        new("grab_bob", 1, new SchlepperNear(2), [new Cue("schlepper grab"), new KnockSeat(2)], ["night"], Repeat: true, Every: 4),
    ]);

    /// <summary>
    /// The world as the act has it at a checkpoint: the pod's walls always; night and storm until the morning. Bob broken at
    /// the start, the trio out of the pod after it (it starts in it again, from where it went out); from checkpoint 2 the
    /// pod's power back. From checkpoint 3 the morning: the hangar open at its console, both Grunts on the pod's Grunt 2
    /// chassis (the least the night's refit asked for), the trio before the pod's door, no Schlepper; each goal whose finds the
    /// story kept is done. From checkpoint 4 the trio stands at the top of the way down into the crater instead, far from the
    /// pod's hangar. The Locator carries its prologue Bolter, each Grunt a light weapon (its prologue Bolter first), and the drive's
    /// limiter is off throughout.
    /// </summary>
    internal static void SetUp(GameWorld world, StoryRun run, int checkpoint)
    {
        Walls(world);
        // The drive's limiter came off in the prologue: the trio sprints from the start.
        run.Flags.Add(StoryMarks.SprintFree);
        if (checkpoint < 3)
            PrologueBolters(world, run);
        if (checkpoint >= 3)
            Day(world, run);
        else
            Night(world, run);
        if (checkpoint == 0)
        {
            if (world.HeroOf(run.Seats[2]) is { } bob)
                world.KnockDownForStory(bob.Id, quiet: true);
            return;
        }
        run.Flags.Add(Out);
        if (checkpoint >= 2)
            run.Flags.Add(PodPower);
        if (checkpoint >= 3)
        {
            run.Flags.Add(HangarOn);
            run.Flags.Add(Fitted);
            run.Field.Spots[HangarSpot] = new StorySpot(Console, ConsoleSeconds);
            // Fitted out as they came, or as the night left them.
            StoryParts.Dress(world, run);
            if (checkpoint >= 4)
                run.Salvage.Add(RimReached);
            // Come up from below, the trio stands at the way out of it, at checkpoint 4 too (Act1.BackAt).
            if (run.Options.Entry == TombEntry)
                OutOfTheTomb(world, run);
            else if (run.Options.Entry == BunkerEntry)
                OutOfTheBunker(world, run);
            else if (checkpoint >= 4)
                AtTheRim(world, run);
            else
                OutOfThePod(world, run);
            foreach (var goal in Goals.Where(g => Found(run, g.Flag)))
                run.Flags.Add(goal.Flag);
        }
        run.Director.SkipTo(checkpoint);
    }

    /// <summary>
    /// The dawn, a step of it: the held hour moved on as far as the time since the beat <c>dawn</c> brings it (a straight
    /// line from midnight to the morning over <see cref="DawnSeconds"/>); the storm gone once it has died down; at the
    /// morning's hour the dawn is over.
    /// </summary>
    private static void Dawn(GameWorld world, StoryRun run, StoryDirector director)
    {
        if (!director.Fired.TryGetValue("dawn", out var began))
            return;
        var share = Math.Clamp((world.Time - began) / DawnSeconds, 0, 1);
        world.HeldHour = Midnight + (Morning - Midnight) * share;
        if (world.HeldHour >= StormEnds)
            run.Flags.Remove(Storm);
        if (share >= 1)
            run.Flags.Remove(Dawning);
    }

    /// <summary>
    /// Each use of the hangar's console (<see cref="HangarSpot"/>) opens the hangar on the Locator's screen (the view's cue
    /// "hangar"), and the console stays: the spot's use is taken back and the spot put there again. It repeats, so a
    /// checkpoint never counts it as fired. Act 2, whose pod has the hangar open from its start, keeps it: without it the
    /// console chirped once and was gone (play test 2026-12-12, A2-02).
    /// </summary>
    public static StoryBeat ConsoleBeat(int span, IReadOnlyList<string>? after = null) => new("console_used", span,
        new Flagged(StoryMarks.Done(HangarSpot)), [
            new Flag(StoryMarks.Done(HangarSpot), false),
            new Spot(HangarSpot, Console, ConsoleSeconds),
            new Cue("hangar"),
        ], after, Repeat: true);

    /// <summary>
    /// The Schlepper on his way off (into the wreck's stern, where act 2 finds him again): taken off the map once far from
    /// all the trio, or a minute and a half after the morning wherever he is.
    /// </summary>
    /// <summary>The share of its hit points (and armour) a second the powered pod gives back to the Locator standing in it.</summary>
    public const float PodMendRate = 0.1f;

    /// <summary>
    /// The pod, once its power is back (<see cref="PodPower"/>), mends the Locator standing in it (user 2026-11-30: "sich
    /// selbst im reparierten pod heilen"), a tenth of its hit points and armour a second; the Grunts are mended by the
    /// Locator (GameWorld.MendsAnywhere). Act 2, which begins at the pod, keeps it.
    /// </summary>
    public static StoryBeat PodMends() => new("pod_mends", 1, new Flagged(PodPower),
        [new Run("the pod mends the Locator", (world, run, _) => MendInPod(world, run))], Repeat: true, Every: 0.25f);

    private static void MendInPod(GameWorld world, StoryRun run)
    {
        if (world.HeroOf(run.Locator) is not { IsDead: false } hero || !InPod(hero.Position) || run.Flags.Contains(StoryMarks.L7Down))
            return;
        // Paid from the trio's scrap (StoryScrap): without enough the pod gives nothing back.
        if (hero.HitPoints < hero.MaxHitPoints && world.PayStoryScrap(run, StoryScrap.PodCost * PodMendRate * 0.25f))
            world.AddHitPoints(hero, hero.MaxHitPoints * PodMendRate * 0.25f);
        if (hero.Armour < hero.MaxArmour)
            hero.ArmourRegen += hero.MaxArmour * PodMendRate * 0.25f;
    }

    private static void SchlepperAway(GameWorld world, StoryRun run, StoryDirector director)
    {
        var late = director.Fired.TryGetValue("morning", out var morning) && world.Time - morning >= 90;
        foreach (var schlepper in director.Of(world, SchlepperRole).ToList())
        {
            var far = run.Seats.Select(world.HeroOf).OfType<Machine>().All(h => Vector2.Distance(h.Position, schlepper.Position) >= SchlepperGone);
            if (far || late)
                world.WithdrawForStory(schlepper.Id);
        }
    }

    /// <summary>The sun at the horizon on the first morning, the dawn running (<see cref="Sunrise"/>).</summary>
    public sealed record Sunup : StoryTrigger
    {
        internal override bool Holds(GameWorld world, StoryRun run, StoryDirector director) => world.SkyTime >= Sunrise;
    }

    /// <summary>The trio set down before the pod's door, looking towards the graveyard (<see cref="MorningSpawns"/>).</summary>
    private static void OutOfThePod(GameWorld world, StoryRun run)
    {
        for (var seat = 0; seat < run.Seats.Count && seat < MorningSpawns.Count; seat++)
        {
            if (world.HeroOf(run.Seats[seat]) is { } hero)
                world.SetHeroForStory(hero, MorningSpawns[seat].At, MorningSpawns[seat].Angle);
        }
    }

    /// <summary>The morning's light, held (<see cref="Morning"/>), the storm gone and the sneaking over; the trio's lamps off by day.</summary>
    private static void Day(GameWorld world, StoryRun run)
    {
        world.HeldHour = Morning;
        run.Flags.Remove(Storm);
        Daylight(world, run);
    }

    /// <summary>It is day (the sun up, at a checkpoint or at the dawn's sunrise): the sneaking over; the trio's lamps off.</summary>
    private static void Daylight(GameWorld world, StoryRun run)
    {
        // By day the ship's machines on open ground see the trio as far as their scanners reach (the roamers, Act1.Roamers).
        run.Flags.Add(StoryMarks.Daylight);
        run.Flags.Remove(StoryMarks.Stealth);
        foreach (var seat in run.Seats)
        {
            if (world.HeroOf(seat) is { } hero)
                world.SetStoryLamp(hero.Id, false);
        }
    }

    /// <summary>Whether a goal's finds are kept (<see cref="StoryRun.Salvage"/>): then it is done.</summary>
    public static bool Found(StoryRun run, string goal) => goal switch
    {
        GraveyardDone => OldBlueprints.All(run.Salvage.Contains),
        MastDone => run.Salvage.Contains(MastKept),
        WorkshopDone => Stands.Any(s => run.Salvage.Contains(s.Kept) || run.Salvage.Contains(s.Lost)),
        WreckDone => run.Salvage.Contains(Blueprint),
        _ => false,
    };

    /// <summary>A light weapon the story kept that no Grunt wears yet (an old Bolter first), or null.</summary>
    internal static string? KeptWeapon(GameWorld world, StoryRun run)
    {
        var free = StoryParts.Free(world, run);
        return new[] { OldBolter, "ELECTRIC_CHARGE" }.FirstOrDefault(w => free.ContainsKey(StoryParts.Weapon(w)));
    }

    /// <summary>
    /// The graveyard's spots: each wreck to strip and the old Locator to read, but those whose find the story kept already
    /// (a chapter played anew): those are done from the start.
    /// </summary>
    private static void GraveSpots(StoryRun run)
    {
        // The old computer, unless its blueprints are kept.
        if (!OldBlueprints.All(run.Salvage.Contains))
            run.Hacks.Registered[ComputerTarget] = (HackKind.Tower, GraveComputerPanel);
        foreach (var wreck in GraveWrecks)
        {
            if (run.Salvage.Contains(wreck.Kept))
                run.Flags.Add(StoryMarks.Done(wreck.Name));
            else
                run.Field.Spots[wreck.Name] = new StorySpot(wreck.At, StripSeconds);
        }
        if (run.Salvage.Contains(Fragment))
            run.Flags.Add(StoryMarks.Done(FragmentSpot));
        else
            run.Field.Spots[FragmentSpot] = new StorySpot(OldLocator, FragmentSeconds);
    }

    /// <summary>The pod's walls set on the map, once (<see cref="PodWalls"/>).</summary>
    internal static void Walls(GameWorld world)
    {
        if (world.Artefacts.Any(a => a.Type.Name == PodWall.Name))
            return;
        for (var i = 0; i < PodWalls.Count; i++)
        {
            var (min, max) = (Pod + PodWalls[i].Min, Pod + PodWalls[i].Max);
            world.AddArtefact(WallPlacement + i, (min + max) / 2, PodWall, -1, [min, new(max.X, min.Y), max, new(min.X, max.Y)]);
        }
    }

    /// <summary>
    /// The first night's hour, held: midnight on the crash planet (its sun lowest, 12 degrees under the horizon; its moon
    /// highest), in the game seconds its orbits count from (data/planets/wrackoede/wrackoede.env: the sun's day 2400 s,
    /// starting at 1781 of it).
    /// </summary>
    public const float Midnight = 2400 - 1781;

    private static void Night(GameWorld world, StoryRun run)
    {
        world.HeldHour = Midnight;
        run.Flags.Add(StoryMarks.Stealth);
        run.Flags.Add(Storm);
    }

    // ---- the act's own triggers and actions -------------------------------------------------------------------------

    /// <summary>The Locator out of the pod's door, a few metres on.</summary>
    public sealed record LocatorOut : StoryTrigger
    {
        internal override bool Holds(GameWorld world, StoryRun run, StoryDirector director) =>
            world.HeroOf(run.Locator) is { } locator && !InPod(locator.Position) && Vector2.Distance(locator.Position, Pod) > 20;
    }

    /// <summary>The chapter started from this checkpoint or a later one.</summary>
    public sealed record FromCheckpoint(int Number) : StoryTrigger
    {
        internal override bool Holds(GameWorld world, StoryRun run, StoryDirector director) => run.Options.Checkpoint >= Number;
    }

    /// <summary>
    /// Both Grunts fitted out: each on a chassis above Grunt 1 (the pod's Grunt 2, or anything better the story kept), which
    /// is all the hangar's objective asks.
    /// </summary>
    public sealed record GruntsFitted : StoryTrigger
    {
        internal override bool Holds(GameWorld world, StoryRun run, StoryDirector director) =>
            run.Seats.Count > 1 && run.Seats.Skip(1).All(s => world.Wired?.Heroes.GetValueOrDefault(s) is { } state && state.Loadout.ChassisEntry.Level >= 2);
    }

    /// <summary>At least so many of the cells taken.</summary>
    public sealed record CellsTaken(int Count) : StoryTrigger
    {
        internal override bool Holds(GameWorld world, StoryRun run, StoryDirector director) =>
            Cells.Count(c => run.Flags.Contains(StoryMarks.Done(c.Name))) >= Count;
    }

    /// <summary>The Schlepper within grabbing reach of a seat's hero, up and standing, while the pod is still dark.</summary>
    public sealed record SchlepperNear(int Seat) : StoryTrigger
    {
        internal override bool Holds(GameWorld world, StoryRun run, StoryDirector director)
        {
            if (run.Flags.Contains(PodPower) || Seat >= run.Seats.Count || world.HeroOf(run.Seats[Seat]) is not { } hero
                || Seat > 0 && run.Flags.Contains(StoryMarks.Down(run.Seats[Seat])))
                return false;
            return director.Of(world, SchlepperRole).Any(m => Vector2.Distance(m.Position, hero.Position) <= Grab + hero.Radius);
        }
    }

    /// <summary>The objective of the cells: how many are taken, pointing at the nearest left to the Locator.</summary>
    public sealed record CellsObjective : StoryAction
    {
        internal override void Do(GameWorld world, StoryRun run, StoryDirector director)
        {
            var taken = Cells.Count(c => run.Flags.Contains(StoryMarks.Done(c.Name)));
            var from = world.HeroOf(run.Locator)?.Position ?? Pod;
            var next = Cells.Where(c => !run.Flags.Contains(StoryMarks.Done(c.Name))).OrderBy(c => Vector2.Distance(c.At, from))
                .Select(c => At(c.At)).FirstOrDefault();
            new Objective($"Find the power cells in the debris ({taken}/{Cells.Count})", next).Do(world, run, director);
        }
    }

    /// <summary>The graveyard's old computer hacked: the old chassis' blueprints kept (its cores and its fragment may wait).</summary>
    public sealed record GraveyardFound : StoryTrigger
    {
        internal override bool Holds(GameWorld world, StoryRun run, StoryDirector director) => Found(run, GraveyardDone);
    }

    /// <summary>
    /// The open middle's objective: the storm on the stern field, and how many of the three preparations are done, each goal
    /// not yet done marked where it lies. On the graveyard's plain its mark moves to the nearest of its finds left. Set anew
    /// only when it changes; not while the blueprint downloads (its own objective) nor once it is kept (the finale's).
    /// </summary>
    public sealed record GoalsObjective : StoryAction
    {
        internal override void Do(GameWorld world, StoryRun run, StoryDirector director)
        {
            if (run.Flags.Contains(WreckDone) || run.Flags.Contains(Downloading))
                return;
            var done = Preparations.Count(g => run.Flags.Contains(g.Flag));
            var text = $"Storm the stern field. Prepare: graveyard, radio mast, workshop ({done}/{Preparations.Count})";
            var from = world.HeroOf(run.Locator)?.Position ?? Pod;
            var marks = Goals.Where(g => !run.Flags.Contains(g.Flag)).Select(g => (g.Name, At(PlaceOf(g, run, from)))).ToList();
            if (StoryMarks.Objective(run) is { Place: null } now && now.Text == text && StoryMarks.Goals(run).SequenceEqual(marks))
                return;
            new Objective(text).Do(world, run, director);
            StoryMarks.SetGoals(run, marks);
        }

        private static Vector2 PlaceOf(Goal goal, StoryRun run, Vector2 from)
        {
            // Down the way into the crater its mark moves to the Dozer's blueprint.
            if (goal.Flag == WreckDone && InCrater(from))
                return run.Field.Spots.TryGetValue(BlueprintSpot, out var blueprint) ? blueprint.At : goal.At;
            if (goal.Flag != GraveyardDone || !InGraveyard(from, 1.15f))
                return goal.At;
            var left = GraveWrecks.Select(w => (w.Name, w.At)).Append((Name: FragmentSpot, At: OldLocator))
                .Where(f => run.Field.Spots.ContainsKey(f.Name))
                .Concat(run.Hacks.Registered.ContainsKey(ComputerTarget) ? [(Name: ComputerTarget, At: GraveComputer)] : [])
                .OrderBy(f => Vector2.Distance(f.At, from)).ThenBy(f => f.Name, StringComparer.Ordinal);
            return left.Select(f => f.At).DefaultIfEmpty(goal.At).First();
        }
    }

    /// <summary>A spot's find taken now: its spot done and the find not kept before (a find kept before is done from the start, and quiet).</summary>
    private static StoryTrigger Taking(string spot, string find) => new AllOf(new Flagged(StoryMarks.Done(spot)), new Not(new Kept(find)));

    /// <summary>The story keeps a find (<see cref="StoryRun.Salvage"/>).</summary>
    public sealed record Kept(string Find) : StoryTrigger
    {
        internal override bool Holds(GameWorld world, StoryRun run, StoryDirector director) => run.Salvage.Contains(Find);
    }

    /// <summary>A find the story keeps (<see cref="StoryRun.Salvage"/>): the view hears <c>kept &lt;find&gt;</c> and the host's save keeps it at once.</summary>
    public sealed record Keep(string Find, Vector2 At) : StoryAction
    {
        internal override void Do(GameWorld world, StoryRun run, StoryDirector director)
        {
            if (run.Salvage.Add(Find))
                StoryEvents.Cue(world, $"kept {Find}", At);
        }
    }

    /// <summary>A Grunt of the trio knocked down where it stands.</summary>
    public sealed record KnockSeat(int Seat) : StoryAction
    {
        internal override void Do(GameWorld world, StoryRun run, StoryDirector director)
        {
            if (Seat < run.Seats.Count && world.HeroOf(run.Seats[Seat]) is { } grunt)
                world.KnockDownForStory(grunt.Id);
        }
    }
}

public static partial class Then
{
    /// <summary>A spot to use on open ground (<see cref="StoryField"/>): its name, place, seconds of Use, whether a Grunt must stand by.</summary>
    public sealed record Spot(string Name, Vector2 At, float Seconds, bool NeedsGrunt = false, bool Loud = false, float Bmu = 0) : StoryAction
    {
        internal override void Do(GameWorld world, StoryRun run, StoryDirector director) =>
            run.Field.Spots[Name] = new StorySpot(At, Seconds, NeedsGrunt, Loud, Bmu);
    }
}
