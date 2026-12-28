"""tafeln.py: the labelled sheets rad/bild/hand-wired.png and hand-wired-rassen.png from the pictures of schuss.sh (wired-neu, wired-bisher <1 weapon>, wired-blue ...)"""
import subprocess
D = "C:/Projekte/machines/renders/hd-parts/"; R = D + "rad/bild/hand-alle-roh/held-wired-"; N = ["Dozer 1", "Builder 3", "Behemoth 4", "Spion 3", "Spion 5", "Geo-Lokator 3"]
W = {2: ["Bolter", "Plasmakanone (mittel)", "Raketenwerfer (mittel)"], 3: ["Bolter", "Autokanone", "Pulsgewehr"]}


def cell(f, row, rows, text): h = 64 + rows * 620; return f"{R}{f}.png|{text}|0;{(64 + row * 620) / h:.6f};.5;{560 / h:.6f}"


A = [l for i, n in enumerate(N) for l in [cell("bisher", 2 * i, 12, n + ": bisher"), cell("neu", 4 * i, 24, "neu, ohne Waffe")] + [cell("neu", 4 * i + j + 1, 24, "neu: " + w) for j, w in enumerate(W.get(i, ["Bolter", "Plasmagewehr", "Pulsgewehr"]))]]
B = [l for i, n in enumerate(N) for l in [cell("neu", 4 * i + 1, 24, n + ": Rot")] + [cell(f, 2 * i + 1, 12, t) for f, t in (("blue", "Blau"), ("green", "Grün"), ("yellow", "Gelb"))]]
for name, L, c in (("hand-wired", A, 5), ("hand-wired-rassen", B, 4)):
    f = D + f"hand-wired/log/{name}.txt"; open(f, "w", encoding="utf-8-sig").write("\n".join(L))
    subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", D + "hand-alle/tafel.ps1", D + f"rad/bild/{name}.png", str(c), "560", f], check=True)
