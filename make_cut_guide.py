"""make_cut_guide.py - OPTIONAL: rebuild the photo cutting guide. A ready-made copy is in stl/.

PART OF      Adventure Map Project. Steps and assembly are in INSTRUCTIONS.md.
RUN          python make_cut_guide.py
INPUT        None.
OUTPUT       models/photo_cut_guide.stl
NEEDS        make_models.py in the same folder.

WHAT IT IS   An open hexagon ring, 100 mm across the flats. Lay it on a 4x6 photo, line the picture up
             through the opening, hold it by the raised rim, and cut around the outside edge.

GOOD TO KNOW
  - The size sits between the frame's photo pocket (4.0 in) and its window (3.75 in), so a photo drops in
    easily and its edges stay hidden. Change POCKET and WINDOW if you resize the frame.
"""
import os
import manifold3d as mf
import numpy as np
import make_models as M

IN = 25.4
POCKET, WINDOW = 4.0 * IN, 3.75 * IN
ACROSS = POCKET - 0.25 * (POCKET - WINDOW)
PLATE = 3.0
RING = 10.0                 # ring width per side
RIM_W, RIM_H = 2.5, 5.0     # raised rim on the inner edge: width, height above the plate

hexs = lambda a: mf.CrossSection([M.hex_points(a)])
inner = ACROSS - 2 * RING
plate = (hexs(ACROSS) - hexs(inner)).extrude(PLATE)
rim = (hexs(inner + 2 * RIM_W) - hexs(inner)).extrude(RIM_H + 0.01).translate((0, 0, PLATE - 0.01))
guide = plate + rim

out = "models"
os.makedirs(out, exist_ok=True)
mesh = M.to_trimesh(guide)
mesh.export(os.path.join(out, "photo_cut_guide.stl"))
print(f"across flats {ACROSS:.2f} mm ({ACROSS / IN:.4f} in)  size {np.round(mesh.extents, 2)} mm  "
      f"volume {mesh.volume / 1000:.1f} cm3  watertight {mesh.is_watertight}")
