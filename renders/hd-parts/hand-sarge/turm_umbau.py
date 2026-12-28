"""Once: the Colossus's side weapons go from the hull's shoulders up to the turret (user 2026-12-23). Changes hand-colossus/turm/modell.py, wanne/modell.py and setzen.py; copies of before in hand-colossus/log/*-vor-turm.py"""
import os
os.chdir("C:/Projekte/machines/renders/hd-parts"); D = "hand-colossus/"


def ed(f, *prs):
    s = open(D + f, encoding="utf8", newline="").read(); c = "\r\n" in s; s = s.replace("\r\n", "\n")
    for a, n in prs: assert s.count(a) == 1, (f, s.count(a), a[:70]); s = s.replace(a, n)
    open(D + f, "w", encoding="utf8", newline="").write(s.replace("\n", "\r\n") if c else s)


w = open(D + "wanne/modell.py", encoding="utf8").read()
i = w.index("    # the shoulders: thick straight stumps"); j = w.index("    k.mid = S.mid\n\n\ndef skirt"); arms = w[i:j]
h0 = w.index("    # hoses from the ledge into the plinth"); h1 = w.index("    # behind: a wide cooler, yellow bars")
w = w.replace(arms, "").replace(w[h0:h1], '''    # the side weapons hang on the turret now (user 2026-12-23): the ledge under them has a cooler on each side, and nothing stands up into the turret's way
    for sd in X: k.mid = S.mid; F = S.F(3, sd, .5, 4.5); vent(k, F, -1.30, 1.30, -.24, .24, 4, h=.13, mat="steel", w=.10); [k.rect(F, a - .30, a + .30, -.26, .26, .095, "red", h0=.03, cut=.06, wh=.02, low=False) for a in (-1.95, 1.95)]
''').replace("the two shoulders that carry the side launchers; and a track's skirt", "and a track's skirt")
open(D + "wanne/modell.py", "w", encoding="utf8").write(w)
box = arms[arms.index("        # the box: eight corners"):]
new = '''    # the arms (user 2026-12-23: the side weapons belong up on the turret): a short thick stump straight out of each side of the helmet, a steel turntable, the armoured box every weapon stands in with its foot towards the turret
    for sd in X:
        o = V((.45, sd * 4.30, 8.0)); d = V((0, sd, 0)); w = V((0, 0, -1)); u = w.cross(d).normalized(); O = lambda t, r: circ(o - d * t, u, w, r, 8, .5); r = [O(2.4, 1.36), O(1.30, 1.34), O(.42, 1.22), O(.26, 1.10)]; k.mid = o - d; k.loft(r, "black", cap0=False, wh=.05)
        c = [i for i in range(8) if ((r[1][i] + r[1][(i + 1) % 8]) / 2 - (o - d * 1.3)).normalized().z > -.2]; [wrap(k, at(r[a], r[a + 1], e), at(r[a], r[a + 1], f), (i,), .050 if i in c else .04, "red" if i in c else "gun", inset=.04, wh=.03, low=False) for i in range(8) for a, e, f in ((0, .30, .97), (1, .05, .62))]
        wrap(k, at(r[1], r[2], .68), at(r[1], r[2], .97), range(8), .07, "yellow", inset=.01, wh=.025, low=False); drum(k, o - d * .30, d, [(0, 1.08), (.24, 1.08), (.30, 1.02), (.30, .84), (.24, .80)], "steel", n=14, wh=.02, coarse=[(0, 1.08), (.30, 1.05), (.30, .80)])
''' + box + '''        # a hose from the stump round to the helmet's rear quarter
        k.mid = H.mid; p = [(-.50, sd * 3.72, 7.62), (-1.45, sd * 4.45, 7.15), (-2.60, sd * 4.15, 6.35), (-2.75, sd * 2.75, 6.45)]; hose(k, p, .160, .190, 20, "gun", n=6, m=7, nh=24); q = (-.72, sd * 3.88, 7.52); k.tube(p[0], q, .25, "steel", n=8, cap0=False, high=False); k.tube(p[0], q, .25, "steel", n=24, low=False, wh=.03)
    k.mid = H.mid
'''
ed("turm/modell.py",
   ('    k.group("turm", mirror=True); X = (1, -1); k.loft(H.R, "black", cap0=False, wh=.05); k.mid = H.mid\n    # the plinth it turns on: dark, a red apron in front, vents\n',
    '    # the plinth it turns on stays with the hull (group sockel): dark, a red apron in front, vents, its top closed for when the helmet stands turned\n    k.group("sockel", mirror=True); X = (1, -1)\n'),
   ('k.loft(p.R, "black", cap0=False, cap1=False, wh=.05)', 'k.mid = p.mid; k.loft(p.R, "black", cap0=False, cap1=True, wh=.05)'),
   ("    # the helmet's great shells", '    k.group("turm", mirror=True); k.loft(H.R, "black", cap0=True, wh=.05); k.mid = H.mid\n    # the helmet\'s great shells'),
   ('u1 + .035, 3.32, 5.58)', 'u1 + .035, 4.52, 5.64)'), ('u0, u1, 3.40, 5.50)', 'u0, u1, 4.60, 5.56)'), ('(.10, .90) for v in (3.18, 4.1, 5.0)', '(.10, .90) for v in (3.18, 4.3, 5.4)'),
   ('    # the collar of the top launcher', new + '    # the collar of the top launcher'))
ed("setzen.py",
   ('''        if q in ("l_gun", "r_gun"): a, sd = .70711, 1 if q[0] == "r" else -1; n["transform"] = [1, 0, 0, 0, a, -sd * a, 0, sd * a, a, 1.35, sd * 6.69, 6.12]      # straight ahead with the Ballista 4's roll (user 2026-12-23), over the shoulders of wanne/modell.py
''', '''        if q in ("l_gun", "r_gun"): sd = 1 if q[0] == "r" else -1; n["transform"] = [1, 0, 0, 0, 0, -sd, 0, sd, 0, round(.45 - PV[0], 4), sd * 4.30, 8.0 - PV[2]]      # straight ahead on the arms of turm/modell.py, foot towards the turret (user 2026-12-23)
        if q == "gun": n["transform"][9] -= PV[0]; n["transform"][11] -= PV[2]
'''),
   ('[part(b("turm/bau/turm"), DOME, glow=1.6)])', '[part(b("turm/bau/sockel"), DOME)])'),
   ('"parts": [part(b("turm/bau/turm"), DOME)], "sprites": [], "spinners": []})\n', '"parts": [part(b("turm/bau/turm"), DOME), part(b("turm/bau/sockel"), DOME)], "sprites": [], "spinners": []})\n    else: turret(m["rig"])\n'),
   ('def machine(ao=False):', '''PV = (.37, 0, 5.62)      # what the turret turns about


def turret(g):
    """the helmet as a node of its own right after the hip, the upper body of the rig, with the three mounts under it: the numbers of all later nodes go up by one"""
    N = g["nodes"]; up = lambda i: i + 1 if i > 1 else i; t = part("hand-colossus/turm/bau/turm", DOME, glow=1.6); P = np.array(t["positions"]).reshape(-1, 3) - PV; t["positions"] = [round(float(v), 5) for v in P.ravel()]
    for n in N: n["parent"] = 2 if n["name"] in ("l_gun", "r_gun", "gun") else up(n["parent"])
    N.insert(2, {**{k: [] for k in ("sprites", "spinners") if k in N[1]}, "name": "turret", "parent": 1, "transform": [1, 0, 0, 0, 1, 0, 0, 0, 1, *PV], "parts": [t]}); assert not g["idle"] and not g.get("animations")
    g["upperBody"] = 2; g["faceplate"] = up(g["faceplate"]); g["tracks"] = {**g["tracks"], "left": up(g["tracks"]["left"]), "right": up(g["tracks"]["right"])}
    for w in g["weapons"]: w["node"] = up(w["node"])


def machine(ao=False):'''))
print("ok")
