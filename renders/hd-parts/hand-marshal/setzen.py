"""Puts the hand-built Marshal together: Wired's own model gives rig, pivots, motion and marks, hull and feet come from this folder, hip, pulse cannons and eye box from the hand-built Commander 5 a quarter bigger, as
tools/wired-models makes it. -> probe-hand/ADMINISTRATOR_6_COMMANDER_LR_PULSE_CANNON_X2.json, the same without weapons in log/leer.json      setzen.py ao: the machine for weit_ao.py -> log/ao.json"""
import copy, json, os, subprocess, sys
import numpy as np
R = "C:/Projekte/machines/"; C = R + "classic/"; H = R + "renders/hd-parts/"; D = H + "hand-marshal/"; Z = H + "probe-hand/"; F = np.array([1, -1, 1.]); K = 1.25; TOP = (-.10, 2.55, 1.53)      # as in mkit.py
rd = lambda f: json.load(open(f, encoding="utf8")); src = open(H + "hand-thresher/setzen.py", encoding="utf8").read(); exec(src[src.index("p0 = next"):src.index("def machine")])
ID, C5 = "ADMINISTRATOR_6_COMMANDER_LR_PULSE_CANNON_X2", "ADMINISTRATOR_5_COMMANDER_LR_PULSE_CANNON_X2"; HULL, FOOT, GUN = "administrator-6-commander-hand", "administrator-6-commander-nozzle-hand", "administrator-5-commander-pulse-hand"


def machine(guns=True):
    m = rd(C + f"wired/models/red/{ID}.json"); c5 = {n["name"]: n for n in rd(Z + C5 + ".json")["rig"]["nodes"]}; own = lambda g, t, **k: part(f"hand-marshal/{g}", t, glow=2., scale=K, **k)
    for n in m["rig"]["nodes"]:
        q = n["name"]; n["spinners"] = []
        if q == "hip": n["parts"] = [part("hand-commander/rumpf5/bau/hip", "administrator-5-commander-hull-hand", glow=2., scale=K)]
        elif q == "body": n["parts"] = [own("rumpf/bau/body", HULL)]
        elif q == "head": n["parts"] = [own("rumpf/bau/head", HULL), own("rumpf/bau/klingen", HULL)]
        elif q in ("r_hv", "l_hv"): n["parts"] = [own("duese/bau/hv", FOOT, flip=q[0] == "l")]
        elif q in ("r_gun", "l_gun"): n["parts"] = [part("hand-commander/puls/bau/gun", GUN, glow=1.9, scale=K)] if guns else []
        elif q == "recoil": n["parts"] = [part("hand-commander/puls/bau/recoil", GUN, glow=1.9, scale=K)] if guns else []
        elif q == "gun": n["transform"][9:] = [TOP[0] * K, -TOP[1] * K, TOP[2] * K]      # the roof mount: Wired has it inside the head, here it is the collar on the left hood
        elif q == "fplat":      # the box and its eyes; the antennae on it would stand through the brow
            n["parts"] = [copy.deepcopy(p) for p in c5["fplat"]["parts"] if "antenna" not in (p.get("maps") or {}).get("albedo", "")]
            for p in n["parts"]: p["positions"] = [round(v * K, 5) for v in p["positions"]]
    m["spinners"] = []; return m


def save(m, f): json.dump(m, open(f, "w", encoding="utf8"), separators=(",", ":"))


def flat(f): r = subprocess.run([sys.executable, R + "tools/tripo-hd/flat_parts.py", f], capture_output=True, text=True); r.returncode and print("FAILED", r.stderr[-400:])


if __name__ == "__main__":
    if "ao" in sys.argv: save(machine(False), D + "log/ao.json"); sys.exit()
    f = Z + ID + ".json"; save(machine(), f); r = subprocess.run([sys.executable, H + "rad/mitte.py", "-w", Z[:-1], ID], capture_output=True, text=True); print(r.stdout.strip(), r.stderr[-300:]); flat(f); save(machine(False), D + "log/leer.json"); flat(D + "log/leer.json")
    m = rd(f); c = {}
    for n in m["rig"]["nodes"]: c[n["name"]] = c.get(n["name"], 0) + sum(len(p["indices"]) // 3 for p in n["parts"])
    P = np.concatenate([np.array(p["positions"]).reshape(-1, 3) for p in m["parts"]]); print("triangles", sum(c.values()), {k: v for k, v in c.items() if v}, "box", P.min(0).round(2), P.max(0).round(2))
