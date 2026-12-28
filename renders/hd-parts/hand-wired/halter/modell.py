"""The weapon mounts of the six Wired chassis (node gun empty, the game strips what hangs in it, so these belong to head, hip or body): a console with a level deck and a closed
turret ring where the weapon's middle comes to stand. Everything in the carrying node's own metres; mz: height of the rig's mount, weapons stand .15 below it. One texture for all. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-bau")
from bau_kit import *
UP = lambda x, y, z, t=0.: B.Frame((x, y, z), V((1, 0, -t)).normalized(), (0, 1, 0), (0, 0, 1))
up_ = lambda F, h: B.Frame(F(0, 0, h), F.u, F.v, F.n)


def ring(k, F, r, h=.07, n=16):
    """steel ring, closed cap with a yellow band and a boss: finished without a weapon"""
    hoop(k, F, 0, 0, r * .76, r, h, "steel", h0=-.02, n=n, wh=.010); disc(k, F, 0, 0, r * .78, h * .45, "gun", h0=-.02, n=n, wh=.005)
    hoop(k, F, 0, 0, r * .56, r * .66, h * .45 + .010, "yellow", n=24, low=False, wh=.004); disc(k, F, 0, 0, r * .30, h * .45 + .022, "steel", n=12, low=False, wh=.008)
    m = 12; k.bolts(F, [(math.cos(2 * math.pi * (i + .5) / m) * r * .88, math.sin(2 * math.pi * (i + .5) / m) * r * .88) for i in range(m)], r=r * .042, h=h + .012)
    for i in range(6): t = math.pi / 3 * i; c, s = math.cos(t), math.sin(t); k.rect(B.Frame(F(c * r * .44, s * r * .44, 0), F.u * c + F.v * s, F.v * c - F.u * s, F.n), -r * .07, r * .07, -r * .035, r * .035, h * .45 + .012, "hole", low=False, wh=.003)


def console(k, prof, y, w, deck, cx, r, axis="x"):
    """outline (along, z) drawn across: red body, dark deck with a step, the ring on it; axis y: it stands out of a side wall"""
    P = (lambda a, b, z: V((a, y + b, z))) if axis == "x" else (lambda a, b, z: V((b, a, z)))
    c = .045; n = len(prof); mx, mz = sum(p[0] for p in prof) / n, sum(p[1] for p in prof) / n; I = [(mx + (a - mx) * .93, mz + (z - mz) * .90) for a, z in prof]
    k.loft([[P(a, b, z) for a, z in q] for b, q in ((-w, I), (-w + c, prof), (w - c, prof), (w, I))], "red", wh=.014)
    top = max(p[1] for p in prof); a0, a1 = [f(p[0] for p in prof if p[1] > top - .01) for f in (min, max)]; F = UP(0, 0, top)
    if axis == "x": k.rect(F, a0 + .02, a1 - .05, y - w + .055, y + w - .055, deck - top, "gun", h0=-.03, cut=.07, wh=.010); ring(k, UP(cx, y, deck), r)
    else: k.rect(F, -w + .055, w - .055, a0 + .02, a1 - .05, deck - top, "gun", h0=-.03, cut=.07, wh=.010); ring(k, UP(0, cx, deck), r)


def build(k):
    # Dozer 1, head: level bed on the sloping roof before the grille; mount (-1.103, .038, 2.102)
    k.group("dozer"); console(k, [(-1.30, 1.62), (-1.30, 1.955), (-.14, 1.955), (.02, 1.83), (.02, 1.62)], .0, .46, 1.982, -.60, .375)
    F = plane((-.14, 0, 1.955), (-.14, .3, 1.955), (.02, 0, 1.83), (0, 1, 0), (1, 0, 0), (1, 0, 1), o=(-.06, 0, 1.8925)); k.rect(F, -.24, .24, -.035, .035, .016, "yellow", low=False, wh=.005)
    # Builder 3, head: a corbel out of the hopper's front, under the ridge; mount (-1.182, .009, 4.069)
    k.group("builder"); console(k, [(-1.32, 3.60), (-1.32, 3.92), (-.24, 3.92), (-.14, 3.82), (-.14, 3.66), (-.50, 3.22)], .0, .45, 3.949, -.66, .375)
    F = B.Frame((-.14, 0, 3.74), (0, 1, 0), (0, 0, 1), (1, 0, 0)); k.rect(F, -.30, .30, -.045, .045, .018, "yellow", low=False, wh=.005); k.bolts(F, [(s * .36, 0) for s in (1, -1)], r=.022, h=.02)
    # Behemoth 4, hip: a turntable parallel to the cab's roof, between the vents; mount (3.064, -.039, 3.108)
    k.group("behemoth"); F = UP(3.064, -.039, 3.108, .131); disc(k, F, 0, 0, .58, .085, "gun", h0=-.12, n=16, r1=.55, wh=.014); ring(k, up_(F, .085), .52, .075)
    # Spy 3, head: a neck over the right half, clear of the antenna; mount (-.024, .390, 1.349)
    k.group("spy3"); O = lambda r, z, x=-.024, y=.39: [V((x + r * math.cos(math.pi / 8 * (2 * i + 1)), y + r * math.sin(math.pi / 8 * (2 * i + 1)), z)) for i in range(8)]
    k.loft([O(.27, .45), O(.27, .80), O(.24, .84)], "gun", cap0=False, wh=.010); k.loft([O(.205, .80), O(.185, 1.00), O(.30, 1.12), O(.32, 1.229)], "red", cap0=False, wh=.012); ring(k, UP(-.024, .39, 1.229), .285)
    k.loft([O(.200, .885), O(.215, .890), O(.210, .935), O(.194, .940)], "yellow", cap0=False, cap1=False, low=False, wh=.004)
    # Spy 5, head: a corbel out of either wall; mounts (0, -+.8, .15)
    k.group("spy5", mirror=True); console(k, [(.12, -.44), (.12, .005), (1.08, .005), (1.13, -.045), (1.13, -.13), (.60, -.44)], 0, .31, .030, .80, .245, "y")
    F = B.Frame((0, 1.13, -.088), (1, 0, 0), (0, 0, 1), (0, 1, 0)); k.rect(F, -.17, .17, -.026, .026, .014, "yellow", low=False, wh=.004)
    # Geo Locator 3, body: a corbel on the front of the egg, on its right half; mount (.4, .3, 1.582)
    k.group("geo3"); console(k, [(.0, .95), (.0, 1.435), (.92, 1.435), (.99, 1.37), (.99, 1.24), (.62, .78)], .345, .305, 1.462, .62, .245)
    F = B.Frame((.99, .345, 1.305), (0, 1, 0), (0, 0, 1), (1, 0, 0)); k.rect(F, -.19, .19, -.034, .034, .015, "yellow", low=False, wh=.004)


main("wired-mount-hand", "hand-wired/halter", build, edge=.022, ao=.25)
