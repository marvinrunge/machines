"""The interiors' lamp, one sheet (interior-lamps-hand): a lit panel of 2.4 by .6 m in a dark frame, facing +x with the wall's plane at x = 0; leuchte_k shines cool, leuchte_w warm (licht_an.py sets their light)."""
import sys; sys.path[:0] = ["C:/Projekte/machines/renders/hd-parts/innen"]; from masse import *


def build(k):
    F = Frame((0, 0, 0), (0, 1, 0), UP, (1, 0, 0)); a, b = 1.2, .30
    for g in ("leuchte_k", "leuchte_w"):
        k.group(g); k.g["boden"] = -99; rahmen(k, F, -a, a, -b, b, .15, .17, "gun", h0=-.03, tief=.05); face(k, [F(-a - .01, -b - .01, .09), F(a + .01, -b - .01, .09), F(a + .01, b + .01, .09), F(-a - .01, b + .01, .09)], (1, 0, 0), "lamp")
        for y in (-.4, .4): k.rect(F, y - .025, y + .025, -b, b, .12, "gun", low=False, wh=.01, h0=.08)
        for y in (-1.27, -.4, .4, 1.27):
            for z in (-.375, .375): bolt(k, F, y, z, .035, .17)


main("interior-lamps-hand", "innen/leuchten/alles", build)
