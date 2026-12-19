"""A node's spinners in classic/built made solid: each becomes a fin of real geometry in the outline the original
drew, and the spinners go (2026-12-08, Reaper 3, user on its eye box's two antennas, flat triangles the game turns to
face the camera: "die Antennen brauchen noch ein Rework"; details are geometry, not paint).
    python fin_spinners.py <classic> <id> <node> <map folder, relative to classic> [--flip] [--original]
        [--armour u0,v0,u1,v1] [--metal u0,v0,u1,v1]
Each fin keeps the spinner's triangle, laid in the plane of its axis and the machine's side (the plane the original
showed from the front): a knife edge all round, a flat metal band along it, and from it a faceted ridge up to the
fin's middle on both faces; a six-sided collar holds it where it leaves the top of the node's mesh. All of it is one
part with the maps of the node's fitted part (albedo, orm, normal in the folder named): the faces take a plain piece
of armour, the band and collar a strip of metal edge (UV boxes below, set for the Reaper's eye box; another map needs
its own, --armour and --metal). With --original the faces take the original's own picture instead (user 2026-12-08:
"Form ja, Textur nein, mehr an das Original anpassen"): each corner of a fin its spinner's UV, laid from the box
those UVs span into the armour box, so a map holding the original's strip there (fplat/antenna/build_texture.py for
the Reaper) shows the antennas as they were. The spinners are read from the Overhauled export (classic/remake), so a
rerun finds them though the built export has none left. race_built.py swaps the albedo for the race's like any fitted part. --flip mirrors the fins sideways, if
they stand the wrong way round. Only the red export is changed; run race_built.py after it. A built export started
anew has the spinners again: run this after fit_piece.py once more."""
import json, math, os, sys

args = [a for i, a in enumerate(sys.argv[1:], 1)
        if not a.startswith("--") and sys.argv[i - 1] not in ("--armour", "--metal")]
classic, model_id, node_index, maps = args[0], args[1], int(args[2]), args[3]
flip = "--flip" in sys.argv
original = "--original" in sys.argv
box = lambda flag, default: (tuple(float(x) for x in sys.argv[sys.argv.index(flag) + 1].split(","))
                             if flag in sys.argv else default)
ARMOUR = box("--armour", (0.10, 0.715, 0.40, 0.785))   # u0, v0, u1, v1: plain red armour of the box's back plate
METAL = box("--metal", (0.4525, 0.70, 0.4555, 0.80))   # the dark metal edge beside it
EDGE = 0.006                          # half the thickness of the metal band (m)
RIDGE = 0.03                          # how far the ridge stands out of each face at the fin's middle (m)
COLLAR = (0.032, 0.05)                # radius and height of the collar (m)

path = os.path.join(classic, "built", "models", "red", model_id + ".json")
model = json.load(open(path))
node = model["rig"]["nodes"][node_index]
remake = json.load(open(os.path.join(classic, "remake", "models", "red", model_id + ".json")))
spinners = remake["rig"]["nodes"][node_index].get("spinners", [])
if not spinners:
    sys.exit(f"node {node['name']} has no spinners")
fitted = next(p for p in node["parts"] if p.get("maps") and not p.get("fins"))
top = max(fitted["positions"][2::3])  # where the fins leave the box


def add(a, b, s=1.0): return [a[k] + b[k] * s for k in range(3)]
def sub(a, b): return [a[k] - b[k] for k in range(3)]
def cross(a, b): return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
def norm(a):
    n = math.sqrt(sum(x * x for x in a)) or 1.0
    return [x / n for x in a]


positions, normals, uvs, indices = [], [], [], []


def tri(p, q, r, tp, tq, tr, outward):
    """One flat triangle, wound counter-clockwise about its normal (the convention of the fitted parts), the normal
    turned away from <outward>'s point."""
    n = norm(cross(sub(q, p), sub(r, p)))
    middle = [(p[k] + q[k] + r[k]) / 3 for k in range(3)]
    if sum(n[k] * (middle[k] - outward[k]) for k in range(3)) < 0:
        q, r, tq, tr, n = r, q, tr, tq, [-x for x in n]
    for v, t in ((p, tp), (q, tq), (r, tr)):
        indices.append(len(positions) // 3)
        positions.extend(round(x, 6) for x in v)
        normals.extend(round(x, 6) for x in n)
        uvs.extend(round(x, 6) for x in t)


reach = max(abs(c) for s in spinners for c in s["corners"][0::2])
all_u = [u for s in spinners for u in s.get("uvs", [])[0::2]] or [0, 1]
all_v = [v for s in spinners for v in s.get("uvs", [])[1::2]] or [0, 1]
lo_u, hi_u, lo_v, hi_v = min(all_u), max(all_u), min(all_v), max(all_v)
scale = (ARMOUR[2] - ARMOUR[0]) / (2 * reach)  # map units per metre, the same for every fin
for spinner in spinners:
    base, axis = spinner["base"], norm(spinner["axis"])
    side = norm(cross([1, 0, 0], axis))       # across: the machine's side, square to the axis
    if not flip:
        side = [-x for x in side]
    thick = norm(cross(axis, side))           # through the fin: forward
    c = spinner["corners"]
    outline = [(c[i], c[i + 1]) for i in range(0, len(c), 2)]
    at = lambda a, s, t=0.0: add(add(add(base, axis, a), side, s), thick, t)
    mid_a = sum(a for a, _ in outline) / len(outline)
    mid_s = sum(s for _, s in outline) / len(outline)
    middle = at(mid_a, mid_s)
    face_uv = lambda a, s: [ARMOUR[0] + (a + reach) * scale, (ARMOUR[1] + ARMOUR[3]) / 2 + s * scale]
    if original:  # each corner its spinner's own UV, the ridge their middle
        own = spinner["uvs"]
        su, sv = own[0::2], own[1::2]
        lay = lambda u, v: [ARMOUR[0] + (u - lo_u) / ((hi_u - lo_u) or 1) * (ARMOUR[2] - ARMOUR[0]),
                            ARMOUR[1] + (v - lo_v) / ((hi_v - lo_v) or 1) * (ARMOUR[3] - ARMOUR[1])]
        corner_uv = {outline[i]: lay(su[i], sv[i]) for i in range(len(outline))}
        middle_uv = lay(sum(su) / len(su), sum(sv) / len(sv))
        face_uv = lambda a, s: corner_uv.get((a, s), middle_uv)
    metal_uv = lambda a, k: [METAL[0] + k * (METAL[2] - METAL[0]), METAL[1] + (a + reach) / (2 * reach) * (METAL[3] - METAL[1])]
    for sign in (1, -1):
        ridge = at(mid_a, mid_s, sign * (EDGE + RIDGE))
        for i in range(len(outline)):
            (a0, s0), (a1, s1) = outline[i], outline[(i + 1) % len(outline)]
            tri(at(a0, s0, sign * EDGE), at(a1, s1, sign * EDGE), ridge,
                face_uv(a0, s0), face_uv(a1, s1), face_uv(mid_a, mid_s), middle)
    for i in range(len(outline)):  # the metal band round the edge
        (a0, s0), (a1, s1) = outline[i], outline[(i + 1) % len(outline)]
        p0, p1, q0, q1 = at(a0, s0, EDGE), at(a1, s1, EDGE), at(a0, s0, -EDGE), at(a1, s1, -EDGE)
        tri(p0, p1, q1, metal_uv(a0, 0), metal_uv(a1, 0), metal_uv(a1, 1), middle)
        tri(p0, q1, q0, metal_uv(a0, 0), metal_uv(a1, 1), metal_uv(a0, 1), middle)
    # The collar: round the fin where it crosses the top of the box, on its two edges from the lowest corner.
    low = min(range(len(outline)), key=lambda i: outline[i][0])
    a_top = sum(sub(add([0, 0, top], [0, 0, 0]), base)[k] * axis[k] for k in range(3))
    across = []
    for j in (1, 2):
        (a0, s0), (a1, s1) = outline[low], outline[(low + j) % len(outline)]
        f = min(max((a_top - a0) / ((a1 - a0) or 1), 0), 1)
        across.append(s0 + (s1 - s0) * f)
    centre = at(a_top, sum(across) / 2)
    radius, height = COLLAR
    ring = lambda h: [add(add(centre, axis, h), add([0, 0, 0], add([x * radius * math.cos(k * math.pi / 3) for x in side],
                      [x * radius * math.sin(k * math.pi / 3) for x in thick])), 1) for k in range(6)]
    below, above = ring(-0.015), ring(height)
    hub = add(centre, axis, height)
    inside = add(centre, axis, height / 2)
    for k in range(6):
        n = (k + 1) % 6
        tri(below[k], below[n], above[n], metal_uv(-reach, 0), metal_uv(-reach, 1), metal_uv(-reach + 0.1, 1), inside)
        tri(below[k], above[n], above[k], metal_uv(-reach, 0), metal_uv(-reach + 0.1, 1), metal_uv(-reach + 0.1, 0), inside)
        tri(above[k], above[n], hub, metal_uv(-reach + 0.1, 0), metal_uv(-reach + 0.1, 1), metal_uv(-reach + 0.15, 0.5), inside)

folder = maps.rstrip("/")
node["parts"] = [p for p in node["parts"] if not p.get("fins")] + [{
    "diffuse": [1, 1, 1, 1], "ambient": [1, 1, 1], "emissive": [0, 0, 0], "texture": "",
    "positions": positions, "normals": normals, "uvs": uvs, "indices": indices, "fins": True,
    "maps": {"albedo": f"{folder}/albedo.png", "orm": f"{folder}/orm.png", "normal": f"{folder}/normal.png"}}]
node["spinners"] = []
# The model's own copy of the spinners (in the machine's frame) goes too: the rig's are the ones drawn.
model["spinners"] = []
json.dump(model, open(path, "w"), separators=(",", ":"))
print(f"{node['name']}: {len(spinners)} fins, {len(indices) // 3} triangles; written {path}")
