"""spiel.py <name>:<chassis>,<left>,<right>,<top>[:<yaw>[:<distance>[:<first>]]]...   a Wired hero in a real match, firing at a machine 25 m off, 30 pictures -> rad/bild/hand-wired-roh/spiel-<name>-<k>.png; prints where the game puts each muzzle
 run it in one place of the queue: schwer.py <log> python spiel.py ..."""
import glob, os, subprocess, sys
H = "C:/Projekte/machines/renders/hd-parts/"; G = "C:/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe"; O = H + "rad/bild/hand-wired-roh/"; os.makedirs(O, exist_ok=True); os.makedirs(H + "hand-sarge/log/replays", exist_ok=True)
for a in sys.argv[1:]:
    n, w, yaw, dist, first = (a.split(":") + ["0", "26", "9"][len(a.split(":")) - 2:])[:5]; L = O + f"spiel-{n}.log"; [os.remove(f) for f in glob.glob(O + f"spiel-{n}-*.png")]
    e = dict(os.environ, MACHINES_LOOK="Hd", MACHINES_HD_TRIAL=H + "probe-hand", MACHINES_WIRED="1", MACHINES_MAP="fortmult,m_desert", MACHINES_CLOCK="noon", MACHINES_WEATHER="0", MACHINES_SCREENSHOT=O + f"spiel-{n}.png", MACHINES_SCREENSHOT_REFIT=w,
             MACHINES_SCREENSHOT_FOCUS=f"-,-,22,{dist},{yaw}", MACHINES_SCREENSHOT_AFTER=first, MACHINES_SCREENSHOT_FRAMES="30,0.12", MACHINES_SCREENSHOT_MOVE="attack,6.5", MACHINES_REPLAY_DIR=H + "hand-sarge/log/replays",
             MACHINES_SCREENSHOT_SPAWN=";".join(f"{r}:CONSTRUCTOR,BEHEMOTH,5,-,0,0" for r in ("Blue", "Green", "Yellow")))
    try: c = subprocess.run([G, "--path", "C:/Projekte/machines/game", "--resolution", "1600x900"], env=e, stdout=open(L, "w"), stderr=subprocess.STDOUT, timeout=170).returncode
    except subprocess.TimeoutExpired: c = "timeout"
    q = [l.strip() for l in open(L, encoding="utf8", errors="replace") if ("ERROR" in l or "hero:" in l or "Exception" in l) and "leaked" not in l and "RID" not in l]; print(a, "code", c, "pictures", len(glob.glob(O + f"spiel-{n}-*.png")), *[x[:230] for x in q[:8]], sep="\n   ", flush=True)
