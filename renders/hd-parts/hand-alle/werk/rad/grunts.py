"""The hand-built Grunts onto their rigs, into a trial folder (MACHINES_HD_TRIAL), the game's own models stay as they are.
  grunts.py -> renders/hd-parts/probe-grunts/<ID>.json"""
import json, os, subprocess, sys, copy, numpy as np
R = "C:/Projekte/machines/"; M = R + "classic/built/models/red/"; H = R + "renders/hd-parts/"; Z = H + "probe-grunts/"; os.makedirs(Z, exist_ok=True); rd = lambda f: json.load(open(f, encoding="utf8")); D = rd(M + "CONSTRUCTOR_1_DOZER.json"); node = lambda m, n: next(q for q in m["rig"]["nodes"] if q["name"] == n)
lack = lambda t: {**{k: f"meshy/textures/{t}/{k}.jpg" for k in ("albedo", "orm", "normal")}, **{k: f"meshy/textures/{t}/{k}.png" for k in ("lack", "maske", "fest")}}


def mixed(parts):
    """the eye box and its antennae in the finish the game mixes"""
    for p in parts:
        t = ((p.get("maps") or {}).get("albedo") or "").split("/")
        if len(t) > 2 and os.path.exists(R + f"renders/hd-parts/hand-alle/stufe/{t[2]}-lack/lack.png"): p["maps"] = lack(t[2] + "-lack")
    return parts


G1, G2, G3 = ("aggressor-%d-grunt-hand" % i for i in (1, 2, 3)); BO, HB = "grunt-bolter-hand", "grunt-heavy-bolter-hand"
JOBS = {"AGGRESSOR_1_GRUNT_R_BOLTER": [f"hip=grunt1/bau/hull:{G1}:glow,grunt1/bau/arm:{G1}", "wheels=rad/rad:wheel-hd-lack", f"bltr.cdf=bolter/bau/gun:{BO}"],
        "AGGRESSOR_2_GRUNT_L_BOLTER": [f"hip=grunt2/bau/hip:{G2}", f"body=grunt2/bau/body:{G2}:glow,grunt2/bau/arm:{G2}", f"r_trs=grunt2/bau/skirt:{G2}", f"l_trs=grunt2/bau/skirt:{G2}:flip", f"bltr.cdf=bolter/bau/gun:{BO}"],
        "AGGRESSOR_3_GRUNT_LR_HEAVY_BOLTER1_X2": [f"hip=grunt3/bau/hip:{G3}:glow", f"body=grunt3/bau/body:{G3}:glow", f"r_trs=grunt3/bau/skirt:{G3}", f"l_trs=grunt3/bau/skirt:{G3}:flip", f"r_shoulder=hbolter/bau/schulter:{HB}", f"l_shoulder=hbolter/bau/schulter:{HB}:flip", f"r_gun=hbolter/bau/gun:{HB}", f"l_gun=hbolter/bau/gun:{HB}", f"recoil=hbolter/bau/recoil:{HB}"]}
for ID, job in JOBS.items():
    m = rd(M + ID + ".json")
    if "_3_" not in ID:      # the Dozer's eye box, the same size; its belts for the Grunt 2, the same shape at 4 / 7 of the size
        f = node(m, "fplat"); f["parts"] = [p for p in f["parts"] if sum(p["emissive"][:3]) > 0] + [copy.deepcopy(p) for p in node(D, "fplat")["parts"] if sum(p["emissive"][:3]) == 0]
        if "_2_" in ID:
            for s in "lr":
                q = copy.deepcopy(node(D, s + "_trx")["parts"])
                for p in q: p["positions"] = [round(v * 4 / 7, 5) for v in p["positions"]]
                node(m, s + "_trx")["parts"] = q
            m["rig"]["tracks"]["repeatsPerMeter"] = round(D["rig"]["tracks"]["repeatsPerMeter"] * 7 / 4, 4)
    if "ohne-arm" in sys.argv: job = [",".join(s for s in j.split(",") if "/arm:" not in s) for j in job]; Z = H + "probe-grunts/ao/"; os.makedirs(Z, exist_ok=True)
    mixed(node(m, "fplat")["parts"]); json.dump(m, open(Z + ID + ".json", "w", encoding="utf8"), separators=(",", ":"))
    r = subprocess.run([sys.executable, H + "rad/einbau.py", ID, *job], env={**os.environ, "EINBAU_ZIEL": Z}, capture_output=True, text=True); print(ID, r.stdout.strip(), r.stderr[-600:])
    r = subprocess.run([sys.executable, R + "tools/tripo-hd/flat_parts.py", Z + ID + ".json"], capture_output=True, text=True); print(r.stderr[-400:])
    n = rd(Z + ID + ".json")["rig"]["nodes"]; print("triangles", sum(len(p["positions"]) // 9 for x in n for p in x["parts"]))
