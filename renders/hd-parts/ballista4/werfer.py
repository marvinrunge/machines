import json,numpy as np,glob,os
C="C:/Projekte/machines/classic/"
for d in ("remake","built"):
  for f in sorted(glob.glob(C+d+"/models/red/*MULTI_LAUNCHER*.json")):
    m=json.load(open(f));print("##",d,os.path.basename(f))
    for n in m["rig"]["nodes"]:
      if "mult" in n["name"] or n["name"] in("l_gun","r_gun","gun","l_arm","r_arm"):
        if not n["parts"]: continue
        a=np.concatenate([np.array(p["positions"]).reshape(-1,3) for p in n["parts"]])
        print("  ",n["name"],np.ptp(a,0).round(2),sum(len(p["indices"])//3 for p in n["parts"]),{str(p.get("texture"))[-45:] for p in n["parts"]})
