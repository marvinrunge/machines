"""Pictures of any look: studio.py <TYPE> <prefix> <LOOK> <az_el,...> [trial folder] [KEY=VALUE...]   -> rad/bild/<prefix>-<level or name>-<view>.png"""
import sys, os, glob, shutil; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad"); from schwer import run
G = "C:/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe"; W = "C:/Projekte/machines/renders/hd-parts/rad/bild/"; T, P, L, V = sys.argv[1:5]; X = sys.argv[5:]
env = {"MACHINES_LOOK": L, **dict(x.split("=", 1) for x in X if "=" in x)}; [env.update(MACHINES_HD_TRIAL=x) for x in X if "=" not in x]
for v in V.split(","):
    o = f"{W}{P}-roh-{v}"; shutil.rmtree(o, ignore_errors=True); os.makedirs(o); c = run([G, "--path", "C:/Projekte/machines/game", "res://scenes/Studio.tscn"], o + ".log", {**env, "MACHINES_STUDIO": f"{o},{T}", "MACHINES_STUDIO_VIEW": v.replace("_", ",")}, 200)
    e = [l for l in open(o + ".log", encoding="utf8", errors="replace") if "ERROR" in l and "leaked" not in l and "RID" not in l]; print(v, "code", c, "errors", len(e), e[:1])
    for f in glob.glob(o + "/*/*-context.png"): shutil.copy(f, f"{W}{P}-{os.path.basename(f)[:-12]}-{v}.png"); print(os.path.basename(f))
