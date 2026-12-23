"""Wired's heroes as the game composes them (HeroRig) from the trial models: waffen.py <run>...  run = <name>@<turn>[@v] of SETS, or all-<chassis>[@turn[@v]]; v: the earlier stages stand in for Sarge and Old Iron
 -> rad/bild/hand-wired-roh/<run>.png"""
import glob, os, subprocess, sys
H = "C:/Projekte/machines/renders/hd-parts/"; G = "C:/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe"; O = H + "rad/bild/hand-wired-roh/"; os.makedirs(O, exist_ok=True)
ML, PC, HB, FT = "MULTI_LAUNCHER", "PLASMA_CANNON", "HEAVY_BOLTER", "FLAME_THROWER2"
GRUNTS = [("grunt4", ML + "5", ML + "5", FT), ("grunt4", HB + "2", "PULSE_CANNON", "PLASMA_RIFLE"), ("grunt4", "-", "-", "-"), ("grunt5", ML + "2", ML + "5", ML + "5"), ("grunt5", PC + "2", ML + "4", HB + "1"), ("grunt5", "-", "-", "-")]
SETS = {"grunt": GRUNTS,
        "reaper": [("reaper4", ML + "2", ML + "5", "-"), ("reaper4", ML + "1", PC + "1", "-"), ("reaper4", "-", "-", "-"), ("reaper5", ML + "2", ML + "2", FT), ("reaper5", ML + "7", PC + "2", "PULSE_RIFLE"), ("reaper5", "-", "-", "-"),
                   ("widow6", ML + "2", ML + "5", "-"), ("widow6", ML + "7", ML + "3", "-"), ("widow6", "-", "-", "-")],
        "schwer": [("ballista5", ML + "2", ML + "2", ML + "2"), ("ballista5", ML + "1", PC + "2", ML + "7"), ("ballista5", "-", "-", "-"), ("titan6", "-", "-", ML + "2"), ("titan6", "-", "-", ML + "7"), ("titan6", "-", "-", PC + "2"), ("titan6", "-", "-", "-"),
                   ("gorilla5", ML + "2", ML + "2", "-"), ("gorilla5", PC + "2", ML + "1", "-"), ("gorilla5", "-", "-", "-")]}


BASIS = os.environ.get("BASIS", H + "probe-hand").rstrip("/")


def trial(v):
    if not v: return BASIS
    if v == "b": return H + "hand-sarge/log/probe-b"
    d = H + "hand-sarge/log/probe-v/"; os.makedirs(d, exist_ok=True)
    for f in glob.glob(BASIS + "/*.json"):
        n = os.path.basename(f); s = f.replace(".json", "_VORSTUFE.json"); q = d + n
        if "VORSTUFE" in n: continue
        if os.path.exists(q): os.remove(q)
        os.link(s if os.path.exists(s) and "GRUNT" in n else f, q)      # no copies, the disk is nearly full
    return d


for a in sys.argv[1:]:
    n, t, v = (a.split("@") + ["0", "", ""][len(a.split("@")) - 1:])[:3]; o = O + a.replace("@", "_") + ".png"; L = o[:-4] + ".log"
    r = "20"
    if n.startswith("x:"):      # x:<name>:<chassis>,<l>,<r>,<t>[:<rise>[:<look or "alt" for the models of today>]]  one hero, large; o as the caption says
        _, n, w1, r, k = (n.split(":") + ["20", ""][n.count(":") - 2:])[:5]; o = O + "x-" + n + ".png"; L = o[:-4] + ".log"
    w = w1 if a.startswith("x:") else "all," + n[4:] if n.startswith("all-") else "batteries," + ",".join(",".join(r) for r in SETS[n])
    if os.path.exists(o): os.remove(o)
    e = dict(os.environ, MACHINES_LOOK="Hd", MACHINES_HD_TRIAL=trial(v), MACHINES_HERO_SHOT=f"{o},{w}", MACHINES_HERO_TURN=t or "0", MACHINES_HERO_RISE=r)
    if a.startswith("x:") and k: e.pop("MACHINES_HD_TRIAL"); e["MACHINES_LOOK"] = "Hd" if k in ("alt", "kern") else k
    if a.startswith("x:") and k == "kern": e["MACHINES_HD_TRIAL"] = H + "hand-sarge/log/probe-b"
    if n.startswith("dreh"): e["MACHINES_HERO_AIM"] = "60"
    if n.startswith("rueck"): e["MACHINES_HERO_RECOIL"] = "3"
    c = subprocess.run([G, "--path", "C:/Projekte/machines/game"], env=e, stdout=open(L, "w"), stderr=subprocess.STDOUT, timeout=120).returncode      # the whole script runs in one place of the queue: schwer.py <log> python waffen.py
    q = [l.strip() for l in open(L, encoding="utf8", errors="replace") if ("ERROR" in l or "hero:" in l or "Exception" in l) and "leaked" not in l and "RID" not in l and ".png" not in l]
    print(a, "code", c, "picture", os.path.exists(o), *[x[:170] for x in q[:6]], sep=" | ", flush=True)
