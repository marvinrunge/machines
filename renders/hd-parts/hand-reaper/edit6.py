"""puts neu.py.txt (body, arm, stub) into rumpf/modell.py; mast and pelvis come from the first version. edit6.py <pieces before the pelvis in the first version>"""
import sys
D = "C:/Projekte/machines/renders/hd-parts/hand-reaper/"; s = open(D + "rumpf/modell-topf.py.txt", encoding="utf8").read(); new = open(D + "neu.py.txt", encoding="utf8").read()
a, b = s.index("def O(x1"), s.index("def pelvis(k)"); old = s[a:b]; s = s[:a] + new + old[old.index("    L = [(1.375"):] + s[b:]
s = s.replace("stub(k); pelvis(k)", "stub(k); k.n = %s; pelvis(k)      # the pelvis keeps the piece numbers its paint hangs on" % sys.argv[1])
open(D + "rumpf/modell.py", "w", encoding="utf8").write(s)
