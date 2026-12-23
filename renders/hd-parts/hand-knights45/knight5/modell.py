"""Knight 5 by hand: the diamond hip and the broad low upper body with its three gun mounts. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-knights45")
from kit45 import *


def build(k):
    k.group("hip", mirror=True); hip(k, dia(.98, .14, .42, 1.04), dia(.30, .08, -.63, .32), .13, .72)
    k.group("head", mirror=True); half = [V(p) for p in ((2.11, .40, -.54), (0, 2.16, -.37), (-2.11, 1.04, -.53), (1.54, .63, .50), (0, 1.80, .52), (-1.47, .90, .57), (.45, .30, .93), (-.55, .30, .93))]; m = lambda p, s: V((p[0], s * p[1], p[2])); F0, S0, B0, F1, S1, B1, Tf, Tb = half
    f0, s0, b0, f1, s1, b1, tf, tb = range(8); H = [(f0, s0, s1), (f0, s1, f1), (f1, s1, tf), (tf, s1, tb), (tb, s1, b1), (s0, b0, b1), (s0, b1, s1), (f0, b0, s0)]; mid_ = [(f0, f1), (f1, tf), (tf, tb), (tb, b1), (b1, b0), (b0, f0)]
    k.solid(half + [m(p, -1) for p in half], H + [tuple(i + 8 for i in reversed(f)) for f in H] + [(a, b, b + 8, a + 8) for a, b in mid_], "black", wl=.025, wh=.035); mid = V((0, 0, .1))
    fc, bc = plane(F0, m(F0, -1), F1, (1, 0, 0)), plane(B0, m(B0, -1), B1, (-1, 0, 0))
    for s in (1, -1):
        q = lambda *l: [m(v, s) for v in l]; S = lambda l: [(s * a, b) for a, b in l]; k.mid = mid
        # one great red shell from the prow over the shoulder up to the crown: the emblem's place
        k.skin([q(F0, S0, S1), q(F0, S1, F1), q(F1, S1, Tf), q(Tf, S1, Tb)], .07, "red", inset=.035, wh=.030)
        k.skin([q(S0, B0, B1), q(S0, B1, S1)], .06, "yellow", inset=.040, wh=.026); k.panel(q(Tb, S1, B1), "red", inset=.035, h=.06, wh=.024)
        # louvres let into the yellow flank, a slit in the red one
        c, u = m(S0.lerp(B0, .5).lerp(S1.lerp(B1, .5), .5), s), m(B0 - S0, s).normalized(); n = u.cross(m(S1 - S0, s)).normalized(); o = V((0, s, 0)); n = n if n.dot(o) > 0 else -n; v = n.cross(u); v = v if v.z > 0 else -v; G = B.Frame(c, u, v, o)
        k.plate(G, [(-.62, -.31), (.70, -.31), (.58, .33), (-.56, .33)], .10, "gun", h0=.0, wh=.016)
        for i in range(7): x = -.50 + i * .155; k.plate(G, [(x, -.25), (x + .10, -.25), (x + .07, .27), (x - .03, .27)], .135, "steel", h0=.05, taper=.015, wh=.012)
        k.bolts(G, [(-.86, -.28), (-.76, .30), (.94, -.30), (.80, .30)], r=.030, h=.085)
        c, u = m(F0.lerp(S0, .62).lerp(F1.lerp(S1, .62), .5), s), m(S0 - F0, s).normalized(); n = u.cross(m(S1 - S0, s)).normalized(); n = n if n.x > 0 else -n; v = n.cross(u); v = v if v.z > 0 else -v; G = B.Frame(c, u, v, (1, s, 0))
        window(k, G, [(.34, -.26), (.66, -.26), (.62, .26), (.40, .26)], 3, 0, "steel", h=.10); k.bolts(G, [(-1.10, -.36), (-.92, .26), (.80, -.38), (.76, .34)], r=.030, h=.09)
        # back: a steel ribbed duct, the original's yellow line beside it
        T.slats(k, bc, *sorted((s * .22, s * .46)), -.38, .43, 6, h=.10, mat="steel", frame="gun", w=.04, low=True); k.plate(bc, S([(.56, -.47), (.96, -.47), (.83, .50), (.56, .50)]), .06, "yellow", wh=.022); T.lamp(k, bc, *sorted((s * .64, s * .82)), -.38, -.30, h=.095, w=.035); k.bolts(bc, S([(.64, .40), (.78, .40), (.63, -.16)]), r=.026, h=.08)
        # the mount of the side gun
        lo = [V((x, s * a, z)) for x, a, z in ((-1.02, 1.05, .74), (-.04, 1.05, .74), (.02, 1.62, .30), (-1.08, 1.62, .30))]; hi = [V((x, s * a, z)) for x, a, z in ((-.80, 1.72, 1.02), (-.28, 1.72, 1.02), (-.26, 2.02, .70), (-.82, 2.02, .70))]; k.loft([lo, hi], "black", wl=.02, wh=.03)
        k.mid = V((-.54, s * 1.5, .6)); k.skin([[lo[0].lerp(hi[0], .30), lo[1].lerp(hi[1], .30), lo[1].lerp(hi[1], .92), lo[0].lerp(hi[0], .92)]], .045, "gun", inset=.02, wh=.016)
    k.mid = mid
    # yellow round the eye box, dark intake on the brow, the middle of the back red
    k.plate(fc, [(-.50, .19), (.50, .19), (.59, .46), (-.59, .46)], .060, "yellow", wh=.020); k.plate(fc, [(-.375, -.50), (.375, -.50), (.45, -.26), (-.45, -.26)], .060, "yellow", wh=.020); k.bolts(fc, [(s * a, b) for s in (1, -1) for a, b in ((.44, .26), (.50, .39), (.30, -.44), (.37, -.33))], r=.024, h=.075)
    [k.rect(fc, y - .028, y + .028, -.45, -.32, .066, "hole", h0=.03, cut=.02, low=False, wh=.003) for y in (-.18, -.06, .06, .18)]; F, h = slope((1.54, .50), (.45, .93), (.4, 0, 1)); k.plate(F, [(-.54, -h + .05), (.54, -h + .05), (.27, h - .05), (-.27, h - .05)], .05, "gun", wh=.020)
    for i in range(4): t = -h + .16 + i * .235; w = .44 - i * .055; k.plate(F, [(-w, t), (w, t), (w - .025, t + .12), (-w + .025, t + .12)], .11, "steel", h0=.0, taper=.02, wh=.016)
    k.plate(bc, [(-.13, -.47), (.13, -.47), (.13, .50), (-.13, .50)], .06, "red", wh=.022); T.lamp(k, bc, -.06, .06, .28, .36, h=.095, w=.03); k.bolts(bc, [(0, -.38), (0, .10)], r=.028, h=.08)
    # the mount of the upper gun
    lo, hi = [V(p) for p in ((-1.12, -.34, .70), (.10, -.34, .86), (.10, .34, .86), (-1.12, .34, .70))], [V(p) for p in ((-.84, -.22, 1.38), (-.24, -.22, 1.38), (-.24, .22, 1.38), (-.84, .22, 1.38))]; k.loft([lo, hi], "black", wl=.02, wh=.03); k.mid = V((-.54, 0, 1.0))
    for i in range(4): j = (i + 1) % 4; k.skin([[lo[i].lerp(hi[i], .36), lo[j].lerp(hi[j], .36), lo[j].lerp(hi[j], .80), lo[i].lerp(hi[i], .80)]], .04, "gun", inset=.03, wh=.014)
    # the turning drum, closed below
    k.mid = mid; k.tube((0, 0, -.68), (0, 0, -.46), .86, "black", n=20, cap1=False, wh=.025); k.tube((0, 0, -.64), (0, 0, -.55), .90, "steel", n=20, cap0=False, cap1=False, wh=.014)


main("aggressor-5-knight-hand", FAMILY + "knight5", build, edge=.036, ao=.34, ext=.05, dist=.11)
