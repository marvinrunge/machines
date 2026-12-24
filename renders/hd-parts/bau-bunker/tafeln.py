"""the sheets: vergleich.png, ansichten.png, rassen.png"""
import json, subprocess, sys
D = "C:/Projekte/machines/renders/hd-parts/bau-bunker/"; b = "bau-bunker/bild/"; V = sys.argv[1] if len(sys.argv) > 1 else "35_40"
L = {"vergleich": (2, 1100, 760, [["Vorlage", "../../.claude/worktrees/spieltest/renders/meshy/bunker-neu/bunker_entry/input.png", [0, 0, .955, 1]], ["Neu gebaut (Blender)", "bau-bunker/ansicht/sicht/vorlage.png"]]),
     "ansichten": (3, 800, 520, [["Schräg von vorn (Spiel)", b + "bild-35_25.png"], ["Schräg von oben (Spiel)", b + "bild-35_40.png"], ["Schräg von hinten (Spiel)", b + "bild-215_30.png"], ["Von vorn (Spiel)", b + "bild-0_8.png"], ["Von der Seite (Spiel)", b + "bild-90_10.png"], ["Tor offen (Spiel, ohne Boden)", b + "tor-35_25.png"], ["Tor offen, nah (Blender)", "bau-bunker/ansicht-offen/sicht/tor.png"], ["Innen, zum Tor (Blender)", "bau-bunker/ansicht-innen/sicht/zumtor.png"], ["Innen, zur Rückwand (Blender)", "bau-bunker/ansicht-innen/sicht/zurueck.png"]])}
for n, (s, w, h, B) in L.items():
    json.dump({"aus": f"bau-bunker/{n}.png", "spalten": s, "breite": w, "hoehe": h, "bilder": B}, open(D + f"tafel-{n}.json", "w", encoding="utf8"))
    c = subprocess.run(["C:/Program Files/Blender Foundation/Blender 5.2/blender.exe", "-b", "--factory-startup", "--python-exit-code", "1", "-P", "C:/Projekte/machines/renders/hd-parts/bau-teile/bau_tafel.py", "--", D + f"tafel-{n}.json"], stdout=open(D + f"log/tafel-{n}.log", "w"), stderr=subprocess.STDOUT).returncode; print(n, c)
    if c: sys.exit(c)
