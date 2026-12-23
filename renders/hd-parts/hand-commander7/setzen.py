"""Puts the Commander 7 together. There is no present model: the rig is the Marshal's (hip with its idle bob, body turning on it, head, faceplate and eyes) without the boots, so that the game takes it as a gliding machine.
Five mounts, each its own node: l_gun, r_gun (arms), auto1 (left shoulder), auto2 (right shoulder), auto3 (chest). -> probe-hand/ADMINISTRATOR_7_COMMANDER.json, without weapons in log/leer.json      setzen.py ao: for weit_ao.py"""
import copy, json, os, subprocess, sys
import numpy as np
R = "C:/Projekte/machines/"; C = R + "classic/"; H = R + "renders/hd-parts/"; D = H + "hand-commander7/"; Z = H + "probe-hand/"; F = np.array([1, -1, 1.]); K = 1.45; WAIST, HOVER = 1.85, 5.55      # body z 0 over the waist (model metres), the waist over the ground (game metres)
rd = lambda f: json.load(open(f, encoding="utf8")); src = open(H + "hand-thresher/setzen.py", encoding="utf8").read(); exec(src[src.index("p0 = next"):src.index("def machine")])
ID, M6 = "ADMINISTRATOR_7_COMMANDER", "ADMINISTRATOR_6_COMMANDER_LR_PULSE_CANNON_X2"; HULL, SKIRT, AUTO, HEAD, PULSE = "administrator-7-commander-hand", "administrator-7-commander-skirt-hand", "administrator-7-commander-autos-hand", "administrator-6-commander-hand", "administrator-5-commander-pulse-hand"
MOUNT = {"l_gun": (1.35, -3.42, -1.72), "r_gun": (1.35, 3.42, -1.72), "auto1": (-.05, -3.18, 2.06), "auto2": (-.05, 3.18, 2.06), "auto3": (1.20, 0, -.70)}; at = lambda x, y, z: [1, 0, 0, 0, 1, 0, 0, 0, 1, x, y, z]


def gatling():
    """the Reapers' auto cannon: its node 'gun' alone, the barrels with their drum"""
    N = rd(Z + "AGGRESSOR_3_ASSASSIN_LR_AUTO_CANNON_X2.json")["rig"]["nodes"]; g = next(n["name"] == "r_gun" and i for i, n in enumerate(N) if n["name"] == "r_gun"); P = []
    for n in N:
        if n["parent"] == g: P += copy.deepcopy(n["parts"])
    return P


def machine(guns=True):
    m = rd(Z + M6 + ".json"); old = {n["name"]: n for n in m["rig"]["nodes"]}; own = lambda g, t, **k: part(f"hand-commander7/{g}", t, glow=2.2, scale=K, **k); marshal = lambda g: part(f"hand-marshal/rumpf/bau/{g}", HEAD, glow=2., scale=K); q = K / 1.25; N = []

    def node(name, parent, place, parts, like=None):
        n = copy.deepcopy(old[like]) if like else {"sprites": [], "spinners": []}; t = n["transform"] if like else at(0, 0, 0); n.update(name=name, parent=parent, transform=t[:9] + [round(float(v), 5) for v in place], parts=parts); N.append(n); return len(N) - 1
    ground = copy.deepcopy(old["adc5.cdf"]["parts"])
    for p in ground: p["positions"] = [round(v * 1.2, 5) for v in p["positions"]]
    root = node("adc5.cdf", -1, (0, 0, 0), ground, "adc5.cdf"); hip = node("hip", root, (0, 0, HOVER), [own("schurze/bau/hip", SKIRT)], "hip")
    body = node("body", hip, (0, 0, WAIST * K), [own("rumpf/bau/body", HULL), own("schurze/bau/arm", SKIRT), own("schurze/bau/arm", SKIRT, flip=True)], "body")
    head = node("head", body, (.056 * K, .008 * K, .70 * K), [marshal("head"), marshal("klingen")], "head"); face = node("fplat", head, [v * q for v in old["fplat"]["transform"][9:]], copy.deepcopy(old["fplat"]["parts"]), "fplat")
    for p in N[face]["parts"]: p["positions"] = [round(v * q, 5) for v in p["positions"]]
    for s in N[face]["sprites"]: s.update(centre=[v * q for v in s["centre"]], width=s["width"] * q, height=s["height"] * q)
    G = {g: node(g, body, [v * K for v in p], []) for g, p in MOUNT.items()}; m["rig"].update(upperBody=body, faceplate=face, weapons=[], eye=[v * q for v in m["rig"]["eye"]])
    if guns:
        # the arms: pulse cannon right, auto cannon left; its barrels begin .4 m ahead of its mount, so it stands further back in its collar
        N[G["r_gun"]]["parts"] = [part("hand-commander/puls/bau/gun", PULSE, glow=1.9, scale=K)]; r = node("recoil", G["r_gun"], (0, 0, 0), [part("hand-commander/puls/bau/recoil", PULSE, glow=1.9, scale=K)])
        P = gatling(); f, dx = 1.55, -1.40
        for p in P: v = np.array(p["positions"], float).reshape(-1, 3) * f + [dx, 0, 0]; p["positions"] = [round(float(x), 5) for x in v.ravel()]
        N[G["l_gun"]]["parts"] = []; l = node("recoil", G["l_gun"], (0, 0, 0), P); m["rig"]["weapons"] = [{"node": r, "mounting": "right"}, {"node": l, "mounting": "left"}]
        for g, n in (("auto1", "werfer"), ("auto2", "werfer"), ("auto3", "schnell")): N[G[g]]["parts"] = [own(f"autos/bau/{n}", AUTO)]
    up = HOVER - old["hip"]["transform"][11]
    for a in m["rig"].get("idle") or []: a["node"] = hip; a["samples"] = [s[:9] + [0, 0, round(s[11] + up, 5)] for s in a["samples"]]
    m["rig"]["nodes"] = N; m["id"] = ID; m["spinners"] = []; z = lambda i: np.zeros(3) if i < 0 else z(N[i]["parent"]) + np.array(N[i]["transform"][9:], float)      # no node of this rig is turned
    m["sprites"] = [{**copy.deepcopy(p), "centre": [round(float(v), 5) for v in z(i) + np.array(p["centre"], float)]} for i, n in enumerate(N) for p in n["sprites"]]; return m


def save(m, f): json.dump(m, open(f, "w", encoding="utf8"), separators=(",", ":"))


def flat(f): r = subprocess.run([sys.executable, R + "tools/tripo-hd/flat_parts.py", f], capture_output=True, text=True); r.returncode and print("FAILED", r.stderr[-400:])


if __name__ == "__main__":
    if "ao" in sys.argv:      # weit_ao takes one texture a node: the arms get one of their own
        m = machine(); N = m["rig"]["nodes"]; b = next(i for i, n in enumerate(N) if n["name"] == "body"); N.append({"name": "arm", "parent": b, "transform": [1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0], "parts": N[b]["parts"][1:]}); N[b]["parts"] = N[b]["parts"][:1]; save(m, D + "log/ao.json"); sys.exit()
    f = Z + ID + ".json"; save(machine(), f); flat(f); save(machine(False), D + "log/leer.json"); flat(D + "log/leer.json"); m = rd(f); c = {}
    for n in m["rig"]["nodes"]: c[n["name"]] = c.get(n["name"], 0) + sum(len(p["indices"]) // 3 for p in n["parts"])
    P = np.concatenate([np.array(p["positions"]).reshape(-1, 3) for p in m["parts"]]); print("triangles", sum(c.values()), {k: v for k, v in c.items() if v}, "box", P.min(0).round(2), P.max(0).round(2), "sprites", len(m["sprites"]))
