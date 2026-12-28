"""Puts the hand-built spider together: setzen.py [out.json]. The rig (nodes, pivots, mounts, eye, all clips) is the Tripo spider's own, untouched; only the meshes are new."""
import json, os, re, subprocess, sys, copy, numpy as np
R = "C:/Projekte/machines/"; H = R + "renders/hd-parts/"; C = R + "classic/"; S = R + ".claude/worktrees/spieltest/classic/built/models/red/GEO_LOCATOR_2_SPIDER_WIRED.json"
OUT = sys.argv[1] if len(sys.argv) > 1 else H + "probe-hand/GEO_LOCATOR_2_SPIDER_WIRED.json"
m = json.load(open(S, encoding="utf8")); bare = lambda: json.dumps([{k: v for k, v in m["rig"].items() if k != "nodes"}, [{k: v for k, v in n.items() if k != "parts"} for n in m["rig"]["nodes"]]]); before = bare()
O = json.load(open(C + "remake/models/red/GEO_LOCATOR_1.json")); p0 = next(p for n in O["rig"]["nodes"] for p in n["parts"] if p.get("normals")); t = np.array(p0["positions"], float).reshape(-1, 3, 3); WANT = np.sign((np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) * np.array(p0["normals"], float).reshape(-1, 3, 3).mean(1)).sum(1).mean())
src = open(H + "rad/einbau.py", encoding="utf8").read(); exec(src[src.index("def part("):src.index("F = np.array")])      # the kit's own way of writing a part
F = np.array([1, -1, 1.])


def piece(f, tex, glow=False, flip=False, scale=1., shift=(0, 0, 0)):
    z = np.load(H + f + ".npz"); P, K = z["p"].astype(float), z["n"].astype(float)
    if flip: P, K = P * F, K * F
    return part(P * scale + np.array(shift), K, z["uv"], tex, glow)


L = "l7-spinne-leg-hand"; T = "l7-spinne-hand"; B_ = "hand-spinne/bein/bau/"; U = "hand-spinne/rumpf/bau/"
for n in m["rig"]["nodes"]:
    a = n["name"]
    if a == "hips": n["parts"] = [piece(U + "hips", T, True)]
    elif a == "head": n["parts"] = [piece(U + "head", T, True), piece(U + "right", T, True), piece("hand-geo1/klinge/bau/rod", "geo-locator-1-blade-hand", flip=True, scale=.80, shift=(-.016, .10, .76))]
    elif re.fullmatch(r"[lr][123]_(thigh|shin|toe)", a): n["parts"] = [piece(B_ + a[3:], L)]
    elif a == "fplat":      # the Reaper 2's finished box and antennas; L-7's own eyes (the lit plate here, the round ones are sprites)
        lit = [p for p in n["parts"] if not p.get("maps")]; old = [[np.array(p["positions"]).reshape(-1, 3)] for p in n["parts"] if p.get("maps")]
        d = next(q for q in json.load(open(C + "built/models/red/AGGRESSOR_2_ASSASSIN_L_AUTO_CANNON.json"))["rig"]["nodes"] if q["name"] == "fplat"); new = [copy.deepcopy(p) for p in d["parts"] if p.get("maps")]
        s = np.ptp(old[0][0][:, 1]) / np.ptp(np.array(new[0]["positions"])[1::3])      # to the approved size
        for p in new: p["positions"] = [round(v * s, 5) for v in p["positions"]]
        n["parts"] = new + lit; print("box x", round(s, 3))
    else: assert not n["parts"], a
assert before == bare()
json.dump(m, open(OUT, "w"), separators=(",", ":")); r = subprocess.run([sys.executable, R + "tools/tripo-hd/flat_parts.py", OUT], capture_output=True, text=True); r.returncode and sys.exit(r.stderr[-600:])
c = {n["name"]: sum(len(p["indices"]) // 3 for p in n["parts"]) for n in m["rig"]["nodes"] if n["parts"]}; print("triangles", sum(c.values()), {k: v for k, v in c.items() if k[:2] not in ("l1", "l2", "l3", "r2", "r3")})
