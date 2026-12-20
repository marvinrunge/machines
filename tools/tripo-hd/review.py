"""Collects what part_sheets.py --gemini made into the review page's folder (user 2026-12-07: a page like the
storyboard, the sheet beside its redraw, with "OK" or "Nochmal" and a comment, all units in one pile).
    python tools/tripo-hd/review.py [--out renders/hd-parts/review]
For every machine under renders/hd-parts with a pieces.json and every piece with a chosen redraw it writes the sheet
and the redraw as JPEGs into <out>/img and lists them in <out>/data.json, with the check's findings; review/index.html
is copied beside them. The folder is then published as the artifact "HD-Teile Prüfung" (publish_files: index.html,
data.json and the pictures), whose database keeps the verdicts: collection "verdicts", one document per piece
(<machine>__<piece>) with picture (the redraw it is about), verdict ("ok" or "again"), comment and scope (where the
comment goes: "picture" a note for the next redraw of this piece, "unit" a rule in style/units/<id>.txt, "all" a rule
in style/rules.txt). A session reads them with db_list and acts on them."""
import argparse, json, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from part_sheets import BLENDER, ROOT, chosen

a = argparse.ArgumentParser()
a.add_argument("--out", default=os.path.join(ROOT, "renders", "hd-parts", "review"))
o = a.parse_args()
parts = os.path.join(ROOT, "renders", "hd-parts")
os.makedirs(os.path.join(o.out, "img"), exist_ok=True)
rows, jobs = [], []
for unit in sorted(os.listdir(parts)):
    listing = os.path.join(parts, unit, "pieces.json")
    if not os.path.exists(listing):
        continue
    found = json.load(open(listing, encoding="utf-8"))["pieces"]
    for piece in found:
        folder = os.path.join(parts, unit, piece["name"])
        picture = chosen(folder)
        if piece.get("same") or not picture:
            continue
        check = {}
        if os.path.exists(os.path.join(folder, "check.json")):
            check = json.load(open(os.path.join(folder, "check.json"), encoding="utf-8"))
        # The redraw's file carries its number, so a verdict on an older redraw is told from one on this one.
        number = check.get("picture", os.path.basename(picture)).replace(".png", "")
        sheet_jpg = f"img/{unit}-{piece['name']}-sheet.jpg"
        picture_jpg = f"img/{unit}-{piece['name']}-{number}.jpg"
        for source, target in ((os.path.join(folder, "sheet.png"), sheet_jpg), (picture, picture_jpg)):
            target = os.path.join(o.out, target)
            if not os.path.exists(target) or os.path.getmtime(target) < os.path.getmtime(source):
                jobs += [source, target]
        rows.append({"unit": unit, "piece": piece["name"], "kind": piece["kind"], "nodes": piece["nodes"],
                     "shared": [p["name"] for p in found if p.get("same") == piece["name"]],
                     "turn": piece.get("turn", 0), "sheet": sheet_jpg, "picture": picture_jpg, "number": number,
                     "tries": len(check.get("tries", [])) or 1, "ok": check.get("ok"),
                     "overlap": check.get("overlap"), "colours": check.get("colours"),
                     "faults": check.get("measured", []) + check.get("seen", [])})
if jobs:
    run = subprocess.run([BLENDER, "-b", "--factory-startup", "--python-exit-code", "1", "-P",
                          os.path.join(HERE, "to_jpeg.py"), "--", "1400", *jobs], capture_output=True, text=True)
    if run.returncode:
        sys.exit("to_jpeg.py failed:\n" + (run.stdout + run.stderr)[-2000:])
listed = {os.path.basename(r[k]) for r in rows for k in ("sheet", "picture")}
for old in os.listdir(os.path.join(o.out, "img")):  # pictures of redraws since replaced
    if old not in listed:
        os.remove(os.path.join(o.out, "img", old))
json.dump(rows, open(os.path.join(o.out, "data.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
shutil.copyfile(os.path.join(HERE, "review", "index.html"), os.path.join(o.out, "index.html"))
print(f"{len(rows)} pieces of {len({r['unit'] for r in rows})} machines in {o.out}, {len(jobs) // 2} pictures written")
