"""schau.py <orig|built|hand> <prefix> <C4 loadout no.> <C5 loadout no.> <az_el>...: Studio pictures of further loadouts -> rad/bild/hand-commander-<prefix>-<level>-<view>.png"""
import os, shutil, sys, glob
sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad"); from schwer import run
R = "C:/Projekte/machines/"; H = R + "renders/hd-parts/"; G = "C:/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe"
I = ["ADMINISTRATOR_4_COMMANDER_LR_MULTI_LAUNCHER5_X2", "ADMINISTRATOR_4_COMMANDER_L_MULTI_LAUNCHER5_R_SUPERCHARGE_SUPER", "ADMINISTRATOR_4_COMMANDER_L_MULTI_LAUNCHER5_R_TREACHERY", "ADMINISTRATOR_5_COMMANDER_LR_PULSE_CANNON_X2", "ADMINISTRATOR_5_COMMANDER_L_PULSE_CANNON_R_SUPERCHARGE_SUPER"]
D = {"orig": R + "classic/remake/models/red/", "built": R + "classic/built/models/red/", "hand": H + "probe-hand/"}[sys.argv[1]]; p = sys.argv[2]; t = H + "probe-hand/bild-hand-commander-" + p + "/"
shutil.rmtree(t, ignore_errors=True); os.makedirs(t); shutil.copy(D + I[int(sys.argv[3])] + ".json", t + I[0] + ".json"); shutil.copy(D + I[3 + int(sys.argv[4])] + ".json", t + I[3] + ".json")
for v in sys.argv[5:]:
    o = H + "rad/bild/hand-commander-roh-" + p + "-" + v; shutil.rmtree(o, ignore_errors=True); os.makedirs(o)
    c = run([G, "--path", R + "game", "res://scenes/Studio.tscn"], o + ".log", {"MACHINES_LOOK": "Hd", "MACHINES_STUDIO": o + ",COMMANDER", "MACHINES_STUDIO_VIEW": v.replace("_", ","), "MACHINES_HD_TRIAL": t}, 200)
    e = [l for l in open(o + ".log", encoding="utf8", errors="replace") if "ERROR" in l and "leaked" not in l and "RID" not in l]; print(v, c, "errors", len(e), (e or [""])[0][:200])
    for f in glob.glob(o + "/*/*-context.png"): shutil.copy(f, f"{H}rad/bild/hand-commander-{p}-{os.path.basename(f)[:-12].split('-')[-1]}-{v}.png")
    shutil.rmtree(o, ignore_errors=True)
