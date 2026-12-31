"""make_frame.py - OPTIONAL: rebuild the hexagon photo frame. Ready-made copies are in stl/.

PART OF      Adventure Map Project. Steps and assembly are in INSTRUCTIONS.md.
RUN          python make_frame.py
INPUT        None.
OUTPUT       models/frame_base.stl   back plate: the photo sits on it, inside a raised ridge
             models/frame_top.stl    ring that presses over the ridge and holds the photo
             models/bowtie_key.stl   full bow tie, same as make_holder.py
             models/bowtie_half.stl  half bow tie, same as make_holder.py
             models/frame_assembled_preview.stl   for looking at only, do not print
NEEDS        make_models.py and make_holder.py in the same folder.

SETTINGS PEOPLE CHANGE (in S below)
  clearance     gap between ring and ridge per side, mm. Raise it if the top will not press on.

LAYOUT, measured in from the outside edge
  0     - 0.125 in   the top's skirt, reaching down to the base
  0.125 - 0.25  in   ridge on the base; the top rests on it
  0.25  - 0.375 in   the top's lip, covering the edge of the photo
  past 0.375 in      open window, 3.75 in across the flats

GOOD TO KNOW
  - frame_top.stl is saved upside down on purpose, so it prints flat without supports.
  - Photos are cut with the guide from make_cut_guide.py.
"""
import math, os
import numpy as np
import manifold3d as mf
import make_models as M
import make_holder as MH

IN = 25.4
S = dict(
    across=M.DEFAULTS["hex_across"] + 2 * MH.S["edge_width"],   # same as the holder: 4.5 in
    base=0.125 * IN,
    top=0.125 * IN,
    ridge_inset=0.125 * IN,     # ridge starts this far in from the outside edge
    ridge_width=0.125 * IN,
    ridge_height=IN / 16,
    lip=0.125 * IN,             # top overlaps the picture this far past the ridge
    clearance=0.07,             # gap per side between skirt and ridge 
    skirt_short=0.1,            # skirt slightly shorter than the ridge so the top rests on the ridge, not the skirt
)


def hex2d(across):
    return mf.CrossSection([M.hex_points(across)])


def build_base():
    """Back plate with key recesses underneath and the photo ridge on top."""
    A = S["across"]
    base = hex2d(A).extrude(S["base"])
    # bowtie recesses on the underside, centred on each edge, same as the holder
    apo = A / 2
    recess = MH.bowtie2d().offset(MH.S["bow_tol"], mf.JoinType.Miter, 4.0).extrude(MH.S["bow_thick"] + MH.S["bow_tol"])
    for k in range(6):
        a = 30 + 60 * k
        r = math.radians(a)
        base -= recess.rotate((0, 0, a)).translate((apo * math.cos(r), apo * math.sin(r), 0))
    r_out = A - 2 * S["ridge_inset"]
    r_in = r_out - 2 * S["ridge_width"]
    ridge = (hex2d(r_out) - hex2d(r_in)).extrude(S["ridge_height"]).translate((0, 0, S["base"]))
    return base + ridge


def build_top():
    """Built the way it sits on the frame (z=0 at the bottom of the skirt)."""
    A = S["across"]
    r_out = A - 2 * S["ridge_inset"]
    window = r_out - 2 * S["ridge_width"] - 2 * S["lip"]
    skirt_h = S["ridge_height"] - S["skirt_short"]
    plate = (hex2d(A) - hex2d(window)).extrude(S["top"]).translate((0, 0, skirt_h))
    skirt = (hex2d(A) - hex2d(r_out + 2 * S["clearance"])).extrude(skirt_h + 0.01)
    return plate + skirt


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="models", help="output folder (default: models)")
    args = ap.parse_args()
    out = args.out
    os.makedirs(out, exist_ok=True)
    base, top = build_base(), build_top()
    top_print = top.mirror((0, 0, 1))
    top_print = top_print.translate((0, 0, -top_print.bounding_box()[2]))
    stack = base + top.translate((0, 0, S["base"] + S["skirt_short"] + 8))   # lifted 8 mm to show the parts
    parts = [(base, "frame_base"), (top_print, "frame_top"), (stack, "frame_assembled_preview"), (MH.build_key(), "bowtie_key"),
             (MH.build_half_key(), "bowtie_half")]
    for man, name in parts:
        mesh = M.to_trimesh(man)
        mesh.export(os.path.join(out, name + ".stl"))
        print(f"{name}.stl  size {np.round(mesh.extents, 2)} mm  volume {mesh.volume / 1000:.1f} cm3  "
              f"watertight {mesh.is_watertight}  pieces {len(mesh.split(only_watertight=False))}")
