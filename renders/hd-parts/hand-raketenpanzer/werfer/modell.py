"""One box of nine rockets, kept for a weapon of its own (user 2026-12-30: the guns are to be exchangeable). -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-raketenpanzer")
from rkit import *
X = (1, -1); O = V((-.15, 0, 0)); AX = 3.42


def pod(k):
    k.group("werfer"); S, H, f, b, t, p, r = .83, .83, .92, -.84, .075, .52, .208; face = f - .30
    # the side walls reach past the tubes, flare out and carry a tab above
    for s in X:
        P = [(f + .28, -H - .05, .115), (f + .28, H + .03, .115), (f + .15, H + .20, .06), (f - .20, H + .20, 0), (f - .28, H + .075, 0), (b, H + .075, 0), (b, -H - .075, 0), (f - .02, -H - .075, 0)]
        Q = lambda e: [V((x, s * (S + o + e), z)) for x, z, o in P]; m = [(f - .02, -H - .075), (f - .02, H + .075)]
        # two pieces, bent where the flare starts: each stays flat
        back = [(f - .02, -H - .075), (f - .02, H + .20), (f - .20, H + .20), (f - .28, H + .075), (b, H + .075), (b, -H - .075)]; front = [(f - .02, -H - .075), (f + .28, -H - .03), (f + .28, H + .04), (f + .14, H + .20), (f - .02, H + .20)]; bend = lambda x: max(0, x - (f - .02)) * .40
        for L in (back, front): k.loft([[V((x, s * (S + e + bend(x)), z)) for x, z in L] for e in (0, t)], "red", wh=.012)
        F = B.Frame((0, s * (S + t), 0), (1, 0, 0), (0, 0, 1), (0, s, 0)); k.bolts(F, [(x, z) for x in (f - .16, .06, b + .12) for z in (-H + .07, H - .07)], r=.034, h=.024)
        for z in (-.44, .44): k.rect(F, b + .22, f - .34, z - .10, z + .10, .034, "gun", h0=0, cut=.03, wh=.010, low=False)
        k.rect(F, b + .30, f - .44, -.17, .17, .012, "red", h0=0, cut=.04, wh=.008, low=False)
    y = S + t + .055; handle(k, (f + .12, y, -.22), (f + .12, y, .24), (0, .125, 0), .034, "red")
    for s in X:
        z = s * H; k.box((b, -S, min(z, z + s * t)), (f + (.04 if s < 0 else .10), S, max(z, z + s * t)), "red" if s > 0 else "gun", wh=.012)
    F = B.Frame((0, 0, H + t), (1, 0, 0), (0, 1, 0), (0, 0, 1)); [k.rect(F, a, a + .40, -S + .10, S - .10, .036, "gun", h0=0, cut=.03, wh=.010, low=False) for a in (-.74, -.28, .18)]; [handle(k, F(b + .07, s * .46 - .13, 0), F(b + .07, s * .46 + .13, 0), (0, 0, .10), .024, "red") for s in X]
    F = B.Frame((0, 0, -H - t), (1, 0, 0), (0, 1, 0), (0, 0, -1)); k.rect(F, -.60, .60, -.55, .55, .030, "gun", h0=0, cut=.06, wh=.012, low=False)
    # nine tubes: steel lips, dark bores with their real depth; the plate between them stands back
    k.loft([[V((x, y_, z_)) for y_, z_ in ((-S, -H), (S, -H), (S, H), (-S, H))] for x in (face - .03, face)], "gun", cap0=False, wh=.006)
    for i in X + (0,):
        for j in X + (0,):
            c = V((face, i * p, j * p)); d = (1, 0, 0); drum(k, c, d, [(-.01, r + .030), (.235, r + .030), (.250, r + .018), (.250, r + .004), (.235, r - .004), (.03, r - .004)], "steel", n=16, nh=48, coarse=[(-.01, r + .030), (.250, r + .026), (.250, r), (.03, r - .004)], wh=.004); drum(k, c, d, [(.012, r), (.030, r)], "hole", n=16, nh=40, cap1=True, wh=.003)
    F = B.Frame((face, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0)); k.bolts(F, [(a * .26, c * .26) for a in X for c in X] + [(a * .77, c * .26) for a in X for c in X], r=.024, h=.020)
    # behind: a dark plate with nine caps; inside the round plate the axle meets
    k.loft([[V((x, y_, z_)) for y_, z_ in ((-S + q, -H + q), (S - q, -H + q), (S - q, H - q), (-S + q, H - q))] for x, q in ((b + .06, 0), (b - .03, 0), (b - .05, .03))], "gun", cap0=False, wh=.010); F = B.Frame((b - .05, 0, 0), (0, 1, 0), (0, 0, 1), (-1, 0, 0))
    for i in X + (0,):
        for j in X + (0,): disc(k, F, i * p, j * p, .172, .026, "black", n=48, low=False, wh=.008); hoop(k, F, i * p, j * p, .120, .150, .036, "steel", n=48, low=False, wh=.005); disc(k, F, i * p, j * p, .055, .042, "steel", n=24, low=False, wh=.008)
    drum(k, (-.08, -S - t, 0), (0, -1, 0), [(-.02, .29), (.055, .29), (.065, .27)], "gun", n=8, nh=8, cap1=True, wh=.010)


def build(k): pod(k)


run("rocket-tank-pod-hand", "werfer", build)
