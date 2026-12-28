"""umbenennen.py: four sheets get names that the game does not read as a building's walls (BuildingColours.PartOf: /garrison-1-..., /pod-1-..., /smelter-1-... would paint the room's blue-grey plates in the shells' race colours, red in the blue race)"""
import os
I = "C:/Projekte/machines/renders/hd-parts/innen/"; T = "C:/Projekte/machines/classic/meshy/textures/"
for b, x in (("garrison-1", "garrison-1"), ("pod-1-ion", "pod-1"), ("smelter-1", "smelter-1"), ("smelter-3", "smelter-3")):
    a, n = f"{x}-interior-hand", f"interior-{x}-hand"
    for f in ("bau.json", "raum/modell.py"):
        s = open(I + b + "/" + f, encoding="utf8").read(); open(I + b + "/" + f, "w", encoding="utf8").write(s.replace("interior-" + x + "-hand", a).replace(a, n))
    if os.path.isdir(T + a) and not os.path.exists(T + n): os.rename(T + a, T + n)
    print("RESULT renamed", n, os.path.isdir(T + n))
