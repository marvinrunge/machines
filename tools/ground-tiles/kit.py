"""The painter's kit: a tile is built like a small relief (plates, bolts, pipes, grilles) and then worn by finish().

Everything is measured in the original's pixels, 128 to a tile's side, whatever size is written, so a layout reads off the
old picture directly; heights are in the same measure. Every shape wraps round at the tile's edges. One height field drives
all four maps: the normals are its slopes, dirt gathers where it is low, paint wears where it stands out."""
import numpy as np

U = 128.0


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def box(X, Y, x0, y0, x1, y1, r=0.):
    """signed distance to a rectangle with round corners, below zero inside"""
    r = min(r, (x1 - x0) / 2, (y1 - y0) / 2)
    qx = np.abs(X - (x0 + x1) / 2) - (x1 - x0) / 2 + r
    qy = np.abs(Y - (y0 + y1) / 2) - (y1 - y0) / 2 + r
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r


def ellipse(X, Y, cx, cy, rx, ry):
    d = np.hypot((X - cx) / rx, (Y - cy) / ry)
    g = np.hypot((X - cx) / rx ** 2, (Y - cy) / ry ** 2) / np.maximum(d, 1e-4)
    return (d - 1) / np.maximum(g, 1e-4)


def polygon(X, Y, P):
    P = np.asarray(P, np.float32)
    d = np.full(X.shape, 1e9, np.float32)
    inside = np.zeros(X.shape, bool)
    for (ax, ay), (bx, by) in zip(P, np.roll(P, -1, 0)):
        ex, ey = bx - ax, by - ay
        t = np.clip(((X - ax) * ex + (Y - ay) * ey) / max(ex * ex + ey * ey, 1e-9), 0, 1)
        d = np.minimum(d, (X - ax - ex * t) ** 2 + (Y - ay - ey * t) ** 2)
        if by != ay:
            inside ^= ((ay > Y) != (by > Y)) & (X < (bx - ax) * (Y - ay) / (by - ay) + ax)
    d = np.sqrt(d)
    return np.where(inside, -d, d)


def segment(X, Y, ax, ay, bx, by):
    """distance to a line, and how far along it (0..1)"""
    ex, ey = bx - ax, by - ay
    t = np.clip(((X - ax) * ex + (Y - ay) * ey) / max(ex * ex + ey * ey, 1e-9), 0, 1)
    return np.hypot(X - ax - ex * t, Y - ay - ey * t), t


class Mat:
    """a surface: its colour with a dark and a light end, how metallic and rough it is, and what shows where its paint is gone"""

    def __init__(self, base, dark=None, light=None, metal=0., rough=.6, paint=0., under=(.50, .49, .48), wear=1., dirt=1., vary=1.):
        b = np.array(base, np.float32)
        self.base = b
        self.dark = b * .62 if dark is None else np.array(dark, np.float32)
        self.light = np.clip(b * 1.28 + .02, 0, 1) if light is None else np.array(light, np.float32)
        self.under = np.array(under, np.float32)
        self.num = np.array([metal, rough, paint, wear, dirt, vary], np.float32)


MATS = {
    "joint": Mat((.075, .070, .065), metal=0, rough=.92, wear=0, dirt=0, vary=.4),
    "black": Mat((.020, .020, .022), metal=0, rough=.95, wear=0, dirt=0, vary=.3),
    "steel": Mat((.455, .490, .490), (.300, .330, .335), (.600, .635, .630), metal=.80, rough=.42),
    "bolt": Mat((.420, .430, .425), (.240, .240, .235), (.600, .610, .600), metal=.85, rough=.38, dirt=.8),
    "gun": Mat((.235, .235, .250), (.130, .128, .138), (.350, .352, .372), metal=.75, rough=.40),
    "yellow": Mat((.800, .600, .070), (.520, .360, .045), (.900, .720, .150), metal=0, rough=.50, paint=1),
    "stripe": Mat((.050, .050, .058), (.030, .030, .034), (.105, .105, .110), metal=0, rough=.52, paint=1),
}


class Tile:
    def __init__(self, size=1024, seed=0, floor="joint", z=0., **mats):
        self.out = size
        self.S = size * 2
        self.k = self.S / U
        self.seed = seed
        self.rng = np.random.default_rng(seed + 1000)
        self.M = {**MATS, **mats}
        self.names = list(self.M)
        S = self.S
        self.h = np.full((S, S), z, np.float32)
        self.id = np.full((S, S), self.names.index(floor), np.int16)
        self.tone = np.zeros((S, S), np.float32)       # every piece a little lighter or darker by itself
        self.cover = None                              # moss, laid over by finish()
        self.tint = []                                 # washes of colour: (mask, colour, amount)
        self.alpha = None                              # what is cut out (0), for pictures with holes
        self.veil = []                                 # what sinks into darkness: (mask, colour)
        self.glow = []                                 # lamps: (mask, colour)

    # ---- noise that wraps
    def noise(self, fx, fy=None, seed=0, oct=4, gain=.55):
        """gradient noise, fx by fy cells to the tile, about -1..1"""
        fy = fy or fx
        S = self.S
        o = np.zeros((S, S), np.float32)
        am, tot = 1., 0.
        for q in range(oct):
            nx, ny = int(fx * 2 ** q), int(fy * 2 ** q)
            if max(nx, ny) > S // 2:
                break
            r = np.random.default_rng([nx, ny, seed + q * 101, self.seed])
            a = r.random((ny, nx)) * 2 * np.pi
            gx, gy = np.cos(a).astype(np.float32), np.sin(a).astype(np.float32)
            x = (np.arange(S, dtype=np.float32) + .5) * nx / S
            y = (np.arange(S, dtype=np.float32) + .5) * ny / S
            xi, yi = x.astype(int), y.astype(int)
            xf, yf = (x - xi)[None], (y - yi)[:, None]
            u = xf * xf * xf * (xf * (xf * 6 - 15) + 10)
            v = yf * yf * yf * (yf * (yf * 6 - 15) + 10)
            x1, y1 = (xi + 1) % nx, (yi + 1) % ny

            def corner(iy, ix, dx, dy):
                return gx[iy][:, ix] * dx + gy[iy][:, ix] * dy
            o += am * lerp(lerp(corner(yi, xi, xf, yf), corner(yi, x1, xf - 1, yf), u), lerp(corner(y1, xi, xf, yf - 1), corner(y1, x1, xf - 1, yf - 1), u), v)
            tot += am * am
            am *= gain
        return o / np.sqrt(tot) * 1.9

    def even(self, n):
        """a noise spread evenly over 0..1, so that a share is a share"""
        q = np.percentile(n[::7, ::7], np.arange(0, 101, 4))
        return np.interp(n, q, np.linspace(0, 1, 26)).astype(np.float32)

    def cells(self, f, seed=0, jitter=.9, fy=None):
        """round cells (Worley): the distance to the nearest middle and to the border, in cells, and a number for each cell"""
        fy = fy or f
        S = self.S
        r = np.random.default_rng([f, fy, seed, self.seed])
        px = (.5 + (r.random((fy, f)) - .5) * jitter).astype(np.float32)
        py = (.5 + (r.random((fy, f)) - .5) * jitter).astype(np.float32)
        num = r.random((fy, f)).astype(np.float32)
        x = (np.arange(S, dtype=np.float32) + .5) * f / S
        y = (np.arange(S, dtype=np.float32) + .5) * fy / S
        xi, yi = x.astype(int), y.astype(int)
        xf, yf = (x - xi)[None], (y - yi)[:, None]
        f1 = np.full((S, S), 9, np.float32)
        f2 = f1.copy()
        who = np.zeros((S, S), np.float32)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                iy, ix = (yi + dy) % fy, (xi + dx) % f
                d = np.hypot(px[iy][:, ix] + dx - xf, py[iy][:, ix] + dy - yf)
                near = d < f1
                f2 = np.where(near, f1, np.minimum(f2, d))
                f1 = np.where(near, d, f1)
                who = np.where(near, num[iy][:, ix], who)
        return f1, (f2 - f1) * .5, who

    def blur(self, a, r):
        """a soft blur of radius r (in units), wrapping"""
        fy = np.fft.fftfreq(self.S)[:, None]
        fx = np.fft.rfftfreq(self.S)[None]
        s = r * self.k
        return np.fft.irfft2(np.fft.rfft2(a) * np.exp(-2 * (np.pi * s) ** 2 * (fx * fx + fy * fy)), a.shape).astype(np.float32)

    # ---- shapes
    def window(self, x0, y0, x1, y1):
        k, S = self.k, self.S
        a, b = int(np.floor(x0 * k)) - 2, int(np.ceil(x1 * k)) + 2
        c, d = int(np.floor(y0 * k)) - 2, int(np.ceil(y1 * k)) + 2
        if b - a > S:
            a, b = (0, S) if (x0 >= -.5 and x1 <= U + .5) or (x0 <= 0 and x1 >= U) else (a, a + S)
        if d - c > S:
            c, d = (0, S) if (y0 >= -.5 and y1 <= U + .5) or (y0 <= 0 and y1 >= U) else (c, c + S)
        X, Y = np.meshgrid((np.arange(a, b, dtype=np.float32) + .5) / k, (np.arange(c, d, dtype=np.float32) + .5) / k)
        return np.ix_(np.arange(c, d) % S, np.arange(a, b) % S), X, Y

    def everywhere(self):
        c = (np.arange(self.S, dtype=np.float32) + .5) / self.k
        return np.meshgrid(c, c)

    def put(self, w, d, height, mat=None, tone=0.):
        """lays a shape (its signed distance d) with a height of its own over what is there"""
        a = np.clip(.5 - d * self.k, 0, 1)
        self.h[w] = lerp(self.h[w], height, a)
        on = a > .5
        if mat is not None:
            i = self.id[w]
            i[on] = self.names.index(mat)
            self.id[w] = i
        t = self.tone[w]
        t[on] = tone[on] if np.ndim(tone) else tone
        self.tone[w] = t
        return on

    @staticmethod
    def bevel(d, width, depth):
        t = np.clip(-d / width, 0, 1)
        return -depth * (1 - np.sqrt(1 - (1 - t) ** 2))

    def plate(self, x0, y0, x1, y1, mat="steel", z=1., gap=.30, bev=.55, deep=.45, r=.5, tone=None, tilt=0.):
        """a plate whose joints run along the given lines"""
        w, X, Y = self.window(x0, y0, x1, y1)
        d = box(X, Y, x0 + gap, y0 + gap, x1 - gap, y1 - gap, r)
        q = self.rng.normal(size=3)
        tone = np.clip(q[0], -1.6, 1.6) * .22 if tone is None else tone
        self.put(w, d, z + self.bevel(d, bev, deep) + tilt * (q[1] * (X - x0) / (x1 - x0) + q[2] * (Y - y0) / (y1 - y0)), mat, tone)

    def shape(self, P, mat="steel", z=1., bev=.5, deep=.4, tone=0., grow=0.):
        """a plate of any outline"""
        P = np.asarray(P, float)
        a, b = P.min(0) - grow, P.max(0) + grow
        w, X, Y = self.window(a[0], a[1], b[0], b[1])
        d = polygon(X, Y, P) - grow
        self.put(w, d, z + self.bevel(d, bev, deep), mat, tone)

    def disc(self, cx, cy, rx, ry=None, mat="steel", z=1., bev=.5, deep=.4, dome=0., tone=0.):
        ry = ry or rx
        w, X, Y = self.window(cx - rx, cy - ry, cx + rx, cy + ry)
        d = ellipse(X, Y, cx, cy, rx, ry)
        q = np.clip(1 - ((X - cx) / rx) ** 2 - ((Y - cy) / ry) ** 2, 0, 1)
        self.put(w, d, z + self.bevel(d, bev, deep) + dome * np.sqrt(q), mat, tone)

    def ring(self, cx, cy, r0, r1, mat="steel", z=1., tube=0., bev=.5, deep=.4, tone=0., arc=None):
        w, X, Y = self.window(cx - r1, cy - r1, cx + r1, cy + r1)
        R = np.hypot(X - cx, Y - cy)
        m, half = (r0 + r1) / 2, (r1 - r0) / 2
        d = np.abs(R - m) - half
        if arc:
            d = np.where((np.degrees(np.arctan2(Y - cy, X - cx)) - arc[0]) % 360 < arc[1] - arc[0], d, 9)
        self.put(w, d, z + self.bevel(d, bev, deep) + tube * np.sqrt(np.clip(1 - ((R - m) / half) ** 2, 0, 1)), mat, tone)

    def bolt(self, x, y, r=1., mat="bolt", kind="dome"):
        """a bolt's head standing in a shallow, dirty ring"""
        w, X, Y = self.window(x - r * 1.9, y - r * 1.9, x + r * 1.9, y + r * 1.9)
        R = np.hypot(X - x, Y - y)
        base = float(np.median(self.h[w]))
        self.h[w] -= .22 * r * (1 - ss(r * 1.05, r * 1.75, R))
        a = self.rng.random() * 6.28
        if kind == "hex":
            t = (np.arctan2(Y - y, X - x) - a + np.pi / 6) % (np.pi / 3) - np.pi / 6
            d = np.maximum(R * np.cos(t) - r * .90, R - r)
            hh = base + .55 * r + self.bevel(d, .28 * r, .30 * r)
        else:
            d = R - r
            hh = base - .05 * r + .62 * r * np.sqrt(np.clip(1 - (R / r) ** 2 * .96, 0, 1))
            if kind == "slot":
                hh -= .30 * r * (1 - ss(.10 * r, .22 * r, np.abs((X - x) * np.cos(a) + (Y - y) * np.sin(a))))
        self.put(w, d, hh, mat, self.rng.normal() * .3)

    def bolts(self, x0, y0, x1, y1, n, r=1., **k):
        for t in np.linspace(0, 1, n):
            self.bolt(lerp(x0, x1, t), lerp(y0, y1, t), r, **k)

    def around(self, x0, y0, x1, y1, nx, ny, inset=2.4, r=1., **k):
        """bolts along a plate's rim: nx along the top and bottom, ny down the sides"""
        a, b, c, d = x0 + inset, y0 + inset, x1 - inset, y1 - inset
        for i in range(nx):
            x = lerp(a, c, i / (nx - 1))
            self.bolt(x, b, r, **k)
            self.bolt(x, d, r, **k)
        for i in range(1, ny - 1):
            y = lerp(b, d, i / (ny - 1))
            self.bolt(a, y, r, **k)
            self.bolt(c, y, r, **k)

    def pipe(self, ax, ay, bx, by, r, mat="steel", z=0., flat=.75, tone=0., rings=0., bands=(), r2=None):
        """a pipe from a to b: rings are its welds, this far apart; bands are collars at the given shares of its length"""
        r2 = r if r2 is None else r2
        R = max(r, r2) * 1.18 + .4
        w, X, Y = self.window(min(ax, bx) - R, min(ay, by) - R, max(ax, bx) + R, max(ay, by) + R)
        L = np.hypot(bx - ax, by - ay)
        ux, uy = (bx - ax) / L, (by - ay) / L
        s = (X - ax) * ux + (Y - ay) * uy
        q = -(X - ax) * uy + (Y - ay) * ux
        rr = lerp(r, r2, np.clip(s / L, 0, 1))
        d = np.maximum(np.abs(q) - rr, np.maximum(-s, s - L))
        round_ = .75 * np.clip(np.abs(q) / rr, 0, 1) ** 3 * (r > .8)      # its flanks see less of the sky
        hh = z + flat * np.sqrt(np.clip(rr ** 2 - q ** 2 * .985, 0, None))
        if rings:
            t = np.abs((s / rings + .5) % 1 - .5) * rings
            hh = hh + .16 * (1 - ss(.12, .42, t)) - .10 * (ss(.35, .5, t) - ss(.5, .8, t))
        self.put(w, d, hh, mat, tone - round_)
        for t in bands:
            c, half = t * L, min(1.1, r * .3 + .3)
            Rb = r * 1.12 + .15
            e = np.abs(s - c) - half
            self.put(w, np.maximum(np.abs(q) - Rb, e), z + flat * np.sqrt(np.clip(Rb ** 2 - q ** 2 * .985, 0, None)) + self.bevel(e, .25, .2), mat, tone + .15 - round_)

    def bend(self, cx, cy, R, r, a0, a1, mat="steel", z=0., flat=.75, tone=0., rings=0.):
        """a pipe's elbow round (cx, cy) from angle a0 to a1 (degrees, clockwise on the picture)"""
        O = R + r + .5
        w, X, Y = self.window(cx - O, cy - O, cx + O, cy + O)
        q = np.hypot(X - cx, Y - cy) - R
        t = (np.degrees(np.arctan2(Y - cy, X - cx)) - a0) % 360
        d = np.where(t < a1 - a0, np.abs(q) - r, 9)
        hh = z + flat * np.sqrt(np.clip(r ** 2 - q ** 2 * .985, 0, None))
        if rings:
            e = np.abs((np.radians(t) * R / rings + .5) % 1 - .5) * rings
            hh = hh + .14 * (1 - ss(.12, .42, e))
        self.put(w, d, hh, mat, tone - .75 * np.clip(np.abs(q) / r, 0, 1) ** 3)

    def groove(self, ax, ay, bx, by, wide=.3, deep=.35, mat=None, soft=.35):
        w, X, Y = self.window(min(ax, bx) - 2, min(ay, by) - 2, max(ax, bx) + 2, max(ay, by) + 2)
        d, _ = segment(X, Y, ax, ay, bx, by)
        self.h[w] -= deep * (1 - ss(wide * .5, wide * .5 + soft, d))
        if mat:
            i = self.id[w]
            i[d < wide * .5] = self.names.index(mat)
            self.id[w] = i

    def stripes(self, x0, y0, x1, y1, period, slope=1., phase=0., duty=.5, a="yellow", b="stripe", where=None, along=None):
        """hazard stripes painted on whatever lies in the rectangle, counted along its longer side (slope: how far they lean)"""
        w, X, Y = self.window(x0, y0, x1, y1)
        if along is not None:
            t = along(X, Y)
        elif y1 - y0 >= x1 - x0:
            t = Y + (X - x0) * slope
        else:
            t = X + (Y - y0) * slope
        t = t / period + phase
        on = np.maximum(np.maximum(x0 - X, X - x1), np.maximum(y0 - Y, Y - y1)) < 0
        if where is not None:
            on &= where(X, Y)
        i = self.id[w]
        i[on] = self.names.index(b)
        i[on & (t % 1 < duty)] = self.names.index(a)
        self.id[w] = i

    def recolour(self, on, mat, frm=None):
        if frm:
            on = on & np.isin(self.id, [self.names.index(q) for q in ([frm] if isinstance(frm, str) else frm)])
        self.id[on] = self.names.index(mat)

    def moss(self, density, seed=0, high=1.1, colours=None, size=1.):
        """cushions of moss where density (0..1) says; finish() lays them over the worn plates"""
        self.cover = (np.clip(density, 0, 1).astype(np.float32), seed, high, colours, size)

    # ---- wear
    def finish(self, wear=1., dirt=1., rust=.25, run=0., scratch=1., cloud=1., grain=1., dents=1., dust=0., edge=1.,
               dirt_colour=(.105, .085, .062), rust_colour=(.300, .165, .080), dust_colour=(.42, .40, .34)):
        h, N, E = self.h, self.noise, self.even
        num = np.stack([self.M[n].num for n in self.names])[self.id]
        metal, rough, paint, wearing, soil, vary = [num[..., q] for q in range(6)]
        base, dark, light, under = [np.stack([getattr(self.M[n], f) for n in self.names])[self.id] for f in ("base", "dark", "light", "under")]
        near, mid, far = self.blur(h, .45), self.blur(h, 1.5), self.blur(h, 5.)
        low = np.clip(ss(.03, .55, mid - h) * .8 + ss(.02, .30, near - h) * .5, 0, 1)      # down in a joint, or beside something
        shade = ss(0., 2.2, far - h)                                                         # lying deep
        out = h - near
        high = ss(.02, .20, out) * (1 - .8 * ss(.40, .95, out))                              # an edge that stands out (not a whole thing's outline against the depth)
        n1, n2, n3, n4 = E(N(3, seed=1, oct=5)), E(N(11, seed=2, oct=4)), E(N(37, seed=3, oct=4)), E(N(120, seed=4, oct=3))
        blotch = E(N(6, seed=5, oct=5, gain=.62))
        # the tone wanders over each piece
        t = vary * (cloud * (.62 * (n1 - .5) + .46 * (blotch - .5)) + .34 * (n2 - .5) + .22 * (n3 - .5) + .10 * (n4 - .5) + self.tone)
        a = np.clip(t, -1, 1)[..., None]
        col = np.where(a > 0, base + (light - base) * a, base + (dark - base) * -a)
        for mask, colour, amount in self.tint:
            m = np.clip(mask * amount, 0, 1)[..., None]
            col = col * (1 - m) + np.array(colour, np.float32) * m * (.72 + .34 * n2 + .22 * n3)[..., None]
            metal = metal * (1 - .6 * m[..., 0])

        def mix(m, c, amount=1.):
            nonlocal col
            m = np.clip(m * amount, 0, 1)[..., None]
            col = col * (1 - m) + np.asarray(c, np.float32) * m
        dc, rc = np.array(dirt_colour, np.float32), np.array(rust_colour, np.float32)
        solid = (wearing > 0) * 1.
        # rust blooms from joints and bolts
        near_low = self.blur(low, 1.6)
        bloom = ss(.62, .93, .55 * blotch + .45 * n2 + .55 * ss(.05, .5, near_low) - .10) * solid * (1 - paint * .5)
        mix(bloom * (.55 + .45 * n3), rc * (.75 + .6 * n3[..., None]), rust)
        rough = rough + .30 * bloom * rust
        metal = metal * (1 - bloom * min(1, rust * 1.1))
        # dirt: dense in the joints, thinning out over the plates, in smears and specks
        film = ss(.35, .95, .50 * blotch + .35 * n2 + .48 * near_low) * .32 + ss(.80, .99, E(N(9, seed=7, oct=5, gain=.7))) * .28 + ss(.90, 1., n3) * .22
        muck = np.clip(low * (.62 + .5 * n2) + ss(.02, .5, near_low) * ss(.25, .8, .6 * n2 + .4 * n3) * .55 + film, 0, 1) * soil
        mix(muck, dc * (.8 + .5 * n3[..., None]), .72 * dirt)
        rough = rough + .26 * muck * dirt
        metal = metal * (1 - .75 * np.clip(muck * dirt, 0, 1))
        if run:
            m = ss(.70, .97, E(N(46, 2, seed=11, oct=3))) * ss(.35, .8, E(N(7, 4, seed=12, oct=3))) * solid
            mix(m, dc * .9, .55 * run)
            rough = rough + .15 * m * run
            m = ss(.86, .99, E(N(70, 3, seed=13, oct=2))) * ss(.5, .85, E(N(6, 5, seed=14, oct=3))) * solid
            mix(m, rc, .5 * run * (.3 + rust))
        if dust:
            m = ss(.35, .95, .6 * n1 + .4 * n2) * (1 - shade) * solid
            mix(m, dust_colour, dust)
            rough = rough + .2 * m * dust
            metal = metal * (1 - m * dust * .8)
        # edges: paint is chipped to the metal with a dark rim, bare metal is rubbed bright
        ragged = ss(.05, .4, high)
        F = (high * (.55 + .85 * (E(N(8, seed=21)) - .5)) + ragged * (.30 * (n2 - .5) + .34 * (n3 - .5) + .12 * (n4 - .5))) * wear * wearing
        chip = ss(.40, .46, F) * paint
        rim = ss(.27, .39, F) * paint * (1 - chip)
        speck = .55 * E(N(22, seed=23, oct=4, gain=.7)) + .45 * n4 + .06 * ss(0., .5, near_low) + .16 * (ss(.35, .95, E(N(5, seed=24, oct=3))) - .62)      # in clusters
        some = paint * (wear > 0) * wearing
        flake = ss(.905 - .03 * wear, .925 - .03 * wear, speck) * some
        halo = ss(.865 - .03 * wear, .90 - .03 * wear, speck) * some * (1 - flake)
        mix(np.maximum(rim, halo * .8), col * .55 + dc * .10, .75)
        gone = np.clip(chip + flake, 0, 1)
        mix(gone, under * (.70 + .5 * n3[..., None]), .94)
        rub = ss(.22, .55, F) * (1 - paint)
        mix(rub, np.clip(light * 1.12 + .03, 0, 1) * (.80 + .35 * n3[..., None]), .62 * edge)
        metal = lerp(metal, .85, gone * .9)
        rough = lerp(rough, .42 + .15 * n3, gone) - .10 * rub * edge
        # scratches: short, in families, and a few long ones
        scr = np.zeros_like(h)
        for i in range(int(150 * scratch)):
            x, y = self.rng.random(2) * U
            ang = self.rng.normal(.6, .5) if i % 3 else self.rng.random() * 3.14
            L = self.rng.gamma(2., 3.2) + .8 if i % 11 else self.rng.uniform(14, 30)
            bow = self.rng.normal() * .10 * L
            dx, dy = np.cos(ang) * L / 2, np.sin(ang) * L / 2
            o = abs(bow) + .4
            w, X, Y = self.window(x - abs(dx) - o, y - abs(dy) - o, x + abs(dx) + o, y + abs(dy) + o)
            s = ((X - x) * dx + (Y - y) * dy) / (dx * dx + dy * dy)
            q = (-(X - x) * dy + (Y - y) * dx) / (L / 2) - bow * (1 - s * s)
            wd = self.rng.uniform(.035, .085)
            scr[w] = np.maximum(scr[w], self.rng.uniform(.25, .9) * (1 - ss(wd * .6, wd * 1.6, np.abs(q))) * np.clip((1 - np.abs(s)) * 4, 0, 1))
        scr *= solid * ss(.25, .6, n2) * (1 - low)
        mix(scr * paint, col * .5 + under * .5, .7)
        mix(scr * (1 - paint), light * 1.1, .55)
        rough = rough - .06 * scr
        # deep places are full of soot and get little light from anywhere; soft, no shadow of any lamp
        mix(shade, (.030, .027, .025), .55)
        near_wall = ss(.10, 1.5, self.blur(h, 2.8) - h)      # the soot that gathers beside whatever stands up, wider than the joint itself
        col = col * (1 - .28 * low[..., None]) * (1 - .40 * (near_wall * (1 - .6 * shade))[..., None])
        rough = rough + .14 * (n1 - .5) + .10 * (n3 - .5) + .10 * (n2 - .5)
        # the surface itself: dents, a cast grain, chips a little lower than the paint, dirt that fills
        hh = (h + dents * (.10 * N(7, seed=31, oct=3) + .035 * N(24, seed=32, oct=3)) * solid
              + grain * (.014 * N(150, seed=33, oct=2) + .020 * bloom * rust * N(90, seed=34, oct=2)) - .055 * gone - .035 * scr + .05 * muck * n3 * solid)
        if self.cover is not None:
            dens, seed, tall, colours, size = self.cover
            c = np.array(colours or ((.105, .125, .055), (.170, .230, .070), (.300, .390, .110), (.480, .500, .130)), np.float32)
            frond = E(1 - np.abs(N(21, seed=seed + 49, oct=3, gain=.6)))      # strands that curl over one another, gaps between them
            field = np.minimum(dens, .72) + .40 * (frond - .5) + .40 * (E(N(9, seed=seed + 41, oct=5, gain=.66)) - .5) + .34 * (E(N(40, seed=seed + 42, oct=3, gain=.7)) - .5)
            some = ss(0., .06, dens)
            m, thin = ss(.49, .54, field) * some, ss(.30, .46, field) * some
            (d1, _, w1), (d2, _, w2), (d3, _, w3) = self.cells(int(46 / size), seed + 1), self.cells(int(118 / size), seed + 2), self.cells(int(300 / size), seed + 3)
            cushion, tuft, leaf = [np.sqrt(np.clip(1 - d ** 2 * 1.55, 0, 1)) for d in (d1, d2, d3)]
            body = ss(.47, .75, field)
            up = tall * (.35 + .65 * body) * (.55 + .9 * frond) * (.22 + .40 * cushion + .26 * tuft + .16 * leaf)
            v = .40 * cushion * (.55 + .9 * w1) + .28 * tuft * (.4 + 1.1 * w2) + .20 * leaf * (.4 + 1.2 * w3) + .30 * (n1 - .5) + .26 * (n2 - .5) + .62 * (frond - .5)
            v = np.clip(v * (.45 + .62 * body) + .16 * (n3 - .5), 0, .999) * (len(c) - 1)
            i = v.astype(int)
            f = (v - i)[..., None]
            green = c[i] * (1 - f) + c[i + 1] * f
            ochre = .6 * (ss(.90, .97, .6 * w1 + .4 * E(N(5, seed=seed + 47))) * tuft)[..., None]
            green = green * (1 - ochre) + np.array((.52, .40, .11), np.float32) * ochre
            mix(thin * (1 - m), (dc * .55 + np.array((.030, .045, .012), np.float32)) * (.6 + .9 * n4[..., None]), .86)
            hh = hh + .16 * thin * (n4 + n3 - .6)
            rough = lerp(lerp(rough, .9, thin * .8), .93 + .05 * w2, m)
            metal = metal * (1 - thin * .85) * (1 - m)
            col = col * (1 - m[..., None]) + green * m[..., None]
            hh = lerp(hh, np.maximum(self.blur(h, 1.2), h - .4) + up, m)
        for mask, colour in self.veil:
            m = np.clip(mask, 0, 1)
            col = col * (1 - m[..., None]) + np.asarray(colour, np.float32) * m[..., None]
            rough = lerp(rough, .9, m)
            metal = metal * (1 - m)
        for mask, colour in self.glow:
            m = np.clip(mask, 0, 1)
            col = col * (1 - m[..., None]) + np.asarray(colour, np.float32) * m[..., None]
            rough = lerp(rough, .35, m)
            metal = metal * (1 - m)
            hh = lerp(hh, h, m)      # behind glass or out in space there is nothing to be rough
        self.col, self.rough, self.metal, self.hh = np.clip(col, .004, .97), np.clip(rough, .16, 1), np.clip(metal, 0, 1), hh
        return self

    def maps(self, target=None, reach=.35, strength=1.):
        """albedo, normal, roughness and metal at the written size; target: the average colour to come to, as far as reach allows"""
        def half(a):
            return a.reshape((self.out, 2, self.out, 2, -1)).mean((1, 3)).reshape((self.out, self.out) + a.shape[2:])
        lin = half(self.col ** 2.2)
        if target is not None:
            # its brightness, and half of what its hue is off
            m, to = np.maximum(lin.mean((0, 1)), 1e-4), np.asarray(target, np.float32) ** 2.2
            g = to.sum() / m.sum()
            lin = lin * np.clip(g * (to / m / g) ** .5, (1 - reach) ** 2.2, (1 + reach) ** 2.2)
        col = np.clip(lin, 0, .95) ** (1 / 2.2)
        if self.alpha is not None:
            col = np.concatenate([col, half(self.alpha)[..., None]], -1)
        h = self.hh * self.k * strength
        dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2
        dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2
        s = np.hypot(dx, dy)
        f = np.where(s > 1.1, (1.1 + .9 * np.tanh((s - 1.1) / .9)) / np.maximum(s, 1e-6), 1)      # no steeper than about 63 degrees
        n = np.stack([-dx * f, dy * f, np.ones_like(dx)], -1)
        n = half(n / np.linalg.norm(n, axis=-1, keepdims=True))
        n /= np.linalg.norm(n, axis=-1, keepdims=True)
        return col.astype(np.float32), (n * .5 + .5).astype(np.float32), half(self.rough), half(self.metal)
