"""Multi launcher 7 by hand (mult7.cdf: the Gorilla's), the big brother of multi-launcher-5-hand: a red case that widens to the front, a hazard bezel, nine hollow tubes, four fins behind, a turning foot. Its middle lies on y 0. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-gorilla")
from gteile import *
Z = 1.375


def build(k):
    k.stripe = ((0, 1, 1), .26); k.group("werfer", mirror=True); f = lambda x: (x + .9) / 2.0
    def R(x, d=0., c=.14): w = .67 + .32 * f(x) - d; return [V((x, y, Z + z)) for y, z in ((-w + c, -w), (w - c, -w), (w, -w + c), (w, w - c), (w - c, w), (-w + c, w), (-w, w - c), (-w, -w + c))]      # sides: 0 below, 2 right, 4 above, 6 left
    k.loft([R(-.92, .06), R(-.86), R(.98), R(1.02, .05)], "black", wh=.022); k.mid = V((0, 0, Z))
    wrap(k, R(-.72), R(.60), range(8), .050, "red", inset=0, wh=.022); wrap(k, R(.65), R(.73), range(8), .040, "yellow", inset=0, wh=.010, low=False)
    k.loft([R(.80, -.035), R(1.06, -.035), R(1.10, .020), R(1.08, .070)], "stripe", cap0=False, cap1=False, wh=.012); k.loft([R(-.88, .03), R(-.88, -.030), R(-.77, -.030)], "stripe", cap0=False, cap1=False, wh=.010)
    # nine tubes: a round steel mouth with a hollow, behind it a darker length
    for y in (-.60, 0, .60):
        for z in (-.60, 0, .60):
            g = lambda q, x, n: [V((x, y + math.cos(2 * math.pi * (i + .5) / n) * q, Z + z + math.sin(2 * math.pi * (i + .5) / n) * q)) for i in range(n)]
            k.loft([g(.262, 1.00, 10), g(.260, 1.27, 10), g(.198, 1.272, 10), g(.03, 1.05, 10)], "steel", cap0=False, cap1=False, high=False)
            k.loft([g(.262, .98, 20), g(.262, 1.13, 20), g(.240, 1.14, 20)], "gun", cap0=False, low=False, wh=.008); k.loft([g(.250, 1.10, 20), g(.250, 1.15, 20), g(.264, 1.16, 20), g(.260, 1.262, 20), g(.200, 1.276, 20), g(.186, 1.235, 20)], "steel", cap0=False, cap1=False, low=False, wh=.010); k.loft([g(.03, 1.04, 20), g(.190, 1.252, 20), g(.20, 1.252, 20), g(.03, 1.03, 20)], "hole", cap0=False, cap1=False, low=False, wh=0)
    F = B.Frame((1.02, 0, Z), (0, 1, 0), (0, 0, 1), (1, 0, 0)); k.bolts(F, [(a, b) for a in (-.3, .3) for b in (-.3, .3)], r=.035, h=.08)
    # the flanks: the original's upright ribs, and its round cap near the front
    for s in (1, -1):
        d = V((1, s * .16, 0)).normalized(); Sd = B.Frame((0, s * (.67 + .32 * f(0)), Z), d, (0, 0, 1), (0, s, 0)); p = lambda x, z: (x, z)
        k.plate(Sd, [(-.62, -.24), (.18, -.46), (.18, .62), (-.62, .46)], .070, "gun", h0=.03, wh=.014, low=False)
        for i in range(6): x = -.57 + i * .122; k.plate(Sd, [(x, -.20 - i * .034), (x + .066, -.20 - i * .034 - .018), (x + .066, .42 + i * .022), (x, .42 + i * .022)], .105, "red" if False else "steel", h0=.03, taper=.012, low=False, wh=.010)
        hoop(k, Sd, .40, .42, .075, .135, .080, "steel", h0=.03, low=False, wh=.010); disc(k, Sd, .40, .42, .075, .070, "gun", h0=.03, low=False, wh=.008)
        k.plate(Sd, [(.28, -.72), (.54, -.76), (.54, -.10), (.28, -.10)], .068, "yellow", h0=.03, wh=.014, low=False); [k.rect(Sd, .33, .49, -.64 + i * .13, -.57 + i * .13, .078, "hole", h0=.04, cut=.02, low=False, wh=.003) for i in range(4)]
        k.bolts(Sd, [(-.62, .56), (-.62, -.50), (.53, .70), (.40, .02)], r=.028, h=.072)
        # above and below the lengthwise ribs
        Up = B.Frame((0, 0, Z + s * (.67 + .32 * f(0))), V((1, 0, s * .16)).normalized(), (0, 1, 0), (0, 0, s))
        for i in range(-3, 4): k.plate(Up, [(-.55, i * .185 - .035), (.50, i * .22 - .040), (.50, i * .22 + .040), (-.55, i * .185 + .035)], .085, "red", h0=.03, taper=.010, low=False, wh=.012)
    # behind: nine dark louvres in a frame
    F = B.Frame((-.92, 0, Z), (0, 1, 0), (0, 0, 1), (-1, 0, 0)); k.rect(F, -.52, .52, -.52, .52, .05, "gun", cut=.08, h0=-.02, wh=.012, low=False)
    for a in (-.33, 0, .33):
        for b in (-.33, 0, .33): T.slats(k, F, a - .13, a + .13, b - .13, b + .13, 4, h=.085, mat="steel", low=False)
    # four fins, silver, their outer halves striped
    for c, s in ((0, 1), (0, -1), (1, 1), (1, -1)):
        g = lambda x, u, w: V((x, s * u, Z + w)) if not c else V((x, w, Z + s * u)); T.hazard(k, g(-.80, .60, -.58), g(-.80, .60, .58), g(-1.55, 1.14, .30), g(-1.55, 1.14, -.30), th=.06, share=.50)
    # the foot: a round plug for the trunk's socket, a yoke up to the case
    g = lambda q, z: [V((math.cos(2 * math.pi * i / 12) * q, math.sin(2 * math.pi * i / 12) * q, z)) for i in range(12)]; k.loft([g(.47, -.10), g(.47, .26), g(.38, .30)], "steel", cap0=False, wh=.014)
    b = lambda x0, x1, w, z: [V((x, y, z)) for x, y in ((x0, -w), (x1, -w), (x1, w), (x0, w))]; k.loft([b(-.34, .34, .30, .26), b(-.62, .62, .44, .52), b(-.62, .62, .44, .72)], "gun", cap0=False, cap1=False, wh=.02)


main("multi-launcher-7-hand", "hand-gorilla/werfer", build, edge=.030, ao=.30, ext=.08, dist=.18)
