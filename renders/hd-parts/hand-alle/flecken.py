"""Coloured patches round wrecks and white machines at the start: smallest scenes. flecken.py <tag> [scene/variant ...] -> rad/bild/hand-alle-roh/fl-<tag>-<scene>-<variant>-<k>.png
Scenes: tot (a blue Knight and Grunt destroyed as they are put down, red technician and Grunt just stand there), schuss (nearly dead ones shot in their first two seconds). Variants: trial, ohne (no trial folder), original."""
import glob, os, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad"); from schwer import run
R = "C:/Projekte/machines/"; H = R + "renders/hd-parts/"; G = "C:/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe"
OUT = H + "rad/bild/hand-alle-roh/"; LOG = H + "hand-alle/log/"
S = {"tot": ("Red:TECHNICIAN,LAB_TECH,2,-,-4,-6;Red:AGGRESSOR,GRUNT,2,L_BOLTER,-4,4;Blue:AGGRESSOR,KNIGHT,4,LR_MULTI_LAUNCHER3_X2,-17,-3;Blue:AGGRESSOR,GRUNT,2,L_BOLTER,-15,7", {"MACHINES_SCREENSHOT_KILL": "1"}),
     "schuss": ("Red:AGGRESSOR,GRUNT,2,L_BOLTER,-8,-6;Red:AGGRESSOR,KNIGHT,3,LR_HEAVY_BOLTER2_X2,-8,2;Red:AGGRESSOR,GRUNT,3,LR_HEAVY_BOLTER1_X2,-8,10;Blue:AGGRESSOR,KNIGHT,4,LR_MULTI_LAUNCHER3_X2,-17,-3;Blue:AGGRESSOR,KNIGHT,4,LR_MULTI_LAUNCHER3_X2,-17,8",
                {"MACHINES_SCREENSHOT_HURT": "0.01", "MACHINES_SCREENSHOT_SELECT": "NIX"})}
tag = sys.argv[1]


def one(job):
    s, v = job.split("/"); spawn, more = S[s]; n = f"fl-{tag}-{s}-{v}"; [os.remove(f) for f in glob.glob(OUT + n + "-*.png")]
    env = {"MACHINES_LOOK": "Original" if v == "original" else "Hd", "MACHINES_MAP": "fortmult,m_desert", "MACHINES_CLOCK": "noon", "MACHINES_WEATHER": "0", "MACHINES_SCREENSHOT": OUT + n + ".png", "MACHINES_SCREENSHOT_SPAWN": spawn,
           "MACHINES_SCREENSHOT_FOCUS": "741,697,34,34,0", "MACHINES_SCREENSHOT_AFTER": "0.2", "MACHINES_SCREENSHOT_FRAMES": "14,0.25", "MACHINES_HD_TRIAL": H + "probe-hand" if v == "trial" else "", "MACHINES_REPLAY_DIR": LOG + "replays", **more}
    log = LOG + n + ".log"; c = run([G, "--path", R + "game", "--resolution", "1280x720"], log, env, 240)
    e = [x.strip() for x in open(log, encoding="utf8", errors="replace") if ("ERROR" in x or "Exception" in x) and "leaked" not in x and "RID" not in x]
    print(job, "code", c, "errors", len(e), (e or [""])[0][:200], "pictures", len(glob.glob(OUT + n + "-*.png")), flush=True)


list(ThreadPoolExecutor(2).map(one, sys.argv[2:] or [f"{s}/{v}" for s in S for v in ("trial", "ohne", "original")])); print("ENDE")
