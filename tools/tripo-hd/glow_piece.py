"""Makes a fitted piece glow where its redraw shows light: Meshy gives a colour map, a normal map and a
metal-roughness map, no glow, so the Commander 5's pulse cannon stood there with a pale grey core (user 2026-12-07:
"leider leuchten die Waffen gar nicht so wie geplant"). The glow is read off the colour map: what is bright and
bluish there (--hue names another light) is the light the redraw painted, bare metal is as bright but grey. --hue white takes what is as good as white too (every channel above --white,
0.86): Tripo paints a white-hot core and muzzle white.
    blender -b --factory-startup -P glow_piece.py -- <classic> <id> <piece> [--energy 2.5] [--tint 0.5,0.72,1]
                                                     [--hue blue|green|red|white|any] [--bright 0.6] [--colour 0.035]
                                                     [--front 0.35] [--pure]
--front <dark> lights the muzzle too: what faces forward at the piece's front end and is darker than <dark> on the
colour map (a glowing muzzle is white on the redraw's white background, and Meshy paints it as dark glass in its
frame, as it took the eye box's eyes for holes). It glows in the tint, a little whiter.
Writes emission.png beside the piece's maps (classic/meshy/textures/<name>/: the light's own colour, half way to
--tint, black elsewhere) and names it in every part of the built export that carries those maps, with
"emissionEnergy" (how many times as bright as the map; the game multiplies, ClassicAssets.MakeMeshyMaterial). Pieces
that share the maps (the other cannon) glow with it. The glow is the same for every race; race-recolour.ps1 leaves
emission maps alone. Run again after fit_piece.py, which writes the parts afresh."""
import json, os, sys
import bpy
import numpy as np

args = sys.argv[sys.argv.index("--") + 1:]
opt = {args[i][2:]: args[i + 1] for i in range(len(args) - 1) if args[i].startswith("--") and args[i] != "--pure"}
classic, model_id, piece = [a for i, a in enumerate(args) if not a.startswith("--") and (i == 0 or not args[i - 1].startswith("--") or args[i - 1] == "--pure")][:3]
energy, bright, colour = float(opt.get("energy", 2.5)), float(opt.get("bright", 0.6)), float(opt.get("colour", 0.035))
tint = np.array([float(v) for v in opt.get("tint", "0.5,0.72,1").split(",")], np.float32)
hue = opt.get("hue", "blue")
classic = os.path.abspath(classic)  # Blender reads pictures from its own folder otherwise
path = os.path.join(classic, "built", "models", "red", model_id + ".json")
model = json.load(open(path))
entry = model.get("meshy", {}).get("pieces", {}).get(piece)
if entry is None:
    sys.exit(f"{piece} has no new mesh in {path}: run fit_piece.py first")
folder = entry["textures"]
albedo = next((n for n in os.listdir(os.path.join(classic, folder)) if n in ("albedo.jpg", "albedo.png")), None)
if albedo is None:
    sys.exit(f"no colour map in {folder}")
image = bpy.data.images.load(os.path.join(classic, folder, albedo))
w, h = image.size
rgb = np.array(image.pixels[:], np.float32).reshape(h, w, 4)[..., :3]
r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
lead = {"blue": b - np.maximum(r, g - 0.02), "green": g - np.maximum(r, b), "red": r - np.maximum(g, b),
        "any": np.full_like(r, 1.0),
        # blue, or as good as white: Tripo paints a white-hot core white, where Meshy left it pale blue
        "white": np.where(rgb.min(-1) > float(opt.get("white", 0.86)), 1.0, b - np.maximum(r, g - 0.02))}[hue]
lit = (rgb.max(-1) > bright) & (lead > colour)
# a soft rim, and no single specks: the mask blurred twice and cut again
soft = lit.astype(np.float32)
for _ in range(3):
    soft = (soft + np.roll(soft, 1, 0) + np.roll(soft, -1, 0) + np.roll(soft, 1, 1) + np.roll(soft, -1, 1)) / 5
soft = np.clip((soft - 0.25) / 0.5, 0, 1)
# --pure: the light is the tint alone, as bright as the map is there (Meshy paints a light pale, half white, and half of
# that would make the glow pale too: the Reaper's plasma rifle, user 2026-12-19 "das grün kann etwas leuchtender wirken")
glow = (tint * rgb.max(-1)[..., None] if "--pure" in args else rgb * 0.5 + tint * 0.5) * soft[..., None]

if "front" in opt:
    listing = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                                          "renders", "hd-parts", model_id, "pieces.json"), encoding="utf-8"))["pieces"]
    nodes = model["rig"]["nodes"]
    world = {}

    def matrix(v):
        m = np.eye(4)
        m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = v[0:3], v[3:6], v[6:9], v[9:12]
        return m

    def of(i):
        if i not in world:
            q = nodes[i]["parent"]
            world[i] = (of(q) @ matrix(nodes[i]["transform"])) if 0 <= q < len(nodes) and q != i else matrix(nodes[i]["transform"])
        return world[i]

    tris, uvs = [], []
    for i in next(q for q in listing if q["name"] == piece)["indices"]:
        for part in nodes[i]["parts"]:
            if (part.get("maps") or {}).get("albedo", "").startswith(folder + "/"):
                local = np.array(part["positions"], float).reshape(-1, 3)
                tris.append((of(i) @ np.c_[local, np.ones(len(local))].T).T[:, :3].reshape(-1, 3, 3))
                uvs.append(np.array(part["uvs"], float).reshape(-1, 3, 2))
    tris, uvs = np.concatenate(tris), np.concatenate(uvs)
    n = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    x = tris[..., 0]
    ahead = (np.abs(n[:, 0]) > 0.8) & (x.mean(1) > x.max() - 0.12 * (x.max() - x.min()))  # the front end's faces, wound either way
    muzzle = np.zeros((h, w), bool)
    for tri in uvs[ahead] * [w, h]:
        tri = tri * [1, -1] + [0, h]  # the export's v runs down from the top, the picture's rows up from the bottom
        lo, hi = np.floor(tri.min(0)).astype(int), np.ceil(tri.max(0)).astype(int)
        xs, ys = np.meshgrid(np.arange(max(lo[0], 0), min(hi[0], w)), np.arange(max(lo[1], 0), min(hi[1], h)))
        d = (tri[1, 1] - tri[2, 1]) * (tri[0, 0] - tri[2, 0]) + (tri[2, 0] - tri[1, 0]) * (tri[0, 1] - tri[2, 1])
        if abs(d) < 1e-9 or not xs.size:
            continue
        a = ((tri[1, 1] - tri[2, 1]) * (xs + 0.5 - tri[2, 0]) + (tri[2, 0] - tri[1, 0]) * (ys + 0.5 - tri[2, 1])) / d
        c = ((tri[2, 1] - tri[0, 1]) * (xs + 0.5 - tri[2, 0]) + (tri[0, 0] - tri[2, 0]) * (ys + 0.5 - tri[2, 1])) / d
        inside = (a >= 0) & (c >= 0) & (a + c <= 1)
        muzzle[ys[inside], xs[inside]] = True
    pane = muzzle & (rgb.max(-1) < float(opt["front"]))
    fill = pane.astype(np.float32)  # Meshy's glass is mottled: the gaps between its dark patches are glass too
    for step in (1, 3, 6, 6, 3, 1):
        fill = (fill + np.roll(fill, step, 0) + np.roll(fill, -step, 0) + np.roll(fill, step, 1) + np.roll(fill, -step, 1)) / 5
    pane = muzzle & (pane | (fill > 0.3))
    rim = max(2, w // 170)  # a frame stays dark round the light: the glass drawn in from the face's edge
    inner = pane.copy()
    for _ in range(rim):
        inner &= np.roll(inner, 1, 0) & np.roll(inner, -1, 0) & np.roll(inner, 1, 1) & np.roll(inner, -1, 1)
    edge = inner.astype(np.float32)
    for _ in range(4):
        edge = (edge + np.roll(edge, 1, 0) + np.roll(edge, -1, 0) + np.roll(edge, 1, 1) + np.roll(edge, -1, 1)) / 5
    glow = np.maximum(glow, (tint * 0.6 + 0.4) * edge[..., None])
    pane = inner
    print(f"muzzle: {int(ahead.sum())} faces at the front end, {100 * pane.mean():.2f} % of the map lit as its glass")
out = bpy.data.images.new("emission", w, h, alpha=False)
out.pixels[:] = np.concatenate([glow, np.ones((h, w, 1), np.float32)], -1).reshape(-1)
target = f"{folder}/emission.png"
out.filepath_raw = os.path.join(classic, target); out.file_format = "PNG"; out.save()

count = 0
for part in [p for n in model["rig"]["nodes"] for p in n["parts"]] + model.get("parts", []):
    if (part.get("maps") or {}).get("albedo", "").startswith(folder + "/"):
        part["maps"]["emission"] = target
        part["emissionEnergy"] = energy
        count += 1
entry["glow"] = {"hue": hue, "energy": energy, "front": opt.get("front"), "tint": [round(float(v), 3) for v in tint], "share": round(float(soft.mean()), 4)}
json.dump(model, open(path, "w"), separators=(",", ":"))
print(f"{target}: {100 * soft.mean():.1f} % of the map glows; named in {count} parts, {energy} times as bright; written {path}")
