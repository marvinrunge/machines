"""Civilian Factory 5, its roof with pistons and hoods: the pieces of factory 3 (their texture set too), set anew. Builds nothing, run it after ../bau-civilian-factory-3/dach."""
import sys, shutil; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from teile_zivil import *
D = "bau-civilian-factory-5/dach3"; Z = 11.85
for g in ("boden", "feld", "rand", "rahmen", "platte", "kolben", "kopf", "haube"): shutil.copy(W + f"bau-civilian-factory-3/dach/bau/{g}.npz", W + D + f"/bau/{g}.npz")
stellen(D, "boden", "b", 0, (1.80, 2.87, Z), scale=(17.6, 13.45, 1)); [stellen(D, g, "p", 180, (12.29, 5.52, Z), flip=True, scale=(1.005, 1.043, 1)) for g in ("feld", "rand")]; stellen(D, "rahmen", "p", 90, (12.04, 6.27, Z), flip=True); [stellen(D, "platte", str(i), 90, (x, -6.80, Z), scale=(.96, .87, 1)) for i, x in enumerate((-11.6, -3.7, 4.2))]
for a in (0, 90, 180, -90): stellen(D, "kolben", str(a), a)
for i, y in enumerate((.75, 6.31, 11.76)): stellen(D, "haube", str(i), 0, (12.04, y, Z))
print("RESULT set anew from factory 3")
