"""Colours the low-poly companion of a meshy75.py run with Meshy Retexture from the same views (user 2026-12-18).

    python tools/meshy/meshy75_retex.py <run folder> <front.png> [<view.png> ...] [--2k] [--dry]

Reads low_poly.id from <run folder>/task.json, sends it as input_task_id with the views as multiview_image_urls
(first = front), ai_model meshy-7, PBR, 4K (--2k for 2K), and writes the textured model and its maps into
<run folder>/retex. The task and its credits go to the run's meshy-log.json. Neither the key nor any download
address is printed."""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from meshy_gen import api_key, call, data_uri, download, now  # noqa: E402

flags = sys.argv[1:]
args = [a for a in flags if not a.startswith("--")]
run, views = Path(args[0]), [Path(a) for a in args[1:]]
if not 1 <= len(views) <= 4:
    sys.exit("one to four views")
task = json.loads((run / "task.json").read_text("utf-8"))
low = task.get("low_poly") or {}
low_id = low.get("id") if isinstance(low, dict) else None
if not low_id:
    sys.exit(f"no low_poly id in task.json (keys: {list(task)})")
out = run / "retex"
if (out / "model.glb").is_file():
    sys.exit(f"{out}: has a model.glb")
body = {"input_task_id": low_id, "multiview_image_urls": [data_uri(v) for v in views], "ai_model": "meshy-7",
        "enable_original_uv": True, "enable_pbr": True, "texture_resolution": "2k" if "--2k" in flags else "4k",
        "target_formats": ["glb", "fbx"]}
print(f"{run.name}: retexture low poly, {len(views)} views, {body['texture_resolution']}", flush=True)
if "--dry" in flags:
    sys.exit()
key = api_key()
out.mkdir(parents=True, exist_ok=True)
log_path = run.parent / "meshy-log.json"
log = json.loads(log_path.read_text("utf-8")) if log_path.is_file() else {"tasks": []}
balance = call("GET", "/balance", key=key).get("balance")
task_id = call("POST", "/retexture", body, key=key)["result"]
entry = {"name": run.name + "/retex", "task_id": task_id, "kind": "retexture", "input": low_id,
         "views": [v.name for v in views], "sent": now(), "balance_before": balance}
log["tasks"].append(entry)
log_path.write_text(json.dumps(log, indent=2) + "\n", "utf-8")
print(f"sent {task_id}, balance {balance}", flush=True)
started = time.time()
while True:
    time.sleep(20)
    try:
        t = call("GET", f"/retexture/{task_id}", key=key)
    except RuntimeError as error:
        print(f"poll failed ({error}), trying again", flush=True)
        continue
    if t.get("status") in ("PENDING", "IN_PROGRESS"):
        continue
    break
entry.update(status=t.get("status"), finished=now(), seconds=round(time.time() - started),
             credits=t.get("consumed_credits"))
saved = []
if t.get("status") == "SUCCEEDED":
    (out / "task.json").write_text(json.dumps(t, indent=2) + "\n", "utf-8")
    for fmt, url in (t.get("model_urls") or {}).items():
        if url:
            download(url, out / f"model.{fmt}"); saved.append(f"model.{fmt}")
    for maps in t.get("texture_urls") or []:
        for kind, url in maps.items():
            if url:
                download(url, out / f"{kind}.png"); saved.append(f"{kind}.png")
    if t.get("thumbnail_url"):
        download(t["thumbnail_url"], out / "thumbnail.png")
    entry["files"] = saved
else:
    entry["error"] = (t.get("task_error") or {}).get("message")
entry["balance_after"] = call("GET", "/balance", key=key).get("balance")
log_path.write_text(json.dumps(log, indent=2) + "\n", "utf-8")
print(f"{run.name}: retexture {entry['status']} after {entry['seconds']} s, {entry.get('credits')} credits, "
      f"balance {entry['balance_after']}, files {saved}" + (f", {entry.get('error')}" if entry.get("error") else ""),
      flush=True)
