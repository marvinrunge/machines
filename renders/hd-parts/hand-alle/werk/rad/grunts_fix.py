import re
H = "C:/Projekte/machines/renders/hd-parts/"


def ed(f, *ab):
    r = open(H + f, encoding="utf8", newline="").read()
    for a, b in ab: assert r.count(a) == 1, (f, a[:60], r.count(a)); r = r.replace(a, b)
    f.endswith(".py") and compile(r, f, "exec"); open(H + f, "w", encoding="utf8", newline="").write(r)


r = open(H + "grunt2/bau/modell.py", encoding="utf8").read()      # the half made edit of the last run
r = re.sub(r"\n\s*; F = B\.Frame\(\(0, s \* \.60, 0\)", "\n        F = B.Frame((0, s * .60, 0)", r); compile(r, "grunt2", "exec"); open(H + "grunt2/bau/modell.py", "w", encoding="utf8").write(r)
ed("grunt3/bau/modell.py", ("R(.006, s * .66), R(.006, s * .76), R(.07, s * .83)", "R(.075, s * .52), R(.075, s * .76), R(.115, s * .83)"), ("P = at_(.12)", "P = at_(.155)"), ("top(-.02) - .13", "top(-.02) - .165"),
   (".45, .56, .06", ".41, .50, .06"), (".42, .045", ".38, .045"), (".505 * math.cos", ".455 * math.cos"), (".505 * math.sin", ".455 * math.sin"), ("(.30, -.58), (1.30, -.58), (.12, .16), (1.42, -.38)", "(.30, -.557), (1.25, -.557), (.10, .125), (1.40, -.405)"))
# an arm on one side only must not shade the mirrored hull: the soft shade is baked from models that have no such arm
ed("rad/grunts.py", ('    mixed(node(m, "fplat")["parts"])', '    if "ohne-arm" in sys.argv: job = [",".join(s for s in j.split(",") if "/arm:" not in s) for j in job]; Z = H + "probe-grunts/ao/"; os.makedirs(Z, exist_ok=True)\n    mixed(node(m, "fplat")["parts"])'))
ed("rad/grunts.sh", ('"$BP" rad/grunts.py > grunt1/bau/einbau.log 2>&1', '"$BP" rad/grunts.py ohne-arm > grunt1/bau/einbau.log 2>&1'), ("-- $Z/$1.json", "-- $Z/ao/$1.json"))
