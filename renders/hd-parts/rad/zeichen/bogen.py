"""Cuts the original's race emblems out of their plates and lays them on one sheet, classic/built/emblems.png: a row for each
sign (wappen grunt ballista dozer transport wirbel), a column for each race (Red Blue Green Yellow); see-through around them,
the colour bled outwards so that the edges carry no halo. The game sprays them into the paint (LackShader).
    bogen.py [preview.png]"""
import sys, zlib, struct, numpy as np

N = 512
W = (1, 1, 1)
D = 'classic/hd/models/texture4/'


def png(f):
    b = open(f, 'rb').read(); o = 8; d = b''
    while o < len(b):
        n, t = struct.unpack('>I4s', b[o:o + 8]); c = b[o + 8:o + 8 + n]; o += 12 + n
        if t == b'IHDR': w, h, bd, ct = struct.unpack('>IIBB', c[:10])
        if t == b'IDAT': d += c
    k = {2: 3, 6: 4}[ct]; r = np.frombuffer(zlib.decompress(d), np.uint8).reshape(h, w * k + 1); out = np.zeros((h, w * k), int); prev = [0] * (w * k)
    for y in range(h):
        f, cur = r[y, 0], r[y, 1:].tolist()
        for i in range(w * k):
            a = cur[i - k] if i >= k else 0; c = prev[i - k] if i >= k else 0; u = prev[i]
            if f == 0: q = 0
            elif f == 1: q = a
            elif f == 2: q = u
            elif f == 3: q = (a + u) // 2
            else:
                e = a + u - c; pa, pb, pc = abs(e - a), abs(e - u), abs(e - c); q = a if pa <= pb and pa <= pc else u if pb <= pc else c
            cur[i] = (cur[i] + q) & 255
        out[y] = cur; prev = cur
    return out.reshape(h, w, k)[..., :3] / 255.


def save(f, a):
    a = (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8); h, w, k = a.shape
    raw = np.c_[np.zeros((h, 1), np.uint8), a.reshape(h, -1)].tobytes()
    ch = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    open(f, 'wb').write(b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, {3: 2, 4: 6}[k], 0, 0, 0)) + ch(b'IDAT', zlib.compress(raw, 6)) + ch(b'IEND', b''))


def scale(a, n):
    h, w = a.shape[:2]; y = np.clip((np.arange(n) + .5) * h / n - .5, 0, h - 1); x = np.clip((np.arange(n) + .5) * w / n - .5, 0, w - 1)
    y0 = np.minimum(y.astype(int), h - 2); x0 = np.minimum(x.astype(int), w - 2); fy = y - y0; fx = x - x0
    fy = fy.reshape(-1, *[1] * (a.ndim - 1)); fx = fx.reshape(1, -1, *[1] * (a.ndim - 2))
    g = lambda p, q: a[p][:, q]
    return (g(y0, x0) * (1 - fx) + g(y0, x0 + 1) * fx) * (1 - fy) + (g(y0 + 1, x0) * (1 - fx) + g(y0 + 1, x0 + 1) * fx) * fy


def blur(a, r):
    k = np.exp(-.5 * (np.arange(-3 * r, 3 * r + 1) / r) ** 2); k /= k.sum()
    for ax in (0, 1):
        p = [(0, 0)] * a.ndim; p[ax] = (3 * r, 3 * r); q = np.pad(a, p, 'edge'); n = a.shape[ax]
        a = sum(w * np.take(q, np.arange(i, i + n), ax) for i, w in enumerate(k))
    return a


def grow(m):
    p = np.pad(m, 1); return m | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]


def flood(ok, seed):
    m = seed & ok
    while True:
        n = grow(m) & ok
        if (n == m).all(): return m
        m = n


def pieces(m, share):
    """Without the pieces smaller than a share of the picture."""
    left = m.copy(); out = np.zeros_like(m)
    while left.any():
        s = np.zeros_like(m); s[np.unravel_index(left.argmax(), m.shape)] = True
        p = flood(left, s); left &= ~p
        if p.mean() > share: out |= p
    return out


def near(a, c, t): return np.sqrt(((a - np.array(c)) ** 2).sum(-1)) < t


def symbol(a, how):
    """The part of a plate that is the sign."""
    h, w = a.shape[:2]; lum = a.mean(-1); sat = a.max(-1) - a.min(-1)
    kind, *args = how
    if kind == 'white':  # without the plate's frame, its outer share args[2]
        m = (lum > args[0]) & (sat < args[1]); e = max(1, int(h * args[2])); m[:e] = m[-e:] = False; m[:, :e] = m[:, -e:] = False
        return m
    m = np.zeros((h, w), bool)
    for c, t in args[0]: m |= near(a, c, t)
    if kind == 'keep': return m
    # flood: everything that the colours of the ground do not reach from the border
    r = max(2, int(h * args[1])); m[:r] = m[-r:] = True; m[:, :r] = m[:, -r:] = True
    edge = np.zeros((h, w), bool); edge[[0, -1]] = True; edge[:, [0, -1]] = True
    return ~flood(m, edge)


HOW = {
    'logo': [('flood', [((.55, .02, .02), .3), (W, .33)], .03), ('flood', [((.36, .37, .56), .22), (W, .12)], .03),
             ('flood', [((.04, .24, .03), .22), (W, .25)], .03), ('flood', [((.8, .6, .05), .42), ((.95, .05, .02), .5), ((.5, .3, .02), .35)], .03)],
    'gnt2l': [('flood', [((.65, .02, .02), .42)], .06), ('white', .6, .3, .05), ('white', .55, .3, .1),
              ('flood', [((.95, .8, .1), .45), ((.75, .6, .05), .4), ((.5, .4, .1), .3)], .06)],
    'bal4l': [('flood', [((.5, .03, .03), .35)], .1), ('keep', [((.1, .5, .15), .33), ((.95, .8, .9), .33)]), ('white', .6, .2, .27),
              ('flood', [((.65, .52, .12), .3), ((.45, .4, .2), .25), ((.65, .65, .65), .3)], .03)],
    'cob2l': [('flood', [((.95, .02, .02), .45)], .02), ('keep', [((1, 1, .1), .5)]), ('white', .6, .25, .01), ('flood', [((.7, .52, .02), .3)], .03)],
    'trn2l': [('flood', [((.65, .05, .05), .3), ((.8, .4, .4), .35)], .06), ('keep', [((.12, .5, .5), .22), ((.95, .85, .9), .33)]), ('white', .55, .3, .03),
              ('flood', [((.45, .45, .45), .3), ((.65, .65, .7), .28)], .06)],
}
SHARE = {('logo', 1): .02, ('bal4l', 1): .012, ('trn2l', 1): .02}

if __name__ == '__main__':
    rows = []
    for name in ('logo', 'gnt2l', 'bal4l', 'cob2l', 'trn2l', 'ksymb'):
        row = []
        for r in range(4):
            a = png(D + (f'{name}{r + 1}_b.png' if name != 'ksymb' else 'ksymb_b.png'))
            m = a.max(-1) > .6 if name == 'ksymb' else pieces(symbol(a, HOW[name][r]), SHARE.get((name, r), .004))
            if (name, r) == ('logo', 1):  # its white outline runs into the white ground: the two blades complete each other
                m = ~grow(~m); m = grow(pieces(m, .02)); x = np.arange(m.shape[1]); m |= m[:, np.clip(int(2 * .493 * m.shape[1]) - x, 0, m.shape[1] - 1)]
                m &= ~near(a, (.36, .37, .56), .2)
                g = (a.mean(-1) < .85) & (a.max(-1) - a.min(-1) < .12) & m
                for _ in range(3): g = grow(g)
                m = pieces(m & g, .02)
            m = ~pieces(~m, .001)  # holes no bigger than a speck are closed
            # The edge is drawn anew, smooth, at the sheet's own size.
            A = np.clip((blur(scale(m.astype(float), N), 9 if a.shape[0] < 100 else 4) - .5) * 6 + .5, 0, 1)
            c, k = a * m[..., None], m.astype(float)
            for _ in range(14):
                C, K = blur(c, 1), blur(k, 1)
                c = np.where(m[..., None], a, np.where(K[..., None] > 1e-4, C / np.maximum(K, 1e-4)[..., None], 0)); k = np.maximum(m, (K > 1e-3).astype(float))
            A[:10] = A[-10:] = 0; A[:, :10] = A[:, -10:] = 0  # keeps the neighbours out of the smaller mip levels
            row.append(np.dstack([scale(c, N), A]))
        rows.append(np.concatenate(row, 1))
    sheet = np.concatenate(rows, 0); save('classic/built/emblems.png', sheet); print(sheet.shape)
    if len(sys.argv) > 1:
        coat = [(.61, .18, .16), (.18, .26, .44), (.13, .27, .07), (.75, .6, .17)]
        s = sheet[::2, ::2]; bg = np.concatenate([np.full((s.shape[0], N // 2, 3), c) for c in coat], 1); al = s[..., 3:]
        save(sys.argv[1], s[..., :3] * al + bg * (1 - al))
