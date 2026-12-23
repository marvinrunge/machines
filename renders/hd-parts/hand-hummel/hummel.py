"""The bumblebee (ADMINISTRATOR 4 BOSS), the fat step after the Boss 2: its measures. x forwards, y right, z up from the body's node, in units setzen.py makes 1.3 metres of."""
import sys; sys.path[:0] = ["C:/Projekte/machines/renders/hd-parts/hand-hornet"]
from hornet import *
N = 12      # sides of a ring: 11 front, 2 right, 5 back, 8 left; side i mirrored is 10 - i
POD = 1.3; PODS = {"r_turbine": V((2.0, 5.45, -.9)), "r_wing": V((-2.05, 5.30, 3.15))}      # the engines' axes, right side; they tilt about y there
GUN, AUTO, CHIN, STING = V((2.92, 1.60, -.10)), V((-.75, 4.20, -3.10)), V((3.42, 0, 2.00)), V((1.78, 0, -6.45))
AB, HEAD = V((0, 0, -.9)), V((1.62, 0, 3.74))


def egg(x, z, rf, rb, ry, t=0.):
    """twelve points round a slice of the body: reach forwards, backwards, sideways; t degrees the front edge is lifted"""
    c, s = math.cos(math.radians(t)), math.sin(math.radians(t)); o = []
    for i in range(N):
        a = math.radians(15 + 30 * i); u = math.cos(a); u *= rf if u > 0 else rb; o.append(V((x + u * c, ry * math.sin(a), z + u * s)))
    return o


def ax8(o, d, r, x0, n=8):
    """an octagon across d, flat side up"""
    o, d = V(o), V(d).normalized(); a = (Y - d * Y.dot(d)).normalized() if abs(d.y) < .9 else X; b = d.cross(a); return [o + d * x0 + (a * math.cos(2 * math.pi * (i + .5) / n) + b * math.sin(2 * math.pi * (i + .5) / n)) * r for i in range(n)]


def mount(k, o, d, r, back):
    """a weapon place, closed and finished without its weapon: an octagonal block with a yellow ring, a bolted lid with a round coupling at o"""
    d = V(d).normalized(); q = lambda f, x: ax8(o, d, r * f, x); k.loft([q(.92, -back), q(1, -back * .55), q(1, -.12), q(.90, -.03)], "gun", cap0=False, wh=.02, fold=0)
    k.loft([q(1.0, -back * .50), q(1.045, -back * .47), q(1.045, -back * .28), q(1.0, -back * .25)], "yellow", cap0=False, cap1=False, low=False, wh=.010)
    p = q(1, 0); c = sum(p, V()) / 8; u = (p[0] - c).normalized(); F = B.Frame(V(o) - d * .03, u, d.cross(u), d); hoop(k, F, 0, 0, r * .42, r * .62, .045, "steel", n=20, low=False, wh=.010); disc(k, F, 0, 0, r * .40, .02, "black", n=16, low=False, wh=.006)
    k.bolts(F, [(r * .75 * math.cos(math.pi * i / 4), r * .75 * math.sin(math.pi * i / 4)) for i in range(8)], r=.036, h=.035)
