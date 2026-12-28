"""Several pictures one after the other in ONE place of the queue:  rad/schwer.py <log> python hand-phantom/stapel.py <run>...
 run = neu:<az_el>[:races] | paar:<az_el> (Studio) | <WEAPON or leer>[-vorn] (the game's own seating) | <LEFT>+<RIGHT>:<turn>. Pictures newer than the model stay; at most 7 a call (another's turn comes soon)"""
import glob, os, shutil, subprocess, sys
H = "C:/Projekte/machines/renders/hd-parts/"; G = "C:/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe"; B = H + "rad/bild/hand-phantom-"; M = H + "probe-hand/SPY_LOCATOR_6.json"; done = 0
fresh = lambda f: os.path.exists(f) and os.path.getmtime(f) > os.path.getmtime(M)


def godot(env, log, *a):
    try: subprocess.run([G, "--path", "C:/Projekte/machines/game", *a], stdout=open(log, "w", encoding="utf8"), stderr=subprocess.STDOUT, env={**os.environ, "MACHINES_LOOK": "Hd", **env}, timeout=150, cwd="C:/Projekte/machines")
    except subprocess.TimeoutExpired: print("TIMEOUT", log)
    return sum("ERROR" in l and "leaked" not in l and "RID" not in l for l in open(log, encoding="utf8", errors="replace"))


for a in sys.argv[1:]:
    if done >= 7: print("more to do"); break
    if a[:4] in ("neu:", "paar"):
        w, v, *r = a.split(":"); o = B + f"{w}-{v}.png"; raw = B + f"roh-{w}-{v}"; T = H + f"probe-hand/bild-hand-phantom-{w}"
        if fresh(o) and (not r or fresh(raw + "/ok")): continue
        os.makedirs(T, exist_ok=True); os.makedirs(raw, exist_ok=True)
        for n in ("6", "5") if w == "neu" else ("5",): shutil.copy(H + f"probe-hand/SPY_LOCATOR_{n}.json", T)
        e = godot({"MACHINES_STUDIO": raw + ",SPY_LOCATOR", "MACHINES_STUDIO_WIRED": "1", "MACHINES_STUDIO_VIEW": v.replace("_", ","), "MACHINES_STUDIO_RACES": "1" if r else "", "MACHINES_HD_TRIAL": T}, raw + ".log", "res://scenes/Studio.tscn")
        f = max(glob.glob(raw + "/**/*-6-context.png", recursive=True), key=os.path.getmtime, default=None); f and shutil.copyfile(f, o); r and open(raw + "/ok", "w").close()
    else:
        n = a.replace("+", "-").replace(":", "-"); o = B + f"held-{n}.png"; x, _, t = a.partition(":"); front = x.endswith("-vorn"); x = x.removesuffix("-vorn"); l, _, q = x.partition("+"); q = q or l
        if fresh(o): continue
        g = lambda s: "-" if s == "leer" else s
        e = godot({"MACHINES_HERO_RACE": "red", "MACHINES_HERO_SHOT": f"{o},phantom6,{g(l)},{g(q)},-", "MACHINES_HERO_TURN": t or ("-35" if front else "0"), "MACHINES_HERO_RISE": "3" if front else "22", "MACHINES_HD_TRIAL": H + "probe-hand"}, o[:-4] + ".log")
    done += 1; print(a, "errors", e, "" if fresh(o) else "NO PICTURE", flush=True)
else: print("ALLES")
