"""knoten.py <model name part> : nodes with parent, position, mesh box, triangles, maps"""
import json, sys, glob
for a in sys.argv[1:]:
    for f in glob.glob("C:/Projekte/machines/renders/hd-parts/probe-hand/" + a + ".json"):
        d = json.load(open(f)); print(f.split("\\")[-1], list(d)[:8]); ns = d.get("nodes") or d.get("parts") or d.get("links"); print(list(ns[0])); 
        for i, n in enumerate(ns): print(i, {k: (v if len(str(v)) < 90 else "%s.." % str(v)[:60]) for k, v in n.items()})
