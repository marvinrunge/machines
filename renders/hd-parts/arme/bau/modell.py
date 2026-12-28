"""The arm the three technicians share, left side at the Tech Boy's size: upper arm, forearm, fork, each about its own pivot (drawing labtech2/arme.png).
blender -b --factory-startup --python-exit-code 1 -P modell.py -- [size | paint]"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
import baukasten as B
from mathutils import Vector
NAME = "technician-arm"; OUT = "C:/Projekte/machines/renders/hd-parts/arme/bau/"; A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["1024"]
if A[0] != "paint":
    k = B.Kit(NAME, OUT)
    def limb(base, tip, n, mat, t1=.90, rod=.055, bolt=0):
        base = [Vector(p) for p in base]; tip = Vector(tip); c = sum(base, Vector()) / 3
        def ring(t, f=1., cut=.20):
            m = c.lerp(tip, t); q = [m + (p.lerp(tip, t) - m) * f for p in base]; r = []
            for i in range(3): r += [q[i].lerp(q[i - 1], cut), q[i].lerp(q[(i + 1) % 3], cut)]
            return r
        k.loft([ring(.01, .84), ring(t1, .84)], "black", wh=.006); e = [t1 * (1 - (1 - i / n) ** 1.25) for i in range(n + 1)]
        for i in range(n):
            g = .012; k.loft([ring(e[i] + g, .97), ring(e[i] + g + .008), ring(e[i + 1] - g - .008), ring(e[i + 1] - g, .97)], mat, wh=.010)
        if bolt:
            for t in (e[0] + .06, e[1] - .06, e[-1] - .07):
                q = [p.lerp(tip, t) for p in base]
                for i in range(3): a, b = q[i], q[(i + 1) % 3]; m = c.lerp(tip, t); f = B.Frame((a + b) / 2, (b - a).normalized(), (tip - (a + b) / 2).normalized(), (a + b) / 2 - m); k.bolts(f, [(0, 0)], r=bolt, h=.012)
        d = (tip - c).normalized(); m = c.lerp(tip, t1 - .05); k.tube(m, tip + d * .03, rod, "gun", n=4, turn=.5, cap0=False, wl=.008, wh=.010)
        return c
    k.group("arm", place=(0, .9, .75)); c = limb([(-.39, -.15, -.16), (.11, -.13, .29), (.25, -.13, -.38)], (.04, -2.02, -.05), 5, "steel", rod=.075)
    k.tube((-.01, .10, -.06), (-.01, -.20, -.07), .17, "gun", n=14, cap1=False, wh=.018); k.tube((-.16, -1.76, -.07), (.20, -1.76, -.07), .075, "gun", n=12, wh=.012)
    k.group("wrt", place=(0, .6, .05)); limb([(-.21, -.03, -.19), (.02, -.03, .21), (.25, -.03, -.18)], (0, -1.34, .11), 4, "red", rod=.055, bolt=.022)
    k.tube((-.135, 0, 0), (.175, 0, 0), .115, "gun", n=14, wh=.014); k.tube((-.10, -1.09, .13), (.10, -1.09, .13), .055, "gun", n=10, wh=.010)
    k.group("fin", place=(0, .4, -.6)); k.tube((-.075, .02, -.0), (.095, .02, 0), .085, "black", n=14, wh=.012); k.box((-.045, -.20, -.065), (.065, .03, .06), "black", wl=.012, wh=.014)
    for a, b, w, h in (((.015, -.12, -.025), (.035, -1.0, -.225), .085, .092), ((.005, -.12, .025), (.0, -1.0, .135), .085, .090)):
        a, b = Vector(a), Vector(b); d = (b - a).normalized(); u = Vector((1, 0, 0)); v = d.cross(u).normalized(); r = lambda p, f: [p + u * w * f, p + (u * .35 + v * .8) * h * f, p + (-u * .55 + v * .6) * h * f, p - u * w * f, p + (-u * .35 - v * .8) * h * f, p + (u * .55 - v * .6) * h * f]
        k.loft([r(a, .30), r(a.lerp(b, .93), 1.), r(b + d * .02, .55)], "steel", cap0=False, wh=.010)
    k.run(int(A[0]), ext=.03, dist=.07, ao=.12, edge=.012)
B.paint(NAME, OUT)
B.preview(NAME, OUT, [("arm", [(0, .9, .75)]), ("wrt", [(0, .6, .05)]), ("fin", [(0, .4, -.6)])], OUT + "sicht.png", [(35, 25), (145, 25), (0, 0), (180, 0)], size=900)
