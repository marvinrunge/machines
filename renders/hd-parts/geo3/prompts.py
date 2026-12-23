W="C:/Projekte/machines/renders/hd-parts/"
SHEET="- One square picture with the same four views at the same places: front at an angle (top left), rear at an angle (top right), front (bottom left), side (bottom right). Same camera and same size in each, plain pure white background, no text, no ground shadow. All four views show the same object with the same plates and colours."
KEEP="- The outline, the proportions and the place of every part stay exactly as they are in every view."
FREE="- The large outline, the size and the proportions stay as they are in every view. Inside this outline the plates are freely redesigned: deeper steps between the layers, sharper angular armour plates that overlap, a more modern and meaner war machine."
END="""- Colours: matt worn red armour, about half of the surface matt black and dark gunmetal, small clearly bounded areas of warm yellow to orange. Chipped edges with bare metal, scratches, some brown grime in the recesses. Matt paint, no gloss.
- All details are real geometry: thick bevelled plates, dark seams, bolts and ribs with depth. Large, clean, readable shapes, a high-detail realistic game asset. Joints are plain. No hydraulics, no cables, no emblem, no letters."""
def w(n,intro,form,lines): open(W+n+".txt","w").write("\n".join([intro,SHEET,form,*lines,END])+"\n")
G="Four views of the body of a flying scout machine, shaped like a beetle that stands upright, from a 1999 strategy game, as an old simple model. Redraw this body as a high-detail version."
w("geo3/a",G,KEEP,["- Front: a tall domed red armour shell, pointed at the top and widest low down. The painted dark lines become real plates with bevelled edges and deep seams, between them black steel gaps. Both halves are mirror images.",
"- The plain red block on the front is a mounting block for another part. It stays at its place and in its size in every view: one completely flat plain red front plate, solid sides that run into the hull, nothing on it.",
"- Back and sides: wide overlapping matt black steel rings, one below the other, each with one narrow crisp yellow edge, where the old golden stripes are. The lowest tip is a solid black steel cone with a yellow edge.",
"- On the back the narrow upright red spindle stays: a solid pointed red armour fin with a black slot.",
"- At each side, at the widest place, one short round black steel collar as a socket."])
w("geo3/b",G,FREE,["- Front: a tall pointed armour shell of four large overlapping red plates like a shield, a raised red ridge along the middle, black steel gaps between the plates, two narrow recessed glowing yellow slits high up. Both halves are mirror images.",
"- The plain red block on the front is a mounting block for another part. It stays at its place and in its size in every view: one completely flat plain red front plate, solid sides that run into the hull, nothing on it.",
"- Back and sides: thick overlapping matt black steel rings, one below the other, with real steps, every second one with a narrow crisp yellow edge, and one field of dark cooling ribs at each side. The lowest tip is a solid sharp black steel cone with one yellow ring.",
"- On the back the narrow upright red spindle stays: a solid pointed red armour fin with a black slot.",
"- At each side, at the widest place, one short round black steel collar as a socket."])
w("geo3/triebwerk","Four views of one engine ring of a flying machine from a 1999 strategy game with the tapering arm that holds it, as an old simple model. Redraw it as a high-detail version.",KEEP,[
"- The ring: a flat thick housing with the same angular outline seen from above, wide and low. Its red top and bottom halves are bevelled armour plates with seams and bolts, between them all around one deep black groove.",
"- The hole through its middle is empty and open from top to bottom, white shows through it. Its inside is a smooth round dark steel tube with a black steel rim.",
"- The round machinery on the outside below the groove becomes one recessed round black steel vent with ribs.",
"- The arm: solid, tapering to a point as now, matt black steel with ribs across it and a few narrow yellow edges. Where it meets the ring sits a black steel bracket."])
S="Four views of the upper body of a small hovering spy machine from a 1999 strategy game, as an old simple model: a lopsided angular cabin on a downward pointed base. Redraw it as a high-detail version."
for m,ring,plate in (("spy3","- Between cabin and base the round steel ring stays, a dark gunmetal turning ring.","- The plain red block on the front is a mounting block for another part. It stays at its place and in its size in every view: one completely flat plain red front plate, solid sides that run into the hull, nothing on it."),
                     ("spy5","- Between cabin and base a narrow black steel turning ring.","- The plain red block on the front is a mounting block for another part. It stays at its place and in its size in every view: one completely flat plain red front plate, solid sides that run into the hull, nothing on it.")):
    w(m+"/a",S,KEEP,["- Cabin: angular bevelled red armour plates in the same fields as now. The cross-shaped ribs between them become thick matt black steel frame bars with bolts. The black fields stay black: deep recessed windows and vents with ribs.",
     plate,"- The two pointed ends at the left and right stay as long and pointed as now: solid caps, one red with a yellow edge, one matt black steel.",ring,
     "- Base: the pointed downward wedge is matt black and dark gunmetal steel with one red armour strip down the middle and a few ribs."])
    w(m+"/b",S,FREE,["- Cabin: large overlapping red armour plates over a black steel core that shows in wide gaps, fields of dark cooling ribs, narrow recessed glowing yellow slits, one small field with yellow and black warning stripes at the rear.",
     plate,"- The two pointed ends at the left and right stay as long and pointed as now: solid layered caps of black steel and red plates with one narrow yellow edge.",ring,
     "- Base: the pointed downward wedge is layered matt black steel, step by step narrower, with a narrow yellow edge at the top and a red tip."])
w("spy3/kamera","Four views of one small surveillance camera on a short foot from a 1999 strategy game, as an old simple model. Redraw it as a high-detail version.",KEEP,[
"- Housing: the same rounded box, matt dark gunmetal and black steel, bevelled, with one red armour plate on the top and one narrow yellow edge at the front. At the sides the horizontal recessed ribs stay.",
"- Front: a thick round black steel ring and inside it one deep round lens of dark glass with a small orange glint, set back behind the ring.",
"- Foot: one solid short black steel post under the housing, thick enough to carry it, with a small round base plate."])
