"""Any machine taken apart into the pieces its rig moves, each as a reference sheet for Gemini: the first step of an HD
remake (user 2026-12-06: "das brauchen wir perspektivisch für alle Einheiten, die wir in HD neu machen … z.B. Reaper
auch die Beine einzeln etc. … so bekommen wir die besten Ergebnisse für das Rework und die Übernahme der alten
Animationen"). From the rig it finds
- the hull: everything that is left once the rest is taken off;
- each weapon with its arm or mount up to the body;
- what it moves on: each leg (thigh, shin, toe), each track unit (side plate and belt), each wheel, each hover pod;
- each arm (with its wrist, claws or fingers) and each wing (with its fan, flaps or turbine).
The eye box is left out: the HD machines keep the original game's. Pieces of the same shape (a left and a right leg,
the front and the back leg, two equal guns) get one sheet, which the others share. Each sheet's nodes go through
export_overhauled.py (the Overhauled look, baked on a fresh unwrap, every node its own object so its pivot and the old
animation still fit) and sheet_glb.py (2x2: front, side, back, other side); with --gemini, gemini.py redraws each from
prompts/hull.txt or prompts/part.txt.

    python tools/tripo-hd/part_sheets.py AGGRESSOR_3_ASSASSIN_LR_AUTO_CANNON_X2 [--only hull,l1t] [--gemini]
        [--look remake|original] [--keep node,...] [--drop node,...] [--note "..."] [--out <folder>] [--list]

The work lands in renders/hd-parts/<id>/<piece>/ (piece.glb, sheet.png and its cells sheet-1..4.png, with --gemini
prompt.txt and gemini-<n>.png with its bill), and renders/hd-parts/<id>/pieces.json says which nodes each piece holds
and which pieces share its sheet. --list prints only that, for every machine of classic/models.txt with no id given.
--keep and --drop name nodes to keep on the hull or take off it (with what hangs on them) against the rule; --only
makes just the named pieces. Blender: BLENDER, else Blender 5.2's default place on G:."""
import argparse, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
CLASSIC = os.path.join(ROOT, "classic")
BLENDER = os.environ.get("BLENDER") or r"G:\Program Files\Blender Foundation\Blender 5.2\blender.exe"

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
    "weapon": "one weapon with its arm or mount",
    "tracks": "one track unit: the side plate and the belt it carries",
    "wheels": "one wheel",
    "leg": "one leg",
    "hover pod": "one hover pod",
    "arm": "one arm with what it grips with (wrist, claws or fingers)",
    "wing": "one wing with its fan, flaps or turbine",
    "moves on": "one piece of what it moves on",
    "--drop": "one part",
}


def model_path(id, look):
    path = os.path.join(CLASSIC, "remake" if look == "remake" else "", "models", "red", id + ".json")
    return path if os.path.exists(path) else os.path.join(CLASSIC, "models", "red", id + ".json")


def pieces(model, keep=(), drop=()):
    """The machine's pieces, in order: the hull first, then each piece taken off it, as dicts with name, kind, nodes
    (indices of nodes with parts), and same (the name of the piece whose sheet it shares, or None)."""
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
    found = [{"name": "hull", "kind": "hull", "nodes": hull}]
    tracks_of = {}
    for r in roots:
        kind = off[r]
        if kind == "eye box" or not members[r]:
            continue
        side = TRACK.search(nodes[r]["name"])
        if kind == "tracks" and side:  # the plate and the belt of one side together
            key = side.group(1).lower()
            if key in tracks_of:
                tracks_of[key]["nodes"] += members[r]
                continue
            tracks_of[key] = {"name": f"{key}_tracks", "kind": kind, "nodes": list(members[r])}
            found.append(tracks_of[key])
            continue
        found.append({"name": nodes[r]["name"], "kind": kind, "nodes": list(members[r])})
    # Pieces of the same shape share a sheet: part by part the same corner count and the same size along each axis of
    # their own (to 2 cm), which a mirrored copy keeps ...
    def shape(piece):
        out = []
        for i in piece["nodes"]:
            for p in nodes[i]["parts"]:
                pos = p["positions"]
                size = tuple(round((max(pos[a::3]) - min(pos[a::3])) / 0.02) for a in range(3)) if pos else ()
                out.append((len(pos) // 3, size))
        return tuple(sorted(out))
    seen, names = {}, set()
    for piece in found:
        base, k = piece["name"], 2
        while piece["name"] in names:  # names repeat (two "gun" nodes)
            piece["name"], k = f"{base}-{k}", k + 1
        names.add(piece["name"])
        # ... and the same name but for side and number (l1t and r2t, r_arm01 and l_arm), so that two different
        # pieces that happen to match in size (the APC's wing and turbine) keep sheets of their own.
        base_name = re.sub(r"^[lr]\d*_?|\d+$", "", base.split("_tracks")[0]) or base
        key = (piece["kind"], base_name, shape(piece))
        piece["same"] = seen.get(key) if piece["kind"] != "hull" else None
        seen.setdefault(key, piece["name"])
    return found


def describe(found, nodes):
    return "\n".join(f"  {p['name']:<14} {p['kind']:<10} {', '.join(nodes[i]['name'] for i in p['nodes'])}"
                     + (f"  = {p['same']}" if p["same"] else "") for p in found)


def blender(script, *args):
    run = subprocess.run([BLENDER, "-b", "--factory-startup", "--python-exit-code", "1", "-P", os.path.join(HERE, script),
                          "--", *args], capture_output=True, text=True)
    if run.returncode:
        sys.exit(f"{script} failed:\n" + (run.stdout + run.stderr)[-3000:])


def main():
    a = argparse.ArgumentParser()
    a.add_argument("id", nargs="?")
    a.add_argument("--out")
    a.add_argument("--look", default="remake", choices=["remake", "original"])
    a.add_argument("--keep", default="")
    a.add_argument("--drop", default="")
    a.add_argument("--only", default="")
    a.add_argument("--note", default="")
    a.add_argument("--skip", default=r"^$", help="leave out parts whose texture matches (export_overhauled.py's <skip>)")
    a.add_argument("--gemini", action="store_true")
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
        glb = os.path.join(folder, "piece.glb")
        blender("export_overhauled.py", path, hd, glb, o.skip, *[f"#{i}" for i in piece["nodes"]])
        blender("sheet_glb.py", glb, os.path.join(folder, "sheet.png"))
        print("written", os.path.join(folder, "sheet.png"))
        if not o.gemini:
            continue
        sharing = [p["name"] for p in found if p["same"] == piece["name"]]
        joints = [nodes[i]["name"] for i in piece["nodes"]]
        template = "hull.txt" if piece["kind"] == "hull" else "part.txt"
        prompt = open(os.path.join(HERE, "prompts", template), encoding="utf-8").read().format(
            name=machine, what=WHAT.get(piece["kind"], "one part"), count=len(joints),
            pieces=", ".join(joints), times=f" (it is used {len(sharing) + 1} times on the machine)" if sharing else "",
            note=("\n" + o.note.strip()) if o.note.strip() else "")
        with open(os.path.join(folder, "prompt.txt"), "w", encoding="utf-8") as f:
            f.write(prompt)
        n = 1
        while os.path.exists(os.path.join(folder, f"gemini-{n}.png")):
            n += 1
        run = subprocess.run([sys.executable, os.path.join(HERE, "gemini.py"), os.path.join(folder, "sheet.png"),
                              os.path.join(folder, "prompt.txt"), os.path.join(folder, f"gemini-{n}.png")])
        failed += run.returncode != 0
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
