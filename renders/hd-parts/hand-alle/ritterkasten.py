"""The Knights' eye box: the original's plain red one out (its colour is written in the model, so it stayed red in every race), the HD box of the same size in, as APC 4 (four eyes) and Carrier 5 (five) wear it. Eyes and black face stay."""
import copy, json, os
Z = "C:/Projekte/machines/renders/hd-parts/probe-hand/"; rd = lambda i: json.load(open(Z + i + ".json", encoding="utf8")); fp = lambda m: next(n for n in m["rig"]["nodes"] if n["name"] == "fplat")
def box(i):
    p = copy.deepcopy(next(p for p in fp(rd(i))["parts"] if "fplat-lack" in (p.get("maps") or {}).get("albedo", ""))); y = p["positions"][1::3]; c = (min(y) + max(y)) / 2; p["positions"] = [round(v - c, 5) if k % 3 == 1 else v for k, v in enumerate(p["positions"])]; return p
for i, b in [("AGGRESSOR_3_KNIGHT_LR_HEAVY_BOLTER2_X2", "APC_4"), ("AGGRESSOR_3_KNIGHT_LR_PLASMA_CANNON1_X2", "APC_4"), ("AGGRESSOR_4_KNIGHT_LR_MULTI_LAUNCHER3_X2", "RESOURCE_CARRIER_5"), ("AGGRESSOR_4_KNIGHT_LR_PLASMA_CANNON2_X2", "RESOURCE_CARRIER_5"), ("AGGRESSOR_5_KNIGHT_LRT_MULTI_LAUNCHER4_X3", "APC_4"), ("AGGRESSOR_5_KNIGHT_LRT_PLASMA_CANNON2_X3", "APC_4")]:
    m = rd(i); n = fp(m); old = [p for p in n["parts"] if not p.get("maps") and p["diffuse"][:3] != [0, 0, 0]]
    if not old: print(i, "done already"); continue
    Y = [v for p in old for v in p["positions"][1::3]]; new = box(b); w = new["positions"][1::3]; print(i, "old width", round(max(Y) - min(Y), 3), "new", round(max(w) - min(w), 3)); n["parts"] = [p for p in n["parts"] if not any(p is q for q in old)] + [new]
    json.dump(m, open(Z + i + ".tmp", "w", encoding="utf8"), separators=(",", ":")); os.replace(Z + i + ".tmp", Z + i + ".json")
