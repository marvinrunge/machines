"""Which textures the red HD models still carry painted, on which machines and nodes, with triangles, size and glow: bestand.py [-m]   (-m: machine by machine)"""
import json, glob, os, sys, struct
C = "C:/Projekte/machines/classic/"; T = {}; MM = {}
for f in sorted(glob.glob(C + "built/models/red/*.json")):
    ID = os.path.basename(f)[:-5]; m = json.load(open(f, encoding="utf8")); MM[ID] = [0, 0, set()]
    for n in m["rig"]["nodes"]:
        for p in n.get("parts") or []:
            mp = p.get("maps") or {}; a = mp.get("albedo")
            if not a: continue
            t = a.split("/")[-2]; k = len(p["indices"]) // 3; MM[ID][0 if "lack" in mp else 1] += k
            if "lack" in mp: continue
            MM[ID][2].add(t); e = T.setdefault(t, {"n": 0, "use": {}, "glow": "emission" in mp, "e": p.get("emissionEnergy")}); e["use"].setdefault(ID, []).append(f"{n['name']}:{k}")
if "-m" in sys.argv:
    for k, (a, b, t) in MM.items():
        if b: print(k, "mixed", a, "painted", b, " ".join(sorted(t)))
else:
    for t, e in sorted(T.items()):
        d = C + "meshy/textures/" + t; files = [x for x in os.listdir(d) if not x.endswith(".dds")]
        print(t, "GLOW" if e["glow"] else "", "lack" if "lack.png" in files else "", "no-normal" if not any(x.startswith("normal") for x in files) else "", "|", " ".join(f"{i.replace('ADMINISTRATOR', 'ADM').replace('AGGRESSOR', 'AGG')}[{','.join(v[:9])}]" for i, v in list(e["use"].items())[:3]), f"+{len(e['use']) - 3}" if len(e["use"]) > 3 else "")
print(sum(1 for v in MM.values() if v[1]), "machines with painted parts,", len(T), "textures")
