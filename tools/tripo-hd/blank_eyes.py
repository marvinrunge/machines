"""Paints an eye box's lit eyes black in a picture of its front, leaving an even screen of black glass. The game's
eyes are a picture of their own laid before the screen (the original's, which the game finds and lights), so the
redraw's eyes must not show behind them. paint_piece.py uses this for the front view of an eye box.
    blender -b --factory-startup -P blank_eyes.py -- <view.png> [<out.png>]
The eyes are the near-white areas the background does not reach from the picture's edge; their glow and the dark
glass between them go black with them, as far as they are not paint (which has colour) or bare metal (which is
brighter than glass).
Tried for Meshy too (2026-12-07): with white eyes on white it took them for holes and built a thin frame, with the
screen black it built a thin slab out of the side view. An eye box is not sent to Meshy any more."""
import os, sys
import numpy as np


def grown(seed, within, rounds):
    """seed spread to its four neighbours inside `within`, `rounds` times or until it stops growing."""
    for _ in range(rounds):
        wider = seed.copy()
        wider[1:] |= seed[:-1]; wider[:-1] |= seed[1:]; wider[:, 1:] |= seed[:, :-1]; wider[:, :-1] |= seed[:, 1:]
        wider &= within
        if (wider == seed).all():
            break
        seed = wider
    return seed


def background(rgb):
    """The white round a piece: what is near white and reached from the picture's edge."""
    white = (rgb.min(-1) > 0.82) & (rgb.max(-1) - rgb.min(-1) < 0.08)
    edge = np.zeros_like(white)
    edge[0] = edge[-1] = True; edge[:, 0] = edge[:, -1] = True
    return grown(edge & white, white, sum(white.shape)), white


def glass(rgb):
    """Where a front view's screen is: the lit eyes with their glow and the dark glass between them. None without eyes."""
    h, w = rgb.shape[:2]
    back, white = background(rgb)
    eyes = white & ~back
    if eyes.sum() < 0.005 * w * h:
        return None
    grey = ~back & (rgb.max(-1) - rgb.min(-1) < 0.12)
    glow = grown(eyes, grey, max(3, w // 120))  # the bright rim of each eye's glow
    return grown(glow, glow | grey & (rgb.max(-1) < 0.42), w + h)  # and the glass, not the frame's bare metal


BLACK = (0.012, 0.012, 0.015)

if __name__ == "__main__":
    import bpy
    args = sys.argv[sys.argv.index("--") + 1:]
    source = os.path.abspath(args[0])
    out = os.path.abspath(args[1]) if len(args) > 1 else source
    image = bpy.data.images.load(source)
    w, h = image.size
    px = np.array(image.pixels[:], np.float32).reshape(h, w, 4)
    screen = glass(px[..., :3])
    if screen is None:
        sys.exit(f"{source}: no lit eyes found")
    px[screen, :3] = BLACK
    result = bpy.data.images.new("blanked", w, h)
    result.pixels[:] = px.reshape(-1)
    result.filepath_raw = out; result.file_format = "PNG"; result.save()
    print(f"written {out}: {100 * screen.mean():.1f} % of the picture made black glass")
