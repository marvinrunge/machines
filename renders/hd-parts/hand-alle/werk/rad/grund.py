"""Base paint pictures from Gemini (user 2026-12-22: "Basistexturen mit Gemini generieren ... eine Variante damit zeigen"): grund.py <key>   (Cloud SDK Python). A plain swatch goes in, a worn sheet comes out -> rad/grund/<key>.png"""
import os, subprocess, struct, sys, zlib
O = "C:/Projekte/machines/renders/hd-parts/rad/grund/"; os.makedirs(O, exist_ok=True); k = sys.argv[1]
COL = {"rot": (170, 38, 31), "gelb": (230, 156, 51), "metall": (76, 75, 77)}[k]
WHAT = {"rot": "red industrial enamel paint on steel armour. The red wanders gently between a warm orange red and a deep dark crimson in large soft clouds",
        "gelb": "warm amber yellow industrial enamel paint on steel armour. The yellow wanders gently between a pale sun-bleached yellow and a deep ochre in large soft clouds",
        "metall": "bare dark gunmetal steel, half dull, no paint. The grey wanders gently between a cool blue grey and a warm brown grey in large soft clouds, rubbed brighter in places"}[k]
n = 512; raw = (b"\0" + bytes(COL) * n) * n; c = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d)); open(O + k + "-farbe.png", "wb").write(b"\x89PNG\r\n\x1a\n" + c(b"IHDR", struct.pack(">2I5B", n, n, 8, 2, 0, 0, 0)) + c(b"IDAT", zlib.compress(raw)) + c(b"IEND", b""))
open(O + k + ".txt", "w").write(f"""Turn this plain colour swatch into a seamless, tileable, hand-painted game texture: an old sheet of {WHAT}.
- Flat colour map only: seen straight on, evenly lit, no shadows, no highlights, no reflections, no perspective.
- The sheet fills the whole square from border to border and goes on beyond it. One unbroken surface.
- Marks of use, uneven and sparse: a few small smudges of brown grime, faint vertical runs of dirt, some fine hairline scratches, a handful of tiny flakes down to pale dull metal. Most of the surface stays calm.
- The average colour stays the colour of the swatch. Soft painterly transitions, like the paint work of a good stylised science fiction game.
- The left border continues into the right border and the top border into the bottom border.""")
sys.exit(subprocess.run([sys.executable, "C:/Projekte/machines/tools/tripo-hd/gemini.py", O + k + "-farbe.png", O + k + ".txt", O + k + ".png"]).returncode)
