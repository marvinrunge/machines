import re, runpy, subprocess, sys
H = "C:/Projekte/machines/renders/hd-parts/"; b = "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe"
sys.exit(subprocess.run([b, "-b", "--factory-startup", "--python-exit-code", "1", "-P", H + "bau-teile/bau_tafel.py", "--", H + "innen/uebersicht.json"]).returncode)
