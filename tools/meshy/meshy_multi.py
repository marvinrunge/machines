"""One textured mesh from up to four views with Meshy Multi-Image to 3D (the Geo Locator's new hull and leg, 2026-11-30).

    python tools/meshy/meshy_multi.py <out folder> <polycount> <front.png> [<view.png> ...] [--model meshy-7.1] [--dry]

The first picture is the front view (Meshy's rule for meshy-7.1), the others in any order. Sends them as data URIs with
should_remesh to the given triangle count, a 2K PBR texture from the same views, waits for the task and writes
model.glb, thumbnail.png and task.json into the folder; the task and its credits go to <out>/../meshy-log.json. A
folder that has a model.glb is skipped. The key is read as in meshy_gen.py and never printed.
--own-texture leaves the texture views out, so the model's own texture model paints from the views it built from:
texture views need the meshy-7 texture model, and only the meshy-6 texture model (--model meshy-6) brings an
emission map (docs.meshy.ai, read 2026-12-07), which is then saved as emission.png beside the model."""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from meshy_gen import api_key, call, data_uri, download, now  # noqa: E402

args = [a for a in sys.argv[1:] if not a.startswith("--")]
flags = sys.argv[1:]
model = flags[flags.index("--model") + 1] if "--model" in flags else "meshy-7.1"
if "--model" in flags:
    args.remove(model)
out, polycount, views = Path(args[0]), int(args[1]), [Path(a) for a in args[2:]]
if not 1 <= len(views) <= 4:
    sys.exit("one to four views")
if (out / "model.glb").is_file():
    sys.exit(f"{out}: has a model.glb")
images = [data_uri(v) for v in views]
body = {"image_urls": images, "ai_model": model, "should_remesh": True, "topology": "triangle",
        "target_polycount": polycount, "should_texture": True, "enable_pbr": True, "texture_resolution": "2k",
        "target_formats": ["glb"]}
if "--own-texture" not in flags:
    body["texture_image_urls"] = images
print(f"{out.name}: {len(views)} views, {model}, {polycount} triangles", flush=True)
if "--dry" in flags:
    sys.exit()
key = api_key()
out.mkdir(parents=True, exist_ok=True)
log_path = out.parent / "meshy-log.json"
log = json.loads(log_path.read_text("utf-8")) if log_path.is_file() else {"tasks": []}
balance = call("GET", "/balance", key=key).get("balance")
task_id = call("POST", "/multi-image-to-3d", body, key=key)["result"]
entry = {"name": out.name, "task_id": task_id, "ai_model": model, "target_polycount": polycount,
         "views": [v.name for v in views], "sent": now(), "balance_before": balance}
log["tasks"].append(entry)
log_path.write_text(json.dumps(log, indent=2) + "\n", "utf-8")
print(f"sent {task_id}, balance {balance}", flush=True)
started = time.time()
while True:
    time.sleep(15)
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
if task.get("status") == "SUCCEEDED":
    download(task["model_urls"]["glb"], out / "model.glb")
    if task.get("thumbnail_url"):
        download(task["thumbnail_url"], out / "thumbnail.png")
    (out / "task.json").write_text(json.dumps(task, indent=2) + "\n", "utf-8")
    glow = next((maps["emission"] for maps in task.get("texture_urls") or [] if maps.get("emission")), None)
    if glow:
        download(glow, out / "emission.png")
        entry["emission"] = True
else:
    entry["error"] = (task.get("task_error") or {}).get("message")
entry["balance_after"] = call("GET", "/balance", key=key).get("balance")
log_path.write_text(json.dumps(log, indent=2) + "\n", "utf-8")
print(f"{out.name}: {entry['status']} after {entry['seconds']} s, balance {entry['balance_after']}"
      + (f", {entry.get('error')}" if entry.get("error") else ""), flush=True)
