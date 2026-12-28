"""Composed Wired heroes from the trial models. held.py <name>=<chassis>,<left>,<right>,<top>[@turn[@race]] ...  -> rad/bild/hand-alle-roh/held-<name>.png, log/held-<name>.log"""
import os, sys, subprocess
H = "C:/Projekte/machines/renders/hd-parts/"; G = "C:/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe"
for a in sys.argv[1:]:
    n, w = a.split("=", 1); w, *r = w.split("@"); o = f"{H}rad/bild/hand-alle-roh/held-{n}.png"; L = f"{H}hand-alle/log/held-{n}.log"
    if os.path.exists(o): os.remove(o)
    e = dict(os.environ, MACHINES_LOOK="Hd", MACHINES_HD_TRIAL=os.environ.get("TRIAL", H + "probe-hand"), MACHINES_HERO_SHOT=f"{o},{w}", MACHINES_HERO_TURN=(r or ["0"])[0], MACHINES_HERO_RACE=r[1] if len(r) > 1 else "red")
    c = subprocess.run([sys.executable, H + "rad/schwer.py", L, G, "--path", "C:/Projekte/machines/game", "--quit-after", "1500"], env=e).returncode
    t = [l for l in open(L, encoding="utf8", errors="replace") if ("ERROR" in l or "hero:" in l or "Exception" in l or "HeroRig" in l) and "leaked" not in l and "RID" not in l]
    print(n, "code", c, "picture", os.path.exists(o), *[x.strip()[:170] for x in t[:6]], sep=" | ", flush=True)
