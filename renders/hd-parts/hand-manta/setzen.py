"""Puts the Manta walker together: no model of it exists, so skeleton, cycles and marks come from gestell.py, the pieces from this folder, the eye box from the hand-built Marshal. -> probe-hand/AGGRESSOR_7_MANTA.json
  setzen.py        the machine; log/leer.json without weapons, log/waffen2.json with other finished weapons       setzen.py ao    the machine for weit_ao.py -> log/ao.json"""
import copy, json, os, subprocess, sys
import numpy as np
R = "C:/Projekte/machines/"; C = R + "classic/"; H = R + "renders/hd-parts/"; D = H + "hand-manta/"; Z = H + "probe-hand/"; F = np.array([1, -1, 1.]); sys.path.insert(0, D); import gestell as G
rd = lambda f: json.load(open(f, encoding="utf8")); src = open(H + "hand-thresher/setzen.py", encoding="utf8").read(); exec(src[src.index("p0 = next"):src.index("def machine")])
ID = "AGGRESSOR_7_MANTA"; HULL, LEG, GUN = "aggressor-7-manta-hand", "aggressor-7-manta-leg-hand", "aggressor-7-manta-weapon-hand"; I = [1, 0, 0, 0, 1, 0, 0, 0, 1]
own = lambda g, t, **k: part(f"hand-manta/{g.replace('/', '/bau/')}", t, glow=2., **k)


def rot(z=0., y=0.): return G.row(G.Rz(z) @ G.Ry(y), (0, 0, 0))[:9]


# other finished weapons on the same mounts: mount -> [(part under renders/hd-parts, texture, scale, where its own origin comes to lie from the mount, turned about z)]
SETS = {"own": None, "empty": {},
        "waffen2": {"gun": [("hand-knights45/plasma/bau/kanone", "plasma-cannon-hand", .60, (.62, 0, 0), "raw")], "auto1": "werfer", "auto2": "werfer", "auto3": [("hand-knights45/multi/bau/kasten", "multi-launcher-hand", .62, (0, 0, .62), "")]}}


def machine(arms="own", yaw=0.):
    N = []; ix = {}
    def add(name, parent, t, parts=()): ix.setdefault(name, len(N)); N.append({"name": name, "parent": ix[parent] if parent else -1, "transform": [round(float(v), 6) for v in t], "parts": [p for p in parts], "sprites": [], "spinners": []}); return len(N) - 1
    o, _ = G.rest(); sh = {"diffuse": [0, 0, 0, .498039], "ambient": [0, 0, 0], "emissive": [0, 0, 0], "texture": "", "positions": [2.6, -1.4, .05, 2.6, 1.4, .05, .4, 5., .05, -1.3, 5., .05, -3.1, 1.6, .05, -3.1, -1.6, .05, -1.3, -5., .05, .4, -5., .05], "normals": [0, 0, 1] * 8, "uvs": [0, 0] * 8, "indices": [q for i in range(1, 7) for q in (0, i, i + 1)]}
    add("agm7.cdf", None, I + [0, 0, 0], [sh]); add("hip", "agm7.cdf", G.row(*o["hip"]), [own("rumpf/becken", HULL)])
    for s in ("r", "l"):
        for q, p, m in (("thigh", "hip", "thigh"), ("shin", s + "_thigh", "shin"), ("toe", s + "_shin", "toe")): add(f"{s}_{q}", p, G.row(*o[f"{s}_{q}"]), [own("bein/" + m, LEG)])
    add("head", "hip", I + list(G.HEAD), [own("rumpf/rumpf", HULL)])
    fp = next(n for n in rd(Z + "ADMINISTRATOR_6_COMMANDER_LR_PULSE_CANNON_X2.json")["rig"]["nodes"] if n["name"] == "fplat"); add("fplat", "head", I + list(G.EYES), copy.deepcopy(fp["parts"])); N[-1]["sprites"] = copy.deepcopy(fp.get("sprites") or [])
    kit = SETS[arms]; guns = []
    def worn(n, node):
        for f, t, k, at, how in kit.get("gun" if n in ("l_gun", "r_gun") else n) or []:
            p = part(f, t, glow=2., scale=k); P = np.array(p["positions"]).reshape(-1, 3); K = np.array(p["normals"]).reshape(-1, 3)
            if how == "raw": P, K = (np.stack([q[:, 0], q[:, 2], -q[:, 1]], 1) for q in (P, K)); p["normals"] = [round(float(v), 4) for v in K.ravel()]
            p["positions"] = [round(float(v), 5) for v in (P + at).ravel()]; N[node]["parts"].append(p)
    for n in ("l_gun", "r_gun", "auto1", "auto2", "auto3"):
        big = n[1:] == "_gun"; m = add(n, "head", I + list(G.MOUNTS[n])); full = kit is None or kit.get("gun" if big else n) in ("werfer", "turm")
        if big: N[m]["parts"] = [own("waffen/kanone_fuss", GUN)] if full else []; ix.pop("recoil", 0); g = add("recoil", n, I + [0, 0, 0], [own("waffen/kanone", GUN)] if full else []); guns.append((g, {"l": "left", "r": "right"}[n[0]])); full or worn(n, g)
        else:      # the gun turns about z in <mount>_turn and nods about y in <mount>_lift
            q = "turm" if n == "auto3" else "werfer"; t = add(n + "_turn", n, rot(z=yaw) + [0, 0, 0], [own(f"waffen/{q}{'' if q == 'turm' else '_fuss'}", GUN)] if full else []); l = G.LIFT[q]; add(n + "_lift", n + "_turn", I + list(l if isinstance(l, tuple) else (0, 0, l)), [own("waffen/" + ("turm_rohre" if q == "turm" else "werfer"), GUN)] if full else []); full or worn(n, t)
    clips, _ = G.cycles(ix); guns.sort(key=lambda g: g[1] != "right")
    return {"id": ID, "parts": [p for n in N for p in n["parts"]], "sprites": [], "spinners": [], "rig": {"nodes": N, "upperBody": ix["head"], "weapons": [{"node": g, "mounting": m} for g, m in guns], "idle": [], "faceplate": ix["fplat"], "eye": [.44, 0, .10], "animations": clips}}


def save(m, f): json.dump(m, open(f, "w", encoding="utf8"), separators=(",", ":"))


def flat(f): r = subprocess.run([sys.executable, R + "tools/tripo-hd/flat_parts.py", f], capture_output=True, text=True); r.returncode and print("FAILED", r.stderr[-400:])


def count(f):
    m = rd(f); c = {}
    for n in m["rig"]["nodes"]: c[n["name"]] = c.get(n["name"], 0) + sum(len(p["indices"]) // 3 for p in n["parts"])
    P = np.concatenate([np.array(p["positions"]).reshape(-1, 3) for p in m["parts"]]); print(os.path.basename(f), "triangles", sum(c.values()), {k: v for k, v in c.items() if v}, "box", P.min(0).round(2), P.max(0).round(2))


if __name__ == "__main__":
    if "ao" in sys.argv: save(machine(), D + "log/ao.json"); sys.exit()
    for f, a in ((Z + ID + ".json", "own"), (D + "log/leer.json", "empty"), (D + "log/waffen2.json", "waffen2")): save(machine(a), f); flat(f); count(f)
