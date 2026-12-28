"""The walker's smooth shapes, numpy only (read by the models and by setzen.py): a Haut is a skin of level sections, at(v, th) with v 0..1 along the rows, th in degrees: 0 front, 90 outwards (+y), 180 behind."""
import numpy as np


def pchip(x, y, q):
    """a soft line through the points that never swings past them"""
    x, y, q = (np.asarray(a, float) for a in (x, y, q)); h = np.diff(x); d = np.diff(y) / h; m = np.zeros(len(x)); m[0], m[-1] = d[0], d[-1]
    for i in range(1, len(x) - 1):
        if d[i - 1] * d[i] > 0: a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; m[i] = (a + b) / (a / d[i - 1] + b / d[i])
    i = np.clip(np.searchsorted(x, q, "right") - 1, 0, len(h) - 1); t = (q - x[i]) / h[i]
    return y[i] * (1 + 2 * t) * (1 - t) ** 2 + h[i] * m[i] * t * (1 - t) ** 2 + y[i + 1] * t * t * (3 - 2 * t) + h[i] * m[i + 1] * t * t * (t - 1)


class Haut:
    def __init__(s, rows, e=2.2):
        """rows: (z, x of the middle, y of the middle, reach to the front, to the back, outwards, inwards)"""
        s.r = np.array(rows, float); d = np.sqrt((np.diff(s.r[:, [0, 3, 5]], axis=0) ** 2).sum(1)); s.v = np.r_[0, np.cumsum(d)] / d.sum(); s.e = e
        s._v = np.linspace(0, 1, 500); s._z = pchip(s.v, s.r[:, 0], s._v)
    def raw(s, v, th):
        v, th = np.broadcast_arrays(np.asarray(v, float), np.radians(np.asarray(th, float))); z, cx, cy, f, b, o, i = (pchip(s.v, s.r[:, k], np.clip(v, 0, 1)) for k in range(7)); c, q = np.cos(th), np.sin(th); r = (np.abs(c) ** s.e + np.abs(q) ** s.e) ** (-1 / s.e)
        return np.stack([cx + r * c * np.where(c > 0, f, b), cy + r * q * np.where(q > 0, o, i), z], -1)
    def nor(s, v, th):
        v = np.clip(v, .004, .996); th = np.asarray(th, float); a = s.raw(v + .003, th) - s.raw(v - .003, th); b = s.raw(v, th + 1.) - s.raw(v, th - 1.); n = np.cross(b, a) * (1 if s.r[-1, 0] > s.r[0, 0] else -1); return n / (np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9)
    def at(s, v, th): return s.raw(v, th), s.nor(v, th)
    def vz(s, z): up = 1 if s.r[-1, 0] > s.r[0, 0] else -1; return float(np.interp(z * up, s._z * up, s._v))
    def th(s, v, y):
        """the angle in front where the skin is y wide (rows whose middle lies on y 0)"""
        t = np.linspace(0, 90, 181); v = np.asarray(v, float); Y = s.raw(v[..., None], t)[..., 1].reshape(-1, 181); return np.array([np.interp(q, a, t) for q, a in zip(np.broadcast_to(y, v.shape).ravel(), Y)]).reshape(v.shape)


# the torso in the space of the node head: an upright egg, widest low down (vorlage-gross.png)
RUMPF = Haut([(1.8, -0.2, 0, 0.8, 0.8, 0.968, 0.968), (1.91, -0.24, 0, 1.18, 1.15, 1.474, 1.474), (2.14, -0.28, 0, 1.52, 1.42, 1.914, 1.914), (2.55, -0.32, 0, 1.72, 1.58, 2.178, 2.178), (3.15, -0.36, 0, 1.76, 1.62, 2.222, 2.222), (3.70, -.39, 0, 1.68, 1.57, 2.17, 2.17), (4.20, -.41, 0, 1.53, 1.45, 2.00, 2.00), (4.75, -.44, 0, 1.27, 1.23, 1.65, 1.65), (5.25, -.47, 0, 1.00, .99, 1.29, 1.29), (5.75, -.50, 0, .71, .72, .91, .91), (6.15, -.53, 0, .45, .47, .57, .57), (6.42, -.55, 0, .24, .26, .29, .29), (6.52, -.55, 0, .05, .05, .06, .06)], 2.25)
# the limbs, each in its own node's space (right side, y outwards)
OBERARM = Haut([(-.10, .02, .14, .34, .34, .40, .34), (-.50, .07, .25, .58, .55, .60, .46), (-.95, .15, .41, .69, .62, .70, .54), (-1.42, .25, .56, .62, .58, .62, .51), (-2.00, .38, .69, .47, .47, .47, .43), (-2.48, .485, .795, .385, .385, .385, .38), (-2.93, .56, .87, .375, .375, .375, .375)], 2.3)
UNTERARM = Haut([(-.08, 0, 0, .25, .25, .25, .25), (-.28, 0, .01, .28, .32, .32, .29), (-.55, .0, .05, .45, .51, .50, .43), (-.86, .01, .10, .53, .57, .57, .49), (-1.22, .02, .18, .48, .51, .51, .45), (-1.70, .03, .28, .36, .38, .37, .35), (-2.08, .04, .35, .29, .30, .30, .28), (-2.43, .05, .41, .25, .26, .26, .25)], 2.3)
SCHENKEL = Haut([(.80, 0, .0, .30, .32, .30, .24), (.66, 0, .0, .54, .56, .52, .42), (.05, -.03, .05, .74, .74, .68, .58), (-.80, -.12, .14, .82, .78, .78, .70), (-1.65, -.27, .25, .74, .70, .71, .67), (-2.32, -.37, .33, .56, .55, .55, .53)], 2.4)


def rahmen(h, v, th, lift=0.):
    """origin, along the round, up, outwards: a place on a skin"""
    p, n = (np.array(a, float) for a in h.at(v, th)); up = np.array([0, 0, 1.]) - n * n[2]; up /= np.linalg.norm(up); return p + n * lift, np.cross(up, n), up, n


# the cap over the shoulder, turning with the arm; the gripping hand: a curved blade of a palm outside, a thumb against it inside
KAPPE = Haut([(.70, -.02, .14, .10, .10, .10, .10), (.66, -.02, .14, .42, .42, .42, .34), (.46, -.02, .16, .67, .67, .64, .50), (.12, -.01, .18, .79, .79, .76, .50), (-.22, .02, .20, .84, .82, .82, .49), (-.48, .04, .22, .84, .80, .83, .47)], 2.7)
HAND = Haut([(-.02, 0, .03, .17, .17, .17, .17), (-.17, .0, .08, .28, .28, .18, .18), (-.38, .0, .17, .42, .42, .135, .135), (-.68, .0, .23, .46, .46, .12, .12), (-.93, .0, .21, .43, .43, .10, .10), (-1.05, .0, .17, .34, .34, .07, .07)], 3.2)
DAUMEN = Haut([(-.10, 0, -.02, .17, .17, .12, .12), (-.26, 0, -.20, .20, .20, .13, .13), (-.48, 0, -.33, .20, .20, .115, .115), (-.68, 0, -.30, .17, .17, .09, .09), (-.77, 0, -.26, .10, .10, .05, .05)], 2.8)


# where the loose warning triangles sit: node -> (origin, u, v, n)
DREIECKE = {"head": rahmen(RUMPF, RUMPF.vz(3.82), float(RUMPF.th(RUMPF.vz(3.82), 1.22)), .115), "r_thigh": rahmen(SCHENKEL, SCHENKEL.vz(-.80), 14., .095)}
