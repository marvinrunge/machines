"""The Commander 5's pulse cannon frame alone (rig node l_gun, #3, without its glowing recoil core #10), redrawn with
part_sheets.py's own pieces: the house style from style(), the redraw and check from redraw()/check(). The cannon's
whole-weapon rule in style/units (open cage of glowing bars) is left out and replaced by rules for the frame.
    python frame.py [--draw] [--tries n] [--fix "..."] [--pick n]"""
import json, os, shutil, sys
sys.path.insert(0, r"C:\Projekte\machines\tools\tripo-hd")
import part_sheets as ps

ID = "ADMINISTRATOR_5_COMMANDER_LR_PULSE_CANNON_X2"
OUT = os.path.join(ps.ROOT, "renders", "hd-parts", ID)
FOLDER = os.path.join(OUT, "l_gun_frame")
WHAT = "one weapon mount, only the parts the picture shows"
FRAME = [
    "The finned block at the back stays a block of dark gunmetal cooling fins, as in the reference, not red armour.",
    "The flat rail on each side has a red armour cover on top with the reference's narrow glowing blue stripe along "
    "it, and dark gunmetal below with its clamps.",
    "Where the reference shows nothing, nothing is added: no core, cage, rods, lens, barrel or glow in front of the "
    "finned block. In the front view its dark, unlit front face stays as it is.",
]

PIECES = ["l_gun"]
if "--ribs" in sys.argv:  # user 2026-12-08: "mir fehlt noch der rippenrahmen": the cage of ribs too, dark and empty
    FOLDER = os.path.join(OUT, "l_gun_ribs")
    PIECES = ["l_gun", "recoil"]
    WHAT = "one weapon, only the parts the picture shows"
    FRAME = FRAME[:2] + [
        "The long box in front of the finned block is an open cage of dark gunmetal ribs, as many and as far apart as "
        "in the reference, with the hexagonal ring at its front end as a dark metal frame.",
        "Inside the cage and the ring it is empty and dark: no glow, no light, no core, no lens. Nothing on the "
        "piece glows but the narrow stripe along each rail.",
    ]

rules, refs, own = ps.style(ID, "weapon")
whole = [r for r in own["rules"] if r.startswith("An open pulse laser")]
assert len(whole) == 1, own["rules"]
lines = [l for l in rules.splitlines()
         if not l.strip().startswith(("- An open pulse laser", "- What glows in the reference"))]
rules = "\n".join(lines) + "".join("\n  - " + r for r in FRAME)
own["rules"] = [r for r in own["rules"] if r not in whole] + FRAME

prompt = open(os.path.join(ps.HERE, "prompts", "part.txt"), encoding="utf-8").read().format(
    name="Commander 5", what=WHAT, count=len(PIECES), pieces=", ".join(PIECES), times=" (it is used 2 times on the machine)",
    views=ps.VIEWS, style=rules, this="The picture", pictures="", note="")
hull = os.path.join(OUT, "hull", "chosen-front.png")
args = sys.argv[1:]
tries = int(args[args.index("--tries") + 1]) if "--tries" in args else 1
if "--pick" in args:
    n = args[args.index("--pick") + 1]
    picked = json.load(open(os.path.join(FOLDER, f"gemini-{n}-check.json"), encoding="utf-8"))
    shutil.copyfile(os.path.join(FOLDER, picked["picture"]), os.path.join(FOLDER, "chosen.png"))
    json.dump({**picked, "picked": True}, open(os.path.join(FOLDER, "check.json"), "w", encoding="utf-8"), indent=2)
    sys.exit(0)
source = None
if "--fix" in args:
    source = os.path.join(FOLDER, "before-fix.png")
    shutil.copyfile(os.path.join(FOLDER, "chosen.png"), source)
    prompt = open(os.path.join(ps.HERE, "prompts", "fix.txt"), encoding="utf-8").read().format(
        name="Commander 5", what=WHAT, fix=args[args.index("--fix") + 1].strip())
if "--draw" not in args and "--fix" not in args:
    print(prompt); print("own:", own); sys.exit(0)
best = ps.redraw(FOLDER, prompt, [], "weapon", hull, own, tries, True, source)
print(json.dumps(best, indent=2, ensure_ascii=False))
