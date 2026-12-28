import zlib, struct, numpy as np
def lesen(f):
    """an 8-bit PNG as floats 0..1, rows from the top"""
    d = open(f, "rb").read(); i = 8; z = b""
    while i < len(d):
        n, t = struct.unpack(">I4s", d[i:i + 8]); q = d[i + 8:i + 8 + n]; i += 12 + n
        if t == b"IHDR": w, h, _, ct = struct.unpack(">IIBB", q[:10]); c = {0: 1, 2: 3, 4: 2, 6: 4}[ct]
        elif t == b"IDAT": z += q
    r = np.frombuffer(zlib.decompress(z), np.uint8).reshape(h, 1 + w * c); o = np.zeros((h, w, c), np.uint8); up = np.zeros((w, c), np.uint8)
    for y in range(h):
        k = r[y, 0]; x = r[y, 1:].reshape(w, c)
        if k == 0: v = x
        elif k == 1: v = np.cumsum(x, 0, dtype=np.uint8)
        elif k == 2: v = x + up
        else:
            X = x.astype(int).tolist(); U = up.astype(int).tolist(); v = []; a = [0] * c; e = [0] * c
            for p, u in zip(X, U):
                if k == 3: a = [(p[j] + (a[j] + u[j] >> 1)) & 255 for j in range(c)]
                else:
                    b = []
                    for j in range(c):
                        A, B, C = a[j], u[j], e[j]; s = A + B - C; pa, pb, pc = abs(s - A), abs(s - B), abs(s - C); b.append((p[j] + (A if pa <= pb and pa <= pc else B if pb <= pc else C)) & 255)
                    a = b; e = u
                v.append(a)
            v = np.array(v, np.uint8)
        o[y] = v; up = v
    return o.astype(np.float32) / 255
