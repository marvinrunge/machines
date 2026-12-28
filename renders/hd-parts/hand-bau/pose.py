"""pose.py <ID> <TYPE> <view az_el> <time 0..1>...: the hand-built machine frozen in moments of its building animation -> rad/bild/hand-bau-pose-<TYPE>-<time>.png"""
import json, os, sys, shutil, glob
sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad"); from schwer import run
R = "C:/Projekte/machines/"; H = R + "renders/hd-parts/"; ID, T, view = sys.argv[1:4]
G = "C:/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe"
for t in sys.argv[4:]:
    m = json.load(open(H + "probe-hand/" + ID + ".json", encoding="utf8")); N = m["rig"]["nodes"]
    for tr in m["rig"]["animations"]["construct"]["tracks"]: s = tr["samples"]; N[tr["node"]]["transform"] = s[round(float(t) * (len(s) - 1))]
    d = H + "hand-bau/pose/"; shutil.rmtree(d, ignore_errors=True); os.makedirs(d); json.dump(m, open(d + ID + ".json", "w", encoding="utf8"), separators=(",", ":"))
    import subprocess; r = subprocess.run([sys.executable, R + "tools/tripo-hd/flat_parts.py", d + ID + ".json"], capture_output=True, text=True); r.returncode and print(r.stderr[-300:])
    o = f"{H}rad/bild/hand-bau-pose-{T}-roh"; shutil.rmtree(o, ignore_errors=True); os.makedirs(o)
    c = run([G, "--path", R + "game", "res://scenes/Studio.tscn"], o + ".log", {"MACHINES_LOOK": "Hd", "MACHINES_STUDIO": f"{o},{T}", "MACHINES_STUDIO_VIEW": view.replace("_", ","), "MACHINES_HD_TRIAL": d}, 200)
    e = [l for l in open(o + ".log", encoding="utf8", errors="replace") if "ERROR" in l and "leaked" not in l and "RID" not in l]; print(t, "code", c, "errors", len(e), (e or [""])[0][:200])
    for f in glob.glob(o + "/*/*-context.png"): shutil.copy(f, f"{H}rad/bild/hand-bau-pose-{T}-{t}.png")
