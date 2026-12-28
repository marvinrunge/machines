"""Lists the hull parts of the APCs by texture, with boxes."""
import json, numpy as np
np.set_printoptions(precision=2, suppress=True)
for i, k in (("APC_2", 1), ("APC_4", 2), ("APC_5", 2)):
    n = json.load(open(f"C:/Projekte/machines/classic/remake/models/red/{i}.json"))["rig"]["nodes"][k]; print("==", i, n["name"])
    for j, p in enumerate(n["parts"]):
        P = np.array(p["positions"]).reshape(-1, 3); print(j, p.get("texture"), len(p["indices"]) // 3, P.min(0), P.max(0))
