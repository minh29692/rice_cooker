#!/usr/bin/env python3
"""
Parametric watertight binary STL generator for the Zojirushi Rice Cooker Paddle Holder (Rev F).

All dimensions are in millimeters (mm), oriented upright for support-free FDM printing
(flat cup base + tab bottom on build plate at Z = 0.0 mm).

Rev F upgrades over Rev E:
  - Rounds all pointy corners on the upper gusset and mounting neck:
      * Convex R2.0 mm back-top corner fillet (eliminates the sharp 90° back-top edge)
      * Concave R2.0 mm lower gusset knee fillet (smooth transition into 45° gusset)
      * Concave R3.0 mm upper cup-wall blend fillet (eliminates stress riser at cup wall)
      * Smooth R1.6 mm top-left & top-right lateral shoulder rounding along the entire
        neck & upper gusset (eliminates sharp 3D corner edges)
  - Raises nominal neck height slightly (4.0 -> 4.8 mm) so that every load-bearing
    cross-section along the neck and gusset is strictly stronger than Rev E while
    preserving the exact tab fitment and 100% support-free upright printing (nz >= 0).

Outputs:
  - models/zojirushi_paddle_holder.stl   (Full Rev F holder: 32.0 x 24.7 x 60.0 mm)
  - models/zojirushi_clip_fit_test.stl   (Quick 10-min clip fit-test coupon: Z = 0..34 mm)
"""

import math
import os
import struct
from collections import defaultdict

# ==============================================================================
# PARAMETRIC DIMENSIONS (Rev F — Slim Fit, Low-Mount, Full-Height Rib, Rounded Gusset)
# ==============================================================================
CUP_OUTER_W = 32.0       # X: [-16.0, +16.0]
CUP_OUTER_D = 18.0       # Y: [6.7, 24.7]
CUP_HEIGHT = 60.0        # Z: [0.0, 60.0]
WALL = 3.0               # Inner cup: 26.0 x 12.0 mm
OUTER_R = 3.5            # Outer corner radius
INNER_R = 2.0            # Inner corner radius

DRAIN_W = 12.0           # Bottom drain slot width
DRAIN_D = 6.0            # Bottom drain slot depth
DRAIN_R = 3.0            # Full stadium radius (DRAIN_D / 2)
FLOOR_DRAIN_Z = 2.0      # Floor thickness at drain rim
FLOOR_WALL_Z = 4.5       # Floor height at inner walls (slanted drain basin)

TAB_W = 10.4             # Fits verified 11.0-11.4 mm bracket slot
TAB_T = 2.4              # Base thickness (clears 2.7-2.9 mm shoulders)
TAB_LEN = 22.0           # Drops 22.0 mm below bracket top (clears 30 mm countertop)
TAB_CHAMFER = 1.0        # 1.0 mm x 45 deg bottom front lead-in chamfer

RIB_W = 3.2              # Center alignment rib width
RIB_H = 0.8              # Protrusion past TAB_T (3.2 mm total at center)
RIB_BOT_Z = 2.5          # Bottom of full-height rib (with 45 deg lead-in below)
RIB_LEAD_Z = 1.7         # 45 deg ramp from Z=1.7 (Y=2.4) to Z=2.5 (Y=3.2)

NECK_GAP = 4.3           # Cup back wall at Y = TAB_T + NECK_GAP = 6.7 mm (clears ~6.0 mm bracket)
NECK_H = 4.8             # Nominal neck thickness (Z = 22.0..26.8) compensating for corner rounding
GUSSET_BACK_R = 2.0      # Convex back-top corner fillet radius (Y = 0.0..2.0)
GUSSET_KNEE_R = 2.0      # Concave fillet radius from horizontal neck top into 45 deg ramp
GUSSET_CUP_R = 3.0       # Concave fillet radius blending 45 deg ramp tangentially into cup wall
GUSSET_SIDE_R = 1.6      # Lateral quarter-round fillet radius along top-left & top-right gusset edges

CUP_Y0 = TAB_T + NECK_GAP        # 6.7 mm
CUP_Y1 = CUP_Y0 + CUP_OUTER_D    # 24.7 mm
CUP_CY = (CUP_Y0 + CUP_Y1) / 2.0  # 15.7 mm


def _cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def triangulate_polygon_2d(pts):
    """
    Ear-clipping triangulator for a simple CCW 2D polygon.
    Returns a list of index triples (i, j, k) in CCW winding order.
    """
    n = len(pts)
    assert n >= 3

    # Verify CCW orientation (positive signed area)
    area2 = 0.0
    for i in range(n):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % n]
        area2 += x0 * y1 - x1 * y0
    assert area2 > 1e-9, f"Polygon must be CCW with positive area (got {area2})"

    def cross2(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    def point_in_tri(p, a, b, c):
        c1 = cross2(a, b, p)
        c2 = cross2(b, c, p)
        c3 = cross2(c, a, p)
        return c1 >= -1e-10 and c2 >= -1e-10 and c3 >= -1e-10

    idx = list(range(n))
    tris = []
    guard = 0
    while len(idx) > 3:
        guard += 1
        assert guard < n * n + 10, "Ear-clipping failed to find an ear"
        found = False
        m = len(idx)
        for k in range(m):
            i_prev = idx[(k - 1) % m]
            i_curr = idx[k]
            i_next = idx[(k + 1) % m]
            a, b, c = pts[i_prev], pts[i_curr], pts[i_next]
            if cross2(a, b, c) <= 1e-10:
                continue  # Reflex or collinear vertex
            has_inside = False
            for j in idx:
                if j in (i_prev, i_curr, i_next):
                    continue
                if point_in_tri(pts[j], a, b, c):
                    has_inside = True
                    break
            if not has_inside:
                tris.append((i_prev, i_curr, i_next))
                idx.pop(k)
                found = True
                break
        if not found:
            # Handle collinear boundary vertex fallback
            for k in range(m):
                i_prev = idx[(k - 1) % m]
                i_curr = idx[k]
                i_next = idx[(k + 1) % m]
                if abs(cross2(pts[i_prev], pts[i_curr], pts[i_next])) <= 1e-10:
                    idx.pop(k)
                    found = True
                    break
            assert found, "Could not triangulate 2D polygon"
    tris.append((idx[0], idx[1], idx[2]))
    return tris


def build_gusset_spine_yz(n_back=8, n_knee=6, n_cup=8):
    """
    Build the smooth C1-continuous (Y, Z) upper spine of the neck and gusset
    from (Y = 0.0, Z = TAB_LEN + NECK_H - GUSSET_BACK_R) to (Y = CUP_Y0, Z = z_gusset_top).
    """
    z_neck_top = TAB_LEN + NECK_H
    t225 = math.tan(math.pi / 8.0)

    # Virtual intersection of horizontal top (Z = z_neck_top) and 45 deg gusset ramp:
    # Placed so the concave knee fillet starts directly tangent to the back-top convex arc.
    d_knee = GUSSET_KNEE_R * t225
    y_knee = GUSSET_BACK_R + d_knee

    # Virtual intersection of 45 deg gusset ramp with vertical cup back wall (Y = CUP_Y0):
    z_cup_virt = z_neck_top + (CUP_Y0 - y_knee)
    d_cup = GUSSET_CUP_R * t225
    z_gusset_top = z_cup_virt + d_cup

    # Verify non-overlapping arcs along the 45 deg ramp
    y_k1 = y_knee + d_knee / math.sqrt(2.0)
    y_c0 = CUP_Y0 - d_cup / math.sqrt(2.0)
    assert y_c0 >= y_k1 - 1e-6, f"Knee and cup fillets overlap: y_k1={y_k1:.3f}, y_c0={y_c0:.3f}"

    pts = []

    # 1. Convex back-top arc: center (GUSSET_BACK_R, z_neck_top - GUSSET_BACK_R), angle pi -> pi/2
    cy1, cz1 = GUSSET_BACK_R, z_neck_top - GUSSET_BACK_R
    for i in range(n_back + 1):
        a = math.pi - (math.pi / 2.0) * i / n_back
        pts.append((cy1 + GUSSET_BACK_R * math.cos(a), cz1 + GUSSET_BACK_R * math.sin(a)))

    # 2. Concave lower knee arc: center (GUSSET_BACK_R, z_neck_top + GUSSET_KNEE_R), angle -pi/2 -> -pi/4
    cy2, cz2 = GUSSET_BACK_R, z_neck_top + GUSSET_KNEE_R
    for i in range(1, n_knee + 1):
        a = -math.pi / 2.0 + (math.pi / 4.0) * i / n_knee
        pts.append((cy2 + GUSSET_KNEE_R * math.cos(a), cz2 + GUSSET_KNEE_R * math.sin(a)))

    # 3. Concave upper cup-wall blend arc: center (CUP_Y0 - GUSSET_CUP_R, z_gusset_top), angle -pi/4 -> 0
    cy3, cz3 = CUP_Y0 - GUSSET_CUP_R, z_gusset_top
    for i in range(n_cup + 1):
        a = -math.pi / 4.0 + (math.pi / 4.0) * i / n_cup
        p = (cy3 + GUSSET_CUP_R * math.cos(a), cz3 + GUSSET_CUP_R * math.sin(a))
        if math.hypot(p[0] - pts[-1][0], p[1] - pts[-1][1]) > 1e-6:
            pts.append(p)

    # Snap exact endpoints to avoid floating-point drift
    pts[0] = (0.0, z_neck_top - GUSSET_BACK_R)
    pts[-1] = (CUP_Y0, z_gusset_top)
    return pts, z_gusset_top


def build_gusset_arch_xdz(n_side=6):
    """
    Build the transverse (X, dZ) rounded-shoulder profile across the neck/gusset width
    from X = -TAB_W/2 to X = +TAB_W/2, including exact rib breakpoints X = +-RIB_W/2.
    """
    hx = TAB_W / 2.0
    hr = RIB_W / 2.0
    r = GUSSET_SIDE_R
    assert hx - r > hr + 1e-6, "GUSSET_SIDE_R must leave flat crest across center rib width"

    arch = []
    # Left quarter-round: angle pi -> pi/2 (X: -hx -> -hx + r, dZ: -r -> 0)
    for i in range(n_side + 1):
        a = math.pi - (math.pi / 2.0) * i / n_side
        arch.append(((-hx + r) + r * math.cos(a), r * (math.sin(a) - 1.0)))

    # Exact rib split breakpoints on flat crest (dZ = 0.0)
    arch.append((-hr, 0.0))
    arch.append((+hr, 0.0))

    # Right quarter-round: angle pi/2 -> 0 (X: +hx - r -> +hx, dZ: 0 -> -r)
    for i in range(n_side + 1):
        a = (math.pi / 2.0) * (1.0 - i / n_side)
        arch.append(((+hx - r) + r * math.cos(a), r * (math.sin(a) - 1.0)))

    # Snap exact outer endpoints
    arch[0] = (-hx, -r)
    arch[-1] = (+hx, -r)
    return arch


class MeshBuilder:
    """Watertight triangle mesh builder with vertex welding and manifold verification."""

    def __init__(self, tol=1e-6):
        self.tol = tol
        self.verts = []
        self.vmap = {}
        self.faces = []

    def v(self, x, y, z):
        key = (round(x / self.tol), round(y / self.tol), round(z / self.tol))
        idx = self.vmap.get(key)
        if idx is None:
            idx = len(self.verts)
            self.verts.append((float(x), float(y), float(z)))
            self.vmap[key] = idx
        return idx

    def tri(self, i0, i1, i2):
        if i0 == i1 or i1 == i2 or i2 == i0:
            return
        self.faces.append((i0, i1, i2))

    def quad(self, i0, i1, i2, i3):
        # Right-hand rule: (i0, i1, i2) and (i0, i2, i3)
        self.tri(i0, i1, i2)
        self.tri(i0, i2, i3)

    def quad_pts(self, p0, p1, p2, p3):
        self.quad(self.v(*p0), self.v(*p1), self.v(*p2), self.v(*p3))

    def tri_pts(self, p0, p1, p2):
        self.tri(self.v(*p0), self.v(*p1), self.v(*p2))

    def verify_manifold(self, expected_genus=1):
        """Verify zero boundary edges, zero non-manifold edges, outward normals, and Euler characteristic."""
        directed = defaultdict(int)
        for a, b, c in self.faces:
            directed[(a, b)] += 1
            directed[(b, c)] += 1
            directed[(c, a)] += 1

        bad_dup = [e for e, cnt in directed.items() if cnt != 1]
        bad_open = [e for e in directed if (e[1], e[0]) not in directed]

        V = len(self.verts)
        F = len(self.faces)
        E = len(directed) // 2
        euler = V - E + F
        expected_euler = 2 - 2 * expected_genus

        vol = 0.0
        bmin = [float("inf")] * 3
        bmax = [float("-inf")] * 3
        for vx, vy, vz in self.verts:
            if vx < bmin[0]: bmin[0] = vx
            if vy < bmin[1]: bmin[1] = vy
            if vz < bmin[2]: bmin[2] = vz
            if vx > bmax[0]: bmax[0] = vx
            if vy > bmax[1]: bmax[1] = vy
            if vz > bmax[2]: bmax[2] = vz

        for a, b, c in self.faces:
            vol += _dot(self.verts[a], _cross(self.verts[b], self.verts[c])) / 6.0

        assert len(bad_dup) == 0, f"Duplicate directed edges: {len(bad_dup)}"
        assert len(bad_open) == 0, f"Open/non-manifold edges: {len(bad_open)}"
        assert euler == expected_euler, f"Euler V-E+F={euler}, expected {expected_euler} (V={V}, E={E}, F={F})"
        assert vol > 0, f"Inverted normals! Signed volume = {vol:.2f} mm^3"

        return {
            "vertices": V,
            "edges": E,
            "faces": F,
            "euler": euler,
            "volume_mm3": float(vol),
            "volume_cm3": float(vol / 1000.0),
            "est_petg_grams": float(vol / 1000.0 * 1.27),
            "bbox_min": bmin,
            "bbox_max": bmax,
            "size": [bmax[i] - bmin[i] for i in range(3)],
        }

    def write_binary_stl(self, path, header_text="Zojirushi Paddle Holder Rev F"):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        header = header_text.encode("ascii")[:80].ljust(80, b"\x00")
        with open(path, "wb") as f:
            f.write(header)
            f.write(struct.pack("<I", len(self.faces)))
            for a, b, c in self.faces:
                p0, p1, p2 = self.verts[a], self.verts[b], self.verts[c]
                n = _cross(_sub(p1, p0), _sub(p2, p0))
                ln = math.sqrt(_dot(n, n))
                if ln > 0.0:
                    n = (n[0] / ln, n[1] / ln, n[2] / ln)
                else:
                    n = (0.0, 0.0, 0.0)
                f.write(struct.pack(
                    "<12fH",
                    n[0], n[1], n[2],
                    p0[0], p0[1], p0[2],
                    p1[0], p1[1], p1[2],
                    p2[0], p2[1], p2[2],
                    0,
                ))


def build_paddle_holder(cup_height=CUP_HEIGHT):
    """Build the complete watertight Rev F paddle holder mesh with rounded upper gusset."""
    mb = MeshBuilder()

    # Build smooth rounded upper gusset spine (YZ) and rounded lateral arch (X, dZ)
    spine_yz, z_gusset_top = build_gusset_spine_yz()
    arch_xdz = build_gusset_arch_xdz()
    P = len(arch_xdz)
    M = len(spine_yz)

    x_tab_l = -TAB_W / 2.0   # -5.2
    x_rib_l = -RIB_W / 2.0   # -1.6
    x_rib_r = +RIB_W / 2.0   # +1.6
    x_tab_r = +TAB_W / 2.0   # +5.2

    back_xs = [x for x, _ in arch_xdz]

    # Build 3 matching CCW loops with IDENTICAL vertex count!
    def structured_loop(w, d, r, splits_x):
        hx, hy = w / 2.0, d / 2.0
        r = min(r, hx, hy)
        n_arc = 12
        pts = []
        # Back edge: left to right with interior split points scaled proportionally
        xl, xr = -hx + r, hx - r
        pts.append((xl, CUP_CY - hy))
        for xs in splits_x:
            pts.append((xs, CUP_CY - hy))
        pts.append((xr, CUP_CY - hy))
        # Back-right arc (-90 -> 0)
        for i in range(1, n_arc + 1):
            a = -math.pi / 2.0 + (math.pi / 2.0) * i / n_arc
            pts.append((hx - r + r * math.cos(a), CUP_CY - hy + r + r * math.sin(a)))
        # Front-right arc (0 -> 90)
        for i in range(1, n_arc + 1):
            a = (math.pi / 2.0) * i / n_arc
            pts.append((hx - r + r * math.cos(a), CUP_CY + hy - r + r * math.sin(a)))
        # Front edge: right to left
        pts.append((-hx + r, CUP_CY + hy))
        # Front-left arc (90 -> 180)
        for i in range(1, n_arc + 1):
            a = math.pi / 2.0 + (math.pi / 2.0) * i / n_arc
            pts.append((-hx + r + r * math.cos(a), CUP_CY + hy - r + r * math.sin(a)))
        # Back-left arc (180 -> 270, excluding endpoint which is pts[0])
        for i in range(1, n_arc):
            a = math.pi + (math.pi / 2.0) * i / n_arc
            pts.append((-hx + r + r * math.cos(a), CUP_CY - hy + r + r * math.sin(a)))
        return pts

    inner_w = CUP_OUTER_W - 2 * WALL  # 26.0
    inner_d = CUP_OUTER_D - 2 * WALL  # 12.0
    outer_splits = back_xs
    inner_splits = [x * ((inner_w / 2 - INNER_R) / (CUP_OUTER_W / 2 - OUTER_R)) for x in back_xs]
    drain_splits = [x * ((DRAIN_W / 2 - DRAIN_R) / (CUP_OUTER_W / 2 - OUTER_R)) for x in back_xs]

    loop_outer = structured_loop(CUP_OUTER_W, CUP_OUTER_D, OUTER_R, outer_splits)
    loop_inner = structured_loop(inner_w, inner_d, INNER_R, inner_splits)
    loop_drain = structured_loop(DRAIN_W, DRAIN_D, DRAIN_R, drain_splits)
    N = len(loop_outer)
    assert len(loop_inner) == N and len(loop_drain) == N

    # Portal spans edge indices i = 1 .. P-1 on loop_outer (from x=-5.2 to x=+5.2)
    portal_edges = set(range(1, P))

    # --- 1. CUP OUTER WALL ---
    # Split Z at [0.0, z_neck_bot, z_arch_side, z_gusset_top, cup_height] so side caps and
    # upper arch spandrels stitch vertex-for-vertex with zero T-junctions.
    z_neck_bot = TAB_LEN                        # 22.0
    z_arch_side = z_gusset_top - GUSSET_SIDE_R  # ~30.314
    assert cup_height > z_gusset_top + 0.5, f"cup_height ({cup_height}) must exceed z_gusset_top ({z_gusset_top:.2f})"
    z_levels = [0.0, z_neck_bot, z_arch_side, z_gusset_top, cup_height]

    for zi in range(len(z_levels) - 1):
        z0, z1 = z_levels[zi], z_levels[zi + 1]
        for i in range(N):
            j = (i + 1) % N
            x0, y0 = loop_outer[i]
            x1, y1 = loop_outer[j]
            if zi == 1 and i in portal_edges:
                # Open portal below the rounded gusset arch
                continue
            if zi == 2 and i in portal_edges:
                # Upper spandrels on cup back wall between rounded arch and z_gusset_top
                k = i - 1
                za = z_gusset_top + arch_xdz[k][1]
                zb = z_gusset_top + arch_xdz[k + 1][1]
                mb.quad_pts((x0, y0, za), (x1, y1, zb), (x1, y1, z1), (x0, y0, z1))
                continue
            # Standard outer wall quad (outward normal)
            mb.quad_pts((x0, y0, z0), (x1, y1, z0), (x1, y1, z1), (x0, y0, z1))

    # --- 2. CUP TOP RIM (Z = cup_height, outward normal +Z) ---
    for i in range(N):
        j = (i + 1) % N
        ox0, oy0 = loop_outer[i]
        ox1, oy1 = loop_outer[j]
        ix0, iy0 = loop_inner[i]
        ix1, iy1 = loop_inner[j]
        mb.quad_pts((ox0, oy0, cup_height), (ox1, oy1, cup_height),
                    (ix1, iy1, cup_height), (ix0, iy0, cup_height))

    # --- 3. CUP INNER CAVITY WALL (Z = FLOOR_WALL_Z..cup_height) ---
    for i in range(N):
        j = (i + 1) % N
        ix0, iy0 = loop_inner[i]
        ix1, iy1 = loop_inner[j]
        mb.quad_pts((ix0, iy0, cup_height), (ix1, iy1, cup_height),
                    (ix1, iy1, FLOOR_WALL_Z), (ix0, iy0, FLOOR_WALL_Z))

    # --- 4. SLANTED INTERNAL DRAIN FLOOR (Z = 4.5 -> 2.0) ---
    for i in range(N):
        j = (i + 1) % N
        ix0, iy0 = loop_inner[i]
        ix1, iy1 = loop_inner[j]
        dx0, dy0 = loop_drain[i]
        dx1, dy1 = loop_drain[j]
        mb.quad_pts((ix0, iy0, FLOOR_WALL_Z), (ix1, iy1, FLOOR_WALL_Z),
                    (dx1, dy1, FLOOR_DRAIN_Z), (dx0, dy0, FLOOR_DRAIN_Z))

    # --- 5. DRAIN SLOT VERTICAL WALL (Z = 0.0..2.0) ---
    for i in range(N):
        j = (i + 1) % N
        dx0, dy0 = loop_drain[i]
        dx1, dy1 = loop_drain[j]
        mb.quad_pts((dx0, dy0, FLOOR_DRAIN_Z), (dx1, dy1, FLOOR_DRAIN_Z),
                    (dx1, dy1, 0.0), (dx0, dy0, 0.0))

    # --- 6. FLAT OUTER CUP BASE (Z = 0.0, outward normal -Z) ---
    for i in range(N):
        j = (i + 1) % N
        ox0, oy0 = loop_outer[i]
        ox1, oy1 = loop_outer[j]
        dx0, dy0 = loop_drain[i]
        dx1, dy1 = loop_drain[j]
        mb.quad_pts((ox1, oy1, 0.0), (ox0, oy0, 0.0),
                    (dx0, dy0, 0.0), (dx1, dy1, 0.0))

    # ==========================================================================
    # 7. MOUNTING TAB + FULL-HEIGHT CENTER RIB + ROUNDED NECK & UPPER GUSSET
    # ==========================================================================
    y_back = 0.0
    y_chamf = TAB_T - TAB_CHAMFER  # 1.4
    y_tab = TAB_T                  # 2.4
    y_rib = TAB_T + RIB_H          # 3.2
    y_cup = CUP_Y0                 # 6.7

    # 7a. Smooth 3D lofted upper surface of neck & gusset: P(s, k) = (x_k, y_s, z_s + dz_k)
    #     Every face has nz >= 0 (100% support-free) and is C1-tangent to all 4 walls.
    for s in range(M - 1):
        y0, z0 = spine_yz[s]
        y1, z1 = spine_yz[s + 1]
        for k in range(P - 1):
            x0, dz0 = arch_xdz[k]
            x1, dz1 = arch_xdz[k + 1]
            p00 = (x0, y0, z0 + dz0)
            p01 = (x1, y0, z0 + dz1)
            p11 = (x1, y1, z1 + dz1)
            p10 = (x0, y1, z1 + dz0)
            mb.quad_pts(p00, p01, p11, p10)

    # 7b. Tab back wall (Y = 0.0), bottom, lead-in chamfer, front face, rib, & neck underside
    z_spine_0 = spine_yz[0][1]

    def sweep_chain(x0, x1, chain):
        for idx_c in range(len(chain) - 1):
            ya, za = chain[idx_c]
            yb, zb = chain[idx_c + 1]
            mb.quad_pts((x0, ya, za), (x0, yb, zb), (x1, yb, zb), (x1, ya, za))

    lower_chain = [
        (y_back, 0.0),
        (y_chamf, 0.0),
        (y_tab, TAB_CHAMFER),
        (y_tab, RIB_LEAD_Z),
    ]
    wing_rest = [(y_tab, RIB_LEAD_Z), (y_tab, z_neck_bot), (y_rib, z_neck_bot), (y_cup, z_neck_bot)]
    rib_rest = [(y_tab, RIB_LEAD_Z), (y_rib, RIB_BOT_Z), (y_rib, z_neck_bot), (y_cup, z_neck_bot)]

    for k in range(P - 1):
        x0, dz0 = arch_xdz[k]
        x1, dz1 = arch_xdz[k + 1]
        # Back wall (Y = 0.0) up to curved arch at s = 0 (outward normal -Y)
        mb.quad_pts(
            (x0, y_back, z_spine_0 + dz0),
            (x0, y_back, 0.0),
            (x1, y_back, 0.0),
            (x1, y_back, z_spine_0 + dz1),
        )
        # Bottom + chamfer + lower front
        sweep_chain(x0, x1, lower_chain)
        # Upper front + neck underside (center rib vs. left/right wings)
        if x0 >= x_rib_l - 1e-6 and x1 <= x_rib_r + 1e-6:
            sweep_chain(x0, x1, rib_rest)
        else:
            sweep_chain(x0, x1, wing_rest)

    # 7c. Center rib side cheeks at X = -1.6 (-X normal) and X = +1.6 (+X normal)
    mb.quad_pts(
        (x_rib_l, y_tab, RIB_LEAD_Z),
        (x_rib_l, y_tab, z_neck_bot),
        (x_rib_l, y_rib, z_neck_bot),
        (x_rib_l, y_rib, RIB_BOT_Z),
    )
    mb.quad_pts(
        (x_rib_r, y_tab, RIB_LEAD_Z),
        (x_rib_r, y_rib, RIB_BOT_Z),
        (x_rib_r, y_rib, z_neck_bot),
        (x_rib_r, y_tab, z_neck_bot),
    )

    # 7d. Outer left (X = -5.2) and right (X = +5.2) planar side caps
    #     CCW boundary loop in (Y, Z) matches every boundary vertex exactly.
    side_poly_yz = [
        (y_back, 0.0),
        (y_chamf, 0.0),
        (y_tab, TAB_CHAMFER),
        (y_tab, RIB_LEAD_Z),
        (y_tab, z_neck_bot),
        (y_rib, z_neck_bot),
        (y_cup, z_neck_bot),
    ]
    # Add upper rounded spine shifted by -GUSSET_SIDE_R in reverse (from Y=6.7 back to Y=0.0)
    for y_s, z_s in reversed(spine_yz):
        side_poly_yz.append((y_s, z_s - GUSSET_SIDE_R))

    side_tris_idx = triangulate_polygon_2d(side_poly_yz)
    for ia, ib, ic in side_tris_idx:
        ya, za = side_poly_yz[ia]
        yb, zb = side_poly_yz[ib]
        yc, zc = side_poly_yz[ic]
        # +X cap (right): CCW in (Y, Z) yields outward normal +X
        mb.tri_pts((x_tab_r, ya, za), (x_tab_r, yb, zb), (x_tab_r, yc, zc))
        # -X cap (left): reversed winding yields outward normal -X
        mb.tri_pts((x_tab_l, ya, za), (x_tab_l, yc, zc), (x_tab_l, yb, zb))

    return mb


def main():
    repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    models_dir = os.path.join(repo_root, "models")
    os.makedirs(models_dir, exist_ok=True)

    # 1. Full Rev F paddle holder (60.0 mm tall)
    full_mesh = build_paddle_holder(cup_height=CUP_HEIGHT)
    full_stats = full_mesh.verify_manifold(expected_genus=1)
    full_path = os.path.join(models_dir, "zojirushi_paddle_holder.stl")
    full_mesh.write_binary_stl(full_path, "Zojirushi Rice Cooker Paddle Holder Rev F (32x24.7x60mm)")
    print("Generated:", full_path)
    print("  Verified watertight manifold:", full_stats)

    # 2. Quick clip fit-test coupon (34.0 mm tall — includes full tab, rib, neck, rounded gusset, and slanted floor)
    test_mesh = build_paddle_holder(cup_height=34.0)
    test_stats = test_mesh.verify_manifold(expected_genus=1)
    test_path = os.path.join(models_dir, "zojirushi_clip_fit_test.stl")
    test_mesh.write_binary_stl(test_path, "Zojirushi Paddle Holder Rev F Clip Fit Test (34mm H)")
    print("Generated:", test_path)
    print("  Verified watertight manifold:", test_stats)


if __name__ == "__main__":
    main()
