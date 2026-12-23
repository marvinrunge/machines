"""boxes of the weapons a slot takes, in the axes of their mounts, and how low their undersides stand under the mount's own origin"""
import json, numpy as np
Z = "C:/Projekte/machines/renders/hd-parts/probe-hand/"
W = {"HEAVY_BOLTER1": "AGGRESSOR_3_GRUNT_LR_HEAVY_BOLTER1_X2", "PLASMA_CANNON1": "AGGRESSOR_3_KNIGHT_LR_PLASMA_CANNON1_X2", "MULTI_LAUNCHER3": "AGGRESSOR_4_KNIGHT_LR_MULTI_LAUNCHER3_X2", "MULTI_LAUNCHER5": "ADMINISTRATOR_4_COMMANDER_LR_MULTI_LAUNCHER5_X2", "HEAVY_BOLTER2": "AGGRESSOR_3_KNIGHT_LR_HEAVY_BOLTER2_X2", "PULSE_CANNON": "ADMINISTRATOR_5_COMMANDER_LR_PULSE_CANNON_X2", "MULTI_LAUNCHER4": "AGGRESSOR_5_KNIGHT_LRT_MULTI_LAUNCHER4_X3",
     "PLASMA_CANNON2": "AGGRESSOR_5_KNIGHT_LRT_PLASMA_CANNON2_X3", "MULTI_LAUNCHER1": "AGGRESSOR_3_BALLISTA_T_MULTI_LAUNCHER1", "MULTI_LAUNCHER2": "AGGRESSOR_4_BALLISTA_LR_MULTI_LAUNCHER2_X2", "TREACHERY": "ADMINISTRATOR_4_COMMANDER_L_MULTI_LAUNCHER5_R_TREACHERY", "SUPERCHARGE": "ADMINISTRATOR_5_COMMANDER_L_PULSE_CANNON_R_SUPERCHARGE_SUPER", "PULSE_RIFLE": "ADMINISTRATOR_2_OVERSEER_LR_PULSE_RIFLE_X2", "FLAME": "AGGRESSOR_2_GRUNT_L_FLAME_THROWER2"}
for w, f in W.items():
    N = json.load(open(Z + f + ".json"))["rig"]["nodes"]; names = [n["name"] for n in N]
    for g in (["gun", "t_gun"] if "_LRT_" in f or "_T_" in f else []) + (["r_gun"] if w in ("TREACHERY", "SUPERCHARGE") else ["l_gun"]):
        if g not in names: continue
        i = names.index(g); P = []

        def walk(j, M):
            for q in N[j].get("parts") or []: P.append(np.array(q["positions"]).reshape(-1, 3) @ M[0] + M[1])
            for k, n in enumerate(N):
                if n["parent"] == j and k != j: t = np.array(n["transform"], float); R = np.array([t[:3], t[3:6], t[6:9]]); walk(k, (R @ M[0], t[9:] @ M[0] + M[1]))
        walk(i, (np.eye(3), np.zeros(3)))
        if P: P = np.concatenate(P); print(f"{w:16}{g:6}", P.min(0).round(2), P.max(0).round(2))
