"""The silo in a match: film.py steht  -> gefecht/steht-<k>.png (closed, beside a machine);  film.py start -> gefecht/start/ (the trailer scene "strike": the pod's beam, the dome opens, the missile leaves)"""
import glob, os, sys
sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad"); from schwer import run
R = "C:/Projekte/machines/"; H = R + "renders/hd-parts/"; O = H + "bau-icbm-5/gefecht/"; os.makedirs(O + "replays", exist_ok=True); os.makedirs(O + "start", exist_ok=True)
G = "C:/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe"; w = sys.argv[1]
env = {"MACHINES_LOOK": "Hd", "MACHINES_WEATHER": "0", "MACHINES_HD_TRIAL": H + "probe-hand", "MACHINES_REPLAY_DIR": O + "replays"}; extra = []
if w == "steht": env |= {"MACHINES_MAP": "fortmult,m_desert", "MACHINES_CLOCK": "noon", "MACHINES_SCREENSHOT": O + "steht.png", "MACHINES_SCREENSHOT_BUILT": "MISSILE_EMPLACEMENT,ICBM,5", "MACHINES_SCREENSHOT_SPAWN": "Red:TECHNICIAN,LAB_TECH,2,-,24,3", "MACHINES_SCREENSHOT_FOCUS": sys.argv[2] if len(sys.argv) > 2 else "741,697,32,48,60", "MACHINES_SCREENSHOT_AFTER": "2", "MACHINES_SCREENSHOT_FRAMES": "3,2", "MACHINES_SCREENSHOT_SELECT": "NIX"}
else: env |= {"MACHINES_MAP": "trailer-moon,m_moon", "MACHINES_CINEMATIC": "strike", "MACHINES_CINEMATIC_SCALE": "1", "MACHINES_CINEMATIC_SIZE": "1920x1080", "MACHINES_CINEMATIC_STILLS": O + "start;9.5,10.2,10.6,11.2,12.5,18.1,18.6,19.2,19.8,20.4,20.6,20.8,21.1,21.5,22,23,24,25.5"}
log = O + w + ".log"; c = run([G, "--path", R + "game", "--resolution", "1920x1080", *extra], log, env, 400)
e = [x.strip() for x in open(log, encoding="utf8", errors="replace") if ("ERROR" in x or "Exception" in x) and "leaked" not in x and "RID" not in x]; print("silo", w, "code", c, "errors", len(e), (e or [""])[0][:240], "pictures", len(glob.glob(O + "steht-*.png")), len(glob.glob(O + "start/*.png")), flush=True)
