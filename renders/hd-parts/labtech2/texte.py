"""Writes the first-pass prompts of the three Technicians (A close, B freer) and of their shared arm set."""
W = "C:/Projekte/machines/renders/hd-parts/"
def kopf(what, free):
    return (f"Four views of {what} from a 1999 strategy game, as an old simple model with painted details. Redraw it as "
            + ("a high-detail, meaner and more modern version." if free else "a high-detail version that stays close to it.")
            + "\n- One square picture with the same four views at the same places: front at an angle (top left), rear at an angle (top right), front (bottom left), side (bottom right). Same camera, same size and same position in each, plain pure white background, no text, no ground shadow. All four views show the same object, and its left and right halves mirror each other.\n")
FARBE = """- Colours: matt worn red armour, about half of the surface black and dark gunmetal, few warm yellow to orange areas with crisp edges. Chipped edges with bare metal, scratches, some brown grime in the recesses. Not glossy, not plastic.
- All details are real geometry with depth: thick bevelled armour plates, dark seams, bolts, ribs. Clean, readable large shapes, a high-detail realistic game asset.
"""
T = {}
lab = "- The outline, the proportions and the place of every part stay exactly as they are in every view: the head with its roof shape, below it the shallow tray that narrows downwards, the tall straight round column, the small low base block whose sides narrow to a keel at the bottom.\n"
T["labtech2/A"] = kopf("the body of a small laboratory robot", 0) + lab + """- Head: thick red armour plates over a black body. The two sloping roof faces carry one wide matt black band across the upper half and red below it, as now.
- The lower half of the front roof face is one large flat plain red plate, completely smooth and empty.
- Rear roof face: one large flat red plate with a black band on top and a bevelled rim.
- Each triangular end of the head: a red frame round a deep black recess, in it one row of short upright round orange-yellow glass rods standing side by side in black steel sockets.
- Tray below the head: a narrow red rim on top; front and rear show three dark arched openings with upright black steel ribs between red pillars; the two sides are matt black steel with three horizontal ribs.
- Column: one plain round matt gunmetal tube, straight and evenly thick, with one narrow stepped steel collar at its top and one at its foot. It stays round.
- Base block: red armour with a wide field of black steel ribs over the front and the front half of the top; the triangular side faces are red armour plates with one dark seam and one plain round flush steel disc in the middle.
""" + FARBE
T["labtech2/B"] = kopf("the body of a small laboratory robot", 1) + lab + """- Head: an inner body of matt black gunmetal, over it large thick faceted red armour plates with wide black gaps between them, like a beetle's shell. A black spine runs along the roof ridge with one narrow yellow light strip.
- The lower half of the front roof face is one large flat plain red plate, completely smooth and empty.
- Rear roof face: two red plates with a black slatted vent between them.
- Each triangular end of the head: a sharp red frame round a deep black recess, in it one row of short upright round glowing orange glass rods in black steel sockets.
- Tray below the head: matt black steel with heavy red angular corner plates; between them wide grilles of upright steel ribs at the front and rear and horizontal steel slats at the sides.
- Column: one straight round matt black steel tube with wide flat rings of even height and dark grooves between them, one narrow yellow ring in the middle, one stepped steel collar at the top and one at the foot. It stays round and evenly thick.
- Base block: a black body with one thick faceted red armour plate on each triangular side face, one plain round flush steel disc in its middle; the front is a black grille under a red brow plate; a narrow band of yellow and black warning stripes at the rear edge of the top.
""" + FARBE
tb = "- The outline, the proportions and the place of every part stay exactly as they are in every view: the big blunt faceted torso, one tapered armour pod on each side of it, the short round black neck below, under it the wide flat funnel that narrows to a point, and at its lower end behind it the two short pointed struts, one to the left and one to the right.\n"
T["techboy3/A"] = kopf("the upper body of a stocky laboratory robot", 0) + tb + """- Torso: thick red armour plates with dark seams along the lines the reference has: the large tapered middle plate on the front, the stepped seam near the lower edge, the small lower middle plates.
- The upper middle of the front, above the large middle plate, is one flat plain red field, completely smooth and empty.
- Between the red plates and along the whole lower edge of the torso runs matt black gunmetal, wide enough to read as a second colour. The two side faces are matt black steel panels in a red frame.
- Rear: the same large tapered middle plate, flat and plain, with a row of four bolts on each side.
- Side pods: red armour with a black arched recess at the lower end, in it one row of upright round orange-yellow glass rods; at the upper rear corner a small ribbed warm yellow cap. The lower end of each pod is a flat black steel face.
- Round neck: a plain round matt black ribbed steel ring.
- Funnel: black steel ribs, upright at front and rear and horizontal at the sides, between them two red armour bands that run down to the point, as now.
- The two pointed struts: solid thick dark steel wedges with one red plate each.
""" + FARBE
T["techboy3/B"] = kopf("the upper body of a stocky laboratory robot", 1) + tb + """- Torso: an inner body of matt black gunmetal, over it large thick faceted red armour plates with wide black gaps between them, like a beetle's shell. The two top plates meet along a black spine in the middle.
- The upper middle of the front is one flat plain red plate, completely smooth and empty. Below it one large angular red chest plate, and under that a wide low black slatted vent with one narrow yellow light strip.
- The two side faces are matt black steel panels with slanted slats in a red frame.
- Rear: one large flat plain red back plate between two black upright ribbed fields; below it a narrow band of yellow and black warning stripes.
- Side pods: heavy faceted red shoulder armour over black steel, at the lower end a black recess with one row of upright round glowing orange glass rods, one narrow yellow edge at the top. The lower end of each pod is a flat black steel face.
- Round neck: a round matt black steel ring with even ribs.
- Funnel: matt black steel with deep horizontal steps, and over it one sharp red armour blade in the middle of each of the four faces that runs down to the point.
- The two pointed struts: solid thick dark steel wedges with one red plate each.
""" + FARBE
bb = """- The outline, the proportions and the place of every part stay exactly as they are in every view: the boxy head with a pointed cheek on each side, the slim black neck, the small wedge-shaped hip, two slanted hip beams, and two big separate tapered leg housings with an open gap between them.
- Feet: each leg housing stands on flat tapered toes, two at the front, two at the outer side, and one more toe plate sticks out backwards high up on its rear face. Their number, place and size stay. They are solid thick steel plates, dark steel above and yellow and black warning stripes on the lower half.
"""
T["brainbox5/A"] = kopf("the body of a large two-legged laboratory robot", 0) + bb + """- Head: matt black gunmetal body with red armour plates; the top is a field of even parallel round orange-yellow glass rods in black steel sockets, running from front to rear and ending just over the front and rear edge.
- The middle of the front of the head below the rods is one flat plain dark red plate, completely smooth and empty. Likewise the rear.
- Pointed cheeks: red armour above and below a black ribbed middle; along the lower edge of the head's sides one clean warm yellow band.
- Neck: matt black steel with a few horizontal ribs. Hip: black steel ribs with a narrow red armour frame. Hip beams: red armour with black slots.
- Leg housings: thick red armour plates with a bevelled frame along all edges, dark seams and bolts. On the front of each, high up, the square black louvred vent stays. Each outer side face is one large flat plain red plate.
- A wide band of black gunmetal runs along the lower edge of each housing above the toes, and a narrow black seam below its top plate.
""" + FARBE
T["brainbox5/B"] = kopf("the body of a large two-legged laboratory robot", 1) + bb + """- Head: an inner body of matt black gunmetal, over it thick faceted red armour plates with wide black gaps between them; the top is a field of even parallel round glowing orange glass rods in black steel sockets, running from front to rear, held by two black steel crossbars.
- The middle of the front of the head below the rods is one flat plain red plate, completely smooth and empty.
- Pointed cheeks: one sharp folded red armour plate each over black steel ribs; along the lower edge of the head one narrow yellow edge.
- Neck: matt black steel with a few horizontal ribs. Hip: a sharp red armour wedge with black steel ribs on both sides. Hip beams: black steel with one red plate on top.
- Leg housings: a black gunmetal body, over it large faceted red armour plates with wide black gaps between them, like a beetle's shell: one on the front, one on the outer side, one on the rear, one on top. The outer side plate has a large flat plain middle. On the front of each housing the square black louvred vent stays, with one narrow yellow light strip below it.
- The lower quarter of each housing is matt black steel with deep horizontal ribs.
""" + FARBE
ah = "Four views of the same three loose machine parts of a robot arm from a 1999 strategy game, as old simple models with painted details. The three parts lie one above the other with clear gaps between them and do not touch: at the top the upper arm, in the middle the forearm, at the bottom a gripper fork with two prongs. Redraw them as "
ak = """
- One square picture with the same four views at the same places. Same camera, same size, same position and same direction of every part in each view, plain pure white background, no text, no ground shadow. All four views show the same three parts.
- The outline of every part stays as it is: upper arm and forearm are long wedges with a square cross-section, thick at the shoulder end and running evenly to a narrow end. The fork is two slim straight prongs that start together in one point, spread slightly and get a little wider towards their blunt ends.
"""
T["techboy3/arme-A"] = ah + "high-detail versions that stay close to them." + ak + """- Upper arm: matt dark gunmetal, built of five overlapping flat steel segments with a dark step between them, following the pale bands of the reference; one narrow yellow edge at the thick end. The thick end is a flat steel face with one plain round hinge disc.
- Forearm: red armour, built of four overlapping flat red plates with black steel gaps between them; the thick end is a red plate with one plain round steel hinge disc.
- Narrow ends of upper arm and forearm: a small blunt square dark steel tip.
- Fork: two solid straight steel prongs with a square cross-section, dark gunmetal at the root, bare worn steel at the blunt ends; both grow out of one small solid dark steel block.
""" + FARBE
T["techboy3/arme-B"] = ah + "high-detail, meaner and more modern versions." + ak + """- Upper arm: a matt black steel core, over it one long faceted red armour plate on the top and on each side that leaves wide black gaps along the edges, one narrow yellow stripe across it. The thick end is a flat black steel face with one plain round hinge disc.
- Forearm: a matt black steel core with one sharp faceted red armour shell over its thick half and even black steel ribs on its narrow half; one plain round steel hinge disc at the thick end.
- Narrow ends of upper arm and forearm: a small blunt square dark steel tip.
- Fork: two solid straight tool prongs with a square cross-section, matt black steel, each with one narrow yellow band and a bare worn steel blunt end with small grip grooves on the inner face; both grow out of one small solid dark steel block.
""" + FARBE
for k, v in T.items():
    open(W + k + "-1.txt", "w", encoding="utf-8").write(v)
