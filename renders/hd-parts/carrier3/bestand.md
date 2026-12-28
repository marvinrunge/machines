# Resource Carrier 3: inventory (2026-12-22)

Model `classic/remake/models/red/RESOURCE_CARRIER_3.json` (Overhauled, 1121 triangles). No HD file yet. Picture: `original.png`.
A six-legged crab. Metres, x forward, **y to the machine's right (r_ = +y)**, z up; boxes in the node's own space.

## Nodes

| node | parent | pivot in parent | box min / max | tris |
|---|---|---|---|---|
| trr3.cdf | - | 0,0,0 | shadow | 6 |
| hip | root | -0.01, 0, 2.417 | -1.34 -1.36 -1.34 / 1.34 1.36 0.77 | 212 |
| head | hip | 0.01, 0, 0.74 | -1.98 -2.70 -0.67 / 1.98 3.60 1.38 | 529 |
| fplat | head | 2.113, 0, -0.299 | -0.40 -0.69 -0.20 / 0.01 0.69 0.20 | 14 |
| 6 x ??_thigh | hip | see below | -0.29 -0.58 -0.28 / 1.85 0.53 0.66 | 42 each |
| 6 x ??_shin | thigh | 1.759, 0.011, -0.005 | -0.46 -0.59 -0.37 / 2.06 0.53 0.50 | 18 each |

**All six thighs are one identical mesh, and all six shins too** (largest difference 0.000): build one of each.
No wheels, no tracks.

| leg | hip joint (in hip) | world z of joint | world knee | world foot tip |
|---|---|---|---|---|
| r1 / l1 front | 1.01, 1.03, -0.968 / 1.04, -1.00, -0.968 | 1.45 | 2.2, +-2.2, 2.05 | 2.0, +-2.0, 0 |
| r2 / l2 middle | -0.01, 1.44, -0.968 / 0.03, -1.44, -0.968 | 1.45 | 0, +-3.09, 2.05 | 0, +-2.82, 0 |
| r3 / l3 rear | -1.02, 1.00, -0.968 / -0.99, -1.03, -0.968 | 1.45 | -2.2, +-2.2, 2.05 | -2.0, +-2.0, 0 |

Legs point outward at 45, 90 and 135 degrees; thigh tilted 20 degrees up, shin 115 degrees down from the thigh.

## Shapes in node hip (world z = value + 2.417)

1. **Lower half of an octahedron, point down**: flat top z 0 with corners (+-1.34,0) and (0,+-1.34), point (0,0,-1.34). Red.
2. **Black ribbed cone body** through it: lower face z -1.01 with corners at about (+-0.88,+-0.95), (0,+-1.34) and notches at (+-0.2,0);
   narrows to |x| 0.13, |y| 0.29 at z 0.55, point at z 0.77 (hidden in the head). It is the neck between hip and head.

## Shapes in node head (hip z = value + 0.74, world z = value + 3.157)

Octagonal shell, symmetric in x and y. Octagon corners (+-a,+-b) and (+-b,+-a):

| z | a | b | what |
|---|---|---|---|
| -0.67 | 1.67 | 0.60 | flat underside |
| -0.55 | 1.79 | 0.74 | |
| -0.13 | 1.98 | 0.68 | lower edge of the stripe belt |
| 0.18 | 1.98 | 0.68 | upper edge of the belt |
| 0.30 | 1.89 | 0.76 | start of the dome |
| 1.21 | hexagon (+-0.95,0) (+-0.39,+-0.95) | | upper ring of the dome |
| 1.38 | 0 | 0 | top |

The belt z -0.13..0.18 is an upright band with yellow and black stripes; on the front (|y| < 0.69) it is plain red.

- Right side (+y), **holder with blade**: wedge x +-0.30, y 1.72..2.45, z -0.39..0.21; faceted fist x +-0.36, y 1.99..2.47,
  z -0.37..0.10; one flat blade in the plane x -0.02, corners (y,z) (2.17,0.01) (3.60,0.01) (2.82,-0.36) (2.66,-0.16). It has no thickness
  in the original; give it about 0.05.
- Left side (-y), **scanner arm**: wedge x +-0.30, y -2.44..-1.69, z -0.51..0.24; fist x +-0.37, y -2.54..-1.93, z -0.46..0.26; on it
  the scanner box x -0.36..0.34, y -2.70..-2.15, z 0.30..0.69, tilted about 15 degrees, dark steel, a screen on its front face.
  Its foot is only a 3-triangle spur (z 0.13..0.42): make it a closed neck.
- Both belong to node head and have no pivot of their own.

## Shape of the thigh (x along the leg, z up, joint at 0,0,0)

A wedge like a boat's hull: broad flat top, sharp keel.
- top plate z 0.52..0.66: x 0.15..1.82, y -0.58..0.53, at the knee end (x 1.85) narrowed to y -0.38..0.33
- keel line, y -0.02: (x,z) (-0.29,-0.28) (1.58,-0.21) (1.69,-0.14) (1.76,0.01)
- cross section (y,z): (-0.58,0.60) (0.53,0.60) (-0.02,-0.25)

## Shape of the shin (x towards the tip, knee at 0,0,0, +z is the outer face)

A long three-sided spike.
- knee end x 0.02..0.14: corners (y,z) (-0.59,0.50) (0.53,0.50) (-0.04,-0.37); tip (2.06,-0.04,-0.09)
- a loose two-triangle spur at the knee, x -0.46..0.06, y -0.17..0.09, z -0.19..0.48: replace it with a closed knee knuckle

## Painted fields that can become geometry

- Dome: a square black field |x| < 1.25, |y| < 1.25 over the top with 6 thick yellow-gold ribs running along y, one behind the other,
  following the dome's bend: the strongest feature. The rest of the shell is red with few dark seams.
- Thigh top: 5 to 6 yellow cross ribs on black at the body end, a smooth black cap at the knee end. Shin outer face: 4 yellow cross ribs on
  the upper half, black below, dark red tip. The leg yellow is greenish in the original: use the warm yellow.
- Thigh and shin flanks: dark brown-black.

## Eye box

Box 0.41 x 1.38 x 0.40, **four** eyes at y +-0.16 and +-0.48. In head space x 1.71..2.12, z -0.50..-0.10. The shell's front is there at x 1.81
(bottom) to 1.98 (top): it sinks in 10 to 27 cm. **Keep the front face |y| <= 0.69, z -0.55..0.18 one flat plain face.** Base: the Ballista 3's
HD box with its side walls moved out by 0.33 each (same length and height).

## Ore load

Not shown on the machine (see `../carrier1/bestand.md`). The shell is closed.

## Shared

No finished HD machine has these legs: the Geo Locator 1's are smaller and have a third piece (toe).
Reused: eye box with antennas. New: head shell with holder, blade and scanner; hip block; one thigh; one shin.

## Animations (largest turn within the clip, `anim.py`)

- rest 1.25 s: legs 1 to 3 degrees. walk 0.5 s: thighs 33 to 65, shins 16 to 87, hip 5, head 4 degrees.
- turnLeft / turnRight: thighs 13 to 18, shins 3 to 9. startWalking / stopWalking: thighs up to 75, shins up to 102, hip 10.
- So hip, head, every thigh and every shin must stay nodes of their own. The knee bends by up to about 100 degrees: thigh end and shin top need
  a round knuckle with room, and no plate may reach past the knee. The head only nods 4 degrees against the hip: 7 cm gap there is enough.

## Drawing (`A.png`, 2 Gemini pictures, 0.28 $)

Shell, belt, blade and scanner as in the original; legs new: box beam thigh, round knee knuckle, three-sided shin with steel tip.
Still wrong or open in the picture:
- The shin's outer face shows yellow ribs in the front and side views, but a red plate in the two slanted views. Meant: ribs on the outer face, red plate on the two side faces.
- The knee ball is drawn about as wide as the shin (about 0.8 m across); its centre must be the shin's pivot. The legs became slimmer than the original's wedges.
- The shell's lower part is red (black was asked for), the seams on it are the old random ones: simplify them.
- The gap between hip block and shell is visible from the front and the side, as in the original (7 cm): the black neck must fill it.
- `A-1.png` is the same machine with the original's leg shapes.