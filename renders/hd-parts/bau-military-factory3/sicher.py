"""sicher.py <script.py> <args>...   one job in ONE place of the shared queue, started only while at least 8.5 GB are free: gives the place back and tries again a minute later when the disk is low or the queue gave up"""
import os, shutil, subprocess, sys, time
sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad"); import schwer
if os.environ.get("SICHER"):
    if shutil.disk_usage("C:/").free < 8.5e9: sys.exit(75)
    sys.exit(subprocess.run([sys.executable, "-u", *sys.argv[1:]]).returncode)
for _ in range(240):
    try: c = schwer.run([sys.executable, *sys.argv], None, {"SICHER": "1", "BAU_PLATZ": "1", "SPIEL_PLATZ": "1"}, 1700)
    except SystemExit: continue
    if c != 75: sys.exit(c)
    time.sleep(60)
