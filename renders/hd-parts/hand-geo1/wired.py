"""GEO_LOCATOR_1_WIRED from the finished GEO_LOCATOR_1: it keeps its own rig (head turned, a turret); the pieces are the same, but no fin, and the rod on the other side, where no weapon hangs."""
import json, os, subprocess, sys, shutil
R = "C:/Projekte/machines/"; H = R + "renders/hd-parts/"; P = H + "probe-hand/"; Z = H + "hand-geo1/tmp/"; os.makedirs(Z, exist_ok=True); shutil.copy(P + "GEO_LOCATOR_1.json", Z); X = ":geo-locator-1-hand"
r = subprocess.run([sys.executable, H + "rad/einbau.py", "GEO_LOCATOR_1", f"head=hand-geo1/rumpf/bau/head{X}:glow,hand-geo1/rumpf/bau/right{X}:glow,hand-geo1/klinge/bau/rod:geo-locator-1-blade-hand:flip"], env={**os.environ, "EINBAU_ZIEL": Z}, capture_output=True, text=True); r.returncode and sys.exit(r.stderr[-900:])
a = json.load(open(Z + "GEO_LOCATOR_1.json")); m = json.load(open(R + "classic/built/models/red/GEO_LOCATOR_1_WIRED.json")); q = {n["name"]: n for n in a["rig"]["nodes"]}
for n in m["rig"]["nodes"]:
    if n["name"] in q: n["parts"] = q[n["name"]]["parts"]; n["spinners"] = []
m["spinners"] = []; f = P + "GEO_LOCATOR_1_WIRED.json"; json.dump(m, open(f, "w"), separators=(",", ":")); r = subprocess.run([sys.executable, R + "tools/tripo-hd/flat_parts.py", f], capture_output=True, text=True); r.returncode and sys.exit(r.stderr[-900:])
print("GEO_LOCATOR_1_WIRED triangles", sum(len(p["indices"]) // 3 for n in json.load(open(f))["rig"]["nodes"] for p in n["parts"]))
