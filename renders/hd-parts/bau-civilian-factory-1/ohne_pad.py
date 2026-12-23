"""Pictures of the three factories without their landing pads, for the comparison sheet: rad/bild/<folder>-ohne-35_25.png and, of the original, <folder>-ohneo-35_25.png"""
import json, os, shutil, sys, glob
if not os.environ.get("ZIVIL_INNEN"): sys.exit("run by spiele.py")
sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad"); from schwer import run
R = "C:/Projekte/machines/"; H = R + "renders/hd-parts/"; G = "C:/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe"
for n in (1, 3, 5):
    F, I = f"bau-civilian-factory-{n}", f"FACTORY_{n}_CIVILIAN"
    for tag, src in (("ohne", H + "probe-hand/"), ("ohneo", R + "classic/models/red/")):
        m = json.load(open(src + I + ".json", encoding="utf8")); T = f"{H}{F}/ohne/"; o = f"{H}{F}/studio/{tag}"; [os.makedirs(x, exist_ok=True) for x in (T, o)]
        for k in m["rig"]["nodes"]:
            if k["name"] == "fpad": k["parts"] = []
        json.dump(m, open(T + I + ".json", "w", encoding="utf8"))
        c = run([G, "--path", R + "game", "res://scenes/Studio.tscn"], o + ".log", {"MACHINES_LOOK": "Hd", "MACHINES_STUDIO": f"{o},FACTORY_CIVILIAN", "MACHINES_STUDIO_VIEW": "35,25", "MACHINES_HD_TRIAL": T}); f = glob.glob(f"{o}/*/*-{n}-context.png")
        print(F, tag, c, len(f), flush=True); [shutil.copy(x, f"{H}rad/bild/{F}-{tag}-35_25.png") for x in f]
    shutil.rmtree(H + F + "/ohne", ignore_errors=True); shutil.rmtree(H + F + "/studio")
