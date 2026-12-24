"""clip.py <model.json> <out.json> [clip]: a copy for the Studio; a clip named here takes the walk's place (this Studio films only "walk"). GUN=1 hangs the Grunt 3's heavy bolter on the mount."""
import json, os, sys
m = json.load(open(sys.argv[1])); A = m["rig"]["animations"]
if len(sys.argv) > 3 and sys.argv[3]: A["walk"] = A[sys.argv[3]]
if os.environ.get("GUN"):
    g = next(n for n in json.load(open("C:/Projekte/machines/classic/built/models/red/AGGRESSOR_3_GRUNT_LR_HEAVY_BOLTER1_X2.json"))["rig"]["nodes"] if n["name"] == "l_gun"); next(n for n in m["rig"]["nodes"] if n["name"] == "gun")["parts"] = g["parts"]
json.dump(m, open(sys.argv[2], "w"), separators=(",", ":"))
