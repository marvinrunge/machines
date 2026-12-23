"""List for blatt.ps1: the final sheet rad/bild/hand-wired-waffen.png"""
B = "C:/Projekte/machines/renders/hd-parts/rad/bild/hand-wired-roh/"; G, Y, R = "#3f9b46", "#e0b020", "#d03a2a"; L = []
def cell(f, r, t, s, c=""): L.append(f"{B}{f}.png|0|{64 + r * 620}|560|560|{t}|{s}|{c}")
def big(f, t, s, c): L.append(f"{B}x-{f}.png|0|0|1024|1024|{t}|{s}|{c}")
def part(f, i, t, s, c): L.append(f"{B}{f}.png|{i % 8 * 400}|{i // 8 * 456}|400|400|{t}|{s}|{c}")
KLEIN = {"Sarge": ("grunt4", 2, "Elektroladung", "sitzt jetzt in der Trommel (neuer Kasten)", G), "Sarge Vorstufe": ("grunt4", 2, "Elektroladung", "sitzt jetzt in der Trommel (neuer Kasten)", G), "Old Iron": ("grunt5", 0, "Bolter", "sitzt in der Trommel", G), "Old Iron Vorstufe": ("grunt5", 0, "Bolter", "sitzt in der Trommel", G),
    "Harvester": ("reaper5", 2, "Elektroladung", "hängt unter dem Gehäuse", Y), "Widow": ("widow6", 0, "Bolter", "sitzt", G), "Colossus": ("ballista5", 0, "Bolter", "schwebt über den Schultern", R), "Titan": ("titan6", 0, "Bolter", "steht, wirkt winzig", Y), "Thresher": ("reaper4", 2, "Elektroladung", "hängt unter dem Gehäuse", Y), "Gorilla": ("gorilla5", 0, "Bolter", "steht, wirkt winzig", Y)}
for n, f, r, a, m, e, q in (
    ("Sarge", "grunt", 0, "2x Raketenwerfer 5, oben Flammenwerfer", "Heavy Bolter 2, Pulskanone, Plasmagewehr", G, ("big", "g4-ec", "Sarge: 3x Elektroladung", "behoben: hing vorher unter der Trommel", G)),
    ("Sarge Vorstufe", "grunt_v", 0, "2x Raketenwerfer 5, oben Flammenwerfer", "Heavy Bolter 2, Pulskanone, Plasmagewehr", G, ("part", "all-grunt4_0_v", 5, "Sarge Vorstufe: 3x Plasmagewehr", "passt", G)),
    ("Old Iron", "grunt", 3, "Zwillingswerfer, 2x Raketenwerfer 5", "Plasmakanone 2, Werfer 4, Heavy Bolter 1", G, ("big", "g5-hb1", "Old Iron: Heavy Bolter 1 oben", "schwebt: der Waffe fehlt das Mittelstück", R)),
    ("Old Iron Vorstufe", "grunt_v", 3, "Zwillingswerfer, 2x Raketenwerfer 5", "Plasmakanone 2, Werfer 4, Heavy Bolter 1", G, ("big", "kern1", "Probe: Heavy Bolter mit Mittelstück", "Lücke zu (schwarzer Klotz = Platzhalter)", Y)),
    ("Harvester", "reaper", 3, "2x Zwillingswerfer, oben Flammenwerfer", "Werfer 7, Plasmakanone 2, Pulsgewehr", G, ("big", "r5-ftv", "Harvester: oben Flammenwerfer", "steht neben dem Sockel statt darauf", Y)),
    ("Widow", "reaper", 6, "Zwillingswerfer, Raketenwerfer 5", "Werfer 7, Raketenwerfer 3", G, ("big", "w6-ml2-h", "Widow: Zwillingswerfer von oben", "Heckflosse stößt an den Hinterleib", Y)),
    ("Colossus", "schwer", 0, "3x Zwillingswerfer", "Werfer 1, Plasmakanone 2, Werfer 7", G, ("big", "b5-pc", "Colossus: 3x Plasmakanone 2", "seitlich schweben Waffen ohne Fuß", R)),
    ("Titan", "schwer", 3, "Zwillingswerfer", "Werfer 7", G, ("big", "t6-pc", "Titan: Plasmakanone 2", "sitzt; Mündungspunkt liegt daneben", Y)),
    ("Thresher", "reaper", 0, "Zwillingswerfer, Raketenwerfer 5", "Werfer 1, Plasmakanone 1", G, ("part", "all-reaper4_0", 3, "Thresher: 2x Flammenwerfer", "hängt unter dem Gehäuse, kaum zu sehen", Y)),
    ("Gorilla", "schwer", 7, "2x Zwillingswerfer", "Plasmakanone 2, Werfer 1", G, ("big", "g-ml2v", "Gorilla: 2x Zwillingswerfer", "liegt auf der Armpanzerung auf", Y))):
    v = "_v" if f.endswith("_v") else ""; f = f.replace("_v", "")
    leer = r + (3 if n == "Titan" else 2)
    cell(f + "_0" + v, r, n + ": größte Waffen", a); cell(f + "_180" + v, r, n + ": von hinten", a); cell(f + "_0" + v, r + 1, n + ": gemischt", m); cell(f + "_0" + v, leer, n + ": ohne Waffen", "Halterungen geschlossen")
    c, i, w, t, y = KLEIN[n]
    for z, h in (("_-38", "von vorn"), ("_0", "schräg vorn")): part("all-" + c + z + v, i, f"{n}: {w}, {h}", t, y)
    {"big": big, "part": part}[q[0]](*q[1:])
open("C:/Projekte/machines/renders/hd-parts/hand-sarge/log/z.txt", "w", encoding="utf8").write("\n".join(L))
