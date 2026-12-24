"""beide.py <building>:<steps joined by +> ... : several buildings in one place of the queue"""
import subprocess, sys
bad = 0
for a in sys.argv[1:]:
    b, _, s = a.partition(":"); r = subprocess.run([sys.executable, "-u", "C:/Projekte/machines/renders/hd-parts/innen/lauf.py", b, *s.split("+")]).returncode
    if r: bad = r; print("FAILED", a, r, flush=True)
sys.exit(bad)
