"""A whole round in ONE place of the queue: kette.py <step>...      (after hand-harvester/kette.py)
  bau=<size>[:wanne,turm]  ao  lack[:piece]  setzen  bild=<az_el,...>  alt=<az_el>  ohne=<az_el>  paar=<az_el>  rassen=<az_el>  nah=<out>;<px>;<picture>:x0:y0:x1:y1;...  blatt"""
import glob, json, os, shutil, subprocess, sys
R = "C:/Projekte/machines/"; H = R + "renders/hd-parts/"; D = H + "hand-colossus/"; LOG = D + "log/"; B = H + "rad/bild/"; Z = H + "probe-hand/"
if os.environ.get("KETTE") != "1": sys.path.insert(0, H + "rad"); from schwer import run; sys.exit(run([sys.executable, *sys.argv], LOG + "kette.txt", {"KETTE": "1"}, 1500))
BL = "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe"; G = "C:/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe"; F = ["-b", "--factory-startup", "--python-exit-code", "1", "-P"]
ID, B4 = "AGGRESSOR_5_BALLISTA_LRT_MULTI_LAUNCHER2_X3", "AGGRESSOR_4_BALLISTA_LR_MULTI_LAUNCHER2_X2"; TEX = {"wanne": "aggressor-5-ballista-rumpf-hand", "turm": "aggressor-5-ballista-turm-hand"}; U = 1.2; T = Z + "bild-hand-colossus/"
say = lambda *a: print(*a, flush=True)


def go(name, cmd, log, words=(), env=None):
    with open(LOG + log, "w", encoding="utf8") as f: c = subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT, env={**os.environ, **(env or {})}, cwd=H).returncode
    L = open(LOG + log, encoding="utf8", errors="replace").read().splitlines(); [say("   ", l.strip()[:420]) for l in L if any(w in l for w in words)]
    if c: say(name, "FAILED", c); [say("  ", l[:300]) for l in L[-8:]]; sys.exit(1)
    return L


def studio(o, trial, view, **env):
    o = B + o; shutil.rmtree(o, ignore_errors=True); os.makedirs(o); os.makedirs(trial, exist_ok=True)
    L = go("studio", [G, "--path", R + "game", "res://scenes/Studio.tscn"], "studio.log", env={"MACHINES_LOOK": "Hd", "MACHINES_STUDIO": o + ",BALLISTA", "MACHINES_STUDIO_WIRED": "1", "MACHINES_STUDIO_VIEW": view.replace("_", ","), "MACHINES_HD_TRIAL": trial, **env})
    P = [p.replace("\\", "/") for p in glob.glob(o + "/**/*.png", recursive=True)]; say("studio", os.path.basename(o), "errors", sum("ERROR" in l and "leaked" not in l and "RID" not in l for l in L), "pictures", len(P)); return sorted(P)


def trial(): os.makedirs(T, exist_ok=True); [shutil.copy(Z + q + ".json", T) for q in (ID, B4)]
def keep(P, to): L = [f for f in P if f.endswith("-5-context.png")]; say(*[os.path.basename(f) for f in P][:0 if L else 40]); [shutil.copy(f, B + to) for f in L]


for w in sys.argv[1:]:
    k, _, v = w.partition("="); k, _, p = k.partition(":")
    if k == "bau":
        s, _, p = v.partition(":")
        for t in p.split(",") if p else TEX: os.makedirs(D + t + "/bau", exist_ok=True); go("bau " + t, [BL, *F, D + t + "/modell.py", "--", s], f"bau-{t}.log", ["RESULT tri", "RESULT panel"]); go("rein", [sys.executable, H + "rad/rein.py", "hand-colossus/" + t], "rein.log", ["RESULT"])
    elif k == "ao": go("ao", [sys.executable, D + "setzen.py", "ao"], "setzen.log"); go("ao", [BL, *F, H + "rad/weit_ao.py", "--", LOG + "ao.json", "2.2", "hand-colossus/wanne:" + TEX["wanne"] + "=hip,r_trs", "hand-colossus/turm:" + TEX["turm"] + "=turm", "with=hip+turm"], "ao.log", ["RESULT weit"])
    elif k == "lack":
        for t in p.split(",") if p else TEX: b = D + t + "/bau"; go("karten " + t, [BL, "-b", b + "/szene.blend", "--python-exit-code", "1", "-P", H + "rad/mehr_karten.py", "--", b, f"{U * .17:.3f}", f"{U * 1.05:.3f}"], f"karten-{t}.log"); json.dump({"textur": TEX[t], "mass": U, "toene": {}}, open(b + "/lack.json", "w")); go("lack " + t, [BL, *F, H + "rad/lackiere.py", "--", "hand-colossus/" + t, "zutaten"], f"lack-{t}.log", ["RESULT lack"])
    elif k == "drehung": go("drehung", [BL, *F, D + "drehung.py"], "drehung.log", ["RESULT"])
    elif k == "setzen": go("setzen", [sys.executable, D + "setzen.py"], "setzen.log", ["triangles", "FAILED"])
    elif k == "bild": trial(); [keep(studio(f"hand-colossus-roh-{a}", T, a), f"hand-colossus-neu-{a}.png") for a in v.split(",")]
    elif k == "alt": O = Z + "bild-hand-colossus-alt/"; os.makedirs(O, exist_ok=True); shutil.copy(Z + B4 + ".json", O); [keep(studio(f"hand-colossus-alt-roh-{a}", O, a), f"hand-colossus-alt-{a}.png") for a in v.split(",")]      # the present model: none of ours in the trial folder
    elif k in ("ohne", "paar"):
        O = Z + f"bild-hand-colossus-{k}/"; os.makedirs(O, exist_ok=True); shutil.copy(Z + B4 + ".json", O); a = json.load(open(Z + ID + ".json", encoding="utf8")); N = a["rig"]["nodes"]
        if k == "ohne": [q.update(parts=[]) for q in N if q["name"].startswith("mult")]
        else:
            b = json.load(open(Z + B4 + ".json", encoding="utf8")); c = len(N)
            for q in b["rig"]["nodes"]:
                if q["parent"] < 0: q["transform"][10] += 14.5
                else: q["parent"] += c
                N.append(q)
        json.dump(a, open(O + ID + ".json", "w")); [keep(studio(f"hand-colossus-{k}-roh-{x}", O, x), f"hand-colossus-{k}-{x}.png") for x in v.split(",")]
    elif k == "rassen": trial(); L = [f for f in studio("hand-colossus-rassen-roh", T, v, MACHINES_STUDIO_RACES="1") if f.endswith("-races.png") and "-5-" in f]; say(*L); s = L[0] + "@"; go("blatt", [BL, "-b", "--factory-startup", "-P", D + "schild.py", "--", B + "hand-colossus-rassen.png", "4", "900", s + "0:0:.5:.467=Rot", s + ".5:0:1:.467=Blau", s + "0:.5:.5:.967=Grün", s + ".5:.5:1:.967=Gelb"], "k.log")
    elif k == "nah": o, px, *c = v.split(";"); go("nah", [BL, "-b", "--factory-startup", "-P", H + "hand-thresher/crop.py", "--", o, px, *c], "c.log")
    elif k == "blatt":
        V = [B + f"hand-colossus-neu-{a}.png" for a in ("35_25", "215_20", "0_5", "90_5")]; s = [BL, "-b", "--factory-startup", "-P", D + "schild.py", "--"]; go("blatt", [*s, B + "hand-colossus.png", "4", "900", *[f"{f}={t}" for f, t in zip(V, ("Colossus – schräg vorn", "schräg hinten", "vorn", "Seite"))]], "k.log")
        go("blatt", [*s, B + "hand-colossus-vergleich.png", "4", "1000", R + "renders/concepts/endgame/colossus/colossus-g.png=Zeichnung", B + "hand-colossus-alt-35_25.png=Original (Wired)", V[0] + "=neu gebaut", B + "hand-colossus-paar-0_10.png=neu neben Ballista 4"], "k.log")
    else: sys.exit("unknown step " + w)
say("fertig")
