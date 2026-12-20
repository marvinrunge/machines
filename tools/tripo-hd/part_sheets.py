"""Any machine taken apart into the pieces its rig moves, each as a reference sheet for Gemini: the first step of an HD
remake (user 2026-12-06: "das brauchen wir perspektivisch für alle Einheiten, die wir in HD neu machen … z.B. Reaper
auch die Beine einzeln etc. … so bekommen wir die besten Ergebnisse für das Rework und die Übernahme der alten
Animationen"). From the rig it finds
- the hull: everything that is left once the rest is taken off;
- each weapon with its arm or mount up to the body;
- what it moves on: each leg (thigh, shin, toe), each track unit (side plate and belt), each wheel, each hover pod;
- each arm (with its wrist, claws or fingers) and each wing (with its fan, flaps or turbine).
The eye box is a piece of its own (fplat; until 2026-12-07 it was left out and stayed the original game's): its box
is redrawn to the design, its eyes stay the original's, which fit_piece.py keeps. Pieces of the same shape (a left and a right leg,
the front and the back leg, two equal guns) get one sheet, which the others share. Each sheet's nodes go through
export_overhauled.py (the Overhauled look, baked on a fresh unwrap, every node its own object so its pivot and the old
animation still fit) and sheet_glb.py (2x2: front, side, back, other side); with --gemini, gemini.py redraws each from
prompts/hull.txt or prompts/part.txt.

A piece that stands slanted on the machine (a leg reaching out at a corner) is turned straight for its sheet, so its
views are a true end view and a true profile (user 2026-12-07: "die Beine sind noch etwas falsch gedreht");
pieces.json keeps each piece's turn, by which a model built from the sheet is turned back.

Every redraw follows one house style (user 2026-12-07: a uniform design like the finished HD Grunt 2, the armour in
the race's colour, and fewer instructions from them): style/rules.txt goes into every prompt, with style/units/<id>.txt
where a machine has rules of its own, and the pictures in style/refs (finished HD units) go along as the look to
match. The hull is drawn first; every other piece gets the hull's picture (hull/chosen.png, else its newest
gemini-<n>.png) as the paint to match.

    python tools/tripo-hd/part_sheets.py AGGRESSOR_3_ASSASSIN_LR_AUTO_CANNON_X2 [--only hull,l1t] [--gemini]
        [--look remake|original] [--keep node,...] [--drop node,...] [--note "..."] [--out <folder>] [--list]

The work lands in renders/hd-parts/<id>/<piece>/ (piece.glb, sheet.png and its cells sheet-1..4.png, with --gemini
prompt.txt and gemini-<n>.png with its bill), and renders/hd-parts/<id>/pieces.json says which nodes each piece holds
and which pieces share its sheet. --list prints only that, for every machine of classic/models.txt with no id given.
--keep and --drop name nodes to keep on the hull or take off it (with what hangs on them) against the rule; --only
makes just the named pieces. Blender: BLENDER, else Blender 5.2's default place on G: or C:."""
import argparse, json, math, os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
CLASSIC = os.path.join(ROOT, "classic")
BLENDER = os.environ.get("BLENDER") or next(
    (p for p in (d + r":\Program Files\Blender Foundation\Blender 5.2\blender.exe" for d in "GC") if os.path.exists(p)),
    "blender")
STYLE = os.path.join(HERE, "style")
# The emblems the original lays on as flat plates of their own (the race's logo, the Grunt's and the Tech Boy's, the
# Commander's spiral): left off the sheets, and laid back onto the new model as decals (decal_plate.py).
EMBLEMS = r"(logo\d(_b)?|gnt2l\d_b|bal4l\d_b|ksymb_b)\.bmp$"

# What a machine moves on, by node name, where the rig does not say (it names only the belts and the wheels): the
# belts' side plates (l_trs), legs (thigh/shin/toe, the Reaper's l1t/l1s) and hover pods (l_hv).
MOVES_ON = re.compile(r"(^|_)tr[sx]$|thigh|shin|toe|^[lr]\d[ts]$|(^|_)hv$", re.I)
# Weapons where the rig lists none (the Ballista's gun on its hip), and how far up a weapon's mount reaches: a weapon
# node's ancestors so named go with it (the Grunt's arms r_gun, the Knight's shoulders), the first other one stays (the
# Boss's tail, which carries its sting).
WEAPON = re.compile(r"^([lr]_)?gun$|^recoil$|turret", re.I)
MOUNT = re.compile(r"gun|recoil|turret|shoulder|launcher", re.I)
# The track units: a side's plate and belt make one piece.
TRACK = re.compile(r"^([lr])_tr[sx]$", re.I)
# Limbs the animation swings: each arm with its wrist, claws or fingers (the Dozer, the Tech Boy, the Gorilla), each
# wing with its fan, flaps or turbine (the Boss, the APC, the flying Geo Locator).
ARM = re.compile(r"(^|_)arm|hand", re.I)
WING = re.compile(r"wing|turbine", re.I)

WHAT = {
    # "with its arm or mount" alone made Gemini hang an arm under a weapon that has none (the Overseer's pulse rifle).
    "weapon": "one weapon, with its arm or mount only where the picture shows one",
    "tracks": "one track unit: the side plate and the belt it carries",
    "wheels": "one wheel",
    "leg": "one leg",
    "hover pod": "one hover pod",
    "arm": "one arm with what it grips with (wrist, claws or fingers)",
    # Named "one wing with its fan, flaps or turbine", the Bosses' wing units (an engine box with a flat blade) came
    # back as an aircraft's nacelle with a flap.
    "wing": "one wing unit of a flying robot, only the parts the picture shows (an engine box, a thin flat blade, "
            "a fan or a fin where it has one)",
    "moves on": "one piece of what it moves on",
    # User 2026-12-07 (after the Commander's first trial model): the eye boxes are redrawn too and fitted to the
    # design; until then they stayed the original game's. The eyes themselves stay (fit_piece.py keeps them).
    "eye box": "the eye box, the small box on the hull that carries the machine's eyes",
    "--drop": "one part",
}


def model_path(id, look):
    path = os.path.join(CLASSIC, "remake" if look == "remake" else "", "models", "red", id + ".json")
    return path if os.path.exists(path) else os.path.join(CLASSIC, "models", "red", id + ".json")


def rest(nodes):
    """Each node's rest transform in the machine's frame (x ahead, z up), as the rig writes one: three columns and
    the offset."""
    done = {}

    def of(i):
        if i not in done:
            b, p = nodes[i]["transform"], nodes[i]["parent"]
            if 0 <= p < len(nodes) and p != i:
                a = of(p)
                b = [a[r] * b[3 * c] + a[3 + r] * b[3 * c + 1] + a[6 + r] * b[3 * c + 2] + (a[9 + r] if c == 3 else 0)
                     for c in range(4) for r in range(3)]
            done[i] = list(b)
        return done[i]
    return of


def turn(nodes, piece):
    """How far a piece stands slanted on its machine, in degrees about the vertical in sheet_glb.py's frame (the
    game's with y mirrored, as export_overhauled.py writes it): the way its longest reach lies on the ground plan,
    counted from its root's pivot outwards. 0 for the hull, for a piece without a clear long way, and for one that
    lies along or across the machine anyway."""
    if piece["kind"] == "hull":
        return 0.0
    of = rest(nodes)
    flat = []
    for i in piece["nodes"]:
        w = of(i)
        for part in nodes[i]["parts"]:
            pos = part["positions"]
            for k in range(0, len(pos), 3):
                x, y, z = pos[k:k + 3]
                flat.append((w[0] * x + w[3] * y + w[6] * z + w[9], -(w[1] * x + w[4] * y + w[7] * z + w[10])))
    if len(flat) < 3:
        return 0.0
    mx, my = sum(p[0] for p in flat) / len(flat), sum(p[1] for p in flat) / len(flat)
    sxx = sum((p[0] - mx) ** 2 for p in flat); syy = sum((p[1] - my) ** 2 for p in flat)
    sxy = sum((p[0] - mx) * (p[1] - my) for p in flat)
    angle = 0.5 * math.atan2(2 * sxy, sxx - syy)
    spread = math.hypot(sxx - syy, 2 * sxy)
    long, short = (sxx + syy + spread) / 2, (sxx + syy - spread) / 2
    if long < 2.25 * max(short, 1e-9):  # no long way: less than 1.5 times as long as wide
        return 0.0
    pivot = of(piece["root"])
    if math.cos(angle) * (mx - pivot[9]) + math.sin(angle) * (my + pivot[10]) < 0:  # outwards from the pivot
        angle += math.pi
    degrees = math.degrees(angle) % 360
    off = min(degrees % 90, 90 - degrees % 90)
    return round(degrees, 1) if off > 10 else 0.0


def pieces(model, keep=(), drop=()):
    """The machine's pieces, in order: the hull first, then each piece taken off it, as dicts with name, kind, nodes
    (indices of nodes with parts), root (the node it hangs on), same (the name of the piece whose sheet it shares, or
    None) and turn (see turn())."""
    rig = model["rig"]
    nodes = rig["nodes"]
    parent = [n["parent"] for n in nodes]
    face = rig.get("faceplate", -1)
    stops = {rig.get("upperBody", -1), parent[face] if 0 <= face < len(nodes) else -1} - {-1}

    def mount(i):
        """The weapon with its arm or mount: up from the weapon node while its parents are named as weapon parts."""
        while 0 <= parent[i] != i and parent[i] not in stops and MOUNT.search(nodes[parent[i]]["name"]):
            i = parent[i]
        return i

    off = {}
    if 0 <= face < len(nodes):
        off[face] = "eye box"
    for w in rig.get("weapons", []):
        off.setdefault(mount(w["node"]), "weapon")
    tracks = rig.get("tracks") or {}
    for side in ("left", "right"):
        if isinstance(tracks.get(side), int):
            off.setdefault(tracks[side], "tracks")
        for i in (rig.get("wheels") or {}).get(side, []):
            off.setdefault(i, "wheels")
    for i, n in enumerate(nodes):
        if parent[i] < 0:
            continue
        name = n["name"]
        if TRACK.search(name):
            off.setdefault(i, "tracks")
        elif re.search(r"thigh|shin|toe|^[lr]\d[ts]$", name, re.I):
            off.setdefault(i, "leg")
        elif re.search(r"(^|_)hv$", name, re.I):
            off.setdefault(i, "hover pod")
        elif MOVES_ON.search(name):
            off.setdefault(i, "moves on")
        elif WEAPON.search(name):
            off.setdefault(mount(i), "weapon")
        elif ARM.search(name):
            off.setdefault(i, "arm")
        elif WING.search(name):
            off.setdefault(i, "wing")
    for i, n in enumerate(nodes):
        if n["name"] in drop:
            off[i] = "--drop"
        if n["name"] in keep:
            off.pop(i, None)

    def root_of(i):
        """The topmost node at or above i that comes off (a leg's thigh for its shin), or -1."""
        top = -1
        while i >= 0:
            if i in off:
                top = i
            i = parent[i] if parent[i] != i else -1
        return top

    roots = [i for i in sorted(off) if root_of(i) == i]
    members = {r: [] for r in roots}
    hull = []
    for i, n in enumerate(nodes):
        if parent[i] < 0 or not n["parts"]:
            continue
        r = root_of(i)
        (members[r] if r >= 0 else hull).append(i)
    found = [{"name": "hull", "kind": "hull", "nodes": hull, "root": 0}]
    tracks_of = {}
    for r in roots:
        kind = off[r]
        if not members[r]:
            continue
        side = TRACK.search(nodes[r]["name"])
        if kind == "tracks" and side:  # the plate and the belt of one side together
            key = side.group(1).lower()
            if key in tracks_of:
                tracks_of[key]["nodes"] += members[r]
                continue
            tracks_of[key] = {"name": f"{key}_tracks", "kind": kind, "nodes": list(members[r]), "root": r}
            found.append(tracks_of[key])
            continue
        found.append({"name": nodes[r]["name"], "kind": kind, "nodes": list(members[r]), "root": r})
    # Pieces of the same shape share a sheet: part by part the same corner count and the same size along each axis of
    # their own (to 2 cm), which a mirrored copy keeps ...
    # ... (to 2 cm or 5 %: the Commander's left hover pod is the right one mirrored, but for a few centimetres) ...
    def shape(piece):
        out = []
        for i in piece["nodes"]:
            for p in nodes[i]["parts"]:
                pos = p["positions"]
                size = tuple(max(pos[a::3]) - min(pos[a::3]) for a in range(3)) if pos else ()
                out.append((len(pos) // 3, size))
        return sorted(out)

    def alike(a, b):
        return len(a) == len(b) and all(
            ca == cb and all(abs(x - y) <= max(0.02, 0.15 * max(x, y)) for x, y in zip(sa, sb))
            for (ca, sa), (cb, sb) in zip(a, b))
    seen, names = [], set()
    for piece in found:
        base, k = piece["name"], 2
        while piece["name"] in names:  # names repeat (two "gun" nodes)
            piece["name"], k = f"{base}-{k}", k + 1
        names.add(piece["name"])
        # ... and the same name but for side and number (l1t and r2t, r_arm01 and l_arm), so that two different
        # pieces that happen to match in size (the APC's wing and turbine) keep sheets of their own.
        base_name = re.sub(r"^[lr]\d*_?|\d+$", "", base.split("_tracks")[0]) or piece["kind"]
        key = (piece["kind"], base_name)
        form = shape(piece)
        piece["same"] = next((name for k, f, name in seen if k == key and alike(f, form)), None) \
            if piece["kind"] != "hull" else None
        if not piece["same"]:
            seen.append((key, form, piece["name"]))
        piece["turn"] = turn(nodes, piece)
    return found


def describe(found, nodes):
    return "\n".join(f"  {p['name']:<14} {p['kind']:<10} {', '.join(nodes[i]['name'] for i in p['nodes'])}"
                     + (f"  turned {p['turn']:g}" if p["turn"] else "") + (f"  = {p['same']}" if p["same"] else "")
                     for p in found)


def blender(script, *args):
    run = subprocess.run([BLENDER, "-b", "--factory-startup", "--python-exit-code", "1", "-P", os.path.join(HERE, script),
                          "--", *args], capture_output=True, text=True)
    if run.returncode:
        sys.exit(f"{script} failed:\n" + (run.stdout + run.stderr)[-3000:])


VIEWS = "top left the FRONT, top right one SIDE, bottom left the BACK, bottom right the OTHER SIDE"
# A piece turned straight: said as shortly as the plain views, since a longer account of the turn made Gemini draw
# views of its own.
TURNED = "top left its outer END, top right one SIDE, bottom left its inner END, bottom right the OTHER SIDE"


def style(id, kind):
    """The house style for a piece of the given kind: the rules for its prompt (style/rules.txt, then the machine's
    own from style/units), the pictures of finished HD units (style/refs, in the order of their names), and the
    machine's own rules once more with its limits, for the check. The rules stand inside the prompt's list of what
    to draw, as short lines: as a block of their own at the end they took the prompt over, and Gemini drew a new piece
    from them.
    A file in style/units holds a rule a line, for the machines whose id begins with its name. "<kind>: <rule>" (hull,
    leg, weapon, hover pod, ... as --list names them) holds for pieces of that kind only, and "check: orange 0.4,
    yellow 0.3" sets the shares of the piece that check_sheet.py lets those colours take (machines that keep a second
    colour)."""
    rules = []
    for line in open(os.path.join(STYLE, "rules.txt"), encoding="utf-8"):  # "<kind>: <rule>" there too
        bare = line.strip().lstrip("-").strip()
        head, _, rest = bare.partition(":")
        if head.strip().lower() in {"hull", *WHAT}:
            if head.strip().lower() == kind:
                rules.append("  - " + rest.strip())
        elif bare:
            rules.append(line.rstrip())
    rules = "\n".join(rules)
    own = {"rules": [], "limits": {}}
    # Every file whose name the id begins with, whole words, the widest first: ADMINISTRATOR.txt for the class,
    # ADMINISTRATOR_5_COMMANDER.txt for that machine in all its loadouts.
    folder = os.path.join(STYLE, "units")
    files = sorted((f for f in os.listdir(folder) if f.endswith(".txt") and (id + "_").startswith(f[:-4] + "_")), key=len)
    for line in (line for f in files for line in open(os.path.join(folder, f), encoding="utf-8")):
        line = line.strip().lstrip("-").strip()
        head, _, rest = line.partition(":")
        if head.strip().lower() == "check":
            for limit in rest.split(","):
                colour, share = limit.split()
                own["limits"][colour] = float(share)
        elif head.strip().lower() in {"hull", *WHAT}:
            if head.strip().lower() == kind:
                own["rules"].append(rest.strip())
        elif line:
            own["rules"].append(line)
    rules += "".join("\n  - " + rule for rule in own["rules"])
    folder = os.path.join(STYLE, "refs")
    refs = [os.path.join(folder, f) for f in sorted(os.listdir(folder)) if f.lower().endswith((".png", ".jpg", ".jpeg"))]
    return rules, refs, own


def pictures(hull, refs):
    """What the pictures after the sheet are, for the prompt: the finished hull (for a part), then the style pictures."""
    text, k = "", 2
    if hull:
        text += (f" Picture {k} is one view of the finished new hull of the same machine, which this part is fitted to: "
                 "give the part exactly the hull's paint, metal, wear and level of detail. Take nothing of the hull's "
                 "shape and do not draw the hull in any cell.")
        k += 1
    if refs:
        which = f"Picture {k} is a finished unit" if refs == 1 else f"Pictures {k} to {k + refs - 1} are finished units"
        text += (f" {which} of the same game in the house style: take the look of the surfaces from there (how the paint "
                 "is worn, how plates, seams, bolts and joints are made), nothing of the shapes, and none of the emblems, "
                 "eyes or weapons.")
    return text


def chosen(folder):
    """A piece's picture to go on with: chosen.png (the check's or the user's pick), else its newest gemini-<n>.png."""
    pick = os.path.join(folder, "chosen.png")
    if os.path.exists(pick):
        return pick
    n = 1
    while os.path.exists(os.path.join(folder, f"gemini-{n + 1}.png")):
        n += 1
    newest = os.path.join(folder, f"gemini-{n}.png")
    return newest if os.path.exists(newest) else None


def check(sheet, picture, kind, hull, own, again=False):
    """A redraw's faults, as sentences for the next prompt: measured (check_sheet.py: outlines, colours) and seen
    (judge.py: the views, the style, eyes and text), both by the machine's own rules and limits where it has some
    (style()'s `own`). Writes <picture>-check.json; a judge that fails says nothing. `again` measures anew and keeps
    the judge's answer already there."""
    base = os.path.splitext(picture)[0]
    blender("check_sheet.py", sheet, picture, base + "-measure.json",
            *[word for colour, share in own["limits"].items() for word in ("--" + colour, str(share))])
    measure = json.load(open(base + "-measure.json", encoding="utf-8"))
    seen, judged = {"ok": True, "faults": []}, again and os.path.exists(base + "-judge.json")
    if not judged:
        run = subprocess.run([sys.executable, os.path.join(HERE, "judge.py"), sheet, picture, base + "-judge.json",
                              "hull" if kind == "hull" else "part", *([hull] if hull else []),
                              *[word for rule in own["rules"] for word in ("--own", rule)]])
        judged = run.returncode == 0
    if judged:
        seen = json.load(open(base + "-judge.json", encoding="utf-8"))
    result = {"picture": os.path.basename(picture), "overlap": measure["overlap"], "colours": measure["colours"],
              "measured": measure["faults"], "seen": seen["faults"], "judged": judged,
              "ok": not measure["faults"] and seen["ok"]}
    json.dump(result, open(base + "-check.json", "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    return result


def redraw(folder, prompt, extras, kind, hull, own, tries, checked, source=None):
    """Gemini's redraw of <folder>/sheet.png, up to `tries` times: each is checked, and a rejected one's faults go into
    the next prompt. The best (fewest measured faults, then fewest seen ones, then the truest outline) becomes
    <folder>/chosen.png, with its check as check.json. Returns that check, or None where no picture came. With a
    `source` that picture is what Gemini gets in the sheet's place (--fix: a redraw to be mended); the check still
    compares with the sheet."""
    sheet = os.path.join(folder, "sheet.png")
    results, faults = [], []
    for attempt in range(tries):
        n = 1
        while os.path.exists(os.path.join(folder, f"gemini-{n}.png")):
            n += 1
        picture = os.path.join(folder, f"gemini-{n}.png")
        with open(os.path.join(folder, "prompt.txt"), "w", encoding="utf-8") as f:
            # As one more item of the prompt's list: a block of its own after the list pulls the redraw away from the
            # sheet (third tries came back as labelled illustrations).
            f.write(prompt.rstrip() + ("\n- An earlier attempt was rejected for these faults; do not repeat them:\n"
                                       + "\n".join("  - " + fault for fault in faults) if faults else "") + "\n")
        run = subprocess.run([sys.executable, os.path.join(HERE, "gemini.py"), source or sheet, os.path.join(folder, "prompt.txt"),
                              picture, *extras])
        if run.returncode or not os.path.exists(picture):
            continue
        if not checked:
            results.append({"picture": os.path.basename(picture), "ok": None, "measured": [], "seen": [], "overlap": 0})
            break
        result = check(sheet, picture, kind, hull, own)
        results.append(result)
        print(f"  {result['picture']}: " + ("passed" if result["ok"] else "; ".join(result["measured"] + result["seen"])),
              flush=True)
        if result["ok"]:
            break
        faults = result["measured"] + result["seen"]
    return choose(folder, results)


def choose(folder, results):
    """The best of a piece's checked redraws becomes chosen.png, its check check.json."""
    if not results:
        return None
    best = min(results, key=lambda r: (len(r["measured"]), len(r["seen"]), -r["overlap"]))
    shutil.copyfile(os.path.join(folder, best["picture"]), os.path.join(folder, "chosen.png"))
    json.dump({**best, "tries": [r["picture"] for r in results]},
              open(os.path.join(folder, "check.json"), "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    print(f"  chosen {best['picture']} of {len(results)}", flush=True)
    return best


def main():
    a = argparse.ArgumentParser()
    a.add_argument("id", nargs="?")
    a.add_argument("--out")
    a.add_argument("--look", default="remake", choices=["remake", "original"])
    a.add_argument("--keep", default="")
    a.add_argument("--drop", default="")
    a.add_argument("--only", default="")
    a.add_argument("--note", default="")
    a.add_argument("--skip", default=EMBLEMS, help="leave out parts whose texture matches (export_overhauled.py's "
                   "<skip>); by default the emblem plates")
    a.add_argument("--gemini", action="store_true")
    a.add_argument("--tries", type=int, help="redraws of a piece at most, until one passes the check (3; with --fix 1)")
    a.add_argument("--fix", default="", help="with --gemini --only <piece>: no new redraw from the sheet, the chosen "
                   "redraw is mended in this one point (prompts/fix.txt) and otherwise kept")
    a.add_argument("--no-check", action="store_true", help="one redraw, taken unchecked")
    a.add_argument("--keep-sheets", action="store_true", help="redraw from the sheets already there")
    a.add_argument("--recheck", action="store_true", help="with --gemini: no new redraw, the ones there checked anew")
    a.add_argument("--pick", type=int, help="with --only <piece>: make its redraw gemini-<n> the chosen one")
    a.add_argument("--show-hull", action="store_true", help="hand a part's redraw the finished hull's front view")
    a.add_argument("--show-style", action="store_true", help="hand every redraw the pictures in style/refs")
    a.add_argument("--list", action="store_true")
    o = a.parse_args()
    keep, drop, only = (set(filter(None, v.split(","))) for v in (o.keep, o.drop, o.only))
    if o.list or not o.id:
        ids = [o.id] if o.id else ["_".join(line.split()[1:]) for line in open(os.path.join(CLASSIC, "models.txt"))
                                   if line.startswith("MACHINE ")]
        for id in ids:
            path = model_path(id, o.look)
            if not os.path.exists(path):
                print(f"{id}: no model"); continue
            model = json.load(open(path))
            print(id); print(describe(pieces(model, keep, drop), model["rig"]["nodes"]))
        return
    path = model_path(o.id, o.look)
    model = json.load(open(path))
    nodes = model["rig"]["nodes"]
    found = pieces(model, keep, drop)
    print(describe(found, nodes))
    out = os.path.abspath(o.out or os.path.join(ROOT, "renders", "hd-parts", o.id))
    os.makedirs(out, exist_ok=True)
    json.dump({"model": path, "pieces": [{**p, "nodes": [nodes[i]["name"] for i in p["nodes"]], "indices": p["nodes"]}
                                         for p in found]},
              open(os.path.join(out, "pieces.json"), "w", encoding="utf-8"), indent=2)
    words = o.id.split("_")
    level = next((k for k, w in enumerate(words) if w.isdigit()), len(words) - 1)
    # AGGRESSOR_3_ASSASSIN_LR_… → "Assassin 3", TECHNICIAN_5_BRAIN_BOX → "Brain Box 5", GEO_LOCATOR_1 → "Geo Locator 1"
    kind = []
    for w in words[level + 1:]:
        if re.fullmatch(r"L|R|T|LR|LRT", w):  # the loadout begins
            break
        kind.append(w)
    machine = (" ".join(w.capitalize() for w in kind) + f" {words[level]}" if level == 1 and kind
               else " ".join(w.capitalize() for w in words[:level + 1]))
    hd = os.path.join(CLASSIC, "hd", "models", "texture4")
    failed = 0
    for piece in found:
        if piece["same"] or (only and piece["name"] not in only):
            continue
        folder = os.path.join(out, piece["name"])
        os.makedirs(folder, exist_ok=True)
        rules, refs, own = style(o.id, piece["kind"])
        if o.pick:  # another of the redraws there is the better one: it becomes the chosen one, with its own check
            picked = json.load(open(os.path.join(folder, f"gemini-{o.pick}-check.json"), encoding="utf-8"))
            before = os.path.join(folder, "check.json")
            tries = json.load(open(before, encoding="utf-8"))["tries"] if os.path.exists(before) else [picked["picture"]]
            shutil.copyfile(os.path.join(folder, picked["picture"]), os.path.join(folder, "chosen.png"))
            json.dump({**picked, "tries": tries, "picked": True}, open(before, "w", encoding="utf-8"), indent=2,
                      ensure_ascii=False)
            print(f"{piece['name']}: picked {picked['picture']}", flush=True)
            continue
        glb = os.path.join(folder, "piece.glb")
        sheet = os.path.join(folder, "sheet.png")
        if not (o.keep_sheets and os.path.exists(sheet)):
            blender("export_overhauled.py", path, hd, glb, o.skip, *[f"#{i}" for i in piece["nodes"]])
            blender("sheet_glb.py", glb, sheet, "1024", str(piece["turn"]))
            print("written", sheet, flush=True)
        if not o.gemini:
            continue
        # The hull first: every other piece is drawn to match the hull's picture, of which it gets the front view.
        hull = None if piece["kind"] == "hull" else chosen(os.path.join(out, "hull"))
        if piece["kind"] != "hull" and not hull:
            print(f"{piece['name']}: no hull picture yet, drawn without one (make the hull first)", flush=True)
        if hull:
            front = os.path.join(out, "hull", "chosen-front.png")
            if not os.path.exists(front) or os.path.getmtime(front) < os.path.getmtime(hull):
                blender("cell_png.py", hull, front, "1")
            hull = front
        # The redraw itself sees only its sheet unless asked: with other pictures beside it Gemini stopped keeping
        # the outline (2026-12-07: a leg came back as a new leg of its own, or as the hull). The check sees the hull.
        shown = 1 if hull and o.show_hull else 0
        extras = ([hull] if shown else []) + (refs if o.show_style else [])
        sharing = [p["name"] for p in found if p["same"] == piece["name"]]
        joints = [nodes[i]["name"] for i in piece["nodes"]]
        template = "hull.txt" if piece["kind"] == "hull" else "part.txt"
        prompt = open(os.path.join(HERE, "prompts", template), encoding="utf-8").read().format(
            name=machine, what=WHAT.get(piece["kind"], "one part"), count=len(joints),
            pieces=", ".join(joints), times=f" (it is used {len(sharing) + 1} times on the machine)" if sharing else "",
            views=TURNED if piece["turn"] else VIEWS, style=rules,
            this="Picture 1" if extras else "The picture", pictures=pictures(hull and o.show_hull, len(extras) - shown),
            note=("\n- " + o.note.strip()) if o.note.strip() else "")
        if o.recheck:  # the redraws already there, measured anew and chosen from again
            numbers = sorted(int(f[7:-4]) for f in os.listdir(folder) if re.fullmatch(r"gemini-\d+\.png", f))
            best = choose(folder, [check(sheet, os.path.join(folder, f"gemini-{n}.png"), piece["kind"], hull, own, True)
                                   for n in numbers])
            failed += best is None
            continue
        source = None
        if o.fix:  # the chosen redraw, mended in one point and otherwise left as it is
            source = chosen(folder)
            if not source:
                sys.exit(f"{piece['name']}: no redraw to fix")
            shutil.copyfile(source, os.path.join(folder, "before-fix.png"))  # chosen.png is written anew
            source, extras = os.path.join(folder, "before-fix.png"), []
            prompt = open(os.path.join(HERE, "prompts", "fix.txt"), encoding="utf-8").read().format(
                name=machine, what=WHAT.get(piece["kind"], "the bare hull"), fix=o.fix.strip())
        tries = 1 if o.no_check else max(1, o.tries or (1 if o.fix else 3))
        best = redraw(folder, prompt, extras, piece["kind"], hull, own, tries, not o.no_check, source)
        failed += best is None
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
