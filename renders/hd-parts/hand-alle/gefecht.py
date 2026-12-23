"""The trial models in a real match, short scenes with the game's own test switches: gefecht.py <scene>... [n=<pictures>,<seconds apart>] [ab=<seconds>] [fokus=..] -> rad/bild/hand-alle-roh/spiel-<scene>-<k>.png"""
import glob, os, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad"); from schwer import run
R = "C:/Projekte/machines/"; H = R + "renders/hd-parts/"; G = "C:/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe"
OUT = H + "rad/bild/hand-alle-roh/"; LOG = H + "hand-alle/log/"; os.makedirs(LOG + "replays", exist_ok=True)
A, D, C, T = "AGGRESSOR", "ADMINISTRATOR", "CONSTRUCTOR", "TECHNICIAN"; E = "Blue"


def u(race, typ, sub, lv, lo, x, y): return f"{race}:{typ},{sub},{lv},{lo},{x},{y}"


# name: machines (an enemy stands 25 m further east by itself), what is selected, where it goes, camera x,y,pitch,distance,yaw, first picture at s, further switches
S = {
    "grunts": ([u("Red", A, "GRUNT", 1, "R_BOLTER", -8, -8), u("Red", A, "GRUNT", 1, "R_ELECTRIC_CHARGE", -8, -3), u("Red", A, "GRUNT", 2, "L_BOLTER", -8, 3),
                u("Red", A, "GRUNT", 2, "L_ELECTRIC_CHARGE", -8, 9), u("Red", A, "GRUNT", 2, "L_FLAME_THROWER2", 0, 6), u("Red", A, "GRUNT", 3, "LR_HEAVY_BOLTER1_X2", 0, -5),
                u(E, A, "GRUNT", 3, "LR_HEAVY_BOLTER1_X2", -3, -6), u("Green", A, "GRUNT", 2, "L_BOLTER", -3, 1), u("Yellow", A, "GRUNT", 1, "R_BOLTER", -3, 7)], A, "attack,1.5", "741,697,32,30,0", 3, {}),
    "reaper": ([u("Red", A, "ASSASSIN", 2, "L_AUTO_CANNON", -8, -6), u("Red", A, "ASSASSIN", 2, "L_PLASMA_RIFLE", -8, 4), u("Red", A, "ASSASSIN", 3, "LR_AUTO_CANNON_X2", 0, -1),
                u("Red", A, "ASSASSIN", 3, "LR_PLASMA_RIFLE_X2", 0, 9), u(E, A, "ASSASSIN", 3, "LR_AUTO_CANNON_X2", 2, -4), u("Yellow", A, "ASSASSIN", 2, "L_PLASMA_RIFLE", 2, 5)], A, "attack,1.5", "741,697,30,32,0", 3, {}),
    "thresher": ([u("Red", A, "ASSASSIN", 4, "LR_AUTO_CANNON_X2", -7, -5), u("Red", A, "ASSASSIN", 4, "LR_PLASMA_RIFLE_X2", -7, 6), u(E, A, "ASSASSIN", 4, "LR_PLASMA_RIFLE_X2", 5, -4), u("Yellow", A, "KNIGHT", 3, "LR_HEAVY_BOLTER2_X2", 5, 6)], A, "attack,1.5", "741,697,28,28,0", 3, {}),
    "knights": ([u("Red", A, "KNIGHT", 3, "LR_HEAVY_BOLTER2_X2", -10, -10), u("Red", A, "KNIGHT", 3, "LR_PLASMA_CANNON1_X2", -10, 0), u("Red", A, "KNIGHT", 4, "LR_MULTI_LAUNCHER3_X2", -10, 11),
                 u("Red", A, "KNIGHT", 4, "LR_PLASMA_CANNON2_X2", 2, -6), u("Red", A, "KNIGHT", 5, "LRT_MULTI_LAUNCHER4_X3", 2, 6), u("Red", A, "KNIGHT", 5, "LRT_PLASMA_CANNON2_X3", 4, 17),
                 u("Green", A, "KNIGHT", 5, "LRT_PLASMA_CANNON2_X3", 6, -6), u(E, A, "KNIGHT", 4, "LR_MULTI_LAUNCHER3_X2", 6, 7)], A, "attack,1.5", "741,697,34,42,0", 3, {}),
    "ballista": ([u("Red", A, "BALLISTA", 3, "T_MULTI_LAUNCHER1", -6, -6), u("Red", A, "BALLISTA", 3, "T_VORTEX", -6, 3), u("Red", A, "BALLISTA", 4, "LR_MULTI_LAUNCHER2_X2", 2, 10),
                  u("Yellow", A, "BALLISTA", 4, "LR_MULTI_LAUNCHER2_X2", 12, -4), u(E, A, "BALLISTA", 3, "T_MULTI_LAUNCHER1", 12, 6)], A, "attack,1.5", "741,697,34,42,0", 3, {}),
    "overseer": ([u("Red", D, "OVERSEER", 2, "LR_PULSE_RIFLE_X2", -8, -7), u("Red", D, "OVERSEER", 2, "L_PULSE_RIFLE_R_SUPERCHARGE_ADVANCED", -8, 3), u("Red", D, "OVERSEER", 3, "LR_PULSE_RIFLE_X2", 0, -1),
                  u("Red", D, "OVERSEER", 3, "L_PULSE_RIFLE_R_SUPERCHARGE_ADVANCED", 0, 9), u("Green", D, "OVERSEER", 3, "LR_PULSE_RIFLE_X2", 4, -5), u("Yellow", D, "OVERSEER", 2, "LR_PULSE_RIFLE_X2", 4, 6)], D, "attack,1.5", "741,697,32,34,0", 3, {}),
    "commander": ([u("Red", D, "COMMANDER", 4, "LR_MULTI_LAUNCHER5_X2", -12, -10), u("Red", D, "COMMANDER", 4, "L_MULTI_LAUNCHER5_R_SUPERCHARGE_SUPER", -12, 0), u("Red", D, "COMMANDER", 4, "L_MULTI_LAUNCHER5_R_TREACHERY", -12, 11),
                   u("Red", D, "COMMANDER", 5, "LR_PULSE_CANNON_X2", 0, -5), u("Red", D, "COMMANDER", 5, "L_PULSE_CANNON_R_SUPERCHARGE_SUPER", 0, 9),
                   u(E, D, "COMMANDER", 5, "LR_PULSE_CANNON_X2", 8, -4), u("Yellow", D, "COMMANDER", 4, "LR_MULTI_LAUNCHER5_X2", 8, 9)], D, "attack,1.5", "741,697,34,46,0", 3, {}),
    "boss": ([u("Red", D, "BOSS", 1, "T_WASP_LIGHT_STING", -8, -6), u("Red", D, "BOSS", 1, "T_WASP_METAL_STING", -8, 4), u("Red", D, "BOSS", 2, "T_BEE_BOMB", 2, 0),
              u(E, D, "BOSS", 1, "T_WASP_LIGHT_STING", 6, -6), u("Green", D, "BOSS", 2, "T_BEE_BOMB", 8, 6)], D, "attack,1.5", "741,697,25,34,0", 3, {}),
    "bau": ([u("Red", C, "DOZER", 1, "-", -8, 6), u("Red", C, "BUILDER", 3, "-", -10, -4), u("Red", C, "BEHEMOTH", 4, "-", 9, -10), u("Red", C, "BEHEMOTH", 5, "-", 14, 8)], C, None, "741,697,38,52,0", 6, {"MACHINES_SCREENSHOT_PLACE": "GARRISON,-,1"}),
    "fahrt": ([u("Red", "RESOURCE_CARRIER", "-", i, "-", x, y) for i, x, y in ((1, -12, -8), (2, -4, -10), (3, 5, -9), (4, 14, -4), (5, -6, 6))], "RESOURCE_CARRIER", "741,730,1.5", "741,700,35,44,0", 2.5, {}),
    "apc": ([u("Red", "APC", "-", i, "-", x, y) for i, x, y in ((2, -12, 0), (4, 0, -6), (5, 13, 2))], "APC", "741,735,1.5", "741,702,32,42,0", 2.5, {}),
    "locator": ([u("Red", "GEO_LOCATOR", "-", i, "-", x, y) for i, x, y in ((1, -7, -4), (2, 0, -5), (3, 8, -3))], "GEO_LOCATOR", "741,725,1.5", "741,700,30,24,0", 2.5, {}),
    "spion": ([u("Red", "SPY_LOCATOR", "-", i, "-", x, y) for i, x, y in ((3, -4, -3), (5, 5, -3))], "SPY_LOCATOR", "741,725,1.5", "741,700,30,20,0", 2.5, {}),
    "techniker": ([u("Red", T, "LAB_TECH", 2, "-", -6, -4), u("Red", T, "TECH_BOY", 3, "-", 0, -4), u("Red", T, "BRAIN_BOX", 5, "-", 7, -4)], T, "741,725,1.5", "741,700,30,22,0", 2.5, {}),
}
for n, b, d in (("turm1", "TURRET,1", 26), ("turm2", "TURRET,2", 30), ("turm3", "TURRET,3", 34), ("wache3", "SENTRY,3", 34), ("wache4", "SENTRY,4", 44)):
    S[n] = ([u(E, A, "GRUNT", 1, "R_BOLTER", 0, -6), u(E, A, "GRUNT", 1, "R_BOLTER", 0, 2), u("Green", A, "GRUNT", 2, "L_BOLTER", 0, 8)], None, None, f"741,697,30,{d},0", 3, {"MACHINES_SCREENSHOT_BUILT": "MISSILE_EMPLACEMENT," + b})
a = sys.argv[1:]; kw = dict(x.split("=", 1) for x in a if "=" in x); names = [x for x in a if "=" not in x] or list(S)


def one(n):
    m, sel, mv, foc, at, more = S[n]; log = LOG + f"spiel-{kw.get("vor", "")}{kw.get("ohne", "")}{n}.log"; [os.remove(f) for f in glob.glob(OUT + f"spiel-{kw.get("vor", "")}{kw.get("ohne", "")}{n}-*.png")]
    env = {"MACHINES_LOOK": "Hd", "MACHINES_MAP": "fortmult,m_desert", "MACHINES_CLOCK": "noon", "MACHINES_WEATHER": "0", "MACHINES_SCREENSHOT": OUT + f"spiel-{kw.get("vor", "")}{kw.get("ohne", "")}{n}.png", "MACHINES_SCREENSHOT_SPAWN": ";".join(m),
           "MACHINES_SCREENSHOT_FOCUS": kw.get("fokus", foc), "MACHINES_SCREENSHOT_AFTER": kw.get("ab", str(at)), "MACHINES_SCREENSHOT_FRAMES": kw.get("n", "10,0.7"), "MACHINES_HD_TRIAL": "" if kw.get("ohne") else H + "probe-hand", "MACHINES_REPLAY_DIR": LOG + "replays", **more}
    if sel: env["MACHINES_SCREENSHOT_SELECT"] = sel
    if mv: env["MACHINES_SCREENSHOT_MOVE"] = mv
    c = run([G, "--path", R + "game", "--resolution", "1920x1080"], log, env, 240)
    e = [x.strip() for x in open(log, encoding="utf8", errors="replace") if ("ERROR" in x or "Exception" in x) and "leaked" not in x and "RID" not in x]
    print(n, "code", c, "errors", len(e), (e or [""])[0][:220], "pictures", len(glob.glob(OUT + f"spiel-{kw.get("vor", "")}{kw.get("ohne", "")}{n}-*.png")), flush=True)


one(names[0]); list(ThreadPoolExecutor(2).map(one, names[1:])); print("ENDE")
