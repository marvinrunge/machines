"""After fit_piece.py has laid the hand-built cannon (build_cannon.py) into the built export: every triangle that
fit_piece.py gave the frame's node but that is not one of the old frame's own triangles (its cage was cut by the
nearest old surface, and the ring at the block and the rib by the rails' tips lay nearer the frame) is moved into the
recoil node, so the whole cage and core slide back on a shot as the old core did. For both cannons (l_gun #3 into
#10, r_gun #4 into #9). Rewrites the export's rest-pose parts as fit_piece.py does.
    <blender's python> cage_to_recoil.py <classic> <id> [<frame>:<recoil> ...]   (default 3:10 4:9)"""
import json, os, sys
import numpy as np

args = sys.argv[1:]
classic, model_id = args[0], args[1]
pairs = [tuple(int(v) for v in a.split(":")) for a in args[2:]] or [(3, 10), (4, 9)]
path = os.path.join(classic, "built", "models", "red", model_id + ".json")
model = json.load(open(path))
remake = json.load(open(os.path.join(classic, "remake", "models", "red", model_id + ".json")))
nodes, rnodes = model["rig"]["nodes"], remake["rig"]["nodes"]


def matrix(v):
    m = np.eye(4)
    m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = v[0:3], v[3:6], v[6:9], v[9:12]
    return m


def worlds(ns):
    w = {}

    def of(i):
        if i not in w:
            p = ns[i]["parent"]
            w[i] = of(p) @ matrix(ns[i]["transform"]) if 0 <= p < len(ns) and p != i else matrix(ns[i]["transform"])
        return w[i]
    return of


of, rof = worlds(nodes), worlds(rnodes)


def moved(m, pts):
    return (m @ np.c_[pts, np.ones(len(pts))].T).T[:, :3]


def turn(m):
    return m[:3, :3] / np.linalg.norm(m[:3, :3], axis=0)


def new_part(i):
    found = [p for p in nodes[i]["parts"] if p.get("maps")]
    assert len(found) == 1, f"node {i}: {len(found)} new parts"
    return found[0]


for a, b in pairs:
    pa, pb = new_part(a), new_part(b)
    pos = np.array(pa["positions"], float).reshape(-1, 3, 3)
    world = moved(of(a), pos.reshape(-1, 3)).reshape(-1, 3, 3)
    old = np.concatenate([moved(rof(a), np.array(p["positions"], float).reshape(-1, 3)).reshape(-1, 3, 3)
                          for p in rnodes[a]["parts"]]).mean(1)
    far = np.sqrt(((world.mean(1)[:, None] - old[None]) ** 2).sum(2)).min(1)
    stray = far > 0.003
    if not stray.any():
        print(f"#{a}: nothing to move")
        continue
    nrm = np.array(pa["normals"], float).reshape(-1, 3, 3)
    uvs = np.array(pa["uvs"], float).reshape(-1, 3, 2)
    # into b's own space; the winding kept as it stands in the world (both nodes are turns of the same frame)
    local = moved(np.linalg.inv(of(b)), world[stray].reshape(-1, 3))
    n = (nrm[stray].reshape(-1, 3) @ turn(of(a)).T) @ turn(of(b))
    if np.linalg.det(of(a)[:3, :3]) * np.linalg.det(of(b)[:3, :3]) < 0:
        local, n, uv = local.reshape(-1, 3, 3)[:, ::-1].reshape(-1, 3), n.reshape(-1, 3, 3)[:, ::-1].reshape(-1, 3), uvs[stray][:, ::-1]
    else:
        uv = uvs[stray]
    keep = ~stray
    pa["positions"] = [round(float(v), 5) for v in pos[keep].reshape(-1)]
    pa["normals"] = [round(float(v), 4) for v in nrm[keep].reshape(-1)]
    pa["uvs"] = [round(float(v), 6) for v in uvs[keep].reshape(-1)]
    pa["indices"] = list(range(int(keep.sum()) * 3))
    pb["positions"] += [round(float(v), 5) for v in local.reshape(-1)]
    pb["normals"] += [round(float(v), 4) for v in n.reshape(-1)]
    pb["uvs"] += [round(float(v), 6) for v in uv.reshape(-1)]
    pb["indices"] = list(range(len(pb["positions"]) // 3))
    print(f"#{a} -> #{b}: {int(stray.sum())} triangles moved; #{a} keeps {int(keep.sum())}, #{b} has {len(pb['positions']) // 9}")

rest = []
for j, nd in enumerate(nodes):
    wj, tn = of(j), turn(of(j))
    for p in nd["parts"]:
        flat = dict(p)
        flat["positions"] = [round(float(v), 5) for v in moved(wj, np.array(p["positions"], float).reshape(-1, 3)).reshape(-1)]
        if p.get("normals"):
            nn = np.array(p["normals"], float).reshape(-1, 3) @ tn.T
            nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9)
            flat["normals"] = [round(float(v), 4) for v in nn.reshape(-1)]
        rest.append(flat)
model["parts"] = rest
json.dump(model, open(path, "w"), separators=(",", ":"))
print("written", path)
