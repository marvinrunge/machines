"""The landing pad before the gate (node fpad), flat as the original's."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from bau_teile import *


def build(k):
    k.stripe = ((1, 1, 0), 1.15); k.group("pad", mirror=False); pad(k, 4.81, 4.80)


main("military-factory-1-pad-hand", "bau-military-factory/platz", build, ext=.10, dist=.2)
