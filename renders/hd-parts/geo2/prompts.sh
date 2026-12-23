# prompts.sh: writes the drawing prompts of the Carriers 4 and 5 and the Geo Locator 2
cd /c/Projekte/machines/renders/hd-parts
kopf() { cat <<'E'
- One square picture with the same four views at the same places: front at an angle (top left), rear at an angle (top right), front (bottom left), side with the nose to the right (bottom right). Same camera and same size in each, plain pure white background, no text, no ground shadow. All four views show the same object.
E
}
genau='- The outline, the proportions and the place of every part stay exactly as they are in every view, every outer corner where it is now.'
frei='- The outline, the proportions and the place of the large parts stay as they are in every view, so that it still fits between its old tracks; within that outline the plates become sharper, deeper and more layered.'
klotz='- Simple, clear, blocky shapes that a person can model by hand from boxes: big flat plates with wide bevelled edges, few straight seams, a handful of strong details with real depth. Large calm areas between them.'
fein='- All details are real geometry: thick bevelled plates, dark seams, louvres, bolts and ribs with depth. Clean, readable large shapes, a high-detail realistic game asset.'
farbe='- Colours: matt worn signal-red armour, about half of the surface black and dark gunmetal, clearly bounded small areas of warm yellow. Chipped edges with bare metal, scratches, some brown grime in the recesses. Not glossy, not plastic.'

{ echo "Four views of the hull of a heavy hovering transport machine from a 1999 strategy game, as an old simple model with painted surfaces. Redraw it as a clean high-detail remake of exactly this hull."; kopf; echo "$genau"; cat <<'E'
- Front half: smooth red armour plates with wide bevels. On the bonnet one black recessed vent with three upright ribs, in the middle. Left half and right half mirror each other exactly.
- Nose: the rectangular recess is one flat, plain, empty dark gunmetal plate in a red frame.
- Triangular side windows: deep black pockets with a thick dark steel frame.
- Side, behind the window: one black recessed field with five horizontal louvres.
- Around the hull behind the front half: one black steel band, one clear step deep.
- Rear half: matt black steel, on the roof one recessed field with four thick yellow ribs across, on each side one large red armour plate and one row of three small yellow lamps.
- Lower edge all round: one sloping band of dark gunmetal.
- Rear wall: a thick black steel plate with three big perfectly round exhaust openings, each a thick steel ring around a deep black bore.
- Left and right: the short thick black shaft stubs, plain ribbed steel.
- The eight trapezoid flaps are solid thick plates of dark steel, their outer half yellow and black warning stripes, firmly seated on the hull.
E
echo "$klotz"; echo "$farbe"; } > carrier4/a.txt

{ echo "Four views of the armoured cargo box of a heavy tracked transport machine from a 1999 strategy game, as an old simple model with painted surfaces. Redraw it as a clean high-detail remake of exactly this box."; kopf; echo "$genau"; cat <<'E'
- The box is a truncated pyramid with a flat roof. All its edges are thick black steel beams with wide bevels and a few large bolts.
- Each wall: two upright black steel beams, between them one big flat red armour plate, set back one step. Beside the beams narrow red plates.
- Near the two upper corners of each big plate one small triangular yellow lamp in a black frame.
- Front: the big red plate is one plain, flat, empty surface below the lamps.
- Left and right side: one broad band of yellow and black warning stripes along the foot, as a thick raised plate.
- Rear: the big plate is a double loading door with one straight seam down the middle and one black recessed field with five horizontal louvres in its lower half.
- Roof: two long black steel beams from front to rear, between them one big flat red plate with one row of black louvres in the middle.
- The block below the box is matt black gunmetal; its front and rear face is a deep black grille of six thick upright steel ribs, at the front between two red cheek plates.
E
echo "$klotz"; echo "$farbe"; } > carrier5/a.txt

teile() { cat <<'E'
- Two pieces on top of each other: below, a low wide hull with sloping top faces; on it a separate faceted turret head like a cut gem. A thin dark ring seam between them, since the head turns on the hull.
- Hull top: broad red armour plates at the four corners, between them black gunmetal, black louvre fields with ribs on the left, the right and at the rear.
- Hull front, rear and sides, lower part: plain sloping dark gunmetal with one straight seam.
- Head, front: one black recessed louvre high up, below it one flat, plain, empty red armour face.
- Head, top: a flat red plate in a black recessed ring of dark ribs. Head, rear: one plain red armour face.
- Dish: a faceted radar dish on a point, taller than the head, a solid thin plate bent along two edges, red with a black back edge; on its hollow side one black oval field with three thick glowing amber bars. It stands on one short round dark steel pin on the head.
- Antenna: one slim upright black blade with thickness, very narrow at its foot and wider at the top, with one narrow red edge, seated on the head.
E
}
{ echo "Four views of the body of a radar scout machine from a 1999 strategy game, as an old simple model with painted surfaces. Redraw it as a high-detail remake of exactly this machine body."; kopf; echo "$genau"; teile; echo "$fein"; echo "$farbe"; } > geo2/a.txt
{ echo "Four views of the body of a radar scout machine from a 1999 strategy game, as an old simple model with painted surfaces. Redesign it as a freer, meaner and more modern version of the same machine body."; kopf; echo "$frei"; teile; cat <<'E'
- New shapes: the hull top becomes overlapping wedge-shaped red armour plates with cut-off corners on a black steel core, with one black gap between the layers and a narrow yellow edge; the head becomes an angular helmet of three thick overlapping red plates with a black steel spine along the top; the dish becomes five separate bevelled red panels on a black rib frame, its three amber bars set deep; at the foot of the hull front one short band of yellow and black warning stripes.
E
echo "$fein"; echo "$farbe"; } > geo2/b.txt
