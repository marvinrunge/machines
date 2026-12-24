"""the bunker's measures, shared by its pieces: every wall leans in by L a metre of height, walls at the foot x -10..9, y -9..9"""
from teile_zivil import *
L = .27; S = math.sqrt(1 + L * L); X0, X1, Y1, ZT = -10., 9., 9., 8.5
XF, XB, Y = (lambda z, o=0: X1 - L * z + o), (lambda z, o=0: X0 + L * z - o), (lambda z, o=0: Y1 - L * z + o)
HF, HT, ZD, XD = 4.25, 3.60, 6.5, 7.15      # the doorway: half its width at the foot and under the lintel, its height; the leaves' front
SILL = .20; RED = dict(h=.14, mat="red", gap=.045, bolts=.10, bolt_in=.40)
PL = ((.10, 0), (.62, 0), (.62, .36), (.52, .46), (.05, .46))      # the plinth: how far it stands out, height
FLIP = V((1, -1, 1))


def corner(sx, z, o=0): return V((XF(z, o) if sx > 0 else XB(z, o), Y(z, o), z))      # at +y


def edge(half): return lambda b: half - b * L / S


def SIDE(): return wall_frame(corner(-1, 0), corner(1, 0), corner(1, ZT), corner(-1, ZT), (0, 1, 0))


def FRONT(sx=1): return wall_frame(corner(sx, 0) * FLIP, corner(sx, 0), corner(sx, ZT), corner(sx, ZT) * FLIP, (sx, 0, .1))


def niet(k, F, a, b, r=.12, h=.0, mat="steel"):
    """a round-headed rivet that stands in the game's mesh too: 6 sides, open below"""
    k.tube(F(a, b, h - .02), F(a, b, h + .07), r, mat, n=6, r2=r * .62, cap0=False, wh=.02, turn=.5)
