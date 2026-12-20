"""One building (or machine) from up to four views with Meshy 7.5 Multi-Image to 3D and its low-poly companion
(the factories' second Meshy round, 2026-12-18, the settings the user agreed to).

    python tools/meshy/meshy75.py <out folder> <front.png> [<view.png> ...] [--2k] [--no-low] [--dry]

The first picture is the front view (Meshy's rule for meshy-7.5), the others in any order. Sends them as data URIs with
image enhancement, a 4K PBR texture from the same views (--2k for 2K), and add_low_poly with low detail (the low-poly
model comes with UVs and a normal map but no colours: recolour it with meshy_retexture.py). Waits for the task and
writes every model file the task offers into the folder (model.glb, model.fbx, low_poly.glb, ...), the texture maps,
the thumbnail and task.json; the task and its credits go to <out>/../meshy-log.json. A folder with a model.glb is
skipped. The key is read as in meshy_gen.py; neither the key nor any download address is printed."""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from meshy_gen import api_key, call, data_uri, download, now  # noqa: E402

flags = sys.argv[1:]
args = [a for a in flags if not a.startswith("--")]
out, views = Path(args[0]), [Path(a) for a in args[1:]]
if not 1 <= len(views) <= 4:
    sys.exit("one to four views")
if (out / "model.glb").is_file():
    sys.exit(f"{out}: has a model.glb")
images = [data_uri(v) for v in views]
body = {"image_urls": images, "ai_model": "meshy-7.5", "image_enhancement": True,
        "should_texture": True, "enable_pbr": True, "texture_resolution": "2k" if "--2k" in flags else "4k",
        "texture_image_urls": images, "target_formats": ["glb", "fbx"]}
if "--no-low" not in flags:
    body.update(add_low_poly=True, low_poly_detail="low", low_poly_target_formats=["glb", "fbx"])
print(f"{out.name}: {len(views)} views, meshy-7.5, texture {body['texture_resolution']}, "
      f"low poly {'on' if body.get('add_low_poly') else 'off'}", flush=True)
if "--dry" in flags:
    sys.exit()
key = api_key()
out.mkdir(parents=True, exist_ok=True)
log_path = out.parent / "meshy-log.json"
log = json.loads(log_path.read_text("utf-8")) if log_path.is_file() else {"tasks": []}
balance = call("GET", "/balance", key=key).get("balance")
task_id = call("POST", "/multi-image-to-3d", body, key=key)["result"]
entry = {"name": out.name, "task_id": task_id, "ai_model": "meshy-7.5", "views": [v.name for v in views],
         "settings": {k: v for k, v in body.items() if k not in ("image_urls", "texture_image_urls")},
         "sent": now(), "balance_before": balance}
log["tasks"].append(entry)
log_path.write_text(json.dumps(log, indent=2) + "\n", "utf-8")
print(f"sent {task_id}, balance {balance}", flush=True)
started = time.time()
while True:
    time.sleep(20)
    try:
        task = call("GET", f"/multi-image-to-3d/{task_id}", key=key)
    except RuntimeError as error:
        print(f"poll failed ({error}), trying again", flush=True)
        continue
    if task.get("status") in ("PENDING", "IN_PROGRESS"):
        continue
    break
entry.update(status=task.get("status"), finished=now(), seconds=round(time.time() - started),
             credits=task.get("consumed_credits"))


def files(node, path=()):
    """Every download address in the task, with the keys that lead to it."""
    if isinstance(node, dict):
        for k, v in node.items():
            yield from files(v, path + (str(k),))
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from files(v, path + (str(i),))
    elif isinstance(node, str) and node.startswith("http"):
        yield path, node


saved = []
if task.get("status") == "SUCCEEDED":
    (out / "task.json").write_text(json.dumps(task, indent=2) + "\n", "utf-8")
    for path, url in files(task):
        if path[0] in ("thumbnail_url", "video_url", "preceding_tasks"):
            name = "thumbnail.png" if path[0] == "thumbnail_url" else None
        else:
            leaf = path[-1]
            ext = url.split("?")[0].rsplit(".", 1)[-1].lower()
            stem = "_".join(p for p in path if not p.isdigit() and p not in ("model_urls", "texture_urls"))
            name = f"{stem}.{ext}" if ext in ("glb", "fbx", "obj", "usdz", "png", "jpg", "jpeg", "mtl", "stl") else None
            if path[0] == "model_urls" and len(path) == 2:
                name = f"model.{leaf}"
        if name:
            download(url, out / name)
            saved.append(name)
    entry["files"] = saved
else:
    entry["error"] = (task.get("task_error") or {}).get("message")
entry["balance_after"] = call("GET", "/balance", key=key).get("balance")
log_path.write_text(json.dumps(log, indent=2) + "\n", "utf-8")
print(f"{out.name}: {entry['status']} after {entry['seconds']} s, {entry.get('credits')} credits, "
      f"balance {entry['balance_after']}, files {saved}" + (f", {entry.get('error')}" if entry.get("error") else ""),
      flush=True)
