"""Civilian Lab 3, its door leaves: those of lab 1 (texture too), a touch lower and moved so that they meet in the middle of the gate. Builds nothing."""
import sys, shutil; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from teile_zivil import *
D = "bau-civilian-lab-3/tuer"; shutil.copy(W + "bau-civilian-lab/tuer/bau/tuer.npz", W + D + "/bau/tuer.npz")
stellen(D, "tuer", "l", 0, (0, -.44, -.01), scale=(1, 1, .97)); stellen(D, "tuer", "r", 0, (0, -.44, -.01), flip=True, scale=(1, 1, .97)); print("RESULT doors of lab 1")
