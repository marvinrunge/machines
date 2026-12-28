"""Sarge (Grunt 4) after sarge-c: the gabled body with its bolted-on chin guards and two big hoses, the hip, the small blade. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-sarge")
from skit import *


def body(k):
    k.group("body", mirror=True)
    R = [P8(-.69, .75, .5, .35, 1.06, -.55, -1.0, .5), P8(-.44, 1.50, .58, .95, 1.30, -.95, -1.35, .75), P8(.02, 1.80, .62, 1.05, 1.42, -1.0, -1.45, .85), P8(.55, 1.469, .585, .85, 1.24, -.95, -1.38, .80), P8(1.62, .80, .51, .42, .70, -.80, -1.05, .50), P8(1.69, .72, .44, .36, .61, -.73, -.97, .43)]
    k.loft(R, "black", wh=.026); F, h = slope((1.80, .02), (.80, 1.62), (1, 0, .6)); mid = V((0, 0, .5))
    # the mask down either side of the eye box, four dark windows, the brow over the box
    k.plate(F, [(-.63, -h + .02), (-.455, -h + .02), (-.455, -.47), (.455, -.47), (.455, -h + .02), (.63, -h + .02), (.60, 0), (.53, h - .02), (-.53, h - .02), (-.60, 0)], .070, "red", taper=.012, wh=.018)
    windows(k, F, ((-.12, .08, .44), (.26, .08, .40))); k.plate(F, [(-.44, -.455), (.44, -.455), (.38, -.33), (-.38, -.33)], .150, "gun", h0=.0, taper=.020, wh=.014); k.bolts(F, [(-.33, -.40), (.33, -.40)], r=.024, h=.166)
    for s in (1, -1): k.rect(F, *sorted((s * .20, s * .34)), .72, .80, .125, "steel", wh=.012)
    k.bolts(F, [(s * a, b) for s in (1, -1) for a, b in ((.54, -h + .10), (.545, -.33), (.52, .14), (.47, .60), (.44, h - .10))], r=.024, h=.086)
    # cheeks: yellow below, red above; the flank dark with ribs round the gun's seat, a yellow band below
    wrap(k, R[2], R[3], (1,), .050, "yellow", inset=.030, wh=.014); wrap(k, at(R[3], R[4], .02), at(R[3], R[4], .98), (1,), .050, "red", inset=.030, wh=.016)
    field(k, face(R[2], R[3], 1)[0], -.02, -.01, .30, .145, 4, .050)      # energy in the yellow corners
    part(k, R[2], R[3], 2, .02, .56, .06, .94, .050, "yellow", cut=(2,), bolts=.022, wh=.014); part(k, R[2], R[3], 2, .58, .99, .06, .94, .050, "red", bolts=.022, wh=.014)
    S, w0, w1, hh = face(R[3], R[4], 2); T.slats(k, S, -.66, -.36, -.46, .02, 4, h=.05, mat="gun"); T.slats(k, S, -.42, .42, .30, .46, 2, h=.05, mat="gun"); T.slats(k, S, .60, .80, -.46, -.02, 4, h=.05, mat="gun")
    seat(k, -.30, .94, ((.95, .60, .52), (1.42, .50, .44), (1.80, .38, .36)), ("red", "yellow"), 2.06)
    # behind: one red plate folded round from corner to corner, a round hatch between the hoses, slats and lamps below
    wrap(k, at(R[3], R[4], .02), at(R[3], R[4], .98), (3, 4, 5), .050, "red", inset=.022, wh=.016); wrap(k, R[2], R[3], (3,), .050, "red", inset=.024, wh=.014)
    E, w0, w1, hh = face(R[2], R[3], 4); T.slats(k, E, -.40, .40, -.17, .17, 4, h=.06, mat="steel", frame="gun", w=.05)
    for s in (1, -1): k.rect(E, *sorted((s * .50, s * .78)), -.20, .20, .045, "yellow", cut=.05, wh=.012); T.lamp(k, E, *sorted((s * .57, s * .71)), -.06, .06, h=.07, w=.03)
    E, w0, w1, hh = face(R[3], R[4], 4); disc(k, E, 0, -.10, .30, .085, "gun", n=12, high=False); hoop(k, E, 0, -.10, .22, .30, .09, "gun", h0=.03, n=32, wh=.012, low=False); disc(k, E, 0, -.10, .21, .075, "black", h0=.03, n=32, wh=.008, low=False); T.slats(k, E, -.12, .12, -.22, .02, 4, h=.09, mat="steel")
    # the armour round the foot: a folded chin, a guard standing off it at either corner, warning stripes and red along the flanks
    wrap(k, at(R[1], R[2], .02), at(R[1], R[2], .97), (0,), .060, "red", inset=.020, wh=.016); wrap(k, at(R[1], R[2], .02), at(R[1], R[2], .97), (1,), .040, "red", inset=.020, wh=.016)
    G, w0, w1, hh = face(R[1], R[2], 1); slab(k, G, [(-w0 - .02, -.17), (w0 * .80, -.17), (w0 * .98, .02), (w0 * .92, .42), (.06, .50), (-w0 - .02, .30)], .055, .125, "red", wh=.018); k.bolts(G, [(-w0 + .07, -.09), (w0 * .72, -.09), (w0 * .84, .34), (.08, .41), (-w0 + .07, .22)], r=.028, h=.142)
    part(k, R[1], R[2], 2, .03, .48, .05, .95, .045, "stripe", wh=.012); part(k, R[1], R[2], 2, .50, .98, .05, .95, .045, "red", bolts=.022, wh=.014); wrap(k, R[1], R[2], (3, 4, 5), .045, "gun", inset=.024, wh=.014)
    # the roof with its round seat for a roof gun; slats behind it
    k.mid = mid; k.panel([V((p.x, p.y, 1.69)) for p in R[5]], "red", inset=.025, h=.030, wh=.012, out=(0, 0, 1)); roofseat(k, .32, 1.69)
    T.slats(k, B.Frame((-.50, 0, 1.69), (0, 1, 0), (1, 0, 0), (0, 0, 1)), -.26, .26, -.22, .22, 4, h=.065, mat="gun", frame="gun", w=.04)
    hose(k, [(-1.10, .33, 1.32), (-1.75, .42, 2.55), (-2.75, .98, 1.55), (-1.34, .98, .28)], .150, .188, 34, cuff="yellow", steps=13)


def hip(k):
    k.group("hip", mirror=True); H = [(-1.08, 1.12, .80), (1.02, 1.05, .80), (-.45, .50, -.10), (.70, .66, -.12), (-.62, 1.05, .22), (.92, .98, .22)]
    k.hull([V((x, y * s, z)) for x, y, z in H for s in (1, -1)], "black", wh=.025)
    k.hull([V((x, y, z)) for x, y, z in ((-.71, .71, .41), (.45, .71, .41), (-.33, .39, -.02), (.25, .39, -.02), (-.39, 1.40, -.53), (.25, 1.40, -.53), (-.60, 1.40, -.02), (.37, 1.40, -.02))], "black", wh=.025)
    k.tube((-.17, 0, .76), (-.17, 0, .99), .84, "steel", n=14, cap0=False, cap1=False, wh=.018)
    F, h = slope((.70, -.12), (.92, .22), (1, 0, -.5)); T.slats(k, F, -.56, .56, -.15, .15, 3, h=.05, mat="steel")
    F, h = slope((.92, .22), (1.02, .80), (1, 0, -.1)); k.plate(F, [(-.52, -h + .03), (.52, -h + .03), (.60, h - .03), (-.60, h - .03)], .045, "yellow", taper=.012, wh=.014); k.bolts(F, [(s * a, b) for s in (1, -1) for a, b in ((.44, -.20), (.50, .20))], r=.024, h=.06); k.rect(F, .66, .98, -h + .03, h - .03, .045, "red", wh=.014); T.lamp(k, F, .74, .90, -.05, .06, h=.07, w=.04)
    k.plate(B.Frame((0, 0, .80), (0, 1, 0), (1, 0, 0), (0, 0, 1)), [(-1.01, .99), (1.01, .99), (1.06, .62), (.62, .72), (-.62, .72), (-1.06, .62)], .05, "red", taper=.012, wh=.014)      # the deck before the turning body
    F, h = slope((-.45, -.10), (-1.08, .80), (-1, 0, -.9)); k.plate(F, [(-.34, -h + .08), (.34, -h + .08), (.62, h - .05), (-.62, h - .05)], .045, "red", taper=.012, wh=.014); T.lamp(k, F, -.15, .15, .10, .21, h=.07, w=.03); k.plate(F, [(.42, -h + .10), (.70, -h + .30), (1.02, h - .05), (.70, h - .05)], .045, "red", taper=.012, wh=.014)


def blade(k):
    k.group("schild", mirror=True); p = wedge(k, [(2.40, .42), (2.24, .05), (2.24, -.24), (2.36, -.58)], 1.02, .34, .11); wskin(k, p, 0, 2, 0, 1.02, .040, "red", wh=.016); wskin(k, p, 2, 3, 0, 1.02, .055, "steel", wh=.016)
    wbolts(k, p, [(i, t, y) for i, t in ((0, .30), (1, .62), (2, .5)) for y in (.18, .55, .90)], .34)
    for a, b, c in (((.72, .56, .34), (2.02, .56, .12), "yellow"), ((.60, .56, -.02), (2.02, .56, -.22), "steel")): S, U, L = beam(k, a, b, .20, .17, "gun"); k.rect(S, -L * .30, L * .45, -.05, .05, .018, c, low=False, wh=.006); k.rect(U, -L * .30, L * .45, -.06, .06, .018, c, low=False, wh=.006)
    k.tube((.98, .42, .30), (.98, .70, .30), .16, "steel", n=12, wh=.014); k.box((1.90, .40, -.34), (2.06, .72, .26), "black", wh=.014)


def extra(k):
    """the patch over one window, on the right only"""
    k.group("flick"); F, h = slope((1.80, .02), (.80, 1.62), (1, 0, .6)); c, s = math.cos(.10), math.sin(.10); q = [(.25 + a * c - b * s, .40 + a * s + b * c) for a, b in ((-.23, -.20), (.23, -.20), (.23, .20), (-.23, .20))]; slab(k, F, q, .08, .145, "red", wh=.012); k.bolts(F, [(.25 + (a - .25) * .76, .40 + (b - .40) * .74) for a, b in q], r=.028, h=.165)


def build(k): k.stripe = ((1, 0, 1), .24); body(k); hip(k); blade(k); extra(k)


main("aggressor-4-grunt-hand", "hand-sarge/sarge", build, edge=.030, ao=.32)
