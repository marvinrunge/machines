W="C:/Projekte/machines/renders/hd-parts/"
G=lambda what:f"""Four views of the same {what} for a strategy game, blocked in with plain flat colours. Turn this blockout into the finished high-detail model, in all four views.
- Same camera, same size, same position in each view, plain pure white background, no text, no ground shadow. The outline, every plate, rib, rod and gap stays where it is, with the same colour. All four views show the same object.
- Red areas: thick bevelled armour plates of matt worn red paint, lying on the black body with a dark gap round them, a few fine seams and small flush bolts, edges chipped to bare metal, scratches, some brown grime in the corners. The thin diagonal lines across a plate are only facets of the blockout: each plate is one solid clean plate.
- Black areas: matt black gunmetal, smooth steel with bevelled edges and a few panel seams. Dark grey bars: solid steel ribs with depth.
- Yellow areas: narrow warm yellow painted metal edges, matt and worn.
"""
E="- Matt surfaces, not glossy, not plastic. Clean, readable large shapes, a high-detail realistic game asset with real depth in every detail.\n"
rod="- Orange bars: round glass rods glowing softly orange inside, standing side by side in small black steel sockets.\n"
T={
"labtech2/A-2":G("body of a small laboratory robot")+rod+"""- The large lower red plate on the front roof face stays completely flat, plain and empty.
- The column is one single round matt gunmetal tube, evenly thick and smooth from top to bottom, with one flat steel ring at the very top and one at the very foot.
- The round grey discs on the sides of the base block are flush round steel plates.
"""+E,
"labtech2/B-2":G("body of a small laboratory robot")+rod+"""- The large red plate on the front roof face stays completely flat, plain and empty.
- The column is one single round matt black steel tube, evenly thick and smooth from top to bottom, with one narrow yellow painted band in the middle, one flat steel ring at the very top and one at the very foot.
- The strip on top of the roof ridge and the short strips beside the front plate are narrow yellow lamps. The checked band on the base block is a yellow and black warning stripe.
- The round grey discs on the sides of the base block are flush round steel plates.
"""+E,
"techboy3/A-2":G("upper body of a stocky laboratory robot")+rod.replace("standing","upright, standing")+"""- The upper middle red plate on the front stays completely flat, plain and empty.
- The pods on both sides are solid shoulder armour: red plates over black steel, the glass rods in a black recess at the lower end, a small ribbed yellow cap at the upper rear corner.
- The short round neck under the body is a plain round black ribbed steel ring. The two pointed struts at the bottom are solid thick dark steel wedges.
"""+E,
"techboy3/B-2":G("upper body of a stocky laboratory robot")+rod.replace("standing","upright, standing")+"""- The upper middle red plate on the front stays completely flat, plain and empty.
- The pods on both sides are solid shoulder armour: red plates over black steel, the glass rods in a black recess at the lower end, one narrow yellow edge at the top.
- The checked band at the rear is a yellow and black warning stripe.
- The short round neck under the body is a plain round black ribbed steel ring. The two pointed struts at the bottom are solid thick dark steel wedges.
"""+E,
"brainbox5/A-2":G("body of a large two-legged laboratory robot")+rod.replace("standing","lying")+"""- The large red plate on the front of the head and the one on its rear stay completely flat, plain and empty.
- The square grey fields on the front of the legs are black louvred vents with even horizontal steel slats.
- The toes and the plate that sticks out at the rear of each leg are solid thick steel plates with bevelled edges: dark steel, their outer half painted with yellow and black diagonal warning stripes.
- The slim neck is matt black steel with a few horizontal ribs.
"""+E,
"brainbox5/B-2":G("body of a large two-legged laboratory robot")+rod.replace("standing","lying")+"""- The large red plate on the front of the head and the one on its rear stay completely flat, plain and empty.
- The square grey fields on the front of the legs are black louvred vents with even horizontal steel slats, the strip below each is a narrow yellow lamp.
- The toes and the plate that sticks out at the rear of each leg are solid thick steel plates with bevelled edges: dark steel, their outer half painted with yellow and black diagonal warning stripes.
- The slim neck is matt black steel with a few horizontal ribs.
"""+E,
"labtech2/arme-2":G("three loose parts of a robot arm (upper arm on top, forearm in the middle, gripper fork at the bottom, not touching each other)")+"""- Upper arm: overlapping matt dark gunmetal steel segments, a little lighter than the black gaps between them. Forearm: red armour segments with black steel gaps.
- The round discs at the thick ends are plain steel hinge discs, the small blocks at the narrow ends are solid dark steel.
- Fork: two solid straight steel prongs with a square cross-section, dark at the root and bare worn bright steel towards the blunt ends, growing out of one small solid black steel block with a round pin.
"""+E}
for k,v in T.items(): open(W+k+".txt","w",encoding="utf-8").write(v)
