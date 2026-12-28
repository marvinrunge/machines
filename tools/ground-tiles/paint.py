"""Draws the ground, wall and pipe pictures of the artificial planets (space stations, temple, foundry) anew.

    "C:/Program Files/Blender Foundation/Blender 5.2/5.2/python/bin/python.exe" -X utf8 tools/ground-tiles/paint.py [name ...]

(any Python with numpy will do). The old ones are 64 to 256 pixels wide and in the HD look only enlarged. Here each is built from a
description of its layout (home.py, space.py, control.py, foundry.py: where its plates, bolts, pipes, grilles and stripes lie, read off
the old picture) as a small relief, worn by kit.py, and written with its maps to classic/redraw, which the game takes before classic/hd:
<name>.png, _n.png (OpenGL, green up), _r.png (roughness), _m.png (white: bare metal). No pixel of the old picture is used, only its
average colour, which the new one is brought to. A picture several planets share is written to each, byte for byte the same.
"""
import hashlib
import importlib
import pathlib
import shutil
import sys

import numpy as np

import picture

ROOT = picture.ROOT
HD = ROOT / "classic/hd/models/planet"
OUT = ROOT / "classic/redraw/models/planet"
HOME, SPACE, CONTROL, KIDNAP = ("home", "joust"), ("suicide", "guns", "space"), ("control", "m_contrl"), ("kidnap", "sat")

# name: (module, function, texture, planets, written size, share of the brightest pixels left out of the average (baked highlights))
WHAT = {
    "steel": ("home", "steel", "steel_b", HOME, 1024, .15),
    "msteel": ("home", "msteel", "msteel_b", HOME, 1024, .15),
    "mstbor": ("home", "mstbor", "mstbor_b", HOME, 1024, .15),
    "moss": ("home", "moss", "moss_b", HOME, 1024, .20),
    "sroad": ("home", "sroad", "sroad_b", HOME, 1024, .15),
    "sroad2": ("home", "sroad2", "sroad2_b", HOME, 1024, .15),
    "sroad3": ("home", "sroad3", "sroad3_b", HOME, 1024, .15),
    "river": ("home", "river", "river_b", HOME, 1024, .15),
    "stpip": ("home", "stpip", "stpip_b", HOME, 1024, .06),
    "gate": ("home", "gate", "gate_t", HOME, 512, .25),
    "spflr1": ("space", "spflr1", "spflr1_b", SPACE, 1024, .02),
    "spflr2": ("space", "spflr2", "spflr2_b", SPACE, 1024, .02),
    "spflr3": ("space", "spflr3", "spflr3_b", SPACE, 1024, .05),
    "spflr4": ("space", "spflr4", "spflr4_b", SPACE, 1024, .02),
    "spwal1": ("space", "spwal1", "spwal1_b", SPACE, 1024, .02),
    "spwal2": ("space", "spwal2", "spwal2_b", SPACE, 1024, .02),
    "spwal4": ("space", "spwal4", "spwal4_b", SPACE, 1024, .02),
    "spwal5": ("space", "spwal5", "spwal5_b", SPACE, 1024, .02),
    "spwal6": ("space", "spwal6", "spwal6_b", SPACE, 1024, .02),
    "sppip1": ("space", "sppip1", "sppip1_b", SPACE, 1024, .02),
    "split1": ("space", "split1", "split1_b", SPACE, 512, None),
    "spgfl1": ("space", "spgfl1", "spgfl1_b", SPACE, 512, .02),
    "spgfl2": ("space", "spgfl2", "spgfl2_b", SPACE, 512, None),
    "spet1": ("space", "spet1", "spet1_b", SPACE, 1024, .02),
    "spflr1d": ("space", "spflr1d", "spflr1_b", ("deepspac",), 1024, .02),
    "spwal2d": ("space", "spwal2d", "spwal2_b", ("deepspac",), 1024, .02),
    "spwal3d": ("space", "spwal3d", "spwal3_b", ("deepspac",), 1024, .02),
    "hull01": ("space", "hull01", "hull01_b", ("deepspac",), 1024, .02),
    "panel1": ("space", "panel1", "panel1_b", ("deepspac",), 1024, .02),
    "rust": ("foundry", "rust", "rust_b", ("midian",), 1024, .06),
    "rustc": ("foundry", "rust_control", "rust_b", CONTROL, 1024, .06),
    "floor": ("foundry", "floor", "floor_b", CONTROL, 1024, .06),
    "tiles": ("foundry", "tiles", "tiles_b", CONTROL, 1024, .0),
    "spine": ("foundry", "spine", "spine_b", CONTROL, 1024, .02),
    "spine2": ("foundry", "spine2", "spine2_b", CONTROL, 1024, .03),
    "catg": ("foundry", "catg", "catg_b", ("midian",), 1024, .0),
    "centr": ("foundry", "centr", "centr_b", ("midian",), 1024, .04),
    "chrm": ("foundry", "chrm", "chrm_b", ("midian",), 1024, .27),
    "chrm2": ("foundry", "chrm2", "chrm2_b", ("midian",), 1024, .02),
    "glss": ("foundry", "glss", "glss_b", ("midian",), 1024, None),
    "grid": ("foundry", "grid", "grid_b", ("midian",), 1024, .02),
    "rdrip": ("foundry", "rdrip", "rdrip_b", ("midian",), 1024, .0),
    "spip": ("foundry", "spip", "spip_b", ("midian",), 1024, .06),
    "cross": ("hold", "cross", "cross_b", KIDNAP, 1024, .0),
    "floor3": ("hold", "floor3", "floor3_b", KIDNAP, 1024, .0),
    "strip": ("hold", "strip", "strip_b", KIDNAP, 512, .0),
    "strip4": ("hold", "strip4", "strip4_b", KIDNAP, 512, .0),
    "diag": ("hold", "diag", "diag_b", KIDNAP, 512, .1),
    "centr2": ("hold", "centr2", "centr2_b", KIDNAP, 1024, .0),
    "lines": ("hold", "lines", "lines_b", KIDNAP, 512, .0),
    "wpipe": ("hold", "wpipe", "wpipe_b", KIDNAP, 512, .06),
    "wpipe2": ("hold", "wpipe2", "wpipe2_b", KIDNAP, 512, .06),
    "rock": ("hold", "rock", "rock_b", KIDNAP, 512, .0),
    "in": ("hold", "inside", "in_b", KIDNAP, 1024, .05),
}


def source(name):
    _, _, texture, planets, _, _ = WHAT[name]
    return HD / planets[0] / "texture4" / (texture + ".png")


def average(a, cut):
    """the picture's average colour without its brightest share"""
    a = a[..., :3].reshape(-1, 3)
    l = a @ np.array([.299, .587, .114], np.float32)
    return ((a[l <= np.quantile(l, 1 - cut)] ** 2.2).mean(0)) ** (1 / 2.2)


def make(name, size=None):
    module, function, _, _, full, cut = WHAT[name]
    t = getattr(importlib.import_module(module), function)(size or full)
    return t.maps(average(picture.read(source(name)), cut) if cut is not None else None)


def steps(a, n):
    """rounded to every nth of 256 steps: the eye cannot tell, and the file is far smaller"""
    return np.clip(np.round(a * 255 / n) * n, 0, 255) / 255


def write(name):
    _, _, texture, planets, _, _ = WHAT[name]
    maps = make(name)
    first, total = None, 0
    for planet in planets:
        if not (HD / planet / "texture4" / (texture + ".png")).exists():
            continue
        base = OUT / planet / "texture4" / texture
        for end, a, n in zip(("", "_n", "_r", "_m"), maps, (3, 3, 6, 12)):
            path = base.parent / (base.name + end + ".png")
            path.parent.mkdir(parents=True, exist_ok=True)
            if first:
                shutil.copyfile(first.parent / (first.name + end + ".png"), path)
            else:
                picture.write(path, steps(a, n) if end != "_n" else np.clip(np.round((a * 255 - 127.5) / n) * n + 127.5, 0, 255) / 255)
            total += path.stat().st_size
        first = first or base
    print(f"{name}: {total / 1e6:.1f} MB", flush=True)


if __name__ == "__main__":
    for name in sys.argv[1:] or WHAT:
        write(name)
