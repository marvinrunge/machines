B = "C:/Projekte/machines/renders/hd-parts/rad/bild/"; L = []
for f, h in (("alt", "vorher"), ("neu", "nachher")):
    for v, t in (("0_0", "von vorn"), ("35_25", "schräg"), ("90_0", "Seite"), ("0_85", "von oben")): L.append(f"{B}hand-colossus-{f}-{v}.png|0|0|2048|2048|{h}: {t}||" + ("#d03a2a" if f == "alt" else "#3f9b46"))
open("C:/Projekte/machines/renders/hd-parts/hand-sarge/log/z.txt", "w", encoding="utf8").write("\n".join(L))
