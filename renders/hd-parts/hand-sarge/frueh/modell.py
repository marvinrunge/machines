"""The Sarge's earlier stage after sarge-a: a slim cabin with one dark window over the eye box, round gun seats, a small hose under each. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-sarge")
from skit import *


def build(k):
    k.stripe = ((1, 0, 1), .24); k.group("body", mirror=True)
    R = [P8(-.69, .75, .5, .35, 1.0, -.55, -.95, .5), P8(-.42, 1.50, .60, 1.05, .98, -.80, -1.15, .60), P8(.0, 1.78, .66, 1.25, 1.10, -.88, -1.28, .70), P8(.52, 1.53, .65, 1.10, 1.03, -.85, -1.22, .68), P8(1.60, 1.01, .61, .74, .74, -.72, -.98, .52), P8(1.69, .93, .54, .68, .66, -.66, -.90, .46)]
    k.loft(R, "black", wh=.026); F, h = slope((1.78, .0), (1.01, 1.60), (1, 0, .6)); mid = V((0, 0, .5))
    # one plate down the whole front with the window cut into it, the eye box sits in the window's foot
    k.plate(F, [(-.655, -h + .02), (-.47, -h + .02), (-.47, -.36), (-.36, .10), (.36, .10), (.47, -.36), (.47, -h + .02), (.655, -h + .02), (.60, h - .02), (-.60, h - .02)], .085, "red", taper=.012, wh=.018)
    k.plate(F, [(-.50, -.62), (.50, -.62), (.50, -.36), (.38, .13), (-.38, .13), (-.50, -.36)], .010, "hole", low=False, wh=.003)
    for p, q in (((-.47, -.36), (-.36, .10)), ((-.36, .10), (.36, .10)), ((.36, .10), (.47, -.36))):      # the window's steel frame
        d = V((q[0] - p[0], q[1] - p[1], 0)).normalized(); n = V((-d.y, d.x, 0)); w = lambda v, s: (v[0] + n.x * s, v[1] + n.y * s); k.plate(F, [w(p, -.02), w(q, -.02), w(q, .045), w(p, .045)], .115, "steel", h0=.04, low=False, wh=.008)
    k.plate(F, [(-.34, .24), (.34, .24), (.40, .32), (.38, .72), (-.38, .72), (-.40, .32)], .115, "red", h0=.05, taper=.010, wh=.012); k.bolts(F, [(s * a, b) for s in (1, -1) for a, b in ((.31, .32), (.31, .64), (.555, -h + .10), (.55, -.35), (.53, .14), (.50, .62), (.48, h - .09))], r=.024, h=.100)
    # the front corners red to the top, a yellow field at their foot; the flank dark round the gun's drum
    wrap(k, at(R[2], R[3], .04), at(R[3], R[4], .0), (1,), .045, "yellow", inset=.020, wh=.014); wrap(k, at(R[3], R[4], .02), at(R[3], R[4], .98), (1,), .050, "red", inset=.020, wh=.016)
    field(k, face(at(R[2], R[3], .04), R[3], 1)[0], .0, -.02, .23, .135, 2, .045, upright=False)      # energy in the yellow corners
    part(k, R[2], R[3], 2, .02, .50, .06, .94, .050, "yellow", bolts=.022, wh=.014); part(k, R[2], R[3], 2, .52, .98, .06, .94, .050, "yellow", bolts=.022, wh=.014); part(k, R[3], R[4], 2, .02, .20, .02, .97, .050, "red", inset=.014, wh=.014)
    S, w0, w1, hh = face(R[3], R[4], 2); T.slats(k, S, -.44, .56, .34, .50, 2, h=.05, mat="gun"); T.slats(k, S, .60, .82, -.44, .10, 5, h=.05, mat="gun")
    q = [[V((-.30 + r * math.cos(t * math.pi / 8), y, .95 + r * math.sin(t * math.pi / 8))) for t in range(16)] for y, r in ((.80, .54), (1.20, .54), (1.26, .49), (1.26, .33), (2.06, .33))]; k.loft(q, "black", cap0=False, wh=.018)
    k.loft([[V((-.30 + r * math.cos(t * math.pi / 8), y, .95 + r * math.sin(t * math.pi / 8))) for t in range(16)] for y, r in ((.92, .575), (1.16, .575), (1.18, .555))], "red", cap0=False, cap1=False, wh=.012)
    D = B.Frame((-.30, 1.26, .95), (1, 0, 0), (0, 0, 1), (0, 1, 0)); k.bolts(D, [(.42 * math.cos(i * math.pi / 4), .42 * math.sin(i * math.pi / 4)) for i in range(8)], r=.030, h=.025)
    k.loft([[V((-.30 + r * math.cos(t * math.pi / 8), y, .95 + r * math.sin(t * math.pi / 8))) for t in range(16)] for y, r in ((1.42, .33), (1.42, .375), (1.72, .375), (1.72, .33))], "yellow", cap0=False, cap1=False, wh=.010)
    D = B.Frame((-.30, 2.06, .95), (1, 0, 0), (0, 0, 1), (0, 1, 0)); disc(k, D, 0, 0, .25, .025, "gun", n=24, wh=.010, low=False); k.bolts(D, [(.18 * math.cos(i * math.pi / 3), .18 * math.sin(i * math.pi / 3)) for i in range(6)], r=.028, h=.045)
    # behind
    wrap(k, at(R[3], R[4], .02), at(R[3], R[4], .98), (3, 4, 5), .050, "red", inset=.022, wh=.016); wrap(k, R[2], R[3], (3,), .050, "red", inset=.024, wh=.014)
    E, w0, w1, hh = face(R[3], R[4], 4); T.slats(k, E, -.30, .30, -.24, .22, 5, h=.075, mat="steel", frame="gun", w=.05)
    E, w0, w1, hh = face(R[2], R[3], 4); k.rect(E, -.60, .60, -.20, .20, .045, "yellow", cut=.05, wh=.012)
    for s in (1, -1): T.lamp(k, E, *sorted((s * .34, s * .50)), -.06, .06, h=.07, w=.03)
    # the foot: a red chin round the front, warning stripes along the flanks
    wrap(k, at(R[1], R[2], .02), at(R[1], R[2], .97), (7, 0, 1), .055, "red", inset=.022, wh=.016); part(k, R[1], R[2], 2, .03, .60, .05, .95, .045, "stripe", wh=.012); part(k, R[1], R[2], 2, .62, .98, .05, .95, .045, "gun", wh=.014); wrap(k, R[1], R[2], (3, 4, 5), .045, "gun", inset=.024, wh=.014)
    # the roof: seat of a roof gun, two vents behind it
    k.mid = mid; k.panel([V((p.x, p.y, 1.69)) for p in R[5]], "red", inset=.025, h=.030, wh=.012, out=(0, 0, 1)); roofseat(k, .34, 1.69)
    for s in (1, -1): T.slats(k, B.Frame((-.40, s * .27, 1.69), (0, 1, 0), (1, 0, 0), (0, 0, 1)), -.17, .17, -.24, .24, 5, h=.060, mat="gun", frame="yellow", w=.035)
    hose(k, [(-.55, 1.02, .22), (-.65, 1.95, -.05), (.75, 1.95, -.02), (.72, 1.08, .24)], .080, .108, 22, steps=10, n=7)


main("aggressor-4-grunt-early-hand", "hand-sarge/frueh", build, edge=.030, ao=.32)
