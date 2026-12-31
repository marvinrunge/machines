"""lack.py -- <piece>...   the worn finish (rad/lack.py) with the eye in blue instead of the house's amber"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad"); import baukasten as B; from lack import lack
H = "C:/Projekte/machines/renders/hd-parts/hand-raketenpanzer/"
for t in sys.argv[sys.argv.index("--") + 1:]: lack({"wanne": "rocket-tank-hull-hand", "turm": "rocket-tank-turret-hand", "werfer": "rocket-tank-pod-hand"}[t], H + t + "/bau", .42, {}, glow=(.0, .58, 1.), zutaten=True)
