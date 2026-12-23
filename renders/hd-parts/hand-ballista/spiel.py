"""spiel.py: the Ballista 4 in a match (red and yellow, firing) and as the Wired chassis ballista4 with other weapons; through stapel.py -> rad/bild/hand-alle-roh/b4-*.png"""
import glob, os, sys
sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad"); from schwer import run
R = "C:/Projekte/machines/"; H = R + "renders/hd-parts/"; G = "C:/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe"; O = H + "rad/bild/hand-alle-roh/"; L = H + "hand-ballista/log/"; T = H + "probe-hand"
u = lambda r, s, l, w, x, y: f"{r}:AGGRESSOR,{s},{l},{w},{x},{y}"
def go(n, args, env):
    c = run([G, "--path", R + "game", *args], L + n + ".log", {"MACHINES_LOOK": "Hd", "MACHINES_HD_TRIAL": T, **env}, 240); e = [x.strip() for x in open(L + n + ".log", encoding="utf8", errors="replace") if ("ERROR" in x or "Exception" in x or "hero:" in x) and "leaked" not in x and "RID" not in x]; print(n, "code", c, len(e), e[:2], flush=True)
for n, w, t, r in (("a", "ballista4,PLASMA_CANNON1,HEAVY_BOLTER1,-", "30", "yellow"), ("b", "ballista4,PULSE_RIFLE,AUTO_CANNON,-", "0", "red")):
    go("b4-held-" + n, ["--quit-after", "1500"], {"MACHINES_HERO_SHOT": f"{O}b4-held-{n}.png,{w}", "MACHINES_HERO_TURN": t, "MACHINES_HERO_RACE": r})
M = "LR_MULTI_LAUNCHER2_X2"; go("b4-spiel", ["--resolution", "1920x1080"], {"MACHINES_MAP": "fortmult,m_desert", "MACHINES_CLOCK": "noon", "MACHINES_WEATHER": "0", "MACHINES_SCREENSHOT": O + "b4-spiel.png", "MACHINES_SCREENSHOT_SPAWN": ";".join([u("Red", "BALLISTA", 4, M, -8, -7), u("Yellow", "BALLISTA", 4, M, 5, 7), u("Red", "GRUNT", 1, "R_BOLTER", -4, 3), u("Blue", "GRUNT", 1, "R_BOLTER", 8, -3)]),
   "MACHINES_SCREENSHOT_FOCUS": "741,697,30,52,75", "MACHINES_SCREENSHOT_AFTER": "3", "MACHINES_SCREENSHOT_FRAMES": "6,0.8", "MACHINES_REPLAY_DIR": L + "replays", "MACHINES_SCREENSHOT_SELECT": "AGGRESSOR", "MACHINES_SCREENSHOT_MOVE": "attack,1.5"})
