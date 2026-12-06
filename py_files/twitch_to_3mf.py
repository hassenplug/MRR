"""
Splits robots/Twitch.stl into color parts by position and writes a multi-color 3MF.

Usage:
    python py_files/twitch_to_3mf.py [input.stl] [output.3mf] [--scale N | --fit-base INCHES]

--decimate RATIO    keep this fraction of triangles (e.g. 0.5) before coloring; default keeps all
--scale N           multiply all dimensions by N (default 1.0)
--fit-base INCHES   scale so the base's longer side equals INCHES (e.g. 3 for a 3" square)
"""

import argparse
from pathlib import Path

import numpy as np
import pymeshlab
import trimesh
from scipy.spatial import Delaunay

from scad_to_3mf import build_3mf

ROOT = Path(__file__).resolve().parent.parent
STL_PATH = ROOT / "robots" / "Twitch.stl"
OUT_PATH = ROOT / "3mf" / "Twitch.3mf"

CX = -58.1  # model centerline in x (mm, source STL coordinates)

BROWN, GRAY, BLACK, MAROON, YELLOW, SILVER = range(6)
NAMES = ["brown", "gray", "black", "maroon", "yellow", "silver"]

WHEELS = [(13.05, 4.98, 1.55), (18.0, 5.88, 2.45), (23.05, 4.85, 1.55)]  # (y, z, radius)
TREAD_INNER_AX = 4.6
SIDE_AX = 6.2  # below this the faces are the tread's hidden inner wall, not the visible side
TREAD_FRONT_Y = 10.5
WEDGE_Y = 12.2  # the brown nose wedge sits at ax < 6.4 ahead of the front wheel
PLATE_Z = 3.95  # keeps a black tread strip along the bottom edge of the side plate

EYES_X = (-60.0, -56.86)
EYE_Z, EYE_R = 22.7, 1.25
BASE_TOP_Z = 3.5


def classify(mesh):
    c = mesh.triangles_center
    x, y, z = c[:, 0] - CX, c[:, 1], c[:, 2]
    ax = np.abs(x)
    lab = np.full(len(c), BROWN)

    lab[(y < 14.0) & (z > 18.8) & (z < 24.8)] = MAROON
    lab[(z > 23.8) & (y > 17.5) & (y < 23.8)] = MAROON
    lab[(y > 23.3) & (z > 9) & (z < 25.5)] = MAROON
    lab[(ax > 2.8) & (z > 9.5) & (z < 15.8) & (y > 16)] = MAROON
    lab[(ax < 2.8) & (y > 15) & (y < 18.3) & (z > 11.4) & (z < 14.8)] = MAROON

    # eye sockets are recessed, so only take the front-most faces inside each circle
    for ex in EYES_X:
        sel = (c[:, 0] - ex) ** 2 + (z - EYE_Z) ** 2 < EYE_R ** 2
        if sel.any():
            lab[sel & (y < y[sel].min() + 1.5)] = YELLOW

    track = (ax > TREAD_INNER_AX) & (z >= 3.5) & (z < 9.5) & (y >= TREAD_FRONT_Y)
    track &= ~((ax < 6.4) & (y < WEDGE_Y))
    lab[track] = BLACK

    # the sampled circle outlines make the hull test equivalent to the belt's wrap around the wheels
    ang = np.linspace(0, 2 * np.pi, 90, endpoint=False)
    pts = np.concatenate([np.c_[wy + r * np.cos(ang), wz + r * np.sin(ang)] for wy, wz, r in WHEELS])
    inside_hull = Delaunay(pts).find_simplex(np.c_[y, z]) >= 0
    side = track & (ax > SIDE_AX)
    lab[side & inside_hull & (z > PLATE_Z)] = SILVER
    for wy, wz, r in WHEELS:
        lab[side & ((y - wy) ** 2 + (z - wz) ** 2 < r * r)] = YELLOW

    lab[z < 3.5] = GRAY
    return lab


def decimate(mesh, ratio):
    ms = pymeshlab.MeshSet()
    ms.add_mesh(pymeshlab.Mesh(mesh.vertices, mesh.faces))
    ms.meshing_decimation_quadric_edge_collapse(
        targetfacenum=int(len(mesh.faces) * ratio), qualitythr=0.3, preservenormal=True, preservetopology=True, planarquadric=True
    )
    m = ms.current_mesh()
    return trimesh.Trimesh(m.vertex_matrix(), m.face_matrix(), process=False)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("stl", nargs="?", type=Path, default=STL_PATH)
    ap.add_argument("out", nargs="?", type=Path, default=OUT_PATH)
    ap.add_argument("--decimate", type=float, metavar="RATIO")
    group = ap.add_mutually_exclusive_group()
    group.add_argument("--scale", type=float, default=1.0)
    group.add_argument("--fit-base", type=float, metavar="INCHES")
    args = ap.parse_args()

    mesh = trimesh.load(args.stl)
    if args.decimate:
        mesh = decimate(mesh, args.decimate)
    lab = classify(mesh)

    scale = args.scale
    if args.fit_base is not None:
        base = mesh.vertices[mesh.vertices[:, 2] < BASE_TOP_Z]
        scale = args.fit_base * 25.4 / (base.max(0) - base.min(0))[:2].max()

    # build_3mf writes unit="inch", so convert from mm
    lo = mesh.bounds[0]
    tri = (mesh.triangles - np.array([lo[0], lo[1], 0.0])) * scale / 25.4
    parts = [
        (name, [tuple(map(tuple, t)) for t in tri[lab == i]])
        for i, name in enumerate(NAMES)
    ]
    build_3mf(parts, args.out)
    print(f"Wrote {args.out} (scale {scale:.4f}): " + ", ".join(f"{n}={int((lab == i).sum())}" for i, n in enumerate(NAMES)))


if __name__ == "__main__":
    main()
