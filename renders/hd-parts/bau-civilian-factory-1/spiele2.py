"""All match checks of the civil group and the pictures without pads in one place of the queue; log: gefecht2.txt"""
import os, runpy, subprocess, sys
H = "C:/Projekte/machines/renders/hd-parts/"; sys.path.insert(0, H + "rad"); import schwer
L = H + "bau-civilian-factory-1/gefecht2.txt"
if "innen" not in sys.argv: sys.exit(schwer.run([sys.executable, __file__, "innen"], L, None, 1700))


def direkt(cmd, log=None, env=None, timeout=900):
    out = open(log, "w", encoding="utf8") if log else None
    try: return subprocess.run(cmd, stdout=out, stderr=subprocess.STDOUT if out else None, env={**os.environ, **(env or {})}, timeout=timeout).returncode
    except subprocess.TimeoutExpired: return 124


schwer.run = direkt; os.environ["ZIVIL_INNEN"] = "1"; os.chdir(H)
for a in ("bau-garrison-1 name=rein fokus=745,697,30,62,90 rein=52,-3;52,3 wahl=TECHNICIAN n=16,1.5 ab=2", "bau-civilian-lab-3 name=zu fokus=741,697,30,62,90 rein=30,0 n=14,3 ab=2",
          "bau-civilian-factory-1 name=raus fokus=745,697,30,75,110 rein=60,30 n=9,12 ab=45 viel=3", "bau-civilian-factory-3 name=raus fokus=745,697,30,80,110 rein=60,30 n=9,12 ab=45 viel=3", "bau-civilian-factory-5 name=raus fokus=745,697,30,85,110 rein=60,30 n=9,12 ab=45 viel=3"):
    os.environ.pop("MACHINES_SCREENSHOT_MOVE", None)
    if "garrison" in a: os.environ["MACHINES_SCREENSHOT_MOVE"] = "enter,4"
    sys.argv = ["gefecht.py", *a.split()]
    try: runpy.run_path(H + "bau-teile/gefecht.py", run_name="__main__")
    except Exception as e: print("FAILED", a, repr(e), flush=True)
print("fertig", flush=True)
