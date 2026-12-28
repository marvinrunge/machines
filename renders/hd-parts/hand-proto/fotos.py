"""Studio pictures of any three models in one game run: fotos.py <prefix> <view,view..> <model json> [<model json>] [<model json>]  [walk=<frames>] [race=1]
They stand in for the Grunts 1 to 3 in a trial folder of their own; pictures go to hand-proto/bild/<prefix>-<1|2|3>-<view>.png"""
import sys, os, shutil, glob, json
R = "C:/Projekte/machines/"; H = R + "renders/hd-parts/"; D = H + "hand-proto/"; sys.path.insert(0, H + "rad"); from schwer import run
G = "C:/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe"
NAMES = ["AGGRESSOR_3_GRUNT_LR_HEAVY_BOLTER1_X2", "AGGRESSOR_2_GRUNT_L_BOLTER", "AGGRESSOR_1_GRUNT_R_BOLTER"]; NR = {"3": 1, "2": 2, "1": 3}      # only the third place shows the Grunt 1's emblem, on its hip
a = [x for x in sys.argv[1:] if "=" not in x]; opt = dict(x.split("=") for x in sys.argv[1:] if "=" in x); pre, views, models = a[0], a[1].split(","), a[2:]
t = D + "log/schau-" + pre + "/"; shutil.rmtree(t, ignore_errors=True); os.makedirs(t); bad = 0
for n, m in zip(NAMES, models): shutil.copy(m, t + n + ".json")
for v in views:
    for w in ([None] if "walk" not in opt else NAMES[:len(models)]):
        o = D + "log/roh-" + pre; shutil.rmtree(o, ignore_errors=True); os.makedirs(o); env = {"MACHINES_LOOK": "Hd", "MACHINES_STUDIO": f"{o},GRUNT", "MACHINES_STUDIO_VIEW": v.replace("_", ","), "MACHINES_HD_TRIAL": t}
        if "race" in opt: env["MACHINES_STUDIO_RACES"] = "1"
        if w: env["MACHINES_STUDIO_WALK"] = f"{w},{opt['walk']}"
        c = run([G, "--path", R + "game", "res://scenes/Studio.tscn"], o + ".log", env, 300)
        e = [l for l in open(o + ".log", encoding="utf8", errors="replace") if "ERROR" in l and "leaked" not in l and "RID" not in l]; print(pre, v, "code", c, "errors", len(e), (e or [""])[0][:200].strip(), flush=True)
        if w:
            for f in glob.glob(o + "/walk-*.png"): shutil.copy(f, D + f"bild/{pre}-geh{NAMES.index(w) + 1}-{f[-7:-4]}.png")
        else:
            for f in glob.glob(o + "/*/*-context.png") + glob.glob(o + "/*/*-races.png"):
                b = os.path.basename(f)[:-4].split("-"); n = NR.get(b[-2], 9)
                if n <= len(models): shutil.copy(f, D + f"bild/{pre}-{n}-{v}{'' if b[-1] == 'context' else '-rassen'}.png")
        shutil.rmtree(o, ignore_errors=True)
shutil.rmtree(t, ignore_errors=True)
