"""What the Commander 7's pieces share: the Marshal's helpers. Modelled in the Commander 5's metres, 1.45 times as big in the machine (setzen.py). body: z 0 as in the Marshal's chest, the waist turns at z -1.85; schurze: z 0 is the waist"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-marshal")
from mkit import *
FAMILY = "hand-commander7/"
SCH = (-.05, 3.18, 2.06)      # auto1 (left) and auto2 (right): middle and upper edge of the collar on the shoulder block
ARM = (.0, 3.42, -1.72)       # the axis of the forearm drum, along x; its collar's front is at x = VORN
VORN, BRUST = .80, (1.20, 0, -.70)      # auto3: the collar in the mouth


def okt(r): return [(r * math.cos((i + .5) * math.pi / 4), r * math.sin((i + .5) * math.pi / 4)) for i in range(8)]


def lid(k, F, r, low=False):
    """the closed octagonal mount: steel ring, red lid, bolts, three slots"""
    k.plate(F, okt(r * .84), .022, "steel", h0=-.01, wh=.010, low=low); k.plate(F, okt(r * .67), .036, "red", h0=-.01, wh=.012, low=low); k.bolts(F, okt(r * .755)[::2], r=r * .042, h=.030)
    [k.rect(F, -r * .37, r * .37, r * b, r * (b + .115), .046, "gun", wh=.008, low=False) for b in (-.255, -.057, .14)]


def torus(k, R, mat, hide=(), **kw):
    """a closed wall: rings along its outline, the last joined to the first, so that nothing shuts its hole; hide: stretches (ring i to i + 1) the game's mesh leaves out"""
    n, N = len(R[0]), len(R); F = [(i * n + j, i * n + (j + 1) % n, (i + 1) % N * n + (j + 1) % n, (i + 1) % N * n + j) for i in range(N) for j in range(n)]
    if n >= 10: kw.setdefault("soft", lambda a, b: a % n == b % n or a // n == b // n)
    k.solid([p for r in R for p in r], F, mat, hide=[i * n + j for i in hide for j in range(n)], **kw)


def col(k, F, r, h0, h1, mat="gun", r2=None, cap=True, **kw):
    """an octagon standing on the frame, its flats square to it"""
    k.loft([[F(a, b, h) for a, b in okt(q)] for q, h in ((r, h0), (r2 or r, h1))], mat, cap0=False, cap1=cap, **kw)
