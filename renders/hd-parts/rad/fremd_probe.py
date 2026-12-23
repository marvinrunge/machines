"""Models whose painted parts name our mixed finish instead: fremd_probe.py [ins-spiel] <ID>... (or alle) -> probe-modelle/<ID>.json (MACHINES_HD_TRIAL).
A texture x changes to x-lack where that exists, the painted wheel to wheel-hd-lack; the old glow map stays named. The own Commander 5 trial is left alone."""
import json, sys, os, glob
R = "C:/Projekte/machines/"; C = R + "classic/"; A = sys.argv[1:]; IDS = [os.path.basename(f)[:-5] for f in sorted(glob.glob(C + "built/models/red/*.json"))] if A == ["alle"] else A
for ID in IDS:
    if ID.startswith("ADMINISTRATOR_5"): continue
    m = json.load(open(C + f"built/models/red/{ID}.json", encoding="utf8")); n = 0; stay = set()
    def go(o):
        global n
        if isinstance(o, dict):
            mp = o.get("maps") or {}; a = mp.get("albedo")
            if a and "lack" not in mp:
                d = os.path.dirname(a) + "-lack/"
                if os.path.exists(C + d + "lack.png"): o["maps"] = {**{k: d + k + ".jpg" for k in ("albedo", "orm", "normal")}, **{k: d + k + ".png" for k in ("lack", "maske", "fest")}, **({"emission": mp["emission"]} if "emission" in mp else {})}; n += 1
                else: stay.add(a.split("/")[-2])
            [go(v) for v in o.values() if isinstance(v, (dict, list))]
        elif isinstance(o, list) and o and isinstance(o[0], (dict, list)): [go(v) for v in o]
    go(m)
    if n: json.dump(m, open(R + f"renders/hd-parts/probe-modelle/{ID}.json", "w", encoding="utf8"), separators=(",", ":"))
    print(ID, "changed", n, "still painted", sorted(stay))
