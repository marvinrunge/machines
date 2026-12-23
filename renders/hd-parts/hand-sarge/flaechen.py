"""Nodes of the trial models with many surfaces (Godot's mesh takes 256)."""
import json, glob, os, sys
def walk(o, p):
    if isinstance(o, dict):
        for k, v in o.items():
            if k == "parts" and isinstance(v, list):
                if len(v) > 60: print(os.path.basename(f)[:70], p, len(v))
            walk(v, p + "/" + k)
    elif isinstance(o, list) and o and isinstance(o[0], dict):
        for i, v in enumerate(o): walk(v, p + "/%s" % v.get("name", i))
for f in sorted(glob.glob("C:/Projekte/machines/renders/hd-parts/probe-hand/*.json")): walk(json.load(open(f)), "")
