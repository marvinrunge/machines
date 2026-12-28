"""Second half of zehn.sh.  zusatz.py lage: the Spy Locators' cameras laid into their heads (npz).  zusatz.py <ID>: borrowed engines and rotors, plates on belts, leftovers out."""
import json, sys, copy, numpy as np
R = "C:/Projekte/machines/"; H = R + "renders/hd-parts/"; B = R + "classic/built/models/red/"
if sys.argv[1] == "lage":
    z = np.load(H + "spy3/bau/kamera.npz"); P, K = z["p"].reshape(-1, 3), z["n"].reshape(-1, 3)
    # rear and front ends of the top edge, and a way up, read from the original's corners
    for name, rear, front, up, s in (("spy3/bau/kam", (-.265, .84, .635), (.275, 1.065, .675), (.12, .15, .24), 1.), ("spy5/bau/kam-r", (-.235, .62, .335), (.265, .825, .37), (.115, .125, .225), .95), ("spy5/bau/kam-l", (-.21, -.69, .52), (.31, -.84, .58), (.12, -.125, .22), .95)):
        rear, front, up = map(np.array, (rear, front, up)); f = (front - rear) / np.linalg.norm(front - rear); u = up - f * (up @ f); u /= np.linalg.norm(u); r = np.cross(u, f); M = np.array([f, r, u]); np.savez(H + name + ".npz", p=P * s @ M + rear, n=K @ M, uv=z["uv"])
    sys.exit()
ID = sys.argv[1]; J = B + ID + ".json"; m = json.load(open(J)); N = m["rig"]["nodes"]; at = {n["name"]: n for n in N}; load = lambda i: {n["name"]: n for n in json.load(open(B + i + ".json"))["rig"]["nodes"]}
AX = np.array([[0, 0, -1], [0, 1, 0], [1, 0, 0.]])      # rows: where x, y, z go; the engine stands in the Boss and lies here, mouth forward
DOWN = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0.]])    # after that: the socket side (-y) points down
def lend(dst, src, M=np.eye(3), s=1., pick=lambda p: True):
    n = at[dst]; n["parts"] = []; n["spinners"] = []; n["sprites"] = []
    for p in src["parts"]:
        if not pick(p): continue
        q = copy.deepcopy(p)
        for k, f in (("positions", s), ("normals", 1.)): q[k] = (np.array(p[k], float).reshape(-1, 3) @ M * f).round(5).ravel().tolist()
        n["parts"].append(q)
if ID in ("APC_4", "APC_5"):
    b1, b2 = load("ADMINISTRATOR_1_BOSS_T_WASP_LIGHT_STING"), load("ADMINISTRATOR_2_BOSS_T_BEE_BOMB"); rot = b2["r_turb"]
    if ID == "APC_4": lend("r_wing", b1["r_wing"], AX); lend("l_wing", b1["l_wing"], AX); lend("r_fan", rot, s=.71); lend("l_fan", rot, s=.71)
    else: lend("l_turbine", b1["r_wing"], AX); lend("l_wing", b1["l_wing"], AX); lend("l_turb", rot, s=.71); lend("l_fan", rot, s=.71); lend("r_wing", b1["r_wing"], AX @ DOWN, .60); lend("r_fan", rot, s=.426); at["r_fan"]["transform"][9:12] = [.60 * 1.43, 0, .60 * -.10]
if ID == "GEO_LOCATOR_3":
    f = load("ADMINISTRATOR_2_BOSS_T_BEE_BOMB")["r_fan"]; lend("r_fan", f, s=.88); lend("l_fan", f, s=.88); at["hip"]["parts"] = []
    for s in "rl": at[s + "_fan"]["transform"][9:12] = [0, 0, .08]
for q in [p for n in N if n["name"].endswith("_trx") for p in n["parts"]] + m["parts"]:
    if q.get("maps", {}).get("albedo", "").startswith("meshy/textures/tread/"): q["maps"] = {k: "meshy/textures/tread-plates/" + k + ".png" for k in ("albedo", "normal", "orm")}
json.dump(m, open(J, "w"), separators=(",", ":"))
