import json,numpy as np
m=json.load(open("C:/Projekte/machines/renders/hd-parts/c5rumpf/hand2-eigen.json"))
for n in m["rig"]["nodes"]:
    if n["name"] in("l_gun","r_gun","recoil","fplat"):
        for p in n["parts"]:
            v=np.array(p["positions"]).reshape(-1,3); print(n["name"],n.get("parent"),len(p["indices"])//3,v.min(0).round(2),v.max(0).round(2),p["texture"],(p.get("maps")or{}).get("albedo"),"emi",p["emissive"],p.get("emissionEnergy"),(p.get("maps")or{}).get("emission"))
        for s in n.get("sprites",[]): print("  sprite",str(s)[:200])
