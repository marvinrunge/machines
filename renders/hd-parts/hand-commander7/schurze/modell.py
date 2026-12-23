"""Commander 7: the ring, the skirt of eight plates and the rocket bell (node hip); the right arm (left = flip). -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-commander7")
from c7 import *


def rings(L, n=14): return [[V((r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z)) for i in range(n)] for r, z in L]


def hip(k):
    k.group("hip", mirror=True); k.mid = V((0, 0, -.2))
    torus(k, rings([(.90, .06), (1.46, .06), (1.58, -.04), (1.58, -.22), (1.46, -.32), (.80, -.32)]), "gun", hide=(4, 5), wh=.03)
    # the bell: a dark throat, a burning gap, the lip; inside the fire
    torus(k, rings([(.86, -.30), (.98, -1.30), (1.30, -2.35), (1.42, -2.50), (1.34, -2.52), (1.20, -2.40), (.76, -.30)]), "black", hide=(4, 5, 6), wh=.022); [torus(k, rings([(r + .035, z), (r + .035 + .22 * .10, z - .10), (r - .03, z - .10), (r - .03, z)], 42), "lamp", low=False, wh=.004) for r, z in ((.95, -1.05), (1.02, -1.42), (1.13, -1.79), (1.24, -2.16))]; torus(k, rings([(1.36, -2.48), (1.40, -2.80), (1.28, -2.80), (1.28, -2.48)]), "lamp", hide=(1, 2, 3), wh=.004); torus(k, rings([(1.34, -2.76), (1.56, -2.78), (1.64, -3.26), (1.60, -3.34), (1.50, -3.34), (1.44, -3.18), (1.32, -2.90)]), "gun", hide=(5, 6), wh=.022)
    torus(k, rings([(1.45, -3.20), (1.10, -2.62), (.50, -2.34), (.50, -2.26), (1.16, -2.56), (1.50, -3.17)]), "lamp", hide=(2, 3, 4, 5), wh=.01); k.loft(rings([(.52, -2.26), (.52, -2.34)]), "lamp", cap0=False, hide=range(14), wh=.004)
    for i in range(4):
        for s in (1, -1):
            t = math.radians(22.5 + 45 * i); o = V((math.cos(t), s * math.sin(t), 0)); a = V((-math.sin(t), s * math.cos(t), 0)); P = lambda r, z, w, d: [o * r + a * w + V((0, 0, z)), o * r - a * w + V((0, 0, z)), o * (r - d) - a * w + V((0, 0, z)), o * (r - d) + a * w + V((0, 0, z))]
            k.mid = o * 1.5 + V((0, 0, -1.3)); k.loft([P(1.44, -.16, .50, .13), P(2.24, -2.02, .78, .13), P(2.30, -2.30, .78, .13), P(2.28, -2.62, .56, .11)], "black", cap0=False, wh=.022)
            F = B.Frame(o * 1.84 + V((0, 0, -1.09)), a, V((o.x * .80, o.y * .80, -1.86)).normalized(), o)      # b runs down the plate
            k.plate(F, [(-.47, -.74), (.47, -.74), (.63, .70), (-.63, .70)], .055, "red", wh=.026); k.bolts(F, [(e * w, b) for e in (1, -1) for w, b in ((.38, -.65), (.53, .61))], r=.026, h=.080)
            if i == 0:
                g = M.curve([((y - 2.32) * .92, .67 - (h + 1.62) * 1.45) for y, h in ((1.96, -1.62), (1.76, -1.42), (1.98, -1.10), (1.98, -1.36), (2.16, -1.38), (2.02, -1.16), (2.30, -.86), (2.22, -1.16), (2.36, -1.36), (2.40, -1.28), (2.62, -1.06), (2.54, -1.24), (2.74, -1.40), (2.88, -1.50), (2.86, -1.62), (2.40, -1.60))]); k.plate(F, g, .064, "black", h0=.03, wh=.005, low=False)
            k.rect(F, -.70, .70, .75, .98, .085, "yellow", wh=.020); T_ = B.Frame(o * 2.29 + V((0, 0, -2.46)), a, V((-o.x * .02, -o.y * .02, -.32)).normalized(), o); k.plate(T_, [(-.72, -.10), (.72, -.10), (.72, .02), (.55, .16), (-.55, .16), (-.72, .02)], .050, "stripe", wh=.014, low=False)
            for w in (-.24, .24): k.rect(F, w - .10, w + .10, -.92, -.80, .06, "steel", wh=.012, low=False)


def arm(k):
    k.group("arm"); x, y, z = ARM; k.mid = V((x, y, z)); n = 8; ro = lambda r, X: [V((X, y + r * math.cos((i + .5) * math.pi / 4) / math.cos(math.pi / 8), z + r * math.sin((i + .5) * math.pi / 4) / math.cos(math.pi / 8))) for i in range(n)]
    L = [ro(.74, -1.16), ro(.94, -.92), ro(.94, .42), ro(.84, .60)]; k.loft(L, "black", wh=.03); lo, hi = at(L[1], L[2], .02), at(L[1], L[2], .98)
    for g in ((6, 7), (0,), (2, 3), (4,), (5,)): wrap(k, lo, hi, g, .055, "red", inset=.018, wh=.022)
    wrap(k, lo, hi, (1,), .040, "gun", inset=.02, wh=.018); wrap(k, at(L[0], L[1], .08), at(L[0], L[1], .92), range(8), .030, "gun", inset=0, wh=.014, low=False)
    F = B.Frame((.60, y, z), (0, 1, 0), (0, 0, 1), (1, 0, 0)); k.plate(F, okt(.86), .035, "yellow", h0=-.01, wh=.014, low=False); A = B.Frame((VORN, y, z), (0, 1, 0), (0, 0, 1), (1, 0, 0)); col(k, A, .74, -.22, 0, r2=.70, wh=.026); lid(k, A, .70)
    Bk = B.Frame((-1.16, y, z), (0, 1, 0), (0, 0, 1), (-1, 0, 0)); k.plate(Bk, okt(.62), .045, "red", wh=.018); T.slats(k, up(Bk, .04), -.32, .32, -.32, .32, 5, h=.06, mat="steel", low=False)
    # outside: a hatch on the calm plate; inside a vent
    O = B.Frame((-.25, y + .995, z), (1, 0, 0), (0, 0, 1), (0, 1, 0)); k.rect(O, -.30, .30, -.24, .24, .055, "gun", h0=-.03, wh=.016, low=False); k.rect(O, .06, .22, -.10, .10, .085, "yellow", h0=-.03, wh=.010, low=False); I = B.Frame((-.25, y - .995, z), (1, 0, 0), (0, 0, 1), (0, -1, 0)); T.slats(k, I, -.40, .40, -.24, .24, 5, h=.05, mat="steel", low=False)
    # the elbow: a block from the shoulder's rings, yellow caps on its bolt
    X, Y = -.05, 3.30; k.hull([(X + a, Y + b, h) for h, a0, b0 in ((-.28, .34, .34), (-.62, .42, .42), (-.86, .34, .38)) for a in (-a0, a0) for b in (-b0, b0)], "gun", wh=.03); k.mid = V((X, Y, -.6))
    for s in (1, -1): k.tube((X, Y + s * .38, -.58), (X, Y + s * .50, -.58), .25, "yellow", n=10, cap0=False, wh=.02); D = B.Frame((X, Y + s * .50, -.58), (1, 0, 0), (0, 0, 1), (0, s, 0)); k.tube(D(0, 0, -.01), D(0, 0, .02), .13, "steel", n=14, low=False, wh=.012)
    k.tube((X, Y, -.10), (X, Y, -.34), .34, "black", n=10, cap0=False, cap1=False, wh=.02)


def build(k): k.stripe = ((1, 1, 1), .24); hip(k); arm(k)


main("administrator-7-commander-skirt-hand", FAMILY + "schurze", build, edge=.046, ao=.42, ext=.10, dist=.22)
