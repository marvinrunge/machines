"""what the interiors' pieces share. Wall things are built facing +x with the wall's plane at x = 0, floor and ceiling tiles round the origin, and set in place by setz.py"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from teile_zivil import *
DOWN = V((0, 0, -1)); FERN = dict(low=False, wh=.02, h0=-.02)      # FERN: in the maps alone


def rahmen(k, F, a0, a1, b0, b1, w, h, mat="gun", h0=0., tief=None, **kw):
    """a rim round the field a0..a1, b0..b1: w wide, standing out to h; its inner side goes back to tief"""
    R = lambda d, z: [F(a0 - d, b0 - d, z), F(a1 + d, b0 - d, z), F(a1 + d, b1 + d, z), F(a0 - d, b1 + d, z)]
    k.loft([R(w, h0), R(w, h), R(0, h), R(0, h0 if tief is None else tief)], mat, cap0=False, cap1=False, **{"wh": .02, **kw})


def felder(k, F, poly, cuts, mats, h=.09, gap=.045, bolts=.07, bolt_in=.34, **kw):
    """plates on one flat face: the outline cut at the places cuts along a; mats: one paint per plate, None: left open, "gun": in the maps alone; returns the open ones' outlines"""
    offen = []
    for i, (x0, x1) in enumerate(zip(cuts, cuts[1:])):
        q = cut(poly, 0, x0, x1); m = mats[i % len(mats)]
        if len(q) < 3: continue
        if m is None: offen.append(q)
        else: armour(k, F, q, h=h, mat=m, gap=gap, bolts=bolts, bolt_in=bolt_in, **{**({"low": False} if m == "gun" else {}), **kw})
    return offen


def feld(k, F, a0, a1, b0, b1, mat="black", h=.012):
    """a face of its own at full sharpness, where details in the maps alone lie on a dark body"""
    f = k.fine; k.fine = 1.; face(k, [F(a0, b0, h), F(a1, b0, h), F(a1, b1, h), F(a0, b1, h)], F.n, mat); k.fine = f


def gitter(k, F, a0, a1, b0, b1, n=6, h=.09, frame="gun", mat="steel"):
    """the kit's slats, frame and all in the maps alone"""
    k.rect(F, a0, a1, b0, b1, .015, "hole", h0=-.02, wh=.004, low=False); rahmen(k, F, a0, a1, b0, b1, .15, h, frame, h0=-.02, low=False); p = (b1 - b0) / n
    for i in range(n): b = b0 + p * i; q = [F(a0, b + p * .06, h * .9), F(a1, b + p * .06, h * .9), F(a1, b + p * .68, h * .4), F(a0, b + p * .68, h * .4)]; k.loft([[v - F.n * .04 for v in q], q], mat, cap0=False, wh=min(.02, p * .12), low=False)
