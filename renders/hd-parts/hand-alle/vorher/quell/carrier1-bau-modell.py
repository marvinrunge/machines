"""Resource Carrier 1, the hull, modelled by hand with baukasten.py: a black core, a red cap and a red lower rim round it, four yellow
ribs between them that run round the corners, side fields with hatch, vent and warning stripe, a keel with three axle blocks.
blender -b --factory-startup --python-exit-code 1 -P modell.py -- [size | paint]"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
import baukasten as B
NAME = "resource-carrier-1-hull"; OUT = "C:/Projekte/machines/renders/hd-parts/carrier1/bau/"; A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["1024"]
if A[0] != "paint":
    k = B.Kit(NAME, OUT); k.stripe = ((1, 0, .9), .42); k.group("hull", mirror=True)
    def half(z): t = (z + .55) / 1.1; return 1.97 - .44 * t, 1.51 - .52 * t
    def ring(z, d, c=.07): X, Y = half(z); X += d; Y += d; return [(X, -Y + c, z), (X, Y - c, z), (X - c, Y, z), (-X + c, Y, z), (-X, Y - c, z), (-X, -Y + c, z), (-X + c, -Y, z), (X - c, -Y, z)]
    k.loft([ring(-.54, -.055), ring(.45, -.055)], "black", cap1=False, wh=.01)                          # core
    k.loft([ring(.29, -.07), ring(.29, 0), ring(.46, 0), ring(.55, -.075, .05)], "red", cap0=False, wh=.022)   # cap
    k.loft([ring(-.55, -.07), ring(-.55, .004), ring(-.345, .004), ring(-.345, -.07)], "red", cap0=False, cap1=False, wh=.012)  # lower rim
    k.loft([ring(-.552, -.03), ring(-.552, .020), ring(-.495, .020), ring(-.495, -.03)], "steel", cap0=False, cap1=False, wh=.012)
    for z in (-.29, -.155, -.02, .115): k.loft([ring(z, -.07), ring(z, -.004), ring(z + .083, -.004), ring(z + .083, -.07)], "yellow", cap0=False, cap1=False, wh=.014)
    # the side, y > 0: a along x, b = height z
    sl = (half(.55)[1] - half(-.55)[1]) / 1.1; o = half(0)[1]; S = B.Frame((0, o, 0), (1, 0, 0), (0, sl, 1), (0, 1, 0))
    for s in (1, -1):
        F = S if s > 0 else B.Frame((0, -o, 0), (1, 0, 0), (0, -sl, 1), (0, -1, 0))
        k.plate(F, [(-1.17, -.335), (1.33, -.335), (1.26, .28), (-1.10, .28)], .008, "black", h0=-.07, wh=.01)
        k.plate(F, [(-1.07, -.27), (-.02, -.27), (.10, -.12), (.10, .22), (-1.03, .22)], .048, "red", h0=-.02, taper=.012, wh=.014)       # hatch
        k.plate(F, [(1.00, -.27), (1.24, -.27), (1.19, .22), (1.00, .22)], .040, "red", h0=-.02, taper=.010, wh=.014)
        k.rect(F, .20, .92, -.27, .22, .014, "hole", low=False, wh=.004)
        for b in (-.255, -.150, -.045, .060, .165): k.plate(F, [(.19, b), (.93, b), (.93, b + .050), (.19, b + .050)], .050, "steel", h0=0., taper=.008, wh=.010)   # vent
        k.plate(F, [(-1.62, -.475), (1.62, -.475), (1.58, -.365), (-1.58, -.365)], .016, "stripe", h0=-.02, wh=.004, low=False)
        k.rect(F, -.93, -.80, -.02, .10, .062, "gun", h0=.03, cut=.02, low=False, wh=.006)              # latch on the hatch
        k.bolts(F, [(-.98, -.21), (-.10, -.21), (.03, .16), (-.96, .16), (1.12, -.21), (1.10, .16)], r=.024, h=.062)
    # front: a plain plate for the eye box; the ribs end at it
    fx = (half(.55)[0] - half(-.55)[0]) / 1.1; V = B.Frame((half(0)[0], 0, 0), (0, 1, 0), (fx, 0, 1), (1, 0, 0))
    k.rect(V, -.47, .47, -.56, -.05, .012, "gun", h0=-.06, cut=.05, wh=.012); k.bolts(V, [(a, b) for a in (-.41, .41) for b in (-.42, -.12)], r=.022, h=.026)
    k.rect(V, -1.02, 1.02, .345, .40, .012, "black", low=False, h0=-.01, wh=.004)
    # rear: a plate with two lamps
    H = B.Frame((-half(0)[0], 0, 0), (0, 1, 0), (-fx, 0, 1), (-1, 0, 0)); k.rect(H, -.42, .42, -.30, .19, .014, "black", h0=-.06, cut=.05, wh=.012)
    for a in (-.21, .21): k.rect(H, a - .13, a + .13, -.05, .06, .034, "lamp", h0=0., cut=.03, wh=.010)
    k.bolts(H, [(a, b) for a in (-.36, .36) for b in (-.23, .13)], r=.022, h=.028)
    # roof: two plates over a black seam field
    D = B.Frame((0, 0, .55), (1, 0, 0), (0, 1, 0), (0, 0, 1)); k.rect(D, -1.36, 1.36, -.82, .82, .005, "black", low=False, wh=.002)
    k.rect(D, -1.33, .12, -.80, .80, .034, "red", h0=-.01, cut=.10, taper=.02, wh=.014); k.rect(D, .20, 1.02, -.80, .80, .034, "red", h0=-.01, cut=.10, taper=.02, wh=.014); k.rect(D, 1.10, 1.33, -.74, .74, .022, "black", h0=-.01, cut=.05, wh=.010)
    # keel with axle blocks; the axles reach into the wheels' backs
    k.box((-1.70, -.95, -1.11), (1.70, .95, -.50), "black", cap1=False, wl=.05, wh=.05)
    for s in (1, -1):
        for x in (1.15, 0, -1.15):
            k.loft([[(x - .13, s * .50, -1.33), (x + .13, s * .50, -1.33), (x + .13, s * .965, -1.33), (x - .13, s * .965, -1.33)], [(x - .30, s * .42, -1.02), (x + .30, s * .42, -1.02), (x + .30, s * .972, -1.02), (x - .30, s * .972, -1.02)]], "gun", cap1=False, wh=.02)
            k.tube((x, s * .93, -1.20), (x, s * 1.06, -1.20), .10, "steel", n=10, cap0=False, cap1=False, wh=.01)
    K = B.Frame((1.70, 0, -.8), (0, 1, 0), (0, 0, 1), (1, 0, 0)); k.rect(K, -.62, .62, -.22, .20, .020, "gun", h0=-.01, cut=.05, wh=.012); k.bolts(K, [(a, b) for a in (-.52, .52) for b in (-.13, .11)], r=.035, h=.045)
    K = B.Frame((-1.70, 0, -.8), (0, 1, 0), (0, 0, 1), (-1, 0, 0)); k.rect(K, -.62, .62, -.22, .20, .020, "gun", h0=-.01, cut=.05, wh=.012)
    for a in (-.45, -.27, -.09, .09, .27, .45): k.rect(K, a - .05, a + .05, -.16, .14, .032, "hole", low=False, wh=.006)
    k.run(int(A[0]), ext=.07, dist=.13, edge=.026)
B.paint(NAME, OUT)
B.preview(NAME, OUT, [("hull", [(0, 0, 0)])], OUT + "sicht.png", [(35, 25), (145, 20), (0, 0), (90, 0)])
