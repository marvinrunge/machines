"""lamps into the plans (user 2026-12-24: more light from the real lamps); setz.py learns the lamps' sheet and own light"""
I = "C:/Projekte/machines/renders/hd-parts/innen/"
def tausch(f, *z):
    s = open(I + f, encoding="utf8").read()
    for a, b in z:
        assert s.count(a) == 1, (f, a[:40], s.count(a)); s = s.replace(a, b)
    open(I + f, "w", encoding="utf8", newline="\n").write(s)
def dazu(f, t): s = open(I + f, encoding="utf8").read(); assert "leuchten" not in s; open(I + f, "w", encoding="utf8", newline="\n").write(s.rstrip("\n") + "\n" + t)
tausch("setz.py", ('TEX = {"kit": "interior-kit-hand", ', 'TEX = {"kit": "interior-kit-hand", "leuchten": "interior-lamps-hand", '), ('ORT = {"kit": I + "kit/alles/bau/", ', 'ORT = {"kit": I + "kit/alles/bau/", "leuchten": I + "leuchten/alles/bau/", '),
 ('def teil(z, tex):', '''def leuchte(at, n, laengs, art="k"):
    """a lit panel at a place of the room, shining along n, its long side along laengs"""
    n, l = (np.array(v, float) for v in (n, laengs)); n = n / np.linalg.norm(n); l = l - n * (l @ n); l = l / np.linalg.norm(l); P("leuchten", "leuchte_" + art, at=at, matrix=np.stack([n, l, np.cross(n, l)], 1)); print("RESULT lamp", np.round(at, 2), "shines", np.round(n, 2))


def teil(z, tex):'''), ('neu["parts"] = G + rest;', '[g.update(ownGlow=True) for g in G for t in E.get("eigen", []) if g["maps"]["albedo"].split("/")[2] == TEX[t]]; neu["parts"] = G + rest;'))
dazu("lab-1-civilian/plan.py", 'for s in (1, -1): leuchte((-3.925, s * 6.2, 7.67), (-2.02, 0, -3.03), (0, 1, 0))      # on the back part\'s rising ceiling\n')
dazu("lab-1-military/plan.py", 'for x in (-4.8, 0, 4.8):\n    for s in (1, -1): leuchte((x, s * 2.6, 6.85), (0, 0, -1), (0, 1, 0))      # between the ceiling\'s ridges\n')
dazu("lab-3-military/plan.py", 'for y in (-9.1, -4.9, .6, 6.2, 10.1): leuchte((.27, y, 8.87), (0, 0, -1), (1, 0, 0))      # in the nave\'s ceiling, between the beams\n')
dazu("pod-1-ion/plan.py", '''for i in (0, 2, 4, 6, 8, 10):      # low in the dome, over every second bay
    a, b = EC[i] - O, EC[(i + 1) % 11] - O; m, h = (a + b) / 2 / R0, (b - a) / 2; t = .15; f = R0 * (.995 - .23 * t); l = v([*h, 0]); w = v([*(m * -.23 * R0), 8.7]); n = np.cross(l, w); n = n if n[:2] @ m < 0 else -n; leuchte((*(O + m * f), 10.32 + 8.7 * t), n, l, "w")
''')
dazu("smelter-3/plan.py", '''def feldlampe(a, b, c, w=(1, 1, 1)):      # on a flat piece of the vault, level
    a, b, c = (v(q, float) for q in (a, b, c)); m = (a * w[0] + b * w[1] + c * w[2]) / sum(w); n = np.cross(b - a, c - a); n = n if n[2] < 0 else -n; leuchte(m + v(O), n, np.cross(n, (0, 0, 1)), "w")
for sx in (1, -1):
    for sy in (1, -1): feldlampe(*[(p[0] * sx, p[1] * sy, p[2]) for p in (PN, AN, BB)])
feldlampe(S(PE), PE, AE)
''')
import json
f = I + "garrison-1/bau.json"; d = json.load(open(f, encoding="utf8")); d["eigen"] = ["raum"]; json.dump(d, open(f, "w", encoding="utf8"), indent=1)
