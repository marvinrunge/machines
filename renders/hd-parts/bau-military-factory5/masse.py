"""Military Factory 5: the eight-sided hall about (.66, .2) and the two towers"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from teile_militaer import *
MITTE = (.66, .20, 0); S = Sector(19.88, 8.23, 17.08, 7.05, 7.75, 14.94, 6.20, 12.88); FO = "bau-military-factory5/"
T = Tower(25.49, 27.23, 34.87); N = 9; KH = T.zs / N; UNTEN = 6; TEIL = KH * UNTEN      # nine courses on the shaft, the first six in the lower piece
ENDEN = [(-7.6, -8.2), (-7.5, -8.1), (-7.35, -8.0), (-7.25, -7.9), (-7.1, -7.7), (-6.95, -7.6), (-6.85, -7.45), (-6.7, -7.35), (-6.6, -7.2)]
BEULEN = {1: ((.62, .42, .20, .13),), 3: ((.40, .36, .17, .11),), 6: ((.70, .36, .15, .10),), 7: ((.35, .30, .13, .09),)}
