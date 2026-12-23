"""info.py [red|built]: nodes of the five Commander models with place, size, texture, triangles"""
import json, sys, numpy as np
R = "C:/Projekte/machines/classic/"; I = ["ADMINISTRATOR_4_COMMANDER_LR_MULTI_LAUNCHER5_X2", "ADMINISTRATOR_4_COMMANDER_L_MULTI_LAUNCHER5_R_SUPERCHARGE_SUPER", "ADMINISTRATOR_4_COMMANDER_L_MULTI_LAUNCHER5_R_TREACHERY",
     "ADMINISTRATOR_5_COMMANDER_LR_PULSE_CANNON_X2", "ADMINISTRATOR_5_COMMANDER_L_PULSE_CANNON_R_SUPERCHARGE_SUPER"]
D = {"orig": "remake/models/red/", "built": "built/models/red/", "hand": "../renders/hd-parts/probe-hand/"}[sys.argv[1]]
for i in I if len(sys.argv) < 3 else [I[int(sys.argv[2])]]:
    m = json.load(open(R + D + i + ".json", encoding="utf8")); N = m["rig"]["nodes"]; print("##", i, [k for k in m], [k for k in m["rig"]], "flaps", m["rig"].get("flaps"))
    for j, n in enumerate(N):
        P = [np.array(p["positions"]).reshape(-1, 3) for p in n["parts"]]; t = [round(float(v), 2) for v in (n.get("transform") or [])]
        if P: P = np.concatenate(P); b = P.min(0).round(2).tolist(), P.max(0).round(2).tolist()
        else: b = ""
        tx = {(((p.get("maps") or {}).get("albedo") or p.get("texture") or "") .split("/")[-2:][0]) for p in n["parts"]}
        print(j, n["name"], "^", n["parent"], t, b, sum(len(p["indices"]) // 3 for p in n["parts"]), tx or "", len(n.get("spinners") or []) or "")
