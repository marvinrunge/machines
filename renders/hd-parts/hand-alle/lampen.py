import glob, json, os
H="C:/Projekte/machines/renders/hd-parts/"; Z=H+"probe-hand/"; r={}
for f in sorted(glob.glob(Z+"*.json")):
    ID=os.path.basename(f)[:-5]
    for n in json.load(open(f,encoding="utf8"))["rig"]["nodes"]:
        for p in n["parts"]:
            m=p.get("maps") or {}
            if "emission" in m: r.setdefault((m["emission"].split("/")[2],p.get("emissionEnergy")),{}).setdefault(n["name"],set()).add(ID)
for (t,e),v in sorted(r.items(),key=str): print(t,"| energy",e,"|",", ".join(sorted(v)),"|",len(set().union(*v.values())),"models")
