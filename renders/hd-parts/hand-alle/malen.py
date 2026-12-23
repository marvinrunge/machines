"""Clean rims (rein.py), new paint and the family's own light, for hand-built pieces, without ever leaving a half written texture: the paint programs run as copies whose
texture folder is hand-alle/stufe/, finished pictures are then put in place one by one with os.replace.
  malen.py werk                       copies the programs with the other folder
  malen.py [ohne-rein] mal <piece>... rein + paint into stufe/          (piece: hand-dozer/hull, grunt1 ...)
  malen.py licht <family>...          the family's own light, in stufe/
  malen.py ab <texture>...|alle       from stufe/ into classic/meshy/textures"""
import glob, json, os, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
R = "C:/Projekte/machines/"; H = R + "renders/hd-parts/"; A = H + "hand-alle/"; W = A + "werk/"; S = A + "stufe/"; X = R + "classic/meshy/textures/"; LOG = A + "log/"
sys.path.insert(0, H + "rad"); from schwer import run
BL = ["C:/Program Files/Blender Foundation/Blender 5.2/blender.exe", "-b", "--factory-startup", "--python-exit-code", "1", "-P"]; OWN = {"grunt1": "aggressor-1-grunt-hand", "grunt2": "aggressor-2-grunt-hand", "grunt3": "aggressor-3-grunt-hand", "bolter": "grunt-bolter-hand", "hbolter": "grunt-heavy-bolter-hand"}
LIGHT = {"hand-overseer": ("licht.py", 0), "hand-knights45": ("gruen.py", 1), "hand-commander": ("licht.py", 0), "hand-reaper": ("gruen.py", 1), "hand-boss": ("licht.py", 0), "hand-gruntwaffen": ("nach.py", 0)}
tex = lambda t: OWN.get(t) or json.load(open(H + t.split("/")[0] + "/einheit.json", encoding="utf8"))["teile"][t.split("/")[1]]["textur"]


def werk():
    for f in glob.glob(H + "rad/*.py") + [H + f"{k}/{v[0]}" for k, v in LIGHT.items()]:
        s = open(f, encoding="utf8").read(); s = s.replace("classic/meshy/textures/", "renders/hd-parts/hand-alle/stufe/").replace('renders/hd-parts/rad"', 'renders/hd-parts/hand-alle/werk/rad"').replace('H + "rad"', 'H + "hand-alle/werk/rad"').replace('H + "hand-overseer/licht.py"', 'H + "hand-alle/werk/hand-overseer/licht.py"')
        o = W + f[len(H):].replace("\\", "/"); os.makedirs(os.path.dirname(o), exist_ok=True); open(o, "w", encoding="utf8").write(s)


def one(t):
    n = t.replace("/", "-"); r = ""
    if REIN: q = subprocess.run([sys.executable, H + "rad/rein.py", t], capture_output=True, text=True); r = (q.stdout + q.stderr[-300:]).strip(); assert q.returncode == 0, r
    if "/" in t and not os.path.exists(H + t + "/bau/lack.json"): sys.exit("no lack.json " + t)
    c = run(BL + [W + "rad/lackiere.py", "--", t, "zutaten"], LOG + n + ".log"); l = [x.strip()[:150] for x in open(LOG + n + ".log", encoding="utf8", errors="replace") if "RESULT" in x or "Error" in x and "HIP" not in x]; print(t, tex(t), "code", c, "|", r[len("RESULT clean "):], "|", l[-1] if l else "", flush=True)


REIN = "ohne-rein" not in sys.argv; a = [x for x in sys.argv[1:] if x != "ohne-rein"]
if a[0] == "werk": werk()
elif a[0] == "mal": list(ThreadPoolExecutor(2).map(one, a[1:]))
elif a[0] == "licht":
    for f in a[1:]:
        p, bl = LIGHT[f]; c = run((BL + [W + f + "/" + p]) if bl else [sys.executable, W + f + "/" + p, "licht"], LOG + f + "-licht.log"); print(f, "light", c, " ".join(x.strip()[:110] for x in open(LOG + f + "-licht.log", encoding="utf8", errors="replace") if c or "RESULT" in x or not bl), flush=True)
elif a[0] == "ab":
    for t in (sorted(os.listdir(S)) if a[1] == "alle" else a[1:]):
        for f in os.listdir(S + t): shutil.copyfile(S + t + "/" + f, X + t + "/neu-" + f + ".tmp"); os.replace(X + t + "/neu-" + f + ".tmp", X + t + "/" + f)
        print("in place", t, len(os.listdir(S + t)))
