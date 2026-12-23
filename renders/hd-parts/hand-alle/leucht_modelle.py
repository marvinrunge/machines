"""Last step before mitte.py, after every setzen/tausch/augen/ritterkasten: every part whose texture has glowing fields says so (emission, emissionEnergy), pieces of the installed models
point to their own new texture (<name>-hand, see leucht.py), and a weapon whose light is red or amber keeps its colour (ownGlow, LackShader). Models of other hands are left alone."""
import glob, json, os, re, shutil, subprocess, sys
R = "C:/Projekte/machines/"; C = R + "classic/"; Z = R + "renders/hd-parts/probe-hand/"; X = C + "meshy/textures/"; M = C + "built/models/red/"
FREMD = re.compile("BEHEMOTH|NINJA|AGGRESSOR_[45]_GRUNT|AGGRESSOR_[569]_ASSASSIN|FACTORY|_LAB_1|HARDWARE")
NEU = ["resource-carrier-1-hull", "resource-carrier-2-hull", "resource-carrier-3-hull", "resource-carrier-5-hull", "apc-5-hull", "hover-housing", "geo-locator-3-hull", "emplacement-turret-1", "emplacement-turret-2", "emplacement-turret-3", "emplacement-sentry-3", "emplacement-sentry-4", "emplacement-launcher-4"]
LICHT = ["knight-skirt-hand", "aggressor-3-assassin-leg-hand", "aggressor-4-assassin-hand", "aggressor-4-assassin-leg-hand"] + [n + "-hand" for n in NEU]
EIGEN = ("administrator-4-commander-treachery-hand", "administrator-1-boss-light-sting-hand", "grunt-flame-hand")
have = {os.path.basename(f) for f in glob.glob(Z + "*.json")}
for f in sorted(glob.glob(M + "*.json")):
    b = os.path.basename(f)
    if b not in have and not FREMD.search(b) and any(f'textures/{n}/' in open(f, encoding="utf8").read() for n in NEU): shutil.copy(f, Z + b); print("now has a model of its own:", b)
for f in sorted(glob.glob(Z + "*.json")):
    b = os.path.basename(f)
    if FREMD.search(b): continue
    s = open(f, encoding="utf8").read(); m = json.loads(s); did = {}
    for n in m["rig"]["nodes"]:
        for p in n["parts"]:
            a = p.get("maps") or {}
            if not a.get("lack"): continue
            t = a["lack"].split("/")[2]
            if t in NEU:
                assert os.path.exists(X + t + "-hand/lack.png"), t; p["maps"] = a = {k: v.replace(f"/{t}/", f"/{t}-hand/") for k, v in a.items()}; t += "-hand"; did[t] = did.get(t, 0) + 1
            if t in LICHT and "emission" not in a: assert os.path.exists(X + t + "/emission.png"), t; a["emission"] = f"meshy/textures/{t}/emission.png"; p["emissionEnergy"] = 1.6; did[t + " lit"] = did.get(t + " lit", 0) + 1
            if t in EIGEN and a.get("emission") and not p.get("ownGlow"): p["ownGlow"] = True; did[t + " own"] = did.get(t + " own", 0) + 1
    if did: json.dump(m, open(f + ".tmp", "w", encoding="utf8"), separators=(",", ":")); os.replace(f + ".tmp", f); r = subprocess.run([sys.executable, R + "tools/tripo-hd/flat_parts.py", f], capture_output=True, text=True); print(b, did, r.stderr[-300:] if r.returncode else "")
