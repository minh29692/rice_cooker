# Design Specification — Zojirushi Rice Cooker Paddle Holder

This document specifies the mechanical design, photo-verified mounting dimensions, tolerances, and 3D-printing (DFM) details for a replacement Zojirushi rice cooker paddle (*shamoji*) holder.

---

## 1. Photo Measurement Verification

Measurements were verified directly against the metric ruler in [IMG_5993.jpeg](IMG_5993.jpeg) (width view) and [IMG_5994.jpeg](IMG_5994.jpeg) (end-on profile view, calibrated across the 1 mm–10 mm ruler ticks at ~41.5 px/mm along the bracket's end plane).

### Verification vs. Initial Estimate (`11 mm wide × 2 mm deep`)

| Feature | Initial Estimate | Verified from Photos | Verdict & Design Impact |
| :--- | :---: | :---: | :--- |
| **Inner slot width** | 11.0 mm | **11.0–11.4 mm** | **Confirmed.** A **10.4 mm** printed tab provides ~0.3–0.5 mm clearance per side for smooth FDM fitment. |
| **Inner slot depth (narrowest)** | 2.0 mm | **2.7–2.9 mm** | **Deeper than 2 mm.** The inner face of the bracket has two inward-protruding retention shoulders spaced ~2.8 mm from the stainless steel cooker wall. |
| **Inner slot depth (center recess)** | — | **3.8–4.0 mm** | **Contoured pocket.** Between the two shoulders is a curved central recess reaching ~3.9 mm from the cooker wall. |
| **Bracket outer width** | — | **15.3–15.7 mm** | Side walls of the existing bracket are ~2.0–2.2 mm thick. |
| **Bracket outer protrusion** | — | **5.8–6.1 mm** | The holder's mounting neck must clear at least **6.0 mm** from the cooker wall so the cup sits flush behind/below the bracket without colliding. |
| **Bracket vertical height** | *(not shown)* | *Unmeasured* | Both photos are end-on cross-sections. Standard Zojirushi brackets are ~15–20 mm tall; the **22.0 mm** tab with a top stop-neck seats cleanly across this range (verify height with a ruler if desired). |

> **Why not make the tab only 2.0 mm thick?**
> A flat 2.0 mm tab *will* slide in, but with ~0.8 mm of front-to-back play at the shoulders (and ~1.9 mm at the center), causing the holder to tilt forward when loaded with a paddle. Using a **2.4 mm base thickness** plus a **full-height 0.8 mm central alignment rib** (3.2 mm total at center, 3.2 mm wide) eliminates rattle, maximizes bending strength at the neck root, and still clears both the ~2.8 mm shoulders (~0.3–0.5 mm clearance) and the ~3.9 mm center recess (~0.6–0.8 mm clearance).

### 2D Mounting Interface Cross-Section (Section A–A)

![2D Mounting Interface Cross-Section](docs/images/clip_interface_cross_section.png)

---

## 2. 2D Orthographic Drawings

All views follow third-angle orthographic projection in millimeters.

![2D Orthographic Views](docs/images/orthographic_views.png)

---

## 3. Complete Dimension Table

### Mounting Tab & Neck

| Parameter | Value | Rationale |
| :--- | :---: | :--- |
| **Tab Width** | `10.4 mm` | Clears `11.0–11.4 mm` slot (~0.3–0.5 mm per side). |
| **Tab Base Thickness** | `2.4 mm` | Clears `2.7–2.9 mm` inward shoulders (~0.3–0.5 mm clearance) with higher bending stiffness. |
| **Center Alignment Rib** | `3.2 mm W × 0.8 mm H` (full-height into neck) | Total `3.2 mm` at center; engages `3.8–4.0 mm` recess and ties directly into the underside of the neck (`Z = 22.0 mm`) for ~50–70% higher root stiffness. |
| **Tab Length** | `22.0 mm` | Full engagement through standard Zojirushi bracket height; flush with cup bottom so only `22.0 mm` drops below the bracket top. |
| **Tab Lead-In Chamfer** | `1.0 mm × 45°` | Guides the tab smoothly into the slot from above while keeping a flat base on the build plate. |
| **Neck Standoff Gap** | `4.3 mm` | Places cup back wall at `2.4 + 4.3 = 6.7 mm` from cooker body, clearing the `~6.0 mm` outer bracket face by ~0.7 mm. |
| **Neck Thickness (Vertical)** | `4.8 mm` nominal (`Z = 22.0–26.8 mm`) | Sits `22.0 mm` above the cup bottom, resting on top of the bracket; bumped `+0.8 mm` from `4.0 mm` so rounding all upper corners leaves every neck/gusset cross-section stronger than a sharp `4.0 mm` neck. |
| **Rounded Upper Gusset** | `45°` ramp with `R2.0` back-top, `R2.0` knee, `R3.0` cup blend (`Z_top = 31.9 mm`), & `R1.6` lateral shoulders | Eliminates all sharp 90°/135° outer edges and cup-wall stress risers while keeping `+5–37%` higher bending modulus (`Sx`) and `+1–16%` higher lateral modulus (`Sz`) than a sharp `4.0 mm` gusset, with zero overhangs (`nz >= 0`). |

### Paddle Holder Cup (Slim Fit for `20 × 5 mm` Paddle Handle)

| Parameter | Value | Rationale |
| :--- | :---: | :--- |
| **Cup Outer Width** | `32.0 mm` | Sleek, compact footprint beside the cooker. |
| **Cup Inner Width** | `26.0 mm` | `3.0 mm` clearance per side for a `20 mm` paddle base; clears slight handle flare without slop. |
| **Cup Outer Depth** | `18.0 mm` | Low profile; keeps the paddle's center of gravity close to the cooker wall (reducing torque on the tab). |
| **Cup Inner Depth** | `12.0 mm` | `3.5 mm` front/back clearance for a `5 mm` paddle handle; keeps lean angle tight (~6°). |
| **Cup Height (Total)** | `60.0 mm` | Extends `38.0 mm` **above** the bracket top and drops only `22.0 mm` **below** it—deep enough to hold the paddle upright while clearing a `~30 mm` (3 cm) countertop height by `~8 mm`. |
| **Wall Thickness** | `3.0 mm` | Prints as solid perimeters with a 0.4 mm nozzle (4 walls) for rigidity and water tightness. |
| **Outer / Inner Corner Radii** | `R3.5 mm` / `R2.0 mm` | Smooth inner radii prevent rice starch buildup and make hand-washing easy. |
| **Bottom Drain Opening** | `12.0 mm × 6.0 mm` stadium slot | Lets water drip dry and prevents crumbs/starch from collecting at the bottom. |
| **Slanted Internal Floor** | `Z = 4.5 mm` at walls → `Z = 2.0 mm` at drain (`~20°` sides / `~40°` front-back) | Funnels water droplets directly into the drain slot from all four inner walls while keeping the **outer base 100% flat** on the build plate (`Z = 0.0 mm`). |

---

## 4. Design for 3D Printing (DFM)

### Support-Free Print Orientation (Upright)

Because the mounting tab and cup bottom are coplanar (`Z = 0.0 mm`), the holder prints **upright** directly on the build plate:

1. **Zero Supports Required**:
   - Both the **flat outer cup base** and the bottom of the mounting tab sit coplanar on the build plate at `Z = 0.0 mm`; the slanted internal drain basin (`Z = 4.5 mm` at the walls sloping down to `Z = 2.0 mm` at the drain) prints cleanly as solid upward-facing layers with zero overhangs.
   - The mounting tab and full-height center rib rise vertically (`22.0 mm`) straight into the underside of the neck, leaving only a **`3.5–4.3 mm` horizontal bridge** (effortless for any FDM printer without supports).
   - A fully rounded `45°` upper gusset (`R2.0` back-top, `R2.0` knee, `R3.0` cup-wall blend, `R1.6` lateral shoulders) reinforces the load-bearing junction with zero overhangs (`nz >= 0` across all faces).
2. **Countertop Clearance Built In**: Only `22.0 mm` extends below the top of the rice cooker bracket, leaving `~8 mm` of clearance above the countertop even when the bracket is just `30 mm` (3 cm) off the ground.
3. **Brim Recommendation**: Enable a `4 mm` outer brim in your slicer to anchor the `10.4 × 1.4 mm` bottom footprint of the mounting tab solidly to the build plate.
4. **Structural Strength Tip**: Printing PETG at +5 °C above normal nozzle temperature maximizes layer-to-layer bonding at the tab root (`Z = 22.0 mm`). For maximum impact resistance against accidental sideways bumps, you may alternatively print the holder **lying on its side** (on a `60 × 18 mm` side face) with light tree supports so continuous filament lines run along the tab and neck.

![2D Print Orientation Cross-Section](docs/images/print_orientation_2d.png)

### Material & Kitchen Considerations

- **PETG (Recommended)**: Resists the mild radiant heat from the side of a Zojirushi rice cooker (~45–60 °C during cooking/keep-warm), tolerates warm soapy water during washing, and has slight flex so the mounting tab will not snap under accidental bumps.
- **PLA / PLA+ (Acceptable with Caution)**: Easy to print, but can soften slightly near hot steam vents or if washed in very hot water. Hand-wash with lukewarm water only.
- **ABS / ASA**: Excellent heat resistance if you have an enclosed printer.
- **Hygiene Note**: FDM prints have microscopic layer lines. Wash regularly with mild dish soap and a soft brush, or coat the interior with a food-safe epoxy/sealant if desired. Do not place PETG or PLA prints in a dishwasher.

---

## 5. Fitment Test & Tolerance Tuning

Before printing the full 60 mm holder, you can print the included `34 mm` clip fit-test STL (`models/zojirushi_clip_fit_test.stl`, ~10 minutes) to verify the slide fit on your specific Zojirushi model:

- **Too tight to slide in?** Reduce `XY Size Compensation` (Horizontal Expansion) in your slicer by `-0.10 mm` to `-0.15 mm`, or lightly sand the sides of the 10.4 mm tab.
- **Too loose / wobbles side-to-side?** Increase the center alignment rib height from `0.8 mm` to `1.1 mm`, or increase tab width from `10.4 mm` to `10.7 mm`.
- **Cup touches the bracket front?** Increase the neck standoff gap from `4.3 mm` to `4.8 mm`.
