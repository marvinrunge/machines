"""Measures of Mine 5 that its pieces share. The tower is built with x = the node's y (front face at +x, the fans behind at -x), y = across, mirrored at the node's x = .78"""
import sys, json; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from teile_bergbau import *
M, SH = [[0, -1, 0], [1, 0, 0], [0, 0, 1]], (.78, 0, 0); Z0 = 4.09
ay = lambda z: 10.31 - .2316 * (z - Z0); am = lambda z: -12.70 + .2586 * (z - Z0); bc = lambda z: 12.695 - .13954 * (z - Z0)      # front face, rear face, side face at height z
w = lambda z: float(np.interp(z, (4.09, 11, 15, 20.2), (6.0, 5.6, 3.7, 2.7)))      # how far the dark corner recess reaches along each face
an = lambda z: ay(z) - w(z); bn = lambda z: bc(z) - w(z); ZK = 20.2
RP, NP, SP = V((4.12, 8.965, 30.82)), V((-7.08, 9.66, 25.82)), V((-13.64, 10.485, 40.0))      # ridge over the front, nape behind, the tip
VF = Frame((10.31, 0, Z0), (0, 1, 0), V((-.2316, 0, 1)).normalized(), (1, 0, 0)); fv = lambda z: (z - Z0) * 1.0265      # the front face
SF = lambda s: Frame((0, s * 12.695, Z0), (1, 0, 0), V((0, -s * .13954, 1)).normalized(), (0, s, 0)); sv = lambda z: (z - Z0) * 1.0097      # a side face
seg = lambda P: [(a, sv(z)) for a, z in P]


def kasten(k, F, prof, a0, a1, mat="red", **kw):
    """a body lying across a face: its outline (up the face, out of it) from a0 to a1"""
    k.loft([[F(a, v, h) for v, h in prof] for a in (a0, a1)], mat, **{"wh": .07, **kw})


def luefter(): return {n["name"]: np.array(n["transform"], float) for n in json.load(open("C:/Projekte/machines/classic/remake/models/red/MINE_5.json"))["rig"]["nodes"] if n["name"].startswith("fan")}
