"""Meshy Retexture for a mesh of ours, its unwrap kept. Pictures as data URIs; neither the key nor a signed address is printed or written.
  python -I meshy_farbe.py <out folder> <mesh.glb> <front.png> [more views] [--model meshy-7] [--style] [--2k] [--prompt "text"]
--style: the first picture as image_style_url instead of multiview_image_urls. Costs are noted in <out>/kosten.json."""
import base64, json, sys, time
from pathlib import Path
sys.path.insert(0, "C:/Projekte/machines/tools/meshy")
from meshy_gen import api_key, call, data_uri, download, now  # noqa: E402
f = sys.argv[1:]; g = lambda n, d=None: f[f.index(n) + 1] if n in f else d; skip = {f.index(n) + 1 for n in ("--model", "--prompt") if n in f}
a = [x for i, x in enumerate(f) if not x.startswith("--") and i not in skip]; out, mesh, views = Path(a[0]), Path(a[1]), [Path(x) for x in a[2:]]
if (out / "base_color.png").is_file(): sys.exit("already there")
body = {"model_url": "data:model/gltf-binary;base64," + base64.b64encode(mesh.read_bytes()).decode(), "enable_original_uv": True, "enable_pbr": True, "ai_model": g("--model", "meshy-7"), "target_formats": ["glb"], "texture_resolution": "2k" if "--2k" in f else "4k"}
if g("--prompt"): body["text_style_prompt"] = g("--prompt")[:600]
elif "--style" in f: body["image_style_url"] = data_uri(views[0])
else: body["multiview_image_urls"] = [data_uri(v) for v in views]
key = api_key(); out.mkdir(parents=True, exist_ok=True); b0 = call("GET", "/balance", key=key).get("balance"); tid = call("POST", "/retexture", body, key=key)["result"]; t0 = time.time(); print("sent", tid, "balance", b0, flush=True); (out / "id.txt").write_text(tid)
while True:
    time.sleep(10)
    try: t = call("GET", f"/retexture/{tid}", key=key)
    except RuntimeError: print("poll failed, again", flush=True); continue
    if t.get("status") not in ("PENDING", "IN_PROGRESS"): break
got = []
if t.get("status") == "SUCCEEDED":
    for m in t.get("texture_urls") or []:
        for k, u in m.items():
            if u: download(u, out / f"{k}.png"); got.append(k)
    if (t.get("model_urls") or {}).get("glb"): download(t["model_urls"]["glb"], out / "model.glb")
b1 = call("GET", "/balance", key=key).get("balance"); (out / "kosten.json").write_text(json.dumps({"task": tid, "status": t.get("status"), "at": now(), "credits": t.get("consumed_credits"), "before": b0, "after": b1}))
print(t.get("status"), round(time.time() - t0), "s", "credits", t.get("consumed_credits"), "balance", b1, got, (t.get("task_error") or {}).get("message") or "")
