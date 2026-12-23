"""Showroom pictures of one machine's HD look in given paint: halle.py <out> <ID, or a default loadout's ID=the ID to stand in its place> <degrees> <paint: race,main,second,metal,age,energy,glow> ...(groups of four)   -> rad/bild/hand-alle-roh/<out>.png"""
import os, shutil, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad"); from schwer import run
R = "C:/Projekte/machines/"; H = R + "renders/hd-parts/"; G = "C:/Godot/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64/Godot_v4.7.2-stable_mono_win64_console.exe"; A = sys.argv[1:]


def one(j):
    out, ID, deg, paint = j; log = H + f"hand-alle/log/halle-{out}.log"; f = H + f"rad/bild/hand-alle-roh/{out}.png"
    T = H + "probe-hand/"
    if "=" in ID: ID, o = ID.split("="); T = H + f"hand-alle/log/halle-{out}/"; os.makedirs(T, exist_ok=True); shutil.copy(H + f"probe-hand/{o}.json", T + ID + ".json")
    c = run([G, "--path", R + "game", "--resolution", "1200x1000", "res://scenes/Showroom.tscn"], log, {"MACHINES_SHOWROOM": ID, "MACHINES_SHOWROOM_AT": f"1,3,{deg}", "MACHINES_SHOWROOM_PAINT": paint, "MACHINES_SCREENSHOT": f, "MACHINES_HD_TRIAL": T}, 300)
    e = [x for x in open(log, encoding="utf8", errors="replace") if "ERROR" in x and "leaked" not in x and "RID" not in x]; print(out, "code", c, "errors", len(e), (e or [""])[0][:200].strip(), os.path.exists(f), flush=True)


list(ThreadPoolExecutor(2).map(one, [A[i:i + 4] for i in range(0, len(A), 4)]))
