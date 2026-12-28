"""Writes a.txt and b.txt of the three APCs from one common list, so that they stay one family."""
W = "C:/Projekte/machines/renders/hd-parts/"
HEAD_A = "Four views of the bare hull of a %s from a 1999 strategy game, as an old simple model with painted surfaces. Redraw it as a high-detail remake of exactly this hull."
HEAD_B = "Four views of the bare hull of a %s from a 1999 strategy game, as an old simple model with painted surfaces. Redesign it as a freer, meaner and more modern version of the same hull."
SHEET = ["The outline, the proportions and the place of every part stay exactly as they are in every view, every outer corner where it is now.",
 "One square picture with the same four views at the same places: front at an angle (top left), rear at an angle (top right), front (bottom left), side with the nose to the right (bottom right). Same camera and same size in each, plain pure white background, no text, no ground shadow. All four views show the same hull. Left half and right half mirror each other."]
SHEET_B = ["The outline, the proportions and the place of the large parts stay as they are in every view; within that outline the plates become sharper, deeper and more layered."] + SHEET[1:]
END = ["Every lamp is a recessed rectangular lamp in a black steel frame, glowing warm yellow. Every blue line or blue area becomes black gunmetal.",
 "Colours: matt worn red armour, about half of the surface black and dark gunmetal, clearly bounded areas of warm yellow to orange. Chipped edges with bare metal, scratches, some brown grime in the recesses. Not glossy, not plastic.",
 "All details are real geometry: thick bevelled plates, dark seams, louvres, bolts and ribs with depth. Clean, readable large shapes, a high-detail realistic game asset."]
FLAP = "The hazard plates along the lower edge%s are solid thick steel plates, each firmly joined to the hull edge, with a grey steel upper half and crisp yellow and black diagonal stripes on the lower half. Same number, same places, same size and the same stripes in all four views."
M = {
"2": ("low armoured troop carrier, a tank without its running gear", [
  "The hull is one low angular hood: a flat roof at the rear, a long sloping bonnet falling to a low wide nose, sloping flanks, a sloping rear.",
  "Three walls hang down from it: a thin skirt wall on the left, a thin skirt wall on the right and a box in the middle. Between them stay two empty tunnels, open at the front, the rear and below, white background visible through them.",
  "Roof: one recessed black steel field in the shape of a horseshoe that opens towards the nose, with crisp cooling ribs, in a bevelled red frame. The armour inside the horseshoe is one smooth plain flat red plate.",
  "Bonnet: one recessed black rectangular louvre panel in the middle with a bevelled frame. The armour directly behind it is a flat plain red face. The armour in front of it is a black field with short louvres.",
  "Nose edge: a lamp at the left end and one at the right end, black ribbed steel between them, a short red block in the middle.",
  "Skirt walls, outside: a black band with a row of eight separate rectangular yellow lamps, below it a red armour strip with one long narrow black slot.",
  "Flanks: one big raised black steel air intake each, with three thick horizontal slats.",
  "Rear: a row of large bolts along the upper edge, a horizontal seam, two black steel louvre grilles, below them one broad horizontal black steel band.",
  "Middle box, front and rear: a plain black steel plate in a red frame with one narrow yellow bar on top."],
  "the bonnet becomes two layers of overlapping wedge-shaped red armour plates with cut-off corners and a black gap between the layers; the edges between roof and flanks become thick black steel bars, bevelled and solid with the hull; the flanks get a stepped second armour plate around the air intake; the nose edge gets a black steel ram bar; the lamps of the side band become narrow slanted yellow slits; a narrow band of yellow and black warning stripes runs along the lower edge of the skirt walls."),
"4": ("armoured hover transport", [
  "The hull is one low angular wedge: a narrow flat roof far back, a long bonnet sloping down to a wide nose with an upright front, sloping flanks, a sloping rear.",
  "Bonnet, middle: one long recessed black steel lane from roof to nose. At its upper end lies one flat plain smooth black plate in a red frame, empty. Below it two columns of small red armour blocks, below them short red bars and four small yellow lamps.",
  "Bonnet, left and right of the lane: one large sweeping angular red armour plate each on black steel, with one round steel air intake with horizontal slats. Beside the nose, at both outer edges, a row of short red ribs.",
  "One narrow bevelled yellow-orange edge runs along each side of the lane.",
  "Upright front: a lamp left and a lamp right, between them one long recessed yellow-orange bar in a black frame.",
  "Flanks: smooth red plates with a few straight seams; in the middle one long black louvre field with lengthwise ribs and a rounded front end, its front piece plain steel with three tiny yellow lamps.",
  "Below the flanks, on each side: a belt of dark red armour with a row of bolts and five raised black steel vent boxes with horizontal slats.",
  "Rear: a smooth red slope, below it a black steel field with long horizontal ribs, below that an upright rear wall in a riveted black steel frame with a lamp left, a lamp right and between them one plain flat red plate in a steel frame.",
  FLAP % " and the one plate at each rear corner that stands out sideways"],
  "the large red bonnet plates become two layers of overlapping wedge-shaped armour with cut-off corners and a black gap between the layers; the edges between bonnet and flanks become thick black steel bars, bevelled and solid with the hull; in the upright front the two lamps become narrow slanted glowing yellow slits, higher at the outside than at the inside, and between them lies one straight narrow yellow-orange bar in a deep black recess; the flanks get one large flat stepped second armour plate around the black louvre field, the same in the slanted views and in the side view; the vent boxes lean forward with sharp angular frames."),
"5": ("fast armoured hover transport", [
  "The hull is one flat sharp wedge: highest at the rear, the long flat top face slopes down to one wide thin knife-sharp nose edge. Below that edge the front slants back underneath. The flanks slope, the rear is a wide slanted wall that is widest in the middle.",
  "Top face, middle: one long recessed black steel lane from rear to nose. Its rear third is a flat plain smooth black plate, empty. In front of it a red crossbar and a flat plain strip, then two columns of small red armour blocks, then short red bars and four small yellow lamps.",
  "Top face, left and right of the lane: one large sweeping angular red armour plate each on black steel, with one round steel air intake with horizontal slats. Towards the nose, at both outer edges, a row of short red ribs. The nose edge is a black steel blade.",
  "One narrow bevelled yellow-orange edge runs along each side of the lane.",
  "Front below the nose edge: a lamp left and a lamp right in red armour, between them one wide black air intake with thick upright ribs and three tiny yellow lamps above.",
  "Upper flanks: broad smooth flat red plates with one black seam.",
  "Lower flanks: dark red armour with a row of bolts along the lower edge and one long narrow recessed black louvre slot.",
  "Rear wall: black steel with long horizontal ribs, a red lower edge, a lamp left and a lamp right, plain in the middle. The slanted underside below it has round black lift nozzles in steel rings.",
  FLAP % ", at the rear corners and along the upper rear edge"],
  "the large red top plates become two layers of overlapping wedge-shaped armour with cut-off corners and a black gap between the layers; the edges between top face and flanks become thick black steel bars, bevelled and solid with the hull; the air intake below the nose becomes a deep angular black recess with upright steel ribs, and the two lamps beside it become narrow slanted glowing yellow slits, higher at the outside than at the inside; the flanks get one large flat stepped second armour plate, the same in the slanted views and in the side view; the rear wall gets two broad overlapping black armour ribs with narrow yellow edges.")}
for k, (what, parts, new) in M.items():
    open(W + f"apc{k}/a.txt", "w").write("\n".join([HEAD_A % what] + ["- " + s for s in SHEET + parts + END]))
    open(W + f"apc{k}/b.txt", "w").write("\n".join([HEAD_B % what] + ["- " + s for s in SHEET_B + parts + END + ["New shapes: " + new]]))
