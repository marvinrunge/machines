import subprocess, sys
I = "C:/Projekte/machines/renders/hd-parts/innen/"; subprocess.run([sys.executable, "-u", I + "umbenennen.py"], check=True); sys.exit(subprocess.run([sys.executable, "-u", I + "beide.py", *sys.argv[1:]]).returncode)
