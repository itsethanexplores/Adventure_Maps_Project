"""make_holder.py - STEP 2: make the hexagon holder that a terrain tile sits in, with text on its rim.

PART OF      Adventure Map Project. Steps and assembly are in INSTRUCTIONS.md.
RUN          python make_holder.py --top "Grand Canyon NP" --bottom "South Kaibab Trail" --name my_hike --one-color
INPUT        Text for the top and bottom edges. No GPX file is needed.
OUTPUT       models/holder_<name>.stl        the holder
             models/holder_<name>_text.stl   raised text as its own part (only without --one-color)
             models/bowtie_key.stl           full bow tie, joins two holders or frames (same as stl/bowtie_key.stl)
             models/bowtie_half.stl          half bow tie: thinner and a little smaller, for tight joints
NEEDS        make_models.py in the same folder.

SETTINGS PEOPLE CHANGE
  --clearance   gap between tile and holder per side, mm. Raise it if the tile will not go in.
  bow_tol       gap around the bow tie key, in S below. Raise it if keys are too tight.
  text_height   letter height. Long text shrinks to fit by itself.

GOOD TO KNOW
  - The recesses for the bow tie keys are on the underside, one in the middle of each of the six edges.
  - make_frame.py uses the same recess and outside size, so frames and holders join in any order.
  - Prints flat, as saved, without supports.
"""
import argparse, math, os
import numpy as np
import manifold3d as mf
import make_models as M

IN = 25.4
S = dict(
    base=0.125 * IN,
    edge_width=0.25 * IN,
    edge_height=0.125 * IN,
    text_height=5.2,        # whole line of text, mm (6.26 mm rim, ~0.5 mm each side)
    text_depth=0.6,         # raised text height on top of the rim: 3 layers at 0.2 mm
    # bowtie key
    bow_end=0.5 * IN,       # width at the ends
    bow_mid=0.375 * IN,     # width at the middle (sits on the joint between holders)
    bow_len=1.0 * IN,       # total length: half goes into each holder
    bow_thick=IN / 16,
    bow_tol=0.1,            # gap per side (and extra depth) in the recess
    key_grow=0.02,          # key made this much bigger per side: 0.08 slip per side
    # half bow tie: same outline, thin enough to bend over an uneven joint
    half_thick=0.6,         # 3 layers at 0.2 mm
    half_grow=-0.08,        # made this much smaller per side: 0.18 slip per side
)


def hex2d(across):
    return mf.CrossSection([M.hex_points(across)])


def bowtie2d():
    """Bow tie outline centered on (0, 0), long side along x."""
    L, W, w = S["bow_len"] / 2, S["bow_end"] / 2, S["bow_mid"] / 2
    return mf.CrossSection([np.array([[-L, -W], [0, -w], [L, -W], [L, W], [0, w], [-L, W]])])


def build_holder(clearance, top=None, bottom=None):
    """Return (holder, rim text). The text is None when there are no words."""
    tile = M.DEFAULTS["hex_across"]
    H = S["base"] + S["edge_height"]
    holder = hex2d(tile + 2 * S["edge_width"]).extrude(H)
    holder -= hex2d(tile + 2 * clearance).extrude(S["edge_height"] + 1).translate((0, 0, S["base"]))

    # bowtie recesses on the underside, centred on each of the six edges
    apo = tile / 2 + S["edge_width"]
    recess = bowtie2d().offset(S["bow_tol"], mf.JoinType.Miter, 4.0).extrude(S["bow_thick"] + S["bow_tol"])
    for k in range(6):
        a = 30 + 60 * k                                  # flat-top hex: edge normals at 30, 90, 150 ...
        r = math.radians(a)
        holder -= recess.rotate((0, 0, a)).translate((apo * math.cos(r), apo * math.sin(r), 0))

    # rim text, raised on top of the edge (one colour change, no purge tower needed)
    text = None
    y_mid = (tile / 2 + clearance + apo) / 2
    max_w = 2 * ((tile / 2 + clearance) / math.sqrt(3)) - 6   # stays clear of the corners
    pieces = []
    # same letter size on both edges: size from a reference with tall letters and a descender,
    # then shrink both together if either line is too long
    widths = [M.text_section([w], S["text_height"], ref="Hgy").bounds() for w in (top, bottom) if w]
    shrink = min([1.0] + [max_w / (b[2] - b[0]) for b in widths])
    for words, sign in ((top, 1), (bottom, -1)):
        if words:
            t = M.text_section([words], S["text_height"] * shrink, ref="Hgy")
            pieces.append(t.translate((0, sign * y_mid)).extrude(S["text_depth"]).translate((0, 0, H)))
    if pieces:
        text = mf.Manifold.batch_boolean(pieces, mf.OpType.Add)
    return holder, text


def build_key():
    """One bow tie key, slightly smaller than the recess it goes into."""
    return bowtie2d().offset(S["key_grow"], mf.JoinType.Miter, 4.0).extrude(S["bow_thick"])


def build_half_key():
    """One half bow tie: goes in the same recess, with more room and less thickness."""
    return bowtie2d().offset(S["half_grow"], mf.JoinType.Miter, 4.0).extrude(S["half_thick"])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--clearance", type=float, default=0.09, help="tile-to-pocket gap per side, mm (default 0.09)")
    ap.add_argument("--top", help="text on the top edge")
    ap.add_argument("--bottom", help="text on the bottom edge")
    ap.add_argument("--name", default="", help="name used in the file names")
    ap.add_argument("--out", default="models", help="output folder (default: models)")
    ap.add_argument("--one-color", action="store_true",
                    help="join the raised text onto the holder as one part (single-color print)")
    args = ap.parse_args()
    out = args.out
    os.makedirs(out, exist_ok=True)

    holder, text = build_holder(args.clearance, args.top, args.bottom)
    base = "_".join(["holder", args.name]) if args.name else "hex_holder"
    if args.one_color and text is not None:
        holder, text = holder + text, None
    parts = [(holder, base)] + ([(text, base + "_text")] if text is not None else []) + [(build_key(), "bowtie_key"), (build_half_key(), "bowtie_half")]
    for man, fname in parts:
        mesh = M.to_trimesh(man)
        mesh.export(os.path.join(out, fname + ".stl"))
        print(f"{fname}.stl  size {np.round(mesh.extents, 2)} mm  watertight {mesh.is_watertight}  pieces {len(mesh.split(only_watertight=False))}")
