"""Military Lab 3: everything but the front and back walls is drawn as one quarter (x > 0, y > 0) about the building's middle and stands there four times"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from teile_militaer import *
FO = "bau-military-lab3/"; MITTE = (.155, .16, 0); XB, YB, ZB = 8.245, 5.98, 6.70; XC, YC, YF = 14.70, 12.93, 18.22      # the bunker's flat top; its corners and long foot
BX, BZ, B0, B1, B2 = 5.12, 8.89, 10.70, 16.03, 4.76      # the red block across it: half width, top, where its top ends, where its foot stands, height there
P = lambda x, y, z: V((x, y, z))


def viertel(piece, group):
    turned(FO + piece, group, "v1", 0, MITTE); turned(FO + piece, group, "v2", 0, MITTE, True); turned(FO + piece, group, "v3", 180, MITTE); turned(FO + piece, group, "v4", 180, MITTE, True)
