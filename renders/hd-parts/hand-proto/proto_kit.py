"""What the two old Grunts share (user 2026-12-24: "Rework der Grunt Prototypen"): heads made of rings with cut corners."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
from grunt_kit import *
from turm_teile import face


def oc(z, cx, hx, hy, c):
    """eight corners round z, cut by c on both axes, so that every side between two rings is a plane. Side 0 faces forward, 1 and 7 the front corners, 2 the right flank, 3 and 5 the back corners, 4 the back, 6 the left"""
    return [V((cx + x, y, z)) for x, y in ((hx, -hy + c), (hx, hy - c), (hx - c, hy), (-hx + c, hy), (-hx, hy - c), (-hx, -hy + c), (-hx + c, -hy), (hx - c, -hy))]
