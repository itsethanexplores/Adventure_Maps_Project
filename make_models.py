"""make_models.py - STEP 1: turn a GPX hike into a printable terrain tile and trail piece.

PART OF      Adventure Map Project. Steps and assembly are in INSTRUCTIONS.md.
RUN          python make_models.py my_hike.gpx
             python make_models.py hike1.gpx hike2.gpx        (maps in one run share one scale)
             python make_models.py --help                     (all options)
INPUT        One or more GPX files that contain a track (<trkpt> points). Times are ignored.
             With no file named, every .gpx next to this script is used.
OUTPUT       models/<name>_terrain_slotted.stl   terrain tile with a slot along the route
             models/<name>_trail_insert.stl      trail piece that presses into the slot (second color)
             models/<name>_preview.png           picture to check before printing
NEEDS        The packages in requirements.txt. Internet on the first run for elevation data
             (AWS Terrain Tiles), which is then kept in .tile_cache/.

HOW IT WORKS
  1. load_track / clean_track   read the GPX and drop GPS jumps
  2. shared_hex_scale           pick one scale so every route fits inside its hexagon
  3. elevation_sampler          download elevation and sample it on a grid
  4. build                      make the terrain, trim it to the hexagon, add the optional message
  5. make_slot_and_insert       cut the slot and make the matching trail piece
  6. preview                    save the picture

SETTINGS PEOPLE CHANGE (in DEFAULTS below; all sizes are millimeters)
  clearance     gap around the trail piece. Set it from the fit test (fit_test.py).
  max_height    tallest point of a tile
  hex_across    tile width, flat side to flat side. The holder, frame and photo sizes are matched to
                101.6 mm (4 in), and make_cut_guide.py has its own copy, so change it with care.

GOOD TO KNOW
  - The top of the tile is north. The tile fits its holder in six rotations.
  - The other scripts import this file for the hexagon shape, lettering and mesh helpers.
"""
import argparse, glob, io, math, os, re, urllib.request
import xml.etree.ElementTree as ET

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import map_coordinates, gaussian_filter
import trimesh

HERE = os.path.dirname(os.path.abspath(__file__))
TILE_URL = "https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png"

# ---- Settings (all in mm unless noted) ----
DEFAULTS = dict(
    size=150.0,          # longest side of the tile
    cell=0.3,            # mesh resolution
    base=4.0,            # thickness under the lowest point
    trail_width=1.6,
    trail_height=1.2,
    margin=0.15,         # padding around the route, as fraction of route extent
    min_aspect=0.6,      # short side is at least this fraction of the long side
    target_relief=25.0,  # flat areas get exaggerated until relief is about this tall...
    max_exag=3.0,        # ...but never more than this
    zoom=14,             # elevation tile zoom (~8 m/pixel)
    # slot and insert: trail is a separate wall that drops into a slot in the terrain
    clearance=0.11,      # gap on each side of the insert (pick yours with fit_test.py)
    slot_floor=2.0,      # slot stops this high above the bottom, so loops don't cut the tile apart
    # hex tiles: hexagon tiles, one shared horizontal scale, each tile stretched to max_height
    hex_across=101.6,    # flat-to-flat width (4 in); points face north/south
    hex_margin=5.0,      # route centreline stays this far inside the hex edge
    msg_depth=0.6,       # bottom message: cut into the first 3 layers (0.2 mm each), covered from layer 4
    msg_cap=4.38,        # capital letter height, mm
    msg_bold=0.21,       # strokes grown this much per side: ~0.85 -> ~1.27 mm (survives first-layer squish)
    msg_tracking=0.43,   # extra gap between letters so the thicker strokes don't merge, mm
    msg_line_gap=0.99,   # gap between lines as a fraction of cap height 
    msg_margin=6.35,     # 0.25 in clear border to the hex edge
    hex_base=3.175,      # flat bottom under the lowest point (0.125 in)
    max_height=38.1,     # tallest point incl. trail (1.5 in)
    max_stretch=6.0,     # never exaggerate height more than this, so flat walks stay flat
)


# ---------------- GPX ----------------
def load_track(path):
    """Read a GPX file and return its cleaned track as an array of (lat, lon)."""
    root = ET.parse(path).getroot()
    pts = np.array([(float(p.get("lat")), float(p.get("lon")))
                    for p in root.iterfind(".//{*}trkpt")])   # any GPX version
    if len(pts) < 2:
        raise SystemExit(f"{path}: no track points found. Export the activity as a GPX *track* "
                         "(with <trkpt> points), not a route or a list of waypoints.")
    return clean_track(pts)


def clean_track(pts, jump_m=150):
    """Drop GPS 'excursions': short runs of points that jump far away and then snap back."""
    lat0 = np.radians(pts[:, 0].mean())
    xy = np.c_[pts[:, 1] * 111320 * math.cos(lat0), pts[:, 0] * 110540]
    keep = np.ones(len(pts), bool)
    i = 0
    while i < len(pts) - 1:
        if np.hypot(*(xy[i + 1] - xy[i])) > jump_m:
            # look ahead for a return to near point i within a few points
            for j in range(i + 2, min(i + 20, len(pts))):
                if np.hypot(*(xy[j] - xy[i])) < jump_m:
                    keep[i + 1:j] = False
                    i = j - 1
                    break
        i += 1
    return pts[keep]


# ---------------- Elevation ----------------
def lonlat_to_px(lon, lat, z):
    n = 256 * 2 ** z
    x = (lon + 180) / 360 * n
    y = (1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2 * n
    return x, y


def fetch_tile(z, x, y):
    """One 256x256 elevation tile in meters, downloaded once and then read from .tile_cache."""
    cache = os.path.join(HERE, ".tile_cache", str(z), str(x))
    os.makedirs(cache, exist_ok=True)
    f = os.path.join(cache, f"{y}.png")
    if not os.path.exists(f):
        with urllib.request.urlopen(TILE_URL.format(z=z, x=x, y=y), timeout=30) as r:
            data = r.read()
        with open(f, "wb") as fh:
            fh.write(data)
    a = np.asarray(Image.open(f).convert("RGB"), dtype=np.float64)
    return a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768


def elevation_sampler(lon_min, lat_min, lon_max, lat_max, z):
    """Load the tiles covering a box and return sample(lon, lat) -> elevation in meters."""
    x0, y0 = lonlat_to_px(lon_min, lat_max, z)
    x1, y1 = lonlat_to_px(lon_max, lat_min, z)
    tx0, ty0, tx1, ty1 = int(x0 // 256), int(y0 // 256), int(x1 // 256), int(y1 // 256)
    mosaic = np.zeros(((ty1 - ty0 + 1) * 256, (tx1 - tx0 + 1) * 256))
    for ty in range(ty0, ty1 + 1):
        for tx in range(tx0, tx1 + 1):
            mosaic[(ty - ty0) * 256:(ty - ty0 + 1) * 256,
                   (tx - tx0) * 256:(tx - tx0 + 1) * 256] = fetch_tile(z, tx, ty)

    def sample(lon, lat):
        n = 256 * 2 ** z
        px = (lon + 180) / 360 * n - tx0 * 256
        la = np.radians(lat)
        py = (1 - np.log(np.tan(la) + 1 / np.cos(la)) / np.pi) / 2 * n - ty0 * 256
        return map_coordinates(mosaic, [py - 0.5, px - 0.5], order=1, mode="nearest")
    return sample


# ---------------- Mesh building ----------------
def solid_from_cells(cells, top, bottom, flat_bottom=False):
    """Closed mesh over the cells where `cells` is True.
    top/bottom: (ny+1, nx+1) vertex heights. Vertex (i,j) is at x=j, y=i (grid units)."""
    ny, nx = cells.shape
    W = nx + 1
    vid = lambda i, j: i * W + j
    nv = (ny + 1) * W
    ii, jj = np.nonzero(cells)
    a, b, c, d = vid(ii, jj), vid(ii, jj + 1), vid(ii + 1, jj + 1), vid(ii + 1, jj)
    faces = [np.c_[a, b, c], np.c_[a, c, d]]                      # top
    if not flat_bottom:
        faces += [np.c_[a + nv, c + nv, b + nv], np.c_[a + nv, d + nv, c + nv]]

    pad = np.pad(cells, 1)
    # each side: (neighbour missing?, edge start p, edge end q) in CCW order
    sides = [
        (~pad[ii, jj + 1], a, b),        # south  (i-1)
        (~pad[ii + 1, jj + 2], b, c),    # east   (j+1)
        (~pad[ii + 2, jj + 1], c, d),    # north  (i+1)
        (~pad[ii + 1, jj], d, a),        # west   (j-1)
    ]
    for m, p, q in sides:
        p, q = p[m], q[m]
        faces += [np.c_[p, p + nv, q + nv], np.c_[p, q + nv, q]]

    gy, gx = np.mgrid[0:ny + 1, 0:nx + 1]
    verts = np.r_[np.c_[gx.ravel(), gy.ravel(), top.ravel()],
                  np.c_[gx.ravel(), gy.ravel(), bottom.ravel()]].astype(np.float64)

    if flat_bottom:
        # whole rectangle: fan the bottom from a centre vertex using the perimeter
        per = ([vid(0, j) for j in range(nx + 1)] + [vid(i, nx) for i in range(1, ny + 1)] +
               [vid(ny, j) for j in range(nx - 1, -1, -1)] + [vid(i, 0) for i in range(ny - 1, 0, -1)])
        per = np.array(per) + nv
        ctr = len(verts)
        verts = np.r_[verts, [[nx / 2, ny / 2, bottom.min()]]]
        faces.append(np.c_[np.full(len(per), ctr), np.roll(per, -1), per])

    mesh = trimesh.Trimesh(verts, np.vstack(faces), process=False)
    mesh.remove_unreferenced_vertices()
    return mesh


def fix_diagonal_touches(mask):
    """Fill cells so no two trail cells touch only at a corner (keeps the mesh manifold)."""
    for _ in range(10):
        A, B, C, D = mask[:-1, :-1], mask[:-1, 1:], mask[1:, :-1], mask[1:, 1:]
        bad1 = A & D & ~B & ~C
        bad2 = B & C & ~A & ~D
        if not (bad1.any() or bad2.any()):
            break
        mask[:-1, 1:] |= bad1
        mask[:-1, :-1] |= bad2
    return mask


# ---------------- Main per-hike pipeline ----------------
def hike_name(gpx_path):
    return re.sub(r"[ ()]+", "_", os.path.splitext(os.path.basename(gpx_path))[0]).strip("_")


def track_xy(gpx_path):
    """Track in metres around its bounding-box centre, smoothed. Returns (tx, ty, lat_c, lon_c)."""
    pts = load_track(gpx_path)
    lat_c, lon_c = (pts[:, 0].min() + pts[:, 0].max()) / 2, (pts[:, 1].min() + pts[:, 1].max()) / 2
    mx, my = 111320 * math.cos(math.radians(lat_c)), 110540   # metres per degree
    tx, ty = (pts[:, 1] - lon_c) * mx, (pts[:, 0] - lat_c) * my
    # smooth GPS jitter (~10 m window); points are ~1 m apart
    if len(tx) > 30:
        from scipy.ndimage import uniform_filter1d
        tx, ty = uniform_filter1d(tx, 11, mode="nearest"), uniform_filter1d(ty, 11, mode="nearest")
    return tx, ty, lat_c, lon_c


def hex_reach(x, y):
    """How far (x, y) is from the centre in 'hex apothem' units (flat-top hex). Inside if <= apothem."""
    return np.maximum(np.abs(y), np.abs(y) / 2 + np.abs(x) * math.sqrt(3) / 2)


def hex_points(across):
    """Corners of a flat-top hexagon (flat edges at top and bottom) with the given flat-to-flat width."""
    R = across / math.sqrt(3)
    ang = np.radians(60 * np.arange(6))
    return np.c_[R * np.cos(ang), R * np.sin(ang)]


def even_odd(polys):
    """Letter outlines as a 2D shape: a contour inside another one cuts a hole (works on manifold3d 3 and 4)."""
    import manifold3d as mf
    out = mf.CrossSection()
    for p in polys:
        x, y = p[:, 0], p[:, 1]
        if np.dot(x, np.roll(y, -1)) < np.dot(y, np.roll(x, -1)):
            p = p[::-1]                       # make every contour counter-clockwise
        c = mf.CrossSection([p])
        out = (out - c) + (c - out)           # exclusive or
    return out


def text_section(lines, height, max_width=None, line_gap=0.45, mirror=False, ref=None):
    """Bold text as a 2D shape (manifold3d CrossSection), centred on (0, 0).
    `height` is the height of the whole block of text in mm; shrunk further if wider than max_width.
    With `ref` (a sample string like "Ay"), sizing and vertical centring use that string instead, so
    separate calls give the same letter size and baseline."""
    import manifold3d as mf
    from matplotlib.textpath import TextPath
    from matplotlib.font_manager import FontProperties
    prop = FontProperties(family="DejaVu Sans", weight="bold")
    rows = []
    for line in lines:
        polys = TextPath((0, 0), line, size=10, prop=prop).to_polygons(closed_only=True)
        cs = even_odd([p for p in polys if len(p) >= 3])
        (x0, y0), (x1, y1) = cs.bounds()[:2], cs.bounds()[2:]
        rows.append(cs.translate((-(x0 + x1) / 2, 0)))
    step = 10 * (1 + line_gap)
    out = mf.CrossSection.batch_boolean([r.translate((0, -k * step)) for k, r in enumerate(rows)], mf.OpType.Add)
    x0, y0, x1, y1 = out.bounds()
    if ref:
        r = even_odd([p for p in TextPath((0, 0), ref, size=10, prop=prop).to_polygons(closed_only=True)
                      if len(p) >= 3]).bounds()
        y0, y1 = r[1], r[3]
    out = out.translate((-(x0 + x1) / 2, -(y0 + y1) / 2))
    s = height / (y1 - y0)
    if max_width:
        s = min(s, max_width / (x1 - x0))
    out = out.scale((s, s))
    return out.mirror((1, 0)) if mirror else out


def message_section(lines, S, mirror=True, report=True):
    """Bottom message: fixed letter size, thickened strokes and extra letter spacing so the
    0.6 mm deep letters survive the first-layer squish. Centred per line and as a block.
    Prints how much room each line has inside the `msg_margin` border of the hex."""
    import manifold3d as mf
    from matplotlib.textpath import TextPath
    from matplotlib.font_manager import FontProperties, findfont
    from matplotlib.ft2font import FT2Font
    prop = FontProperties(family="DejaVu Sans", weight="bold")
    font = FT2Font(findfont(prop))
    font.set_size(10, 72)

    def glyphs(ch, x):
        if ch.isspace():
            return []
        polys = TextPath((x, 0), ch, size=10, prop=prop).to_polygons(closed_only=True)
        return [p for p in polys if len(p) >= 3]

    cap_ref = even_odd(glyphs("H", 0)).bounds()
    s = S["msg_cap"] / (cap_ref[3] - cap_ref[1])          # mm per font unit
    track = S["msg_tracking"] / s                            # extra gap between letters, font units
    rows = []
    for line in lines:
        x, polys = 0.0, []
        for ch in line:
            polys += glyphs(ch, x)
            x += font.load_char(ord(ch)).linearHoriAdvance / 65536 + track
        cs = even_odd(polys)
        b = cs.bounds()
        rows.append(cs.translate((-(b[0] + b[2]) / 2, 0)))
    pitch = S["msg_cap"] * (1 + S["msg_line_gap"]) / s
    out = mf.CrossSection.batch_boolean([r.translate((0, -k * pitch)) for k, r in enumerate(rows)], mf.OpType.Add)
    # centre the block on cap height of the first and last lines (descenders don't shift it)
    y_top, y_bot = cap_ref[3], -(len(lines) - 1) * pitch
    x0, _, x1, _ = out.bounds()
    out = out.translate((-(x0 + x1) / 2, -(y_top + y_bot) / 2)).scale((s, s))
    out = out.offset(S["msg_bold"], mf.JoinType.Round)       # thicker strokes

    if report:
        R = S["hex_across"] / math.sqrt(3)
        m = S["msg_margin"]
        for k, r in enumerate(rows):
            line = r.translate((0, -k * pitch)).translate((0, -(y_top + y_bot) / 2)).scale((s, s)).offset(S["msg_bold"], mf.JoinType.Round)
            bx0, by0, bx1, by1 = line.bounds()
            far = max(abs(by0), abs(by1))
            room = 2 * (R - far / math.sqrt(3) - m / math.sin(math.radians(60)))
            vroom = S["hex_across"] / 2 - m - far
            ok = (bx1 - bx0) <= room and vroom >= 0
            print(f"  msg line {k + 1}: {bx1 - bx0:5.1f} mm wide, room {room:5.1f} mm  {'ok' if ok else 'TOO WIDE'}  ({lines[k]!r})")
    return out.mirror((1, 0)) if mirror else out


def shared_hex_scale(gpx_paths, S):
    """mm per metre so that every route fits inside the hex with the margin."""
    room = S["hex_across"] / 2 - S["hex_margin"]
    scales = {}
    for f in gpx_paths:
        tx, ty, _, _ = track_xy(f)
        scales[hike_name(f)] = room / hex_reach(tx, ty).max()
    worst = min(scales, key=scales.get)
    print(f"Shared scale set by {worst}: {scales[worst] * 1000:.2f} mm per km")
    return scales[worst]


def hex_prism(S, height):
    """Solid hexagon the size of a tile, used to trim square terrain to shape."""
    import manifold3d as mf
    return mf.CrossSection([hex_points(S["hex_across"])]).extrude(height)


def build(gpx_path, out_dir, S):
    """Make and save every file for one hike. With S["measure_only"], only return the most the height
    could be stretched (mm per meter), so several maps can share one stretch."""
    name = S.get("file_name") or hike_name(gpx_path)
    tx, ty, lat_c, lon_c = track_xy(gpx_path)
    mx, my = 111320 * math.cos(math.radians(lat_c)), 110540   # metres per degree
    hexmode = bool(S.get("mm_per_m"))

    if hexmode:
        mm_per_m = S["mm_per_m"]
        w = (2 * S["hex_across"] / math.sqrt(3) + 2) / mm_per_m   # a little extra; trimmed to the hex later
        h = (S["hex_across"] + 2) / mm_per_m
    else:
        w, h = np.ptp(tx), np.ptp(ty)
        w, h = w * (1 + 2 * S["margin"]), h * (1 + 2 * S["margin"])
        w, h = max(w, h * S["min_aspect"]), max(h, w * S["min_aspect"])
        mm_per_m = S["size"] / max(w, h)
    nx, ny = int(round(w * mm_per_m / S["cell"])), int(round(h * mm_per_m / S["cell"]))
    cell_m = S["cell"] / mm_per_m

    # vertex grid in metres -> lon/lat -> elevation
    gx = (np.arange(nx + 1) - nx / 2) * cell_m
    gy = (np.arange(ny + 1) - ny / 2) * cell_m
    GX, GY = np.meshgrid(gx, gy)
    lon, lat = lon_c + GX / mx, lat_c + GY / my
    sample = elevation_sampler(lon.min(), lat.min(), lon.max(), lat.max(), S["zoom"])
    elev = sample(lon.ravel(), lat.ravel()).reshape(GX.shape)
    elev = gaussian_filter(elev, 0.7)

    # rasterise the trail onto the cell grid (cell (i,j) centre is at vertex coords j+.5, i+.5)
    k = 4  # supersample for smoother edges
    img = Image.new("L", (nx * k, ny * k), 0)
    px = ((tx / cell_m) + nx / 2) * k
    py = ((ty / cell_m) + ny / 2) * k
    line = list(zip(px, py))
    keep = [line[0]]
    for p in line[1:]:
        if math.hypot(p[0] - keep[-1][0], p[1] - keep[-1][1]) >= k * 0.5:
            keep.append(p)
    wpx = S["trail_width"] / S["cell"] * k
    ImageDraw.Draw(img).line(keep, fill=255, width=max(1, int(round(wpx))), joint="curve")
    r = wpx / 2
    for p in (keep[0], keep[-1]):
        ImageDraw.Draw(img).ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=255)
    m = np.asarray(img.resize((nx, ny), Image.BOX)) > 127
    mask = fix_diagonal_touches(m.copy())

    inside = None
    if hexmode:
        # vertical scale: stretch until the tallest point (terrain, or trail top) hits max_height
        XX, YY = np.meshgrid((np.arange(nx + 1) - nx / 2) * S["cell"], (np.arange(ny + 1) - ny / 2) * S["cell"])
        inside = hex_reach(XX, YY) <= S["hex_across"] / 2 + 0.5
        emin, emax = elev[inside].min(), elev[inside].max()
        tv = np.zeros_like(inside)
        for di in (0, 1):
            for dj in (0, 1):
                tv[di:di + ny, dj:dj + nx] |= mask
        etrail = elev[tv].max()
        base, H, th = S["hex_base"], S["max_height"], S["trail_height"]
        kz = min((H - base) / (emax - emin), (H - th - base) / max(etrail - emin, 1e-6))
        if S.get("measure_only"):
            return kz                      # the most stretch this tile can take
        if S.get("kz"):
            kz = S["kz"]                   # one shared stretch for every tile
        z_terrain = np.clip(base + (elev - emin) * kz, base, H)   # clipping only affects area outside the hex
        relief_m, exag = emax - emin, float(kz / mm_per_m)
    else:
        relief_m = elev.max() - elev.min()
        exag = float(np.clip(S["target_relief"] / max(relief_m * mm_per_m, 1e-6), 1.0, S["max_exag"]))
        z_terrain = S["base"] + (elev - elev.min()) * mm_per_m * exag

    terrain = solid_from_cells(np.ones((ny, nx), bool), z_terrain, np.zeros_like(z_terrain),
                               flat_bottom=True)
    trail = solid_from_cells(mask, z_terrain + S["trail_height"], z_terrain)
    cap = None
    if S.get("slot"):
        # surface raised by trail_height everywhere; the insert's top is cut from this
        cap = solid_from_cells(np.ones((ny, nx), bool), z_terrain + S["trail_height"],
                               np.zeros_like(z_terrain), flat_bottom=True)

    for mesh in (terrain, trail) + ((cap,) if cap is not None else ()):
        mesh.apply_scale([S["cell"], S["cell"], 1.0])
        mesh.apply_translation([-nx * S["cell"] / 2, -ny * S["cell"] / 2, 0])

    if hexmode:
        prism = hex_prism(S, S["max_height"] + 10)
        terrain = to_trimesh(to_manifold(terrain) ^ prism)
        trail = to_trimesh(to_manifold(trail) ^ prism)
        if cap is not None:
            cap = to_trimesh(to_manifold(cap) ^ prism)
        if S.get("message"):
            # bottom message: letters cut into the bottom face, mirrored so they read from underneath
            lines = [l.strip() for l in S["message"].split("|")]
            txt = message_section(lines, S)
            hollow = txt.extrude(S["msg_depth"] + 0.1).translate((0, 0, -0.1))
            terrain = to_trimesh(to_manifold(terrain) - hollow)

    os.makedirs(out_dir, exist_ok=True)
    if S.get("slot"):
        terrain, trail = make_slot_and_insert(terrain, cap, tx * mm_per_m, ty * mm_per_m, S)
        terrain.export(os.path.join(out_dir, f"{name}_terrain_slotted.stl"))
        trail.export(os.path.join(out_dir, f"{name}_trail_insert.stl"))
    else:
        terrain.export(os.path.join(out_dir, f"{name}_terrain.stl"))
        trail.export(os.path.join(out_dir, f"{name}_trail.stl"))
    try:
        preview(os.path.join(out_dir, f"{name}_preview.png"), z_terrain, mask, S["cell"], name, inside)
    except OSError as e:  # e.g. the image is open in a viewer
        print(f"  (couldn't save preview image: {e})")

    top = max(terrain.bounds[1][2], trail.bounds[1][2])
    info = dict(name=name, size_mm=tuple(round(float(v), 1) for v in terrain.extents[:2]),
                height_mm=round(float(top), 2),
                area_km=(round(float(w) / 1000, 2), round(float(h) / 1000, 2)),
                relief_m=round(relief_m), exag=round(exag, 2),
                watertight=(terrain.is_watertight, trail.is_watertight),
                tris=(len(terrain.faces), len(trail.faces)))
    print(info)
    return info


def trail_outline(xs, ys, width):
    """2D outline of the route drawn with a round pen `width` mm wide (manifold3d CrossSection)."""
    import manifold3d as mf
    pts = [(xs[0], ys[0])]
    for x, y in zip(xs[1:], ys[1:]):
        if math.hypot(x - pts[-1][0], y - pts[-1][1]) >= 0.4:
            pts.append((x, y))
    r = width / 2
    ang = np.linspace(0, 2 * np.pi, 20, endpoint=False)
    ring = np.c_[np.cos(ang), np.sin(ang)] * r
    caps = [mf.CrossSection.hull_points(np.r_[ring + p, ring + q])
            for p, q in zip(np.array(pts[:-1]), np.array(pts[1:]))]
    out = mf.CrossSection.batch_boolean(caps, mf.OpType.Add)
    # fill gaps < 1.2 mm between nearby trail passes (unprintable slivers / zero-thickness walls)
    out = out.offset(0.6, mf.JoinType.Round, 2.0, 20).offset(-0.6, mf.JoinType.Round, 2.0, 20)
    return out.simplify(0.01)


def to_manifold(mesh):
    """trimesh -> manifold3d, the library that does the cutting and joining."""
    import manifold3d as mf
    return mf.Manifold(mf.Mesh(vert_properties=np.asarray(mesh.vertices, np.float32),
                               tri_verts=np.asarray(mesh.faces, np.uint32)))


def to_trimesh(man):
    """manifold3d -> trimesh, which saves STL files."""
    m = man.to_mesh()
    return trimesh.Trimesh(np.asarray(m.vert_properties)[:, :3], np.asarray(m.tri_verts))


def make_slot_and_insert(terrain, cap, xs, ys, S):
    """Cut a slot along the route into the terrain, and make a flat-bottomed trail wall that drops into it."""
    import manifold3d as mf
    outline = trail_outline(xs, ys, S["trail_width"])
    slot2d = outline.offset(S["clearance"], mf.JoinType.Round, 2.0, 20)
    z0, top = S["slot_floor"], float(cap.bounds[1][2]) + 5
    slot = slot2d.extrude(top - z0).translate((0, 0, z0))
    wall = outline.extrude(top - z0).translate((0, 0, z0))
    slotted = to_manifold(terrain) - slot
    insert = wall ^ to_manifold(cap)          # ^ = intersection
    return to_trimesh(slotted), to_trimesh(insert)


def preview(path, z, mask, cell, title, inside=None):
    """Save a top view and a 3D view so the map can be checked before printing."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import LightSource
    step = max(1, max(z.shape) // 250)
    zs = z[::step, ::step]
    ny, nx = zs.shape
    X, Y = np.meshgrid(np.arange(nx) * cell * step, np.arange(ny) * cell * step)
    ls = LightSource(azdeg=315, altdeg=40)
    rgb = ls.shade(zs, cmap=plt.cm.gist_earth, vert_exag=1, blend_mode="soft", vmin=zs.min() - 0.3 * np.ptp(zs))
    mz = np.pad(mask, ((0, 1), (0, 1)), mode="edge")[::step, ::step][:ny, :nx]
    rgb[mz] = [0.85, 0.1, 0.1, 1]
    if inside is not None:
        out = ~inside[::step, ::step][:ny, :nx]
        rgb[out] = [1, 1, 1, 0]
        zs = np.where(out, np.nan, zs)
    fig = plt.figure(figsize=(12, 6))
    ax = fig.add_subplot(1, 2, 1)
    ax.imshow(rgb, origin="lower", extent=[0, X.max(), 0, Y.max()])
    ax.set_title(f"{title} - top view (mm)")
    ax3 = fig.add_subplot(1, 2, 2, projection="3d")
    ax3.plot_surface(X, Y, zs + mz * 1.2, facecolors=rgb, rstride=1, cstride=1, linewidth=0, antialiased=False, shade=False)
    ax3.set_box_aspect((X.max(), Y.max(), np.nanmax(zs)))
    ax3.view_init(elev=35, azim=-60)
    ax3.set_axis_off()
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Turn GPX hikes into printable hex terrain tiles.")
    ap.add_argument("gpx", nargs="*", help="GPX files (default: every .gpx next to this script)")
    ap.add_argument("--message", help="hidden message cut into the tile's underside; use | for line breaks")
    ap.add_argument("--name", help="file name prefix instead of the GPX name (one file only)")
    ap.add_argument("--out", default="models", help="output folder (default: models)")
    ap.add_argument("--trail-width", type=float, default=2.0, help="trail width in mm (default 2.0)")
    ap.add_argument("--max-stretch", type=float, default=DEFAULTS["max_stretch"],
                    help="most the height may be exaggerated (default 6)")
    ap.add_argument("--rect", action="store_true", help="rectangular tile instead of a hexagon")
    ap.add_argument("--size", type=float, default=DEFAULTS["size"], help="longest side in mm (with --rect)")
    ap.add_argument("--no-slot", action="store_true", help="separate raised trail instead of a slot and insert")
    args = ap.parse_args()

    files = args.gpx or sorted(glob.glob(os.path.join(HERE, "*.gpx")))
    if not files:
        ap.error("no GPX file given, and none found next to the script")
    missing = [f for f in files if not os.path.isfile(f)]
    if missing:
        ap.error("file not found: " + ", ".join(missing))
    if args.name and len(files) > 1:
        ap.error("--name only works with a single GPX file")

    S = dict(DEFAULTS, size=args.size, slot=not args.no_slot, trail_width=args.trail_width,
             message=args.message, max_stretch=args.max_stretch, file_name=args.name)
    if not args.rect:
        S["mm_per_m"] = shared_hex_scale(files, S)
        # the tile that can stretch least sets the height stretch for all of them
        kzs = {hike_name(f): build(f, None, dict(S, measure_only=True)) for f in files}
        worst = min(kzs, key=kzs.get)
        S["kz"] = min(kzs[worst], S["max_stretch"] * S["mm_per_m"])
        limit = worst if S["kz"] == kzs[worst] else "--max-stretch"
        print(f"Height stretch {S['kz'] / S['mm_per_m']:.2f}x (set by {limit})")
    for f in files:
        build(f, args.out, S)
