"""Studio pictures of tausch.py's models, present and new: bild.py <alt|neu> <views, e.g. 35_25,215_20,0_0> [races] [only=<text>]   -> rad/bild/hand-tausch-<alt|neu>-<ID>-<view>.png
A level shows its default loadout only (and the story branch does not know Wired's own towers): every other one is put in the default's place in a trial folder of its own."""
import glob, os, shutil, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad"); from schwer import run
R = "C:/Projekte/machines/"; H = R + "renders/hd-parts/"; G = "C:/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe"; OUT = H + "rad/bild/hand-tausch-"
E = "MISSILE_EMPLACEMENT_"; T2 = E + "2_TURRET_LR_AUTO_CANNON_X2"; T1 = E + "1_TURRET_T_FLAME_THROWER1"; T3 = E + "3_TURRET_LR_PULSE_RIFLE_X2"
SETS = [("TURRET", {"1": (T1, T1), "2": (T2, T2), "3": (T3, T3)}), ("TURRET", {"1": (T1, E + "1_TURRET_T_ELECTRIC_CHARGE"), "2": (T2, E + "2_TURRET_LR_BOLTER_X2")}), ("TURRET", {"2": (T2, E + "2_TURRET_LR_HEAVY_BOLTER1_X2")}), ("TURRET", {"2": (T2, E + "2_TURRET_LR_PLASMA_RIFLE_X2")}),
        ("SENTRY", {"3": (E + "3_SENTRY_LR_MULTI_LAUNCHER5_X2",) * 2}), ("APC", {"4": ("APC_4",) * 2, "5": ("APC_5",) * 2}), ("GEO_LOCATOR", {"2": ("GEO_LOCATOR_2",) * 2, "3": ("GEO_LOCATOR_3",) * 2}), ("RESOURCE_CARRIER", {"4": ("RESOURCE_CARRIER_4",) * 2}), ("TECH_BOY", {"3": ("TECHNICIAN_3_TECH_BOY",) * 2})]
which, views = sys.argv[1], sys.argv[2].split(","); races = "races" in sys.argv; only = [a[5:] for a in sys.argv if a.startswith("only=")]; src = R + "classic/built/models/red/" if which == "alt" else H + "probe-hand/"; jobs = []
for i, (typ, s) in enumerate(SETS):
    if only and not any(only[0] in v[1] for v in s.values()): continue
    t = H + f"hand-tausch/log/{which}-{i}/"; shutil.rmtree(t, ignore_errors=True); os.makedirs(t); [shutil.copy(src + ID + ".json", t + slot + ".json") for slot, ID in s.values()]; jobs += [(i, typ, s, t, v) for v in views]


def one(a):
    i, typ, s, t, v = a; o = OUT + f"roh-{which}-{i}-{v}"; shutil.rmtree(o, ignore_errors=True); os.makedirs(o); env = {"MACHINES_LOOK": "Hd", "MACHINES_STUDIO": f"{o},{typ}", "MACHINES_STUDIO_VIEW": v.replace("_", ","), "MACHINES_HD_TRIAL": t}; env.update({"MACHINES_STUDIO_RACES": "1"} if races else {})
    c = run([G, "--path", R + "game", "res://scenes/Studio.tscn"], o + ".log", env, 300); e = [l for l in open(o + ".log", encoding="utf8", errors="replace") if "ERROR" in l and "leaked" not in l and "RID" not in l]; print(which, typ, i, v, "code", c, "errors", len(e), (e or [""])[0][:200].strip(), flush=True)
    for kind in ("context", "races"):
        for f in glob.glob(o + f"/*/*-{kind}.png"):
            l = os.path.basename(f)[:-len(kind) - 5].split("-")[-1]
            if l in s: shutil.copy(f, OUT + f"{which}-{s[l][1]}-{v}{'-races' if kind == 'races' else ''}.png")
    shutil.rmtree(o, ignore_errors=True)


one(jobs[0]); list(ThreadPoolExecutor(2).map(one, jobs[1:])); print("ENDE")
