"""All match checks of the civil group and the pictures without pads in one place of the queue; log: gefecht.txt"""
import os, runpy, subprocess, sys
H = "C:/Projekte/machines/renders/hd-parts/"; sys.path.insert(0, H + "rad"); import schwer
L = H + "bau-civilian-factory-1/gefecht.txt"
if "innen" not in sys.argv: sys.exit(schwer.run([sys.executable, __file__, "innen"], L, None, 1700))


def direkt(cmd, log=None, env=None, timeout=900):
    out = open(log, "w", encoding="utf8") if log else None
    try: return subprocess.run(cmd, stdout=out, stderr=subprocess.STDOUT if out else None, env={**os.environ, **(env or {})}, timeout=timeout).returncode
    except subprocess.TimeoutExpired: return 124


schwer.run = direkt; os.environ["ZIVIL_INNEN"] = "1"; os.chdir(H)
for a in ("bau-garrison-1 name=tor fokus=741,697,28,55,90 n=16,0.7 ab=2", "bau-civilian-lab-3 name=tor fokus=741,697,30,60,90 n=16,0.7 ab=2 viel=2", "bau-civilian-factory-1 name=arbeit fokus=741,697,32,70,60 n=10,1.5 ab=2 viel=3",
          "bau-civilian-factory-3 name=arbeit fokus=741,697,32,85,60 n=10,1.5 ab=2 viel=3", "bau-civilian-factory-5 name=arbeit fokus=741,697,32,95,60 n=10,1.5 ab=2 viel=3"):
    sys.argv = ["gefecht.py", *a.split()]
    try: runpy.run_path(H + "bau-teile/gefecht.py", run_name="__main__")
    except Exception as e: print("FAILED", a, repr(e), flush=True)
sys.argv = ["ohne_pad.py"]; runpy.run_path(H + "bau-civilian-factory-1/ohne_pad.py", run_name="__main__"); print("fertig", flush=True)
