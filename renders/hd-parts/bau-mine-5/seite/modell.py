"""Mine 5, a side of the tower above the foot (the other is its mirror image): great plates, a cabinet, two pipes to the back, the edges of the leaning head."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-mine-5"); from mass import *


def build(k):
    k.group("seite", mirror=True); k.g["proben"] = 15
    for s in (1, -1):
        F = SF(s); m = lambda p: P3(p.x, s * p.y, p.z); P = seg([(am(12), 12), (an(12), 12), (an(15), 15), (an(ZK), ZK), (ay(ZK), ZK), (RP.x, RP.z), (NP.x, NP.z)]); k.fine = .3; face(k, [F(a, v) for a, v in P], F.n); k.fine = 1.
        courses(k, F, P, [[-5.0, .0], [-3.3, 2.2], [-1.6]], [sv(z) for z in (12, 17.4, 23.4, 30.9)], h=.17, bolts=.09, bolt_in=.40)
        # the head: a leaning triangle
        o, r, t = m(NP), m(RP), m(SP); u = (r - o).normalized(); d = t - o; v = (d - u * d.dot(u)).normalized(); G = Frame(o, u, v, (0, s, .1)); D = [(0, 0), ((r - o).length, 0), (d.dot(u), d.dot(v))]; k.fine = .3; face(k, [o, r, t], (0, s, .1)); k.fine = 1.; H = D[2][1]
        for a, b, bo in ((.12, H * .36, .09), (H * .36, H * .70, .09), (H * .70, H - .5, 0)): armour(k, G, cut(D, 1, a, b), h=.17, bolts=bo, bolt_in=.45, gap=.06)
        vents(k, G, D[2][0] * .55 + .8, D[2][0] * .55 + 4.2, H * .42, H * .42 + 1.7, n=5, h=.28, low=False)
        # edges
        out = V((0, s, 0))
        for a, b, n in ((r, t, V((0, s * .7, 1))), (o, t, V((-1, s * .7, 0))), (P3(am(12), s * bc(12), 12), o, V((-1, s, 0))), (P3(am(4.2), s * bc(4.2), 4.2), P3(am(12), s * bc(12), 12), V((-1, s, 0))), (P3(ay(29.5), s * bc(29.5), 29.5), r, V((1, s, 0)))): edge_beam(k, a, b, .26, "gun", out=n, cap0=False, cap1=False, wh=.06)
        # ---- the cabinet: red, a sloping gun lid, lights and slots on its face
        kasten(k, F, [(sv(9.6), -.1), (sv(9.6), 1.25), (sv(13.4), 1.25), (sv(14.5), .55), (sv(14.5), -.1)], -3.9, -.5, hide=(4,)); C = Frame(F(0, 0, 1.25), F.u, F.v, F.n)
        k.rect(C, -3.62, -.78, sv(9.9), sv(13.15), .09, "gun", h0=-.03, cut=.2, wh=.04); vents(k, C, -3.35, -2.35, sv(10.3), sv(12.8), n=6, h=.20, low=False); lamp_strip(k, C, -1.85, -1.10, sv(12.1), sv(12.55), h=.17, low=False); lamp_strip(k, C, -1.85, -1.10, sv(11.2), sv(11.65), h=.17, low=False); k.rect(C, -1.95, -1.0, sv(10.2), sv(10.8), .14, "steel", h0=.05, cut=.08, wh=.03, low=False)
        # ---- two pipes out of it, up and round to the back
        for a, z, e, q in ((-1.5, 22.0, -6.6, .52), (-2.9, 20.4, -6.2, .36)): pipe(k, [F(a, sv(13.8), .85), F(a, sv(z), .85), F(e, sv(z), .85), F(e, sv(z), -.1)], q, "gun", n=8, bend=1.1, seg=2, rings=((0, .22), (0, .72), (1, .5)), cap=(False, False))


haupt("mine-5-side-hand", "bau-mine-5/seite", build, dreh={"seite": (M, SH)})
