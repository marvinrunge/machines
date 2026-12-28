"""studio.py <TYPE>@<az_el>...   Studio pictures (HD, trial folder BASIS or probe-hand) -> rad/bild/hand-wired-roh/studio-<TYPE>-<az_el>/"""
import glob, os, subprocess, sys
H = "C:/Projekte/machines/renders/hd-parts/"; G = "C:/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe"
for a in sys.argv[1:]:
    t, v = a.split("@"); o = H + f"rad/bild/hand-wired-roh/studio-{t}-{v}"; L = o + ".log"
    e = dict(os.environ, MACHINES_LOOK="Hd", MACHINES_STUDIO=o + "," + t, MACHINES_STUDIO_WIRED="1", MACHINES_STUDIO_VIEW=v.replace("_", ","), MACHINES_HD_TRIAL=os.environ.get("BASIS", H + "probe-hand"))
    c = subprocess.run([G, "--path", "C:/Projekte/machines/game", "res://scenes/Studio.tscn"], env=e, stdout=open(L, "w"), stderr=subprocess.STDOUT, timeout=170).returncode
    q = [l for l in open(L, encoding="utf8", errors="replace") if "ERROR" in l and "leaked" not in l and "RID" not in l]; print("studio", a, "code", c, "errors", len(q), "pictures", len(glob.glob(o + "/**/*.png", recursive=True)), flush=True)
