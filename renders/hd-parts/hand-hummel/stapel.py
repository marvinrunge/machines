"""stapel.py <lack|bild1|bild2|waffen|spiel>   several short runs one after the other in ONE place of the queue; start it through rad/schwer.py, never by itself
  lack: soft shade, wear maps and paint of the hull, then the trial models; bild1/bild2: Studio pictures; waffen: put together by HeroRig; spiel: the automatic mounts' scene in Wired"""
import glob, json, os, shutil, subprocess, sys, time
R = "C:/Projekte/machines/"; H = R + "renders/hd-parts/"; D = H + "hand-hummel/"; B = "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe"; G = "C:/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe"; P = H + "rad/bild/"; Z = H + "probe-hand/"; BL = [B, "-b", "--factory-startup", "--python-exit-code", "1", "-P"]


def run(name, cmd, env=None):
    t = time.time(); out = open(D + f"log/{name}.log", "w", encoding="utf8")
    try: c = subprocess.run(cmd, cwd=R, stdout=out, stderr=subprocess.STDOUT, env={**os.environ, **(env or {})}, timeout=420).returncode
    except subprocess.TimeoutExpired: c = 124
    out.close(); bad = [l for l in open(D + f"log/{name}.log", encoding="utf8", errors="replace") if "ERROR" in l and "leaked" not in l and "RID" not in l]; print(name, "code", c, "errors", len(bad), round(time.time() - t), "s", flush=True); return c


def setzen(*a): print(subprocess.run([sys.executable, D + "setzen.py", *a], capture_output=True, text=True).stdout[:20], flush=True)


def studio(which, views):
    T = Z + "bild-hand-hummel" + ("" if which == "hummel" else "-" + which)
    for v in views:
        o = P + f"hand-hummel-roh-{which}-{v}"; shutil.rmtree(o, ignore_errors=True); os.makedirs(o)
        run(f"bild-{which}-{v}", [G, "--path", "game", "res://scenes/Studio.tscn"], {"MACHINES_LOOK": "Hd", "MACHINES_STUDIO": o + ",BOSS", "MACHINES_STUDIO_WIRED": "1", "MACHINES_STUDIO_VIEW": v.replace("_", ","), "MACHINES_STUDIO_RACES": "1", "MACHINES_HD_TRIAL": T})
        for f in glob.glob(o + "/**/*-3-context.png", recursive=True): shutil.copy(f, P + f"hand-hummel-{which}-{v}.png")


w = sys.argv[1]; T = Z + "bild-hand-hummel-spiel/"; os.makedirs(T, exist_ok=True)
if w == "lack":
    b = D + "rumpf/bau"; u = .9
    if run("ao-rumpf", BL + [H + "rad/weit_ao.py", "--", D + "log/ao.json", "1.8", "hand-hummel/rumpf:administrator-4-boss-hand=body,head,ab"]) or run("karten-rumpf", [B, "-b", b + "/szene.blend", "--python-exit-code", "1", "-P", H + "rad/mehr_karten.py", "--", b, f"{u * .17:.3f}", f"{u * 1.05:.3f}"]): sys.exit(1)
    json.dump({"textur": "administrator-4-boss-hand", "mass": u, "toene": {}}, open(b + "/lack.json", "w")); c = run("lack-rumpf", BL + [H + "rad/lackiere.py", "--", "hand-hummel/rumpf", "zutaten"]); setzen(); setzen("leer"); setzen("kippen", "40"); sys.exit(c)
if w == "bild1": studio("hummel", ["35_25", "215_20", "0_5", "90_5"])
if w == "bild2": studio("leer", ["35_25", "215_20"]); studio("kipp", ["35_25", "90_5"])
if w == "waffen":
    shutil.copy(Z + "ADMINISTRATOR_4_BOSS.json", T)
    for n, l in (("leer", "-,-,-"), ("plasma", "PLASMA_CANNON1,PLASMA_CANNON1,HEAVY_BOLTER1"), ("puls", "PULSE_CANNON,HEAVY_BOLTER2,PLASMA_CANNON1")):
        for t in ("0", "150"): run(f"w-{n}-{t}", [G, "--path", "game"], {"MACHINES_LOOK": "Hd", "MACHINES_HERO_TURN": t, "MACHINES_HERO_SHOT": P + f"hand-hummel-w-{n}-{t}.png,boss4,{l}", "MACHINES_HD_TRIAL": T})
if w == "spiel":
    o = D + "spiel"; shutil.rmtree(o, ignore_errors=True); os.makedirs(o); shutil.copy(Z + "ADMINISTRATOR_4_BOSS.json", T)
    run("spiel", [G, "--path", "game", "--resolution", "1600x900", "--fixed-fps", "30"], {"MACHINES_WIRED": "1", "MACHINES_MAP": "m_green,m_green", "MACHINES_WIRED_PROFILE": o + "/wired.json", "MACHINES_WIRED_SCENE": o + ",autoguns", "MACHINES_LOOK": "Hd", "MACHINES_CLOCK": "noon", "MACHINES_WEATHER": "0", "MACHINES_HD_TRIAL": T})
    for f in glob.glob(o + "/commander7*") + glob.glob(o + "/manta7*"): os.remove(f)
