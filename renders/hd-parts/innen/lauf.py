"""lauf.py <building> <steps>: runs inside one place of the queue (start through sicher.py)
bau=<size>, lack, ao  -> bau.py on innen/<building>;  setz;  alt / neu: Blender looks at the original / the trial;  spiel=alt|neu: the game's own pictures;  tafel"""
import json, os, shutil, subprocess, sys
H = "C:/Projekte/machines/renders/hd-parts/"; I = H + "innen/"; b = sys.argv[1]; D = I + b + "/"; B = ["C:/Program Files/Blender Foundation/Blender 5.2/blender.exe", "-b", "--factory-startup", "--python-exit-code", "1", "-P"]; os.makedirs(D + "log", exist_ok=True); E = json.load(open(D + "bau.json", encoding="utf8"))


def lauf(cmd, log=None, env=None):
    if shutil.disk_usage("C:/").free < 5.5e9: sys.exit("disk below 5.5 GB")
    p = subprocess.run(cmd, stdout=open(log, "w") if log else None, stderr=subprocess.STDOUT if log else None, env={**os.environ, **(env or {})}, timeout=900); print(os.path.basename(str(log)), "code", p.returncode, "free", round(shutil.disk_usage("C:/").free / 1e9, 2), flush=True)
    if log:
        for l in open(log, errors="replace"):
            if "RESULT" in l: print("   ", l.strip()[:260], flush=True)
    if p.returncode: print(open(log, errors="replace").read()[-1200:] if log else ""); sys.exit(p.returncode)


for w in sys.argv[2:]:
    k, _, v = w.partition("=")
    if k.split(":")[0] in ("bau", "lack"): lauf([sys.executable, "-u", H + "bau-teile/bau.py", "innen/" + b, w])
    elif k == "weiss" and not os.path.exists("C:/Projekte/machines/classic/meshy/textures/" + E["teile"][v.split(",")[0]]["textur"] + "/emission.png"): print("no lamps in", v)
    elif k == "weiss": v, _, z = v.partition(","); lauf([*B, I + "weiss.py", "--", E["teile"][v]["textur"], D + v + "/bau", *([z] if z else [])], D + "log/weiss.log")
    elif k == "dunkel": lauf([*B, I + "dunkel.py", "--", E["teile"][v]["textur"], D + v + "/bau", json.dumps(E["teile"][v]["dunkel"])], D + "log/dunkel.log")
    elif k == "klein": lauf([sys.executable, "-u", I + "klein.py"])
    elif k == "setz": lauf([sys.executable, "-u", I + "setz.py", b])
    elif k == "ao": lauf([*B, I + "schatten.py", "--", b], D + "log/ao.log")
    elif k in ("alt", "neu"):
        q = "C:/Projekte/machines/classic/built/models/red/" if k == "alt" else H + "probe-hand/"; lauf([*B, I + "blick.py", "--", q + E["id"] + ".json", D + "sicht/" + k, *(v.split(";") if v else E["augen"])], D + f"log/{k}.log")
    elif k == "spiel": lauf([sys.executable, "-u", I + "spiel.py", b, *v.split(",")])
    elif k == "rasse": r, *n = v.split(","); lauf([sys.executable, "-u", I + "spiel.py", b, "neu", *n], env={**os.environ, "RASSE": r, "ZUSATZ": "-" + r})
    elif k == "arbeit": lauf([sys.executable, "-u", I + "spiel.py", b, "neu", *v.split(",")], env={**os.environ, "HELFER": "5", "NACH": "100", "ZUSATZ": "-arbeit"})
    elif k == "tafel": lauf([*B, H + "bau-teile/bau_tafel.py", "--", D + "tafel.json"], D + "log/tafel.log")
