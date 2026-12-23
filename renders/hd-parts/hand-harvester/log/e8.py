s = open("kette.py", encoding="utf8").read()
s = s.replace('    elif k == "rassen"', '''    elif k == "ohne":      # without its guns: the closed mounts
        O = Z + f"bild-hand-harvester-ohne-{m}/"; os.makedirs(O, exist_ok=True); shutil.copy(Z + ID(3) + ".json", O); a = json.load(open(Z + ID(n) + ".json", encoding="utf8")); [q.update(parts=[]) for q in a["rig"]["nodes"] if q["name"].startswith("recoil")]; a["rig"]["animations"] = {}; json.dump(a, open(O + ID(n) + ".json", "w"))
        for b in v.split(","): [shutil.copy(f, B + f"hand-harvester-ohne{m}-{b}.png") for f in studio(f"hand-harvester-ohne{m}-roh-{b}", O, b) if f.endswith(f"-{n}-context.png")]
    elif k == "rassen"''', 1); open("kette.py", "w", encoding="utf8").write(s)
