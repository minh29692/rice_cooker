# Zojirushi Rice Cooker Paddle Holder (3D Printable)

A compact, support-free 3D-printable rice paddle (*shamoji*) holder designed to slide directly into the built-in side mounting bracket on a Zojirushi rice cooker.

![2D Orthographic Views](docs/images/orthographic_views.png)

---

## Features

- **Photo-Verified Mounting Clip**: Engineered from caliper/ruler-calibrated measurements of the Zojirushi side bracket ([IMG_5993.jpeg](IMG_5993.jpeg), [IMG_5994.jpeg](IMG_5994.jpeg)):
  - Bracket inner slot width: **11.0–11.4 mm** → Printed tab width: **10.4 mm**
  - Bracket inner slot depth: **2.7–2.9 mm** at retention shoulders, **3.8–4.0 mm** at central recess → Printed tab: **2.4 mm** base + full-height **0.8 mm** center alignment rib (**3.2 mm** at root, tied directly into the neck)
  - Bracket outer protrusion: **~6.0 mm** → Neck standoff clears **6.7 mm** from cooker wall
- **Slim Fit for `20 × 5 mm` Paddle**: `26.0 × 12.0 mm` inner pocket (`32.0 × 18.0 mm` outer) keeps the paddle upright with minimal lean (~6°) and lowers bending torque on the mounting tab.
- **Low-Mount Countertop Clearance**: The `60.0 mm` cup rises `38.0 mm` **above** the bracket and drops only `22.0 mm` **below** the bracket top, leaving `~8 mm` of clearance above the countertop even when the bracket sits just `3 cm` (30 mm) off the ground.
- **100% Support-Free Printing**: Prints upright (cup bottom + tab tip coplanar on the build plate) with only a tiny `3.5–4.3 mm` horizontal bridge at the neck.
- **Hygienic Slanted Drain Basin**: Rounded `R2.0 mm` interior corners and a **slanted internal floor** (`4.5 mm` at the walls sloping down to `2.0 mm` at the `12.0 × 6.0 mm` drain slot) funnel water straight out while keeping the outer bottom flat for printing.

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
| **Estimated Time / Weight** | ~1 hr 15 min / ~22 g |

---

## Quick Fitment & Installation

1. **Optional Test Print**: Slice only the bottom `30 mm` of height (cup base + mounting tab + neck) as a quick ~10-minute fit check before printing the full holder.
2. **Slide On**: Align the chamfered tip of the rear mounting tab with the top of your Zojirushi side bracket and slide straight down until the top neck seats against the bracket.
3. **Care**: Hand-wash with warm soapy water. Do not put PETG or PLA prints in the dishwasher.

---

## Documentation & Files

- [models/zojirushi_paddle_holder.stl](models/zojirushi_paddle_holder.stl) — Ready-to-slice watertight binary STL (Rev F, rounded upper gusset, `32.0 × 24.7 × 60.0 mm`, ~22 g PETG).
- [models/zojirushi_clip_fit_test.stl](models/zojirushi_clip_fit_test.stl) — Quick clip fit-test STL (`34.0 mm` tall, ~13 g) to verify bracket slide fit before printing the full holder.
- [scripts/generate_stl.py](scripts/generate_stl.py) — Parametric Python script to customize dimensions and regenerate watertight STLs.
- [DESIGN.md](DESIGN.md) — Full mechanical specification, photo measurement verification, tolerance analysis, and DFM details.
- [docs/images/orthographic_views.png](docs/images/orthographic_views.png) — 2D multi-view orthographic blueprint (Front, Top, Right Side).
- [docs/images/clip_interface_cross_section.png](docs/images/clip_interface_cross_section.png) — 2D top-down cross-section of the bracket-to-tab clearances.
- [docs/images/print_orientation_2d.png](docs/images/print_orientation_2d.png) — 2D side cross-section showing the upright, support-free print orientation.
- [IMG_5993.jpeg](IMG_5993.jpeg) & [IMG_5994.jpeg](IMG_5994.jpeg) — Reference measurement photos of the Zojirushi mounting bracket.
