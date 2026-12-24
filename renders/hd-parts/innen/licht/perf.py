"""spiel.py <building> alt|neu [<number of the place>...]: the interior in a real match, seen in first person by a machine set down inside (the game's own test switches); bau.json "spiel": [[metres behind the door, tilt, turn], ...], "fahrer": what stands there
alt: the installed model, neu: the trial -> <building>/spiel/<alt|neu>-<place>.png"""
import json, os, subprocess, sys
R = "C:/Projekte/machines/"; I = R + "renders/hd-parts/innen/"; G = "C:/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe"; b, art, *n = sys.argv[1:]; E = json.load(open(I + b + "/bau.json", encoding="utf8")); O = I + b + "/licht/perf-"+os.environ["W"]+"/"; os.makedirs(O + "replays", exist_ok=True); X, Y = 741, 697
typ, sub, lv = E["bau"]; race = os.environ.get("RASSE", "Red"); mehr = f";{E['fahrer']},2,-,34,6" * int(os.environ.get("HELFER", "0")); name = art + os.environ.get("ZUSATZ", "")
for i, (d, t, w) in enumerate(E["spiel"]):
    if n and str(i) not in n: continue
    f = O + f"{name}-{i}.png"; env = {"MACHINES_LOOK": "Hd", "MACHINES_START": f"Red,{race}", "MACHINES_MAP": "fortmult,m_desert", "MACHINES_CLOCK": os.environ.get("UHR", "noon"), "MACHINES_WEATHER": "0", "MACHINES_SCREENSHOT": f, "MACHINES_SCREENSHOT_BUILT": f"{typ},{sub},{lv}", "MACHINES_SCREENSHOT_SPAWN": f"{E['fahrer']},2,-,28,0" + mehr, "MACHINES_SCREENSHOT_FOCUS": f"{X},{Y},32,48,90", "MACHINES_SCREENSHOT_AFTER": os.environ.get("NACH", "3"), "MACHINES_SCREENSHOT_SELECT": E["fahrer"].split(",")[0], "MACHINES_SCREENSHOT_FIRSTPERSON": "1",
        "MACHINES_SCREENSHOT_DOOR": str(-d), "MACHINES_SCREENSHOT_LOOK": f"{t},{w}", "MACHINES_REPLAY_DIR": O + "replays", **({"MACHINES_HD_TRIAL": R + os.environ["W2"]} if art == "neu" else {})}
    if os.path.exists(f): os.remove(f)
    log = O + f"{name}-{i}.log"; c = subprocess.run([G, "--path", R + "game", "--disable-vsync", "--resolution", "1600x1000"], stdout=open(log, "w"), stderr=subprocess.STDOUT, env={**os.environ, **env}, timeout=400).returncode; e = [l.strip() for l in open(log, errors="replace") if ("ERROR" in l or "Exception" in l) and "leaked" not in l and "RID" not in l]
    print("RESULT game", b, art, i, "code", c, "picture", os.path.exists(f), "errors", len(e), (e or [""])[0][:200], flush=True)
