"""HD tread belts on a machine's Overhauled track shape: each track's belt (node *_trx) is laid anew along the outline
of the Overhauled belt in side view (its convex hull, resampled), between its two side plates, with the tread links'
tile (classic/meshy/textures/tread) as meshy_rig.py's belts() lays it on the Meshy tracks: the same thickness, margin
and link pitch as shares of the track's height, a whole number of tiles round, running backwards along the bottom as
the machine drives forwards. The side plates (*_trs) get the Overhauled parts back (the old shape; its paint can be
made anew with export_overhauled.py / compose_overhauled.py). The rig's repeats per metre follow. The rest-pose parts
are rebuilt; rerun race_built.py after it.
With <round> (metres, e.g. 0.1) every bend edge of the track (the six corners of the side plates' outline) becomes three:
the corner is cut <round> back along both edges and a point halfway round the curve between is added; the plates are
rebuilt on that outline (fanned from their bulging middle, paint mapped as before) and the belt runs along it.
<step> (metres, 0.03) is how finely the straight runs are cut; they are flat, so 0.3 looks the same with far fewer
triangles (the Grunt 3's belts: 592 instead of 4,416).
    python belt_overhauled.py <classic> <id> [round] [step]"""
import json, os, sys
import numpy as np

classic, model_id = sys.argv[1:3]
ROUND = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
BELT_THICKNESS, BELT_MARGIN, BELT_PITCH, TREAD_LINKS = 0.08, 0.012, 0.16, 4  # as meshy_rig.py
TREAD_MAPS = {k: f"meshy/textures/tread/{k}.png" for k in ("albedo", "normal", "orm")}
STEP = float(sys.argv[4]) if len(sys.argv) > 4 else 0.03  # resampling of the outline, metres
INSET = 0.004  # the belt's sides stand this far inside the side plates, so they do not flicker against them

path = os.path.join(classic, "built", "models", "red", model_id + ".json")
model = json.load(open(path))
source = json.load(open(os.path.join(classic, "remake", "models", "red", model_id + ".json")))
nodes = model["rig"]["nodes"]
snodes = {n["name"]: n for n in source["rig"]["nodes"]}


def hull2d(points):
    pts = sorted(set(map(tuple, np.round(points, 5))))
    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return np.array(lower[:-1] + upper[:-1])  # counter-clockwise


def rounded(rim, d):
    """A counter-clockwise outline with each corner cut <d> back along both edges and the curve's midpoint added
    (a quadratic Bezier at 0, 1/2, 1): three points, so one bend edge becomes three."""
    out = []
    n = len(rim)
    for i in range(n):
        p, a, b = rim[i], rim[i - 1], rim[(i + 1) % n]
        da = min(d, np.linalg.norm(a - p) * 0.45)
        db = min(d, np.linalg.norm(b - p) * 0.45)
        s0 = p + (a - p) / np.linalg.norm(a - p) * da
        s2 = p + (b - p) / np.linalg.norm(b - p) * db
        out += [s0, 0.25 * s0 + 0.5 * p + 0.25 * s2, s2]
    return np.array(out)


def ccw(points):
    centre = points.mean(0)
    return points[np.argsort(np.arctan2(points[:, 1] - centre[1], points[:, 0] - centre[0]))]


def new_plates(parts, d):
    """The Overhauled side plates (a fan from a bulging middle to a hexagonal rim, two per track) on a rounded rim;
    each new corner takes the paint of the old triangle it lies in, by that triangle's own planar mapping."""
    part = json.loads(json.dumps(parts[0]))
    P = np.concatenate([np.array(q["positions"]).reshape(-1, 3) for q in parts])
    U = np.concatenate([np.array(q["uvs"]).reshape(-1, 2) for q in parts])
    tris_p, tris_u = P.reshape(-1, 3, 3), U.reshape(-1, 3, 2)
    ys = np.unique(np.round(P[:, 1], 3))
    positions, normals, uvs, outline = [], [], [], None
    for rim_y, apex_y in ((ys[1], ys[0]), (ys[-2], ys[-1])):
        rim = ccw(np.unique(np.round(P[np.abs(P[:, 1] - rim_y) < 2e-3][:, [0, 2]], 4), axis=0))
        apex = P[np.abs(P[:, 1] - apex_y) < 2e-3][0]
        new = rounded(rim, d)
        outline = new if outline is None else outline
        own = [t for t in range(len(tris_p)) if np.abs(tris_p[t, :, 1] - apex_y).min() < 2e-3]

        def paint(q):
            # The old triangle (seen in x, z) that holds q, else the nearest; its own affine map (x, z, 1) -> uv.
            best, err = None, None
            for t in own:
                A = np.c_[tris_p[t][:, [0, 2]], np.ones(3)]
                w = np.linalg.solve(A.T, np.r_[q, 1])
                e = -min(w.min(), 0)
                if best is None or e < err:
                    best, err = (w, t), e
            w, t = best
            return w @ tris_u[t]

        for i in range(len(new)):
            a, b = new[i], new[(i + 1) % len(new)]
            corners = [apex, np.array([a[0], rim_y, a[1]]), np.array([b[0], rim_y, b[1]])]
            ua = [paint(np.array([apex[0], apex[2]])), paint(a), paint(b)]
            n = np.cross(corners[1] - corners[0], corners[2] - corners[0])
            if n[1] * (apex_y - rim_y) < 0:  # facing out of the track, away from its middle
                corners, ua, n = [corners[0], corners[2], corners[1]], [ua[0], ua[2], ua[1]], -n
            n /= np.linalg.norm(n)
            for c, uv in zip(corners, ua):
                positions += [round(float(v), 5) for v in c]
                normals += [round(float(v), 4) for v in n]
                uvs += [round(float(v), 6) for v in uv]
    part["positions"], part["normals"], part["uvs"] = positions, normals, uvs
    part["indices"] = list(range(len(positions) // 3))
    part.pop("ao", None)
    return part, outline


rates, report = [], []
belts = []
for name in [n["name"] for n in nodes if n["name"].endswith("_trx")]:
    trx = next(n for n in nodes if n["name"] == name)
    trs = next(n for n in nodes if n["name"] == name.replace("trx", "trs"))
    old = np.concatenate([np.array(p["positions"]).reshape(-1, 3) for p in snodes[name]["parts"]])
    plates = np.concatenate([np.array(p["positions"]).reshape(-1, 3) for p in snodes[trs["name"]]["parts"]])
    outline = hull2d(old[:, [0, 2]])
    plate_part = None
    if ROUND > 0:
        plate_part, outline = new_plates(snodes[trs["name"]]["parts"], ROUND)
    height = old[:, 2].max() - old[:, 2].min()
    thickness, margin = BELT_THICKNESS * height, BELT_MARGIN * height
    # The side plates' flat rims: the two y the plates stand at (their middles bulge further out).
    ys = np.unique(np.round(plates[:, 1], 3))
    y0, y1 = ys[1] + INSET, ys[-2] - INSET
    # Every corner of the outline kept, the straight runs cut into pieces of about STEP; at each corner the normal is
    # the mean of the run before and after, along a run the run's own, so bends shade softly and runs stay flat.
    seg = np.r_[outline, outline[:1]]
    lengths = np.linalg.norm(np.diff(seg, axis=0), axis=1)
    total = lengths.sum()
    samples, normals, starts = [], [], []
    for i in range(len(outline)):
        a, b = seg[i], seg[i + 1]
        tangent = (b - a) / lengths[i]
        run_normal = np.array([tangent[1], -tangent[0]])  # outward for a counter-clockwise loop
        pieces = max(1, int(round(lengths[i] / STEP)))
        starts.append(len(samples))
        for k in range(pieces):
            samples.append(a + (b - a) * k / pieces)
            normals.append(run_normal)
    samples, normals = np.array(samples), np.array(normals)
    corner_normals = [(normals[k - 1] + normals[k]) for k in starts]
    for k, mean in zip(starts, corner_normals):
        normals[k] = mean / np.linalg.norm(mean)
    belts.append((trx, trs, samples, normals, total, thickness, margin, height, y0, y1, plate_part))

pitch = BELT_PITCH * np.mean([b[7] for b in belts])
first = belts[0][4]
for trx, trs, samples, normals, total, thickness, margin, height, y0, y1, plate_part in belts:
    tiles = max(1, round(total * max(1, round(first / (pitch * TREAD_LINKS))) / first))
    # Backwards along the bottom as the machine drives forwards: clockwise seen from -y (x right, z up), i.e. the
    # loop's area in (x, z) negative, as meshy_rig.py turns it.
    area = (samples[:, 0] * np.roll(samples[:, 1], -1) - np.roll(samples[:, 0], -1) * samples[:, 1]).sum()
    if area > 0:
        samples, normals = samples[::-1], normals[::-1]
    count = len(samples)
    arcs = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[samples, samples[:1]], axis=0), axis=1))]
    vs = tiles * arcs / arcs[-1]
    rates.append(tiles / arcs[-1])
    outer = samples + normals * margin
    inner = samples + normals * (margin - thickness)
    part = {"texture": "", "diffuse": [1, 1, 1, 1], "ambient": [1, 1, 1], "emissive": [0, 0, 0],
            "positions": [], "normals": [], "uvs": [], "maps": dict(TREAD_MAPS)}

    def v3(p, y):
        return [p[0], y, p[1]]

    def quad(corners):
        for c in (0, 1, 2, 0, 2, 3):
            point, normal, uv = corners[c]
            part["positions"] += [round(float(x), 5) for x in point]
            part["normals"] += [round(float(x), 4) for x in normal]
            part["uvs"] += [round(float(uv[0]), 5), round(float(uv[1]), 5)]

    for i in range(count):
        j = (i + 1) % count
        a, b = vs[i], vs[i + 1]
        ni, nj = v3(normals[i], 0), v3(normals[j], 0)
        mi, mj = [-x for x in ni], [-x for x in nj]
        quad([(v3(outer[i], y0), ni, (0, a)), (v3(outer[j], y0), nj, (0, b)), (v3(outer[j], y1), nj, (0.5, b)), (v3(outer[i], y1), ni, (0.5, a))])
        quad([(v3(inner[i], y1), mi, (0.75, a)), (v3(inner[j], y1), mj, (0.75, b)), (v3(inner[j], y0), mj, (1, b)), (v3(inner[i], y0), mi, (1, a))])
        for y, normal in ((y0, [0, -1, 0]), (y1, [0, 1, 0])):
            quad([(v3(outer[i], y), normal, (0.5, a)), (v3(outer[j], y), normal, (0.5, b)), (v3(inner[j], y), normal, (0.75, b)), (v3(inner[i], y), normal, (0.75, a))])
    part["indices"] = list(range(len(part["positions"]) // 3))
    trx["parts"] = [part]
    trs["parts"] = [plate_part] if plate_part else json.loads(json.dumps(snodes[trs["name"]]["parts"]))
    report.append(f"{trx['name']}: {arcs[-1]:.2f} m round, {tiles * TREAD_LINKS} links, {y1 - y0:.2f} m wide, "
                  f"{thickness:.3f} m thick; {trs['name']}: Overhauled plates back"
                  + (f", rounded {ROUND} m ({len(plate_part['positions']) // 9} triangles)" if plate_part else ""))
model["rig"]["tracks"]["repeatsPerMeter"] = round(-sum(rates) / len(rates), 4)
print("\n".join(report), "\nrepeats per metre", model["rig"]["tracks"]["repeatsPerMeter"])


def matrix(v):
    m = np.eye(4)
    m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = v[0:3], v[3:6], v[6:9], v[9:12]
    return m


world = {}


def of(i):
    if i not in world:
        p = nodes[i]["parent"]
        world[i] = (of(p) @ matrix(nodes[i]["transform"])) if 0 <= p < len(nodes) and p != i else matrix(nodes[i]["transform"])
    return world[i]


rest = []
for j, nd in enumerate(nodes):
    wj = of(j)
    tn = wj[:3, :3] / np.linalg.norm(wj[:3, :3], axis=0)
    for p in nd["parts"]:
        moved = dict(p)
        q = np.array(p["positions"]).reshape(-1, 3)
        moved["positions"] = [round(float(v), 5) for v in (wj @ np.c_[q, np.ones(len(q))].T).T[:, :3].reshape(-1)]
        if p.get("normals"):
            n = np.array(p["normals"]).reshape(-1, 3) @ tn.T
            n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
            moved["normals"] = [round(float(v), 4) for v in n.reshape(-1)]
        rest.append(moved)
model["parts"] = rest
model.setdefault("meshy", {})["belts"] = "HD belts on the Overhauled track outline (belt_overhauled.py)"
json.dump(model, open(path, "w"), separators=(",", ":"))
print("written", path)
