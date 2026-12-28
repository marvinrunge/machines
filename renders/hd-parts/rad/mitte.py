"""The eye box in the middle of the face it sits on (user 2026-12-23, the Commander 4 "Warlord": "da ist die Augenmaske nicht richtig mittig"; the original
has it 9 cm off, the Overseer 3 6 cm). Finds the plane that mirrors the carrying part onto itself best and moves box, eyes and the first person's view there.
  mitte.py [-w] <folder> [<id part>...]     without -w it only reports. Moves nothing below 2 cm or on a part that is not symmetric. Safe to repeat."""
import glob, json, os, subprocess, sys, numpy as np
a = sys.argv[1:]; write = "-w" in a; a = [x for x in a if x != "-w"]


def plane(P):
    P = np.unique(P.round(3), axis=0); best = (9, 0)
    S = P[:: len(P) // 250 + 1]
    m = (P[:, 1].min() + P[:, 1].max()) / 2
    for c in np.concatenate([np.arange(-.2, .2001, .004) + m, np.arange(-.2, .2001, .004)]):
        Q = S * [1, -1, 1] + [0, 2 * c, 0]; d = np.sqrt(((Q[:, None] - P[None]) ** 2).sum(-1).min(1)); best = min(best, (float(np.minimum(d, .1).mean()), float(c)))
    return best


for f in sorted(glob.glob(a[0] + "/*.json")):
    if a[1:] and not any(x in f for x in a[1:]): continue
    m = json.load(open(f)); N = (m.get("rig") or {}).get("nodes") or []; k = next((i for i, n in enumerate(N) if n["name"] == "fplat" and n["parts"]), None)
    if k is None: continue
    W = lambda i: (lambda T: T if N[i]["parent"] < 0 else T @ W(N[i]["parent"]))(np.vstack([np.c_[np.array(N[i]["transform"], float).reshape(4, 3), [0, 0, 0, 1]]]))
    at = lambda i, w: np.concatenate([np.c_[np.array(p["positions"], float).reshape(-1, 3), np.ones(len(p["positions"]) // 3)] for p in N[i]["parts"]]) @ w
    p = N[k]["parent"]
    while p >= 0 and not N[p]["parts"]: p = N[p]["parent"]
    box = at(k, W(k)); mid = (box[:, 1].min() + box[:, 1].max()) / 2; miss, c = plane(at(p, W(p))[:, :3]); d = c - mid
    move = write and abs(d) > .02 and miss < .02; print(f"{os.path.basename(f)[:-5]:<62}{N[p]['name']:>7}  off {d:+.3f}  mirror miss {miss:.3f}", "moved" if move else "")
    if not move: continue
    v = np.array([0, d, 0]) @ np.linalg.inv(W(k)[:3, :3])
    for q in N[k]["parts"]: q["positions"] = (np.array(q["positions"], float).reshape(-1, 3) + v).round(5).ravel().tolist()
    for s in N[k]["sprites"]: s["centre"] = (np.array(s["centre"], float) + v).round(6).tolist()
    if m["rig"].get("eye"): m["rig"]["eye"][1] = round(m["rig"]["eye"][1] + d, 6)
    json.dump(m, open(f, "w"), separators=(",", ":")); subprocess.run([sys.executable, "C:/Projekte/machines/tools/tripo-hd/flat_parts.py", f], check=True, stdout=subprocess.DEVNULL)
