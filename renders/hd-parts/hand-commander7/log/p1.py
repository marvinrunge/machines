import math, re
D = "C:/Projekte/machines/renders/hd-parts/hand-commander7/"


def go(f, L):
    s = open(D + f, encoding="utf8").read()
    for a, b in L: assert s.count(a) == 1, (f, s.count(a), a[:80]); s = s.replace(a, b)
    open(D + f, "w", encoding="utf8").write(s)


s = open(D + "c7.py", encoding="utf8").read(); s += '''

def torus(k, R, mat, hide=(), **kw):
    """a closed wall: rings along its outline, the last joined to the first, so that nothing shuts its hole; hide: stretches (ring i to i + 1) the game's mesh leaves out"""
    n, N = len(R[0]), len(R); F = [(i * n + j, i * n + (j + 1) % n, (i + 1) % N * n + (j + 1) % n, (i + 1) % N * n + j) for i in range(N) for j in range(n)]
    if n >= 10: kw.setdefault("soft", lambda a, b: a % n == b % n or a // n == b // n)
    k.solid([p for r in R for p in r], F, mat, hide=[i * n + j for i in hide for j in range(n)], **kw)


def col(k, F, r, h0, h1, mat="gun", r2=None, cap=True, **kw):
    """an octagon standing on the frame, its flats square to it"""
    k.loft([[F(a, b, h) for a, b in okt(q)] for q, h in ((r, h0), (r2 or r, h1))], mat, cap0=False, cap1=cap, **kw)
'''
open(D + "c7.py", "w", encoding="utf8").write(s)
T8 = ", turn=math.pi / 8"
go("rumpf/modell.py", [
    ('k.tube((.92, 0, z), (x, 0, z), .335, "gun", n=8' + T8 + ', cap0=False, wh=.018); lid(k, B.Frame(BRUST, (0, 1, 0), (0, 0, 1), (1, 0, 0)), .335)', 'A = B.Frame(BRUST, (0, 1, 0), (0, 0, 1), (1, 0, 0)); col(k, A, .335, -.28, 0, wh=.018); lid(k, A, .335)'),
    ('k.tube((x, s * y, 1.92), (x, s * y, z), .50, "gun", n=8' + T8 + ', cap0=False, wh=.022); lid(k, B.Frame((x, s * y, z), (1, 0, 0), (0, 1, 0), (0, 0, 1)), .50)', 'A = B.Frame((x, s * y, z), (1, 0, 0), (0, 1, 0), (0, 0, 1)); col(k, A, .50, -.14, 0, wh=.022); lid(k, A, .50)'),
    ('k.loft([C(.0, .60), C(.42, .66), C(.46, .58), C(1.55, .56), C(1.62, .50), C(2.25, .40)], "gun", cap0=False, cap1=False, wh=.020)', 'torus(k, [C(.0, .60), C(.42, .66), C(.46, .58), C(1.55, .56), C(1.62, .50), C(2.25, .40), C(2.25, .32), C(2.10, .30), C(.30, .44), C(.0, .49)], "gun", hide=(7,), wh=.014)'),
    ('k.mid = A + d * -9; k.loft([C(.0, .60), C(.0, .49), C(.30, .44)], "gun", cap0=False, cap1=False, wh=.014); k.loft([C(.29, .46), C(.27, .44)]', 'k.loft([C(.34, .46), C(.28, .46)]'),
    ('k.mid = A + d * 9; k.loft([C(2.25, .40), C(2.25, .32), C(2.10, .30)], "gun", cap0=False, cap1=False, wh=.012); k.loft([C(2.11, .33), C(2.13, .31)]', 'k.loft([C(2.08, .32), C(2.13, .32)]'),
    ('        # mouth and tail: a rim, a wall inwards, fire on the ground, a cone in the mouth', '        # fire on the ground of mouth and tail, a cone in the mouth'),
])
go("schurze/modell.py", [
    ('k.loft(rings([(.90, .06), (1.46, .06), (1.58, -.04), (1.58, -.22), (1.46, -.32), (.80, -.32)]), "gun", wh=.03, **kw)', 'torus(k, rings([(.90, .06), (1.46, .06), (1.58, -.04), (1.58, -.22), (1.46, -.32), (.80, -.32)]), "gun", hide=(4, 5), wh=.03)'),
    ('k.mid = V((0, 0, -1.8)); k.loft(rings([(.86, -.30), (.98, -1.30), (1.30, -2.35), (1.42, -2.56), (1.36, -2.58)]), "black", wh=.03, **kw); k.loft(rings([(1.36, -2.54), (1.36, -2.74)]), "lamp", wh=.004, **kw); k.loft(rings([(1.36, -2.70), (1.56, -2.72), (1.64, -3.24), (1.60, -3.32), (1.46, -3.32)]), "gun", wh=.03, **kw)',
     'torus(k, rings([(.86, -.30), (.98, -1.30), (1.30, -2.35), (1.42, -2.56), (1.34, -2.58), (1.20, -2.40), (.76, -.30)]), "black", hide=(4, 5, 6), wh=.022); torus(k, rings([(1.36, -2.54), (1.36, -2.74), (1.28, -2.74), (1.28, -2.54)]), "lamp", hide=(1, 2, 3), wh=.004); torus(k, rings([(1.34, -2.70), (1.56, -2.72), (1.64, -3.24), (1.60, -3.32), (1.48, -3.32), (1.38, -2.94), (1.32, -2.80)]), "gun", hide=(5, 6), wh=.022)'),
    ('k.mid = V((0, 0, -30)); k.loft(rings([(1.46, -3.32), (1.38, -2.98)]), "gun", wh=.01, **kw); k.loft(rings([(1.39, -3.02), (1.02, -2.52), (.55, -2.30)]), "lamp", cap0=False, wh=.02)',
     'torus(k, rings([(1.42, -2.96), (1.02, -2.50), (.50, -2.28), (.50, -2.20), (1.08, -2.44), (1.47, -2.92)]), "lamp", hide=(2, 3, 4, 5), wh=.01); k.loft(rings([(.52, -2.20), (.52, -2.28)]), "lamp", cap0=False, hide=range(16), wh=.004)'),
    ('; kw = dict(cap0=False, cap1=False)', ''),
    ('k.tube((.58, y, z), (VORN, y, z), .74, "gun", n=8, r2=.70' + T8 + ', cap0=False, wh=.026); lid(k, B.Frame((VORN, y, z), (0, 1, 0), (0, 0, 1), (1, 0, 0)), .70)', 'A = B.Frame((VORN, y, z), (0, 1, 0), (0, 0, 1), (1, 0, 0)); col(k, A, .74, -.22, 0, r2=.70, wh=.026); lid(k, A, .70)'),
])
go("autos/modell.py", [
    ('k.tube((0, 0, -.02), (0, 0, .16), .40, "gun", n=8' + T8 + ', cap0=False, cap1=False, wh=.016)', 'col(k, B.Frame((0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)), .40, -.02, .16, cap=False, wh=.016)'),
    ('k.mid = V((.8, 0, 3)); O = R', 'O = R'), ('k.loft([O, [p + d for p in O], [p + d for p in I]], "red", cap0=False, cap1=False, wh=.016)', 'torus(k, [O, [p + d for p in O], [p + d for p in I], I], "red", hide=(3,), wh=.016)'),
])
