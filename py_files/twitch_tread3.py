"""Three-hub version of the "Tread Fidget Toy" tread: one big hub and two small ones, built from the toy's own links.

The links are the toy's mesh, unmodified unless extra_width > 0 (then links, sprockets and posts are stretched in the middle of their width, see stretch_mesh). What is new:
  * the sprockets of every hub except a middle hub that keeps the toy's own 9-tooth one: each is built from the toy's tooth
    shape moved onto a circle of the right pitch radius, on a post that is the toy's post profile moved by the same amount.
    The middle hub has 10 teeth by default, so it is as tall as the old raised 9-tooth hub and still touches the ground;
    with big_teeth=9 the toy's own sprocket and post are used, raised so its teeth clear the bottom run;
  * a frame plate joining the three posts;
  * the chain laid on the convex hull of the three hubs' pitch circles.

Everything is derived from the toy file at run time (hinge points, pitch, hub axes, post and tooth shapes), nothing is
typed in from measurements. Output frame (same as twitch_split.prepare_toy): +x along the tread, +y up, z = width with the
printed foot face at z = 0 and the plate (the face that carries the body pegs) at z = 20; origin x = big hub axis.

The motion is checked kinematically on the digital model only (check_motion); nothing here has been printed.
"""
import numpy as np
import trimesh
import manifold3d as m3

import twitch_split as ts

N_TOY = 9                 # teeth on the toy's own sprockets
N_BIG, N_SMALL = 10, 6    # defaults for the middle hub and the two end hubs
LINKS = 18                # default links in the loop (solve_layout turns that into a hub spacing: 27.8 mm with 10 + 6 teeth)
BOTTOM_CLEAR = 0.6        # only for big_teeth == N_TOY: gap between the raised toy sprocket's teeth and the bottom run's knuckles (mm)
BAR_HALF = 5.9            # half width of the plate between hubs; its round ends must stay 0.7 mm inside the knuckles
PLATE_Z0 = 16.8           # plate bottom / top in the toy's z (the toy's plate is 16.8 .. 20 with a 1 mm top chamfer)
TOOTH_CUT_BACK = 0.15     # tooth blocks are cut this far inside the toy's pocket bottoms so they fuse with the new core
CORE_BACK = 0.10          # the new sprocket core stops this far inside the pocket bottom circle
HUB_DECOR_DEPTH = 0.6      # how far the hub decoration is cut into the post's outer face (the toy's own ring groove is about this deep)
HUB_DECOR_WIDTH = 0.8      # width of the groove and the spoke slots (two nozzle widths)
BORE_GAP = 0.25           # radial gap between a post and the sprocket bore (the toy's value, measured)
SEG = 96                  # facets for revolved parts
STRETCH_BAND = (9.5, 10.0)  # the middle of the tread's width: here the link (vertices exactly at 9.5 and 10.0), the sprocket's tooth (constant 4.76 .. 10.24)
                            # and the post (constant radius 3 .. 12) all have the same profile, so all three can be stretched here and stay matched


def _kabsch(P, Q):
    pc, qc = P.mean(0), Q.mean(0)
    U, _, Vt = np.linalg.svd((P - pc).T @ (Q - qc))
    R = Vt.T @ np.diag([1, 1, np.sign(np.linalg.det(Vt.T @ U.T))]) @ U.T
    return R, qc - R @ pc


def _fit_circle(P):
    A = np.c_[2 * P[:, 0], 2 * P[:, 1], np.ones(len(P))]
    x = np.linalg.lstsq(A, (P ** 2).sum(1), rcond=None)[0]
    return x[:2], float(np.sqrt(x[2] + x[0] ** 2 + x[1] ** 2))


def _rot(theta):
    c, s = np.cos(theta), np.sin(theta)
    return np.array([[c, -s], [s, c]])


class Toy:
    """Everything the new tread needs from the toy file, measured on the meshes."""

    def __init__(self):
        self.frame, self.sprockets, self.links = ts.load_toy()
        l0 = self.links[0]
        poses = [_kabsch(l0.vertices, l.vertices) for l in self.links]
        # hinge k is link k's pin and link k+1's socket: the same world point, so T_k(pin) = T_{k+1}(socket) for all k
        A, b = [], []
        for k, (R, t) in enumerate(poses):
            R2, t2 = poses[(k + 1) % len(poses)]
            A.append(np.hstack([R[:2, :2], -R2[:2, :2]]))
            b.append(t2[:2] - t[:2])
        sol = np.linalg.lstsq(np.vstack(A), np.concatenate(b), rcond=None)[0]
        resid = np.abs(np.vstack(A) @ sol - np.concatenate(b)).max()
        if resid > 1e-3:
            raise RuntimeError(f"links are not a rigid chain (residual {resid})")
        self.pin, self.sock = sol[:2], sol[2:]
        self.pitch = float(np.linalg.norm(self.pin - self.sock))
        self.link_axis = self.pin - self.sock                    # local vector socket -> pin
        # hub axes: the sprocket bore is a circle about the axis
        self.axes = []
        for s in self.sprockets:
            sec = s.section(plane_origin=[0, 0, 7.0], plane_normal=[0, 0, 1])
            c0 = s.bounds.mean(0)[:2]
            inner = min(sec.discrete, key=lambda d: np.hypot(*(d[:, :2] - c0).T).max())
            self.axes.append(_fit_circle(inner[:, :2])[0])
        self.hub_axis = self.axes[0]
        self.R_toy = self.pitch / (2 * np.sin(np.pi / N_TOY))
        # pocket (hinge) angles of the big sprocket about its axis, from the hinges that sit in it in the toy file
        hinges = np.array([R[:2, :2] @ self.pin + t[:2] for R, t in poses])
        d = hinges - self.axes[0]
        r = np.hypot(d[:, 0], d[:, 1])
        ang = np.arctan2(d[:, 1], d[:, 0])
        on = np.abs(r - self.R_toy) < 0.3
        # the toy's pockets sit on that circle: use the one nearest to it as the reference pocket
        j = int(np.argmin(np.where(on, np.abs(r - self.R_toy), 9)))
        self.pocket0 = float(ang[j])
        self.hinge_r_err = float(np.abs(r[on] - self.R_toy).max())

        v = self.links[0].vertices[:, :2] - self.sock
        u = self.link_axis / self.pitch
        self.knuckle_in = float((v @ np.array([-u[1], u[0]])).max())          # how far the link reaches inside the hinge line
        self.tip_big = float(np.hypot(*(self.sprockets[0].vertices[:, :2] - self.axes[0]).T).max())

    def link_mesh(self):
        return self.links[0]

    def big_axis_height(self):
        """Height of the toy sprocket's axis above the bottom hinge line when it is raised clear of the bottom run."""
        return self.tip_big + self.knuckle_in + BOTTOM_CLEAR


# ---- the chain path ----------------------------------------------------------------------------------------

class HullPath:
    """Closed hinge path, counter-clockwise: the bottom line y = 0 between the two small hubs, round the front small hub,
    tangent up to the big hub, over it, tangent down to the rear small hub, round it. Hubs are tangent circles of radius
    R_small at (+-d, R_small) and R_big at (0, cb)."""

    def __init__(self, d, cb, R_big, R_small, step=0.002):
        self.d, self.cb, self.Rb, self.Rs = d, cb, R_big, R_small
        Cr, Cb, Cf = np.array([-d, R_small]), np.array([0.0, cb]), np.array([d, R_small])
        self.centres = dict(rear=Cr, big=Cb, front=Cf)

        def line(a, b):
            n = max(2, int(np.linalg.norm(b - a) / step))
            return a + (b - a) * np.linspace(0, 1, n, endpoint=False)[:, None]

        def arc(c, r, a0, a1):
            n = max(2, int(abs(a1 - a0) * r / step))
            t = np.linspace(a0, a1, n, endpoint=False)
            return c + r * np.stack([np.cos(t), np.sin(t)], 1)

        def tang(C1, r1, C2, r2):     # outward normal of the outer tangent when travelling counter-clockwise from circle 1 to 2
            v = C2 - C1
            return (np.arctan2(v[1], v[0]) - np.arccos((r1 - r2) / np.linalg.norm(v))) % (2 * np.pi)

        n_fb, n_br = tang(Cf, R_small, Cb, R_big), tang(Cb, R_big, Cr, R_small)
        self.n_fb, self.n_br = n_fb, n_br
        nrm = lambda a: np.array([np.cos(a), np.sin(a)])
        P = [line(np.array([-d, 0.0]), np.array([d, 0.0])),
             arc(Cf, R_small, -np.pi / 2, n_fb if n_fb > -np.pi / 2 else n_fb + 2 * np.pi),
             line(Cf + R_small * nrm(n_fb), Cb + R_big * nrm(n_fb)),
             arc(Cb, R_big, n_fb, n_br if n_br > n_fb else n_br + 2 * np.pi),
             line(Cb + R_big * nrm(n_br), Cr + R_small * nrm(n_br)),
             arc(Cr, R_small, n_br, 1.5 * np.pi)]
        self.pts = np.vstack(P)
        closed = np.vstack([self.pts, self.pts[:1]])
        self.u = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(closed, axis=0), axis=1))])
        self.length = float(self.u[-1])

    def pos(self, s):
        s = s % self.length
        i = min(int(np.searchsorted(self.u, s, side="right")) - 1, len(self.pts) - 1)
        f = (s - self.u[i]) / (self.u[i + 1] - self.u[i])
        return self.pts[i] + f * (self.pts[(i + 1) % len(self.pts)] - self.pts[i])

    def march(self, n, phase, pitch):
        """n+1 hinge arclengths: consecutive hinges are exactly `pitch` apart (chord), starting at `phase`."""
        s, cur, out = phase, self.pos(phase), [phase]
        for _ in range(n):
            lo, hi = s + 0.8 * pitch, s + 1.6 * pitch
            for _ in range(60):
                mid = 0.5 * (lo + hi)
                lo, hi = (mid, hi) if np.linalg.norm(self.pos(mid) - cur) < pitch else (lo, mid)
            s = 0.5 * (lo + hi)
            cur = self.pos(s)
            out.append(s)
        return np.array(out)

    def excess(self, n, phase, pitch):
        """How far past the start the n-th hinge lands (arclength). > 0: the loop of n links is longer than the path (slack)."""
        s = self.march(n, phase, pitch)
        return s[-1] - s[0] - self.length


def solve_layout(toy, n, cb, R_big, R_small, step=0.004):
    """Hub spacing d (and print phase) at which n links close the hull path exactly at the phase that needs the most chain.
    At every other phase the chain is then slightly longer than the path (the chordal rise of the sprockets), never shorter."""
    p = toy.pitch
    Rb, Rs = R_big, R_small
    phases = np.linspace(0, p, 25)[:-1]

    def emin(d):
        path = HullPath(d, cb, Rb, Rs, step)
        e = np.array([path.excess(n, ph, p) for ph in phases])
        k = int(np.argmin(e))
        lo, hi = phases[k] - p / 24, phases[k] + p / 24
        for _ in range(18):                            # golden-section refine of the minimum
            m1, m2 = lo + (hi - lo) * 0.382, lo + (hi - lo) * 0.618
            if path.excess(n, m1, p) < path.excess(n, m2, p):
                hi = m2
            else:
                lo = m1
        ph = 0.5 * (lo + hi)
        return path.excess(n, ph, p), ph, e.max()

    lo, hi = 20.0, 40.0                                # emin falls with d
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        if emin(mid)[0] > 0:
            lo = mid
        else:
            hi = mid
    d = 0.5 * (lo + hi)
    e, ph, emax = emin(d)
    path = HullPath(d, cb, Rb, Rs, 0.002)
    allx = [path.excess(n, q, p) for q in np.linspace(0, p, 33)[:-1]]
    return dict(d=d, cb=cb, R_small=Rs, R_big=Rb, phase=ph, excess_min=min(allx), excess_max=max(allx), path=path)


# ---- the parts ---------------------------------------------------------------------------------------------

def _man(mesh):
    return ts.to_manifold(mesh)


def _poly(pts):
    return m3.CrossSection([np.asarray(pts, float)])


def _xf(man, theta, t):
    """z-rotation by theta (rad) about the origin, then translation t=(x, y)."""
    c, s = np.cos(theta), np.sin(theta)
    return man.transform(np.array([[c, -s, 0, t[0]], [s, c, 0, t[1]], [0, 0, 1, 0]], float))


def post_profile(toy, zmax=PLATE_Z0 + 0.1, step=0.1):
    """Outer radius of the toy's frame post about the big hub's axis, per z (the envelope: the foot face's decorative grooves
    are ignored). Returns (z, r)."""
    fm = _man(toy.frame)
    zs = np.arange(0.0, zmax + 1e-9, step)
    rs = []
    for z in zs:
        r = 0.0
        for poly in fm.slice(float(z) + 1e-4).to_polygons():
            d = poly - toy.axes[0]
            rr = np.hypot(d[:, 0], d[:, 1])
            if rr.min() < 12.0:
                r = max(r, rr[rr < 12.0].max())
        rs.append(r)
    return zs, np.array(rs)


def revolve_profile(zs, rs, r_in=None, segments=SEG):
    """Body of revolution about z: solid out to rs(z), or an annulus from r_in(z) to rs(z)."""
    if r_in is None:
        pts = [(0.0, zs[0])] + list(zip(rs, zs)) + [(0.0, zs[-1])]
    else:
        pts = list(zip(rs, zs)) + list(zip(r_in[::-1], zs[::-1]))
    return m3.Manifold.revolve(_poly(pts), segments)


def stretch_z(z, dz):
    """Where the toy's height z ends up when the tread is made dz wider: unchanged below STRETCH_BAND, moved up by dz above it,
    in proportion inside it."""
    za, zb = STRETCH_BAND
    return z + dz * np.clip((np.asarray(z, float) - za) / (zb - za), 0.0, 1.0)


def stretch_mesh(mesh, dz, what):
    """The part made dz wider by stretching it along z inside STRETCH_BAND, where its profile does not change: every vertex above the
    band moves up by dz, those inside it in proportion. Nothing else moves, so pitch, hinge pin and socket and every face outside the
    band are unchanged, and the mesh stays as clean as the original (no boolean is used). Checked against the original by slicing."""
    if dz <= 0:
        return mesh
    za, zb = STRETCH_BAND
    old = _man(mesh)
    a_band = [old.slice(float(z)).area() for z in (za, (za + zb) / 2, zb)]
    if max(a_band) - min(a_band) > 2e-3 * max(a_band):
        raise RuntimeError(f"{what}: profile is not constant inside the stretch band ({a_band})")
    v = np.array(mesh.vertices, float)
    v[:, 2] = stretch_z(v[:, 2], dz)
    out = trimesh.Trimesh(v, mesh.faces.copy(), process=False)
    if not out.is_watertight or abs(out.volume - mesh.volume - dz * a_band[1]) > 2e-3 * mesh.volume:
        raise RuntimeError(f"{what}: stretched part is not the part stretched inside its band")
    new = _man(out)
    for z in (za - 1.0, za - 0.3, zb + 0.3, zb + 1.0, mesh.bounds[1][2] - 0.2):
        got, want = new.slice(float(stretch_z(z, dz))).area(), old.slice(float(z)).area()
        if abs(got - want) > 5e-3 * max(want, 1.0):
            raise RuntimeError(f"{what}: slice at z={z:.2f} changed ({want:.3f} -> {got:.3f})")
    return out


class Hubs:
    """Posts and sprockets for the three hubs, in a local frame with the hub axis at the origin."""

    def __init__(self, toy, extra_width=0.0):
        self.toy = toy
        self.R_toy = toy.R_toy
        self.extra_width = extra_width
        zs, rs = post_profile(toy)
        self.post_z_toy = zs                                      # the sprocket is built on this and stretched afterwards, like the link
        self.post_z, self.post_r_toy = stretch_z(zs, extra_width), rs
        self.plate_r_toy = float(rs[-1])                          # the toy's plate end radius, measured on its post at the plate
        sp = toy.sprockets[0]
        self.sprocket_top = float(sp.bounds[1][2])
        # the pocket (a circle around the hinge point) of the toy's sprocket, fitted on its outline
        sec = sp.section(plane_origin=[0, 0, 1.0], plane_normal=[0, 0, 1])
        c0 = sp.bounds.mean(0)[:2]
        outer = max(sec.discrete, key=lambda d: np.hypot(*(d[:, :2] - c0).T).max())[:, :2] - toy.axes[0]
        ang = np.arctan2(outer[:, 1], outer[:, 0])
        da = (ang - toy.pocket0 + np.pi) % (2 * np.pi) - np.pi
        near = (np.abs(da) < np.radians(9)) & (np.hypot(*outer.T) < toy.R_toy - 1.9)
        _, self.pocket_r = _fit_circle(outer[near])
        self.pocket_bottom = toy.R_toy - self.pocket_r

    def radius(self, teeth):
        return self.toy.pitch / (2 * np.sin(np.pi / teeth))

    def toy_post(self):
        """The toy's own post (and the start of its plate) about the origin, for the hub that keeps the toy's sprocket."""
        toy = self.toy
        if self.extra_width:
            raise RuntimeError("the toy's own raised sprocket and post cannot be widened")
        r = self.plate_r_toy + 0.005
        cyl = m3.Manifold.cylinder(PLATE_Z0 + 0.1 + 1.0, r, r, SEG).translate((*toy.axes[0], -1.0))
        return (_man(toy.frame) ^ cyl).translate((-toy.axes[0][0], -toy.axes[0][1], 0))

    def post_r(self, R):
        """The toy's post profile for a hub of pitch radius R: every radius that hangs off the pitch circle moves with it."""
        r = self.post_r_toy - (self.R_toy - R)
        if r.min() < 1.5:
            raise RuntimeError(f"the post of a hub with pitch radius {R:.2f} would be thinner than 3 mm")
        return r

    def hub_decor(self, R):
        """What is cut into the outer face of the post of a hub of pitch radius R: a rim groove, a centre cap, spoke slots between them and
        hexagonal lug-nut pockets between the spokes. Only the post's face is touched (z < HUB_DECOR_DEPTH): the bore, the sprocket and
        the links never come near it."""
        rf = float(self.post_r(R)[3])                              # full post radius, just above the 0.3 mm edge chamfer
        w = HUB_DECOR_WIDTH
        rim_out = rf - 1.0                                          # 1 mm of wall to the edge
        rim_in = rim_out - w
        cap = max(1.1, 0.22 * rf)
        bolt = (cap + rim_in) / 2
        lug = min(1.0, (rim_in - cap) / 2 - 0.55)
        n = 6 if rf > 8.0 else 3
        if lug < 0.45 or (bolt * np.sin(np.pi / n) - lug - w / 2) < 0.5:
            raise RuntimeError(f"the post of a hub with pitch radius {R:.2f} is too small for the hub decoration")
        circ = lambda r, seg=SEG: m3.CrossSection.circle(r, seg)
        d2 = circ(rim_out) - circ(rim_in) + circ(cap)
        for k in range(n):
            a = 2 * np.pi * k / n
            spoke = m3.CrossSection.square((rim_in - cap + 0.2, w)).translate((cap - 0.1, -w / 2)).rotate(float(np.degrees(a)))
            nut = circ(lug, 6).translate((bolt * np.cos(a + np.pi / n), bolt * np.sin(a + np.pi / n)))
            d2 = d2 + spoke + nut
        return m3.Manifold.extrude(d2, HUB_DECOR_DEPTH + 1.0).translate((0, 0, -1.0))

    def post(self, R, decor=False):
        post = revolve_profile(self.post_z, self.post_r(R))
        return post - self.hub_decor(R) if decor else post

    def sprocket(self, teeth):
        """Sprocket with `teeth` pockets at 0, 360/teeth, ... degrees. Its teeth are the toy's tooth, moved so that the two
        hinge points either side of it sit on this sprocket's pitch circle; the core is a plain ring."""
        toy = self.toy
        R_new = self.radius(teeth)
        p0 = toy.pocket0
        z1 = self.sprocket_top
        cut = toy.R_toy - self.pocket_r - TOOTH_CUT_BACK
        S = _man(toy.sprockets[0]).translate((-toy.axes[0][0], -toy.axes[0][1], 0))
        far = 40.0
        wedge = _poly([(0, 0), far * np.array([np.cos(p0), np.sin(p0)]), far * np.array([np.cos(p0 + np.pi / N_TOY), np.sin(p0 + np.pi / N_TOY)]),
                       far * np.array([np.cos(p0 + 2 * np.pi / N_TOY), np.sin(p0 + 2 * np.pi / N_TOY)])])
        wedge = m3.Manifold.extrude(wedge, z1 + 2.0).translate((0, 0, -1.0))
        outside = m3.Manifold.cylinder(z1 + 2.0, cut, cut, SEG).translate((0, 0, -1.0))
        tooth = (S ^ wedge) - outside
        P0 = toy.R_toy * np.array([np.cos(p0), np.sin(p0)])
        P1 = toy.R_toy * np.array([np.cos(p0 + 2 * np.pi / N_TOY), np.sin(p0 + 2 * np.pi / N_TOY)])
        mid_old, dir_old = (P0 + P1) / 2, np.arctan2(*(P1 - P0)[::-1])
        pieces = []
        for j in range(teeth):
            a0, a1 = 2 * np.pi * j / teeth, 2 * np.pi * (j + 1) / teeth
            Q0, Q1 = R_new * np.array([np.cos(a0), np.sin(a0)]), R_new * np.array([np.cos(a1), np.sin(a1)])
            beta = np.arctan2(*(Q1 - Q0)[::-1]) - dir_old
            t = (Q0 + Q1) / 2 - _rot(beta) @ mid_old
            pieces.append(_xf(tooth, beta, t))
        # bore = the post's own profile grown by BORE_GAP in every direction, so the gap is BORE_GAP on the cones too
        post2d = _poly([(0.0, self.post_z_toy[0])] + list(zip(self.post_r(R_new), self.post_z_toy)) + [(0.0, self.post_z_toy[-1])])
        bore2d = post2d.offset(BORE_GAP, m3.JoinType.Round, 2.0, 48)
        r_core = R_new - self.pocket_r - CORE_BACK
        core = m3.Manifold.revolve(_poly([(0, 0), (r_core, 0), (r_core, z1), (0, z1)]) - bore2d, SEG)
        out = core
        for pc in pieces:
            out = out + pc
        if self.extra_width:
            out = _man(stretch_mesh(ts.from_manifold(out), self.extra_width, f"sprocket with {teeth} teeth"))
        return out


class Tread:
    """The assembled three-hub tread for a given hub layout, with the chain at any phase (arclength of hinge 0)."""

    def __init__(self, toy=None, links=LINKS, big_teeth=N_BIG, small_teeth=N_SMALL, extra_width=0.0, hub_decor=False):
        self.toy = toy or Toy()
        self.hub_decor = hub_decor                # cut the rim groove, spokes and lug-nut pockets into the posts' outer faces
        self.extra_width = extra_width            # mm added to the toy's 20 mm tread width, on the open side of the plate
        self.n, self.big_teeth, self.small_teeth = links, big_teeth, small_teeth
        self.hubs = Hubs(self.toy, extra_width)
        self.R_big, self.R_small = self.hubs.radius(big_teeth), self.hubs.radius(small_teeth)
        self.toy_big = big_teeth == N_TOY                                   # keep the toy's own sprocket, raised clear of the ground run
        cb = self.toy.big_axis_height() if self.toy_big else self.R_big     # otherwise the big hub's bottom is on the ground line
        self.layout = solve_layout(self.toy, self.n, cb, self.R_big, self.R_small)
        self.path = self.layout["path"]
        self.centres = self.path.centres
        self.link_man = _man(stretch_mesh(self.toy.link_mesh(), extra_width, "link"))
        if self.toy_big:
            self.big_sprocket = _man(self.toy.sprockets[0]).translate((-self.toy.axes[0][0], -self.toy.axes[0][1], 0))
        else:
            self.big_sprocket = self.hubs.sprocket(big_teeth)
        self.small_sprocket = self.hubs.sprocket(small_teeth)
        self.frame = self.make_frame()

    # -- frame ---------------------------------------------------------------------------------------
    def make_frame(self):
        h, d = self.hubs, self.layout["d"]
        Cb, Cf, Cr = self.centres["big"], self.centres["front"], self.centres["rear"]
        off = self.toy.R_toy - h.plate_r_toy                               # plate edge is this far inside the hinge path (0.7 mm of clearance to the knuckles)
        r_big_plate, r_small_plate = self.R_big - off, self.R_small - off
        circ = lambda r: m3.CrossSection.circle(r, SEG)
        bars = [m3.CrossSection.batch_hull([circ(BAR_HALF).translate(tuple(Cb)), circ(BAR_HALF).translate(tuple(C))]) for C in (Cf, Cr)]
        outline = circ(r_big_plate).translate(tuple(Cb))
        for C in (Cf, Cr):
            outline = outline + circ(r_small_plate).translate(tuple(C))
        for b in bars:
            outline = outline + b
        z0, z1, top = PLATE_Z0 + self.extra_width, 19.0 + self.extra_width, 20.0 + self.extra_width
        plate = m3.Manifold.extrude(outline, z1 - z0).translate((0, 0, z0))
        steps = 4                                                       # the toy's plate has a 1 mm 45-degree chamfer round its top edge
        for i in range(steps):
            lo = z1 + (top - z1) * i / steps
            plate = plate + m3.Manifold.extrude(outline.offset(-(i + 0.5) * (top - z1) / steps, m3.JoinType.Round, 2.0, 48), (top - z1) / steps).translate((0, 0, lo))
        # a block under each bar between the sprockets supports the plate while it prints (the toy has one under its waist)
        tip = lambda man: float(np.hypot(*ts.from_manifold(man).vertices[:, :2].T).max()) + 0.8     # teeth tips plus 0.8 mm
        tip_big, tip_small = tip(self.big_sprocket), tip(self.small_sprocket)
        frame = plate
        for C in (Cf, Cr):
            bar = m3.CrossSection.batch_hull([circ(BAR_HALF).translate(tuple(Cb)), circ(BAR_HALF).translate(tuple(C))])
            bar = bar - circ(tip_big).translate(tuple(Cb)) - circ(tip_small).translate(tuple(C))
            if bar.area() > 1.0:
                frame = frame + m3.Manifold.extrude(bar, z0 + 0.1)
        frame = frame + (h.toy_post() if self.toy_big else h.post(self.R_big, self.hub_decor)).translate((*Cb, 0))
        for C in (Cf, Cr):
            frame = frame + h.post(self.R_small, self.hub_decor).translate((*C, 0))
        return frame

    # -- chain ---------------------------------------------------------------------------------------
    def hinges(self, phase):
        s = self.path.march(self.n, phase, self.toy.pitch)
        return np.array([self.path.pos(x) for x in s[:-1]]), s

    def link_poses(self, H):
        """(theta, t) of link k: socket on hinge k, pin on hinge k+1."""
        toy, n = self.toy, len(H)
        a0 = np.arctan2(toy.link_axis[1], toy.link_axis[0])
        out = []
        for k in range(n):
            v = H[(k + 1) % n] - H[k]
            th = np.arctan2(v[1], v[0]) - a0
            out.append((th, H[k] - _rot(th) @ toy.sock))
        return out

    def hub_rotations(self, H):
        """Rotation of each sprocket so that its pockets hold the hinges lying on its pitch circle."""
        res = {}
        for name, (C, R, N, pk0) in dict(big=(self.centres["big"], self.R_big, self.big_teeth, self.toy.pocket0 if self.toy_big else 0.0),
                                          front=(self.centres["front"], self.R_small, self.small_teeth, 0.0),
                                          rear=(self.centres["rear"], self.R_small, self.small_teeth, 0.0)).items():
            d = H - C
            on = np.abs(np.hypot(d[:, 0], d[:, 1]) - R) < 5e-3
            step = 2 * np.pi / N
            ang = np.arctan2(d[on, 1], d[on, 0]) - pk0
            res[name] = (None if not on.any() else float(np.angle(np.mean(np.exp(1j * N * ang))) / N), int(on.sum()))
        return res

    def parts(self, phase):
        """{name: Manifold} at the given phase (mm, arclength of hinge 0 along the path). Frame included."""
        H, _ = self.hinges(phase)
        out = {"frame": self.frame}
        for k, (th, t) in enumerate(self.link_poses(H)):
            out[f"link_{k:02d}"] = _xf(self.link_man, th, t)
        rot = self.hub_rotations(H)
        for name, base in (("big", self.big_sprocket), ("front", self.small_sprocket), ("rear", self.small_sprocket)):
            r, cnt = rot[name]
            out[f"sprocket_{name}"] = _xf(base, 0.0 if r is None else r, self.centres[name])
        self.last_rot = rot
        return out

    # -- export ---------------------------------------------------------------------------------------
    def print_parts(self):
        """[(name, mesh)] at the print pose, in the frame twitch_split expects: x along the tread, y up with the origin on the
        bars' mid-height (so the tread's pegs land on a bar), z = width with the foot face at 0."""
        P = self.parts(self.layout["phase"])
        y0 = (self.layout["cb"] + self.layout["R_small"]) / 2
        out = []
        for name, man in P.items():
            nm = name if name.startswith(("link", "frame")) else name
            out.append((nm, ts.from_manifold(man.translate((0, -y0, 0)))))
        return out

    def check_motion(self, phases=24, search=0.8, log=print):
        """Move the chain through one pitch (every sprocket turns with it) and report the worst overlap and the tightest gaps.
        Kinematic and ideal: rigid parts, hinges exactly on the path. It does not model friction, slack or flex."""
        p = self.toy.pitch
        names = None
        worst_ov, gaps = 0.0, {}
        for dph in np.linspace(0, p, phases, endpoint=False):
            P = self.parts(self.layout["phase"] + dph)
            names = list(P)
            bb = {n: P[n].bounding_box() for n in names}
            links = [n for n in names if n.startswith("link")]

            def near(a, b, m=1.0):
                A, B = bb[a], bb[b]
                return not (A[3] < B[0] - m or B[3] < A[0] - m or A[4] < B[1] - m or B[4] < A[1] - m)

            def note(kind, a, b):
                nonlocal worst_ov
                if not near(a, b):
                    return
                ov = float((P[a] ^ P[b]).volume())
                g = P[a].min_gap(P[b], search)
                worst_ov = max(worst_ov, ov)
                if g < gaps.get(kind, (search, ""))[0]:
                    gaps[kind] = (g, f"{a}/{b}")
                if ov > 1e-6:
                    log(f"  OVERLAP {ov:.4f} mm3: {a} / {b} at +{dph:.2f} mm")

            for s in [n for n in names if n.startswith("sprocket")]:
                for l in links:
                    note(f"{s}-link", s, l)
                note(f"{s}-frame", s, "frame")
            for l in links:
                note("frame-link", "frame", l)
            for i, l in enumerate(links):
                # away from the print phase the chain is up to `excess_max` longer than the path, and the model puts all of that
                # slack into its one closing joint; in a real chain it spreads over every hinge
                note("link-link" if i < len(links) - 1 else "closing joint (carries the slack)", l, links[(i + 1) % len(links)])
        return dict(worst_overlap_mm3=worst_ov, tightest_gaps={k: (round(g, 3), w) for k, (g, w) in gaps.items()}, phases=phases)

    def info(self):
        L = self.layout
        return dict(links=self.n, extra_width_mm=round(self.extra_width, 3), tread_width_mm=round(20.0 + self.extra_width, 3), teeth_big=self.big_teeth, teeth_small=self.small_teeth, link_pitch_mm=round(self.toy.pitch, 4),
                    big_hub_touches_ground=not self.toy_big,
                    pitch_radius_big_mm=round(L["R_big"], 3), pitch_radius_small_mm=round(L["R_small"], 3),
                    hub_spacing_mm=round(float(L["d"]), 3), big_axis_above_bottom_run_mm=round(float(L["cb"]), 3),
                    path_length_mm=round(self.path.length, 2),
                    chain_slack_mm=[round(float(L["excess_min"]), 3), round(float(L["excess_max"]), 3)])
