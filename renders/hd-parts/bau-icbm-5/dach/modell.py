"""ICBM silo 5, the roof, each piece in its node's own space: half a roof (Flap01; Flap02 is its twin), a gable (Flap03; Flap04), a striped hatch (Flap05; Flap06 to 08).
They slide in their own plane down into the skirt, so nothing stands more than .2 m out of it."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from teile_rest import *


def build(k):
    k.stripe = ((.001, 1, .9), .80)
    # the half: x = 0 is its outside, looking along +x; y along the ridge, z up the slope
    k.group("halb", mirror=True); k.g["boden"] = -99; F = Frame((0, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0)); O = [(-12.5, 0), (12.5, 0), (8.7, 6.2), (-8.7, 6.2)]; I = [(-11.8, .3), (11.8, .3), (8.2, 5.9), (-8.2, 5.9)]
    k.fine = .6; k.loft([[F(a, b, -.30) for a, b in I], [F(a, b, 0) for a, b in O]], "black", wh=.03); k.fine = 1.
    courses(k, F, O, [[-7.3, -2.6, 2.6, 7.3], [-5.0, 0, 5.0]], [.0, 2.75, 5.92], h=.13, mat="extra", bolts=.08, bolt_in=.32); armour(k, F, cut(O, 1, 5.92, 6.2), h=.14, mat="gun", gap=.0, wh=.04)
    for s in (1, -1):
        c = s * 4.35; k.rect(F, c - 1.42, c + 1.42, 3.95, 5.52, .17, "gun", h0=.0, cut=.12, wh=.04); k.rect(F, c - 1.22, c + 1.22, 4.32, 5.36, .20, "stripe", h0=.1, wh=.03, low=False); k.tube(F(c - 1.35, 4.02, .16), F(c + 1.35, 4.02, .16), .16, "steel", n=8, wh=.03)
        for a in (s * 2.6, s * 7.6): q = [(a - 1.55, .02), (a + 1.55, .02), (a + 1.15, .92), (a - 1.15, .92)]; armour(k, F, q, h=.20, mat="gun", gap=0, h0=.05, bolts=.075, bolt_in=.26)
    # the gable: y = 0 is its outside, looking along -y
    k.group("giebel"); k.g["boden"] = -99; F = Frame((0, 0, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0)); O = [(-4.4, 0), (4.4, 0), (0, 5.8)]
    k.fine = .6; k.loft([[F(a, b, -.5) for a, b in ((-3.95, .4), (3.95, .4), (0, 5.55))], [F(a, b, 0) for a, b in O]], "black", wh=.03); k.fine = 1.
    armour(k, F, cut(O, 1, 0, 2.35), h=.13, mat="extra", bolts=.08, bolt_in=.42); armour(k, F, cut(O, 1, 2.35, 5.3), h=.13, mat="extra", bolts=.07, bolt_in=.42); armour(k, F, [(-1.6, .02), (1.6, .02), (1.2, .95), (-1.2, .95)], h=.20, mat="gun", gap=0, h0=.05, bolts=.075, bolt_in=.26)
    # the hatch: a triangle, z = .1 its upper side
    k.group("klappe"); k.g["boden"] = -99; F = Frame((0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)); O = [(0, -2.92), (2.92, -.60), (0, 2.96)]
    k.loft([[F(a, b, -.14) for a, b in O], [F(a, b, .03) for a, b in O]], "gun", wh=.03); k.plate(F, shrink(O, .14), .09, "stripe", h0=0, wh=.03); [bolt(k, F, a, b, .06, .08) for a, b in shrink(O, .38)]


main("icbm-5-roof-hand", "bau-icbm-5/dach", build); D = "bau-icbm-5/dach"; m = lambda x, y: ((x, 0, 0), (0, y, 0), (0, 0, 1))
twin(D, "halb", "2", m(-1, 1)); twin(D, "giebel", "4", m(1, -1)); twin(D, "klappe", "6", m(1, -1)); twin(D, "klappe", "7", m(-1, 1)); twin(D, "klappe", "8", m(-1, -1))
