"""One building, from its pieces to its pictures (the buildings' own einheit.py: no eye box, `interior` and pads kept, parts that never move shade each other).
  bau.py <folder> <step>...            <folder> = renders/hd-parts/<folder>/ with bau.json; python = Blender's own (see README.md)
  bau=<1024|2048>[:<piece>,..]  build and bake        lack[:<piece>,..]  paint          ao[:<piece>,..]  soft shade of the whole building (needs setzen), then lack again
  setzen                        put it together into probe-hand/<ID>.json (and probe-hand/<folder>-offen/ with its doors open)
  sicht[=<shot>,..]             close-ups in Blender (bau.json "sicht": {name: [camera, target, degrees]}), quick, not the game's light
  bild[=<az_el>,..]             the game's Studio, HD look -> rad/bild/<folder>-<az_el>.png    original[=..]  the same in the original's look -> rad/bild/<folder>-o-<az_el>.png
  offen[=<az_el>,..]            Studio with the doors open      rassen[=<az_el>,..]  all four races
all steps of one call hold ONE place in the shared queue (rad/schwer.py), so ask for them together.
bau.json: {"id": "FACTORY_1_MILITARY", "typ": "FACTORY_MILITARY", "stufe": 1,
 "teile": {"<piece>": {"textur": "<kind>-<level>-<piece>-hand", "klein": 1.2, "gross": 3, "fertig": false, "russ": [[z0, z1, strength]], "toene": {}}},   klein/gross: size of chips and of clouds; fertig: plain painted maps (pads)
 (a piece may instead be {"textur": .., "fremd": "<folder>/<piece>"}: another building's finished piece and texture, only put in place, never built or painted here; "eigen": true: its light keeps its own colour, the owner's lamp colour leaves it alone, for melt and fire)
 "knoten": {"<node>": ["<piece>/<group>[:flip]", ...]}, "behalten": {"<node>": [["<texture of an original part>", dz, [r, g, b]]]}, "tueren": {"<node>": [dx, dy, dz]}, "weite": 4.0, "leer": ["<node that keeps no mesh>"]}"""
import json, os, sys, shutil, subprocess, glob, copy
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad"); from schwer import run
if not os.environ.get("BAU_PLATZ"): sys.exit(run([sys.executable, *sys.argv], None, {"BAU_PLATZ": "1"}, 1700))      # one place in the queue for all steps, which then run one after the other


def run(cmd, log=None, env=None, timeout=900):
    with open(log, "w", encoding="utf8") as o:
        try: return subprocess.run(cmd, stdout=o, stderr=subprocess.STDOUT, env={**os.environ, **(env or {})}, timeout=timeout).returncode
        except subprocess.TimeoutExpired: return 124


R = "C:/Projekte/machines/"; H = R + "renders/hd-parts/"; T = H + "bau-teile/"; Z = H + "probe-hand/"; FAM = sys.argv[1]; D = H + FAM + "/"; E = json.load(open(D + "bau.json", encoding="utf8")); ID = E["id"]
B = ["C:/Program Files/Blender Foundation/Blender 5.2/blender.exe", "-b", "--factory-startup", "--python-exit-code", "1", "-P"]; G = "C:/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe"
LOG = D + "log/"; os.makedirs(LOG, exist_ok=True); bad = 0


def mine(only): return only or [t for t, q in E["teile"].items() if not q.get("fremd")]


def step(name, cmd, log):
    global bad
    c = run(cmd, LOG + log); print(name, "ok" if c == 0 else f"FAILED {c}, see {LOG}{log}", flush=True); bad += c != 0
    for l in open(LOG + log, encoding="utf8", errors="replace"):
        if "RESULT" in l or c and ("Error" in l or ", line " in l): print("   ", l.strip()[:300], flush=True)


def bau(size, only):
    def one(t):
        os.makedirs(D + t + "/bau", exist_ok=True); step("bau " + t, B + [D + t + "/modell.py", "--", size], f"bau-{t}.log")
        subprocess.run([sys.executable, H + "rad/rein.py", FAM + "/" + t], stdout=subprocess.DEVNULL)
    list(ThreadPoolExecutor(1).map(one, mine(only)))


def lack(only):
    list(ThreadPoolExecutor(1).map(lambda t: step("lack " + t, B + [T + "bau_lack.py", "--", FAM, t], f"lack-{t}.log"), mine(only)))


def flat(q):
    if subprocess.run([sys.executable, R + "tools/tripo-hd/flat_parts.py", q], capture_output=True, text=True).returncode: sys.exit("flat_parts failed")


def spec(s):
    f, *o = s.split(":"); t, g = f.split("/"); return ":".join([f"{E['teile'][t].get('fremd') or FAM + '/' + t}/bau/{g}", E["teile"][t]["textur"], "glow", *o])


def setzen():
    base = json.load(open(R + f"classic/remake/models/red/{ID}.json", encoding="utf8")); old = json.load(open(R + f"classic/models/red/{ID}.json", encoding="utf8")); os.makedirs(Z, exist_ok=True); f = Z + ID + ".json"
    with open(f, "w") as o: json.dump(base, o, separators=(",", ":"))
    r = subprocess.run([sys.executable, H + "rad/einbau.py", ID, *[n + "=" + ",".join(map(spec, l)) for n, l in E["knoten"].items()]], env={**os.environ, "EINBAU_ZIEL": Z}, capture_output=True, text=True); print(r.stdout.strip(), r.stderr[-600:])
    if r.returncode: sys.exit(1)
    m = json.load(open(f)); N = {n["name"]: n for n in m["rig"]["nodes"]}; O = {n["name"]: n for n in old["rig"]["nodes"]}
    for n, l in E.get("behalten", {}).items():      # parts of the original which the game itself moves (a lab's scrolling screen)
        for tex, dz, c in l:
            for p in O[n]["parts"]:
                if (p.get("texture") or "").lower().endswith(tex): p = copy.deepcopy(p); p["positions"] = [round(v + (dz if i % 3 == 2 else 0), 4) for i, v in enumerate(p["positions"])]; p.update({"diffuse": [*c, 1], "emissive": [0, 0, 0]} if c else {}); N[n]["parts"].append(p)
    for n in E.get("leer", []): N[n]["parts"] = []
    for q in E["teile"].values():
        for p in (p for n in N.values() for p in n["parts"] if q.get("eigen") and f"/{q['textur']}/" in (p.get("maps") or {}).get("albedo", "")): p["ownGlow"] = True
    with open(f, "w") as o: json.dump(m, o, separators=(",", ":"))
    flat(f); c = {n["name"]: sum(len(p["indices"]) // 3 for p in n["parts"]) for n in m["rig"]["nodes"]}; print(ID, "triangles", sum(v for k, v in c.items() if k != "interior"), c); a = [v for n in E["knoten"] for p in N[n]["parts"] for v in p["positions"][2::3]]; print("lowest edge", min(a), "highest", max(a), "(each in its node's space)")
    if E.get("tueren"):
        for n, d in E["tueren"].items(): N[n]["transform"][9:] = [a + b for a, b in zip(N[n]["transform"][9:], d)]
        o = Z + f"{FAM}-offen/"; os.makedirs(o, exist_ok=True)
        with open(o + ID + ".json", "w") as q: json.dump(m, q, separators=(",", ":"))
        flat(o + ID + ".json")


def ao(only):
    step("ao", B + [T + "bau_ao.py", "--", FAM, *mine(only)], "ao.log")


def bild(views, look="Hd", tag="", trial=Z):
    def one(v):
        o = f"{D}studio/{tag or 'hd'}-{v}"; shutil.rmtree(o, ignore_errors=True); os.makedirs(o); c = run([G, "--path", R + "game", "res://scenes/Studio.tscn"], o + ".log", {"MACHINES_LOOK": look, "MACHINES_STUDIO": f"{o},{E['typ']}", "MACHINES_STUDIO_VIEW": v.replace("_", ","), **({"MACHINES_HD_TRIAL": trial} if look == "Hd" else {}), **({"MACHINES_STUDIO_RACES": "1"} if tag == "rassen" else {})}, 280)
        e = [l for l in open(o + ".log", encoding="utf8", errors="replace") if "ERROR" in l and "leaked" not in l and "RID" not in l]; f = glob.glob(f"{o}/*/*-{E['stufe']}-context.png") + glob.glob(f"{o}/*/*-{E['stufe']}-races.png"); print("studio", look, v, "code", c, "errors", len(e), (e or [""])[0][:200].strip(), [os.path.basename(x) for x in f], flush=True)
        for x in f: shutil.copy(x, f"{H}rad/bild/{FAM}-{tag + '-' if tag else ''}{'r-' if 'races' in x else ''}{v}.png")
    list(ThreadPoolExecutor(1).map(one, views))


for w in sys.argv[2:]:
    k, _, v = w.partition("="); k, _, p = k.partition(":"); views = v.split(",") if v else None
    if k == "bau": s, _, p = v.partition(":"); bau(s or "1024", p.split(",") if p else None)
    elif k == "lack": lack(p.split(",") if p else None)
    elif k == "ao": ao(p.split(",") if p else None)
    elif k == "setzen": setzen()
    elif k == "sicht": step("sicht", B + [T + "bau_sicht.py", "--", FAM, *(views or [])], "sicht.log")
    elif k == "bild": bild(views or ["35_25", "215_30", "0_8", "35_40"])
    elif k == "original": bild(views or ["35_25", "215_30", "0_8", "35_40"], "Original", "o")
    elif k == "offen": bild(views or ["20_8"], "Hd", "offen", Z + f"{FAM}-offen/")
    elif k == "rassen": bild(views or ["35_25"], "Hd", "rassen")
    else: sys.exit("unknown step " + w)
    if bad: sys.exit(f"stopped after {w}: {bad} failed")
