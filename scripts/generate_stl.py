#!/usr/bin/env python3
"""
Parametric watertight binary STL generator for the Zojirushi Rice Cooker Paddle Holder (Rev E).

All dimensions are in millimeters (mm), oriented upright for support-free FDM printing
(flat cup base + tab bottom on build plate at Z = 0.0 mm).

Outputs:
  - models/zojirushi_paddle_holder.stl   (Full Rev E holder: 32.0 x 24.7 x 60.0 mm)
  - models/zojirushi_clip_fit_test.stl   (Quick 10-min clip fit-test coupon: Z = 0..31 mm)
"""

import math
import os
import struct
from collections import defaultdict
import numpy as np

# ==============================================================================
# PARAMETRIC DIMENSIONS (Rev E — Slim Fit, Low-Mount, Full-Height Rib, Slanted Floor)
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
NECK_H = 4.0             # Vertical neck thickness (Z = 22.0..26.0)
GUSSET_H = 4.3           # 45 deg upper gusset (Z = 26.0..30.3)

CUP_Y0 = TAB_T + NECK_GAP  # 6.7 mm
CUP_Y1 = CUP_Y0 + CUP_OUTER_D  # 24.7 mm
CUP_CY = (CUP_Y0 + CUP_Y1) / 2.0  # 15.7 mm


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

        # Signed volume (positive means outward-facing normals)
        pts = np.array(self.verts, dtype=np.float64)
        tris = np.array(self.faces, dtype=np.int64)
        v0 = pts[tris[:, 0]]
        v1 = pts[tris[:, 1]]
        v2 = pts[tris[:, 2]]
        vol = np.sum(np.einsum("ij,ij->i", v0, np.cross(v1, v2))) / 6.0

        bmin = pts.min(axis=0)
        bmax = pts.max(axis=0)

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
            "bbox_min": bmin.tolist(),
            "bbox_max": bmax.tolist(),
            "size": (bmax - bmin).tolist(),
        }

    def write_binary_stl(self, path, header_text="Zojirushi Paddle Holder Rev E"):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        pts = np.array(self.verts, dtype=np.float64)
        tris = np.array(self.faces, dtype=np.int64)
        v0 = pts[tris[:, 0]]
        v1 = pts[tris[:, 1]]
        v2 = pts[tris[:, 2]]
        normals = np.cross(v1 - v0, v2 - v0)
        lens = np.linalg.norm(normals, axis=1, keepdims=True)
        lens[lens == 0] = 1.0
        normals = (normals / lens).astype(np.float32)

        header = header_text.encode("ascii")[:80].ljust(80, b"\x00")
        with open(path, "wb") as f:
            f.write(header)
            f.write(struct.pack("<I", len(self.faces)))
            for idx in range(len(self.faces)):
                n = normals[idx]
                p0, p1, p2 = v0[idx], v1[idx], v2[idx]
                f.write(struct.pack(
                    "<12fH",
                    n[0], n[1], n[2],
                    p0[0], p0[1], p0[2],
                    p1[0], p1[1], p1[2],
                    p2[0], p2[1], p2[2],
                    0
                ))


def rounded_rect_loop(cx, cy, w, d, r, n_arc=12, back_splits=None):
    """
    Generate a CCW 2D loop (viewed from +Z) of a rounded rectangle centered at (cx, cy).
    back_splits: optional sorted list of X coordinates to insert on the back edge (y = cy - d/2),
                 ordered left-to-right (increasing X), so portals stitch vertex-for-vertex.
    """
    hx, hy = w / 2.0, d / 2.0
    r = min(r, hx, hy)
    pts = []

    # 1. Back edge (bottom in XY: y = cy - hy), going left (-X) to right (+X)
    x_left = cx - hx + r
    x_right = cx + hx - r
    pts.append((x_left, cy - hy))
    if back_splits:
        for xs in back_splits:
            if x_left + 1e-6 < xs < x_right - 1e-6:
                pts.append((xs, cy - hy))
    pts.append((x_right, cy - hy))

    # 2. Back-right arc: angle -pi/2 -> 0
    for i in range(1, n_arc + 1):
        a = -math.pi / 2.0 + (math.pi / 2.0) * i / n_arc
        pts.append((cx + hx - r + r * math.cos(a), cy - hy + r + r * math.sin(a)))

    # 3. Front-right arc: angle 0 -> +pi/2
    for i in range(0 if r < hy - 1e-6 else 1, n_arc + 1):
        a = (math.pi / 2.0) * i / n_arc
        p = (cx + hx - r + r * math.cos(a), cy + hy - r + r * math.sin(a))
        if math.hypot(p[0] - pts[-1][0], p[1] - pts[-1][1]) > 1e-6:
            pts.append(p)

    # 4. Front-left arc: angle +pi/2 -> pi
    for i in range(0, n_arc + 1):
        a = math.pi / 2.0 + (math.pi / 2.0) * i / n_arc
        p = (cx - hx + r + r * math.cos(a), cy + hy - r + r * math.sin(a))
        if math.hypot(p[0] - pts[-1][0], p[1] - pts[-1][1]) > 1e-6:
            pts.append(p)

    # 5. Back-left arc: angle pi -> 3*pi/2 (stop before repeating first point)
    for i in range(0, n_arc):
        a = math.pi + (math.pi / 2.0) * i / n_arc
        p = (cx - hx + r + r * math.cos(a), cy - hy + r + r * math.sin(a))
        if math.hypot(p[0] - pts[-1][0], p[1] - pts[-1][1]) > 1e-6:
            pts.append(p)

    return pts


def build_paddle_holder(cup_height=CUP_HEIGHT):
    """Build the complete watertight Rev E paddle holder mesh."""
    mb = MeshBuilder()

    # Tab X breakpoints on the back wall of the cup (Y = CUP_Y0 = 6.7)
    x_tab_l = -TAB_W / 2.0   # -5.2
    x_rib_l = -RIB_W / 2.0   # -1.6
    x_rib_r = +RIB_W / 2.0   # +1.6
    x_tab_r = +TAB_W / 2.0   # +5.2
    back_xs = [x_tab_l, x_rib_l, x_rib_r, x_tab_r]

    # Build 3 matching CCW loops with IDENTICAL vertex count!
    # For the stadium drain (DRAIN_R = DRAIN_D/2), left/right straight edges have length 0,
    # so we build all 3 loops with the exact same structured parameterization (n_arc=12).
    def structured_loop(w, d, r, splits_x):
        hx, hy = w / 2.0, d / 2.0
        r = min(r, hx, hy)
        n_arc = 12
        pts = []
        # Back edge: left to right with 4 interior split points scaled proportionally
        xl, xr = -hx + r, hx - r
        pts.append((xl, CUP_CY - hy))
        for xs in splits_x:
            pts.append((xs, CUP_CY - hy))
        pts.append((xr, CUP_CY - hy))
        # Back-right arc (-90 -> 0)
        for i in range(1, n_arc + 1):
            a = -math.pi / 2.0 + (math.pi / 2.0) * i / n_arc
            pts.append((hx - r + r * math.cos(a), CUP_CY - hy + r + r * math.sin(a)))
        # Right edge mid-point (even if length 0 for stadium, skip duplicate? No, keep identical count by using r < hy or 1 step)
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

    # Proportional split points on inner & drain back edges so connecting quads are clean & untwisted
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

    # Indices on loop_outer corresponding to the neck portal:
    # pts[0] is (-12.5, 6.7), pts[1] is (-5.2, 6.7), pts[2] is (-1.6, 6.7), pts[3] is (+1.6, 6.7), pts[4] is (+5.2, 6.7)
    # So the portal spans edge indices i = 1, 2, 3 (from x=-5.2 to x=+5.2)!
    portal_edges = {1, 2, 3}

    # --- 1. CUP OUTER WALL (segmented in Z at [0.0, TAB_LEN, TAB_LEN+NECK_H+GUSSET_H, cup_height]) ---
    z_neck_bot = TAB_LEN                    # 22.0
    z_neck_top = TAB_LEN + NECK_H           # 26.0
    z_gusset_top = z_neck_top + GUSSET_H    # 30.3
    z_levels = [0.0, z_neck_bot, z_gusset_top, cup_height]

    for zi in range(len(z_levels) - 1):
        z0, z1 = z_levels[zi], z_levels[zi + 1]
        for i in range(N):
            # Leave the portal open on the back wall between z_neck_bot and z_gusset_top
            if zi == 1 and i in portal_edges:
                continue
            j = (i + 1) % N
            x0, y0 = loop_outer[i]
            x1, y1 = loop_outer[j]
            # CCW loop viewed from +Z -> outward normal is (p0, p1, p1_top, p0_top)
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

    # --- 3. CUP INNER CAVITY WALL (Z = FLOOR_WALL_Z..cup_height, inward normal facing cavity) ---
    for i in range(N):
        j = (i + 1) % N
        ix0, iy0 = loop_inner[i]
        ix1, iy1 = loop_inner[j]
        mb.quad_pts((ix0, iy0, cup_height), (ix1, iy1, cup_height),
                    (ix1, iy1, FLOOR_WALL_Z), (ix0, iy0, FLOOR_WALL_Z))

    # --- 4. SLANTED INTERNAL DRAIN FLOOR (loop_inner at Z=4.5 -> loop_drain at Z=2.0, normal +Z/inward) ---
    for i in range(N):
        j = (i + 1) % N
        ix0, iy0 = loop_inner[i]
        ix1, iy1 = loop_inner[j]
        dx0, dy0 = loop_drain[i]
        dx1, dy1 = loop_drain[j]
        mb.quad_pts((ix0, iy0, FLOOR_WALL_Z), (ix1, iy1, FLOOR_WALL_Z),
                    (dx1, dy1, FLOOR_DRAIN_Z), (dx0, dy0, FLOOR_DRAIN_Z))

    # --- 5. DRAIN SLOT VERTICAL WALL (Z = 0.0..FLOOR_DRAIN_Z, inward normal facing drain hole) ---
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
    # 7. MOUNTING TAB + FULL-HEIGHT CENTER RIB + NECK + 45° UPPER GUSSET
    #    Stitched vertex-for-vertex to the portal on Y = CUP_Y0 (6.7):
    #    X breakpoints: [-5.2, -1.6, +1.6, +5.2], Z = [22.0, 30.3]
    # ==========================================================================
    # Helper: for each of the 3 X-strips (left wing [-5.2,-1.6], center rib [-1.6,+1.6], right wing [+1.6,+5.2]),
    # the 2D (Y, Z) profile of the tab+neck+gusset is a simple closed polygon open along the portal (Y=6.7, Z=22..30.3)!
    # Let's define the (Y, Z) profile going around the OUTSIDE from (Y=6.7, Z=30.3) -> top gusset -> back -> bottom -> front -> (Y=6.7, Z=22.0):
    #
    # Wing profile (no rib, X in [-5.2,-1.6] and [+1.6,+5.2]):
    #   (6.7, 30.3) -> (2.4, 26.0) -> (0.0, 26.0) -> (0.0, 0.0) -> (1.4, 0.0) -> (2.4, 1.0) -> (2.4, 22.0) -> (6.7, 22.0)
    #
    # Center profile (with full-height rib, X in [-1.6,+1.6]):
    #   (6.7, 30.3) -> (2.4, 26.0) -> (0.0, 26.0) -> (0.0, 0.0) -> (1.4, 0.0) -> (2.4, 1.0) ->
    #   (2.4, 1.7)  -> (3.2, 2.5)  -> (3.2, 22.0) -> (6.7, 22.0)
    #
    # Notice! On the shared vertical planes X = -1.6 and X = +1.6 between wing and center:
    #   - Everything EXCEPT the rib triangle/trapezoid [(2.4, 1.7), (3.2, 2.5), (3.2, 22.0), (2.4, 22.0)] is identical!
    #   - So we simply:
    #     a) Sweep the wing profile across all 3 strips? Even cleaner:
    #        Build the exact skin of the 3 strips, plus the two side caps at X=-5.2 and X=+5.2,
    #        plus the two rib side cheeks at X=-1.6 and X=+1.6!
    #        And on the wing front face at (Y=2.4), split Z at [1.0, 1.7, 22.0] so X=-1.6 and X=+1.6 share exact vertices!

    y_back = 0.0
    y_chamf = TAB_T - TAB_CHAMFER  # 1.4
    y_tab = TAB_T                  # 2.4
    y_rib = TAB_T + RIB_H          # 3.2
    y_cup = CUP_Y0                 # 6.7

    # Common outer skin shared across ALL 3 strips (x0, x1) in [(-5.2,-1.6), (-1.6,1.6), (1.6,5.2)]:
    # 1) 45° upper gusset: (y_cup, z_gusset_top) -> (y_tab, z_neck_top), normal (-Y, +Z)
    # 2) Neck top: (y_tab, z_neck_top) -> (y_back, z_neck_top), normal +Z
    # 3) Tab back face: (y_back, z_neck_top) -> (y_back, 0.0), normal -Y
    # 4) Tab bottom face: (y_back, 0.0) -> (y_chamf, 0.0), normal -Z
    # 5) Bottom lead-in chamfer: (y_chamf, 0.0) -> (y_tab, 1.0), normal (+Y, -Z)
    # 6) Lower tab front (below rib lead-in): (y_tab, 1.0) -> (y_tab, RIB_LEAD_Z=1.7), normal +Y
    common_chain = [
        (y_cup, z_gusset_top),
        (y_tab, z_neck_top),
        (y_back, z_neck_top),
        (y_back, 0.0),
        (y_chamf, 0.0),
        (y_tab, TAB_CHAMFER),
        (y_tab, RIB_LEAD_Z),
    ]
    xs_strips = [(x_tab_l, x_rib_l), (x_rib_l, x_rib_r), (x_rib_r, x_tab_r)]

    def sweep_chain(x0, x1, chain):
        # As chain goes from top-front -> back -> bottom -> front, outward normal is right-hand rule:
        # Check: back face goes (0, 26) -> (0, 0). Vector down = (0, 0, -26).
        # With x0 -> x1 (+X): (x0, y0, z0), (x1, y0, z0), (x1, y1, z1), (x0, y1, z1)
        # Edge1 = (+X, 0, 0), Edge2 = (0, 0, -Z) => Edge1 x Edge2 = (0, +Y, 0) -> INWARD!
        # So to point OUTWARD (-Y on back face), order must be (x0, y0, z0), (x0, y1, z1), (x1, y1, z1), (x1, y0, z0)!
        for k in range(len(chain) - 1):
            ya, za = chain[k]
            yb, zb = chain[k + 1]
            mb.quad_pts((x0, ya, za), (x0, yb, zb), (x1, yb, zb), (x1, ya, za))

    for x0, x1 in xs_strips:
        sweep_chain(x0, x1, common_chain)

    # Upper front + neck underside for LEFT & RIGHT wings (split at y_rib=3.2 to stitch cleanly to rib cheeks):
    wing_rest = [(y_tab, RIB_LEAD_Z), (y_tab, z_neck_bot), (y_rib, z_neck_bot), (y_cup, z_neck_bot)]
    sweep_chain(x_tab_l, x_rib_l, wing_rest)
    sweep_chain(x_rib_r, x_tab_r, wing_rest)

    # Upper front + neck underside for CENTER strip (with full-height rib):
    rib_rest = [(y_tab, RIB_LEAD_Z), (y_rib, RIB_BOT_Z), (y_rib, z_neck_bot), (y_cup, z_neck_bot)]
    sweep_chain(x_rib_l, x_rib_r, rib_rest)

    # Two side cheeks of the center rib (at X = x_rib_l with normal -X, and X = x_rib_r with normal +X):
    # Polygon in (Y, Z): (y_tab, 1.7) -> (y_rib, 2.5) -> (y_rib, 22.0) -> (y_tab, 22.0)
    # Check normal at x_rib_l (-X):
    # p0=(y_tab, 1.7), p1=(y_tab, 22.0), p2=(y_rib, 22.0), p3=(y_rib, 2.5)
    # (p1-p0)=(0,0,+20.3), (p2-p0)=(0,+0.8,+20.3) -> cross = (-16.2, 0, 0) => -X! Outward!
    mb.quad_pts(
        (x_rib_l, y_tab, RIB_LEAD_Z),
        (x_rib_l, y_tab, z_neck_bot),
        (x_rib_l, y_rib, z_neck_bot),
        (x_rib_l, y_rib, RIB_BOT_Z),
    )
    # At x_rib_r (+X): reverse winding
    mb.quad_pts(
        (x_rib_r, y_tab, RIB_LEAD_Z),
        (x_rib_r, y_rib, RIB_BOT_Z),
        (x_rib_r, y_rib, z_neck_bot),
        (x_rib_r, y_tab, z_neck_bot),
    )

    # Two outer side caps of the tab+neck+gusset (at X = x_tab_l normal -X, and X = x_tab_r normal +X):
    # Decompose cleanly into convex quads/tris using only existing boundary vertices!
    # Boundary vertices in (Y, Z):
    #   A=(0.0, 0.0), B=(1.4, 0.0), C=(2.4, 1.0), D=(2.4, 1.7), E=(2.4, 22.0),
    #   F=(6.7, 22.0), G=(6.7, 30.3), H=(2.4, 26.0), I=(0.0, 26.0)
    # Clean fan/quad decomposition (all sharing exact boundary vertices, zero extra points):
    #   1) Neck + gusset: (E, F, G, H) — quad!
    #   2) Neck back corner: (I, E, H) — tri! (Wait: E=(2.4,22), H=(2.4,26), I=(0,26), J=(0,22) -> no vertex at (0,22), so use A=(0,0)!)
    #   Let's triangulate cleanly using ONLY {A, B, C, D, E, F, G, H, I}:
    #     - Quad 1: (E, F, G, H)   [Y=2.4..6.7, Z=22..30.3]
    #     - Tri 2:  (A, E, H)      ? Wait: I=(0,26), A=(0,0), H=(2.4,26), E=(2.4,22)
    #     - Quad 2: (A, D, E, I)? No, let's check convexity:
    #       A=(0,0), B=(1.4,0), C=(2.4,1.0), D=(2.4,1.7), E=(2.4,22.0), H=(2.4,26.0), I=(0,26.0)
    #       All of {A, B, C, D, E, H, I} form a 100% CONVEX 7-gon!
    #       So a fan from A=(0,0) to (B,C), (C,D), (D,E), (E,H), (H,I) is 100% valid, non-overlapping, and uses ONLY exact boundary vertices!
    side_tris_yz = [
        # Neck + gusset split at (y_rib, z_neck_bot) to match wing_rest exactly:
        ((y_tab, z_neck_bot), (y_rib, z_neck_bot), (y_cup, z_gusset_top)),
        ((y_rib, z_neck_bot), (y_cup, z_neck_bot), (y_cup, z_gusset_top)),
        ((y_tab, z_neck_bot), (y_cup, z_gusset_top), (y_tab, z_neck_top)),
        # Convex 7-gon fan from A=(0,0) CCW in (Y, Z): A->B->C->D->E->H->I
        ((y_back, 0.0), (y_chamf, 0.0), (y_tab, TAB_CHAMFER)),
        ((y_back, 0.0), (y_tab, TAB_CHAMFER), (y_tab, RIB_LEAD_Z)),
        ((y_back, 0.0), (y_tab, RIB_LEAD_Z), (y_tab, z_neck_bot)),
        ((y_back, 0.0), (y_tab, z_neck_bot), (y_tab, z_neck_top)),
        ((y_back, 0.0), (y_tab, z_neck_top), (y_back, z_neck_top)),
    ]
    # Check winding of ((0,0), (1.4,0), (2.4,1.0)) in (Y, Z):
    # v1-v0 = (0, +1.4, 0), v2-v0 = (0, +2.4, +1.0) -> cross = (+1.4, 0, 0) => +X!
    # So for X = x_tab_r (+X outward): use (p0, p1, p2)
    # For X = x_tab_l (-X outward): use (p0, p2, p1)
    for (ya, za), (yb, zb), (yc, zc) in side_tris_yz:
        mb.tri_pts((x_tab_r, ya, za), (x_tab_r, yb, zb), (x_tab_r, yc, zc))
        mb.tri_pts((x_tab_l, ya, za), (x_tab_l, yc, zc), (x_tab_l, yb, zb))

    return mb


def main():
    repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    models_dir = os.path.join(repo_root, "models")
    os.makedirs(models_dir, exist_ok=True)

    # 1. Full Rev E paddle holder (60.0 mm tall)
    full_mesh = build_paddle_holder(cup_height=CUP_HEIGHT)
    full_stats = full_mesh.verify_manifold(expected_genus=1)
    full_path = os.path.join(models_dir, "zojirushi_paddle_holder.stl")
    full_mesh.write_binary_stl(full_path, "Zojirushi Rice Cooker Paddle Holder Rev E (32x24.7x60mm)")
    print("Generated:", full_path)
    print("  Verified watertight manifold:", full_stats)

    # 2. Quick clip fit-test coupon (32.0 mm tall — includes full tab, rib, neck, gusset, and slanted floor)
    test_mesh = build_paddle_holder(cup_height=32.0)
    test_stats = test_mesh.verify_manifold(expected_genus=1)
    test_path = os.path.join(models_dir, "zojirushi_clip_fit_test.stl")
    test_mesh.write_binary_stl(test_path, "Zojirushi Paddle Holder Rev E Clip Fit Test (32mm H)")
    print("Generated:", test_path)
    print("  Verified watertight manifold:", test_stats)


if __name__ == "__main__":
    main()
