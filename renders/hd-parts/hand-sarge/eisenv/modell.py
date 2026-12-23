"""Old Iron's earlier stage after oldiron-b: a knight's helmet of overlapping plates with a ridge in front and a slit, banded hoses behind, a small plough. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-sarge")
from skit import *


def K7(z, xk, xs, ws, xt, wt, xr, wr):
    """sides: 0 front right (from the ridge back), 1 flank, 2 rear corner, 3 back, 4 5 the left ones, 6 front left"""
    return [V(p) for p in ((xk, 0, z), (xs, ws, z), (xt, wt, z), (xr, wr, z), (xr, -wr, z), (xt, -wt, z), (xs, -ws, z))]


J = [K7(-.78, 1.0, .5, 1.1, -.65, 1.1, -1.1, .6), K7(-.52, 2.72, 1.25, 1.52, -1.12, 1.50, -1.55, .95), K7(.0, 2.98, 1.35, 1.66, -1.18, 1.60, -1.70, 1.02), K7(.06, 2.85, 1.30, 1.58, -1.12, 1.54, -1.62, .98)]
N = [K7(.0, 2.36, 1.20, 1.42, -1.0, 1.40, -1.50, .90), K7(.66, 2.30, 1.15, 1.40, -1.0, 1.38, -1.48, .90)]
C = [K7(.60, 2.62, 1.28, 1.60, -1.16, 1.55, -1.66, 1.0), K7(1.06, 2.42, 1.20, 1.52, -1.14, 1.48, -1.62, .98), K7(1.52, 2.12, 1.06, 1.36, -1.08, 1.34, -1.54, .92), K7(1.98, 1.74, .88, 1.10, -.96, 1.10, -1.40, .82), K7(2.40, 1.34, .66, .80, -.78, .82, -1.16, .64), K7(2.45, 1.26, .60, .74, -.72, .76, -1.10, .58)]
FRONT = (6, 0)


def lame(k, r0, r1, h=.060, out=.085, up=-.09, mat="red"):
    """a plate folded over the ridge whose lower edge stands off and laps over the next one down"""
    b = [p + V((out if p.x > 0 else 0, out * .6 * (1 if p.y > .01 else -1 if p.y < -.01 else 0), up)) for p in r0]; wrap(k, b, r1, FRONT, h, mat, inset=.008, h0=-.06, wh=.016)
    f = face(b, r1, 0)[0]; L = (r0[1] - r0[0]).length / 2; hb = (r1[0].z - r0[0].z) / 2; k.bolts(f, [(a * (L - .14), -hb * .35) for a in (-.80, .92)], r=.032, h=h + .018)


def body(k):
    k.group("body", mirror=True); k.loft(J, "black", wh=.030); k.loft(N, "hole", cap0=False, cap1=False, wh=.010); k.loft(C, "black", wh=.030); mid = V((0, 0, .8))
    # jaw and visor in overlapping plates, the slit between them
    lame(k, J[1], at(J[1], J[2], .55), out=.05, up=-.03); wrap(k, at(J[1], J[2], .50), at(J[1], J[2], 1.0), FRONT, .075, "red", inset=.008, h0=-.05, wh=.016)
    for i in range(4): lame(k, C[i], at(C[i], C[i + 1], .99), out=.03 if i == 0 else .10, up=-.02 if i == 0 else -.10)
    part(k, J[2], C[0], 0, .52, .99, -.04, 1.04, .080, "red", inset=.010, cut=(3,), bolts=.030, wh=.016)      # the slit ends in a cheek plate on either side
    embrasure(k, .16)
    # the flanks: dark ribs round the gun's seat, red over it, a yellow and a striped band below
    S, w0, w1, hh = face(C[0], C[1], 1); T.slats(k, S, -1.12, -.84, -.16, .16, 3, h=.05, mat="gun"); S, w0, w1, hh = face(C[1], C[2], 1); T.slats(k, S, -1.05, -.84, -.16, .16, 3, h=.05, mat="gun")
    wrap(k, at(C[2], C[3], .30), at(C[2], C[3], .97), (1,), .055, "red", inset=.014, wh=.016); wrap(k, at(C[3], C[4], .03), at(C[3], C[4], .97), (1,), .055, "gun", inset=.014, wh=.016)
    part(k, J[2], C[0], 1, .01, .52, .0, 1., .060, "yellow", cut=(2,), bolts=.028, wh=.014); field(k, face(J[2], C[0], 1)[0], -.60, .0, .34, .15, 4, .060); part(k, J[2], C[0], 1, .54, .99, .0, 1., .060, "red", cut=(3,), bolts=.028, wh=.014); part(k, J[1], J[2], 1, .02, .98, .10, .96, .050, "stripe", inset=.012, wh=.014)
    # behind: two large red plates round the back, a hatch, slats and lamps
    wrap(k, at(C[0], C[1], .03), at(C[1], C[2], .97), (2, 3, 4), .055, "red", inset=.020, wh=.016); wrap(k, at(C[2], C[3], .03), at(C[3], C[4], .95), (2, 3, 4), .055, "red", inset=.020, wh=.016)
    E, w0, w1, hh = face(C[0], C[2], 3); disc(k, E, 0, 0, .36, .095, "steel", n=12, high=False); hoop(k, E, 0, 0, .28, .36, .10, "steel", h0=.03, n=32, wh=.012, low=False); disc(k, E, 0, 0, .27, .080, "black", h0=.03, n=32, wh=.008, low=False); T.slats(k, E, -.15, .15, -.15, .15, 4, h=.10, mat="steel")
    wrap(k, J[2], C[0], (2,), .050, "yellow", inset=.022, wh=.014); E, w0, w1, hh = face(J[2], C[0], 3); T.slats(k, E, -.44, .44, -.18, .18, 4, h=.06, mat="steel", frame="gun", w=.05); wrap(k, at(J[1], J[2], .03), at(J[1], J[2], .97), (2, 3, 4), .050, "gun", inset=.022, wh=.014)
    for s in (1, -1): T.lamp(k, E, *sorted((s * .66, s * .84)), -.08, .08, h=.08, w=.04)
    k.mid = mid; k.panel([V((p.x, p.y, 2.45)) for p in C[5]], "red", inset=.025, h=.030, wh=.012, out=(0, 0, 1)); roofseat(k, .60, 2.45, .36); T.slats(k, B.Frame((-.40, 0, 2.45), (0, 1, 0), (1, 0, 0), (0, 0, 1)), -.30, .30, -.26, .26, 4, h=.060, mat="gun", frame="gun", w=.04)
    seat(k, -.12, 1.32, ((1.20, .66, .56), (1.85, .52, .48), (2.35, .44, .42)), ("red", "gun"), 2.95)
    hose(k, [(-1.10, .40, 2.12), (-1.75, .45, 3.45), (-3.10, .72, 2.20), (-1.62, .72, .30)], .165, .205, 36, cuff="yellow", steps=13, bands=(.24, .50, .76))
    hose(k, [(-1.38, .98, 1.62), (-2.10, 1.25, 2.30), (-2.60, 1.35, .70), (-1.36, 1.24, .10)], .115, .145, 24, cuff="yellow", steps=10, n=7, bands=(.35, .68))


def plough(k):
    k.group("schild", mirror=True); p = wedge(k, [(3.22, .86), (3.02, .36), (3.00, -.10), (3.20, -.66)], 1.18, .46, .12); wskin(k, p, 0, 2, 0, 1.18, .045, "gun", wh=.018); wskin(k, p, 2, 3, 0, 1.18, .060, "steel", wh=.018)
    wbolts(k, p, [(i, t, y) for i, t in ((0, .25), (1, .55), (2, .5)) for y in (.22, .95)], .46, .042, .074)
    for a, b in (((1.45, .62, .52), (2.66, .62, .42)), ((1.20, .62, .05), (2.62, .62, -.08))): S, U, L = beam(k, a, b, .24, .20, "gun"); k.rect(U, -L * .10, L * .55, -.07, .07, .020, "yellow", low=False, wh=.006)
    k.box((2.50, .42, -.22), (2.68, .82, .56), "black", wh=.016)


def build(k): k.stripe = ((1, 0, 1), .28); body(k); plough(k)


main("aggressor-5-grunt-early-hand", "hand-sarge/eisenv", build, edge=.034, ao=.36)
