"""A whole round in ONE place of the queue, one program after the other (the queue is long): kette.py <h|w> <step>...
  bau=<size>[:piece,...]  ao  lack[:piece,...]  setzen  bild=<az_el,...>  rassen=<az_el>  paar=<az_el>  gang=<az_el,...>  pose="<args>;<args>"   blatt (the sheets)
runs itself through rad/schwer.py; the same commands as rad/einheit.py uses"""
import glob, json, os, shutil, subprocess, sys
R = "C:/Projekte/machines/"; H = R + "renders/hd-parts/"; D = H + "hand-harvester/"; LOG = D + "log/"; B = H + "rad/bild/"; Z = H + "probe-hand/"
if os.environ.get("KETTE") != "1": sys.path.insert(0, H + "rad"); from schwer import run; sys.exit(run([sys.executable, *sys.argv], LOG + "kette-" + sys.argv[1] + ".txt", {"KETTE": "1"}, 1500))
BL = "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe"; G = "C:/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe"; F = ["-b", "--factory-startup", "--python-exit-code", "1", "-P"]
E = json.load(open(D + "einheit.json", encoding="utf8"))["teile"]; m = sys.argv[1]; ALL = ["rumpf", "bein"] if m == "h" else ["wrumpf", "wbein", "wleib"]; n, N, ref, other = {"h": (5, "harvester", "harvester/harvester-a", 4), "w": (6, "widow", "widow/widow-c", 3)}[m]; ID = lambda q: f"AGGRESSOR_{q}_ASSASSIN_LR_PLASMA_RIFLE_X2"
say = lambda *a: print(*a, flush=True)


def go(name, cmd, log, words=(), env=None):
    with open(LOG + log, "w", encoding="utf8") as f: c = subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT, env={**os.environ, **(env or {})}, cwd=H).returncode
    L = open(LOG + log, encoding="utf8", errors="replace").read().splitlines(); [say("   ", l.strip()[:330]) for l in L if any(w in l for w in words)]
    if c: say(name, "FAILED", c); [say("  ", l[:300]) for l in L[-8:]]; sys.exit(1)
    return L


def studio(o, trial, view, **env):
    o = B + o; shutil.rmtree(o, ignore_errors=True); os.makedirs(o); os.makedirs(trial, exist_ok=True)
    L = go("studio", [G, "--path", R + "game", "res://scenes/Studio.tscn"], "studio.log", env={"MACHINES_LOOK": "Hd", "MACHINES_STUDIO": o + ",ASSASSIN", "MACHINES_STUDIO_WIRED": "1", "MACHINES_STUDIO_VIEW": view.replace("_", ","), "MACHINES_HD_TRIAL": trial, **env})
    P = [p.replace("\\", "/") for p in glob.glob(o + "/**/*.png", recursive=True)]; say("studio", os.path.basename(o), "errors", sum("ERROR" in l and "leaked" not in l and "RID" not in l for l in L), "pictures", len(P)); return sorted(P)


def tiles(out, cols, px, L): go("sheet", [BL, "-b", "--factory-startup", "-P", H + "rad/kacheln.py", "--", B + out, str(cols), str(px), *L], "k.log"); say("sheet", B + out, len(L))


T = Z + f"bild-hand-harvester-{m}/"
def trial(): os.makedirs(T, exist_ok=True); [shutil.copy(Z + ID(q) + ".json", T) for q in (3, n)]


for w in sys.argv[2:]:
    k, _, v = w.partition("="); k, _, p = k.partition(":")
    if k == "bau":
        s, _, p = v.partition(":")
        for t in p.split(",") if p else ALL: os.makedirs(D + t + "/bau", exist_ok=True); go("bau " + t, [BL, *F, D + t + "/modell.py", "--", s], f"bau-{t}.log", ["RESULT tri", "RESULT panel"]); go("rein", [sys.executable, H + "rad/rein.py", "hand-harvester/" + t], "rein.log", ["RESULT"])
    elif k == "ao":
        go("ao", [sys.executable, D + "setzen.py", "ao", m], "setzen.log"); q = "hand-harvester/"
        for r in ([["1.5", q + "rumpf:aggressor-5-assassin-hand=hip,body", q + "bein:aggressor-5-assassin-leg-hand=l1t,l1s"]] if m == "h" else [["1.2", q + "wrumpf:aggressor-6-assassin-hand=hip,body", q + "wbein:aggressor-6-assassin-leg-hand=l1t,l1s"], ["1.2", q + "wleib:aggressor-6-assassin-abdomen=body"]]): go("ao", [BL, *F, H + "rad/weit_ao.py", "--", LOG + f"ao-{m}.json", *r], "ao.log", ["RESULT weit"])
    elif k == "lack":
        for t in p.split(",") if p else ALL:
            u = E[t]["mass"]; b = D + t + "/bau"; go("karten " + t, [BL, "-b", b + "/szene.blend", "--python-exit-code", "1", "-P", H + "rad/mehr_karten.py", "--", b, f"{u * .17:.3f}", f"{u * 1.05:.3f}"], f"karten-{t}.log")
            json.dump({"textur": E[t]["textur"], "mass": u, "toene": E[t].get("toene", {})}, open(b + "/lack.json", "w")); go("lack " + t, [BL, *F, H + "rad/lackiere.py", "--", "hand-harvester/" + t, "zutaten"], f"lack-{t}.log", ["RESULT lack"])
    elif k == "setzen": go("setzen", [sys.executable, D + "setzen.py", m], "setzen.log", ["triangles", "FAILED"])
    elif k == "bild":
        trial()
        for a in v.split(","): [shutil.copy(f, B + f"hand-harvester-neu{m}-{n}-{a}.png") for f in studio(f"hand-harvester-neu{m}-roh-{a}", T, a) if f.endswith(f"-{n}-context.png")]
    elif k == "paar":
        go("paar", [sys.executable, D + "paar.py", m], "paar.log"); [shutil.copy(f, B + f"hand-harvester-paar{m}-{v}.png") for f in studio(f"hand-harvester-paar{m}-roh-{v}", Z + f"bild-hand-harvester-paar-{m}/", v) if f.endswith(f"-{n}-context.png")]
    elif k == "ohne":      # without its guns: the closed mounts
        O = Z + f"bild-hand-harvester-ohne-{m}/"; os.makedirs(O, exist_ok=True); shutil.copy(Z + ID(3) + ".json", O); a = json.load(open(Z + ID(n) + ".json", encoding="utf8")); [q.update(parts=[]) for q in a["rig"]["nodes"] if q["name"].startswith("recoil")]; a["rig"]["animations"] = {}; json.dump(a, open(O + ID(n) + ".json", "w"))
        for b in v.split(","): [shutil.copy(f, B + f"hand-harvester-ohne{m}-{b}.png") for f in studio(f"hand-harvester-ohne{m}-roh-{b}", O, b) if f.endswith(f"-{n}-context.png")]
    elif k == "posebild":      # <phase>:<az_el>,... the poses pose.py wrote
        for q in v.split(","): p, a = q.split(":"); O = Z + f"bild-hand-harvester-pose/{p}/"; shutil.copy(Z + ID(3) + ".json", O); [shutil.copy(f, B + f"hand-harvester-pose-{p}-{a}.png") for f in studio("hand-harvester-pose-roh", O, a) if f.endswith(f"-{n}-context.png")]
    elif k == "rassen": trial(); L = [f for f in studio(f"hand-harvester-rassen{m}", T, v, MACHINES_STUDIO_RACES="1") if f.endswith("-races.png") and f"-{n}-" in f]; say(*L); s = L[0] + "@"; go("sheet", [BL, "-b", "--factory-startup", "-P", H + "hand-colossus/schild.py", "--", B + f"hand-{N}-rassen.png", "4", "900", s + "0:0:.5:.467=Rot", s + ".5:0:1:.467=Blau", s + "0:.5:.5:.967=Grün", s + ".5:.5:1:.967=Gelb"], "k.log")
    elif k == "gang":
        trial(); L = []
        for a in v.split(","): L += studio(f"hand-harvester-gang{m}-{a}", T, a, MACHINES_STUDIO_WALK=ID(n) + ",8")[:8]
        tiles(f"hand-{N}-gang.png", 4, 800, L)
    elif k == "pose":
        for a in v.split(";"): go("pose", [BL, "-b", "--factory-startup", "--python-exit-code", "1", "-P", D + "pose.py", "--", *a.split()], "pose.log", ["[", "hip height", "knee", "touching", "walk", "hinge"], {"STUFE": str(n)})
    elif k == "nah": o, px, *c = v.split(";"); go("nah", [BL, "-b", "--factory-startup", "-P", H + "hand-thresher/crop.py", "--", o, px, *c], "c.log")      # cuttings: out;px;picture:x0:y0:x1:y1;...
    elif k == "altpose":      # the present model in the same check, to compare
        go("altpose", [BL, "-b", "--factory-startup", "--python-exit-code", "1", "-P", D + "pose.py", "--", *v.split()], "altpose.log", ["[", "touching"], {"STUFE": str(n), "MODELL": next(p for p in (R + "classic/built/models/red/" + ID(n) + ".json", R + "classic/built/models/" + ID(n) + ".json", R + "classic/wired/models/red/" + ID(n) + ".json", R + "classic/wired/models/" + ID(n) + ".json") if os.path.exists(p))})
    elif k == "blatt":
        V = [B + f"hand-harvester-neu{m}-{n}-{a}.png" for a in ("35_25", "215_20", "0_5", "90_5")]; s = [BL, "-b", "--factory-startup", "-P", H + "hand-colossus/schild.py", "--"]; nm = N.capitalize(); go("sheet", [*s, B + f"hand-{N}.png", "4", "900", *[f"{f}={t}" for f, t in zip(V, (nm + " – schräg vorn", "schräg hinten", "vorn", "Seite"))]], "k.log")
        go("sheet", [*s, B + f"hand-{N}-vergleich.png", "4", "1000", R + f"renders/concepts/endgame/{ref}.png=Zeichnung", B + f"hand-harvester-alt-{n}-35_25.png=Original (Wired)", V[0] + "=neu gebaut", B + f"hand-harvester-paar{m}-0_10.png=neu neben " + {"h": "Thresher", "w": "Reaper 3"}[m]], "k.log"); say("sheets", N)
    else: sys.exit("unknown step " + w)
say("fertig")
