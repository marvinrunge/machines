"""Redraws textures of the original in high detail with Gemini's image models, keeping their layout.

Upscaling (tools/texture-upscale, classic/hd) only enlarges the originals, which are 64 to 128 pixels; this has a
picture model draw each again at 2048 pixels from the enlarged one, every shape where it was (the models' texture
coordinates stay as they are), its surfaces in the look of a style picture. It is for textures seen up close, such as
the Pod's interior that the story's pod shows from inside.

    python tools/texture-redraw/redraw.py <set> [--variants N] [--only name,...]
    python tools/texture-redraw/redraw.py <set> --choose name=k[,name=k...]

A set (sets/<set>.json) names the style picture, the textures and what each shows. The redrawn pictures are written to
classic/redraw/<texture folder>/<name>_v<k>.png (classic/ is the player's own copy and is never shipped); the one chosen
is written as <name>.png beside them with its normal and roughness maps (<name>_n.png, <name>_r.png, made as
HdTextures.SaveMaps makes them), and the game's HD look uses it in place of the enlarged one (HdTextures.AlbedoPath). The key comes from
GEMINI_API_KEY (or GOOGLE_API_KEY) and is only sent to Google.
"""
import argparse
import base64
import io
import json
import os
import pathlib
import sys
import time
import urllib.error
import urllib.request

import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[2]
API = "https://generativelanguage.googleapis.com/v1beta"

COMMON = (
    "The first picture is a texture of a 1990s game, UV-mapped onto a 3D model, enlarged from a tiny original. "
    "Redraw it as a sharp, high-resolution, finely detailed texture with exactly the same layout: every shape, edge, "
    "opening, band and colour region stays at exactly the same place and size, and the picture fills the whole square "
    "to its borders. Flat and seen straight on, as a texture is: no perspective, no light or shadow falling on it, no "
    "frame, no border, nothing added. Keep its colours. Give its surfaces the material of the second picture: painted "
    "crimson steel plates with fine scratches, worn edges and small rivets, and dark gunmetal, a little dust in the "
    "corners. No text and no new logos."
)


def gemini(model, parts, size):
    key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not key:
        sys.exit("GEMINI_API_KEY is not set")
    body = {
        "contents": [{"role": "user", "parts": parts}],
        "generationConfig": {"responseModalities": ["TEXT", "IMAGE"], "imageConfig": {"aspectRatio": "1:1", "imageSize": size}},
    }
    request = urllib.request.Request(f"{API}/models/{model}:generateContent", data=json.dumps(body).encode(),
                                     headers={"x-goog-api-key": key, "Content-Type": "application/json"}, method="POST")
    for wait in (15, 30, 60, None):
        try:
            with urllib.request.urlopen(request, timeout=300) as response:
                answer = json.loads(response.read())
            break
        except urllib.error.HTTPError as error:
            if error.code not in (429, 500, 503) or wait is None:
                raise RuntimeError(f"Gemini {error.code}: {error.read().decode('utf-8', 'replace')[:400]}") from None
            time.sleep(wait)
    for candidate in answer.get("candidates", []):
        for part in candidate.get("content", {}).get("parts", []):
            data = part.get("inlineData") or part.get("inline_data")
            if data and data.get("data"):
                return Image.open(io.BytesIO(base64.b64decode(data["data"]))).convert("RGB")
    raise RuntimeError(f"no picture: {json.dumps(answer)[:400]}")


def picture(image, side=1024):
    buffer = io.BytesIO()
    image.convert("RGB").resize((side, side), Image.LANCZOS).save(buffer, "PNG")
    return {"inlineData": {"mimeType": "image/png", "data": base64.b64encode(buffer.getvalue()).decode()}}


def box_blur(values, radius, passes):
    """A box blur of the given radius along both axes, repeated (three passes come close to a Gaussian); edges repeat."""
    for _ in range(passes):
        for axis in (0, 1):
            padded = np.pad(values, [(radius + 1, radius)] * 2, mode="edge")
            summed = np.cumsum(padded, axis=axis)
            if axis == 0:
                values = (summed[2 * radius + 1:, :] - summed[:-2 * radius - 1, :])[:, radius + 1:-radius or None] / (2 * radius + 1)
            else:
                values = (summed[:, 2 * radius + 1:] - summed[:, :-2 * radius - 1])[radius + 1:-radius or None, :] / (2 * radius + 1)
    return values


def save_maps(picture, stem, bump=24.0, coarse_radius=12):
    """The normal and roughness maps, guessed from the picture's brightness as HdTextures.SaveMaps guesses them: fine
    detail (the brightness less its blur) is height, so panel lines and rivets sink in; darker, recessed spots are rougher."""
    rgb = np.asarray(picture.convert("RGB"), dtype=np.float32) / 255
    luminance = rgb @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
    fine = box_blur(luminance, 1, 1)
    coarse = box_blur(luminance, coarse_radius, 3)
    height = np.pad(fine - coarse, 1, mode="edge")
    dx = (height[:-2, 2:] + 2 * height[1:-1, 2:] + height[2:, 2:] - height[:-2, :-2] - 2 * height[1:-1, :-2] - height[2:, :-2]) / 8
    dy = (height[2:, :-2] + 2 * height[2:, 1:-1] + height[2:, 2:] - height[:-2, :-2] - 2 * height[:-2, 1:-1] - height[:-2, 2:]) / 8
    normal = np.stack([-dx * bump, dy * bump, np.ones_like(dx)], axis=-1)
    normal /= np.linalg.norm(normal, axis=-1, keepdims=True)
    Image.fromarray(np.round((normal * 0.5 + 0.5) * 255).astype(np.uint8), "RGB").save(f"{stem}_n.png")
    rough = 0.55 + (0.45 - coarse) * 0.35 + np.clip(-(fine - coarse) * 2, 0, 0.3)
    Image.fromarray(np.round(np.clip(rough, 0.25, 1) * 255).astype(np.uint8), "L").save(f"{stem}_r.png")


def choose(spec, chosen):
    for pick in chosen.split(","):
        name, variant = pick.split("=")
        texture = next(t for t in spec["textures"] if pathlib.PurePosixPath(t["texture"]).stem.lower() == name)
        folder = ROOT / "classic" / "redraw" / pathlib.PurePosixPath(texture["texture"]).parent
        picture = Image.open(folder / f"{name}_v{variant}.png").convert("RGB")
        stem = folder / name
        picture.save(f"{stem}.png")
        save_maps(picture, stem)
        # The metal mask and the GPU's copies are made again by the game from the new picture.
        for old in folder.glob(f"{name}_m.png*"):
            old.unlink()
        for old in folder.glob(f"{name}*.png.dds"):
            old.unlink()
        print(f"{name}: variant {variant} chosen, {picture.size[0]}x{picture.size[1]}, with its maps")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("set")
    parser.add_argument("--variants", type=int, default=2)
    parser.add_argument("--only", default="")
    parser.add_argument("--model", default="gemini-3-pro-image")
    parser.add_argument("--size", default="2K")
    parser.add_argument("--choose", default="")
    args = parser.parse_args()
    spec = json.loads((pathlib.Path(__file__).parent / "sets" / f"{args.set}.json").read_text(encoding="utf-8"))
    if args.choose:
        choose(spec, args.choose)
        return
    style = Image.open(ROOT / spec["style"]["picture"])
    if "crop" in spec["style"]:
        style = style.crop(tuple(spec["style"]["crop"]))
    only = {name for name in args.only.split(",") if name}
    for texture in spec["textures"]:
        relative = pathlib.PurePosixPath(texture["texture"])
        name = relative.stem.lower()
        if only and name not in only:
            continue
        source = ROOT / "classic" / "hd" / relative.parent / f"{name}.png"
        out = ROOT / "classic" / "redraw" / relative.parent
        out.mkdir(parents=True, exist_ok=True)
        original = Image.open(source)
        for variant in range(1, args.variants + 1):
            target = out / f"{name}_v{variant}.png"
            if target.exists():
                print(f"{target.relative_to(ROOT)} is there")
                continue
            prompt = COMMON + " What it shows: " + texture["shows"]
            drawn = gemini(args.model, [picture(original), picture(style), {"text": prompt}], args.size)
            drawn.save(target)
            print(f"{target.relative_to(ROOT)}: {drawn.size[0]}x{drawn.size[1]}", flush=True)


if __name__ == "__main__":
    main()
