"""A new texture for a finished mesh with Meshy's Retexture, the geometry and UVs kept (user 2026-12-18 on the
Dozer's arms: "nur neu texturieren lassen mit Meshy").

    python tools/meshy/meshy_retexture.py <out folder> <model.glb> [--style <picture>] [--prompt <text file>]
                                          [--model latest] [--dry]

Sends the GLB as a data URI with enable_original_uv and enable_pbr, a style picture (--style, as a data URI) and/or a
text prompt, waits for the task and writes model.glb and the maps (base_color, metallic, roughness, normal) into the
folder; the task and its credits go to <out>/../meshy-log.json. A folder that has a model.glb is skipped. The key is
read as in meshy_gen.py and never printed."""
import base64
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from meshy_gen import api_key, call, data_uri, download, now  # noqa: E402

flags = sys.argv[1:]


def flag(name, default=None):
    return flags[flags.index(name) + 1] if name in flags else default


args, skip = [], set()
for i, a in enumerate(flags):
    if a.startswith("--"):
        if a in ("--style", "--prompt", "--model"):
            skip.add(i + 1)
    elif i not in skip:
        args.append(a)
out, mesh = Path(args[0]), Path(args[1])
style, prompt_path, model = flag("--style"), flag("--prompt"), flag("--model", "latest")
if (out / "model.glb").is_file():
    sys.exit(f"{out}: has a model.glb")
body = {"model_url": "data:model/gltf-binary;base64," + base64.b64encode(mesh.read_bytes()).decode(),
        "enable_original_uv": True, "enable_pbr": True, "ai_model": model}
if style:
    body["image_style_url"] = data_uri(Path(style))
if prompt_path:
    body["text_style_prompt"] = Path(prompt_path).read_text("utf-8").strip()[:600]
if not style and not prompt_path:
    sys.exit("a --style picture or a --prompt is needed")
print(f"{out.name}: {mesh.name} ({mesh.stat().st_size // 1024} KB), {model}, style {bool(style)}, prompt {bool(prompt_path)}",
      flush=True)
if "--dry" in flags:
    sys.exit()
key = api_key()
out.mkdir(parents=True, exist_ok=True)
log_path = out.parent / "meshy-log.json"
log = json.loads(log_path.read_text("utf-8")) if log_path.is_file() else {"tasks": []}
balance = call("GET", "/balance", key=key).get("balance")
task_id = call("POST", "/retexture", body, key=key)["result"]
entry = {"name": out.name, "task_id": task_id, "kind": "retexture", "ai_model": model, "sent": now(),
         "balance_before": balance}
log["tasks"].append(entry)
log_path.write_text(json.dumps(log, indent=2) + "\n", "utf-8")
print(f"sent {task_id}, balance {balance}", flush=True)
while True:
    time.sleep(15)
    try:
        task = call("GET", f"/retexture/{task_id}", key=key)
    except RuntimeError as error:
        print(f"poll failed ({error}), trying again", flush=True)
        continue
    if task.get("status") in ("PENDING", "IN_PROGRESS"):
        continue
    break
entry["status"] = task.get("status")
entry["finished"] = now()
if task.get("status") != "SUCCEEDED":
    entry["error"] = task.get("task_error")
    log_path.write_text(json.dumps(log, indent=2) + "\n", "utf-8")
    sys.exit(f"task {task.get('status')}: {task.get('task_error')}")
download(task["model_urls"]["glb"], out / "model.glb")
for maps in task.get("texture_urls") or []:
    for kind, url in maps.items():
        if url:
            download(url, out / f"{kind}.png")
entry["balance_after"] = call("GET", "/balance", key=key).get("balance")
log_path.write_text(json.dumps(log, indent=2) + "\n", "utf-8")
(out / "task.json").write_text(json.dumps({k: v for k, v in task.items() if not k.endswith("_urls")}, indent=2), "utf-8")
print(f"done, balance {entry['balance_after']}", flush=True)
