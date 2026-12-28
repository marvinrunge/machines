"""Smelter 3, the furnace dome (node interior): red ridged walls, the plated vault up to its crown, four caves in the corners, ten banded columns with a rail between them, the ore boxes. Sheet interior-smelter-3-hand; the furnace, its ribbed walls, the gate's frame and the floor come from the kit. Everything lies round the middle O (form.py)."""
import sys; sys.path[:0] = ["C:/Projekte/machines/renders/hd-parts/innen", "C:/Projekte/machines/renders/hd-parts/innen/smelter-3"]; from zimmer import *; from form import *
M = V((0, 0, 5)); IN = lambda *p: M - sum((V(q) for q in p), V()) / len(p)


def nord(k):
    """a quarter of the long side: foot, ridge wall, the ceiling over it"""
    k.group("nord"); k.g["boden"] = -99; facette(k, [FN, QN, PN], IN(FN, QN, PN), (0, .42, 1), (-99, -.6, 99), [["red"], ["red", "red"]], h=.07); G = facette(k, [FN, PN, AN], IN(FN, PN, AN), (0, .16, .52, 1), (-99, -1.5, 2.0, 99), [["red", "gun", "red"], ["red", "red", "extra"], ["red", "red", "extra"]], h=.07, bolts=.09)
    armour(k, G, [(-1.4, 1.5), (1.9, 1.5), (1.4, 3.9), (-.2, 4.7), (-1.4, 4.7)], h=.16, mat="red", gap=.03, bolts=.09, bolt_in=.38); k.rect(G, 2.4, 3.7, 1.2, 2.2, .10, "gun", cut=.3, low=False, wh=.05)
    H = facette(k, [PN, AN, BB], (0, 0, -1), (0, .5, 1), (-99, -1.8, 1.4, 99), [["extra", "gun", "extra"], ["extra"]], h=.07); I = (0, -.55, -.8); grat(k, [FN, AN], (0, -1, -.45), w=.24, h=.16); grat(k, [PN, AN], I, w=.24, h=.18); grat(k, [QN, PN], (.2, -1, .1), w=.26, h=.18, mat="gun"); grat(k, [FN, QN], (0, -1, .6), w=.20, h=.20)
    facette(k, [AN, BB, TB], IN(AN, BB, TB), (0, .34, .67, 1), (-99, 99), "extra", h=.07, share=.8); facette(k, [AN, TB, TN], IN(AN, TB, TN), (0, 1), (-99, 99), "red", h=.05, share=.8); grat(k, [AN, BB], (-.1, -.5, -.6), w=.20, h=.18)
    leib(k, [TN, TB, (0, 0, 15.75)], DOWN, "black", share=.5)


def west(k):
    """the end behind the furnace, half of it"""
    k.group("west", mirror=True); k.g["boden"] = -99; q, p, b, t = W(QQ), W(PQ), W(BB), W(TB); a = V(p); facette(k, [FW, q, p], IN(FW, q, p), (0, .42, 1), (-99, .4, 99), [["red"], ["red"]], h=.07); facette(k, [FW, p, AW], IN(FW, p, AW), (0, .2, .55, 1), (-99, -1.2, 2.2, 99), [["red"], ["red", "red", "extra"], ["red", "red", "extra"]], h=.07, bolts=.09)
    facette(k, [p, AW, b], (.3, 0, -1), (0, .5, 1), (-99, -1.6, 1.4, 99), [["extra"], ["gun", "extra"]], h=.07); facette(k, [W(PN), p, b], (.3, -.3, -1), (0, .38, .7, 1), (-99, 99), "extra", h=.07); facette(k, [AW, b, TW], IN(AW, b, TW), (0, .34, .67, 1), (-99, 99), "extra", h=.07, share=.8); facette(k, [b, t, TW], IN(b, t, TW), (0, 1), (-99, 99), "red", h=.05, share=.8)
    grat(k, [q, p], (1, 0, .1), w=.26, h=.18); grat(k, [p, AW], (.8, -.1, -.6), w=.24, h=.18); grat(k, [p, b], (.4, -.4, -.8), w=.24, h=.18); grat(k, [W(PN), b], (.4, -.6, -.8), w=.24, h=.18); grat(k, [W(PN), p], (.6, -.6, -.4), w=.30, h=.24); grat(k, [AW, b], (.6, -.2, -.6), w=.20, h=.18); grat(k, [b, t], (.7, -.7, -.3), w=.18, h=.16); leib(k, [TW, t, (0, 0, 15.75)], DOWN, "black", share=.5)
    # the box over the furnace: its front and slanting sides up to the vault
    F = Frame((-9.96, 0, 0), Y, UP, X); flach(k, F, [(-.1, 7.38), (3.52, 7.38), (3.52, 10.2), (-.1, 10.2)], "gun"); platten(k, F, [(-1.8, 7.42), (3.5, 7.42), (3.5, 9.6), (-1.8, 9.6)], [-1.8, 1.8, 3.5], [7.42, 9.6], [["gun"]]); s = [V((-9.96, 3.50, 7.38)), V((-14.1, 5.9, 7.38)), V((-14.1, 5.9, 9.0)), V((-9.96, 3.5, 10.2))]; leib(k, s, (.5, 1, 0), "gun", share=.7); k.panel(s, "gun", inset=.12, h=.05, out=(.5, 1, 0), low=False)


def ost(k):
    """the gate's end, half of it"""
    k.group("ost", mirror=True); k.g["boden"] = -99; facette(k, [(PE[0], -4.75, PE[2]), PE, AE], (-1, 0, -1), (0, .36, .7, 1), (-99, -1.7, 1.7, 99), [["red"], ["extra", "red"], ["extra"]], h=.07, bolts=.09); facette(k, [PE, PQ, AE], (-1, 0, -1), (0, .36, .7, 1), (-99, 99), [["extra"], ["red"], ["extra"]], h=.07); facette(k, [PQ, PN, BB], (-.4, -.4, -1), (0, .38, .7, 1), (-99, 99), "extra", h=.07); facette(k, [PQ, BB, AE], (-.6, 0, -1), (0, .5, 1), (-99, 99), [["extra"], ["gun"]], h=.07)
    facette(k, [AE, BB, TE], IN(AE, BB, TE), (0, .34, .67, 1), (-99, 99), "extra", h=.07, share=.8); facette(k, [BB, TB, TE], IN(BB, TB, TE), (0, 1), (-99, 99), "red", h=.05, share=.8); leib(k, [TE, TB, (0, 0, 15.75)], DOWN, "black", share=.5)
    [facette(k, t, (-1, 0, 0), (0, .5, 1), (-99, 99), "red", h=.06) for t in ((QE, QQ, PQ), (QE, PQ, PE))]; F = Frame((12.35, 0, 0), Y, UP, -X); flach(k, F, [(3.3, Z0 - .15), (4.78, Z0 - .15), (4.78, 5.38), (3.3, 5.38)], "gun"); flach(k, F, [(-.1, 4.5), (3.35, 4.5), (3.35, 5.38), (-.1, 5.38)], "gun"); k.rect(F, 4.0, 4.65, .4, 4.7, .06, "red", low=False, wh=.03)
    k.box((12.35 - .45, -4.9, 5.0), (12.4, 4.9, 5.42), "gun", hide=(2,), wh=.05); S_ = Frame((12.35 - .45, 0, 5.0), Y, UP, -X); [k.rect(S_, y - .9, y + .9, .10, .32, .03, "stripe" if not i else "steel", low=False, wh=.01) for i, y in enumerate((0, 2.4))]
    grat(k, [QQ, PQ], (-1, 0, .1), w=.26, h=.18); grat(k, [PQ, AE], (-.8, -.1, -.6), w=.24, h=.18); grat(k, [PE, AE], (-1, 0, -.8), w=.20, h=.16); grat(k, [PQ, BB], (-.4, -.4, -.8), w=.24, h=.18); grat(k, [PN, BB], (-.4, -.6, -.8), w=.24, h=.18); grat(k, [PN, PQ], (-.6, -.6, -.4), w=.30, h=.24); grat(k, [AE, BB], (-.6, -.2, -.6), w=.20, h=.18); grat(k, [BB, TB], (-.7, -.7, -.3), w=.18, h=.16); grat(k, [QE, QQ], (-1, 0, .6), w=.20, h=.20)


def grotte(k):
    """a corner cave, seen from the hall"""
    k.group("grotte"); k.g["boden"] = -99; c = V((13.8, 14.4, 2.5)); f = lambda *p: c - sum((V(q) for q in p), V()) / len(p); n = len(G0)
    for i in range(n - 1): a, b, e, d = G0[i], G0[i + 1], G1[i + 1], G1[i]; m = "red" if i in (0, 5) else "extra"; facette(k, [a, b, e], f(a, b, e), (0, .48, 1), (-99, 99), m, body="gun", share=.85); facette(k, [d, e, a], f(d, e, a), (0, 1), (-99, 99), m, body="gun", share=.85); facette(k, [d, e, G2], (f(d, e, G2)), (0, .55, 1), (-99, 99), "extra", body="gun", share=.85)
    facette(k, [G1[-1], G1[0], G2], (0, 0, -1), (0, .5, 1), (-99, 99), "extra", body="gun", share=.85)
    for i in range(1, n - 1): grat(k, [G0[i], G1[i], G2], [f(G0[i]), f(G1[i]), (0, 0, -1)], w=.15, h=.14)
    for i in range(n - 1): grat(k, [G0[i], G0[i + 1]], f(G0[i], G0[i + 1]) + V((0, 0, 3)), w=.16, h=.14)


def saeule(k):
    """a banded column, as high as the crown; plan.py cuts it off under the vault"""
    k.group("saeule"); k.g["boden"] = -99; r = .52; R = lambda q, z: [V((q * math.cos(math.tau * (i + .5) / 8), q * math.sin(math.tau * (i + .5) / 8), z)) for i in range(8)]
    k.loft([R(r + .10, 0), R(r + .10, .42), R(r, .50), R(r, 15.9)], "red", cap0=False, cap1=False, wh=.03)
    for i in range(7):
        z = 1.35 + i * 2.15; k.loft([R(r, z), R(r + .07, z + .05), R(r + .07, z + .75), R(r, z + .80)], "gun", cap0=False, cap1=False, wh=.03, low=False); [k.loft([R(r, z + .10 + .22 * j), R(r + .11, z + .12 + .22 * j), R(r + .11, z + .24 + .22 * j), R(r, z + .26 + .22 * j)], "black", cap0=False, cap1=False, low=False, wh=.015) for j in range(3)]
        for a in range(8): w = math.tau * a / 8; F = Frame((r * .92 * math.cos(w), r * .92 * math.sin(w), z + 1.0), (-math.sin(w), math.cos(w), 0), UP, (math.cos(w), math.sin(w), 0)); bolt(k, F, 0, 0, .035, .0)


def kleines(k):
    k.group("rohr"); k.g["boden"] = -99; k.tube((-2.5, 0, 0), (2.5, 0, 0), .165, "gun", n=6, turn=.5, cap0=False, cap1=False, wh=.02)      # five metres of the rail
    for x in (-1.75, -1.35, -.95, .95, 1.35, 1.75): k.tube((x - .09, 0, 0), (x + .09, 0, 0), .185, "steel", n=6, turn=.5, low=False, wh=.02)
    k.group("kiste"); a, c = 1.10, .16; R = lambda e, z: [V((x, y, z)) for x, y in ((-a - e, -a + c), (-a + c, -a - e), (a - c, -a - e), (a + e, -a + c), (a + e, a - c), (a - c, a + e), (-a + c, a + e), (-a - e, a - c))]; k.fine = .8
    k.loft([R(0, 0), R(0, .5), R(.0, 2.35), R(.07, 2.45), R(.07, 2.72), R(-.05, 2.82)], "gun", cap0=False, wh=.03); k.loft([R(-.25, 2.80), R(-.25, 2.835)], "black", cap0=False, low=False, wh=.02)
    for i in range(6): z = .30 + i * .34; k.loft([R(-.0, z), R(.06, z + .05), R(.06, z + .17), R(0, z + .22)], "steel" if i % 2 else "gun", cap0=False, cap1=False, low=False, wh=.03)
    k.fine = 1.


def build(k): k.stripe = ((1, 1, 1), .34); nord(k); west(k); ost(k); grotte(k); saeule(k); kleines(k)


main("interior-smelter-3-hand", "innen/smelter-3/raum", build)
