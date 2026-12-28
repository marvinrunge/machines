"""Old Iron (Grunt 5) after oldiron-d: a patched fortress, its upper hull a helmet over a dark visor slot, six ribbed hoses, a big wedge blade on rigid arms. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-sarge")
from skit import *
J = [P8(-.78, .95, .6, .5, 1.20, -.7, -1.15, .65), P8(-.52, 2.35, .82, 1.45, 1.85, -1.2, -1.70, 1.05), P8(.0, 2.72, .88, 1.62, 2.02, -1.28, -1.88, 1.18), P8(.06, 2.62, .84, 1.55, 1.94, -1.22, -1.80, 1.12)]
N = [P8(.0, 2.28, .84, 1.42, 1.80, -1.1, -1.62, 1.0), P8(.66, 2.20, .84, 1.40, 1.78, -1.1, -1.60, 1.0)]
C = [P8(.60, 2.42, .86, 1.56, 1.98, -1.26, -1.82, 1.15), P8(1.05, 2.28, .84, 1.50, 1.92, -1.25, -1.78, 1.12), P8(1.78, 1.80, .72, 1.20, 1.55, -1.10, -1.58, .95), P8(2.36, 1.22, .50, .80, .98, -.72, -1.10, .60), P8(2.44, 1.12, .42, .72, .88, -.64, -1.00, .52)]


def patch(k, F, a, b, w, h, turn, mat, h0=.03, h1=.105, notch=False, bolts=True):
    """a plate bolted on a little askew"""
    c, s = math.cos(turn), math.sin(turn); g = lambda x, y: (a + x * c - y * s, b + x * s + y * c); P = [(-w, -h), (w, -h), (w, h), (-w, h)] if not notch else [(-w, -h), (w * .55, -h), (w, -h * .45), (w, h), (-w * .7, h), (-w, h * .6)]
    k.plate(F, [g(*p) for p in P], h1, mat, h0=h0, wh=.012)
    if bolts: k.bolts(F, [g(x * (w - .07), y * (h - .07)) for x, y in ((-1, -1), (.45 if notch else 1, -1), (1, 1), (-.62 if notch else -1, 1))], r=.030, h=h1 + .018)


def body(k):
    k.group("body", mirror=True); k.loft(J, "black", wh=.030); k.loft(N, "hole", cap0=False, cap1=False, wh=.010); k.loft(C, "black", wh=.030); mid = V((0, 0, .8))
    # the jaw: a red chin plate with a warning band below, thick cheeks round the corners, welded together
    wrap(k, at(J[1], J[2], .42), at(J[1], J[2], .99), (0,), .070, "red", inset=.016, wh=.018); wrap(k, at(J[1], J[2], .02), at(J[1], J[2], .38), (0,), .055, "stripe", inset=.016, wh=.014); wrap(k, at(J[1], J[2], .02), at(J[1], J[2], .99), (1,), .080, "red", inset=.016, wh=.018)
    F0, w0, w1, hh = face(J[1], J[2], 0)
    part(k, J[1], J[2], 2, .02, .46, .04, .97, .055, "red", bolts=.026, wh=.016); part(k, J[1], J[2], 2, .48, .98, .04, .97, .055, "yellow", cut=(1,), bolts=.026, wh=.016); wrap(k, at(J[1], J[2], .02), at(J[1], J[2], .99), (3,), .055, "red", inset=.020, wh=.016); wrap(k, at(J[1], J[2], .02), at(J[1], J[2], .99), (4,), .050, "gun", inset=.020, wh=.016)
    # cheek guards over the ends of the slot, dark ribs and red plates round the rest of the neck
    part(k, J[2], C[0], 1, .10, .99, -.10, 1.12, .090, "red", inset=.010, cut=(3,), bolts=.030, wh=.018); part(k, J[2], C[0], 2, .01, .36, -.06, 1.06, .075, "red", inset=.010, bolts=.028, wh=.016); part(k, J[2], C[0], 2, .74, .99, -.06, 1.06, .075, "red", inset=.010, bolts=.028, wh=.016)
    S, w0, w1, hh = face(N[0], N[1], 2); T.slats(k, S, -.45, .72, -.24, .24, 5, h=.10, mat="steel"); wrap(k, at(J[2], C[0], .0), at(J[2], C[0], 1.), (3, 4, 5), .060, "red", inset=.024, wh=.016)
    E, w0, w1, hh = face(J[2], C[0], 4); T.slats(k, E, -.50, .50, -.18, .18, 4, h=.095, mat="steel", frame="gun", w=.05)
    for s in (1, -1): T.lamp(k, E, *sorted((s * .72, s * .92)), -.08, .08, h=.095, w=.04)
    embrasure(k)
    # the helmet: a thick brow folded round the front, above it the crown in large plates
    wrap(k, at(C[0], C[1], .02), at(C[0], C[1], .98), (0,), .080, "red", inset=.010, wh=.018); wrap(k, at(C[0], C[1], .02), at(C[0], C[1], .98), (1,), .070, "red", inset=.012, wh=.018); wrap(k, at(C[0], C[1], .02), at(C[0], C[1], .98), (2,), .055, "gun", inset=.012, wh=.018)
    wrap(k, at(C[1], C[2], .03), at(C[1], C[2], .98), (0,), .055, "red", inset=.016, wh=.018); wrap(k, at(C[1], C[2], .03), at(C[1], C[2], .98), (1,), .065, "red", inset=.016, wh=.018)
    S, w0, w1, hh = face(C[1], C[2], 2); T.slats(k, S, -1.18, -.94, -.30, .26, 5, h=.05, mat="gun"); part(k, C[1], C[2], 2, .80, .99, .04, .96, .055, "yellow", wh=.014)
    wrap(k, at(C[1], C[2], .03), at(C[1], C[2], .98), (3,), .055, "red", inset=.020, wh=.016); wrap(k, at(C[1], C[2], .03), at(C[1], C[2], .98), (4,), .055, "gun", inset=.020, wh=.016); wrap(k, at(C[0], C[1], .02), at(C[0], C[1], .98), (3, 4, 5), .055, "yellow", inset=.020, wh=.016)
    E, w0, w1, hh = face(C[1], C[2], 4); disc(k, E, 0, 0, .34, .095, "steel", n=12, high=False); hoop(k, E, 0, 0, .26, .34, .10, "steel", h0=.03, n=32, wh=.012, low=False); disc(k, E, 0, 0, .25, .080, "black", h0=.03, n=32, wh=.008, low=False); T.slats(k, E, -.14, .14, -.14, .14, 4, h=.10, mat="steel")
    wrap(k, at(C[2], C[3], .03), at(C[2], C[3], .98), (0,), .055, "red", inset=.016, wh=.016); wrap(k, at(C[2], C[3], .03), at(C[2], C[3], .98), (1, 2), .055, "gun", inset=.016, wh=.016); wrap(k, at(C[2], C[3], .03), at(C[2], C[3], .98), (3, 4, 5), .050, "gun", inset=.018, wh=.016)
    k.mid = mid; k.panel([V((p.x, p.y, 2.44)) for p in C[4]], "red", inset=.025, h=.030, wh=.012, out=(0, 0, 1)); roofseat(k, .70, 2.45, .36); T.slats(k, B.Frame((-.35, 0, 2.44), (0, 1, 0), (1, 0, 0), (0, 0, 1)), -.34, .34, -.30, .30, 5, h=.065, mat="gun", frame="gun", w=.045)
    # seams
    G = lambda r0, r1, i, a, b, h=.06: (lambda f, p: p + f.n * h)(face(r0, r1, i)[0], bil(r0, r1, i, a, b))
    weld(k, [G(J[1], J[2], 1, .52, .08, .09), G(J[1], J[2], 1, .46, .95, .09)]); weld(k, [G(C[1], C[2], 1, .55, .10, .075), G(C[1], C[2], 1, .50, .92, .075)]); weld(k, [G(C[2], C[3], 1, .04, .30, .065), G(C[2], C[3], 1, .96, .34, .065)]); weld(k, [G(C[2], C[3], 0, .5, .08, .065), G(C[2], C[3], 0, .5, .92, .065)])
    k.bolts(face(C[0], C[1], 0)[0], [(s * a, b) for s in (1, -1) for a in (.26, .74) for b in (-.14, .14)], r=.030, h=.098); k.bolts(face(C[0], C[1], 1)[0], [(a, b) for a in (-.52, 0, .52) for b in (-.14, .14)], r=.030, h=.088); k.bolts(face(C[1], C[2], 1)[0], [(a, b) for a in (-.42, .42) for b in (-.30, .30)], r=.030, h=.083)
    seat(k, -.12, 1.45, ((1.45, .74, .62), (2.10, .60, .53), (2.62, .47, .44)), ("red", "yellow"), 2.95)
    hose(k, [(-1.20, .42, 2.20), (-2.00, .50, 3.55), (-3.20, 1.20, 2.00), (-1.72, 1.20, .28)], .185, .230, 34, cuff="yellow", steps=13)
    hose(k, [(1.22, 1.18, 1.98), (1.35, 2.15, 2.95), (-.90, 2.15, 3.05), (-1.02, 1.18, 1.98)], .125, .160, 34, steps=9, n=6)
    hose(k, [(2.20, 1.25, .02), (3.02, 1.95, .10), (2.85, 1.95, -.75), (1.75, 1.55, -.42)], .110, .142, 20, steps=7, n=6)


def extra(k):
    """odd patches, each on one side only"""
    k.group("flick"); F = lambda r, i, q: face(r[i], r[i + 1], q)[0]
    patch(k, F(C, 1, 0), -.20, .02, .40, .27, .09, "stripe", .04, .10); patch(k, F(C, 1, 1), -.16, .10, .30, .30, -.12, "red", .05, .125, True); patch(k, F(C, 1, 7), .10, -.08, .36, .24, .10, "red", .05, .125, True)
    field(k, face(J[2], C[0], 1)[0], .08, -.02, .36, .16, 4, .090, box=True)      # energy beside the visor, on the right cheek
    patch(k, F(J, 1, 1), .10, .04, .34, .22, -.08, "red", .06, .140, True); patch(k, F(J, 1, 0), -.42, .05, .34, .20, .07, "yellow", .05, .125); patch(k, F(C, 2, 7), .12, .0, .30, .26, -.15, "yellow", .04, .105)


def hip(k):
    k.group("hip", mirror=True); H = [(-1.22, 1.27, .95), (1.72, 1.22, .95), (-.50, .57, -.12), (1.08, .78, -.14), (-.70, 1.19, .25), (1.52, 1.14, .25)]
    k.hull([V((x, y * s, z)) for x, y, z in H for s in (1, -1)], "black", wh=.030); k.hull([V((x, y, z)) for x, y, z in ((-.80, .80, .46), (.51, .80, .46), (-.37, .44, -.02), (.28, .44, -.02), (-.44, 1.58, -.60), (.28, 1.58, -.60), (-.68, 1.58, -.02), (.42, 1.58, -.02))], "black", wh=.030)
    k.tube((-.19, 0, .90), (-.19, 0, 1.17), .98, "steel", n=14, cap0=False, cap1=False, wh=.020)
    F, h = slope((1.08, -.14), (1.52, .25), (1, 0, -.8)); T.slats(k, F, -.60, .60, -.21, .21, 4, h=.06, mat="steel"); F, h = slope((1.52, .25), (1.72, .95), (1, 0, -.2)); k.plate(F, [(-.62, -h + .03), (.62, -h + .03), (.68, h - .03), (-.68, h - .03)], .055, "red", taper=.012, wh=.016)
    field(k, F, 0, 0, .42, .125, 5, .055); k.bolts(F, [(s * a, b) for s in (1, -1) for a, b in ((.52, -.24), (.57, .24))], r=.028, h=.072); k.rect(F, .74, 1.12, -h + .03, h - .03, .055, "red", wh=.016); T.lamp(k, F, .85, 1.02, .02, .16, h=.085, w=.045)
    k.plate(B.Frame((0, 0, .95), (0, 1, 0), (1, 0, 0), (0, 0, 1)), [(-1.18, 1.69), (1.18, 1.69), (1.21, .72), (.72, .84), (-.72, .84), (-1.21, .72)], .055, "red", taper=.012, wh=.016)
    F, h = slope((-.50, -.12), (-1.22, .95), (-1, 0, -.9)); k.plate(F, [(-.38, -h + .09), (.38, -h + .09), (.70, h - .06), (-.70, h - .06)], .050, "red", taper=.012, wh=.016); T.lamp(k, F, -.17, .17, .12, .24, h=.08, w=.035); k.plate(F, [(.47, -h + .11), (.79, -h + .34), (1.15, h - .06), (.79, h - .06)], .050, "red", taper=.012, wh=.016)


def blade(k):
    k.group("schild", mirror=True); w, sw = 3.30, .38; p = wedge(k, [(4.42, 1.62), (4.24, 1.16), (4.14, .50), (4.16, -.22), (4.42, -.82)], w, sw, .13)
    bar = lambda y: [V((4.42 - sw * abs(y) + a, y, z)) for a, z in ((-.20, 1.54), (.075, 1.54), (.075, 1.70), (-.20, 1.70))]; k.loft([bar(y) for y in (-w, 0., w)], "red", wh=.018)
    wskin(k, p, 0, 1, 0, w - .06, .035, "stripe", inset=.030, wh=.010); wskin(k, p, 1, 3, .05, 1.62, .045, "gun", both=False, inset=.012, wh=.016); wskin(k, p, 1, 3, 1.64, w - .06, .045, "gun", both=False, inset=.012, wh=.016); wskin(k, p, 3, 4, 0, w - .06, .060, "steel", inset=.012, wh=.016)
    wbolts(k, p, [(i, t, y) for i, t in ((1, .16), (2, .82)) for y in (.22, 1.45, 1.80, 3.05)], sw, .042, .068)
    for y in (.42, 1.20, 1.98, 2.76):      # worn blocks on the cutting edge
        a, b = p(3, y), p(4, y); F = B.Frame(a.lerp(b, .62), V((-sw, 1, 0)).normalized(), (b - a).normalized(), (1, 0, 0)); k.plate(F, [(-.24, -.21), (.24, -.21), (.24, .27), (-.24, .27)], .125, "steel", wh=.022)
    O = [(4.42, 1.72), (4.24, 1.16), (4.14, .50), (4.16, -.22), (4.42, -.86)]; k.loft([[V((x - sw * w + d, y, z)) for x, z in O for d in (.17,)] + [V((x - sw * w - .17, y, z)) for x, z in O[::-1]] for y in (w - .07, w + .07)], "red", wh=.018)      # the ends
    for a, b in (((1.40, .92, .66), (3.72, .92, .92)), ((1.10, .92, .08), (3.72, .92, .02))): S, U, L = beam(k, a, b, .30, .26, "gun"); k.rect(U, -L * .50, L * .60, -.09, .09, .022, "red", low=False, wh=.008); k.rect(S, -L * .50, L * .60, -.07, .07, .022, "red", low=False, wh=.008)
    k.tube((1.80, .72, .70), (1.80, 1.12, .70), .24, "steel", n=12, wh=.018); k.box((3.52, .68, -.24), (3.74, 1.16, 1.16), "black", wh=.020)
    for i in (1, 2):      # behind, on either side of the kink: ribs, on the upper half a long rail
        a, b = p(i, 1.65, -.13), p(i + 1, 1.65, -.13); L = (b - a).length / 2; K = B.Frame((a + b) / 2, V((-sw, 1, 0)).normalized(), (b - a).normalized(), (-1, 0, 0))
        for y in (1.75, 2.45, 3.05): c = (y - 1.65) * 1.07; k.rect(K, c - .07, c + .07, -L + .02, L - .02, .032, "gun", low=False, wh=.012)
        if i == 1: k.rect(K, -.40, 1.62, -.10, .10, .043, "red", low=False, wh=.012)


def build(k): k.stripe = ((.001, 1, 1), .34); body(k); hip(k); blade(k); extra(k)


main("aggressor-5-grunt-hand", "hand-sarge/eisen", build, edge=.034, ao=.36)
