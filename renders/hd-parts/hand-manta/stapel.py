"""stapel.py <lack|bild1|bild2|gang>   several short runs one after the other in ONE place of the queue; start it through rad/schwer.py, never by itself (stapel.sh does)"""
import glob, json, os, shutil, subprocess, sys, time
R = "C:/Projekte/machines/"; H = R + "renders/hd-parts/"; D = H + "hand-manta/"; B = "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe"; G = "C:/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe"; P = H + "rad/bild/"; BL = [B, "-b", "--factory-startup", "--python-exit-code", "1", "-P"]; T0 = time.time()
I = "AGGRESSOR_5_NINJA_L_MULTI_LAUNCHER7_T_GORILLA_PUNCH_R_MULTI_LAUNCHER7"      # the Manta stands in the Gorilla's place, the Studio lists only the game's own machines


def run(name, cmd, cwd=H, env=None):
    left = 860 - (time.time() - T0)
    if left < 60: print(name, "left out, no time"); return 1
    t = time.time(); f = D + f"log/{name}.log"; out = open(f, "w", encoding="utf8")
    try: c = subprocess.run(cmd, cwd=cwd, stdout=out, stderr=subprocess.STDOUT, env={**os.environ, **(env or {})}, timeout=min(left, 420)).returncode
    except subprocess.TimeoutExpired: c = 124
    out.close(); L = open(f, encoding="utf8", errors="replace").read().split("\n"); print(name, "code", c, "errors", sum("ERROR" in l and "leaked" not in l and "RID" not in l for l in L), round(time.time() - t), "s", flush=True); [print("  ", l[:420]) for l in L if l.startswith(("RESULT weit", "RESULT lack", "RESULT walk", "RESULT turn", "RESULT st", "RESULT rest", "Error"))]; return c


def setzen(*a): r = subprocess.run([sys.executable, D + "setzen.py", *a], capture_output=True, text=True); print(r.stdout[:500], r.stderr[-300:], flush=True)


def studio(s, v, races="", frames=0):
    t = H + "probe-hand/bild-hand-manta-" + s; os.makedirs(t, exist_ok=True); shutil.copy(H + "probe-hand/AGGRESSOR_7_MANTA.json" if s == "haupt" else D + f"log/{s}.json", f"{t}/{I}.json"); o = P + f"hand-manta-roh-{'gang' if frames else s}-{v}"; shutil.rmtree(o, ignore_errors=True); os.makedirs(o)
    run(f"bild-{s}-{v}", [G, "--path", "game", "res://scenes/Studio.tscn"], R, {"MACHINES_LOOK": "Hd", "MACHINES_STUDIO": o + ",NINJA", "MACHINES_STUDIO_VIEW": v.replace("_", ","), "MACHINES_STUDIO_RACES": races, "MACHINES_STUDIO_WALK": f"{I},{frames}" if frames else "", "MACHINES_HD_TRIAL": t})
    if not frames:
        for f in glob.glob(o + "/*/*-5-context.png"): shutil.copy(f, P + f"hand-manta-{s}{'-rassen' if races else ''}-{v}.png")


w = sys.argv[1]; Y = {"rumpf": ("aggressor-7-manta-hand", .8, "hip,head"), "bein": ("aggressor-7-manta-leg-hand", .62, "r_thigh,r_shin,r_toe"), "waffen": ("aggressor-7-manta-weapon-hand", .4, "l_gun,recoil,auto1_turn,auto1_lift,auto3_turn,auto3_lift")}
if w == "bau":
    for t in ("rumpf", "bein"):
        if run("bau-" + t, BL + [D + t + "/modell.py", "--", "2048"]): sys.exit(1)
        subprocess.run([sys.executable, H + "rad/rein.py", "hand-manta/" + t])
if w == "lack":
    setzen("ao"); c = run("ao", BL + [H + "rad/weit_ao.py", "--", D + "log/ao.json", "1.5", *[f"hand-manta/{t}:{x}={n}" for t, (x, u, n) in Y.items()]])
    for t, (x, u, n) in Y.items():
        b = D + t + "/bau"; c = c or run("karten-" + t, [B, "-b", b + "/szene.blend", "--python-exit-code", "1", "-P", H + "rad/mehr_karten.py", "--", b, f"{u * .17:.3f}", f"{u * 1.05:.3f}"])
        if not c: json.dump({"textur": x, "mass": u, "toene": {}}, open(b + "/lack.json", "w")); c = run("lack-" + t, BL + [H + "rad/lackiere.py", "--", "hand-manta/" + t, "zutaten"])
    if not c: setzen(); subprocess.run([sys.executable, D + "paar.py"])
    sys.exit(c)
if w == "bild1": run("stoss", BL + [D + "stoss.py"]); [studio("haupt", v) for v in ("35_25", "215_20", "0_5", "90_5")]
if w == "bild2": studio("leer", "35_25"); studio("leer", "215_20"); studio("waffen2", "35_25"); studio("paar", "35_20")
if w == "gang": studio("haupt", "60_8", frames=40); studio("haupt", "0_5", frames=40)
if w == "rassen": studio("haupt", "35_25", "1")
