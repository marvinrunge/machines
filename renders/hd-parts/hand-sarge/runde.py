"""One round in ONE place of the queue: runde.py <step>...    bau=<size>  lack  anbau=<folder or ->  spiel (dotnet build of the game)  waffen=<run>;<run>  match=<run>;<run>   -> log/runde.txt"""
import json, os, subprocess, sys
R = "C:/Projekte/machines/"; H = R + "renders/hd-parts/"; D = H + "hand-sarge/"; LOG = D + "log/"
if os.environ.get("RUNDE") != "1": sys.path.insert(0, H + "rad"); from schwer import run; sys.exit(run([sys.executable, *sys.argv], LOG + os.environ.get("RUNDELOG", "runde.txt"), {"RUNDE": "1"}, 1700))
BL = "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe"; F = ["-b", "--factory-startup", "--python-exit-code", "1", "-P"]; T = "kaesten"; TEX = "wired-kasten-hand"; U = .45; b = D + T + "/bau"; say = lambda *a: print(*a, flush=True); PY = sys.executable
def go(name, cmd, log, words=()):
    with open(LOG + log, "w", encoding="utf8") as f: c = subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT, cwd=H).returncode
    L = open(LOG + log, encoding="utf8", errors="replace").read().splitlines(); [say("  ", l.strip()[:300]) for l in L if any(w in l for w in words)]; say(name, "ok" if c == 0 else f"FAILED {c}")
    if c: [say("  ", l[:300]) for l in L[-8:]]; sys.exit(1)
for w in sys.argv[1:]:
    k, _, v = w.partition("=")
    if k == "bau": os.makedirs(b, exist_ok=True); go("bau", [BL, *F, D + T + "/modell.py", "--", v], "bau-kaesten.log", ["RESULT tri"]); go("rein", [PY, H + "rad/rein.py", "hand-sarge/" + T], "rein.log", ["RESULT"])
    elif k == "lack": go("karten", [BL, "-b", b + "/szene.blend", "--python-exit-code", "1", "-P", H + "rad/mehr_karten.py", "--", b, f"{U * .17:.3f}", f"{U * 1.05:.3f}"], "karten.log"); json.dump({"textur": TEX, "mass": U, "toene": {}}, open(b + "/lack.json", "w")); go("lack", [BL, *F, H + "rad/lackiere.py", "--", "hand-sarge/" + T, "zutaten"], "lack.log", ["RESULT lack"])
    elif k == "anbau": go("anbau", [PY, D + "anbau.py", *([] if v == "-" else [v])], "anbau.log", ["triangles"])
    elif k == "colossus": os.environ["KETTE"] = "1"; go("colossus", [PY, H + "hand-colossus/kette.py", *v.split(";")], "colossus.log", ["RESULT", "triangles", "studio", "FAILED"])
    elif k == "basis": os.environ["BASIS"] = D + "log/" + v
    elif k == "studio": go("studio", [PY, D + "studio.py", *v.split(";")], "studio.log", ["studio"])
    elif k == "spiel": go("spiel", ["dotnet", "build", R + "game", "-v", "q", "-nologo"], "spielbau.log", [" error "])
    elif k in ("waffen", "match", "schuss"): go(k, [PY, D + {"waffen": "waffen.py", "match": "spiel.py", "schuss": "schuss.py"}[k], *v.split(";")], k + ".log", ["code", "hero:", "ERROR", "pictures"])
say("fertig")
