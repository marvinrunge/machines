"""schuss.py <name>:<TYPE,SUBTYPE,LEVEL,LOADOUT>:<yaw>:<pitch>:<distance>:<first>...   a machine in a plain match firing at enemies 25 m off, 24 pictures -> rad/bild/hand-wired-roh/schuss-<name>-<k>.png (one place of the queue: runde.py schuss=)"""
import glob, os, subprocess, sys
H = "C:/Projekte/machines/renders/hd-parts/"; G = "C:/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe"; O = H + "rad/bild/hand-wired-roh/"
for a in sys.argv[1:]:
    n, w, yaw, pitch, dist, first = a.split(":"); L = O + f"schuss-{n}.log"; [os.remove(f) for f in glob.glob(O + f"schuss-{n}-*.png")]; foe = ";".join(f"Blue:CONSTRUCTOR,BEHEMOTH,5,-,{x},{y}" for x, y in ((8, 0), (12, 14), (12, -14)))
    e = dict(os.environ, MACHINES_LOOK="Hd", MACHINES_HD_TRIAL=H + "probe-hand", MACHINES_MAP="fortmult,m_desert", MACHINES_CLOCK="noon", MACHINES_WEATHER="0", MACHINES_SCREENSHOT=O + f"schuss-{n}.png", MACHINES_SCREENSHOT_SPAWN=f"Red:{w},-8,0;{foe}", MACHINES_SCREENSHOT_SELECT=w.split(",")[0],
             MACHINES_SCREENSHOT_MOVE="attack,1.5", MACHINES_SCREENSHOT_FOCUS=f"741,697,{pitch},{dist},{yaw}", MACHINES_SCREENSHOT_AFTER=first, MACHINES_SCREENSHOT_FRAMES="24,0.1", MACHINES_REPLAY_DIR=H + "hand-sarge/log/replays")
    try: c = subprocess.run([G, "--path", "C:/Projekte/machines/game", "--resolution", "1600x900"], env=e, stdout=open(L, "w"), stderr=subprocess.STDOUT, timeout=170).returncode
    except subprocess.TimeoutExpired: c = "timeout"
    q = [l.strip() for l in open(L, encoding="utf8", errors="replace") if ("ERROR" in l or "Exception" in l) and "leaked" not in l and "RID" not in l]; print(n, "code", c, "errors", len(q), "pictures", len(glob.glob(O + f"schuss-{n}-*.png")), *[x[:200] for x in q[:3]], flush=True)
