"""sicher.py <log> <script.py> <args>: one job in one place of the queue through the coordinator's allein.py (500 s of waiting, then again); starts only with 6.5 GB free, says so if the disk stays low for 15 minutes"""
import os, shutil, subprocess, sys, time
A = "C:/Users/marvi/AppData/Local/Temp/claude/s/969979887839/scratchpad/allein.py"; voll = lambda: shutil.disk_usage("C:/").free < 6.5e9
if os.environ.get("SICHER"):
    if voll(): sys.exit(75)
    sys.exit(subprocess.run([sys.executable, "-u", *sys.argv[1:]]).returncode)
t0 = None; log = open(sys.argv[1], "w")
for _ in range(400):
    if voll():
        t0 = t0 or time.time()
        if time.time() - t0 > 900: sys.exit("disk low for 15 minutes")
        time.sleep(20); continue
    t0 = None; r = subprocess.run([sys.executable, "-u", A, "500", sys.executable, "-u", __file__, *sys.argv[2:]], env={**os.environ, "SICHER": "1", "BAU_PLATZ": "1", "SPIEL_PLATZ": "1"}, stdout=log, stderr=subprocess.PIPE, text=True)
    if r.returncode == 75 or "nicht frei" in r.stderr: continue
    log.write(r.stderr[-900:] + f"\nexit {r.returncode}\n"); log.flush(); print(open(sys.argv[1]).read()[-2500:]); sys.exit(r.returncode)
