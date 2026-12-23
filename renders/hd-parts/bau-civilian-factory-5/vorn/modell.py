"""Civilian Factory 5, front and back (node fac5e01): a wing of wall (set in front, behind and on the sides, whole or cut off). The gate stands in the piece tor."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from teile_zivil import *
D = "bau-civilian-factory-5/vorn"; X0, X1, H0, H1, Z = 22.54, 19.45, 14.82, 10.76, 11.85; ROWS = (3.6, 4.6, 6.7); A0 = 4.62; CY = .15      # half widths from the gate's middle (y = .15) to the nearer corner


def build(k):
    fx = lambda z: X0 + (X1 - X0) * z / Z; F, h0, h1, H = wall_frame((X0, -H0, 0), (X0, H0, 0), (X1, H1, Z), (X1, -H1, Z), (1, 0, .3))
    k.group("fluegel"); leib(k, [(fx(0), 4.35, 0), (X0, H0, 0), (X1, H1, Z), (X1, 4.35, Z)], (1, 0, .3)); halle(k, F, A0, h0, h1, H, 1, [8.05], 2.25, ROWS, 2.75, sand_cuts=(6.2, 10.7), top_cuts=(5.55,), low_cuts=(10.2,), schlau=False); fuss(k, F, A0, h0); G = Frame(F(0, 0, .22), F.u, F.v, F.n)
    bundle(k, G, 8.05, .62, 2.6, r=.27, n=3, pitch=.80, h=.12, rings=2, sides=6); vents(k, G, 11.3, 13.2, 1.0, 3.0, n=5, h=.17); edge_beam(k, (X1, A0, Z + .04), (X1, H1, Z + .04), .26, "gun", cap0=False)
    # ---- the beam down a corner of the hall, and a plain strip of wall beside the chimneys; both round the hall's middle (1.805, 2.87)
    k.group("kante"); edge_beam(k, (20.725, 17.54, .05), (17.645, 13.48, Z), .30, "gun", out=(1, 1, 0), cap0=False, cap1=False)
    k.group("streif"); q = [(17.54, -.9, 0), (17.54, .9, 0), (13.48, .9, Z), (13.48, -.9, Z)]; S, _, _, L = wall_frame(*q, (1, 0, .3)); k.fine = .5; face(k, q, (1, 0, .3), "gun"); k.fine = 1.


main("civilian-factory-5-front-hand", D, build)
AUS = ((0, 1, .3426), 9.42)      # a wing's outer part, from a line that runs like the hall's corner
stellen(D, "fluegel", "vr", 0, (0, CY, 0)); stellen(D, "fluegel", "vl", 0, (0, CY, 0), flip=True); stellen(D, "fluegel", "vx", 0, (0, CY + 5.44, 0), schnitt=AUS)      # the front's broad end repeats the wing's outer part
stellen(D, "fluegel", "hl", 180, (3.62, .15, 0)); stellen(D, "fluegel", "hr", 180, (3.62, 5.59, 0), flip=True)
# the sides lean back further: the same wing drawn out across (1.314), its end cut to the corner; only what the chimneys leave open
Q = dict(scale=(1.3139, 1, 1)); ECK = ((0, -1, -.26), -13.84)
stellen(D, "fluegel", "rv", 90, (3.25, -9.205, 0), flip=True, **Q); stellen(D, "fluegel", "rx", 90, (8.69, -9.205, 0), flip=True, schnitt=[AUS, ECK], **Q); stellen(D, "fluegel", "rh", 90, (-5.08, -9.205, 0), schnitt=[AUS, ECK], **Q)
stellen(D, "fluegel", "lv", -90, (8.69, 14.945, 0), schnitt=[((0, 1, .3426), 8.9), ECK], **Q); stellen(D, "fluegel", "lh", -90, (-5.08, 14.945, 0), flip=True, schnitt=ECK, **Q); stellen(D, "streif", "l", -90, (-9.2, 2.87, 0))
for n, d, f in (("vr", 0, 0), ("vl", 0, 1), ("hl", 180, 0), ("hr", 180, 1)): stellen(D, "kante", n, d, (1.805, 2.87, 0), flip=bool(f))
