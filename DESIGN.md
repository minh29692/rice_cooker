# Design Specification — Zojirushi Rice Cooker Paddle Holder

This document specifies the mechanical design, photo-verified mounting dimensions, tolerances, and 3D-printing (DFM) details for a replacement Zojirushi rice cooker paddle (*shamoji*) holder.

---

## 1. Photo Measurement Verification

Measurements were verified directly against the metric ruler ticks in [IMG_5993.jpeg](IMG_5993.jpeg) (`0–20 mm` calibrated at `29.74 px/mm`) and [IMG_5994.jpeg](IMG_5994.jpeg) (`0–10 mm` calibrated at `41.58 px/mm` along the bracket's end plane, accounting for the ~2.8 mm blank metal margin before `0 mm`).

### Verification vs. Initial Estimate (`11 mm wide × 2 mm deep`)

| Feature | Initial Estimate | Verified from Photos | Verdict & Design Impact |
| :--- | :---: | :---: | :--- |
| **Inner slot width** | 11.0 mm | **11.8–12.0 mm** (`12.04` in `5993`, `11.78` in `5994`) | **Wider than 11 mm.** Side walls are `~1.8–1.9 mm` thick. A **2-stage tapered tab** (`11.2 → 11.7 → 12.1 mm`) drops in smoothly and wedges snugly at the top mouth for near-zero side-to-side sway. |
| **Inner slot depth (end corners)** | 2.0 mm | **2.5–2.6 mm** (`2.57` / `2.49 mm`) | **Tightest at the outer ends.** Keeping the tab base at **`2.35 mm`** prevents binding at the left/right corners. |
| **Inner slot depth (shoulders)** | 2.0 mm | **2.6–2.8 mm** | Inward-protruding retention shoulders flanking the center recess. |
| **Inner slot depth (center recess)** | — | **~3.96 mm deep × ~5.4 mm wide** | **Contoured pocket.** Engaged by a **`3.6 × 1.2 mm`** full-height center rib (`3.55 mm` total depth) to eliminate front-to-back yaw/rattle. |
| **Bracket outer width** | — | **15.5–15.6 mm** | Side walls of the existing bracket are `~1.8–1.9 mm` thick. |
| **Bracket outer protrusion** | — | **~6.0 mm** (`5.97–6.06 mm`) | The holder's mounting neck places the cup back wall at **`6.7 mm`** from the cooker wall (`~0.7 mm` clearance). |
| **Bracket vertical height** | *(not shown)* | *Unmeasured* | Both photos are end-on cross-sections. Standard Zojirushi brackets are ~15–20 mm tall; the **22.0 mm** tab with a top stop-neck seats cleanly across this range. |

> **Why use a 2-stage tapered tab (`11.2 → 11.7 → 12.1 mm`) + `3.6 × 1.2 mm` center rib?**
> Because the cup extends `38 mm` above a `~16 mm` tall bracket, any side-to-side slot gap is amplified **~6×** at the top of the cup. A straight `10.4 mm` tab inside an `11.8–12.0 mm` slot leaves `~1.5 mm` of slop (~9 mm of sway). Tapering from `11.2 mm` at the bottom tip → `11.7 mm` at `Z = 20 mm` (`0.7°`) → `12.1 mm` at `Z = 22 mm` (`5.7°`) forgives first-layer elephant's foot on insertion and wedges snugly into the bracket mouth in the final `~1 mm` of travel. Pairing a `2.35 mm` base (clearing the `2.5–2.6 mm` end corners) with a `3.6 × 1.2 mm` center rib (`3.55 mm` total inside the `3.96 mm` recess) eliminates both side sway and front-to-back twist while boosting tab-root strength.

### 2D Mounting Interface Cross-Section (Section A–A)

![2D Mounting Interface Cross-Section](docs/images/clip_interface_cross_section.png)

---

## 2. 2D Orthographic Drawings

All views follow third-angle orthographic projection in millimeters.

![2D Orthographic Views](docs/images/orthographic_views.png)

---

## 3. Complete Dimension Table

### Mounting Tab & Neck (Rev G)

| Parameter | Value | Rationale |
| :--- | :---: | :--- |
| **Tab Width (2-Stage Taper)** | `11.2 mm` (`Z = 0`) → `11.7 mm` (`Z = 20`) → `12.1 mm` (`Z = 22`) | Easy drop-in at bottom tip (`0.7°` main taper), followed by a `2 mm` (`5.7°`) snug-lock collar at the top that wedges cleanly into the `11.8–12.0 mm` bracket mouth to eliminate side-to-side sway. |
| **Tab Base Thickness** | `2.35 mm` | Safely clears the `2.5–2.6 mm` end corners and `2.6–2.8 mm` shoulders without corner binding. |
| **Center Alignment Rib** | `3.6 mm W × 1.2 mm H` (full-height into neck) | Total `3.55 mm` at center; engages the `3.96 × 5.4 mm` center recess (~0.4 mm clearance) to kill yaw/rattle and reinforce the tab root (`Z = 22.0 mm`). |
| **Tab Length** | `22.0 mm` | Full engagement through standard Zojirushi bracket height; flush with cup bottom so only `22.0 mm` drops below the bracket top. |
| **Tab Lead-In Chamfer** | `1.0 mm × 45°` | Guides the tab smoothly into the slot from above while keeping a flat base on the build plate. |
| **Neck Standoff Gap** | `4.35 mm` | Places cup back wall at `2.35 + 4.35 = 6.70 mm` from cooker body, clearing the `~6.0 mm` outer bracket face by ~0.7 mm. |
| **Neck Thickness (Vertical)** | `4.8 mm` nominal (`Z = 22.0–26.8 mm`, `12.1 mm` wide) | Sits `22.0 mm` above the cup bottom, matching the top tab width seamlessly (zero overhang) and bumping `+0.8 mm` above `4.0 mm` to compensate for corner rounding. |
| **Rounded Upper Gusset** | `45°` ramp with `R2.0` back-top, `R2.0` knee, `R3.0` cup blend (`Z_top = 31.9 mm`), & `R1.6` lateral shoulders | Eliminates all sharp 90°/135° outer edges and cup-wall stress risers while staying strictly stronger than a sharp `4.0 mm` gusset, with zero overhangs (`nz >= 0`). |

### Paddle Holder Cup (Snug Fit for Measured `18.8 × 8.5 mm` Paddle Handle — Rev H)

| Parameter | Value | Rationale |
| :--- | :---: | :--- |
| **Cup Outer Width** | `27.0 mm` | Sleek, compact footprint beside the cooker (`~15%` lighter than `32 mm`). |
| **Cup Inner Width** | `21.0 mm` | `1.1 mm` clearance per side for an `18.8 mm` paddle handle — cuts horizontal rattle by ~69% (`~2.3°` lean) while still allowing easy one-handed drop-in. |
| **Cup Outer Depth** | `16.5 mm` | Ultra-low profile (`23.2 mm` total from cooker wall); shifts the paddle's center of gravity closer to the cooker wall to reduce torque on the tab. |
| **Cup Inner Depth** | `10.5 mm` | `1.0 mm` front/back clearance for an `8.5 mm` paddle handle (`~2.1°` lean, minimal rattle even when wet). |
| **Cup Height (Total)** | `60.0 mm` | Extends `38.0 mm` **above** the bracket top and drops only `22.0 mm` **below** it—deep enough to hold the paddle upright while clearing a `~30 mm` (3 cm) countertop height by `~8 mm`. |
| **Wall Thickness** | `3.0 mm` | Prints as solid perimeters with a 0.4 mm nozzle (4 walls) for rigidity and water tightness. |
| **Outer / Inner Corner Radii** | `R3.5 mm` / `R2.0 mm` | Smooth inner radii prevent rice starch buildup and make hand-washing easy. |
| **Bottom Drain Opening** | `10.0 mm × 5.0 mm` stadium slot | Lets water drip dry and prevents crumbs/starch from collecting while safely supporting an `18.8 × 8.5 mm` handle tip. |
| **Slanted Internal Floor** | `Z = 4.5 mm` at walls → `Z = 2.0 mm` at drain (`~24°` sides / `~42°` front-back) | Funnels water droplets directly into the drain slot from all four inner walls while keeping the **outer base 100% flat** on the build plate (`Z = 0.0 mm`). |

---

## 4. Design for 3D Printing (DFM)

### Support-Free Print Orientation (Upright)

Because the mounting tab and cup bottom are coplanar (`Z = 0.0 mm`), the holder prints **upright** directly on the build plate:

1. **Zero Supports Required**:
   - Both the **flat outer cup base** and the bottom of the mounting tab sit coplanar on the build plate at `Z = 0.0 mm`; the slanted internal drain basin (`Z = 4.5 mm` at the walls sloping down to `Z = 2.0 mm` at the drain) prints cleanly as solid upward-facing layers with zero overhangs.
   - The mounting tab and full-height center rib rise vertically (`22.0 mm`, max taper lean `5.7°`) straight into the underside of the neck, leaving only a **`3.15–4.35 mm` horizontal bridge** (effortless for any FDM printer without supports).
   - A fully rounded `45°` upper gusset (`R2.0` back-top, `R2.0` knee, `R3.0` cup-wall blend, `R1.6` lateral shoulders) reinforces the load-bearing junction with zero overhangs (`nz >= 0` across all faces).
2. **Countertop Clearance Built In**: Only `22.0 mm` extends below the top of the rice cooker bracket, leaving `~8 mm` of clearance above the countertop even when the bracket is just `30 mm` (3 cm) off the ground.
3. **Brim Recommendation**: Enable a `4 mm` outer brim in your slicer to anchor the `11.2 × 1.35 mm` bottom footprint of the mounting tab solidly to the build plate.
4. **Structural Strength Tip**: Printing PETG at +5 °C above normal nozzle temperature maximizes layer-to-layer bonding at the tab root (`Z = 22.0 mm`). For maximum impact resistance against accidental sideways bumps, you may alternatively print the holder **lying on its side** (on a `60 × 18 mm` side face) with light tree supports so continuous filament lines run along the tab and neck.

![2D Print Orientation Cross-Section](docs/images/print_orientation_2d.png)

### Material & Kitchen Considerations

- **PETG (Recommended)**: Resists the mild radiant heat from the side of a Zojirushi rice cooker (~45–60 °C during cooking/keep-warm), tolerates warm soapy water during washing, and has slight flex so the mounting tab will not snap under accidental bumps.
- **PLA / PLA+ (Acceptable with Caution)**: Easy to print, but can soften slightly near hot steam vents or if washed in very hot water. Hand-wash with lukewarm water only.
- **ABS / ASA**: Excellent heat resistance if you have an enclosed printer.
- **Hygiene Note**: FDM prints have microscopic layer lines. Wash regularly with mild dish soap and a soft brush, or coat the interior with a food-safe epoxy/sealant if desired. Do not place PETG or PLA prints in a dishwasher.

---

## 5. Fitment Test & Tolerance Tuning

Before printing the full 60 mm holder, print the ultra-tiny **clip-only fit-test coupon** (`models/zojirushi_clip_fit_test.stl` — `12.1 × 9.7 × 15.0 mm`, `~1.4 g`, ~2–3 minutes, top `10 mm` of tapered tab + flat `3 mm` bridge + `2 mm` pull lip) to verify the snug wedge fit and `6.7 mm` bracket-front clearance on your Zojirushi:

- **Stops too high before seating?** Reduce `XY Size Compensation` (Horizontal Expansion) in your slicer by `-0.08 mm` to `-0.12 mm`, or lower `TAB_W_TOP` in `scripts/generate_stl.py` from `12.1 mm` to `11.9 mm`.
- **Still has slight wobble?** Increase `TAB_W_TOP` from `12.1 mm` to `12.3 mm`, or increase `RIB_H` from `1.2 mm` to `1.4 mm`.
- **Cup touches the bracket front?** Increase `NECK_GAP` from `4.35 mm` to `4.85 mm`.
