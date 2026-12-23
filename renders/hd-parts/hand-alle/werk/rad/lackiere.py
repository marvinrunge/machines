"""Paints hand-built pieces in the worn finish: lackiere.py -- <key>...      (keys below; karten2.npz first, see lackiere.sh)"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-alle/werk/rad"); import baukasten as B; from lack import lack
W = "C:/Projekte/machines/renders/hd-parts/"; C5 = "administrator-5-commander-hand-2"
# folder: texture, size of the marks, tones of its own, views for the picture
WHO = {"c5rumpf": (C5 + "-eigen", 1., {}, [("hip", [(0, 0, 0)]), ("body", [(-.13, 0, 1.44)]), ("head", [(-.08, .01, 2.14)])]), "c5duese": (C5 + "-hv-eigen", 1., {}, [("hv", [(0, 0, 0)])]),
       "turm1": ("emplacement-turret-1", .45, {"extra": ((.270, .165, .105), (.150, .088, .058), (.385, .255, .165))}, [("hip", [(0, 0, 0)]), ("body", [(0, 0, 0)]), ("tank", [(0, 0, 1.216)])]),
       "turm2": ("emplacement-turret-2", .55, {}, [("hip", [(0, 0, 0)]), ("body", [(0, 0, 1.33)]), ("schulter", [(0, 1.2, 1.82)])]), "turm3": ("emplacement-turret-3", .55, {}, [("hip", [(0, 0, 0)]), ("body", [(0, 0, 1.65)]), ("schulter", [(0, 1.41, 2.28)])]),
       "wacht3": ("emplacement-sentry-3", .55, {}, [("hip", [(0, 0, 0)]), ("body", [(0, 0, 1.66)])]), "wacht4": ("emplacement-sentry-4", .8, {"extra": ((.72, .70, .65), (.50, .465, .41), (.82, .805, .77))}, [("hip", [(0, 0, 0)]), ("body", [(0, 0, .5)]), ("kasten", [(-.44, 2, 2.97)])]),
       "raketen4": ("emplacement-launcher-4", 1.1, {"extra": ((.12, .47, .11), (.06, .26, .07), (.24, .62, .20))}, [("hip", [(0, 0, 0)]), ("body", [(0, 0, 4.54)])]),
       "carrier1": ("resource-carrier-1-hull", 0.75, {}, [("hull", [(0, 0, 0)])]),
       "carrier2": ("resource-carrier-2-hull", 0.95, {}, [("hull", [(0, 0, 0)])]),
       "carrier3": ("resource-carrier-3-hull", 0.85, {}, [("head", [(0, 0, 0)]), ("hip", [(0, 0, 0)])]),
       "carrier4": ("resource-carrier-4-hull", 1.25, {}, [("hull", [(0, 0, 0)])]),
       "carrier5": ("resource-carrier-5-hull", 1.6, {}, [("hull", [(0, 0, 0)])]),
       "apc2": ("apc-2-hull", 1.6, {}, [("hull", [(0, 0, 0)])]),
       "apc4": ("apc-4-hull", 1.7, {}, [("hull", [(0, 0, 0)])]),
       "apc5": ("apc-5-hull", 1.4, {}, [("hull", [(0, 0, 0)])]),
       "arme": ("technician-arm", 0.35, {}, [("arm", [(0, 0, 0)])]),
       "kasten": ("hover-housing", 0.45, {}, [("hv", [(0, 0, 0)])]),
       "brainbox5": ("technician-5-brain-box", 0.42, {}, [("body", [(0, 0, 0)])]),
       "labtech2": ("technician-2-lab-tech", 0.35, {}, [("head", [(0, 0, 0)])]),
       "techboy3": ("technician-3-tech-boy", 0.5, {}, [("body", [(0, 0, 0)])]),
       "geo2": ("geo-locator-2-hull", 0.6, {}, [("head", [(0, 0, 0)])]),
       "geo3": ("geo-locator-3-hull", 0.9, {}, [("body", [(0, 0, 0)])]),
       "spy3": ("spy-locator-3-hull", 0.45, {}, [("head", [(0, 0, 0)])]),
       "spy5": ("spy-locator-5-hull", 0.42, {}, [("head", [(0, 0, 0)])]),
       "grunt1": ("aggressor-1-grunt-hand", .42, {}, []), "grunt2": ("aggressor-2-grunt-hand", .42, {}, []), "grunt3": ("aggressor-3-grunt-hand", .55, {}, []), "bolter": ("grunt-bolter-hand", .32, {}, []), "hbolter": ("grunt-heavy-bolter-hand", .38, {}, []),
       "r3rumpf": ("aggressor-3-assassin-hull-lack", 0.9, {}, []),
       "r3bein": ("aggressor-3-assassin-l1t-lack", 0.7, {}, []),
       "r3becken": ("aggressor-3-assassin-pelvis-lack", 0.9, {}, []),
       "r3kasten": ("aggressor-3-assassin-fplat-lack", 0.4, {}, []),
       "r3antenne": ("aggressor-3-assassin-antenna-lack", 0.3, {}, []),
       "radlack": ("wheel-hd-lack", .35, {}, [])}
# further words: age=<0..1>, grund (Gemini's base pictures), as=<texture ending>, haupt=/zweit=/metall=<r,g,b> other colours for red, yellow and the dark metal
import json, os      # a folder with bau/lack.json brings its own entry (einheit.py)
for w in sys.argv[sys.argv.index("--") + 1:]:
    if w not in WHO and os.path.exists(W + w + "/bau/lack.json"): q = json.load(open(W + w + "/bau/lack.json")); WHO[w] = (q["textur"], q["mass"], {k: tuple(map(tuple, v)) for k, v in q["toene"].items()}, [])
A = sys.argv[sys.argv.index("--") + 1:]; kw = {}; end = ""; T2 = {}
for w in [w for w in A if w not in WHO]:
    k, _, v = w.partition("=")
    if k == "age": kw["age"] = float(v)
    elif k in ("grund", "zutaten"): kw[k] = True
    elif k == "as": end = v
    else: T2.update({q: (tuple(map(float, v.split(","))), None, None) for q in {"haupt": ("red",), "zweit": ("yellow",), "metall": ("black", "gun")}[k]})
for f in [w for w in A if w in WHO]:
    tex, unit, tones, show = WHO[f]; tex += end; lack(tex, W + f + "/bau", unit=unit, tones={**tones, **T2}, **kw)
    if show: B.preview(tex, W + f + "/bau/", show, W + f + f"/bau/sicht-lack{end}.png", [(35, 25), (215, 25)], size=900)
