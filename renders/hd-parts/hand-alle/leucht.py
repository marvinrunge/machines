"""More glowing fields: a piece whose sources changed only in paint (or in shapes of the fine mesh) is built again beside the old one; if its game mesh and unwrap came out the same to the
last digit, its new maps take the old ones' place, and the machines need nothing but a new texture.   leucht.py bau <piece>...  |  mal <piece>...  |  alles <piece>...  |  kette <n> <piece>...
bau: probe_bau.py, rein.py, comparison, karten2, then into <piece>/bau (weit.npy stays: same mesh, same shade)      mal: paint into stufe/ by the copies malen.py werk makes
pieces that already belong to the installed models get a texture of their own (<name>-hand), so that nothing installed changes"""
import json, os, re, shutil, subprocess, sys, numpy as np
from concurrent.futures import ThreadPoolExecutor
R = "C:/Projekte/machines/"; H = R + "renders/hd-parts/"; A = H + "hand-alle/"; LOG = A + "log/"; sys.path.insert(0, H + "rad"); import schwer
IN = "drin" in sys.argv
def run(cmd, log): return subprocess.run(cmd, stdout=open(log, "w", encoding="utf8"), stderr=subprocess.STDOUT).returncode if IN else schwer.run(cmd, log)
B = "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe"; BL = [B, "-b", "--factory-startup", "--python-exit-code", "1", "-P"]
OLD = ("carrier1", "carrier2", "carrier3", "carrier5", "apc5", "kasten", "geo3", "turm1", "turm2", "turm3", "wacht3", "wacht4", "raketen4")
who = open(H + "rad/lackiere.py", encoding="utf8").read(); sh = open(H + "rad/lackiere.sh", encoding="utf8").read()
def unit(t):
    if "/" in t: return float(json.load(open(H + t.split("/")[0] + "/einheit.json", encoding="utf8"))["teile"][t.split("/")[1]].get("mass", .45))
    return float(re.search(r'"' + t + r'": \("[^"]+", ([\d.]+)', who).group(1))
def reach(t):
    m = None if "/" in t else re.search(r"\[" + t + r'\]="([\d.]+) ([\d.]+)"', sh); return m.groups() if m else (f"{unit(t) * .17:.3f}", f"{unit(t) * 1.05:.3f}")
tail = lambda f, *w: [l.strip()[:200] for l in open(f, encoding="utf8", errors="replace") if any(x in l for x in w)]


def bau(t):
    if t in ("hand-commander/rumpf5", "hand-commander/duese5"): return True      # copied pieces, never built again: leucht_c5.py changes their maps
    n = t.replace("/", "-"); src = H + t + ("/modell.py" if "/" in t else "/bau/modell.py"); P = A + "probe/" + t + "/bau/"; O = H + t + "/bau/"; L = LOG + "probe-" + n + ".log"
    if run(BL + [A + "probe_bau.py", "--", src, t, "2048"], L): return print(t, "BUILD FAILED", tail(L, "Error", ", line ")[-3:], flush=True)
    r = subprocess.run([sys.executable, H + "rad/rein.py", "hand-alle/probe/" + t], capture_output=True, text=True); r.returncode and print(t, r.stderr[-300:])
    same = True; g = [f for f in os.listdir(P) if f.endswith(".npz") and not f.startswith(("karten", "fremd"))]
    for f in g:
        if not os.path.exists(O + f): same = False; print(t, "no old", f); continue
        a, b = np.load(P + f), np.load(O + f)
        for k in ("p", "uv", "n"):
            if a[k].shape != b[k].shape or np.abs(a[k] - b[k]).max() > 2e-5: same = False; print(t, f, k, a[k].shape, b[k].shape, "" if a[k].shape != b[k].shape else float(np.abs(a[k] - b[k]).max()), flush=True)
    a, b = np.load(P + "karten.npz")["id"], np.load(O + "karten.npz")["id"]; print(t, "SAME MESH" if same else "OTHER MESH", "lamp", int((b == 6).sum()), "->", int((a == 6).sum()), "other paint", {i: int((a == i).sum()) - int((b == i).sum()) for i in range(11) if i != 6 and abs(int((a == i).sum()) - int((b == i).sum())) > 300} if a.shape == b.shape else (a.shape, b.shape), flush=True)
    if not same: return
    c = run([B, "-b", P + "szene.blend", "--python-exit-code", "1", "-P", H + "rad/mehr_karten.py", "--", P[:-1], *reach(t)], LOG + "probe-karten-" + n + ".log")
    if c: return print(t, "karten2 FAILED", tail(LOG + "probe-karten-" + n + ".log", "Error")[-2:], flush=True)
    for f in ("karten.npz", "karten2.npz", "szene.blend"): os.replace(P + f, O + f)
    shutil.rmtree(A + "probe/" + t); return True


def mal(t):
    n = t.replace("/", "-"); L = LOG + "mal-" + n + ".log"
    if "/" in t: j = json.load(open(H + t.split("/")[0] + "/einheit.json", encoding="utf8"))["teile"][t.split("/")[1]]; json.dump({"textur": j["textur"], "mass": unit(t), "toene": j.get("toene", {})}, open(H + t + "/bau/lack.json", "w"))
    c = run(BL + [A + "werk/rad/lackiere.py", "--", t, "zutaten", *(["as=-hand"] if t in OLD else [])], L); print(t, "painted", c, tail(L, "RESULT lack", "RESULT zut", "Error")[-1:], flush=True)


def alles(t):
    if bau(t): mal(t)


W = [w for w in sys.argv[2:] if w != "drin"]
if sys.argv[1] == "kette":      # leucht.py kette <n> <piece>...: groups of n pieces, each group one after the other in one slot of the queue
    n = int(W[0]); G = [W[1:][i:i + n] for i in range(0, len(W) - 1, n)]; list(ThreadPoolExecutor(2).map(lambda g: schwer.run([sys.executable, A + "leucht.py", "alles", "drin", *g], LOG + "kette-" + g[0].replace("/", "-") + ".log", timeout=1500), G))
else: [{"bau": bau, "mal": mal, "alles": alles}[sys.argv[1]](t) for t in W]
