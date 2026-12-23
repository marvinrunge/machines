"""Other loadouts on the Commander 7, seated by the game's own code (the Marshal's sitz.exe, which is told that this hull is the chassis "commander6"; a shoulder collar stands in for the roof mount "gun").
laden.py <name>=<l_gun>,<r_gun>,<auto1>,<auto2>,<auto3>...   -> log/w-<name>.json; "-" empty, "=" the default auto gun; auto3 has no rule in the game yet: BOLTER is set on its collar by hand here"""
import copy, json, os, subprocess, sys
import numpy as np
H = "C:/Projekte/machines/renders/hd-parts/"; D = H + "hand-commander7/"; Z = H + "probe-hand/"; T = D + "log/sitz7/"; M6 = "ADMINISTRATOR_6_COMMANDER_LR_PULSE_CANNON_X2"; os.makedirs(T, exist_ok=True); rd = lambda f: json.load(open(f, encoding="utf8")); P = np.eye(4)[[0, 2, 1, 3]]
full, bare = rd(Z + "ADMINISTRATOR_7_COMMANDER.json"), rd(D + "log/leer.json")


def mat(t): t = np.array(t, float); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = t[:3], t[3:6], t[6:9], t[9:]; return M
def flat(M): return [round(float(x), 6) for x in np.concatenate([M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3]])]


def seats(shoulder, loadout):
    m = copy.deepcopy(full)      # with its own arms, as the game knows it: an arm's weapon takes the place of the one it had
    for n in m["rig"]["nodes"]: n["parts"] = [] if "auto" in n["name"] else n["parts"]; n["name"] = "gun" if n["name"] == shoulder else n["name"]
    json.dump(m, open(T + M6 + ".json", "w"))
    while True:      # donors are fetched as the tool asks for them
        r = subprocess.run([H + "hand-marshal/sitz/aus/sitz.exe", T[:-1], D + "log/sitze.json", loadout], capture_output=True, text=True, encoding="utf8", errors="replace"); miss = [w for w in r.stderr.replace("'", " ").replace("\\", "/").replace("/", " ").split() if w.endswith(".json")]
        if not miss: break
        os.link(Z + miss[0], T + miss[0])
    print(r.stdout.strip(), r.stderr[-300:]); return rd(D + "log/sitze.json")


def put(m, g, model, mount, S):
    N = m["rig"]["nodes"]; g = next(i for i, n in enumerate(N) if n["name"] == g); d = rd(Z + model + ".json")["rig"]; at = {mount: g}; N[g]["transform"] = flat(mat(N[g]["transform"]) @ S); N[g]["parts"] = d["nodes"][mount].get("parts") or []
    while new := [j for j, n in enumerate(d["nodes"]) if j not in at and n["parent"] in at]:
        for j in new: q = copy.deepcopy(d["nodes"][j]); q["parent"] = at[q["parent"]]; at[j] = len(N); N.append(q)


for a in sys.argv[1:]:
    name, l = a.split("="); l, r, a1, a2, a3 = [w.replace("*", "=") for w in l.split(",")]; m = copy.deepcopy(bare); N = m["rig"]["nodes"]
    for g, w in (("auto1", a1), ("auto2", a2), ("auto3", a3)):
        if w == "=": next(n for n in N if n["name"] == g)["parts"] = next(n for n in full["rig"]["nodes"] if n["name"] == g)["parts"]
    jobs = [("auto1", f"{l},{r},{a1 if a1 not in '=-' else '-'}")] + ([("auto2", f"-,-,{a2}")] if a2 not in "=-" else [])
    for sh, lo in jobs:
        if lo == "-,-,-": continue
        for s in seats(sh, lo):
            v = s["seat"]; S = np.eye(4); S[:3, 0], S[:3, 1], S[:3, 2], S[:3, 3] = v[:3], v[3:6], v[6:9], v[9:]; put(m, {"Left": "l_gun", "Right": "r_gun", "Top": sh}[s["side"]], s["model"], s["mount"], P @ S @ P)
    if a3 not in "=-":
        f = "AGGRESSOR_1_GRUNT_R_" + a3; d = rd(Z + f + ".json")["rig"]["nodes"]; S = np.eye(4); S[0, 3] = .62; put(m, "auto3", f, next(i for i, n in enumerate(d) if n["name"] == "r_gun"), S)
    json.dump(m, open(D + f"log/w-{name}.json", "w")); print("w-" + name, sum(len(p["indices"]) // 3 for n in m["rig"]["nodes"] for p in n["parts"]))
