s = open("kette.py", encoding="utf8").read()
s = s.replace('    elif k == "rassen"', '''    elif k == "posebild":      # <phase>:<az_el>,... the poses pose.py wrote
        for q in v.split(","): p, a = q.split(":"); O = Z + f"bild-hand-harvester-pose/{p}/"; shutil.copy(Z + ID(3) + ".json", O); [shutil.copy(f, B + f"hand-harvester-pose-{p}-{a}.png") for f in studio("hand-harvester-pose-roh", O, a) if f.endswith(f"-{n}-context.png")]
    elif k == "rassen"''', 1).replace('w.partition("="); k, _, p = k.partition(":")', 'w.partition("="); k, _, p = k.partition(":")', 1); open("kette.py", "w", encoding="utf8").write(s)
