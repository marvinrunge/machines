"""One family of hand-built machines, from its models to its pictures. Nothing of the game is touched: models go to renders/hd-parts/probe-hand/<ID>.json.
  einheit.py <family> <step>...      <family> = folder renders/hd-parts/<family>/ with einheit.json
steps, in the order given:
  bau=<1024|2048>[:<piece>,<piece>]   builds the pieces (<family>/<piece>/modell.py)
  ao                                  soft shade of every piece by itself, needs built pieces
  lack[:<piece>,...]                  worn paint with the maps the game mixes (after bau, after ao)
  setzen                              puts the machines together, counts triangles
  bild[=<az_el>,<az_el>...]           Studio pictures of every model listed (default 35_25,215_20,0_5,90_5), all races, and a sheet  bild/<family>.png
einheit.json: {"typ": "KNIGHT",
 "teile": {"<piece>": {"textur": "<texture folder>", "mass": .5, "toene": {}}},          mass: size of the wear marks, about .3 for a gun, .45 small hull, .9 large hull
 "modelle": {"<ID>": {"stufe": 3, "teile": ["<node>=<piece>/<group>[:flip][:glow][:s..][,<piece>/<group>...]"], "leihen": {"<node>": ["<ID>", "<node there>", 1.0]},
                      "ao": {"<piece>": ["node", ...]}, "ao_ohne": ["<piece>/<group>"], "mit": ["node"], "weite": 1.1}}}
 a finished piece from elsewhere: "<path under renders/hd-parts without .npz>:<texture>[:flip]...", e.g. "wheels=rad/rad:wheel-hd-lack"
 nodes not named keep the present HD mesh (eye box, belts). ao: which nodes shade a piece's texture, once per piece is enough; ao_ohne: one-sided parts left out of the shade of a mirrored hull"""
import json, os, sys, shutil, subprocess, copy, glob
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-alle/werk/rad"); from schwer import run
R = "C:/Projekte/machines/"; H = R + "renders/hd-parts/"; X = R + "renders/hd-parts/hand-alle/stufe/"; M = R + "classic/built/models/red/"; Z = H + "probe-hand/"; FAM = sys.argv[1]; D = H + FAM + "/"; E = json.load(open(D + "einheit.json", encoding="utf8"))
B = "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe"; G = "C:/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe"; BL = [B, "-b", "--factory-startup", "--python-exit-code", "1", "-P"]
LOG = D + "log/"; os.makedirs(LOG, exist_ok=True); rd = lambda f: json.load(open(f, encoding="utf8")); node = lambda m, n: next(q for q in m["rig"]["nodes"] if q["name"] == n); bad = 0


def said(log, *words):
    for l in open(log, encoding="utf8", errors="replace"):
        if any(w in l for w in words) and "HIP" not in l: print("   ", l.strip()[:260])


def step(name, cmd, log, words, env=None):
    global bad
    c = run(cmd, LOG + log, env); print(name, "ok" if c == 0 else f"FAILED {c}, see {LOG}{log}"); said(LOG + log, *words, *(("Error", ", line ") if c else ())); bad += c != 0


def bau(size, only):
    def one(t): os.makedirs(D + t + "/bau", exist_ok=True); step("bau " + t, BL + [D + t + "/modell.py", "--", size], f"bau-{t}.log", ["RESULT tri", "RESULT panel"])
    list(ThreadPoolExecutor(2).map(one, only or E["teile"]))


def mixed(parts):
    """present HD pieces (eye box, antennae, belts) in the finish the game mixes, where it exists"""
    for p in parts:
        t = ((p.get("maps") or {}).get("albedo") or "").split("/")
        if len(t) > 2 and os.path.exists(X + t[2] + "-lack/lack.png"): d = f"meshy/textures/{t[2]}-lack/"; e = p["maps"].get("emission"); p["maps"] = {**{k: d + k + ".jpg" for k in ("albedo", "orm", "normal")}, **{k: d + k + ".png" for k in ("lack", "maske", "fest")}, **({"emission": e} if e else {})}


def setzen(to, without=()):
    os.makedirs(to, exist_ok=True)
    for ID, q in E["modelle"].items():
        if without and not q.get("ao"): continue
        m = rd(M + ID + ".json")
        for n, (o, on, s) in q.get("leihen", {}).items():
            P = copy.deepcopy(node(rd(M + o + ".json"), on)["parts"])
            for p in P: p["positions"] = [round(v * s, 5) for v in p["positions"]]
            node(m, n)["parts"] = P
        for n in m["rig"]["nodes"]: mixed(n["parts"])
        json.dump(m, open(to + ID + ".json", "w", encoding="utf8"), separators=(",", ":")); jobs = []
        for j in q["teile"]:
            n, spec = j.split("="); l = []
            for s in spec.split(","):
                f, *o = s.split(":"); t, _, g = f.partition("/")
                if not without or f not in q.get("ao_ohne", []): l.append(":".join([f"{FAM}/{t}/bau/{g}" if t in E["teile"] else f, E["teile"][t]["textur"] if t in E["teile"] else o.pop(0), *o]))      # a finished piece of another family: the full path under renders/hd-parts, <...>/bau/<group>:<texture>[:opts]
            if l: jobs.append(n + "=" + ",".join(l))
        r = subprocess.run([sys.executable, H + "rad/einbau.py", ID, *jobs], env={**os.environ, "EINBAU_ZIEL": to}, capture_output=True, text=True); r2 = subprocess.run([sys.executable, R + "tools/tripo-hd/flat_parts.py", to + ID + ".json"], capture_output=True, text=True)
        if r.returncode or r2.returncode: global bad; bad += 1; print("FAILED", ID, (r.stderr + r2.stderr)[-500:]); continue
        N = rd(to + ID + ".json")["rig"]["nodes"]; c = sum(len(p["indices"]) // 3 for n in N for p in n["parts"])
        if not without: print(ID, "triangles", c, "TOO MANY" if c > 8000 else "", r.stdout.strip()[:200])


def ao():
    to = Z + "ao-" + FAM.replace("/", "-") + "/"; setzen(to, without=("x",))
    def one(kv):
        ID, q = kv; step("ao " + ID, BL + [H + "rad/weit_ao.py", "--", to + ID + ".json", str(q.get("weite", 1.1)), *[f"{FAM}/{t}:{E['teile'][t]['textur']}={','.join(n)}" for t, n in q["ao"].items()], *(["with=" + "+".join(q["mit"])] if q.get("mit") else [])], f"ao-{ID}.log", ["RESULT weit", "on the processor"])
    list(ThreadPoolExecutor(2).map(one, [(k, q) for k, q in E["modelle"].items() if q.get("ao")]))


def lack(only):
    def one(t):
        u = float(E["teile"][t].get("mass", .45)); b = D + t + "/bau"; c = run([B, "-b", b + "/szene.blend", "--python-exit-code", "1", "-P", H + "rad/mehr_karten.py", "--", b, f"{u * .17:.3f}", f"{u * 1.05:.3f}"], LOG + f"karten-{t}.log")
        if c: global bad; bad += 1; print("karten", t, "FAILED", c); return said(LOG + f"karten-{t}.log", "Error", ", line ")
        json.dump({"textur": E["teile"][t]["textur"], "mass": u, "toene": E["teile"][t].get("toene", {})}, open(b + "/lack.json", "w")); step("lack " + t, BL + [H + "rad/lackiere.py", "--", FAM + "/" + t, "zutaten"], f"lack-{t}.log", ["RESULT lack"])
    list(ThreadPoolExecutor(2).map(one, only or E["teile"]))


def bild(views):
    """a level shows its default loadout only: every further one is put in the default's place in a trial folder of its own"""
    out = H + "rad/bild/" + FAM.replace("/", "-"); byl = {}; [byl.setdefault(q["stufe"], []).append(k) for k, q in E["modelle"].items()]; first = E.get("gezeigt", {}); sets = []
    for i in range(max(map(len, byl.values()))):
        t = Z + f"bild-{FAM.replace('/', '-')}-{i}/"; shutil.rmtree(t, ignore_errors=True); os.makedirs(t)
        for s, l in byl.items(): shutil.copy(Z + l[min(i, len(l) - 1)] + ".json", t + first.get(str(s), l[0]) + ".json")
        sets.append((i, t, [s for s, l in byl.items() if i < len(l)]))
    def one(a):
        (i, t, _), v = a; o = f"{out}-roh-{i}-{v}"; shutil.rmtree(o, ignore_errors=True); os.makedirs(o)
        c = run([G, "--path", R + "game", "res://scenes/Studio.tscn"], o + ".log", {"MACHINES_LOOK": "Hd", "MACHINES_STUDIO": f"{o},{E['typ']}", "MACHINES_STUDIO_VIEW": v.replace("_", ","), "MACHINES_STUDIO_RACES": "1", "MACHINES_HD_TRIAL": t}, 200)
        e = [l for l in open(o + ".log", encoding="utf8", errors="replace") if "ERROR" in l and "leaked" not in l and "RID" not in l]; print("studio", i, v, "code", c, "errors", len(e), (e or [""])[0][:200].strip())
        for f in glob.glob(o + "/*/*-context.png"): shutil.copy(f, f"{out}-{os.path.basename(f)[:-12].split('-')[-1]}-{'abc'[i]}-{v}.png")
    one((sets[0], views[0])); list(ThreadPoolExecutor(2).map(one, [(s, v) for s in sets for v in views if (s[0], v) != (0, views[0])]))
    L = [f"{out}-{s}-{'abc'[i]}-{v}.png" for i, _, ss in sets for s in sorted(ss) for v in views]; L = [f for f in L if os.path.exists(f)] or sys.exit("no pictures"); run(BL + [H + "rad/kacheln.py", "--", out + ".png", str(len(views)), "760", *L], LOG + "kacheln.log"); print("sheet", out + ".png"); print("single", out + "-<level>-<a|b|c loadout>-<view>.png; races in", out + "-roh-0-*/")


for w in sys.argv[2:]:
    k, _, v = w.partition("="); k, _, p = k.partition(":")
    if k == "bau": s, _, p = v.partition(":"); bau(s or "1024", p.split(",") if p else None)
    elif k == "ao": ao()
    elif k == "lack": lack(p.split(",") if p else None)
    elif k == "setzen": setzen(Z)
    elif k == "bild": bild(v.split(",") if v else ["35_25", "215_20", "0_5", "90_5"])
    else: sys.exit("unknown step " + w)
    if bad: sys.exit(f"stopped after {w}: {bad} failed")
