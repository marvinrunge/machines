"""Writes boss2/bauen.py once: the Boss 1's bauen.py with the Boss 2's middle part (mitte.py)."""
D = "C:/Projekte/machines/renders/hd-parts/"; s = open(D + "boss/bauen.py", encoding="utf-8").read()


def swap(t, *pairs):
    for a, b in pairs:
        assert a in t, a
        t = t.replace(a, b)
    return t


head = s[s.index("import json"):s.index("hip = world(")]; torso = s[s.index("hip = world("):s.index("# --- engines;")]; eyes = s[s.index("# the box keeps"):]
head = swap(head, ('W = R + "renders/hd-parts/boss/"; KIND = sys.argv[1]', 'W = R + "renders/hd-parts/boss2/"'), ('f"ADMINISTRATOR_1_BOSS_T_WASP_{KIND}_STING"', '"ADMINISTRATOR_2_BOSS_T_BEE_BOMB"'),
            ('d = f"meshy/textures/administrator-1-boss-{tex}/"', 'd = f"meshy/textures/administrator-{1 if tex == \'rotor\' else 2}-boss-{tex}/"'))
torso = swap(torso, ('piece("rumpf")', 'piece("rumpf2")'), ('["body", "head", "ab", "tail"]', '["body", "head", "ab"]'), ("minlength=4", "minlength=3"),
             ("lab[np.abs(mid[:, 1]) > 1.95] = 0  # the arm stubs stay with the body\n", "lab[(np.abs(mid[:, 1]) > .9) & (mid[:, 2] > .3) & (mid[:, 0] > 1.4)] = 2  # the antennas go with the neck\n"))
doc = '"""The Boss 2 put together, red: the pieces of backen.py, the Boss 1\'s fan made lighter, collars and clamps in the steel sheet, on the\nold rig; the eye box carried over before (carry_piece.py). Blender\'s Python (numpy)."""\n'
open(D + "boss2/bauen.py", "w", encoding="utf-8").write(doc + head + torso + open(D + "boss2/mitte.py", encoding="utf-8").read() + eyes)
