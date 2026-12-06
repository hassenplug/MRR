"""Moving tread for Jonny5, built from the "Tread Fidget Toy" parts (links unmodified, same sprocket tooth and post as the
three-hub Twitch tread in twitch_tread3.py).

The tread/hub pieces of TwitchBuild/Jonny5/johnny5.stl are two solid, mirror-image blocks (components 1 and 2). Their
pads have a pitch of 6.5 mm, the toy's links 9.748 mm, so the robot has to be printed at ROBOT_SCALE (150 %) for the toy's
links to fit; the new hub axes and the socket ring are the old ones times ROBOT_SCALE. This file only builds the new tread;
nothing of the robot is changed.

What is taken from the old block (measured on johnny5.stl, checked at run time by check_old_tread):
  * the three hub axes (front, top, rear) and the bottom of the pads,
  * the ring around the top hub on the inner side, with its bore and depth,
  * the slanted armour plate over the rear slope.
What is new: 8 / 12 / 8 tooth sprockets (pitch radii 12.74 / 18.83 / 12.74 mm), a frame plate with three posts, and 30 of the toy's own links
on the convex hull of the three pitch circles.

Print frame (same as twitch_tread3): +x along the tread, +y up, z = width, foot face (open side, hubs and links) on the bed
at z = 0, frame plate at z 16.8 .. 20, the socket ring standing on the plate (open end up). The ring face is the one against
the robot, so the tread's open side faces outward.

Everything is checked on the digital model only (check_motion); nothing here has been printed.

Usage:
    python py_files/jonny5_tread.py --preview          # writes TwitchBuild/Jonny5/
"""
import argparse
import json
import time
from pathlib import Path

import manifold3d as m3
import numpy as np
import trimesh

import twitch_split as ts
import twitch_tread3 as t3

OLD_STL = ts.BUILD / "Jonny5" / "johnny5.stl"
OUT = ts.BUILD / "Jonny5"

ROBOT_SCALE = 1.5          # the rest of Jonny5 is printed at 150 %: old pad pitch 6.5 mm x 1.5 = toy pitch 9.75 mm
LINKS = 30                 # links per tread: the hub spacing comes out at 99.7 mm, the old one x ROBOT_SCALE is 98.6 mm
TEETH_END = 8              # front and rear sprockets
TEETH_TOP = 12             # top sprocket
# ---- the old tread in johnny5.stl, mm at the file's scale (right-hand tread = the one whose ring opens toward +x) ----------
OLD_AXIS_FRONT = (28.83, 12.05)    # (y, z) of the hub axes; y runs front to rear, z up from the ground
OLD_AXIS_TOP = (60.87, 26.20)
OLD_AXIS_REAR = (94.59, 11.68)
OLD_PAD_DEPTH = 3.17       # pads reach this far below the bottom hinge line (toy: 4.749 at toy scale, x 0.667)
OLD_RING_OUT, OLD_RING_BORE = 13.36, 9.69
OLD_RING_FACE_X, OLD_RING_FLOOR_X = 212.0, 203.7
OLD_MIRROR_X = 357.12      # the two old treads are mirror images about the plane x = OLD_MIRROR_X / 2 (on the file's print plate)

RING_CHAMFER = 0.8         # outer top edge of the ring
FLOOR_Z0 = 20.7            # the layer that carries the ring and the armour plate starts this far up: 0.7 mm over the links (their tops are at z = 20)
FLOOR_T = 2.0              # its thickness; the ring's bore floor is its top face
STRAP_HALF = 6.0           # half width of the strap that joins the ring's floor to the armour plate
FENDER_LEN = 63.0          # armour plate: old bar is about 42 mm long x ROBOT_SCALE
FENDER_GAP = 7.0           # its inner face is this far outside the hinge path (links reach 4.75 mm, so 2.25 mm of air)
FENDER_T = 5.0             # thickness (old about 3.3 x ROBOT_SCALE)
TOP_X_FRACTION = 0.487     # the top hub's place between the end hubs, from the old tread


def check_old_tread(log=print):
    """Confirm the numbers above against johnny5.stl; returns (parts, index of the right-hand tread)."""
    parts = trimesh.load(OLD_STL).split(only_watertight=False)
    treads = [p for p in parts if np.allclose(p.extents, (30.29, 89.26, 45.24), atol=0.3)]
    if len(treads) != 2:
        raise RuntimeError(f"expected two tread components in {OLD_STL}, found {len(treads)}")
    right = next(p for p in treads if p.bounds[0][0] > 150)
    y, z = OLD_AXIS_TOP
    probe = lambda x, dy: bool(right.contains([[x, y + dy, z]])[0])
    ok = (not probe(208.0, 0.0) and probe(208.0, 11.0) and probe(OLD_RING_FLOOR_X - 0.3, 0.0) and not probe(OLD_RING_FLOOR_X + 0.3, 0.0)
          and probe(OLD_RING_FACE_X - 0.3, 11.0) and not probe(OLD_RING_FACE_X + 0.3, 11.0))
    if not ok:
        raise RuntimeError("the old tread's ring does not match the constants in jonny5_tread.py")
    ext_lo = right.bounds[0][0] + right.bounds[1][0]
    mirror = treads[0].bounds[0][0] + treads[1].bounds[1][0]
    if abs(mirror - OLD_MIRROR_X) > 0.05:
        raise RuntimeError(f"the two treads are not mirror images about x = {OLD_MIRROR_X / 2}")
    log(f"old treads checked: ring bore r {OLD_RING_BORE}, face x {OLD_RING_FACE_X}, floor x {OLD_RING_FLOOR_X}; mirror plane x = {mirror / 2:.3f}")
    return treads, right


class HullPath3(t3.HullPath):
    """Closed hinge path, counter-clockwise: bottom line y = 0 from the left hub to the right hub, round the right hub, tangent
    up to the top hub, over it, tangent down to the left hub, round it. Circles: left (-d, Rl), top (xt, yt), right (+d, Rr)."""

    def __init__(self, d, Rl, Rr, top, Rt, step=0.002):
        Cl, Ct, Cr = np.array([-d, Rl]), np.array(top, float), np.array([d, Rr])
        self.centres = dict(left=Cl, top=Ct, right=Cr)
        self.radii = dict(left=Rl, top=Rt, right=Rr)
        line = lambda a, b: a + (b - a) * np.linspace(0, 1, max(2, int(np.linalg.norm(b - a) / step)), endpoint=False)[:, None]

        def arc(c, r, a0, a1):
            t = np.linspace(a0, a1, max(2, int(abs(a1 - a0) * r / step)), endpoint=False)
            return c + r * np.stack([np.cos(t), np.sin(t)], 1)

        def tang(C1, r1, C2, r2):
            v = C2 - C1
            return (np.arctan2(v[1], v[0]) - np.arccos((r1 - r2) / np.linalg.norm(v))) % (2 * np.pi)

        n_rt, n_tl = tang(Cr, Rr, Ct, Rt), tang(Ct, Rt, Cl, Rl)
        self.n_rt, self.n_tl = n_rt, n_tl
        nrm = lambda a: np.array([np.cos(a), np.sin(a)])
        P = [line(np.array([-d, 0.0]), np.array([d, 0.0])),
             arc(Cr, Rr, -np.pi / 2, n_rt if n_rt > -np.pi / 2 else n_rt + 2 * np.pi),
             line(Cr + Rr * nrm(n_rt), Ct + Rt * nrm(n_rt)),
             arc(Ct, Rt, n_rt, n_tl if n_tl > n_rt else n_tl + 2 * np.pi),
             line(Ct + Rt * nrm(n_tl), Cl + Rl * nrm(n_tl)),
             arc(Cl, Rl, n_tl, 1.5 * np.pi)]
        self.pts = np.vstack(P)
        closed = np.vstack([self.pts, self.pts[:1]])
        self.u = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(closed, axis=0), axis=1))])
        self.length = float(self.u[-1])


def solve_span(toy, n, Rl, Rr, Rt, top_height, step=0.004):
    """Half spacing d of the end hubs (top hub between them at TOP_X_FRACTION, centre top_height above the bottom hinge line) at
    which n links close the path with the least slack, never short, as in twitch_tread3.solve_layout."""
    p = toy.pitch
    phases = np.linspace(0, p, 25)[:-1]
    make = lambda d, st: HullPath3(d, Rl, Rr, (-d + 2 * d * TOP_X_FRACTION, top_height), Rt, st)

    def emin(d):
        path = make(d, step)
        e = np.array([path.excess(n, ph, p) for ph in phases])
        k = int(np.argmin(e))
        lo, hi = phases[k] - p / 24, phases[k] + p / 24
        for _ in range(18):
            m1, m2 = lo + (hi - lo) * 0.382, lo + (hi - lo) * 0.618
            if path.excess(n, m1, p) < path.excess(n, m2, p):
                hi = m2
            else:
                lo = m1
        ph = 0.5 * (lo + hi)
        return path.excess(n, ph, p), ph

    lo, hi = 25.0, 120.0
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        if emin(mid)[0] > 0:
            lo = mid
        else:
            hi = mid
    d = 0.5 * (lo + hi)
    e, ph = emin(d)
    path = make(d, 0.002)
    allx = [path.excess(n, q, p) for q in np.linspace(0, p, 33)[:-1]]
    return dict(d=d, phase=ph, excess_min=min(allx), excess_max=max(allx), path=path)


class Jonny5Tread(t3.Tread):
    """One tread, right-hand build; the left one is its mirror image."""

    def __init__(self, toy=None, links=LINKS, teeth_end=TEETH_END, teeth_top=TEETH_TOP):
        self.toy = toy or t3.Toy()
        self.n, self.teeth = links, dict(left=teeth_end, top=teeth_top, right=teeth_end)
        self.hubs = t3.Hubs(self.toy)
        self.R = {k: self.hubs.radius(v) for k, v in self.teeth.items()}
        self.below = self._pad_depth()
        self.top_height = ROBOT_SCALE * (OLD_AXIS_TOP[1] - OLD_PAD_DEPTH)
        self.layout = solve_span(self.toy, self.n, self.R["left"], self.R["right"], self.R["top"], self.top_height)
        self.path = self.layout["path"]
        self.centres = self.path.centres
        self.link_man = t3._man(self.toy.link_mesh())
        self.sprockets = {k: self.hubs.sprocket(v) for k, v in self.teeth.items()}
        self.ring_h = ROBOT_SCALE * (OLD_RING_FACE_X - OLD_RING_FLOOR_X)
        self.frame = self.make_frame()      # also sets self.width, the tread's width up to the ring's face

    def _pad_depth(self):
        """How far the link's pads reach below the hinge line (4.749 mm at toy scale), measured on the link mesh."""
        toy = self.toy
        v = toy.links[0].vertices[:, :2] - toy.sock
        u = toy.link_axis / toy.pitch
        return float(-(v @ np.array([-u[1], u[0]])).min())

    # -- frame ---------------------------------------------------------------------------------------
    def fender_frame(self):
        """(unit tangent, unit outward normal, midpoint on the hinge path) of the top-right slope."""
        P = self.path
        n = np.array([np.cos(P.n_rt), np.sin(P.n_rt)])
        a = self.centres["right"] + self.R["right"] * n
        b = self.centres["top"] + self.R["top"] * n
        u = (b - a) / np.linalg.norm(b - a)
        return u, n, (a + b) / 2

    def make_frame(self):
        h, toy = self.hubs, self.toy
        C, R = self.centres, self.R
        off = toy.R_toy - h.plate_r_toy                      # plate edge is this far inside the hinge path: 0.7 mm to the links' inner reach, as in the toy
        circ = lambda r: m3.CrossSection.circle(r, t3.SEG)
        hull = m3.CrossSection.batch_hull
        ring_out, ring_in = ROBOT_SCALE * OLD_RING_OUT, ROBOT_SCALE * OLD_RING_BORE
        r_plate = {k: R[k] - off for k in C}
        outline = None
        for k in C:
            disc = circ(r_plate[k]).translate(tuple(C[k]))
            outline = disc if outline is None else outline + disc
        bars = {k: hull([circ(t3.BAR_HALF).translate(tuple(C["top"])), circ(t3.BAR_HALF).translate(tuple(C[k]))]) for k in ("left", "right")}
        for b in bars.values():
            outline = outline + b
        z0, z1, top = t3.PLATE_Z0, 19.0, 20.0                  # the toy's plate: 16.8 .. 20 with a 1 mm chamfer round its top edge
        plate = m3.Manifold.extrude(outline, z1 - z0).translate((0, 0, z0))
        steps = 4
        for i in range(steps):
            lo = z1 + (top - z1) * i / steps
            plate = plate + m3.Manifold.extrude(outline.offset(-(i + 0.5) * (top - z1) / steps, m3.JoinType.Round, 2.0, 48), (top - z1) / steps).translate((0, 0, lo))
        frame = plate
        # nothing fixed can cross the chain in the plate's layer (the links wrap round the plate's edge up to z = 20), so the ring
        # and the armour plate hang off a layer of their own, FLOOR_Z0 .. FLOOR_Z0 + FLOOR_T, that passes over the links
        f0, f1 = FLOOR_Z0, FLOOR_Z0 + FLOOR_T
        ped = r_plate["top"] - 0.4                        # stays 1.2 mm clear of the links' inner reach
        frame = frame + m3.Manifold.cylinder(f0 + 0.1 - (top - 0.1), ped, ped, t3.SEG).translate((*C["top"], top - 0.1))
        u, n, mid = self.fender_frame()
        half = FENDER_LEN / 2
        # n is to the right of u, so this corner order is counter-clockwise
        strip = lambda s0, s1: m3.CrossSection([np.array([mid + u * s0 + n * FENDER_GAP, mid + u * s0 + n * (FENDER_GAP + FENDER_T),
                                                          mid + u * s1 + n * (FENDER_GAP + FENDER_T), mid + u * s1 + n * FENDER_GAP])])
        wall_xs = strip(-half, half)
        s_top = min(float((C["top"] + R["top"] * n - mid) @ u), half - STRAP_HALF)     # where the wall is nearest to the top hub, kept inside the wall's length
        floor_xs = hull([circ(ring_out).translate(tuple(C["top"])), strip(s_top - STRAP_HALF, s_top + STRAP_HALF)])
        frame = frame + m3.Manifold.extrude(floor_xs, FLOOR_T).translate((0, 0, f0)) + m3.Manifold.extrude(wall_xs, f1).translate((0, 0, 0.0))
        self.width = f1 + self.ring_h
        prof = [(ring_in, f1 - 0.1), (ring_out, f1 - 0.1), (ring_out, self.width - RING_CHAMFER), (ring_out - RING_CHAMFER, self.width), (ring_in, self.width)]
        frame = frame + m3.Manifold.revolve(t3._poly(prof), t3.SEG).translate((*C["top"], 0))
        # a block under each bar between the sprockets supports the plate while it prints
        tip = {k: float(np.hypot(*ts.from_manifold(self.sprockets[k]).vertices[:, :2].T).max()) + 0.8 for k in C}
        for k in ("left", "right"):
            bar = bars[k] - circ(tip["top"]).translate(tuple(C["top"])) - circ(tip[k]).translate(tuple(C[k]))
            if bar.area() > 1.0:
                frame = frame + m3.Manifold.extrude(bar, z0 + 0.1)
        for k in C:
            frame = frame + h.post(R[k]).translate((*C[k], 0))
        return frame

    # -- chain ---------------------------------------------------------------------------------------
    def hub_rotations(self, H):
        res = {}
        for name in self.centres:
            d = H - self.centres[name]
            on = np.abs(np.hypot(d[:, 0], d[:, 1]) - self.R[name]) < 5e-3
            N = self.teeth[name]
            ang = np.arctan2(d[on, 1], d[on, 0])
            res[name] = (None if not on.any() else float(np.angle(np.mean(np.exp(1j * N * ang))) / N), int(on.sum()))
        return res

    def parts(self, phase):
        H, _ = self.hinges(phase)
        out = {"frame": self.frame}
        for k, (th, t) in enumerate(self.link_poses(H)):
            out[f"link_{k:02d}"] = t3._xf(self.link_man, th, t)
        rot = self.hub_rotations(H)
        for name in self.centres:
            r, _ = rot[name]
            out[f"sprocket_{name}"] = t3._xf(self.sprockets[name], 0.0 if r is None else r, self.centres[name])
        self.last_rot = rot
        return out

    def print_parts(self):
        """[(name, mesh)] at the print pose, origin at the top hub's axis in x and at the bottom hinge line in y."""
        P = self.parts(self.layout["phase"])
        x0 = self.centres["top"][0]
        return [(n, ts.from_manifold(m.translate((-x0, 0, 0)))) for n, m in P.items()]

    def info(self):
        L = self.layout
        return dict(links=self.n, teeth=self.teeth, link_pitch_mm=round(self.toy.pitch, 4),
                    pitch_radius_mm={k: round(float(v), 3) for k, v in self.R.items()},
                    hub_spacing_end_to_end_mm=round(2 * float(L["d"]), 3),
                    hub_spacing_old_x_scale_mm=round(ROBOT_SCALE * (OLD_AXIS_REAR[0] - OLD_AXIS_FRONT[0]), 3),
                    top_axis_above_bottom_hinge_mm=round(self.top_height, 3),
                    path_length_mm=round(self.path.length, 2),
                    chain_slack_mm=[round(float(L["excess_min"]), 3), round(float(L["excess_max"]), 3)])


# ---- export ---------------------------------------------------------------------------------------------------

def mirror_mesh(mesh, axis=0, about=0.0):
    v = mesh.vertices.copy()
    v[:, axis] = 2 * about - v[:, axis]
    return trimesh.Trimesh(v, mesh.faces[:, ::-1], process=False)


def combine(named):
    return trimesh.util.concatenate([m for _, m in named])


def in_place(T, named):
    """The right-hand tread's meshes moved to where the old tread (component 1 of johnny5.stl) is, with the file scaled by ROBOT_SCALE."""
    ring_top = T.width
    dx = ROBOT_SCALE * OLD_RING_FACE_X - ring_top
    dy = ROBOT_SCALE * OLD_AXIS_TOP[0]
    dz = ROBOT_SCALE * OLD_AXIS_TOP[1] - T.top_height
    out = []
    for n, m in named:
        v = np.column_stack([m.vertices[:, 2] + dx, m.vertices[:, 0] + dy, m.vertices[:, 1] + dz])
        # (x_p, y_p, z_p) -> (X, Y, Z) = (z_p, x_p, y_p) is a cyclic permutation, so the handedness is kept
        out.append((n, trimesh.Trimesh(v, m.faces, process=False)))
    return out


def finish(named):
    """Round each part the way an STL does and drop the sliver shells that rounding leaves (twitch_split.drop_debris)."""
    out, dropped = [], 0
    for n, m in named:
        m2, k, _ = ts.drop_debris(m)
        dropped += k
        out.append((n, m2))
    return out, dropped


def write_stl(named, path, expected_shells, log=print):
    """Write the meshes as one STL, read it back and report what a slicer will see."""
    mesh = combine(named)
    mesh.export(str(path))
    back = trimesh.load(str(path))
    shells = back.split(only_watertight=False)
    bad = [i for i, s in enumerate(shells) if not s.is_watertight]
    info = dict(faces=int(len(back.faces)), shells=len(shells), expected_shells=expected_shells, open_shells=len(bad),
                size_mm=[round(float(x), 2) for x in back.extents], volume_mm3=round(float(sum(s.volume for s in shells)), 1))
    log(f"{path.name}: {info}")
    return info


def write_preview(out_dir, T, named_r, old_right, log=print):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import PolyCollection

    light = np.array([0.4, -0.5, 0.8])
    light /= np.linalg.norm(light)

    def rot(az, el):
        a, e = np.radians(az), np.radians(el)
        Rz = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
        Rx = np.array([[1, 0, 0], [0, np.cos(e), -np.sin(e)], [0, np.sin(e), np.cos(e)]])
        return Rx @ Rz

    def draw(ax, named, az, el, color_of):
        R = rot(az, el)
        tris, cols, depth = [], [], []
        for n, m in named:
            v = m.vertices @ R.T
            nrm = m.face_normals @ R.T
            t = v[m.faces]
            vis = nrm[:, 1] < 0.1
            sh = 0.35 + 0.65 * np.clip(nrm @ (R @ light), 0, 1)
            base = np.array(color_of(n))
            for i in np.flatnonzero(vis):
                tris.append(t[i][:, [0, 2]])
                cols.append(tuple(np.clip(base * sh[i], 0, 1)))
                depth.append(t[i][:, 1].mean())
        order = np.argsort(-np.array(depth))
        ax.add_collection(PolyCollection([tris[i] for i in order], facecolors=[cols[i] for i in order], edgecolor="none"))
        allv = np.vstack([m.vertices @ R.T for _, m in named])
        ax.set_xlim(allv[:, 0].min() - 3, allv[:, 0].max() + 3)
        ax.set_ylim(allv[:, 2].min() - 3, allv[:, 2].max() + 3)
        ax.set_aspect("equal")
        ax.axis("off")

    def color(n):
        if n.startswith("link"):
            return (0.25, 0.27, 0.32)
        if n.startswith("sprocket"):
            return (0.85, 0.55, 0.15)
        return (0.35, 0.6, 0.85)

    fig, axs = plt.subplots(1, 3, figsize=(24, 8))
    for ax, (az, el, t) in zip(axs, [(0, -90, "print orientation, from above (front/rear = x)"), (-35, -55, "oblique from the open side"), (150, -50, "oblique from the ring side")]):
        draw(ax, named_r, az, el, color)
        ax.set_title(t)
    fig.tight_layout()
    fig.savefig(out_dir / "Jonny5_tread_preview.png", dpi=55)
    plt.close(fig)

    # outline check against the old tread x ROBOT_SCALE: side view, new loop at mid link width, old pad outline at x = 200
    fig, ax = plt.subplots(figsize=(14, 9))
    s = old_right.section(plane_origin=[200, 0, 0], plane_normal=[1, 0, 0])
    for e in s.entities:
        pts = s.vertices[e.points]
        ax.plot(ROBOT_SCALE * pts[:, 1], ROBOT_SCALE * pts[:, 2], color="0.6", lw=0.8)
    ring_top = T.width
    dy = ROBOT_SCALE * OLD_AXIS_TOP[0]
    dz = ROBOT_SCALE * OLD_AXIS_TOP[1] - T.top_height
    full = combine(named_r)
    sec = full.section(plane_origin=[0, 0, 8.0], plane_normal=[0, 0, 1])
    for e in sec.entities:
        pts = sec.vertices[e.points]
        ax.plot(pts[:, 0] + dy, pts[:, 1] + dz, color="C3", lw=0.8)
    sec2 = full.section(plane_origin=[0, 0, 18.5], plane_normal=[0, 0, 1])
    for e in sec2.entities:
        pts = sec2.vertices[e.points]
        ax.plot(pts[:, 0] + dy, pts[:, 1] + dz, color="C0", lw=1.0)
    ax.set_aspect("equal")
    ax.grid(True, lw=0.3)
    ax.set_title("gray: old tread x %.1f (section at x = 200); red: new loop at mid link width; blue: new frame plate layer" % ROBOT_SCALE)
    fig.savefig(out_dir / "Jonny5_tread_outline_vs_old.png", dpi=60)
    plt.close(fig)
    log("previews written")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--links", type=int, default=LINKS)
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--no-motion", action="store_true", help="skip the motion check (about 3 minutes)")
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    treads, right = check_old_tread()
    T = Jonny5Tread(links=args.links)
    info = T.info()
    print("tread design:", json.dumps(info))
    named = T.print_parts()
    full = combine(named)
    print("tread size (x, y, z) %s mm, y from %.2f" % ([round(float(x), 2) for x in full.extents], full.bounds[0][1]))
    report = dict(robot_scale=ROBOT_SCALE, tread_design=info, tread_size_mm=[round(float(x), 2) for x in full.extents])
    if not args.no_motion:
        motion = T.check_motion(phases=24)
        print("motion:", motion)
        report["motion_check"] = motion
    # print layout: right tread, and its mirror image, one above the other
    lo = full.bounds[0]
    shift = (-lo[0], -lo[1], 0.0)
    pr = [(n, trimesh.Trimesh(m.vertices + shift, m.faces, process=False)) for n, m in named]
    h = float(full.extents[1])
    pl = [(n, mirror_mesh(trimesh.Trimesh(m.vertices + (0, h + 12.0, 0), m.faces, process=False), 0, float(full.extents[0]) / 2)) for n, m in pr]
    expected = len(named)
    clean_print, dropped = finish(pr + pl)
    report["print_file"] = write_stl(clean_print, args.out / "Jonny5_treads.stl", 2 * expected)
    clean_in, dropped2 = finish(in_place(T, named))
    report["in_place_file"] = write_stl(clean_in, args.out / "Jonny5_tread_in_place.stl", expected)
    report["sliver_fragments_dropped"] = [dropped, dropped2]
    ring_top = T.width
    report["ring"] = dict(bore_diameter_mm=round(2 * ROBOT_SCALE * OLD_RING_BORE, 2), outer_diameter_mm=round(2 * ROBOT_SCALE * OLD_RING_OUT, 2),
                          depth_mm=round(T.ring_h, 2), tread_width_mm=round(ring_top, 2),
                          old_tread_width_x_scale_mm=round(ROBOT_SCALE * (OLD_RING_FACE_X - 191.3), 2))
    (args.out / "jonny5_tread_report.json").write_text(json.dumps(report, indent=1))
    if args.preview:
        write_preview(args.out, T, named, right)
    print("done in %.0f s" % (time.time() - t0))


if __name__ == "__main__":
    main()
