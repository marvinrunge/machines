"""The trial model in a real match, with the game's own test switches: gefecht.py <folder> [name=<tag>] [fokus=x,y,pitch,distance,yaw] [n=<pictures>,<seconds apart>] [ab=<first at s>] [rein=x,y;x,y] [viel=<n>] [clock=noon] [look=Hd|Original]
-> <folder>/gefecht/<tag>-<k>.png. The building stands finished where it fits nearest the camera, its entrance to the east (+x). rein: technicians put down there (metres from the camera's point) that drive in; viel: that many jobs in the queue (a factory or lab at work)"""
import glob, json, os, sys
sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad"); from schwer import run
R = "C:/Projekte/machines/"; H = R + "renders/hd-parts/"; G = "C:/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe"
fam = sys.argv[1]; kw = dict(x.split("=", 1) for x in sys.argv[2:]); E = json.load(open(H + fam + "/bau.json", encoding="utf8")); tag = kw.get("name", "spiel"); O = H + fam + "/gefecht/"; os.makedirs(O + "replays", exist_ok=True); [os.remove(f) for f in glob.glob(O + tag + "-*.png")]
typ, sub = next((E["typ"][:-len(s) - 1], s) if E["typ"].endswith("_" + s) else (E["typ"], "-") for s in ("CIVILIAN", "MILITARY", "") if not s or E["typ"].endswith("_" + s))
at = [p.split(",") for p in kw.get("rein", "24,-3;24,3").split(";") if p]
env = {"MACHINES_LOOK": kw.get("look", "Hd"), "MACHINES_MAP": "fortmult,m_desert", "MACHINES_CLOCK": kw.get("clock", "noon"), "MACHINES_WEATHER": "0", "MACHINES_SCREENSHOT": O + tag + ".png", "MACHINES_SCREENSHOT_BUILT": f"{typ},{sub},{E['stufe']}",
       "MACHINES_SCREENSHOT_SPAWN": ";".join(f"Red:TECHNICIAN,LAB_TECH,2,-,{x},{y}" for x, y in at), "MACHINES_SCREENSHOT_FOCUS": kw.get("fokus", "741,697,32,48,90"), "MACHINES_SCREENSHOT_AFTER": kw.get("ab", "1"), "MACHINES_SCREENSHOT_FRAMES": kw.get("n", "12,0.6"),
       "MACHINES_SCREENSHOT_SELECT": kw.get("wahl", "NIX"), "MACHINES_HD_TRIAL": H + "probe-hand", "MACHINES_REPLAY_DIR": O + "replays", **({"MACHINES_SCREENSHOT_QUEUE": kw["viel"]} if "viel" in kw else {})}
log = O + tag + ".log"; c = run([G, "--path", R + "game", "--resolution", "1920x1080"], log, env, 260); e = [x.strip() for x in open(log, encoding="utf8", errors="replace") if ("ERROR" in x or "Exception" in x) and "leaked" not in x and "RID" not in x]
print(fam, tag, "code", c, "errors", len(e), (e or [""])[0][:240], "pictures", len(glob.glob(O + tag + "-*.png")), flush=True)
