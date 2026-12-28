"""pose.py <ID> <view az_el,az_el> <time 0..1>...: the machine frozen in moments of its building animation (after hand-bau/pose.py, with own folders) -> rad/bild/hand-behemoth-pose-<level>-<time>-<view>.png"""
import json, os, sys, shutil, glob, subprocess
sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad"); from schwer import run
R = "C:/Projekte/machines/"; H = R + "renders/hd-parts/"; ID, views = sys.argv[1:3]; L = ID.split("_")[1]
G = "C:/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe"
for t in sys.argv[3:]:
    m = json.load(open(H + "probe-hand/" + ID + ".json", encoding="utf8")); N = m["rig"]["nodes"]
    for tr in m["rig"]["animations"]["construct"]["tracks"]: s = tr["samples"]; N[tr["node"]]["transform"] = s[round(float(t) * (len(s) - 1))]
    d = H + f"hand-behemoth/pose{L}/"; shutil.rmtree(d, ignore_errors=True); os.makedirs(d); json.dump(m, open(d + ID + ".json", "w", encoding="utf8"), separators=(",", ":"))
    r = subprocess.run([sys.executable, R + "tools/tripo-hd/flat_parts.py", d + ID + ".json"], capture_output=True, text=True); r.returncode and print(r.stderr[-300:])
    for v in views.split(","):
        o = f"{H}rad/bild/hand-behemoth-pose-roh{L}"; shutil.rmtree(o, ignore_errors=True); os.makedirs(o)
        c = run([G, "--path", R + "game", "res://scenes/Studio.tscn"], o + ".log", {"MACHINES_LOOK": "Hd", "MACHINES_STUDIO": f"{o},BEHEMOTH", "MACHINES_STUDIO_VIEW": v.replace("_", ","), "MACHINES_HD_TRIAL": d, **({"MACHINES_STUDIO_WIRED": "1"} if L == "6" else {})}, 200)
        e = [l for l in open(o + ".log", encoding="utf8", errors="replace") if "ERROR" in l and "leaked" not in l and "RID" not in l]; print(L, t, v, "code", c, "errors", len(e), (e or [""])[0][:200], flush=True)
        for f in glob.glob(o + f"/*/*-{L}-context.png"): shutil.copy(f, f"{H}rad/bild/hand-behemoth-pose-{L}-{t}-{v}.png")
