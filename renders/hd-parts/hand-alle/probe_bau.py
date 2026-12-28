"""Builds a hand-built piece again into hand-alle/probe/<piece>/bau/, touching nothing else (no texture, no old maps): blender -b -P probe_bau.py -- <path of modell.py> <piece> <size>"""
import sys, runpy
sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad"); import os, baukasten as B
A = sys.argv[sys.argv.index("--") + 1:]; OUT = "C:/Projekte/machines/renders/hd-parts/hand-alle/probe/" + A[1] + "/bau/"; os.makedirs(OUT, exist_ok=True); first = B.Kit.__init__
B.Kit.__init__ = lambda s, name, out: first(s, name, OUT); B.paint = B.preview = lambda *a, **k: None
sys.argv = [A[0], "--", A[2]]; runpy.run_path(A[0], run_name="__main__")
