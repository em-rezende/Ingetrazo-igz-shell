# Parametric Shell (`igz_shell`) — IngeTrazo Plugin

- **Author:** Ezequiel M. Rezende
- **Date:** 2026-12-07
- **Version:** 1.0.0
- **License:** [GPL-3.0-or-later](https://www.gnu.org/licenses/gpl-3.0.html) (same as IngeTrazo — see [LICENSE](https://github.com/ingelibre/ingetrazo/blob/main/LICENSE))


## Overview

The **Parametric Shell (`igz_shell`)** plugin is an advanced procedural 3D modeling tool built for **IngeTrazo**. It generates mathematically rigorous, biologically inspired shell meshes based on David M. Raup's landmark logarithmic spiral morphological model (governed by parameters $W$, $D$, $T$, and $S$).

The plugin offers real-time side panel interaction, automated mesh sanity validation, consistent outward-facing normal alignment, non-self-intersecting inner wall thickness calculations, optional inner wall generation toggles, configurable edge smoothing by dihedral angle threshold, customizable coiling axes ($X$, $Y$, or $Z$), clockwise/counter-clockwise coiling direction (sinistral/dextral), real-time progress tracking, full integration with IngeTrazo's undo/redo history system (`SnapshotImport`), native 7-language support, and 14 built-in scientific presets covering diverse natural shell morphologies.

![Parametric Shell — Screenshot](screenshots/igz_shell.png)

## Mathematical & Geometric Principles

Procedural mesh generation is grounded in differential geometry and logarithmic spiral kinematics.

### 1. Logarithmic Spiral Growth Equation

In natural shell morphogenesis, the generating aperture expands exponentially as it revolves around the coiling axis. The growth multiplier per revolution is dictated by Raup's **Whorl Expansion Rate (**$W$**)**.

For a total rotation angle $\theta \in [0, \theta_{\max}]$ (where $\theta_{\max} = 2\pi \times \text{turns}$), the logarithmic growth constant $k$ is calculated as:

$$
k = \frac{\ln(W)}{2\pi}
$$

The exponential scale factor $E(\theta)$ at angle $\theta$ is given by:

$$
E(\theta) = e^{k \cdot \vert{}\theta\vert{}}
$$

### 2. Raup's Morphological Parameters

Raup's geometric model uses four core parameters to define shell shape:

1. **Expansion Rate (**$W$**):** The ratio of any characteristic section dimension after one complete $360^\circ$ ($2\pi$ radians) revolution.
2. **Whorl Position (**$D$**):** The distance from the coiling axis to the inner margin of the generating curve, relative to the distance from the axis to the outer margin.
3. **Translation Rate (**$T$**):** The vertical (axial) displacement rate of the generating curve along the coiling axis relative to radial growth.
4. **Generating Curve Shape Ratio (**$S$**):** The geometric aspect ratio (height divided by width) of the aperture cross-section.

### 3. Aperture Center & Local Radii

At any angle $\theta$ along the spiral path, the center of the generating section in canonical cylindrical coordinates $(r, z)$ is given by:

$$
r_{\text{center}}(\theta) = D \cdot E(\theta)
$$

$$
z_{\text{offset}}(\theta) = T \cdot \left(E(\theta) - 1.0\right)
$$

The nominal aperture radius $R_{\text{aperture}}(\theta)$ scales proportionally:

$$
\text{denom} = 1.0 + D
$$

$$
\text{raw\\_ratio} =
\begin{cases}
\frac{1.0 - D}{\text{denom}} & \text{if } \text{denom} > 0 \\
0.25 & \text{otherwise}
\end{cases}
$$

$$
\text{ratio} = \max\left(0.18, \vert{}\text{raw\\_ratio}\vert{}\right)
$$

$$
R_{\text{aperture}}(\theta) = \max\left(0.02, E(\theta) \cdot \text{ratio}\right)
$$

For **circular** generating curves:

$$
r_x = R_{\text{aperture}}(\theta)
$$

$$
r_z = R_{\text{aperture}}(\theta) \cdot S
$$

For **elliptical** generating curves:

$$
r_x = R_{\text{aperture}}(\theta) \cdot \sqrt{S}
$$

$$
r_z = \frac{R_{\text{aperture}}(\theta)}{\sqrt{S}}
$$

### 4. Non-Self-Intersecting Inner Wall Offset Algorithm

Uniform mesh offsets often cause internal self-intersections when inner surfaces collide with adjacent whorls or collapse into zero-radius singularities. To ensure clean geometry, `igz_shell` computes a **profile-relative inward radial offset**.

Given user-specified wall thickness $t$:

$$
\text{local\\_wall} = t \cdot E(\theta)
$$

$$
\text{safe\\_max\\_wall} = 0.75 \cdot \min(r_x, r_z)
$$

$$
\text{safe\\_wall} = \min(\text{local\\_wall}, \text{safe\\_max\\_wall})
$$

$$
r_{x,\text{inner}} = \max\left(10^{-4}, r_x - \text{safe\\_wall}\right)
$$

$$
r_{z,\text{inner}} = \max\left(10^{-4}, r_z - \text{safe\\_wall}\right)
$$

When the **Build inner wall** option is disabled, $r_{x,\text{inner}}$ and $r_{z,\text{inner}}$ are skipped, and no inner mesh wall is generated.

### 5. Coiling Axis & Direction Transformations

Let $\phi \in [0, 2\pi]$ be the cross-sectional perimeter angle. The canonical Z-axis coiling coordinates $(X_c, Y_c, Z_c)$ are:

$$
X_c = \left(r_{\text{center}} + r_x \cos\phi\right) \cdot \cos\theta \cdot \text{scale}
$$

$$
Y_c = \left(r_{\text{center}} + r_x \cos\phi\right) \cdot \sin\theta \cdot \text{scale}
$$

$$
Z_c = \left(z_{\text{deslocamento}} + r_z \sin\phi\right) \cdot \text{escala}
$$

For **Clockwise (CW / Sinistral)** coiling, the signs of $\theta$ and $z_{\text{offset}}$ are inverted by $-1.0$.

Canonical coordinates are then mapped to world space based on the selected **Coiling Axis** ($X$, $Y$, or $Z$) and translated by the **Origin** vector $(O_x, O_y, O_z)$:

$$
\begin{aligned}
\text{Z Axis:} \quad & (X, Y, Z) = (X_c + O_x, Y_c + O_y, Z_c + O_z) \\
\text{X Axis:} \quad & (X, Y, Z) = (Z_c + O_x, Y_c + O_y, -X_c + O_z) \\
\text{Y Axis:} \quad & (X, Y, Z) = (X_c + O_x, Z_c + O_y, -Y_c + O_z)
\end{aligned}
$$

### 6. Polygon Normal Alignment & Winding Consistency

To prevent flipped faces (dark shading or incorrect lighting in 3D viewports), polygon vertex order is dynamically checked against an outward reference vector (*outward hint*).

For a polygon face formed by vertices $\mathbf{p}_0, \mathbf{p}_1, \mathbf{p}_2$, the geometric normal vector $\mathbf{n}$ is computed via cross product:

$$
\mathbf{n} = (\mathbf{p}_1 - \mathbf{p}_0) \times (\mathbf{p}_2 - \mathbf{p}_0)
$$

Let $\mathbf{h}$ be the outward hint vector (pointing outward from section center for outer wall, or toward section center for inner wall):

$$
\text{If } \mathbf{n} \cdot \mathbf{h} < 0, \quad \text{reverse vertex order: } (\mathbf{p}_0, \mathbf{p}_n, \dots, \mathbf{p}_1)
$$

This ensures that all outer walls, inner walls, and end-cap closing faces maintain perfectly outward-oriented normals.

### 7. Dihedral Angle Edge Smoothing

After welding coincident vertices on the generated mesh, edges shared by exactly two adjacent faces with unit normals $\mathbf{n}_1$ and $\mathbf{n}_2$ can optionally be marked as soft when **Smooth edges** is enabled:

$$
\alpha_{\text{dihedral}} = \arccos\left(\text{clamp}(\mathbf{n}_1 \cdot \mathbf{n}_2, -1.0, 1.0)\right) \cdot \frac{180^\circ}{\pi}
$$

Edges satisfying $\alpha_{\text{dihedral}} \le \alpha_{\max}$ (where $\alpha_{\max}$ is the configured smoothing angle in degrees) have their soft edge flag updated in the mesh (`core.mesh.stamp_edge_flags` and/or `edge.soft`).

## User Interface & Side Panel Controls

The `igz_shell` side panel can be toggled via IngeTrazo's toolbar or plugin menu. It supports flexible resizing (down to a minimum width of $180\text{ px}$) and automatically retains user settings across sessions using `QSettings`.

### Presets Selector

Located at the top of the panel, the **Presets** drop-down menu allows instant application of 14 natural shell templates based on scientific morphological studies.

### Section: Shell Parameters

| Control Name | Type | Range / Options | Description |
| :--- | :--- | :--- | :--- |
| **Name** | `QLineEdit` | Text | Name of the generated 3D group object added to the scene (e.g., `Shell_Nautilus`). |
| **Coiling Axis** | `QComboBox` | `Z Axis`, `X Axis`, `Y Axis` | Defines the primary longitudinal growth axis of the spiral. |
| **Coiling Direction** | `QComboBox` | `Counter-clockwise` (dextral), `Clockwise` (sinistral) | Reverses spiral rotation sense and axial translation direction. |
| **Generating Curve (S)** | `QComboBox` | `Circular`, `Elliptical` | Cross-sectional profile shape of the aperture. |
| **Shape Ratio (S)** | `QDoubleSpinBox` | $0.10$ to $10.00$ | Aspect ratio (height/width) of the aperture profile. |
| **Expansion Rate (W)** | `QDoubleSpinBox` | $1.01$ to $25.00$ | Expansion factor per full $360^\circ$ revolution ($W > 1.0$). |
| **Whorl Position (D)** | `QDoubleSpinBox` | $0.00$ to $5.00$ | Distance from inner aperture edge to the coiling axis. |
| **Translation Rate (T)** | `QDoubleSpinBox` | $-20.00$ to $50.00$ | Axial/vertical shift rate per revolution along the growth axis. |
| **Turns** | `QDoubleSpinBox` | $0.25$ to $12.00$ | Total number of $360^\circ$ spiral revolutions. |
| **Scale** | `QDoubleSpinBox` | $0.01$ to $100.00$ | Global uniform scaling multiplier for the shell mesh. |
| **Origin (X, Y, Z)** | $3 \times$ `QDoubleSpinBox` | $-100,000.00$ to $+100,000.00$ | World space placement coordinates $(X, Y, Z)$ for insertion. |
| **Spiral Segments** | `QSpinBox` | $8$ to $720$ | Number of longitudinal sampling steps along the spiral path. |
| **Profile Segments** | `QSpinBox` | $6$ to $180$ | Number of perimeter sampling steps around the aperture cross-section. |
| **Wall Thickness** | `QDoubleSpinBox` | $0.000$ to $100.000$ | Shell wall thickness, dynamically scaled by local aperture size. |
| **Build inner wall** | `QCheckBox` | Checked / Unchecked | Toggles the generation of hollow inner wall geometry. |
| **Close aperture & apex** | `QCheckBox` | Checked / Unchecked | Creates end-cap faces at the apex and aperture. Automatically disabled if inner wall generation is turned off. |
| **Smooth edges** & **Angle** | `QCheckBox` + `QDoubleSpinBox` | Checked / Unchecked; $0.0^\circ$ to $180.0^\circ$ (default $30.0^\circ$) | Marks adjacent-face edges within the maximum dihedral angle as soft on the generated shell mesh. The angle field is enabled when **Smooth edges** is checked. |

### Header Menu Actions (`⋮`)

* **Load from Selected Group:** Reads stored parameters from `group.attrs["igz_shell_params"]` of any shell selected in the scene, automatically repopulating all form fields.
* **Focus Name Field (`Ctrl+L`):** Keyboard shortcut to focus directly on the object name input field.
* **Restore Defaults:** Resets all panel controls to original plugin defaults.
* **About This Panel…:** Displays version details and a summary of the underlying mathematical parameters.

### Section: Actions & Log

* **Generate (`QPushButton`):** Computes 3D geometry and inserts the group into the scene inside an atomic undo transaction (`SnapshotImport`).
* **Reset (`QPushButton`):** Resets form parameters to default values.
* **Cancel (`QPushButton`):** Immediately aborts an in-progress mesh generation operation.
* **Log (`QTextEdit` & `QPushButton`):** Timestamped status output formatted by severity level (`info`, `ok`, `warn`, `error`), accompanied by a **Clear Log** button.

## Included Biological Presets

The plugin provides 14 scientific presets covering diverse mollusk and cephalopod families:

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                            NATURAL SHELL PRESETS                            │
├────────────────────────────┬──────────────┬──────┬──────┬──────┬──────┬─────┤
│ Preset Name                │ Curve (S)    │  S   │  W   │  D   │  T   │Scale│
├────────────────────────────┼──────────────┼──────┼──────┼──────┼──────┼─────┤
│ Nautilus pompilius         │ Circular     │ 1.15 │ 2.85 │ 0.25 │ 0.05 │ 1.0x│
│ Planorbis planorbis        │ Circular     │ 1.00 │ 1.85 │ 0.48 │ 0.00 │ 2.0x│
│ Ammonoidea sp. (Evolute)   │ Circular     │ 1.05 │ 2.10 │ 0.62 │ 0.02 │ 1.5x│
│ Spirula spirula (Gyrocone) │ Circular     │ 1.00 │ 2.15 │ 0.72 │ 0.00 │ 2.0x│
│ Helix pomatia (Snail)      │ Circular     │ 1.05 │ 2.25 │ 0.35 │ 1.65 │1.25x│
│ Architectonica perspectiva │ Elliptical   │ 1.35 │ 1.95 │ 0.42 │ 0.95 │ 1.0x│
│ Turritella communis        │ Circular     │ 1.00 │ 1.45 │ 0.38 │ 2.95 │ 1.5x│
│ Epitonium scalare          │ Circular     │ 1.00 │ 1.65 │ 0.52 │ 2.45 │1.25x│
│ Conus marmoreus            │ Elliptical   │ 1.55 │ 3.10 │ 0.25 │ 2.55 │0.25x│
│ Buccinum undatum (Whelk)   │ Elliptical   │ 1.25 │ 2.15 │ 0.36 │ 2.10 │0.70x│
│ Cypraea tigris (Cowry)     │ Elliptical   │ 1.75 │ 2.55 │ 0.18 │ 0.70 │ 3.0x│
│ Patella vulgata (Limpet)   │ Elliptical   │ 1.25 │ 4.50 │ 0.15 │ 1.60 │ 6.0x│
│ Vermicularia spirata       │ Circular     │ 1.00 │ 1.55 │ 0.65 │ 3.40 │ 3.0x│
│ Dentalium entalis (Tusk)   │ Circular     │ 1.00 │ 1.35 │ 0.20 │ 2.60 │10.0x│
└────────────────────────────┴──────────────┴──────┴──────┴──────┴──────┴─────┘
```

## Installation & Folder Structure

To install the plugin in IngeTrazo:

1. Copy the `igz_shell` folder into IngeTrazo's plugins directory:
   * **Windows:** `%APPDATA%\IngeTrazo\plugins\igz_shell`
   * **Linux / macOS:** `~/.local/share/ingetrazo/plugins/igz_shell`

2. Verify that the folder contains translation files under `i18n/`:

```
igz_shell/
├── __init__.py                # Plugin entry point & toolbar/menu integration
├── core/
│   ├── __init__.py            # Core package initialization & tr() lookup
│   ├── limits.py              # Face limit checks & safety caps
│   ├── panel.py               # PySide6 side panel UI implementation
│   └── igz_shell.py           # Geometric engine & mesh builder
├── i18n/
│   ├── de.json                # German (Deutsch)
│   ├── en.json                # English (US)
│   ├── es.json                # Spanish (Español)
│   ├── fr.json                # French (Français)
│   ├── it.json                # Italian (Italiano)
│   ├── pt_BR.json             # Brazilian Portuguese
│   └── zh.json                # Simplified Chinese
├── icons/
│   ├── igz_shell.svg          # Shell icon for generation action & dock tab
│   └── igz_shell_panel.svg    # Panel toggle icon for toolbar
└── screenshots/
    └── igz_shell.png          # Documentation presentation screenshot
```

3. Launch or reload plugins in IngeTrazo.

## Technical Architecture & Internationalization

* **UI & Widget Framework:** PySide6 (Qt for Python).
* **Internationalization (i18n):** The `core/__init__.py` module detects host system locale and dynamically loads dictionary files from `i18n/` (`de`, `en`, `es`, `fr`, `it`, `pt_BR`, `zh`). If a key is missing or the locale is unsupported, the system gracefully falls back to English text.
* **Undo/Redo System:** Wrapped via `core.history.SnapshotImport` for safe atomic scene transactions.
* **Scene Graph Integration:** Instantiates `core.group.Group` objects wrapping `core.group.Mesh` structures built with `QVector3D` vertex loops.
* **Metadata Persistence:** Stores complete parameters in `group.attrs["igz_shell_params"]` for non-destructive inspection and reload operations.

## License

GPL-3.0-or-later — the same license as IngeTrazo.
Third-party notices are recorded in [THIRD-PARTY.md](THIRD-PARTY.md).

See <https://www.gnu.org/licenses/gpl-3.0.html>.

Copyright (C) 2026 Ezequiel M. Rezende.

This program is free software: you can redistribute it and/or modify it
under the terms of the GNU General Public License, version 3 or later,
as published by the Free Software Foundation.

This program is distributed in the hope that it will be useful, but
**without any warranty**; without even the implied warranty of
**merchantability** or **fitness for a particular purpose**. See the
GNU General Public License for more details.