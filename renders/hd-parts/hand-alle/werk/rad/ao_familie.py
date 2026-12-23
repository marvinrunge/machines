"""One-off: weit_ao.py learns a family: with=<node+node+...> parts that never move against each other shade each other (Commander 5: body, head, eye box; user 2026-12-22)."""
f = "C:/Projekte/machines/renders/hd-parts/rad/weit_ao.py"; t = open(f, encoding="utf8").read()
def one(a, b):
    global t; assert t.count(a) == 1, (t.count(a), a[:70]); t = t.replace(a, b)
one('<node,node>..."""', '<node,node>...\nwith=<node+node...>: these nodes never move against each other and shade each other"""')
one("want = {", 'fam = [x for a in A if a.startswith("with=") for x in a[5:].split("+")]; A = [a for a in A if not a.startswith("with=")]; want = {')
one('world.append(t[9:] +', 'n["name"] in fam and print("RESULT family", n["name"], "turned" if np.abs(t[:9].reshape(3, 3) - np.eye(3)).max() > 1e-3 else "straight"); world.append(t[9:] +')
one('if n["name"] not in want: continue', 'if n["name"] not in want and n["name"] not in fam: continue')
one('        f and bins.setdefault((f, n["name"]), [])', '        if f or n["name"] in fam: bins.setdefault((f, n["name"]), [])')
one('x.hide_render = x is not o', 'x.hide_render = x is not o and not (_ in fam and names[x.name] in fam)')
one('obs = {}\n', 'obs = {}; names = {}\n')
one('sc.collection.objects.link(o)', 'sc.collection.objects.link(o); names[o.name] = f[1]')
open(f, "w", encoding="utf8", newline="\n").write(t)
