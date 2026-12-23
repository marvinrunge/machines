import sys; sys.path.insert(0,"C:/Projekte/machines/renders/hd-parts/rad")
from schwer import run
B="C:/Program Files/Blender Foundation/Blender 5.2/blender.exe"
sys.exit(run([B,"-b","--factory-startup","-P","C:/Projekte/machines/renders/hd-parts/rad/kacheln.py","--",*sys.argv[1:]],"C:/Projekte/machines/renders/hd-parts/hand-geo1/k.log"))
