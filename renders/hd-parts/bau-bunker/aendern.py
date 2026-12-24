"""second round: real rivets on rim, shoes and frame, real slats, the rim in four beams (packs better), the flat list kept for flat_parts.py"""
D = "C:/Projekte/machines/renders/hd-parts/bau-bunker/"


def tausch(f, *paare):
    s = open(D + f, encoding="utf8", newline="").read()
    for a, b, n in paare: assert s.count(a) == n, (f, a, s.count(a)); s = s.replace(a, b)
    open(D + f, "w", encoding="utf8", newline="").write(s)


tausch("setz.py", ('g["rig"]["nodes"] = N; g["parts"] = []', 'g["rig"]["nodes"] = N', 1))
s = open(D + "masse.py", encoding="utf8", newline="").read()
if "def niet" not in s:
    s += '''

def niet(k, F, a, b, r=.12, h=.0, mat="steel"):
    """a round-headed rivet that stands in the game's mesh too: 6 sides, open below"""
    k.tube(F(a, b, h - .02), F(a, b, h + .07), r, mat, n=6, r2=r * .62, cap0=False, wh=.02, turn=.5)
'''; open(D + "masse.py", "w", encoding="utf8", newline="").write(s)
tausch("wand/modell.py", ("bolt(k, F, s * (e(z * S) - d), z * S, .10, .30)", "niet(k, F, s * (e(z * S) - d), z * S, .12, .30)", 1), ("bolt(k, Q, e(z * S) - d, z * S, .10, .30)", "niet(k, Q, e(z * S) - d, z * S, .12, .30)", 1),
       ("vents(k, Frame(F(0, 0, .14), F.u, F.v, F.n), -1.55, 1.55, 5.35, 7.3, n=7, h=.11, frame=\"extra\", low=False)", "vents(k, Frame(F(0, 0, .14), F.u, F.v, F.n), -1.55, 1.55, 5.35, 7.3, n=7, h=.20, frame=\"extra\")", 1))
tausch("vorn/modell.py", ("bolt(k, Q, s * (4.92 - .098 * b), b, .09, 0)", "niet(k, Q, s * (4.92 - .098 * b), b, .12)", 1), ("bolt(k, Q, y, 6.95, .09, 0)", "niet(k, Q, y, 6.95, .12)", 1))
tausch("dach/modell.py", ("bolt(k, T, xa + i * (xb - xa) / 8, s * y, .11, 0)", "niet(k, T, xa + i * (xb - xa) / 8, s * y, .14)", 1), ("bolt(k, T, x, -y + i * y / 4, .11, 0)", "niet(k, T, x, -y + i * y / 4, .14)", 1),
       ("n=6, h=.11, frame=\"gun\", low=False)", "n=6, h=.18, frame=\"gun\")", 1), ("n=6, h=.09, frame=\"extra\", low=False)", "n=6, h=.18, frame=\"extra\")", 1),
       ("    k.loft([Q(8.02, .05), Q(8.02, .30), Q(Z1 - .06, .30), Q(Z1, .24), Q(Z1, w + .08), Q(Z1, w, Z1 - .06), Q(Z1, w, ZB - .1)], \"extra\", cap0=False, cap1=False, wh=.05)",
        "    P = [Q(8.02, .05), Q(8.02, .30), Q(Z1 - .06, .30), Q(Z1, .24), Q(Z1, w + .08), Q(Z1, w, Z1 - .06), Q(Z1, w, ZB - .1)]\n    for i in range(4): k.loft([[p[i] for p in P], [p[(i + 1) % 4] for p in P]], \"extra\", cap0=False, cap1=False, hide=(6,), wh=.05)", 1))
tausch("alles.py", ('.free < 7.0e9: sys.exit("disk below 7.0 GB")', '.free < 5.5e9: sys.exit("disk below 5.5 GB")', 1))
