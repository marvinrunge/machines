"""Where the original has its race emblems (flat plates of logo1_b, gnt2l1_b, bal4l1_b, cob2l1_b, trn2l1_b, ksymb_b) and how the
HD model's part lies there: writes classic/built/emblems.json, which the game reads to spray them into the paint
(EmblemPlaces.cs). A place: the part's node, the sign, its middle, the vectors across and up (their length is the sign's
half size) and the way it faces, all in the part's own metres as the models are written (x forward, y right, z up).
    stellen.py            write        stellen.py -n   only list"""
import json, glob, os, sys, numpy as np
SIGNS = {'logo1_b': 'wappen', 'gnt2l1_b': 'grunt', 'bal4l1_b': 'ballista', 'cob2l1_b': 'dozer', 'trn2l1_b': 'transport', 'ksymb_b': 'wirbel'}
HAND = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/von-hand.json')) if os.path.exists(os.path.dirname(os.path.abspath(__file__)) + '/von-hand.json') else {}

def sign(t): return SIGNS.get(os.path.basename(t).lower().split('.')[0])
def tris(q): v = np.array(q['positions'], float).reshape(-1, 3); return v[np.array(q['indices']).reshape(-1, 3)]

def quads(q):
    """The plates of a part: triangles joined that share two corners and a direction, as (middle, across, up, normal)."""
    v = np.array(q['positions'], float).reshape(-1, 3); u = np.array(q['uvs'], float).reshape(-1, 2); f = np.array(q['indices']).reshape(-1, 3)
    n0 = np.array(q['normals'], float).reshape(-1, 3)
    left = list(range(len(f)))
    while left:
        a = left.pop(0); group = [a]; pa = v[f[a]]; na = n0[f[a]].mean(0); na /= np.linalg.norm(na)
        for b in list(left):
            pb = v[f[b]]; nb = n0[f[b]].mean(0); nb /= np.linalg.norm(nb)
            if na @ nb > .98 and sum(np.linalg.norm(x - y) < 1e-3 for x in pa for y in pb) >= 2:
                group.append(b); left.remove(b)
        P = v[f[group]].reshape(-1, 3); U = u[f[group]].reshape(-1, 2)
        A = np.c_[U, np.ones(len(U))]; M = np.linalg.lstsq(A, P, rcond=None)[0]   # P = u*M0 + v*M1 + M2
        lo, hi = U.min(0), U.max(0); mid = (lo + hi) / 2
        # The whole picture, though a plate may show a little less of it; one that repeats it shows it once in its middle.
        cell = np.floor(mid) + .5 if (hi - lo).max() > .6 else mid
        yield cell @ M[:2] + M[2], M[0] / 2, M[1] / 2, na, (hi - lo)

def hits(o, d, T):
    a, e1, e2 = T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]
    p = np.cross(d, e2); det = (e1 * p).sum(1); ok = abs(det) > 1e-9; inv = np.where(ok, 1 / np.where(ok, det, 1), 0)
    s = o - a; q = np.cross(s, e1); uu = (s * p).sum(1) * inv; vv = (q @ d) * inv; t = (e2 * q).sum(1) * inv
    return t[ok & (uu >= 0) & (vv >= 0) & (uu + vv <= 1)]

out = {}; MIRRORED = []
for path in sorted(glob.glob('classic/built/models/red/*.json')):
    name = os.path.basename(path)[:-5]; src = f'classic/models/red/{name}.json'
    if not os.path.exists(src): continue
    old = json.load(open(src)); new = json.load(open(path))
    N = {n['name']: n for n in (new.get('rig') or {}).get('nodes', [])}
    for n in (old.get('rig') or {}).get('nodes', []):
        for q in n['parts']:
            if not (s := sign(q['texture'])): continue
            h = N.get(n['name'])
            if h is None: print(name, n['name'], s, 'NODE MISSING'); continue
            if any(sign(x['texture']) for x in h['parts']): print(name, n['name'], s, 'plate still there'); continue
            T = [tris(x) for x in h['parts'] if x['indices']]
            if not T: print(name, n['name'], s, 'EMPTY NODE'); continue
            T = np.concatenate(T); top = np.linalg.norm(np.ptp(T.reshape(-1, 3), axis=0))
            for c, a, b, w, span in quads(q):
                got = []
                for x in np.linspace(-.8, .8, 7):
                    for y in np.linspace(-.8, .8, 7):
                        o = c + a * x + b * y + w * top; t = hits(o, -w, T)
                        got.append(top - t.min() if len(t) else np.nan)
                g = np.array(got); size = np.linalg.norm(a) + np.linalg.norm(b)
                near = abs(g) < size * .8; m = np.median(g[near]) if near.any() else np.nan
                flat = (abs(g - m) < size * .12).mean() if near.any() else 0
                if min(span) < .5: print(name, n["name"], "a stripe, no sign"); continue
                if np.cross(a, -b) @ w > 0 and s != "wirbel": MIRRORED.append((name, n["name"], s)); a = -a  # so that the sign reads the same way round on both sides
                print(f'{name[:46]:46} {n["name"]:9} {s:9} size {size:.2f} span {span.round(2).tolist()} hit {near.mean():.2f} off {m:+.2f} flat {flat:.2f}')
                out.setdefault(name, []).append(dict(node=n['name'], sign=s, middle=(c + w * (0 if np.isnan(m) else m)).round(4).tolist(), across=a.round(4).tolist(), up=(-b).round(4).tolist(), out=w.round(4).tolist()))
# von-hand.json: places set by hand instead of a model's own, where the HD part has a grille now; each is moved onto the surface.
for name, places in HAND.items():
    N = {n['name']: n for n in json.load(open(f'classic/built/models/red/{name}.json'))['rig']['nodes']}
    for p in places:
        T = np.concatenate([tris(x) for x in N[p['node']]['parts'] if x['indices']]); w = np.array(p['out'], float); top = np.linalg.norm(np.ptp(T.reshape(-1, 3), axis=0))
        c = np.array(p['middle'], float); g = [top - h.min() for x in (-.7, 0, .7) for y in (-.7, 0, .7) if len(h := hits(c + x * np.array(p['across']) + y * np.array(p['up']) + w * top, -w, T))]
        p['middle'] = (c + w * np.median(g)).round(4).tolist(); print('by hand', name[:40], p['node'], np.round(g, 2).tolist())
    out[name] = places
if '-n' not in sys.argv: json.dump(out, open('classic/built/emblems.json', 'w', newline='\n'), indent=1)
print(len(out), "models; the most on one part", max(sum(p["node"] == q["node"] for q in v) for v in out.values() for p in v)); print(len(MIRRORED), "of", sum(map(len, out.values())), "one way round:", MIRRORED[:6])
