"""alles.py <steps>: runs in one place of the queue (start it through sicher.py). bau=..., lack, ao go to bau.py; setz; sicht[=..] outside, innen, offen (doors open, close by), bild=.., tor=.. (Studio, doors open), rassen=.."""
import os, shutil, subprocess, sys, glob
H = "C:/Projekte/machines/renders/hd-parts/"; D = H + "bau-bunker/"; B = ["C:/Program Files/Blender Foundation/Blender 5.2/blender.exe", "-b", "--factory-startup", "--python-exit-code", "1", "-P"]
G = "C:/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe"; [os.makedirs(D + q, exist_ok=True) for q in ("log", "bild")]


def lauf(cmd, log=None, env=None):
    if shutil.disk_usage("C:/").free < 5.5e9: sys.exit("disk below 5.5 GB")
    p = subprocess.run(cmd, stdout=open(log, "w") if log else None, stderr=subprocess.STDOUT if log else None, env={**os.environ, **(env or {})}, timeout=900); print(os.path.basename(str(log)), "code", p.returncode, "free", round(shutil.disk_usage("C:/").free / 1e9, 2), flush=True)
    if p.returncode: print(open(log, errors="replace").read()[-900:] if log else ""); sys.exit(p.returncode)


for w in sys.argv[1:]:
    k, _, v = w.partition("="); vs = v.split(",") if v else []
    if k.split(":")[0] in ("bau", "lack", "ao"): lauf([sys.executable, "-u", H + "bau-teile/bau.py", "bau-bunker", w])
    elif k == "setz": lauf([sys.executable, "-u", D + "setz.py"])
    elif k == "tafeln": lauf([sys.executable, "-u", D + "tafeln.py"])
    elif k == "sicht": lauf([*B, H + "bau-teile/bau_sicht.py", "--", "bau-bunker/ansicht", *vs], D + "log/sicht.log")
    elif k in ("innen", "offen"): lauf([*B, D + "innenbild.py", "--", k, *vs], D + f"log/{k}.log")
    elif k in ("bild", "tor", "rassen"):
        for a in vs:
            o = f"{D}studio/{k}-{a}"; os.makedirs(o, exist_ok=True)
            lauf([G, "--path", "C:/Projekte/machines/game", "res://scenes/Studio.tscn"], o + ".log", {"MACHINES_LOOK": "Hd", "MACHINES_STUDIO": f"{o},GARRISON", "MACHINES_STUDIO_VIEW": a.replace("_", ","), "MACHINES_HD_TRIAL": D + ("probe-offen/" if k == "tor" else "probe/"), **({"MACHINES_STUDIO_RACES": "1"} if k == "rassen" else {})})
            for x in glob.glob(f"{o}/*/*-1-context.png") + glob.glob(f"{o}/*/*-1-races.png"): shutil.copy(x, f"{D}bild/{k}{'-r' if 'races' in x else ''}-{a}.png"); print(x)
