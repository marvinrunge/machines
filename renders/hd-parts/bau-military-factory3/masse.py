"""Military Factory 3's hall: half of a ten-sided ring about (-3.4, 0)"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from teile_militaer import *
MITTE = (-3.4, 0, 0); S = Sector(17.80, 5.785, 15.54, 5.075, 6.75, 13.67, 4.465, 11.13); FO = "bau-military-factory3/"
T = Tower(16.78, 18.52, 25.0); KH = T.zs / 6      # the chimney: six courses on its shaft, the three lowest are painted with the side wall
ENDEN = [(-7.6, -8.2), (-7.35, -8.0), (-7.2, -7.8), (-7.0, -7.6), (-6.7, -7.3), (-6.6, -7.2)]; BEULEN = {1: ((.62, .42, .20, .13),), 3: ((.40, .36, .17, .11),), 4: ((.70, .36, .15, .10),)}


def kurs(k, i): T.course(k, i * KH + (.10 if i else 0), (i + 1) * KH - .10, *ENDEN[i], dents=BEULEN.get(i, ()), mark="yellow" if i == 1 else None)
