"""fit_test.py - OPTIONAL: rebuild the small fit test for the trail piece. Ready-made copies are in stl/.

PART OF      Adventure Map Project. Steps and assembly are in INSTRUCTIONS.md.
RUN          python fit_test.py
INPUT        None.
OUTPUT       models/fit_test_block.stl    block with four slots, each with a different gap
             models/fit_test_insert.stl   one trail piece to try in each slot
NEEDS        make_models.py in the same folder.

HOW TO USE   Print both. The dots beside each slot give its gap per side:
               1 dot = 0.15 mm, 2 = 0.13, 3 = 0.11 (default), 4 = 0.10     (more dots = tighter)
             Find the tightest slot the piece goes fully into, then set `clearance` in DEFAULTS in
             make_models.py to that number and build your map again.
"""
import os
import numpy as np
import manifold3d as mf
import make_models as M

NAME = "fit_test"
CLEARANCES = [0.15, 0.13, 0.11, 0.10]
WIDTH = 2.0         # trail width, same as --trail-width 2.0
FLOOR = 2.0         # slot floor height, same as slot_floor
BLOCK_H = 8.0       # block height (slot depth = 6 mm)
PROUD = 1.2         # insert sticks out this much, same as trail_height
HAIRPIN_R = 1.75    # centreline radius of the end hairpins (legs 3.5 mm apart)


def turtle(moves, step=0.1):
    """Build a centreline from ('line', length) and ('arc', radius, degrees) moves (+deg = left)."""
    x, y, a = 0.0, 0.0, 0.0
    pts = [(x, y)]
    for mv in moves:
        if mv[0] == "line":
            n = max(1, int(mv[1] / step))
            for _ in range(n):
                x += mv[1] / n * np.cos(a); y += mv[1] / n * np.sin(a); pts.append((x, y))
        else:
            r, deg = mv[1], np.radians(mv[2])
            n = max(2, int(abs(deg) * r / step))
            for _ in range(n):
                a += deg / n
                x += abs(deg) * r / n * np.cos(a - deg / n / 2); y += abs(deg) * r / n * np.sin(a - deg / n / 2)
                pts.append((x, y))
    p = np.array(pts)
    return p - (p.min(0) + p.max(0)) / 2


# hairpin -> S-bend -> hairpin
path = turtle([("line", 4), ("arc", HAIRPIN_R, 180), ("line", 5), ("arc", HAIRPIN_R, -180),   # start: tight Z
               ("line", 6), ("arc", 6, 50), ("arc", 6, -100), ("arc", 6, 50), ("line", 6),
               ("arc", HAIRPIN_R, 180), ("line", 5), ("arc", HAIRPIN_R, -180), ("line", 4)])  # end: tight Z
cx, cy = path[:, 0], path[:, 1]
lane = np.ptp(cy) + WIDTH + 5          # room per slot incl. walls between slots
length = np.ptp(cx) + WIDTH

n = len(CLEARANCES)
ys = (np.arange(n) - (n - 1) / 2) * lane
bw, bh = length + 12, n * lane + 2
block = mf.Manifold.cube((bw, bh, BLOCK_H)).translate((-bw / 2 + 3, -bh / 2, 0))

for k, (clr, y0) in enumerate(zip(CLEARANCES, ys)):
    slot2d = M.trail_outline(cx, cy + y0, WIDTH).offset(clr, mf.JoinType.Round, 2.0, 20)
    block = block - slot2d.extrude(BLOCK_H).translate((0, 0, FLOOR))
    for d in range(k + 1):  # marker dots
        dot = mf.Manifold.cylinder(1.0, 0.6, 0.6, 24).translate((bw / 2 - 1, y0 + (d - k / 2) * 2.5, BLOCK_H - 0.6))
        block = block - dot

insert = M.trail_outline(cx, cy, WIDTH).extrude(BLOCK_H - FLOOR + PROUD)

if __name__ == "__main__":
    os.makedirs("models", exist_ok=True)
    for man, name in ((block, f"{NAME}_block"), (insert, f"{NAME}_insert")):
        mesh = M.to_trimesh(man)
        mesh.export(os.path.join("models", f"{name}.stl"))
        print(name, "watertight:", mesh.is_watertight, "pieces:", len(mesh.split(only_watertight=False)),
              "size mm:", np.round(mesh.extents, 1))
