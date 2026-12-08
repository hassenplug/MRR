"""
Splits TwitchBuild/Twitch.stl into separate printable parts, all at final print size (--scale, default 2.6 = the scale
in 3mf/Twitch.3mf). Print the STLs at 100%: the tread's print-in-place gaps and the peg fits are absolute millimetres.

  Twitch_body.stl      robot without base and treads, flat bottom on the bed; 2 sockets in the bottom, 2 rectangular sockets in each side wall
  Twitch_base.stl      pedestal with 2 pegs that locate the body, and a trench along each side so the treads never touch it
  Twitch_tread.stl     one tread unit (print two): the "Tread Fidget Toy" scaled to fit Twitch, print-in-place,
                       with 2 rectangular pegs on its top face (printed up); that face is mounted against the body
  Twitch_assembly.3mf  everything in its assembled position (preview / one-step import)
  twitch_split_report.json, and PNG previews with --preview

Usage:
    python py_files/twitch_split.py                       # defaults
    python py_files/twitch_split.py --scale 3.0           # larger robot -> larger treads
    python py_files/twitch_split.py --tread-drop 0.5      # treads hang 0.5 mm below the body (default 1.5); 0 = flush, no trenches, treads rest on the base
    python py_files/twitch_split.py --preview             # also write preview PNGs (needs matplotlib)
    python py_files/twitch_split.py --three-hub --preview # 5.77x robot, tread with one big and two small hubs -> TwitchBuild/ThreeHub
    python py_files/twitch_split.py --three-hub --track-width original --preview   # same, tracks as wide as the original ones -> TwitchBuild/ThreeHub_wide
    python py_files/twitch_split.py --three-hub --track-width original --hub-decor --preview   # same, with a rim groove, spokes and lug nuts cut into the hubs' outer faces

Requires: numpy, trimesh, networkx, manifold3d   (pip install manifold3d)
"""

import argparse
import io
import json
import pickle
import time
from pathlib import Path

import manifold3d as m3
import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "TwitchBuild"
TWITCH_STL = BUILD / "Twitch.stl"
TOY_STL = BUILD / "Tread Fidget Toy Redesign v18.stl.stl"

# ---- Twitch.stl geometry, source coordinates (mm) -------------------------------------------------
CX = -58.07           # x centre of the base (bounding-box centre)
SUPER_DX = -0.40      # the tower/treads are mirror-symmetric about CX + SUPER_DX, not CX (fitted by mirroring)
XC = CX + SUPER_DX
SPLIT_Z = 3.46        # base/body split plane, and the bottom of the tread cut. Not 3.5: the left belt's underside is a terraced,
                      # almost flat surface at z 3.4856-3.4936, and a plane through it leaves non-manifold slivers (3.49-3.52
                      # fail, 3.44-3.48 are clean for both halves; scanned 3.40-3.62)
WALL_U = 2.3          # new side wall of the body, measured from XC: the tower's own side face (about 5.5-6.9 mm at print scale).
                      # Everything outside it, down to the split plane, is old tread housing and is cut away. The old tread's inner
                      # wall was at 4.6 (TREAD_INNER_AX in twitch_to_3mf.py), but a 5 mm roof/deck strip beside the tower belonged to it
ORIG_TRACK_OUTER = 7.9 # outer face of the original tracks, measured from XC (side faces at 7.7 .. 7.9, nothing beyond 8.0)
WEDGE_Y = 12.2        # the old visible tread started here; the new treads' front end is placed WEDGE_GAP behind it
TREAD_FRONT_Y = 10.5  # the cut starts here: from this y back, everything outside the side wall is old tread housing
OLD_TREAD_REAR_Y = 25.3
CUT_OVERLAP = 0.3     # tread cutters start this far below the split plane, inside the region the body cut removes anyway; a cutter
                      # whose bottom is coplanar with that cut leaves a zero-thickness sheet over each tread zone
CUT_TOP_Z = 10.0      # above the belt's highest point (8.96) and below the cables (>= 10.2)
CUT_REACH = 14.0      # cutters reach well past the base edge
CUT_REAR_Y = 30.0
BOX_REACH = 100.0     # half-size of the boxes that remove everything above or below the split plane

# ---- Fidget toy ("Tread Fidget Toy Redesign v18") ---------------------------------------------------
TOY_CLEARANCE = 0.25  # designed print-in-place gap of the original toy (measured: 0.242 .. 0.260 mm)
TOY_LENGTH = 75.555   # mm, loop length of the original toy

# ---- installation, print-scale mm --------------------------------------------------------------------
# Sizes below are for the 2.6x robot. size_to_scale() multiplies the ones in SIZED by scale / 2.6; clearances and gaps stay absolute.
STANDOFF = 0.5        # gap between the body's side wall and the tread's inner face (links and sprockets)
TPEG_X = 4.0          # the tread's two rectangular pegs: size along the tread ...
TPEG_Y = 3.0          # ... and across the frame
TPEG_CY = -0.8        # pegs sit this far below the frame's centre line (toy y): the body's solid wall is lower toward the rear
TPEG_LEN = 3.0        # height above the tread's top face as printed (that face is the one against the body)
TPEG_TIP = 0.5        # chamfer on the tip
TPEG_EMBED = 0.6      # root reaches this far into the frame (past the floor of the shallow grooves in its top face)
TPEG_CLEARANCE = 0.15 # per side, peg to body socket; a press-fit guess, not test-printed
TSOCKET_DEPTH = TPEG_LEN - STANDOFF   # the pegs bottom out in their sockets, which is what sets the standoff
TPEG_WALL = 1.0       # solid body material required around each socket
TREAD_DROP = 1.5      # the loop hangs this far below the body's flat bottom, so the detached robot rolls on its treads
WEDGE_GAP = 0.4       # the loop's front end sits this far behind WEDGE_Y
WELL_MARGIN = 0.3     # clearance between the treads and the trench cut for them in the base
PEG_R = 2.5           # locating pegs on the base ...
PEG_H = 4.0
PEG_TIP = 0.8         # ... with a chamfered tip
PEG_CLEARANCE = 0.25  # radial gap peg-to-socket; borrowed from the toy's print-in-place gap, not test-printed for this fit
SOCKET_DEPTH = 5.0    # blind sockets in the body's bottom (1 mm deeper than the pegs are tall)
PEG_WALL = 2.0        # solid material required around each socket
PEG_EMBED = 0.2       # native mm the peg root reaches into the base


SIZED = ("PEG_R", "PEG_H", "PEG_TIP", "SOCKET_DEPTH", "PEG_WALL", "TPEG_X", "TPEG_Y", "TPEG_CY", "TPEG_LEN", "TPEG_TIP",
         "TPEG_EMBED", "TPEG_WALL", "TREAD_DROP")


def size_to_scale(scale, base_scale=2.6):
    k = scale / base_scale
    for name in SIZED:
        globals()[name] *= k
    globals()["TSOCKET_DEPTH"] = TPEG_LEN - STANDOFF


def load_toy(path=TOY_STL):
    """Split the toy mesh into frame, 2 sprockets and 17 links (links ordered around the loop)."""
    parts = sorted(trimesh.load(path).split(only_watertight=False), key=lambda c: -len(c.faces))
    frame, sprockets, links = parts[0], parts[1:3], parts[3:]
    ctr = frame.bounds.mean(0)
    order = np.argsort([np.arctan2(l.bounds.mean(0)[1] - ctr[1], l.bounds.mean(0)[0] - ctr[0]) for l in links])
    sprockets = sorted(sprockets, key=lambda s: s.bounds.mean(0)[0])
    return frame, sprockets, [links[i] for i in order]


def to_manifold(mesh):
    return m3.Manifold(m3.Mesh(vert_properties=np.asarray(mesh.vertices, np.float32),
                               tri_verts=np.asarray(mesh.faces, np.uint32)))


def from_manifold(man):
    mm = man.to_mesh64()
    return trimesh.Trimesh(np.asarray(mm.vert_properties)[:, :3], np.asarray(mm.tri_verts), process=False)


def box_solid(lo, hi):
    lo, hi = np.asarray(lo, float), np.asarray(hi, float)
    return m3.Manifold.cube(list(hi - lo), center=False).translate(list(lo))


def erosion_ball(delta, segments=8):
    """Polyhedral ball whose inscribed radius is exactly delta, so every surface moves in by >= delta."""
    b = from_manifold(m3.Manifold.sphere(1.0, segments))
    inradius = np.min(np.einsum("ij,ij->i", b.face_normals, b.triangles[:, 0]))
    return m3.Manifold.sphere(delta / inradius, segments)


def prepare_toy(scale, clearance, ball_segments=8, cache=None):
    """Scale the toy uniformly, then shrink every moving part inward so the print-in-place gaps are
    `clearance` again (a plain scale-down would also scale the 0.25 mm gaps down to nothing).

    Returns (parts, delta). parts = [(name, mesh)], in the toy's own frame:
    origin at the frame's centre, +x along the tread, +y up the loop, +z = width (z=0 is the printed face).
    """
    delta = max(0.0, (clearance - TOY_CLEARANCE * scale) / 2.0)
    key = Path(cache) / f"toy_s{scale:.4f}_c{clearance:.4f}.pkl" if cache else None
    if key and key.exists():
        return [(n, trimesh.Trimesh(v, f, process=False)) for n, v, f in pickle.loads(key.read_bytes())], delta

    frame, sprockets, links = load_toy()
    c = frame.bounds.mean(0)
    anchor = np.array([c[0], c[1], 0.0])
    ball = erosion_ball(delta, ball_segments) if delta > 0 else None

    def prep(mesh):
        mesh = mesh.copy()
        mesh.vertices = (mesh.vertices - anchor) * scale
        return mesh if ball is None else from_manifold(to_manifold(mesh).minkowski_difference(ball))

    named = [("frame", frame), ("sprocket_a", sprockets[0]), ("sprocket_b", sprockets[1])]
    named += [(f"link_{i:02d}", l) for i, l in enumerate(links)]
    parts = [(n, prep(m)) for n, m in named]
    if key:
        key.parent.mkdir(parents=True, exist_ok=True)
        key.write_bytes(pickle.dumps([(n, m.vertices, m.faces) for n, m in parts]))
    return parts, delta


def toy_gaps(parts, search=1.0):
    """Minimum surface-to-surface gaps between moving parts (exact, via Manifold)."""
    mans = {n: to_manifold(m) for n, m in parts}
    frame = mans["frame"]
    spr = [mans[n] for n, _ in parts if n.startswith("sprocket")]
    links = [mans[n] for n, _ in parts if n.startswith("link_")]
    return {
        "frame-sprocket": min(frame.min_gap(s, search) for s in spr),
        "sprocket-link": min(s.min_gap(l, search) for s in spr for l in links),
        "link-link": min(links[i].min_gap(links[(i + 1) % len(links)], search) for i in range(len(links))),
        "frame-link": min(frame.min_gap(l, search) for l in links),
    }


def tread_peg(cx, cy, top_z):
    """Rectangular peg on the frame's top face, in the toy frame (print mm): chamfered tip, root embedded in the frame."""
    x0, x1, y0, y1 = cx - TPEG_X / 2, cx + TPEG_X / 2, cy - TPEG_Y / 2, cy + TPEG_Y / 2
    z_tip, t = top_z + TPEG_LEN, TPEG_TIP
    root = box_solid([x0, y0, top_z - TPEG_EMBED], [x1, y1, z_tip - t])
    nose = (box_solid([x0, y0, z_tip - t], [x1, y1, z_tip - t + 0.01])
            + box_solid([x0 + t, y0 + t, z_tip - 0.01], [x1 - t, y1 - t, z_tip])).hull()
    return root + nose


def patched_boolean(mesh, steps, eps=1e-3):
    """Apply [('sub'|'add', solid), ...] to `mesh`, editing only the triangles those solids touch.

    A plain boolean also 'cleans' the source mesh everywhere (its needle-thin slivers become non-manifold
    pinch edges and stray shells). Here the untouched source triangles are kept bit-exact; the boolean's
    output is used only for source triangles that overlap a solid, plus the new cap/pad faces.
    """
    V = np.asarray(mesh.vertices, np.float32)
    F = np.asarray(mesh.faces, np.uint32)
    n_faces = len(F)
    result = m3.Manifold(m3.Mesh(vert_properties=V, tri_verts=F, face_id=np.arange(n_faces, dtype=np.uint32)))
    affected = np.zeros(n_faces, bool)
    tmin, tmax = mesh.triangles.min(1), mesh.triangles.max(1)
    for op, solid in steps:
        result = result - solid if op == "sub" else result + solid
        bb = solid.bounding_box()
        affected |= np.all((tmax >= np.asarray(bb[:3]) - eps) & (tmin <= np.asarray(bb[3:]) + eps), axis=1)
    out = result.to_mesh64()
    ov, ot, fid = np.asarray(out.vert_properties)[:, :3], np.asarray(out.tri_verts), np.asarray(out.face_id)
    runs = np.asarray(out.run_index) // 3
    src = [(a, b) for a, b in zip(runs[:-1], runs[1:]) if b > a]
    a, b = max(src, key=lambda r: fid[r[0]:r[1]].max())  # the run that carries the source mesh's face ids
    take = np.ones(len(ot), bool)
    take[a:b] = affected[fid[a:b]]
    verts = np.vstack([mesh.vertices, ov])
    faces = np.vstack([mesh.faces[~affected], ot[take] + len(mesh.vertices)])
    patched = trimesh.Trimesh(verts, faces, process=False)
    patched.merge_vertices()
    patched.remove_unreferenced_vertices()
    return patched


def drop_debris(mesh, max_faces=100, max_area_fraction=1e-4):
    """STL stores float32, which collapses the needle-thin triangles Manifold leaves behind into zero-area facets that
    reload as hundreds of 1-3 face 'shells'. Round the same way, drop those fragments, and refuse if they carried
    a noticeable share of the surface.

    Returns (mesh, fragments dropped, their total area in mm2).
    """
    rounded = trimesh.Trimesh(np.asarray(mesh.vertices).astype(np.float32).astype(np.float64), mesh.faces, process=True)
    shells = rounded.split(only_watertight=False)
    junk = [s for s in shells if len(s.faces) <= max_faces]
    area = float(sum(s.area for s in junk))
    if area > max_area_fraction * rounded.area:
        raise RuntimeError(f"{len(junk)} tiny shells carry {area:.4f} mm2 of surface, too much to discard as debris")
    return trimesh.util.concatenate([s for s in shells if len(s.faces) > max_faces]), len(junk), area


def mesh_report(mesh):
    _, cnt = np.unique(mesh.edges_sorted, axis=0, return_counts=True)
    return dict(faces=len(mesh.faces), shells=len(mesh.split(only_watertight=False)), watertight=bool(mesh.is_watertight),
                open_edges=int((cnt == 1).sum()), nonmanifold_edges=int((cnt > 2).sum()), volume_mm3=round(float(mesh.volume), 1))


def peg_solid(xy, scale):
    """Peg on the base, source mm. Built from the split plane upward; the root reaches PEG_EMBED into the base."""
    r, h, tip = PEG_R / scale, PEG_H / scale, PEG_TIP / scale
    root = m3.Manifold.cylinder(h - tip + PEG_EMBED + 0.05, r, r, 48).translate([xy[0], xy[1], SPLIT_Z - PEG_EMBED])
    nose = m3.Manifold.cylinder(tip, r, r - tip, 48).translate([xy[0], xy[1], SPLIT_Z + h - tip])
    return root + nose


def socket_solid(xy, scale, clearance):
    """Blind hole in the body's bottom, source mm. Starts below the split plane so it opens cleanly through the bottom face."""
    r = (PEG_R + clearance) / scale
    return m3.Manifold.cylinder(SOCKET_DEPTH / scale + 0.1, r, r, 48).translate([xy[0], xy[1], SPLIT_Z - 0.1])


def choose_pegs(body, base, scale, clearance):
    """Two peg positions on the centreline, as far apart as solid material allows (source mm).

    A position is usable when a disc of socket radius + wall fits inside both the body's footprint just above the split
    plane and the base's top just below it, and the socket plus wall stays inside solid body.
    """
    r = (PEG_R + clearance + PEG_WALL) / scale
    h = (SOCKET_DEPTH + PEG_WALL) / scale
    footprint = body.slice(SPLIT_Z + 0.2) ^ base.slice(SPLIT_Z - 0.2)
    _, y_lo, _, y_hi = footprint.bounds()
    usable = []
    for y in np.arange(y_lo, y_hi, 0.25):
        if (m3.CrossSection.circle(r, 32).translate((XC, y)) - footprint).area() > 1e-6:
            continue
        keepout = m3.Manifold.cylinder(h, r, r, 32).translate([XC, y, SPLIT_Z + 0.01])
        if (keepout - body).volume() > 1e-6:
            continue
        usable.append(float(y))
    if len(usable) < 2 or usable[-1] - usable[0] < 8.0 / scale:
        raise RuntimeError("no room for two locating pegs on the body's footprint")
    return [(XC, usable[0]), (XC, usable[-1])]


def write_previews(out_dir, base, body, treads, tread_print):
    """Flat-shaded orthographic PNGs (painter's algorithm), good enough to check fit by eye."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import PolyCollection

    def draw(ax, meshes, colors, azim, elev, title):
        a, e = np.radians(azim), np.radians(elev)
        d = np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)])
        up = np.array([0, 0, 1.0]) if abs(d[2]) < 0.999 else np.array([0, 1.0, 0])
        right = np.cross(up, d)
        right /= np.linalg.norm(right)
        up = np.cross(d, right)
        polys, cols, depth = [], [], []
        for m, c in zip(meshes, colors):
            v = np.asarray(m.vertices)
            sx, sy, sz = v @ right, v @ up, v @ d
            facing = m.face_normals @ d
            keep = facing > -0.05
            shade = np.clip(np.clip(facing, 0, 1) * 0.65 + 0.3 + 0.1 * np.clip(m.face_normals @ up, 0, 1), 0, 1)
            polys.append(np.stack([sx[m.faces], sy[m.faces]], -1)[keep])
            depth.append(sz[m.faces].mean(1)[keep])
            cols.append(np.clip(np.array(c)[None] * shade[keep, None], 0, 1))
        P, D, C = np.concatenate(polys), np.concatenate(depth), np.concatenate(cols)
        order = np.argsort(D)
        ax.add_collection(PolyCollection(P[order], facecolors=C[order], edgecolors=C[order], linewidths=0.15))
        ax.set_xlim(P[..., 0].min(), P[..., 0].max())
        ax.set_ylim(P[..., 1].min(), P[..., 1].max())
        ax.set_aspect("equal")
        ax.set_title(title, fontsize=9)
        ax.axis("off")

    def sheet(path, panels):
        fig, axes = plt.subplots(1, len(panels), figsize=(5 * len(panels), 5), squeeze=False)
        for ax, panel in zip(axes[0], panels):
            draw(ax, *panel)
        fig.tight_layout()
        fig.savefig(path, dpi=110)
        plt.close(fig)

    tan, grey, black = (0.82, 0.71, 0.55), (0.55, 0.6, 0.68), (0.25, 0.25, 0.3)
    whole, colors = [base, body] + treads, [grey, tan, black, black]
    sheet(out_dir / "Twitch_assembly_preview.png", [(whole, colors, -60, 25, "front-right"), (whole, colors, -90, 90, "top (front at bottom)"),
                                                    (whole, colors, 0, 0, "right side (front at left)"), (whole, colors, -90, 0, "front")])
    sheet(out_dir / "Twitch_parts_preview.png", [([base], [grey], -35, 40, "base: pegs and a trench each side"),
                                                 ([body], [tan], -35, -50, "body from below: sockets"),
                                                 ([tread_print], [black], -60, 35, "tread (print two), print orientation")])


def build(scale, tread_scale, clearance, tread_drop, peg_clearance, tread_peg_clearance, out_dir, cache=None, preview=False, log=print,
          tread_parts=None, tread_info=None):
    t0 = time.time()
    twitch = trimesh.load(TWITCH_STL)
    src = to_manifold(twitch)
    origin = np.array([XC, (twitch.bounds[0][1] + twitch.bounds[1][1]) / 2, twitch.bounds[0][2]])
    y0, z0 = origin[1], origin[2]
    report = dict(print_scale=scale, tread_scale=tread_scale, tread_drop_mm=tread_drop, peg_clearance_mm=peg_clearance)
    if tread_info:
        report["tread_design"] = tread_info

    def src_units(solid):             # assembled print frame -> source mm
        return solid.scale([1 / scale] * 3).translate(list(origin))

    def print_frame(solid):           # source mm -> assembled print frame
        return solid.translate(list(-origin)).scale([scale] * 3)

    def to_print(mesh):
        return trimesh.Trimesh((np.asarray(mesh.vertices) - origin) * scale, mesh.faces, process=False)

    # ---- tread unit -------------------------------------------------------------------------------
    if tread_parts is None:
        parts, delta = prepare_toy(tread_scale, clearance, cache=cache)
        log(f"tread: toy scale {tread_scale:.3f}; its {TOY_CLEARANCE} mm gaps shrink to {TOY_CLEARANCE * tread_scale:.3f} mm, "
            f"so every moving part is offset inward {delta:.3f} mm to restore {clearance} mm  ({time.time() - t0:.0f}s)")
    else:                                   # a ready-made tread in the toy's frame (twitch_tread3: three hubs, toy links)
        parts = tread_parts
        log(f"tread: supplied by the caller, {sum(n.startswith('link') for n, _ in parts)} links, "
            f"{sum(n.startswith('sprocket') for n, _ in parts)} sprockets  ({time.time() - t0:.0f}s)")
    gaps = toy_gaps(parts)
    log("tread gaps (mm): " + ", ".join(f"{k} {v:.3f}" for k, v in gaps.items()))
    report["tread_gaps_mm"] = {k: round(v, 3) for k, v in gaps.items()}
    parts0 = parts
    allv = np.vstack([m.vertices for _, m in parts0])
    lo, hi = allv.min(0), allv.max(0)
    frame = dict(parts0)["frame"]
    foot_z, top_z = frame.vertices[:, 2].min(), frame.vertices[:, 2].max()
    height = top_z - foot_z

    # toy frame -> assembled print frame (right-hand side, outward = +x). The tread is mounted with its top face as printed
    # (the one that carries the pegs) against the body: toy z -> -x, toy x -> -y, toy y -> z (a proper rotation)
    z_split = scale * (SPLIT_Z - z0)
    wall_x = scale * WALL_U
    y_front = scale * (WEDGE_Y - y0) + WEDGE_GAP
    if tread_parts is not None:             # a tread of another length keeps the old tread's centre, where the body is solid enough for the sockets
        y_front -= ((hi[0] - lo[0]) - TOY_LENGTH * tread_scale) / 2
    z_bottom = z_split - tread_drop
    y_pivot = y_front + (hi[0] - lo[0]) / 2          # left tread = right tread turned 180 deg about this vertical axis

    def place_xyz(v, side):
        v = np.asarray(v, float)
        p = np.column_stack([wall_x + STANDOFF + (top_z - v[:, 2]), y_front + (hi[0] - v[:, 0]), z_bottom + (v[:, 1] - lo[1])])
        if side < 0:
            p[:, 0], p[:, 1] = -p[:, 0], 2 * y_pivot - p[:, 1]
        return p

    def place(mesh, side):
        return trimesh.Trimesh(place_xyz(mesh.vertices, side), mesh.faces.copy(), process=False)

    # ---- what to remove: old treads, everything below the split plane (body) or above it (base) ----
    def x_span(side, a, b):
        return sorted([side * a, side * b])

    cutters = []
    for side in (+1, -1):
        a, b = sorted([XC + side * WALL_U, XC + side * CUT_REACH])
        cutters.append(box_solid([a, TREAD_FRONT_Y, SPLIT_Z - CUT_OVERLAP], [b, CUT_REAR_Y, CUT_TOP_Z]))
    lower = box_solid([XC - BOX_REACH, -BOX_REACH, -BOX_REACH], [XC + BOX_REACH, BOX_REACH, SPLIT_Z])
    upper = box_solid([XC - BOX_REACH, -BOX_REACH, SPLIT_Z], [XC + BOX_REACH, BOX_REACH, BOX_REACH])
    body_solid = src
    for c in cutters + [lower]:
        body_solid = body_solid - c
    base_solid = src - upper

    # ---- rectangular pegs on the tread's frame, sockets in the body's side walls -----------------------------
    def pocket(side, cx, depth, grow, out):
        """Box in the body's side wall for the peg at toy-frame x = cx, assembled frame; `out` reaches past the wall."""
        _, yc, zc = place_xyz([[cx, TPEG_CY, top_z]], side)[0]
        hy, hz = TPEG_X / 2 + grow, TPEG_Y / 2 + grow
        a_, b_ = x_span(side, wall_x - depth, wall_x + out)
        return box_solid([a_, yc - hy, zc - hz], [b_, yc + hy, zc + hz])

    top_cs = to_manifold(frame).slice(top_z - TPEG_EMBED)       # solid frame under the top face's shallow grooves: what the pegs can stand on
    top_x = top_cs.bounds()[2]
    # A tread of another length may need to sit a little further forward for the body to be solid behind both rear sockets.
    y_front_centred = y_front
    for shift in ([0.0] if tread_parts is None else np.arange(0.0, 12.01, 0.5)):
        y_front = y_front_centred - shift
        y_pivot = y_front + (hi[0] - lo[0]) / 2
        xp, why = None, dict(frame=0, body=0)
        for cand in np.arange(top_x - TPEG_X / 2 - 0.2, 3.0, -0.25):
            rect = m3.CrossSection.square([TPEG_X + 0.4, TPEG_Y + 0.4], True)
            if any((rect.translate((sx * cand, TPEG_CY)) - top_cs).area() > 0.01 for sx in (-1, 1)):
                why["frame"] += 1
                continue
            keep = [src_units(pocket(side, sx * cand, TSOCKET_DEPTH + TPEG_WALL, tread_peg_clearance + TPEG_WALL, -0.01))
                    for side in (+1, -1) for sx in (-1, 1)]
            if all((k - body_solid).volume() < 1e-6 for k in keep):
                xp = float(cand)
                break
            why["body"] += 1
        if xp is not None and xp >= 4.0:
            break
    if shift:
        log(f"tread moved {shift:g} mm forward of the old tread's centre so the body is solid behind the rear sockets")
        report["tread_shift_forward_mm"] = float(shift)
    if xp is None or xp < 4.0:
        raise RuntimeError(f"no room for two tread pegs (positions rejected: {why['frame']} not on the frame's top face, "
                           f"{why['body']} not enough solid body around the sockets)")
    pegs_toy = [tread_peg(sx * xp, TPEG_CY, top_z) for sx in (-1, 1)]
    frame_man = to_manifold(frame)
    for pg in pegs_toy:
        frame_man = frame_man + pg
    if frame_man.is_empty() or frame_man.status() != m3.Error.NoError:
        raise RuntimeError("frame with pegs is not a valid solid")
    parts = [(n, from_manifold(frame_man) if n == "frame" else m) for n, m in parts0]
    gaps = toy_gaps(parts)
    report["tread_gaps_mm"] = {k: round(v, 3) for k, v in gaps.items()}
    log("tread gaps with pegs (mm): " + ", ".join(f"{k} {v:.3f}" for k, v in gaps.items()))
    report["tread_size_mm"] = [round(float(v), 1) for v in (hi - lo)[[0, 1]]] + [round(float(height), 1)]
    report["tread_pegs"] = dict(size_mm=[TPEG_X, TPEG_Y], length_mm=TPEG_LEN, centres_toy_x_mm=[-round(xp, 2), round(xp, 2)],
                                socket_depth_mm=TSOCKET_DEPTH, clearance_mm=tread_peg_clearance)
    log(f"tread pegs {TPEG_X:g} x {TPEG_Y:g} x {TPEG_LEN:g} mm at +-{xp:.2f} mm from the tread's centre, "
        f"{TSOCKET_DEPTH:g} mm deep sockets with {tread_peg_clearance:g} mm clearance per side")
    tread_sockets = [src_units(pocket(side, sx * xp, TSOCKET_DEPTH, tread_peg_clearance, 0.1)) for side in (+1, -1) for sx in (-1, 1)]

    placed = {side: [(n, place(m, side)) for n, m in parts] for side in (+1, -1)}
    shift = np.array([-lo[0], -lo[1], -foot_z])      # print orientation: foot face flat on the bed, pegs on top
    tread_print, n_tread, a_tread = drop_debris(
        trimesh.util.concatenate([trimesh.Trimesh(m.vertices + shift, m.faces, process=False) for _, m in parts]))
    if not tread_print.is_watertight:
        # Sprockets and frame built from unions (twitch_tread3) leave needle triangles that float32 collapses; the STL reader
        # folds them away, so use the mesh a slicer will see rather than the in-memory one.
        tread_print = trimesh.load(io.BytesIO(tread_print.export(file_type="stl")), file_type="stl")
        if not tread_print.is_watertight:
            raise RuntimeError("tread is not watertight after the STL round trip")

    # ---- locating pegs (base) and sockets (body) -------------------------------------------------------
    peg_xy = choose_pegs(body_solid, base_solid, scale, peg_clearance)
    pegs = [peg_solid(xy, scale) for xy in peg_xy]
    sockets = [socket_solid(xy, scale, peg_clearance) for xy in peg_xy]
    report["pegs_y_mm"] = [round(float(scale * (xy[1] - y0)), 1) for xy in peg_xy]
    log(f"pegs on the centreline at y = {report['pegs_y_mm'][0]} and {report['pegs_y_mm'][1]} mm "
        f"(d{2 * PEG_R:g} x {PEG_H:g} mm into d{2 * (PEG_R + peg_clearance):g} x {SOCKET_DEPTH:g} mm sockets)")

    # ---- a trench in the base along each tread, so they never touch it -----------------------------------
    wells = []
    if tread_drop > 0:
        for side in (+1, -1):
            pts = np.vstack([place_xyz(m.vertices, side) for _, m in parts0])     # without the pegs, which go into the body
            w_lo, w_hi = pts.min(0) - WELL_MARGIN, pts.max(0) + WELL_MARGIN
            w_hi[2] = z_split + 1.0                  # open at the top of the base
            wells.append(src_units(box_solid(w_lo, w_hi)))

    body_src = patched_boolean(twitch, [("sub", c) for c in cutters] + [("sub", lower)] + [("sub", s) for s in sockets]
                               + [("sub", t) for t in tread_sockets])
    base_src = patched_boolean(twitch, [("sub", upper)] + [("sub", w) for w in wells] + [("add", p) for p in pegs])
    body_asm, base_asm = to_print(body_src), to_print(base_src)
    log(f"body and base cut  ({time.time() - t0:.0f}s)")

    def sheets_on_split_plane(mesh, facing):
        """Area of faces lying exactly on the split plane that face the wrong way: the body's bottom face looks down and the
        base's top looks up, so anything facing the other way there is a zero-thickness sheet."""
        on = np.all(np.abs(np.asarray(mesh.triangles)[:, :, 2] - z_split) < 1e-3, axis=1)
        wrong = on & (mesh.face_normals[:, 2] * facing < -0.5)
        return float(mesh.area_faces[wrong].sum())

    sheet_area = dict(body=sheets_on_split_plane(body_asm, -1), base=sheets_on_split_plane(base_asm, +1))
    report["zero_thickness_sheet_area_mm2"] = {k: round(v, 4) for k, v in sheet_area.items()}
    if max(sheet_area.values()) > 0.1:      # the real thing was ~73 mm2; a few thousandths is source-mesh noise
        raise RuntimeError(f"zero-thickness sheets on the split plane: {sheet_area} mm2")

    # ---- checks: nothing overlaps, how close do things come ---------------------------------------------
    # an invalid mesh becomes an EMPTY Manifold and every check then "passes" (overlap 0, gap = search length)
    def valid_solid(mesh, name):
        if not mesh.is_watertight:
            mesh = drop_debris(mesh)[0]          # the exported file drops the same needle fragments
        if not mesh.is_watertight:
            log(f"WARNING: {name} is not watertight; skipping its checks")
            return None
        man = to_manifold(mesh)
        if man.is_empty() or man.status() != m3.Error.NoError:
            raise RuntimeError(f"{name} is not a valid solid for Manifold ({man.status()}); its checks would be meaningless")
        return man

    body_man, base_man = valid_solid(body_asm, "body"), valid_solid(base_asm, "base")
    search = 3.0
    tread_mans = [(n, to_manifold(m)) for side in (+1, -1) for n, m in placed[side]]
    if any(man.is_empty() for _, man in tread_mans):
        raise RuntimeError("a tread part is not a valid solid")

    def tread_clearance(other, skip_frame):
        worst, closest = 0.0, {}
        for n, man in tread_mans:
            worst = max(worst, (other ^ man).volume())
            closest[n] = min(closest.get(n, search), other.min_gap(man, search))
        moving = {n: g for n, g in closest.items() if not (skip_frame and n == "frame")}
        which = min(moving, key=moving.get)
        return dict(overlap_mm3=round(float(worst), 5), closest_mm=round(moving[which], 3), part=which,
                    frame_mm=round(closest["frame"], 3), search_limit=search)

    if body_man is not None:
        report["treads_vs_body"] = tread_clearance(body_man, skip_frame=True)     # frame_mm then reports the tread pegs in their sockets
        log("treads vs body: " + json.dumps(report["treads_vs_body"]))
    if base_man is not None:
        report["treads_vs_base"] = tread_clearance(base_man, skip_frame=False)
        log("treads vs base: " + json.dumps(report["treads_vs_base"]))
    if body_man is not None and base_man is not None:
        pegs_print = [print_frame(p) for p in pegs]
        report["body_vs_base"] = dict(overlap_mm3=round(float((body_man ^ base_man).volume()), 5),
                                      contact_gap_mm=round(body_man.min_gap(base_man, 0.5), 3),
                                      peg_to_socket_mm=round(min(body_man.min_gap(p, 1.0) for p in pegs_print), 3),
                                      peg_overlap_mm3=round(float(sum((body_man ^ p).volume() for p in pegs_print)), 5))
        log("body vs base (assembled): " + json.dumps(report["body_vs_base"]))
    report["tread_below_body_mm"] = round(float(z_split - min(m.vertices[:, 2].min() for _, m in placed[+1])), 2)

    # ---- write -------------------------------------------------------------------------------------
    out_dir.mkdir(parents=True, exist_ok=True)
    body_print, n_body, _ = drop_debris(trimesh.Trimesh(body_asm.vertices + [0, 0, -z_split], body_asm.faces, process=False))
    base_print, n_base, _ = drop_debris(base_asm)
    report["body"], report["base"] = mesh_report(body_print), mesh_report(base_print)
    report["tread"] = mesh_report(tread_print)
    report["zero_area_fragments_dropped"] = dict(body=n_body, base=n_base, tread=n_tread, tread_area_mm2=round(a_tread, 5))
    for name in ("body", "base", "tread"):
        log(f"{name} file: {report[name]}")
    body_print.export(out_dir / "Twitch_body.stl")
    base_print.export(out_dir / "Twitch_base.stl")
    tread_print.export(out_dir / "Twitch_tread.stl")

    # The 3MF carries the exact meshes of the STLs plus a pose each. Rounding the treads to float32 again at their
    # assembled coordinates collapses different needle triangles than in the print frame, and that opened one shell.
    def tread_pose(side):
        pose = np.eye(4)
        pose[:3, :3] = [[0, 0, -side], [-side, 0, 0], [0, 1, 0]]
        pose[:3, 3] = [side * (wall_x + STANDOFF + height), y_front + (hi[0] - lo[0]) if side > 0 else y_front, z_bottom]
        return pose

    scene = trimesh.Scene()
    scene.add_geometry(body_print.copy(), node_name="Twitch_body", geom_name="Twitch_body",
                       transform=trimesh.transformations.translation_matrix([0, 0, z_split]))
    scene.add_geometry(base_print.copy(), node_name="Twitch_base", geom_name="Twitch_base")
    treads = []
    for side, label in ((+1, "R"), (-1, "L")):
        scene.add_geometry(tread_print.copy(), node_name=f"Twitch_tread_{label}", geom_name=f"Twitch_tread_{label}",
                           transform=tread_pose(side))
        treads.append(tread_print.copy().apply_transform(tread_pose(side)))
        want = np.vstack([m.vertices for _, m in placed[side]])
        if np.abs(treads[-1].bounds - np.array([want.min(0), want.max(0)])).max() > 1e-3:
            raise RuntimeError(f"tread pose {label} does not reproduce the placement used for the fit checks")
    scene.export(out_dir / "Twitch_assembly.3mf")
    report["assembled_size_mm"] = [round(float(v), 1) for v in trimesh.util.concatenate([base_asm, body_asm] + treads).extents]
    report["files"] = ["Twitch_body.stl", "Twitch_base.stl", "Twitch_tread.stl", "Twitch_assembly.3mf"]
    if preview:
        write_previews(out_dir, base_asm, body_asm, treads, tread_print)
        report["files"] += ["Twitch_assembly_preview.png", "Twitch_parts_preview.png"]
    (out_dir / "twitch_split_report.json").write_text(json.dumps(report, indent=2))
    log(f"wrote {', '.join(report['files'])} to {out_dir}  ({time.time() - t0:.0f}s)")
    return report


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--scale", type=float, help="print scale of Twitch (default 2.6, as in 3mf/Twitch.3mf; 5.77 with --three-hub)")
    ap.add_argument("--three-hub", action="store_true",
                    help="tread with one big and two small hubs, built from the toy's own links (twitch_tread3.py); the tread is not scaled")
    ap.add_argument("--big-teeth", type=int, default=10,
                    help="with --three-hub: teeth of the middle hub. 10 (default) touches the ground and is as tall as the old raised hub; "
                         "9 keeps the toy's own sprocket, raised clear of the ground (earlier variant, output in TwitchBuild/ThreeHub_raised)")
    ap.add_argument("--links", type=int, help="with --three-hub: links per tread (default 18, which fixes the hub spacing)")
    ap.add_argument("--track-width", help="with --three-hub: width of each tread in mm, plate side against the body, the rest outward. "
                                          "'original' (output in TwitchBuild/ThreeHub_wide) widens it to the original track's outer face; the toy's links are "
                                          "stretched to fit (twitch_tread3.stretch_mesh). Default 20, the toy's width")
    ap.add_argument("--hub-decor", action="store_true",
                    help="with --three-hub: cut a rim groove, a centre cap, spoke slots and hexagonal lug-nut pockets (0.6 mm deep) into the outer face of each "
                         "stationary hub post. Nothing else changes: the moving parts and the way the frame holds them are as without it")
    ap.add_argument("--tread-scale", type=float, help="toy scale; default: derived from --scale so the tread is as long as the old one")
    ap.add_argument("--clearance", type=float, default=TOY_CLEARANCE, help="print-in-place gap to restore in the tread (mm)")
    ap.add_argument("--tread-drop", type=float, help="mm the treads hang below the body's flat bottom (default 1.5 at 2.6x, scaled with --scale; 0 = flush, no trenches: the treads then rest on the base)")
    ap.add_argument("--peg-clearance", type=float, default=PEG_CLEARANCE, help="radial gap between base pegs and body sockets (mm)")
    ap.add_argument("--tread-peg-clearance", type=float, default=TPEG_CLEARANCE, help="per-side gap between the tread's pegs and the body's sockets (mm)")
    ap.add_argument("--out", type=Path, help="output folder (default TwitchBuild, or TwitchBuild/ThreeHub with --three-hub)")
    ap.add_argument("--cache", type=Path, help="directory to cache the (slow) tread erosion")
    ap.add_argument("--preview", action="store_true")
    args = ap.parse_args()
    args.scale = args.scale or (5.77 if args.three_hub else 2.6)
    args.out = args.out or (BUILD / ("ThreeHub_raised" if args.big_teeth == 9 else "ThreeHub_wide" if args.track_width == "original" else "ThreeHub") if args.three_hub else BUILD)
    size_to_scale(args.scale)
    if args.tread_drop is None:
        args.tread_drop = TREAD_DROP
    tread_parts = tread_info = None
    if args.three_hub:
        import twitch_tread3
        s = 1.0
        if args.track_width in (None, "20"):
            extra = 0.0
        elif args.track_width == "original":     # outer face of the tread where the original track's was
            extra = ORIG_TRACK_OUTER * args.scale - (WALL_U * args.scale + STANDOFF) - 20.0
        else:
            extra = float(args.track_width) - 20.0
        if extra < 0:
            raise SystemExit("--track-width must be at least 20 mm, the toy's own width")
        design = twitch_tread3.Tread(links=args.links or twitch_tread3.LINKS, big_teeth=args.big_teeth, extra_width=extra, hub_decor=args.hub_decor)
        tread_parts, tread_info = design.print_parts(), design.info()
        tread_info["motion_check"] = design.check_motion()
        print("tread motion check (ideal rigid model, one chain pitch in 24 steps): " + json.dumps(tread_info["motion_check"]))
    else:
        s = args.tread_scale or round((OLD_TREAD_REAR_Y - WEDGE_Y) * args.scale / TOY_LENGTH, 2)
    build(args.scale, s, args.clearance, args.tread_drop, args.peg_clearance, args.tread_peg_clearance, args.out, cache=args.cache,
          preview=args.preview, tread_parts=tread_parts, tread_info=tread_info)


if __name__ == "__main__":
    main()
