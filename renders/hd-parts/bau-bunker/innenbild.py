"""innenbild.py -- innen|offen [<shot>..]: bau_sicht.py on the room alone, lit by lamps where the rig has its lights; or on the bunker with its doors open"""
import sys
P = "C:/Projekte/machines/renders/hd-parts/"; w, *shots = sys.argv[sys.argv.index("--") + 1:]; s = open(P + "bau-teile/bau_sicht.py", encoding="utf8").read(); sys.argv = ["x", "--", "bau-bunker/ansicht-" + w, *shots]


def ersetze(a, b):
    global s
    assert a in s, a; s = s.replace(a, b, 1)


if w == "innen":
    ersetze("l.data.energy = 3.6", "l.data.energy = 0")
    ersetze("cam = bpy.data.objects.new", """
for p_, e_ in (((-1.5, 0, 6.2), 700), ((-4.5, 4, 5.6), 420), ((-4.5, -4, 5.6), 420)):
    o_ = bpy.data.objects.new("p", bpy.data.lights.new("p", "POINT")); o_.location = p_; o_.data.energy = e_; o_.data.shadow_soft_size = .5; sc.collection.objects.link(o_)
cam = bpy.data.objects.new""")
else: ersetze('src = H + "probe-hand/" + E["id"] + ".json"', 'src = H + "bau-bunker/probe-offen/GARRISON_1.json"')
exec(compile(s, "sicht", "exec"))
