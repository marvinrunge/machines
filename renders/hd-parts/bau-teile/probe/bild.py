"""painted picture of the parts' trial: bild.py -> probe/probe-lack.png (two views beside each other, without the building's soft shade)"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from bau_teile import B
from baukasten import preview
D = "C:/Projekte/machines/renders/hd-parts/bau-teile/probe/"
preview("bau-teile-probe", D + "bau", [("probe", [(0, 0, 0)])], D + "probe-lack.png", [(20, 22), (-50, 38)], 1500); print("RESULT painted")
