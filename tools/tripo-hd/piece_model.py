"""From a piece's chosen redraw to its mesh: the step after part_sheets.py --gemini and the user's OK on the review
page. Cuts each piece's chosen.png into its four views and has Meshy build one textured mesh from them
(tools/meshy/meshy_multi.py: Multi-Image to 3D, about 30 credits a piece), which fit_piece.py then lays onto the old
rig.
    python tools/tripo-hd/piece_model.py <id> [--only hull,r_hv] [--tris hull=3000,weapon=1000] [--dry]
Per piece it writes <piece>/views/1-front.png, 2-side.png, 3-back.png, 4-other.png (also what Tripo Studio's multiview
takes, should a piece be built there by hand) and <piece>/meshy/model.glb with look.png, four pictures of the mesh.
A piece that has a model.glb is left alone. Triangle counts are low on purpose (user 2026-10-29: low counts from Meshy
itself, reducing afterwards does not help): 3000 for a hull, 1000 for any other piece unless --tris says otherwise.
An eye box is not sent to Meshy (a plain box: it built a thin frame or slab of it): paint_piece.py lays its redraw
onto its own old shape, into <piece>/painted/model.glb, which fit_piece.py takes with --turn 270."""
import argparse, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from part_sheets import BLENDER, ROOT, chosen

VIEWS = ("1-front", "2-side", "3-back", "4-other")
a = argparse.ArgumentParser()
a.add_argument("id")
a.add_argument("--only", default="")
a.add_argument("--tris", default="")
a.add_argument("--dry", action="store_true")
a.add_argument("--out", help="the work folder, if not renders/hd-parts/<id> (as part_sheets.py --out)")
o = a.parse_args()
only = set(filter(None, o.only.split(",")))
tris = {"hull": 3000, **{k: int(v) for k, v in (pair.split("=") for pair in filter(None, o.tris.split(",")))}}
out = os.path.abspath(o.out) if o.out else os.path.join(ROOT, "renders", "hd-parts", o.id)


def blender(script, *args):
    run = subprocess.run([BLENDER, "-b", "--factory-startup", "--python-exit-code", "1", "-P",
                          os.path.join(HERE, script), "--", *args], capture_output=True, text=True)
    if run.returncode:
        sys.exit(f"{script} failed:\n" + (run.stdout + run.stderr)[-2000:])


for piece in json.load(open(os.path.join(out, "pieces.json"), encoding="utf-8"))["pieces"]:
    folder = os.path.join(out, piece["name"])
    picture = chosen(folder)
    if piece.get("same") or not picture or (only and piece["name"] not in only):
        continue
    views = [os.path.join(folder, "views", name + ".png") for name in VIEWS]
    os.makedirs(os.path.dirname(views[0]), exist_ok=True)
    for cell, view in enumerate(views, 1):
        if not os.path.exists(view) or os.path.getmtime(view) < os.path.getmtime(picture):
            blender("cell_png.py", picture, view, str(cell))
    if piece["kind"] == "eye box":
        painted = os.path.join(folder, "painted")
        blender("paint_piece.py", os.path.join(folder, "piece.glb"), picture, painted, "--eyes")
        blender("look_glb.py", os.path.join(painted, "model.glb"), os.path.join(painted, "look.png"))
        print(f"{piece['name']}: {os.path.join(painted, 'model.glb')} (painted on its own shape; fit with --turn 270)", flush=True)
        continue
    model = os.path.join(folder, "meshy")
    count = tris.get(piece["name"], tris.get(piece["kind"], 1000))
    if os.path.exists(os.path.join(model, "model.glb")):
        print(f"{piece['name']}: has a model", flush=True)
        continue
    run = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "meshy", "meshy_multi.py"), model, str(count),
                          *views, *(["--dry"] if o.dry else [])])
    if run.returncode:
        sys.exit(f"{piece['name']}: Meshy failed")
    if not o.dry:
        blender("look_glb.py", os.path.join(model, "model.glb"), os.path.join(model, "look.png"))
        print(f"{piece['name']}: {os.path.join(model, 'model.glb')}", flush=True)
