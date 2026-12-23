# Zojirushi Rice Cooker Paddle Holder (3D Printable)

A compact, support-free 3D-printable rice paddle (*shamoji*) holder designed to slide directly into the built-in side mounting bracket on a Zojirushi rice cooker.

![2D Orthographic Views](docs/images/orthographic_views.png)

---

## Features

- **Photo-Verified Mounting Clip (Rev H)**: Engineered from ruler-calibrated measurements of the Zojirushi side bracket ([IMG_5993.jpeg](IMG_5993.jpeg), [IMG_5994.jpeg](IMG_5994.jpeg)):
  - Bracket inner slot width: **11.8–12.0 mm** → Printed **2-stage tapered tab**: **11.2 mm** (tip) → **11.7 mm** (`Z = 20 mm`) → **12.1 mm** snug-lock collar at the bracket mouth (`Z = 22 mm`) to eliminate side-to-side sway
  - Bracket inner slot depth: **2.5–2.6 mm** at end corners, **2.6–2.8 mm** at retention shoulders, **~3.96 mm** at central recess → Printed tab: **2.35 mm** base + full-height **3.6 × 1.2 mm** center alignment rib (**3.55 mm** at root, tied directly into the neck)
  - Bracket outer protrusion: **~6.0 mm** → Neck standoff clears **6.7 mm** from cooker wall
- **Snug Fit for `18.8 × 8.5 mm` Paddle**: `21.0 × 10.5 mm` inner pocket (`27.0 × 16.5 mm` outer, `~1.0–1.1 mm`/side clearance) eliminates rattle, keeps lean under `~2.3°`, and shifts weight closer to the cooker wall.
- **Low-Mount Countertop Clearance**: The `60.0 mm` cup rises `38.0 mm` **above** the bracket and drops only `22.0 mm` **below** the bracket top, leaving `~8 mm` of clearance above the countertop even when the bracket sits just `3 cm` (30 mm) off the ground.
- **100% Support-Free Printing**: Prints upright (cup bottom + tab tip coplanar on the build plate) with only a tiny `3.15–4.35 mm` horizontal bridge at the neck and a fully rounded upper gusset (`nz >= 0`).
- **Hygienic Slanted Drain Basin**: Rounded `R2.0 mm` interior corners and a **slanted internal floor** (`4.5 mm` at the walls sloping down to `2.0 mm` at the `10.0 × 5.0 mm` drain slot) funnel water straight out while keeping the outer bottom flat for printing.

---

## Recommended Print Settings

| Setting | Value |
| :--- | :--- |
| **Material** | **PETG** (recommended; +5 °C nozzle for max layer bond) or PLA+ |
| **Orientation** | **Upright** (cup bottom + tab on bed) — or on its side w/ tree supports for maximum bump strength |
| **Nozzle** | `0.4 mm` |
| **Layer Height** | `0.20 mm` (optional `0.16 mm` variable layer height on the slanted floor for extra smoothness) |
| **Perimeters / Walls** | `4 walls` (creates solid `3.0 mm` walls & solid tab) |
| **Infill** | `20%` Gyroid |
| **Supports** | **None (`0%`)** when printed upright |
| **Brim** | `4 mm` outer brim (anchors the mounting tab base) |
| **Estimated Time / Weight** | ~1 hr / ~19 g |

---

## Quick Fitment & Installation

1. **Quick 2-Min Test Print**: Print [models/zojirushi_clip_fit_test.stl](models/zojirushi_clip_fit_test.stl) (`12.1 × 9.7 × 15.0 mm`, `~1.4 g`, top `10 mm` of tapered tab + flat `3 mm` bridge, no cup/gusset) to verify the bracket snug-lock fit and `6.7 mm` clearance before printing the full holder.
2. **Slide On**: Align the chamfered tip of the rear mounting tab with the top of your Zojirushi side bracket and slide straight down until the top snug-lock taper seats firmly against the bracket mouth.
3. **Care**: Hand-wash with warm soapy water. Do not put PETG or PLA prints in the dishwasher.

---

## Documentation & Files

- [models/zojirushi_paddle_holder.stl](models/zojirushi_paddle_holder.stl) — Ready-to-slice watertight binary STL (Rev H, `21.0 × 10.5 mm` inner pocket, snug tapered tab + rounded upper gusset, `27.0 × 23.2 × 60.0 mm`, ~19 g PETG).
- [models/zojirushi_clip_fit_test.stl](models/zojirushi_clip_fit_test.stl) — Ultra-tiny clip-only bracket fit-test STL (`12.1 × 9.7 × 15.0 mm`, `~1.4 g`, ~2–3 min, no cup/gusset) to verify snug wedge fit & front clearance before printing the full holder.
- [scripts/generate_stl.py](scripts/generate_stl.py) — Parametric Python script to customize dimensions and regenerate watertight STLs.
- [DESIGN.md](DESIGN.md) — Full mechanical specification, photo measurement verification, tolerance analysis, and DFM details.
- [docs/images/orthographic_views.png](docs/images/orthographic_views.png) — 2D multi-view orthographic blueprint (Front, Top, Right Side).
- [docs/images/clip_interface_cross_section.png](docs/images/clip_interface_cross_section.png) — 2D top-down cross-section of the bracket-to-tab clearances.
- [docs/images/print_orientation_2d.png](docs/images/print_orientation_2d.png) — 2D side cross-section showing the upright, support-free print orientation.
- [IMG_5993.jpeg](IMG_5993.jpeg) & [IMG_5994.jpeg](IMG_5994.jpeg) — Reference measurement photos of the Zojirushi mounting bracket.
