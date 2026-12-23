"""The Thresher's two loadouts in all races, 35_25 -> rad/bild/hand-alle-roh/alle-<ID>-35_25-<race>.png (own folder, see hand-thresher/s.sh)"""
import glob, os, shutil, subprocess, sys
H = "C:/Projekte/machines/renders/hd-parts/"; G = "C:/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe"; Z = H + "probe-hand/"; P = "AGGRESSOR_4_ASSASSIN_LR_"
for w in ("PLASMA_RIFLE", "AUTO_CANNON"):
    T = H + f"hand-alle/th-{w}/"; O = H + f"rad/bild/hand-alle-roh/tmp-th-{w}"; os.makedirs(T, exist_ok=True); os.makedirs(O, exist_ok=True); shutil.copy(Z + P + w + "_X2.json", T + P + "PLASMA_RIFLE_X2.json"); shutil.copy(Z + "AGGRESSOR_3_ASSASSIN_LR_PLASMA_RIFLE_X2.json", T)
    e = dict(os.environ, MACHINES_LOOK="Hd", MACHINES_STUDIO=O + ",ASSASSIN", MACHINES_STUDIO_WIRED="1", MACHINES_STUDIO_VIEW="35,25", MACHINES_STUDIO_RACES="1", MACHINES_HD_TRIAL=T); L = H + f"hand-alle/log/th-{w}.log"
    c = subprocess.run([sys.executable, H + "rad/schwer.py", L, G, "--path", "C:/Projekte/machines/game", "res://scenes/Studio.tscn"], env=e).returncode
    print(w, "code", c, "errors", sum("ERROR" in l and "leaked" not in l and "RID" not in l for l in open(L, encoding="utf8", errors="replace")), *[os.path.relpath(f, O) for f in glob.glob(O + "/**/*-4-*.png", recursive=True)])
