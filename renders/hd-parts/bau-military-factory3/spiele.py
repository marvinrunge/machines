"""spiele.py <set>... : several match pictures (../bau-teile/gefecht.py) one after the other in ONE place of the shared queue; sets: zivil, lab1, lab3, factory3, factory4, factory5"""
import os, runpy, shutil, subprocess, sys, time
H = "C:/Projekte/machines/renders/hd-parts/"; sys.path.insert(0, H + "rad"); import schwer
F = "fokus=741,697,30,75,"
SETS = {"weit4": [("bau-military-factory4", "name=weit", "fokus=741,697,24,115,60", "ab=20", "n=2,1", "viel=3", "rein=60,30")], **{f"raus{f}": [(f"bau-military-factory{f}", "name=raus", F + "110", "ab=45", "n=9,13", "viel=3", "rein=60,30")] for f in (3, 4, 5)}, "zivil": [("bau-civilian-lab", "name=zu", "rein=24,0", "ab=2", "n=14,3")],
        **{f"lab{f}": [(f"bau-military-lab{f}", "name=tor", "ab=2", "n=14,1.2"), (f"bau-military-lab{f}", "name=zu", "rein=24,0", "ab=2", "n=14,3"), (f"bau-military-lab{f}", "name=arbeit", "ab=14", "n=3,2", "viel=2", "fokus=741,697,40,50,60")] for f in (1, 3)},
        **{f"factory{f}": [(f"bau-military-factory{f}", "name=vorn", F + "70", "ab=2", "n=2,1"), (f"bau-military-factory{f}", "name=arbeit", F + "110", "ab=2", "n=10,4", "viel=3"), (f"bau-military-factory{f}", "name=hinten", F + "250", "ab=4", "n=2,1.3", "viel=3")] for f in (3, 4, 5)}}
if not os.environ.get("SPIEL_PLATZ"): sys.exit(schwer.run([sys.executable, *sys.argv], None, {"SPIEL_PLATZ": "1"}, 1700))


def run(cmd, log=None, env=None, timeout=900):
    with open(log, "w", encoding="utf8") as o:
        try: return subprocess.run(cmd, stdout=o, stderr=subprocess.STDOUT, env={**os.environ, **(env or {})}, timeout=timeout).returncode
        except subprocess.TimeoutExpired: return 124


schwer.run = run      # the place is already held
for s in sys.argv[1:]:
    for a in SETS[s]:
        for _ in range(12):      # the page file of the match before shrinks a little later
            if shutil.disk_usage("C:/").free > 8.5e9: break
            time.sleep(5)
        else: sys.exit("DISK LOW")
        sys.argv = ["gefecht.py", *a]; runpy.run_path(H + "bau-teile/gefecht.py", run_name="__main__")
print("FERTIG", flush=True)
