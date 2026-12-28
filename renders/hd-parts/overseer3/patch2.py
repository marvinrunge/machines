p="renders/hd-parts/overseer3/fertig.py"; s=open(p,encoding="utf8").read()
a='for seg in ("thigh", "shin", "toe"):'; assert s.count(a)==1
s=s.replace(a,'''

def bolt(part, r, y0, y1, z):
    """A plain dark six-sided pin across the joint, on the pivot: the long step opens the knee and the ankle."""
    P = np.array(part["positions"]).reshape(-1, 3, 3); Nn = np.array(part["normals"]).reshape(-1, 3, 3)
    sign = np.sign((np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]) * Nn.mean(1)).sum())
    c = [(r * np.cos(t), z + r * np.sin(t)) for t in np.arange(6) * np.pi / 3]; tris = []
    q = lambda k, y: np.array([c[k % 6][0], y, c[k % 6][1]])
    for k in range(6):
        tris += [(q(k, y0), q(k + 1, y0), q(k + 1, y1)), (q(k, y0), q(k + 1, y1), q(k, y1))]
    for y in (y0, y1):
        tris += [(q(0, y), q(k, y), q(k + 1, y)) for k in range(1, 5)]
    mid = np.array([0, (y0 + y1) / 2, z])
    for t in tris:
        t = np.array(t); n = np.cross(t[1] - t[0], t[2] - t[0]); n /= np.linalg.norm(n)
        if n @ (t.mean(0) - mid) < 0:
            n = -n; t = t[::-1]
        if sign < 0:
            t = t[::-1]
        first = len(part["positions"]) // 3
        part["positions"] += [round(float(v), 5) for v in t.reshape(-1)]; part["normals"] += [round(float(v), 5) for v in n] * 3
        part["uvs"] += [.228, .725, .23, .725, .228, .727]; part["indices"] += [first, first + 1, first + 2]


bolt(at["l3_shin"]["parts"][0], .15, -.34, .30, -.08)
bolt(at["l3_toe"]["parts"][0], .10, -.17, .09, -.08)
'''+a)
open(p,"w",encoding="utf8",newline="\n").write(s)
