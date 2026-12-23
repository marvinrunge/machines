"""Eye boxes and antennae of every trial model in the finish the game mixes (-lack), after tausch.py, which starts from the present models. Machines that need only this get a trial model from classic/built/models/red.
Only the names of the pictures change, never a mesh. The Thresher and Wired's other machines are left alone. Plain Python."""
import glob, json, os, re
R = "C:/Projekte/machines/"; X = R + "classic/meshy/textures/"; M = R + "classic/built/models/red/"; Z = R + "renders/hd-parts/probe-hand/"
IDS = sorted({os.path.basename(f)[:-5] for d in (M, Z) for f in glob.glob(d + "*.json")} - set())
IDS = [i for i in IDS if not re.search("BEHEMOTH|NINJA|AGGRESSOR_[45]_GRUNT|AGGRESSOR_[4569]_ASSASSIN", i)]      # other agents' families
for ID in IDS:
    new = not os.path.exists(Z + ID + ".json"); m = json.load(open((M if new else Z) + ID + ".json", encoding="utf8")); did = []
    for n in m["rig"]["nodes"]:
        for p in n["parts"]:
            t = ((p.get("maps") or {}).get("albedo") or "").split("/")
            if len(t) > 2 and "lack" not in p["maps"] and os.path.exists(X + t[2] + "-lack/lack.png"):
                d = f"meshy/textures/{t[2]}-lack/"; e = p["maps"].get("emission"); p["maps"] = {**{k: d + k + ".jpg" for k in ("albedo", "orm", "normal")}, **{k: d + k + ".png" for k in ("lack", "maske", "fest")}, **({"emission": e} if e else {})}; did.append(t[2])
    if did: json.dump(m, open(Z + ID + ".tmp", "w", encoding="utf8"), separators=(",", ":")); os.replace(Z + ID + ".tmp", Z + ID + ".json"); print(ID, "new trial" if new else "", *did)
    elif new: print(ID, "stays as it is, no trial needed")
