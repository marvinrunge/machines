"""Studio pictures of the trial models, every loadout: studio.py <out prefix> <views 35_25,...> [races] [only=<text in ID>,...] [quelle=<folder>]  -> rad/bild/hand-alle-roh/<prefix>-<ID>-<view>[-races].png
A level's default loadout is the slot; every other one is put in its place in a trial folder of its own (the towers know no other way)."""
import glob, os, re, shutil, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad"); from schwer import run
R = "C:/Projekte/machines/"; H = R + "renders/hd-parts/"; G = "C:/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe"; OUT = H + "rad/bild/hand-alle-roh/"; os.makedirs(OUT, exist_ok=True)
pre, views = sys.argv[1], sys.argv[2].split(","); races = "races" in sys.argv; only = [x for a in sys.argv if a.startswith("only=") for x in a[5:].split(",")]; Q = next((a[7:] for a in sys.argv if a.startswith("quelle=")), H + "probe-hand/")
SLOT = {}      # (type, level) -> default ID
for l in open(R + "classic/models.txt"):
    w = l.split()
    if not w or w[0] not in ("MACHINE", "CONSTRUCTION"): continue
    ID = "_".join(w[1:]); typ = w[3] if w[1] in ("AGGRESSOR", "ADMINISTRATOR", "CONSTRUCTOR", "TECHNICIAN", "MISSILE_EMPLACEMENT") else w[1]; SLOT.setdefault((typ, w[2]), ID)
def slot(ID):
    if ID == "GEO_LOCATOR_1_WIRED": return "GEO_LOCATOR", "1"
    w = re.match(r"(AGGRESSOR|ADMINISTRATOR|CONSTRUCTOR|TECHNICIAN|MISSILE_EMPLACEMENT)_(\d)_(LAB_TECH|TECH_BOY|BRAIN_BOX|[A-Z]+)", ID)
    if w: return w[3], w[2]
    w = re.match(r"([A-Z_]+)_(\d)$", ID); return (w[1], w[2]) if w else ("?", "0")
by = {}
for f in sorted(x for x in glob.glob(Q + "*.json") if "FACTORY" not in x and "VORSTUFE" not in x):
    ID = os.path.basename(f)[:-5]; t, l = slot(ID)
    if (t, l) not in SLOT or (only and not any(o in ID for o in only)): (t, l) not in SLOT and print("no slot", ID); continue
    by.setdefault(t, {}).setdefault(l, []).append(ID)
jobs = []
for t, ls in by.items():
    for i in range(max(map(len, ls.values()))): jobs += [(t, i, {l: x[i] for l, x in ls.items() if i < len(x)}, v) for v in views]
bad = 0


def one(a):
    global bad; t, i, s, v = a; d = H + f"hand-alle/log/{pre}-{t}-{i}-{v}/"; o = OUT + f"tmp-{pre}-{t}-{i}-{v}"
    for q in (d, o): shutil.rmtree(q, ignore_errors=True); os.makedirs(q)
    [shutil.copy(Q + ID + ".json", d + SLOT[t, l] + ".json") for l, ID in s.items()]; log = H + f"hand-alle/log/{pre}-{t}-{i}-{v}.log"
    c = run([G, "--path", R + "game", "res://scenes/Studio.tscn"], log, {"MACHINES_LOOK": "Hd", "MACHINES_STUDIO": f"{o},{t}", "MACHINES_STUDIO_VIEW": v.replace("_", ","), "MACHINES_HD_TRIAL": d, **({"MACHINES_STUDIO_RACES": "1"} if races else {})}, 400)
    e = [x for x in open(log, encoding="utf8", errors="replace") if "ERROR" in x and "leaked" not in x and "RID" not in x]; bad += len(e) + (c != 0); print(t, i, v, "code", c, "errors", len(e), (e or [""])[0][:200].strip(), flush=True)
    for k in ("context", "races"):
        for f in glob.glob(o + f"/*/*-{k}.png"):
            l = os.path.basename(f)[:-len(k) - 5].split("-")[-1]
            if l in s: shutil.move(f, OUT + f"{pre}-{s[l]}-{v}{'-races' if k == 'races' else ''}.png")
    shutil.rmtree(o, ignore_errors=True); shutil.rmtree(d, ignore_errors=True)


one(jobs[0]); list(ThreadPoolExecutor(2).map(one, jobs[1:])); print("ENDE", len(jobs), "bad", bad)
