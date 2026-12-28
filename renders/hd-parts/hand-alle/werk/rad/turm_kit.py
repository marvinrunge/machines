"""One-off: the kit gets a further paint (extra), the shade script turned nodes, the assembler machines without an eye box."""
W = "C:/Projekte/machines/renders/hd-parts/rad/"
def ed(f, *ps):
    t = open(W + f, encoding="utf8").read()
    for a, b in ps: assert t.count(a) == 1, (f, t.count(a), a); t = t.replace(a, b)
    open(W + f, "w", encoding="utf8", newline="\n").write(t)
ed("baukasten.py", ('"gun": 8, "glass": 9}', '"gun": 8, "glass": 9, "extra": 10}      # extra: a machine\'s own further paint'), ('"glass": ((.05, .07, .08), .25, .1)}', '"glass": ((.05, .07, .08), .25, .1), "extra": ((.10, .13, .24), .60, 0)}'),
   ('coat = is_("red", "yellow", "stripe", "black")', 'coat = is_("red", "yellow", "stripe", "black", "extra")'))
ed("weit_ao.py", ('; assert np.allclose(t[:9].reshape(3, 3), np.eye(3), atol=1e-4), n["name"]', '      # turned nodes do not matter, every part is baked alone'), ('        i = np.array(p["indices"], int)\n', '        i = np.array(p["indices"], int)\n        if n["name"] not in want: continue\n'))
ed("einbau.py", ('fi = next(i for i, n in enumerate(N) if n["name"] == "fplat"); FP', 'if "fplat" not in [n["name"] for n in N]:      # emplacements have no eye box\n    m["spinners"] = []; json.dump(m, open(J, "w"), separators=(",", ":")); print("old meshes left in", [n["name"] for i, n in enumerate(N) if n["parts"] and i not in done]); sys.exit()\nfi = next(i for i, n in enumerate(N) if n["name"] == "fplat"); FP'))
