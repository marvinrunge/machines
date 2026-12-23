"""Templates for the drawings, written as a temporary built model: "rumpf" is the bare hull without tracks, skirts, eye box and launchers; "werfer" is one launcher alone, turned upright."""
import json, sys, numpy as np
C = "C:/Projekte/machines/classic/"; ID = "AGGRESSOR_4_BALLISTA_LR_MULTI_LAUNCHER2_X2"
m = json.load(open(C + f"remake/models/red/{ID}.json")); what = sys.argv[1]; N = m["rig"]["nodes"]
print("top-level parts", len(m["parts"]), "sprites", len(m["sprites"]), "tf", N[9]["transform"][:9], N[10]["transform"][:9])
W = [k for k, n in enumerate(N) if n["name"] == "mult2.cdf"]
for k in W:
    for p in N[k]["parts"]:
        P = np.array(p["positions"]).reshape(-1, 3); print(k, p.get("texture"), len(p["indices"]) // 3, P.min(0).round(2), P.max(0).round(2))
T = np.concatenate([np.array(p["positions"]).reshape(-1, 3)[p["indices"]].reshape(-1, 3, 3) for p in N[W[0]]["parts"] if "misshole" in str(p.get("texture"))])
g = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); print("front corners", np.unique(T.reshape(-1, 3).round(2), axis=0).tolist())
keep = [1] if what == "rumpf" else [W[0]]
at = np.array([0., 0., 3.])
for k, n in enumerate(N):
    n["spinners"] = []; n["sprites"] = []
    if k in keep:
        if what == "werfer":
            a = np.radians(float(sys.argv[2])); R = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]])
            for p in n["parts"]:
                for key in ("positions", "normals"): p[key] = (np.array(p[key]).reshape(-1, 3) @ R.T).round(5).ravel().tolist()
            for g in N:
                if g['name'] in ('l_gun', 'r_gun'): g['transform'][:9] = [1, 0, 0, 0, 1, 0, 0, 0, 1]
        continue
    n["parts"] = []
m["sprites"] = []; m["spinners"] = []
json.dump(m, open(C + f"built/models/red/{ID}.json", "w"))
