"""The silo in poses of its own plans, seen in Blender: pose.py -- <plan>:<share 0..1> ...   -> sicht/pose-<plan>-<share>.png (bau.json "sicht" "pose")"""
import json, sys, os
H = "C:/Projekte/machines/renders/hd-parts/"; D = H + "bau-icbm-5/"; src = H + "probe-hand/MISSILE_EMPLACEMENT_5_ICBM_T_NUCLEAR_MISSILE.json"; code = open(H + "bau-teile/bau_sicht.py", encoding="utf8").read(); jobs = sys.argv[sys.argv.index("--") + 1:]
for j in jobs:
    shot, plan, t = j.split(":"); m = json.load(open(src)); a = m["rig"]["animations"][plan]
    for q in a["tracks"]: m["rig"]["nodes"][q["node"]]["transform"] = q["samples"][round(float(t) * (len(q["samples"]) - 1))]
    f = D + "pose.json"; json.dump(m, open(f, "w")); sys.argv = ["x", "--", "bau-icbm-5", shot]
    c = code.replace('src = H + "probe-hand/" + E["id"] + ".json"', f'src = "{f}"'); assert c != code; exec(compile(c, "sicht", "exec"), {"__name__": "x"}); os.replace(D + f"sicht/{shot}.png", D + f"sicht/{shot}-{plan}-{t}.png")
os.remove(D + "pose.json")
