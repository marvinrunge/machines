"""Fetch an already sent Meshy 7.5 multi-image task into its folder (after a restart), no new task. holen.py <folder> <task id>"""
import json, sys, time
from pathlib import Path
sys.path.insert(0, "C:/Projekte/machines/tools/meshy")
from meshy_gen import api_key, call, download, now
out, task_id = Path(sys.argv[1]), sys.argv[2]; key = api_key()
while True:
    task = call("GET", f"/multi-image-to-3d/{task_id}", key=key)
    if task.get("status") not in ("PENDING", "IN_PROGRESS"): break
    time.sleep(20)
print("status", task.get("status"), "credits", task.get("consumed_credits"))
def files(node, path=()):
    if isinstance(node, dict):
        for k, v in node.items(): yield from files(v, path + (str(k),))
    elif isinstance(node, list):
        for i, v in enumerate(node): yield from files(v, path + (str(i),))
    elif isinstance(node, str) and node.startswith("http"): yield path, node
saved = []
if task.get("status") == "SUCCEEDED":
    out.mkdir(exist_ok=True); (out / "task.json").write_text(json.dumps(task, indent=2) + "\n", "utf-8")
    for path, url in files(task):
        if path[0] in ("thumbnail_url", "video_url", "preceding_tasks"): name = "thumbnail.png" if path[0] == "thumbnail_url" else None
        else:
            leaf = path[-1]; ext = url.split("?")[0].rsplit(".", 1)[-1].lower()
            stem = "_".join(p for p in path if not p.isdigit() and p not in ("model_urls", "texture_urls"))
            name = f"{stem}.{ext}" if ext in ("glb", "fbx", "obj", "usdz", "png", "jpg", "jpeg", "mtl", "stl") else None
            if path[0] == "model_urls" and len(path) == 2: name = f"model.{leaf}"
        if name: download(url, out / name); saved.append(name)
lp = out.parent / "meshy-log.json"; log = json.loads(lp.read_text("utf-8"))
for e in log["tasks"]:
    if e["task_id"] == task_id: e.update(status=task.get("status"), finished=now(), credits=task.get("consumed_credits"), files=saved)
if not any(e["name"] == "m-vortex" for e in log["tasks"]):
    log["tasks"].append({"name": "m-vortex", "task_id": "01a29a99-6c87-746f-bf4d-c866b65bb524", "ai_model": "meshy-7.5", "status": "SUCCEEDED", "credits": 40, "note": "entry lost to a concurrent log write, added back"})
lp.write_text(json.dumps(log, indent=2) + "\n", "utf-8"); print("saved", saved)
