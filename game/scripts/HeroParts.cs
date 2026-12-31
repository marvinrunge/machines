using Machines.Sim.Combat;

namespace Machines.Game;

// What a Wired hero's model is put together from, as plain names and indices: nothing here touches Godot, so the
// tests can compile this file and run it over the real rigs. HeroSeat says where the weapons sit and HeroRig does the
// rest. Wired is the remake's own addition.

/// <summary>A part of a rig as far as putting rigs together needs it: what it hangs from and what it is called.</summary>
public readonly record struct RigPart(int Parent, string Name);

/// <summary>
/// Where a weapon's parts come from: a machine exported with it, and the mount it stands on there.
/// <paramref name="Mirrored"/> turns a weapon that leans to one side over for the other (see <see cref="HeroDonors.For"/>).
/// </summary>
public sealed record HeroDonor(string Model, Mounting Mount, bool Mirrored = false);

/// <summary>Which real rigs a Wired hero is made of: each chassis' own, and for each weapon the machines exported with it.</summary>
public static class HeroDonors
{
    /// <summary>The model of each chassis of the catalogue. The weapons it was exported with come off again.</summary>
    public static readonly IReadOnlyDictionary<string, string> Chassis = new Dictionary<string, string>
    {
        ["grunt1"] = "AGGRESSOR_1_GRUNT_R_BOLTER",
        // The story's old Grunt (act 1's graveyard): the demo's two-eyed Grunt on tracks, built in Blender on the Grunt 1's
        // rig (tools/blender/recipes/grunt_proto.py, classic/wired). Without it the Grunt 1 stands in (ClassicAssets.FindModel).
        ["grunt_proto"] = "AGGRESSOR_1_GRUNT_PROTO",
        ["grunt2"] = "AGGRESSOR_2_GRUNT_L_BOLTER",
        ["grunt3"] = "AGGRESSOR_3_GRUNT_LR_HEAVY_BOLTER1_X2",
        ["reaper2"] = "AGGRESSOR_2_ASSASSIN_L_PLASMA_RIFLE",
        ["reaper3"] = "AGGRESSOR_3_ASSASSIN_LR_PLASMA_RIFLE_X2",
        ["overseer2"] = "ADMINISTRATOR_2_OVERSEER_LR_PULSE_RIFLE_X2",
        ["overseer3"] = "ADMINISTRATOR_3_OVERSEER_LR_PULSE_RIFLE_X2",
        ["knight3"] = "AGGRESSOR_3_KNIGHT_LR_PLASMA_CANNON1_X2",
        ["knight4"] = "AGGRESSOR_4_KNIGHT_LR_PLASMA_CANNON2_X2",
        ["knight5"] = "AGGRESSOR_5_KNIGHT_LRT_PLASMA_CANNON2_X3",
        ["commander4"] = "ADMINISTRATOR_4_COMMANDER_LR_MULTI_LAUNCHER5_X2",
        ["commander5"] = "ADMINISTRATOR_5_COMMANDER_LR_PULSE_CANNON_X2",
        ["ballista3"] = "AGGRESSOR_3_BALLISTA_T_MULTI_LAUNCHER1",
        ["ballista4"] = "AGGRESSOR_4_BALLISTA_LR_MULTI_LAUNCHER2_X2",
        ["boss1"] = "ADMINISTRATOR_1_BOSS_T_WASP_LIGHT_STING",
        ["boss2"] = "ADMINISTRATOR_2_BOSS_T_BEE_BOMB",
        ["gorilla5"] = "AGGRESSOR_5_NINJA_L_MULTI_LAUNCHER7_T_GORILLA_PUNCH_R_MULTI_LAUNCHER7",
        // Wired's own, from classic/wired (tools/wired-models): only the classic look has them, the others show it too.
        ["grunt4"] = "AGGRESSOR_4_GRUNT_LR_HEAVY_BOLTER1_X2",
        ["grunt5"] = "AGGRESSOR_5_GRUNT_LR_HEAVY_BOLTER1_X2",
        ["reaper4"] = "AGGRESSOR_4_ASSASSIN_LR_PLASMA_RIFLE_X2",
        ["reaper5"] = "AGGRESSOR_5_ASSASSIN_LR_PLASMA_RIFLE_X2",
        ["widow6"] = "AGGRESSOR_6_ASSASSIN_LR_PLASMA_RIFLE_X2",
        ["ballista5"] = "AGGRESSOR_5_BALLISTA_LRT_MULTI_LAUNCHER2_X3",
        ["boss3"] = "ADMINISTRATOR_3_BOSS_T_WASP_LIGHT_STING",
        ["commander6"] = "ADMINISTRATOR_6_COMMANDER_LR_PULSE_CANNON_X2",
        // The constructors and spies: the original's own with weapon mounts (tools/wired-models), and Titan and Phantom.
        ["dozer1"] = "CONSTRUCTOR_1_DOZER_WIRED",
        ["builder3"] = "CONSTRUCTOR_3_BUILDER_WIRED",
        ["behemoth4"] = "CONSTRUCTOR_4_BEHEMOTH_WIRED",
        ["titan6"] = "CONSTRUCTOR_6_BEHEMOTH",
        ["spy3"] = "SPY_LOCATOR_3_WIRED",
        ["spy5"] = "SPY_LOCATOR_5_WIRED",
        ["phantom6"] = "SPY_LOCATOR_6",
        // The locators, crab and glider: the original's Geo Locator 1 and 3 with a top mount each (tools/wired-models).
        ["geo1"] = "GEO_LOCATOR_1_WIRED",
        // The story's spider for L-7, rebuilt by hand 2026-12-24 (renders/hd-parts/hand-spinne) on the crab's rig, with a leaping
        // "run" cycle for the sprint. The one red file wears every race's paint.
        ["geo_spider"] = "GEO_LOCATOR_2_SPIDER_WIRED",
        ["walker_proto"] = "AGGRESSOR_5_NINJA_PROTO",
        ["geo3"] = "GEO_LOCATOR_3_WIRED",
        // The machines with automatic mounts, built for the HD look alone (StandIns).
        ["commander7"] = "ADMINISTRATOR_7_COMMANDER",
        ["manta7"] = "AGGRESSOR_7_MANTA",
        ["boss4"] = "ADMINISTRATOR_4_BOSS",
        // As are the earlier stages of Sarge and Old Iron, and the Hornet's lighter sister.
        ["grunt6"] = "AGGRESSOR_6_GRUNT",
        ["grunt7"] = "AGGRESSOR_7_GRUNT",
        ["boss5"] = "ADMINISTRATOR_5_BOSS",
        // The end of the Knight line (renders/hd-parts/hand-knight6).
        ["knight6"] = "AGGRESSOR_6_KNIGHT",
        // Between the Ballista 4 and the Colossus, exported without weapons (renders/hd-parts/hand-raketenpanzer).
        ["ballista6"] = "AGGRESSOR_6_BALLISTA",
    };

    /// <summary>
    /// The models only the HD look has (classic/built), the machines that came last, each with the model shown in its
    /// place where it is not there: in the other looks, and where the built ones were never installed.
    /// </summary>
    public static readonly IReadOnlyDictionary<string, string> StandIns = new Dictionary<string, string>
    {
        ["ADMINISTRATOR_7_COMMANDER"] = "ADMINISTRATOR_6_COMMANDER_LR_PULSE_CANNON_X2",
        ["GEO_LOCATOR_2_SPIDER_WIRED"] = "GEO_LOCATOR_1_WIRED",
        ["AGGRESSOR_5_NINJA_PROTO"] = "AGGRESSOR_5_NINJA_L_MULTI_LAUNCHER7_T_GORILLA_PUNCH_R_MULTI_LAUNCHER7",
        ["GARRISON_1_BUNKER"] = "GARRISON_1",
        ["AGGRESSOR_7_MANTA"] = "AGGRESSOR_5_ASSASSIN_LR_PLASMA_RIFLE_X2",
        ["ADMINISTRATOR_4_BOSS"] = "ADMINISTRATOR_3_BOSS_T_WASP_LIGHT_STING",
        ["AGGRESSOR_6_GRUNT"] = "AGGRESSOR_4_GRUNT_LR_HEAVY_BOLTER1_X2",
        ["AGGRESSOR_7_GRUNT"] = "AGGRESSOR_5_GRUNT_LR_HEAVY_BOLTER1_X2",
        ["ADMINISTRATOR_5_BOSS"] = "ADMINISTRATOR_3_BOSS_T_WASP_LIGHT_STING",
        ["AGGRESSOR_6_KNIGHT"] = "AGGRESSOR_5_KNIGHT_LRT_PLASMA_CANNON2_X3",
        ["AGGRESSOR_6_BALLISTA"] = "AGGRESSOR_4_BALLISTA_LR_MULTI_LAUNCHER2_X2",
        // No machine but a weapon: the other looks show the Gorilla's launcher.
        ["ROCKET_BOX_LR_MULTI_LAUNCHER8_X2"] = "AGGRESSOR_5_NINJA_L_MULTI_LAUNCHER7_T_GORILLA_PUNCH_R_MULTI_LAUNCHER7",
    };

    /// <summary>How a weapon stands on an automatic mount: upright on it, forward out of it with its back at it, or hanging under it.</summary>
    public enum AutoStand
    {
        On,
        Forward,
        Under,
    }

    /// <summary>
    /// An automatic mount of a chassis: how its weapon stands there and how many metres long, wide or high it may be, anything
    /// bigger comes smaller; and where the mount goes on a model that has none, in metres from the upper body's part (or
    /// <c>body</c>): forward, up and to the machine's right.
    /// </summary>
    public readonly record struct AutoPlace(AutoStand Stand, float Room, float Ahead, float Up, float Aside);

    private static readonly Dictionary<(string Chassis, Mounting Mounting), AutoPlace> AutoPlaces = new()
    {
        [("commander7", Mounting.Auto1)] = new(AutoStand.On, 3, -0.3f, 1.4f, -2.6f),
        [("commander7", Mounting.Auto2)] = new(AutoStand.On, 3, -0.3f, 1.4f, 2.6f),
        [("commander7", Mounting.Auto3)] = new(AutoStand.Forward, 2.2f, 1.3f, -0.6f, 0),
        [("manta7", Mounting.Auto1)] = new(AutoStand.On, 2.6f, -0.9f, 2.1f, -1.9f),
        [("manta7", Mounting.Auto2)] = new(AutoStand.On, 2.6f, -0.9f, 2.1f, 1.9f),
        [("manta7", Mounting.Auto3)] = new(AutoStand.Forward, 2, -0.4f, 3.7f, 0),
        // As large as the guns below them (user 2026-12-28).
        [("knight6", Mounting.Auto1)] = new(AutoStand.On, float.MaxValue, -1.2f, 2, -1),
        [("knight6", Mounting.Auto2)] = new(AutoStand.On, float.MaxValue, -1.2f, 2, 1),
        [("boss4", Mounting.Auto1)] = new(AutoStand.On, 2.2f, -1.9f, -3.2f, -1.8f),
        [("boss4", Mounting.Auto2)] = new(AutoStand.On, 2.2f, -1.9f, -3.2f, 1.8f),
        [("boss4", Mounting.Auto3)] = new(AutoStand.Forward, 2.2f, 4, -3, 0),
    };

    /// <summary>An automatic mount of a chassis (see <see cref="AutoPlace"/>); one nobody has placed yet stands upright on the body's part.</summary>
    public static AutoPlace AutoAt(string chassis, Mounting mounting) =>
        AutoPlaces.TryGetValue((chassis, mounting), out var place) ? place : new AutoPlace(AutoStand.On, 2.6f, 0, 0, 0);

    /// <summary>What the models and their recoiling parts call a mounting: <c>auto1</c> to <c>auto3</c>; null for a driven one.</summary>
    public static string? AutoPart(Mounting mounting) => mounting.IsAuto() ? $"auto{mounting - Mounting.Top}" : null;

    /// <summary>The chassis of the catalogue a machine of Wired's own is, by its type and level; null for the original's.</summary>
    public static string? WiredChassis(string type, string? subType, int level) =>
        Machines.Sim.Survival.WiredMachines.IsWired(subType is null ? type : $"{type} {subType}", level)
            ? Machines.Sim.Survival.WiredCatalogue.Chassis.FirstOrDefault(c => c.Type == type && c.SubType == subType && c.Level == level)?.Id
            : null;

    private const Mounting L = Mounting.Left, R = Mounting.Right, T = Mounting.Top;

    /// <summary>The machines exported with each weapon of the catalogue and the mounts they carry it on, the first asked first.</summary>
    private static readonly Dictionary<string, (string Model, Mounting[] Mounts)[]> Carriers = new()
    {
        ["BOLTER"] = [("AGGRESSOR_2_GRUNT_L_BOLTER", [L]), ("AGGRESSOR_1_GRUNT_R_BOLTER", [R])],
        ["AUTO_CANNON"] = [("AGGRESSOR_3_ASSASSIN_LR_AUTO_CANNON_X2", [L, R])],
        ["ELECTRIC_CHARGE"] = [("AGGRESSOR_2_GRUNT_L_ELECTRIC_CHARGE", [L]), ("AGGRESSOR_1_GRUNT_R_ELECTRIC_CHARGE", [R])],
        ["FLAME_THROWER2"] = [("AGGRESSOR_2_GRUNT_L_FLAME_THROWER2", [L])],
        ["PULSE_RIFLE"] = [("ADMINISTRATOR_2_OVERSEER_LR_PULSE_RIFLE_X2", [L, R])],
        ["PLASMA_RIFLE"] = [("AGGRESSOR_3_ASSASSIN_LR_PLASMA_RIFLE_X2", [L, R])],
        // The arena's healing guns (ArenaLines), from the machines that carry them.
        ["SUPERCHARGE_ADVANCED"] = [("ADMINISTRATOR_3_OVERSEER_L_PULSE_RIFLE_R_SUPERCHARGE_ADVANCED", [R])],
        ["SUPERCHARGE_SUPER"] = [("ADMINISTRATOR_5_COMMANDER_L_PULSE_CANNON_R_SUPERCHARGE_SUPER", [R])],
        ["HEAVY_BOLTER1"] = [("AGGRESSOR_3_GRUNT_LR_HEAVY_BOLTER1_X2", [L, R])],
        ["PLASMA_CANNON1"] = [("AGGRESSOR_3_KNIGHT_LR_PLASMA_CANNON1_X2", [L, R])],
        ["MULTI_LAUNCHER3"] = [("AGGRESSOR_4_KNIGHT_LR_MULTI_LAUNCHER3_X2", [L, R])],
        ["MULTI_LAUNCHER5"] = [("ADMINISTRATOR_4_COMMANDER_LR_MULTI_LAUNCHER5_X2", [L, R])],
        ["HEAVY_BOLTER2"] = [("AGGRESSOR_3_KNIGHT_LR_HEAVY_BOLTER2_X2", [L, R])],
        ["PULSE_CANNON"] = [("ADMINISTRATOR_5_COMMANDER_LR_PULSE_CANNON_X2", [L, R])],
        ["MULTI_LAUNCHER4"] = [("AGGRESSOR_5_KNIGHT_LRT_MULTI_LAUNCHER4_X3", [L, R, T])],
        ["PLASMA_CANNON2"] = [("AGGRESSOR_5_KNIGHT_LRT_PLASMA_CANNON2_X3", [L, R, T])],
        ["MULTI_LAUNCHER1"] = [("AGGRESSOR_3_BALLISTA_T_MULTI_LAUNCHER1", [T])],
        ["MULTI_LAUNCHER7"] = [("AGGRESSOR_5_NINJA_L_MULTI_LAUNCHER7_T_GORILLA_PUNCH_R_MULTI_LAUNCHER7", [L, R])],
        ["MULTI_LAUNCHER2"] = [("AGGRESSOR_4_BALLISTA_LR_MULTI_LAUNCHER2_X2", [L, R])],
        // The Hailstorm's box of nine, a model of its own without a machine (renders/hd-parts/hand-raketenpanzer, setzen.py waffe).
        ["MULTI_LAUNCHER8"] = [("ROCKET_BOX_LR_MULTI_LAUNCHER8_X2", [L, R])],
        ["WASP_LIGHT_STING"] = [("ADMINISTRATOR_1_BOSS_T_WASP_LIGHT_STING", [T])],
        ["WASP_METAL_STING"] = [("ADMINISTRATOR_1_BOSS_T_WASP_METAL_STING", [T])],
        ["BEE_BOMB"] = [("ADMINISTRATOR_2_BOSS_T_BEE_BOMB", [T])],
        // The Demon Warlord's virus thrower, the remake's own (tools/wired-models), for the spies.
        ["VIRUS"] = [("ADMINISTRATOR_5_COMMANDER_L_PULSE_CANNON_R_VIRUS", [R])],
    };

    /// <summary>Weapons built off centre, away from their mount's middle: on the other side they are turned over.</summary>
    private static readonly HashSet<string> Leaning = ["FLAME_THROWER2"];

    public static IEnumerable<string> Weapons => Carriers.Keys;

    /// <summary>Whether a weapon's own shape decides how far it stands from the body: it reaches over it.</summary>
    public static bool Leans(string weapon) => Leaning.Contains(weapon);

    /// <summary>Whether a weapon comes from a machine of this very chassis, on this mount: it needs no seat, it stands as exported.</summary>
    public static bool AtHome(string chassis, HeroDonor donor, Mounting mounting) =>
        donor.Mount == mounting && Chassis.TryGetValue(chassis, out var model) && Machine(model) == Machine(donor.Model);

    // TYPE_LEVEL_SUBTYPE, the part of a model's name before its weapons.
    private static string Machine(string model) => string.Join('_', model.Split('_').Take(3));

    /// <summary>
    /// Whether a chassis' mounts lie inside its body: the Ballista 4 sinks its great launchers into its dome, anything smaller
    /// would vanish, and the Colossus' shoulder cups lie as far in; the Titan's launcher stands in its ring, and a launcher on a stem would stand over the ring's top.
    /// </summary>
    public static bool Sinks(string chassis) => chassis is "ballista4" or "ballista5" or "titan6";

    /// <summary>
    /// Whether a chassis' weapon hangs at its mount as it is, beside the body, rather than being pushed onto it: the crab's
    /// on its turret's right side (tools/wired-models; user 2026-12-01: "Bolter an die Seite"), where the seat's fit would
    /// draw it in over the roof and into the antennas.
    /// </summary>
    public static bool Hangs(string chassis) => chassis is "geo1" or "geo_spider";

    /// <summary>
    /// Whether a chassis' weapons hang with their sides on a flange at either end of an axle, clear of the hull (the Ballista 6,
    /// user 2026-12-31: "seitlich dran montiert und nicht mit so einer Plattform").
    /// </summary>
    public static bool Flanked(string chassis) => chassis is "ballista6";

    /// <summary>
    /// How high over its mount a weapon's round foot reaches that is cut off here, metres, 0 for none: the Multi Launcher 7 is
    /// one mesh with its foot, which would hang in the air under it on a flange.
    /// </summary>
    public static float FootCut(string chassis, string weapon) => Flanked(chassis) && weapon == "MULTI_LAUNCHER7" ? 0.31f : 0;

    /// <summary>
    /// Whether a Grunt's shoulder box comes off its side for a weapon: the box was made round the bolters it came with, and
    /// anything larger stood half in it (user 2026-12-29). An empty side keeps it.
    /// </summary>
    public static bool Unboxed(string chassis, string? weapon) =>
        chassis is "grunt3" or "grunt4" or "grunt5" or "grunt6" or "grunt7" && weapon is not (null or "BOLTER" or "HEAVY_BOLTER1");

    /// <summary>
    /// How much nearer the body the later Grunts wear their side weapons than their models have the mounts, in metres: those
    /// hung far out at the end of the arms (user 2026-12-29: "könnten enger ans Chassis").
    /// </summary>
    public static float Nearer(string chassis) => chassis switch
    {
        "grunt4" or "grunt6" => 0.45f,
        "grunt5" or "grunt7" => 0.75f,
        _ => 0,
    };

    /// <summary>
    /// Whether a chassis wears its weapons in a ring round its upper body, each foot towards the middle (the Knight 6, user
    /// 2026-12-27: as the Knight 5's stand): its side mounts lie on their sides, and a weapon stands on them with its foot.
    /// </summary>
    public static bool Ringed(string chassis) => chassis is "knight6";

    /// <summary>
    /// Whether a weapon was built to stand on a roof and so rolls over with a side mount of a ring; one built for a
    /// machine's side is upright there already and stays so.
    /// </summary>
    public static bool Rolls(string weapon) => weapon is "MULTI_LAUNCHER4" or "PLASMA_CANNON2";

    /// <summary>
    /// Whether a chassis' arms end in a flat mount before which a weapon stands with its middle on it: the Commander 7's
    /// octagons, and the Manta's sockets in the front of its head. Fitted onto the body as on others, a launcher stood half a
    /// metre beside them.
    /// </summary>
    public static bool Centred(string chassis) => chassis is "commander7" or "manta7";

    /// <summary>
    /// How far ahead of its model's eye a chassis' driver looks out, in metres: the Manta's guns stand in front of its head to
    /// either side of the eye, and a Plasma Cannon 2 would wall in both sides of the view; the Bumblebee looks down on its foes
    /// past its own barrels, which would hang loose in the view. Only their own models, no stand-in's.
    /// </summary>
    public static float EyeAhead(string chassis, IEnumerable<RigPart> parts) => chassis switch
    {
        "manta7" when parts.Any(p => p.Name == "auto1_turn") => 1.9f,
        "boss4" when parts.Any(p => p.Name == "l_turbine") => 1.8f,
        _ => 0,
    };

    /// <summary>Whether a chassis without a turning upper body looks from as far out as its face, not from above its pivot (Game.cs).</summary>
    public static bool LooksFromFace(string chassis) => chassis == "boss4";

    /// <summary>
    /// The furthest a chassis shows a weapon recoil, in metres. The Plasma Cannon 2 goes back three, out through the back
    /// of the Marshal's shoulder hoods, whose wall stands half a metre behind it. Only the view: the weapon fires as it did.
    /// </summary>
    public static float MostRecoil(string chassis) => chassis == "commander6" ? 0.5f : float.MaxValue;

    /// <summary>Whether a chassis' mount hangs under its body: the Bee's holds a bomb, anything else rides on its back, where it shows.</summary>
    public static bool Rides(string chassis) => chassis == "boss2";


    /// <summary>
    /// The weapon a hero shows on each mounting, by <see cref="Mounting"/>: left, right, top, null for an empty slot. A
    /// battery shows its weapon once, exactly as a single one of it stands on that slot: its copies are one gun that fires
    /// as many times as often, so the model never knows of them.
    /// </summary>
    public static string?[] Shown(Machines.Sim.Survival.HeroLoadout loadout) => loadout.Weapons.Select(w => w?.Catalogue).ToArray();

    /// <summary>
    /// What a hero wears as its rig and its picture are kept by: its race, its chassis and the weapon shown on each
    /// mounting, left, right, top. A hero with batteries is kept as its twin with single weapons, the one rig for both.
    /// </summary>
    public static string Worn(Machines.Import.Model.Race race, string chassis, IReadOnlyList<string?> weapons) =>
        $"{race}/{chassis}/{string.Join('/', weapons)}";

    /// <inheritdoc cref="Worn(Machines.Import.Model.Race, string, IReadOnlyList{string?})"/>
    public static string Worn(Machines.Import.Model.Race race, Machines.Sim.Survival.HeroLoadout loadout) =>
        Worn(race, loadout.Chassis.Catalogue, Shown(loadout));

    /// <summary>Whether a weapon loses its HD model's round foot here: it was made for its own machine's roof, and the other looks have none.</summary>
    public static bool Footless(string chassis, HeroWorn worn) =>
        worn.Weapon is "MULTI_LAUNCHER1" or "MULTI_LAUNCHER2" && !AtHome(chassis, worn.Donor, worn.Side);

    /// <summary>
    /// The size a weapon is shown at: the Ballista 4's great launcher comes smaller on anything lesser than itself,
    /// and the flame thrower with its tank on the Ballista 3, whose roof is shorter than it.
    /// </summary>
    public static float Scale(string chassis, string weapon) => (chassis, weapon) switch
    {
        ("ballista3", "MULTI_LAUNCHER2") => 0.7f,
        ("knight4" or "knight5" or "commander5", "MULTI_LAUNCHER2") => 0.6f,
        ("commander4", "MULTI_LAUNCHER2") => 0.5f,
        ("ballista6", "MULTI_LAUNCHER2") => 0.72f,
        ("ballista3", "FLAME_THROWER2") => 0.75f,
        // Wired's own: the Colossus' sides are tall enough for a bigger tank to lean on, the Marshal's crown leaves less room.
        ("ballista5", "FLAME_THROWER2") => 1.4f,
        ("commander6", "FLAME_THROWER2") => 0.9f,
        // The Spy 3's head is short and pointed: a long light weapon on its top comes smaller, as far as it takes to stand on
        // its mount over the head's right half (clear of the antenna) in every look rather than hang off the machine to the
        // front and back or step aside.
        ("spy3", "AUTO_CANNON") => 0.85f,
        ("spy3", "ELECTRIC_CHARGE") => 0.65f,
        ("spy3", "PLASMA_RIFLE") => 0.6f,
        ("spy3", "PULSE_RIFLE") => 0.55f,
        ("spy3", "FLAME_THROWER2") => 0.4f,
        ("spy3", "VIRUS") => 0.45f,
        // The Demon Warlord's virus thrower is a commander's arm: on the Spy 5's small shoulders it would dwarf the spy.
        ("spy5", "VIRUS") => 0.6f,
        // The crab's head is small and crowded: its mount on the back half of the roof (tools/wired-models) lies between a
        // tall antenna rod behind, two short ones and a bump on the face's side. A light weapon longer or wider than the
        // Bolter comes smaller, as far as it takes to stand on the roof in every look without one of them standing up
        // through it; the flame thrower's tank leans over the back.
        ("geo1", "AUTO_CANNON") => 0.8f,
        ("geo1", "ELECTRIC_CHARGE") => 0.8f,
        ("geo1", "PLASMA_RIFLE") => 0.7f,
        ("geo1", "PULSE_RIFLE") => 0.6f,
        ("geo1", "FLAME_THROWER2") => 0.45f,
        // The glider's egg holds the flame thrower's tank only at this size: larger, it hung off the side. The Pulse Rifle at
        // full size reached back over the egg into its tail flap, a sheet on the centre line behind it.
        ("geo3", "FLAME_THROWER2") => 0.6f,
        ("geo3", "PULSE_RIFLE") => 0.9f,
        // The HD plasma rifle (2026-12-19) is longer and taller than the old one: at full size the egg's antenna stood up
        // through its barrel.
        ("geo3", "PLASMA_RIFLE") => 0.8f,
        _ => 1,
    };

    /// <summary>
    /// Where the weapon for <paramref name="mounting"/> comes from: the same side where a machine carries it there, else
    /// the other. The original hung one model on either side, so that changes nothing but in the HD look, whose left and
    /// right weapons can differ. Null for a weapon no export carries.
    /// </summary>
    public static HeroDonor? For(string weapon, Mounting mounting)
    {
        if (!Carriers.TryGetValue(weapon, out var carriers))
            return null;
        foreach (var (model, mounts) in carriers)
            if (mounts.Contains(mounting))
                return new HeroDonor(model, mounting);
        var (first, sides) = carriers[0];
        return new HeroDonor(first, sides[0], Leaning.Contains(weapon) && mounting != Mounting.Top && !mounting.IsAuto() && mounting != sides[0]);
    }
}

/// <summary>What a hero's guns do in the view.</summary>
public static class HeroGuns
{
    // How long after a burst a round may still be on its way to the view, in seconds.
    private const float Slack = 0.25f;

    /// <summary>
    /// Those of a hero's twin guns a round can have left. Its driver fires them one by one and a round does not say which
    /// it came from, but only a gun in its burst has any left: the other stays cold. None in a burst, they all count.
    /// </summary>
    public static List<WeaponMount> Firing(IReadOnlyList<WeaponMount> twins)
    {
        var firing = twins.Where(w => w.RoundsLeft > 0 || w.Reload > 0 && w.Spec.ReloadTime - w.Reload <= w.Spec.BurstDuration + Slack).ToList();
        return firing.Count > 0 ? firing : twins.ToList();
    }
}

/// <summary>
/// A chassis' rig and the weapons' rigs put together, as indices: which part of which rig each new part is, what it
/// hangs from, and where every old index went. A mount is <c>l_gun</c>, <c>r_gun</c> and <c>gun</c> or <c>t_gun</c>, and
/// a weapon everything on its mount: the mount's mesh and the parts below it.
/// </summary>
public sealed class RigGraft
{
    /// <summary>
    /// A part of the new rig. <paramref name="Chassis"/> is its index in the chassis' rig, or -1; for a mount the chassis
    /// lacks, <paramref name="Opposite"/> is the mount on the other side to mirror. <paramref name="Stripped"/> marks a
    /// mount that lost what it carried, its mesh too. <paramref name="Weapon"/> and <paramref name="Donor"/> name the
    /// weapon's rig and the part of it: for a mount, the donor's mount, whose mesh it takes.
    /// </summary>
    public sealed record Node(int Parent, string Name, int Chassis, bool Stripped = false, Mounting? Weapon = null, int Donor = -1, int Opposite = -1);

    /// <summary>A weapon's rig and its mount in it.</summary>
    public sealed record Source(IReadOnlyList<RigPart> Parts, int Mount);

    public IReadOnlyList<Node> Nodes => _nodes;

    private readonly List<Node> _nodes = [];
    private readonly int[] _chassis;
    private readonly Dictionary<Mounting, int[]> _donors = [];

    // Parts of a chassis that hang from a mount without being the weapon: the Grunt 3's shoulders turn with its guns.
    private static bool OfTheChassis(string name) => name.EndsWith("_shoulder", StringComparison.Ordinal) || name is "auto1_turn" or "auto2_turn" or "auto3_turn";

    /// <summary>The mount of a side in a rig, or -1. What hangs from another mount is no mount (the autocannon's "gun").</summary>
    public static int MountOf(IReadOnlyList<RigPart> parts, Mounting mounting)
    {
        for (var i = 0; i < parts.Count; i++)
            if (IsMount(parts[i].Name, mounting) && !UnderMount(parts, i))
                return i;
        return -1;
    }

    private static bool IsMount(string name, Mounting mounting) => mounting switch
    {
        Mounting.Left => name == "l_gun",
        Mounting.Right => name == "r_gun",
        _ when HeroDonors.AutoPart(mounting) is { } auto => name == auto,
        _ => name is "gun" or "t_gun",
    };

    private static bool IsMount(string name) => name is "l_gun" or "r_gun" or "gun" or "t_gun" or "auto1" or "auto2" or "auto3";

    private static bool UnderMount(IReadOnlyList<RigPart> parts, int part)
    {
        for (var p = parts[part].Parent; p >= 0 && p < parts.Count; p = parts[p].Parent == p ? -1 : parts[p].Parent)
            if (IsMount(parts[p].Name))
                return true;
        return false;
    }

    /// <summary>The parts hanging from <paramref name="root"/>, however deep, in rig order.</summary>
    private static List<int> Below(IReadOnlyList<RigPart> parts, int root)
    {
        bool Under(int part)
        {
            for (var p = parts[part].Parent; p >= 0 && p < parts.Count; p = parts[p].Parent == p ? -1 : parts[p].Parent)
                if (p == root)
                    return true;
            return false;
        }
        return Enumerable.Range(0, parts.Count).Where(Under).ToList();
    }

    /// <summary>What a mount carries as a weapon: itself and what hangs from it, without the chassis' own parts there.</summary>
    public static IEnumerable<int> Carried(IReadOnlyList<RigPart> parts, int mount) =>
        Below(parts, mount).Where(p => !OfTheChassis(parts[p].Name)).Prepend(mount);

    /// <param name="chassis">The chassis' rig as exported, with the weapons it came with.</param>
    /// <param name="slots">The mounts to strip, each with what goes on it, or null for nothing.</param>
    public RigGraft(IReadOnlyList<RigPart> chassis, IReadOnlyDictionary<Mounting, Source?> slots)
    {
        // What comes off: everything below a mount but the chassis' own parts there.
        var gone = new HashSet<int>();
        var mounts = slots.Keys.ToDictionary(m => m, m => MountOf(chassis, m));
        foreach (var mount in mounts.Values.Where(m => m >= 0))
            gone.UnionWith(Below(chassis, mount).Where(p => !OfTheChassis(chassis[p].Name)));

        _chassis = new int[chassis.Count];
        for (var i = 0; i < chassis.Count; i++)
            _chassis[i] = gone.Contains(i) ? -1 : i - gone.Count(g => g < i);

        for (var i = 0; i < chassis.Count; i++)
        {
            if (gone.Contains(i))
                continue;
            var parent = chassis[i].Parent is >= 0 and var p && p < chassis.Count ? _chassis[p] : chassis[i].Parent;
            var side = mounts.Where(m => m.Value == i).Select(m => (Mounting?)m.Key).FirstOrDefault();
            var source = side is { } mounted ? slots[mounted] : null;
            _nodes.Add(new Node(parent, chassis[i].Name, i, side is not null, source is null ? null : side, source?.Mount ?? -1));
        }

        // A mount the chassis lacks stands where the opposite one would: on the same parent, mirrored.
        foreach (var (side, mount) in mounts.Where(m => m.Value < 0).OrderBy(m => m.Key))
        {
            var opposite = side switch { Mounting.Left => Mounting.Right, Mounting.Right => Mounting.Left, _ => side };
            var other = MountOf(chassis, opposite);
            if (other < 0)
                continue;
            mounts[side] = _nodes.Count;
            _nodes.Add(new Node(_chassis[chassis[other].Parent], side == Mounting.Left ? "l_gun" : "r_gun", -1, true, slots[side] is null ? null : side,
                slots[side]?.Mount ?? -1, other));
        }

        foreach (var (side, source) in slots.OrderBy(s => s.Key))
        {
            if (source is null)
                continue;
            var map = new int[source.Parts.Count];
            Array.Fill(map, -1);
            _donors[side] = map;
            var mount = _nodes.FindIndex(n => n.Weapon == side && n.Donor == source.Mount);
            if (mount < 0)
                continue;
            map[source.Mount] = mount;
            var parts = Below(source.Parts, source.Mount).Where(p => !OfTheChassis(source.Parts[p].Name)).ToList();
            foreach (var part in parts)
                map[part] = _nodes.Count + parts.IndexOf(part);
            foreach (var part in parts)
            {
                // What hung from a shoulder that stayed behind hangs from the mount.
                var parent = source.Parts[part].Parent;
                var name = source.Parts[part].Name;
                _nodes.Add(new Node(map[parent] >= 0 ? map[parent] : mount, IsMount(name) ? "barrels" : name, -1, false, side, part));
            }
        }
    }

    /// <summary>Where a part of the chassis' rig went; -1 for one that came off, and for -1.</summary>
    public int Chassis(int part) => part >= 0 && part < _chassis.Length ? _chassis[part] : -1;

    /// <summary>Where a part of the weapon's rig on <paramref name="mounting"/> went; -1 for what was left behind.</summary>
    public int Weapon(Mounting mounting, int part) =>
        _donors.TryGetValue(mounting, out var map) && part >= 0 && part < map.Length ? map[part] : -1;

    /// <summary>The new mount of a side, or -1.</summary>
    public int Mount(Mounting mounting) => _nodes.FindIndex(n => IsMount(n.Name, mounting) && !UnderMount(n));

    private bool UnderMount(Node node)
    {
        for (var p = node.Parent; p >= 0; p = _nodes[p].Parent)
            if (IsMount(_nodes[p].Name))
                return true;
        return false;
    }
}
