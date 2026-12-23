"""The Bosses' lift engine (r_wing at +y, the other side :flip): an octagonal turbine, widest at its shoulder, a red armour collar over a dark core, a recessed ring, a dark lower part
in two steps and a steel nozzle; axis x 0, y -.132; its trunnion is a piece of its own. The Boss 2's engines are the same mesh turned and scaled by drehen.py. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-boss")
from gemein import *
Y = -.132


def build(k):
    k.group("duese"); k.mid = V((0, Y, 0)); R = lambda q, z, n=8: [V((q * math.cos(2 * math.pi * (i + .5) / n), Y + q * math.sin(2 * math.pi * (i + .5) / n), z)) for i in range(n)]; up = V((0, 0, 1))
    # the dark core; sides: 7 in front, 0 1 2 outside, 3 behind, 5 inside at the trunnion
    A, B_, C, E, F_, G, H_ = R(1.07, 1.30), R(1.30, .92), R(1.17, .02), R(1.12, -.21), R(1.01, -.72), R(.88, -.76), R(.76, -1.20)
    k.loft([R(.90, 1.27), A, B_, C, R(1.03, -.01), R(1.03, -.18), E, F_, G, H_, R(.68, -1.23)], "black", cap0=False, cap1=False, fold=0, wh=.018)
    def on(r, s, i): f, w, _, h = face(r, s, i); return B.Frame(f.o, f.u, f.v if f.v.z > 0 else -f.v, f.n), w, h
    # the armour collar: three great plates bent over the shoulder; the outer one thicker, the other two run on under its ends (inset < 0), so no gap opens at the corners
    for q, h, d, a, c in (((6, 7), .060, -.07, at(A, B_, .22), at(B_, C, .895)), ((3, 4), .060, -.07, at(A, B_, .22), at(B_, C, .895)), ((0, 1, 2), .115, .004, at(A, B_, .06), at(B_, C, .97))): k.mid = V((0, Y, .5)); k.skin([[r[i % 8], r[(i + 1) % 8], t[(i + 1) % 8], t[i % 8]] for i in q for r, t in ((a, B_), (B_, c))], h, "red", inset=d, fold=0, wh=.020)
    for i in (0, 2):      # leaning intake slats, the same way round on both corners of the outer plate
        Fr, w, h = on(B_, C, i); s = 1 if i == 0 else -1; louvre(k, B.Frame(Fr.o + Fr.v * .03, Fr.v + Fr.u * .30 * s, Fr.u, Fr.n), -.25, .25, -.27, .27, 4, .115, h=.044, w=.045)
    Fr, w, h = on(B_, C, 1); k.plate(Fr, [(-.24, -.31), (.16, -.31), (.24, -.21), (-.16, -.21)], .135, "yellow", h0=.09, low=False, wh=.010); k.bolts(Fr, [(-.38, .34), (.38, .34), (-.36, -.34), (.36, -.34)], r=.028, h=.135)
    for i in (7, 3): Fr, w, h = on(B_, C, i); k.bolts(Fr, [(-.36, .34), (.36, .34), (-.34, -.34), (.34, -.34)], r=.028, h=.080)
    # the lower part: plates on the upper step, a short grille on each side of the lower one
    for q in ((6, 7), (0, 1, 2), (3, 4, 5)): wrap(k, at(E, F_, .06), at(E, F_, .94), q, .040, "gun", inset=.006, low=False, fold=0, wh=.016)
    for i in range(8):
        Fr, w, h = on(G, H_, i); k.rect(Fr, -.23, .23, -.15, .15, .018, "gun", h0=-.01, low=False, wh=.010)
        for j in range(3): k.rect(Fr, -.17, .17, -.10 + j * .075, -.055 + j * .075, .044, "steel", h0=0, low=False, wh=.008)
    # the original's grey fittings on the lower corners: a dark socket with a short hollow stub
    for i in (0, 2):
        Fr, w, h = on(E, F_, i); Fr = B.Frame(Fr.o + Fr.v * .01, Fr.u, Fr.v, Fr.n); k.plate(Fr, [(-.23, .15), (-.23, .0), (-.12, -.25), (.12, -.25), (.23, .0), (.23, .15), (.15, .23), (-.15, .23)], .120, "gun", taper=.03, wh=.016)
        P = lambda q, z: [Fr(math.cos(2 * math.pi * j / 8) * q, -.02 + math.sin(2 * math.pi * j / 8) * q, z) for j in range(8)]; k.loft([P(.130, .09), P(.120, .27), P(.080, .27), P(.075, .16)], "steel", cap0=False, cap1=False, wh=.008); k.loft([P(.080, .12), P(.080, .17)], "hole", cap0=False, hide=range(8), wh=.002)
    # above: a slender lip and its bore down to the fixed vanes
    N = 16; k.loft([R(.92, .80, N), R(.97, 1.50, N), R(.93, 1.57, N), R(.86, 1.57, N), R(.81, 1.51, N), R(.80, .92, N)], "gun", cap0=False, cap1=False, wh=.014)
    k.loft([R(.81, .90, N), R(.81, .94, N)], "hole", cap0=False, hide=range(N), wh=.002); Fr = B.Frame((0, Y, .94), (1, 0, 0), (0, 1, 0), up)
    def spoke(Fr, t, r0, r1, w, h, mat): c, s = math.cos(t), math.sin(t); k.plate(Fr, [(c * r0 - s * w, s * r0 + c * w), (c * r0 + s * w, s * r0 - c * w), (c * r1 + s * w, s * r1 - c * w), (c * r1 - s * w, s * r1 + c * w)], h, mat, h0=0, low=False, wh=.008)
    for i in range(6): spoke(Fr, math.pi * i / 3, .15, .79, .045, .045, "steel")
    # below: the nozzle, a cone in three steps, hollow and dark inside
    M_ = 14; k.loft([R(.71, -1.18, M_), R(.72, -1.36, M_), R(.65, -1.38, M_), R(.63, -1.53, M_), R(.57, -1.55, M_), R(.55, -1.71, M_), R(.485, -1.71, M_), R(.46, -1.40, M_)], "steel", cap0=False, cap1=False, wh=.012); k.loft([R(.47, -1.36, M_), R(.47, -1.42, M_)], "hole", cap0=False, hide=range(M_), wh=.002)
    Fr = B.Frame((0, Y, -1.42), (1, 0, 0), (0, 1, 0), (0, 0, -1)); disc(k, Fr, 0, 0, .15, .045, "gun", n=12, low=False, wh=.012)
    for i in range(6): spoke(Fr, math.pi * i / 3, .14, .46, .025, .030, "gun")
    # the trunnion the engine tilts on: a flange on the barrel, a ribbed drum that runs into the body
    k.group("arm"); r = lambda q, y: [V((q * math.cos(2 * math.pi * i / 12), y, q * math.sin(2 * math.pi * i / 12))) for i in range(12)]
    k.loft([r(.70, -1.05), r(.74, -1.30), r(.68, -1.40), r(.52, -1.42), r(.52, -2.32)], "gun", cap0=False, cap1=False, wh=.016)
    for i in range(6): y = -1.50 - i * .145; k.loft([r(.50, y + .05), r(.555, y + .03), r(.555, y - .04), r(.50, y - .06)], "steel", cap0=False, cap1=False, low=False, wh=.010)
    for i in range(8): t = 2 * math.pi * (i + .5) / 8; e = V((math.cos(t), 0, math.sin(t))); p = e * .70 + V((0, -1.20, 0)); k.tube(p, p + e * .055, .028, "steel", n=6, low=False, wh=.005)


main("boss-engine-hand", "hand-boss/duese", build, edge=.028, ao=.30)
