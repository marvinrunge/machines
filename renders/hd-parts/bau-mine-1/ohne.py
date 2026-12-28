"""Studio pictures without the pads, for the comparison sheet: the delivered model (neu) and the original (alt). -> bau-mine-1/ohne/<ID>-<neu|alt>.png"""
import glob, os, shutil, sys
sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad"); from schwer import run
R = "C:/Projekte/machines/"; H = R + "renders/hd-parts/"; O = H + "bau-mine-1/ohne/"; G = "C:/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe"
for ID in sys.argv[1:]:
    typ, stufe = ID.split("_")
    for art, look in (("neu", "Hd"), ("alt", "Original")):
        o = O + f"studio-{ID}-{art}"; shutil.rmtree(o, ignore_errors=True); os.makedirs(o)
        c = run([G, "--path", R + "game", "res://scenes/Studio.tscn"], o + ".log", {"MACHINES_LOOK": look, "MACHINES_STUDIO": f"{o},{typ}", "MACHINES_STUDIO_NOPADS": "1", "MACHINES_STUDIO_VIEW": "35,40" if typ == "SMELTER" else "35,25", **({"MACHINES_HD_TRIAL": H + "probe-hand/"} if art == "neu" else {})}, 280)
        f = glob.glob(f"{o}/*/*-{stufe}-context.png"); [shutil.copy(x, O + f"{ID}-{art}.png") for x in f]
        print(ID, art, "code", c, "errors", sum("ERROR" in x and "leaked" not in x and "RID" not in x for x in open(o + ".log", encoding="utf8", errors="replace")), len(f), flush=True)
