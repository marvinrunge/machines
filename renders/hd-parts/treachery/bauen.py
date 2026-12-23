"""The Commander 4 with launcher (left) and Treachery (right), red. `bauen.py copy`: everything but the right hand from
the finished one with two launchers. `bauen.py size`: the fitted weapon from the Overhauled box (its mesh is torn and
larger) onto the untouched original's."""
import json, sys
import numpy as np
C = "C:/Projekte/machines/classic/"; ID = "ADMINISTRATOR_4_COMMANDER_L_MULTI_LAUNCHER5_R_TREACHERY"
load = lambda p: json.load(open(C + p + ".json"))
gun = lambda m: next(k for k in m["rig"]["nodes"] if k["name"] == "r_gun")
if sys.argv[1] == "copy":
    m = load("remake/models/red/" + ID)
    two = load("built/models/red/ADMINISTRATOR_4_COMMANDER_LR_MULTI_LAUNCHER5_X2")
    N, T = m["rig"]["nodes"], two["rig"]["nodes"]
    for n in N:
        if n["name"] == "r_gun": continue
        s = [k for k in T if k["name"] == n["name"]][-1]
        assert s["transform"] == n["transform"], n["name"]
        n["parts"], n["spinners"] = s["parts"], []
    m["rig"]["flaps"] = []
    for i in two["rig"]["flaps"]:
        assert N[T[i]["parent"]]["name"] == T[T[i]["parent"]]["name"]
        m["rig"]["flaps"].append(len(N)); N.append(T[i])
    m["spinners"] = []
    P = two["meshy"]["pieces"]
    m["meshy"] = {"pieces": {**{k: dict(v, carried_from=two["id"]) for k, v in P.items() if k != "r_gun"},
                             "l_gun": dict(P["r_gun"], carried_from=two["id"], **{"shared with": []})}}
    if "upgrade" in two: m["upgrade"] = two["upgrade"]
else:
    m = load("built/models/red/" + ID)
    box = lambda g: (lambda a: (a.min(0), a.max(0)))(np.concatenate([np.array(p["positions"], float).reshape(-1, 3) for p in g["parts"]]))
    # the original's black muzzle frame (no picture, so fit_piece.py keeps it) stands in the new opening
    gun(m)["parts"] = [p for p in gun(m)["parts"] if p.get("maps")]
    # the arm's tip ended inside the block; in the hollow muzzle it would show: pulled back into the wall
    N = m["rig"]["nodes"]
    def M(v): q = np.eye(4); q[:3, 0], q[:3, 1], q[:3, 2], q[:3, 3] = v[0:3], v[3:6], v[6:9], v[9:12]; return q
    def world(i): p = N[i]["parent"]; return (world(p) if 0 <= p < len(N) and p != i else np.eye(4)) @ M(N[i]["transform"])
    g, b = (next(i for i, n in enumerate(N) if n["name"] == k) for k in ("r_gun", "body")); to = np.linalg.inv(world(g)) @ world(b)
    for p in N[b]["parts"]:
        a = np.array(p["positions"], float).reshape(-1, 3); l = (to @ np.c_[a, np.ones(len(a))].T).T
        far = (l[:, 1] > -.39) & (l[:, 0] > -.8) & (l[:, 0] < .8) & (abs(l[:, 2]) < .7)
        if far.any():
            l[far, 1] = -.39; a[far] = (np.linalg.inv(to) @ l[far].T).T[:, :3]
            p["positions"] = [round(float(v), 5) for v in a.ravel()]; print("arm tip pulled back:", int(far.sum()), "corners")
    (a0, a1), (b0, b1) = box(gun(m)), box(gun(load("models/red/" + ID)))
    k = (b1 - b0) / (a1 - a0)
    for p in gun(m)["parts"]:
        p["positions"] = [round(float(v), 5) for v in ((np.array(p["positions"], float).reshape(-1, 3) - a0) * k + b0).ravel()]
        n = np.array(p["normals"], float).reshape(-1, 3) / k; n /= np.linalg.norm(n, axis=1, keepdims=True)
        p["normals"] = [round(float(v), 4) for v in n.ravel()]
    print("scaled by", k.round(3), "original box", b0.round(3), b1.round(3), "keys", sorted({q for p in gun(m)["parts"] for q in p}))
json.dump(m, open(C + "built/models/red/" + ID + ".json", "w"), separators=(",", ":"))
