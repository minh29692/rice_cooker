#!/usr/bin/env python3
"""
Parametric watertight binary STL generator for the Zojirushi Rice Cooker Paddle Holder (Rev H).

All dimensions are in millimeters (mm), oriented upright for support-free FDM printing
(flat cup base + tab bottom on build plate at Z = 0.0 mm).

Rev H upgrades over Rev G (tailored to measured 18.8 x 8.5 mm paddle handle):
  - Slimmer, low-rattle paddle pocket:
      * Cup inner pocket: 21.0 x 10.5 mm (was 26.0 x 12.0 mm) — gives ~1.1 mm/side width
        clearance and ~1.0 mm/side depth clearance for an 18.8 x 8.5 mm handle (~2.2 deg lean)
      * Cup outer footprint: 27.0 x 16.5 mm (23.2 mm total depth from cooker wall),
        lowering cup weight and moving center of gravity closer to the cooker wall
      * Proportional stadium drain slot: 10.0 x 5.0 mm (slanted floor ~24 deg sides / ~42 deg front-back)
  - Retains all Rev G mounting upgrades: 2-stage tapered snug-fit tab (11.2 -> 11.7 -> 12.1 mm),
    2.35 mm base + 3.6 x 1.2 mm center rib, and Rev F rounded upper gusset (R2/R2/R3 + R1.6 sides).

Outputs:
  - models/zojirushi_paddle_holder.stl   (Full Rev H holder: 27.0 x 23.2 x 60.0 mm)
  - models/zojirushi_clip_fit_test.stl   (Ultra-tiny 2-min clip fit test: 12.1 x 9.7 x 15.0 mm, ~1.3 g)
"""

import math
import os
import struct
from collections import defaultdict

# ==============================================================================
# PARAMETRIC DIMENSIONS (Rev H — Tailored 21.0x10.5 Pocket, Snug Tapered Tab, Rounded Gusset)
# ==============================================================================
CUP_OUTER_W = 27.0       # X: [-13.5, +13.5] (inner width 21.0 mm for 18.8 mm paddle)
CUP_OUTER_D = 16.5       # Y: [6.7, 23.2]    (inner depth 10.5 mm for 8.5 mm paddle)
CUP_HEIGHT = 60.0        # Z: [0.0, 60.0]
WALL = 3.0               # Inner cup: 21.0 x 10.5 mm
OUTER_R = 3.5            # Outer corner radius
INNER_R = 2.0            # Inner corner radius

DRAIN_W = 10.0           # Bottom drain slot width
DRAIN_D = 5.0            # Bottom drain slot depth
DRAIN_R = 2.5            # Full stadium radius (DRAIN_D / 2)
FLOOR_DRAIN_Z = 2.0      # Floor thickness at drain rim
FLOOR_WALL_Z = 4.5       # Floor height at inner walls (slanted drain basin)

# 2-stage tapered mounting tab for ruler-verified 11.8-12.0 mm inner bracket slot
TAB_W_BOT = 11.2         # Width at Z = 0.0 mm (easy lead-in, forgives elephant's foot)
TAB_W_MID = 11.7         # Width at Z = TAB_TAPER_Z (20.0 mm) — 0.7 deg main taper
TAB_W_TOP = 12.1         # Width at Z = TAB_LEN (22.0 mm) & neck/gusset — 5.7 deg snug-lock
TAB_TAPER_Z = 20.0       # Z height where snug-lock top taper starts
TAB_W = TAB_W_TOP        # Top/neck width alias (12.1 mm)
TAB_T = 2.35             # Base thickness (clears verified 2.5-2.6 mm end corners)
TAB_LEN = 22.0           # Drops 22.0 mm below bracket top (clears 30 mm countertop)
TAB_CHAMFER = 1.0        # 1.0 mm x 45 deg bottom front lead-in chamfer

RIB_W = 3.6              # Center alignment rib width (fits verified ~5.4 mm center recess)
RIB_H = 1.2              # Protrusion past TAB_T (3.55 mm total inside 3.96 mm recess)
RIB_LEAD_Z = 1.5         # Start of 45 deg rib lead-in ramp (Y = 2.35)
RIB_BOT_Z = RIB_LEAD_Z + RIB_H  # 2.7 mm (full rib depth reached cleanly at 45 deg)

NECK_GAP = 4.35          # Cup back wall at Y = TAB_T + NECK_GAP = 6.70 mm (clears ~6.0 mm bracket)
NECK_H = 4.8             # Nominal neck thickness (Z = 22.0..26.8) compensating for corner rounding
GUSSET_BACK_R = 2.0      # Convex back-top corner fillet radius (Y = 0.0..2.0)
GUSSET_KNEE_R = 2.0      # Concave fillet radius from horizontal neck top into 45 deg ramp
GUSSET_CUP_R = 3.0       # Concave fillet radius blending 45 deg ramp tangentially into cup wall
GUSSET_SIDE_R = 1.6      # Lateral quarter-round fillet radius along top-left & top-right gusset edges

CUP_Y0 = TAB_T + NECK_GAP        # 6.70 mm
CUP_Y1 = CUP_Y0 + CUP_OUTER_D    # 24.70 mm
CUP_CY = (CUP_Y0 + CUP_Y1) / 2.0  # 15.70 mm


def tab_half_width(z):
    """Piecewise-linear half-width of the 2-stage tapered mounting tab at height z."""
    if z <= 0.0:
        return TAB_W_BOT / 2.0
    if z <= TAB_TAPER_Z:
        t = z / TAB_TAPER_Z
        return (TAB_W_BOT + (TAB_W_MID - TAB_W_BOT) * t) / 2.0
    if z <= TAB_LEN:
        t = (z - TAB_TAPER_Z) / (TAB_LEN - TAB_TAPER_Z)
        return (TAB_W_MID + (TAB_W_TOP - TAB_W_MID) * t) / 2.0
    return TAB_W_TOP / 2.0


def map_taper_x(x_top, z):
    """
    Map a top-width X coordinate (at Z = TAB_LEN) to its tapered X coordinate at height z.
    Center rib coordinates (|x_top| <= RIB_W/2) stay strictly vertical; left & right wings
    scale linearly to +-tab_half_width(z).
    """
    hr = RIB_W / 2.0
    if abs(x_top) <= hr + 1e-9:
        return x_top
    hx_top = TAB_W_TOP / 2.0
    hx_z = tab_half_width(z)
    sign = -1.0 if x_top < 0.0 else 1.0
    frac = (abs(x_top) - hr) / (hx_top - hr)
    return sign * (hr + frac * (hx_z - hr))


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
                continue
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

    d_knee = GUSSET_KNEE_R * t225
    y_knee = GUSSET_BACK_R + d_knee

    z_cup_virt = z_neck_top + (CUP_Y0 - y_knee)
    d_cup = GUSSET_CUP_R * t225
    z_gusset_top = z_cup_virt + d_cup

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

    pts[0] = (0.0, z_neck_top - GUSSET_BACK_R)
    pts[-1] = (CUP_Y0, z_gusset_top)
    return pts, z_gusset_top


def build_gusset_arch_xdz(n_side=6):
    """
    Build the transverse (X, dZ) rounded-shoulder profile across the neck/gusset width
    from X = -TAB_W_TOP/2 to X = +TAB_W_TOP/2, including exact rib breakpoints X = +-RIB_W/2.
    """
    hx = TAB_W_TOP / 2.0
    hr = RIB_W / 2.0
    r = GUSSET_SIDE_R
    assert hx - r > hr + 1e-6, "GUSSET_SIDE_R must leave flat crest across center rib width"

    arch = []
    for i in range(n_side + 1):
        a = math.pi - (math.pi / 2.0) * i / n_side
        arch.append(((-hx + r) + r * math.cos(a), r * (math.sin(a) - 1.0)))

    arch.append((-hr, 0.0))
    arch.append((+hr, 0.0))

    for i in range(n_side + 1):
        a = (math.pi / 2.0) * (1.0 - i / n_side)
        arch.append(((+hx - r) + r * math.cos(a), r * (math.sin(a) - 1.0)))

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

    def write_binary_stl(self, path, header_text="Zojirushi Paddle Holder Rev H"):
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
    """Build the complete watertight Rev G paddle holder mesh with tapered snug-fit tab and rounded gusset."""
    mb = MeshBuilder()

    spine_yz, z_gusset_top = build_gusset_spine_yz()
    arch_xdz = build_gusset_arch_xdz()
    P = len(arch_xdz)
    M = len(spine_yz)

    x_tab_l_top = -TAB_W_TOP / 2.0  # -6.05
    x_tab_r_top = +TAB_W_TOP / 2.0  # +6.05
    x_rib_l = -RIB_W / 2.0          # -1.80
    x_rib_r = +RIB_W / 2.0          # +1.80

    back_xs = [x for x, _ in arch_xdz]

    def structured_loop(w, d, r, splits_x):
        hx, hy = w / 2.0, d / 2.0
        r = min(r, hx, hy)
        n_arc = 12
        pts = []
        xl, xr = -hx + r, hx - r
        pts.append((xl, CUP_CY - hy))
        for xs in splits_x:
            pts.append((xs, CUP_CY - hy))
        pts.append((xr, CUP_CY - hy))
        for i in range(1, n_arc + 1):
            a = -math.pi / 2.0 + (math.pi / 2.0) * i / n_arc
            pts.append((hx - r + r * math.cos(a), CUP_CY - hy + r + r * math.sin(a)))
        for i in range(1, n_arc + 1):
            a = (math.pi / 2.0) * i / n_arc
            pts.append((hx - r + r * math.cos(a), CUP_CY + hy - r + r * math.sin(a)))
        pts.append((-hx + r, CUP_CY + hy))
        for i in range(1, n_arc + 1):
            a = math.pi / 2.0 + (math.pi / 2.0) * i / n_arc
            pts.append((-hx + r + r * math.cos(a), CUP_CY + hy - r + r * math.sin(a)))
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

    # Portal spans edge indices i = 1 .. P-1 on loop_outer (from x=-6.05 to x=+6.05)
    portal_edges = set(range(1, P))

    # --- 1. CUP OUTER WALL ---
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
                continue
            if zi == 2 and i in portal_edges:
                k = i - 1
                za = z_gusset_top + arch_xdz[k][1]
                zb = z_gusset_top + arch_xdz[k + 1][1]
                mb.quad_pts((x0, y0, za), (x1, y1, zb), (x1, y1, z1), (x0, y0, z1))
                continue
            mb.quad_pts((x0, y0, z0), (x1, y1, z0), (x1, y1, z1), (x0, y0, z1))

    # --- 2. CUP TOP RIM (Z = cup_height) ---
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

    # --- 6. FLAT OUTER CUP BASE (Z = 0.0) ---
    for i in range(N):
        j = (i + 1) % N
        ox0, oy0 = loop_outer[i]
        ox1, oy1 = loop_outer[j]
        dx0, dy0 = loop_drain[i]
        dx1, dy1 = loop_drain[j]
        mb.quad_pts((ox1, oy1, 0.0), (ox0, oy0, 0.0),
                    (dx0, dy0, 0.0), (dx1, dy1, 0.0))

    # 7. Mounting tab + center rib + rounded upper gusset (shared with clip-only fit test)
    _add_mounting_clip(mb, spine_yz, arch_xdz)
    return mb


def _add_mounting_clip(mb, spine_yz, arch_xdz):
    """Append the 2-stage tapered mounting tab, full-height center rib, neck, and rounded upper gusset."""
    P = len(arch_xdz)
    M = len(spine_yz)

    x_tab_l_top = -TAB_W_TOP / 2.0
    x_tab_r_top = +TAB_W_TOP / 2.0
    x_rib_l = -RIB_W / 2.0
    x_rib_r = +RIB_W / 2.0
    z_neck_bot = TAB_LEN

    y_back = 0.0
    y_chamf = TAB_T - TAB_CHAMFER
    y_tab = TAB_T
    y_rib = TAB_T + RIB_H
    y_cup = CUP_Y0

    # a. Smooth 3D lofted upper surface of neck & gusset (Z >= 22.0, width = TAB_W_TOP)
    for s in range(M - 1):
        y0, z0 = spine_yz[s]
        y1, z1 = spine_yz[s + 1]
        for k in range(P - 1):
            x0, dz0 = arch_xdz[k]
            x1, dz1 = arch_xdz[k + 1]
            mb.quad_pts(
                (x0, y0, z0 + dz0),
                (x1, y0, z0 + dz1),
                (x1, y1, z1 + dz1),
                (x0, y1, z1 + dz0),
            )

    # b. Swept skin for tapered back wall, bottom, chamfer, front face, rib, & flat neck underside
    z_spine_0 = spine_yz[0][1]

    def sweep_tapered_chain(x0_top, x1_top, chain):
        for idx_c in range(len(chain) - 1):
            ya, za = chain[idx_c]
            yb, zb = chain[idx_c + 1]
            xa0 = map_taper_x(x0_top, za)
            xa1 = map_taper_x(x1_top, za)
            xb0 = map_taper_x(x0_top, zb)
            xb1 = map_taper_x(x1_top, zb)
            mb.quad_pts((xa0, ya, za), (xb0, yb, zb), (xb1, yb, zb), (xa1, ya, za))

    back_lower_chain = [
        (y_back, z_neck_bot),
        (y_back, TAB_TAPER_Z),
        (y_back, 0.0),
        (y_chamf, 0.0),
        (y_tab, TAB_CHAMFER),
        (y_tab, RIB_LEAD_Z),
    ]
    wing_rest = [
        (y_tab, RIB_LEAD_Z),
        (y_tab, TAB_TAPER_Z),
        (y_tab, z_neck_bot),
        (y_rib, z_neck_bot),
        (y_cup, z_neck_bot),
    ]
    rib_rest = [
        (y_tab, RIB_LEAD_Z),
        (y_rib, RIB_BOT_Z),
        (y_rib, TAB_TAPER_Z),
        (y_rib, z_neck_bot),
        (y_cup, z_neck_bot),
    ]

    for k in range(P - 1):
        x0, dz0 = arch_xdz[k]
        x1, dz1 = arch_xdz[k + 1]
        mb.quad_pts(
            (x0, y_back, z_spine_0 + dz0),
            (x0, y_back, z_neck_bot),
            (x1, y_back, z_neck_bot),
            (x1, y_back, z_spine_0 + dz1),
        )
        sweep_tapered_chain(x0, x1, back_lower_chain)
        if x0 >= x_rib_l - 1e-6 and x1 <= x_rib_r + 1e-6:
            sweep_tapered_chain(x0, x1, rib_rest)
        else:
            sweep_tapered_chain(x0, x1, wing_rest)

    # c. Center rib side cheeks at X = +-RIB_W/2
    rib_cheek_quads = [
        ((y_tab, RIB_LEAD_Z), (y_tab, TAB_TAPER_Z), (y_rib, TAB_TAPER_Z), (y_rib, RIB_BOT_Z)),
        ((y_tab, TAB_TAPER_Z), (y_tab, z_neck_bot), (y_rib, z_neck_bot), (y_rib, TAB_TAPER_Z)),
    ]
    for p0, p1, p2, p3 in rib_cheek_quads:
        mb.quad_pts((x_rib_l, p0[0], p0[1]), (x_rib_l, p1[0], p1[1]),
                    (x_rib_l, p2[0], p2[1]), (x_rib_l, p3[0], p3[1]))
        mb.quad_pts((x_rib_r, p0[0], p0[1]), (x_rib_r, p3[0], p3[1]),
                    (x_rib_r, p2[0], p2[1]), (x_rib_r, p1[0], p1[1]))

    # d. Outer left & right side walls (3 exact planar panels per side)
    upper_cap_yz = [
        (y_back, z_neck_bot),
        (y_tab, z_neck_bot),
        (y_rib, z_neck_bot),
        (y_cup, z_neck_bot),
    ] + [(y_s, z_s - GUSSET_SIDE_R) for y_s, z_s in reversed(spine_yz)]
    for ia, ib, ic in triangulate_polygon_2d(upper_cap_yz):
        ya, za = upper_cap_yz[ia]
        yb, zb = upper_cap_yz[ib]
        yc, zc = upper_cap_yz[ic]
        mb.tri_pts((x_tab_r_top, ya, za), (x_tab_r_top, yb, zb), (x_tab_r_top, yc, zc))
        mb.tri_pts((x_tab_l_top, ya, za), (x_tab_l_top, yc, zc), (x_tab_l_top, yb, zb))

    hw20 = tab_half_width(TAB_TAPER_Z)
    hw22 = tab_half_width(z_neck_bot)
    mb.quad_pts((+hw20, y_back, TAB_TAPER_Z), (+hw20, y_tab, TAB_TAPER_Z),
                (+hw22, y_tab, z_neck_bot), (+hw22, y_back, z_neck_bot))
    mb.quad_pts((-hw20, y_back, TAB_TAPER_Z), (-hw22, y_back, z_neck_bot),
                (-hw22, y_tab, z_neck_bot), (-hw20, y_tab, TAB_TAPER_Z))

    main_cheek_yz = [
        (y_back, 0.0),
        (y_chamf, 0.0),
        (y_tab, TAB_CHAMFER),
        (y_tab, RIB_LEAD_Z),
        (y_tab, TAB_TAPER_Z),
        (y_back, TAB_TAPER_Z),
    ]
    p0_y, p0_z = main_cheek_yz[0]
    hw0 = tab_half_width(p0_z)
    for idx_m in range(1, len(main_cheek_yz) - 1):
        p1_y, p1_z = main_cheek_yz[idx_m]
        p2_y, p2_z = main_cheek_yz[idx_m + 1]
        hw1, hw2 = tab_half_width(p1_z), tab_half_width(p2_z)
        mb.tri_pts((+hw0, p0_y, p0_z), (+hw1, p1_y, p1_z), (+hw2, p2_y, p2_z))
        mb.tri_pts((-hw0, p0_y, p0_z), (-hw2, p2_y, p2_z), (-hw1, p1_y, p1_z))


def build_clip_fit_test(tab_len=10.0, neck_h=3.0, back_thickness=3.0, pull_lip=2.0):
    """
    Build an ultra-tiny, 2-minute clip-only bracket fit-test piece (no cup, no tall gusset).
    Preserves the exact top `tab_len` (10.0 mm) of the Rev H tapered mounting tab
    (11.5 -> 11.7 -> 12.1 mm snug-lock collar), 2.35 mm base, 3.6 x 1.2 mm center rib,
    and 6.7 mm bracket-front clearance plane, topped with a flat 3.0 mm bridge and a
    2.0 mm pinch lip (12.1 x 9.7 x 15.0 mm total, ~1.3 g PETG, 100% support-free).
    """
    mb = MeshBuilder()

    z_offset = TAB_LEN - tab_len                # 12.0 mm (samples top 10 mm of Rev H taper)
    z_taper = TAB_TAPER_Z - z_offset            # 8.0 mm (top 2 mm snug-lock collar at 8..10 mm)
    z_neck_bot = tab_len                        # 10.0 mm
    z_neck_top = tab_len + neck_h               # 13.0 mm
    z_top = z_neck_top + pull_lip               # 15.0 mm
    assert z_taper > RIB_BOT_Z + 0.5

    def hw_test(z):
        return tab_half_width(z + z_offset)

    def map_x_test(x_top, z):
        hr = RIB_W / 2.0
        if abs(x_top) <= hr + 1e-9:
            return x_top
        hx_top = TAB_W_TOP / 2.0
        hx_z = hw_test(z)
        sign = -1.0 if x_top < 0.0 else 1.0
        frac = (abs(x_top) - hr) / (hx_top - hr)
        return sign * (hr + frac * (hx_z - hr))

    x_l = -TAB_W_TOP / 2.0   # -6.05
    x_rl = -RIB_W / 2.0      # -1.80
    x_rr = +RIB_W / 2.0      # +1.80
    x_r = +TAB_W_TOP / 2.0   # +6.05
    xs = [x_l, x_rl, x_rr, x_r]

    y_back = 0.0
    y_chamf = TAB_T - TAB_CHAMFER  # 1.35
    y_tab = TAB_T                  # 2.35
    y_rib = TAB_T + RIB_H          # 3.55
    y_cup = CUP_Y0                 # 6.70
    y_front = CUP_Y0 + back_thickness  # 9.70

    def sweep_test(x0_top, x1_top, chain):
        for i in range(len(chain) - 1):
            ya, za = chain[i]
            yb, zb = chain[i + 1]
            mb.quad_pts(
                (map_x_test(x0_top, za), ya, za),
                (map_x_test(x0_top, zb), yb, zb),
                (map_x_test(x1_top, zb), yb, zb),
                (map_x_test(x1_top, za), ya, za),
            )

    # 1. Swept skin across the 3 X-strips (left wing, center rib, right wing)
    #    Top of flat neck (Y: 6.7->0 at Z=13) -> back wall -> bottom -> chamfer -> front -> neck underside
    top_back_lower = [
        (y_cup, z_neck_top),
        (y_back, z_neck_top),
        (y_back, z_neck_bot),
        (y_back, z_taper),
        (y_back, 0.0),
        (y_chamf, 0.0),
        (y_tab, TAB_CHAMFER),
        (y_tab, RIB_LEAD_Z),
    ]
    wing_rest = [
        (y_tab, RIB_LEAD_Z),
        (y_tab, z_taper),
        (y_tab, z_neck_bot),
        (y_rib, z_neck_bot),
        (y_cup, z_neck_bot),
    ]
    rib_rest = [
        (y_tab, RIB_LEAD_Z),
        (y_rib, RIB_BOT_Z),
        (y_rib, z_taper),
        (y_rib, z_neck_bot),
        (y_cup, z_neck_bot),
    ]

    for k in range(3):
        x0, x1 = xs[k], xs[k + 1]
        sweep_test(x0, x1, top_back_lower)
        sweep_test(x0, x1, rib_rest if k == 1 else wing_rest)

        # Backing grip bar faces on Y = y_cup (-Y normal), Y = y_front (+Y normal), top (+Z), bottom (-Z)
        mb.quad_pts((x0, y_cup, 0.0), (x1, y_cup, 0.0), (x1, y_cup, z_neck_bot), (x0, y_cup, z_neck_bot))
        mb.quad_pts((x0, y_cup, z_neck_top), (x1, y_cup, z_neck_top), (x1, y_cup, z_top), (x0, y_cup, z_top))
        for za, zb in [(0.0, z_neck_bot), (z_neck_bot, z_neck_top), (z_neck_top, z_top)]:
            mb.quad_pts((x1, y_front, za), (x0, y_front, za), (x0, y_front, zb), (x1, y_front, zb))
        mb.quad_pts((x0, y_cup, z_top), (x1, y_cup, z_top), (x1, y_front, z_top), (x0, y_front, z_top))
        mb.quad_pts((x1, y_cup, 0.0), (x0, y_cup, 0.0), (x0, y_front, 0.0), (x1, y_front, 0.0))

    # 2. Center rib side cheeks at X = +-RIB_W/2
    for p0, p1, p2, p3 in [
        ((y_tab, RIB_LEAD_Z), (y_tab, z_taper), (y_rib, z_taper), (y_rib, RIB_BOT_Z)),
        ((y_tab, z_taper), (y_tab, z_neck_bot), (y_rib, z_neck_bot), (y_rib, z_taper)),
    ]:
        mb.quad_pts((x_rl, p0[0], p0[1]), (x_rl, p1[0], p1[1]), (x_rl, p2[0], p2[1]), (x_rl, p3[0], p3[1]))
        mb.quad_pts((x_rr, p0[0], p0[1]), (x_rr, p3[0], p3[1]), (x_rr, p2[0], p2[1]), (x_rr, p1[0], p1[1]))

    # 3. Backing bar left (-X) and right (+X) side walls
    for za, zb in [(0.0, z_neck_bot), (z_neck_bot, z_neck_top), (z_neck_top, z_top)]:
        mb.quad_pts((x_r, y_cup, za), (x_r, y_front, za), (x_r, y_front, zb), (x_r, y_cup, zb))
        mb.quad_pts((x_l, y_front, za), (x_l, y_cup, za), (x_l, y_cup, zb), (x_l, y_front, zb))

    # 4. Flat neck side caps (X = +-TAB_W_TOP/2, Z = 10..13, split along bottom at y_tab and y_rib)
    neck_cap_yz = [
        (y_back, z_neck_bot),
        (y_tab, z_neck_bot),
        (y_rib, z_neck_bot),
        (y_cup, z_neck_bot),
        (y_cup, z_neck_top),
        (y_back, z_neck_top),
    ]
    for ia, ib, ic in triangulate_polygon_2d(neck_cap_yz):
        ya, za = neck_cap_yz[ia]
        yb, zb = neck_cap_yz[ib]
        yc, zc = neck_cap_yz[ic]
        mb.tri_pts((x_r, ya, za), (x_r, yb, zb), (x_r, yc, zc))
        mb.tri_pts((x_l, ya, za), (x_l, yc, zc), (x_l, yb, zb))

    # 5. Snug-lock taper side cheek (Z = 8..10, 5.7 deg)
    hw_t = hw_test(z_taper)
    hw_n = hw_test(z_neck_bot)
    mb.quad_pts((+hw_t, y_back, z_taper), (+hw_t, y_tab, z_taper), (+hw_n, y_tab, z_neck_bot), (+hw_n, y_back, z_neck_bot))
    mb.quad_pts((-hw_t, y_back, z_taper), (-hw_n, y_back, z_neck_bot), (-hw_n, y_tab, z_neck_bot), (-hw_t, y_tab, z_taper))

    # 6. Main tab taper side cheek (Z = 0..8, 0.7 deg convex fan)
    main_yz = [
        (y_back, 0.0),
        (y_chamf, 0.0),
        (y_tab, TAB_CHAMFER),
        (y_tab, RIB_LEAD_Z),
        (y_tab, z_taper),
        (y_back, z_taper),
    ]
    p0_y, p0_z = main_yz[0]
    hw0 = hw_test(p0_z)
    for i in range(1, len(main_yz) - 1):
        p1_y, p1_z = main_yz[i]
        p2_y, p2_z = main_yz[i + 1]
        hw1, hw2 = hw_test(p1_z), hw_test(p2_z)
        mb.tri_pts((+hw0, p0_y, p0_z), (+hw1, p1_y, p1_z), (+hw2, p2_y, p2_z))
        mb.tri_pts((-hw0, p0_y, p0_z), (-hw2, p2_y, p2_z), (-hw1, p1_y, p1_z))

    return mb


def main():
    repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    models_dir = os.path.join(repo_root, "models")
    os.makedirs(models_dir, exist_ok=True)

    # 1. Full Rev H paddle holder (60.0 mm tall, genus-1 with drain hole)
    full_mesh = build_paddle_holder(cup_height=CUP_HEIGHT)
    full_stats = full_mesh.verify_manifold(expected_genus=1)
    full_path = os.path.join(models_dir, "zojirushi_paddle_holder.stl")
    full_mesh.write_binary_stl(full_path, "Zojirushi Rice Cooker Paddle Holder Rev H (27x23.2x60mm)")
    print("Generated:", full_path)
    print("  Verified watertight manifold:", full_stats)

    # 2. Ultra-tiny clip-only bracket fit-test piece (12.1 x 9.7 x 15.0 mm, ~1.3 g, genus-0 solid)
    test_mesh = build_clip_fit_test()
    test_stats = test_mesh.verify_manifold(expected_genus=0)
    test_path = os.path.join(models_dir, "zojirushi_clip_fit_test.stl")
    test_mesh.write_binary_stl(test_path, "Zojirushi Ultra-Tiny Clip Fit Test Rev H (12.1x9.7x15mm)")
    print("Generated:", test_path)
    print("  Verified watertight manifold:", test_stats)


if __name__ == "__main__":
    main()
