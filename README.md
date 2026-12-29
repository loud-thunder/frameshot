<div align="center">

# 🎥 Frameshot

**Create editable, driver-based camera rigs around any Blender collection in one click.**

[![Version](https://img.shields.io/badge/version-1.0.0-emerald.svg?style=flat-square)](https://github.com/loud-thunder/frameshot/releases)
[![Blender](https://img.shields.io/badge/Blender-4.2%2B%20%7C%205.2%20LTS-orange.svg?style=flat-square)](https://www.blender.org/)
[![Python](https://img.shields.io/badge/Python-3.11%2B-blue.svg?style=flat-square)](https://www.python.org/)
[![License: GPL-3.0-or-later](https://img.shields.io/badge/License-GPL--3.0--or--later-blue.svg?style=flat-square)](blender_manifest.toml)

</div>

---

## Why Frameshot?

Setting up a clean product turntable or camera fly-by in Blender usually means creating an Empty, manually eyeballing the center of a collection's objects, parenting a Camera, adding a `Track To` constraint, and keyframing transforms you have to redo every time the scene changes. **Frameshot** automates the entire setup from a single N-panel tab—auto-framing the collection's world-space bounding box and driving motion with **procedural Blender Drivers** instead of rigid keyframes.

## At a Glance

| Capability | Details |
| --- | --- |
| **Target** | Any Blender `Collection` (recursively includes nested child collections) |
| **Rig Hierarchy** | `FS_Pivot_<Name>` Empty at bounding-box center + parented `FS_Camera_<Name>` with `TRACK_TO` (`-Z` track, `Y` up) |
| **Animation** | 100% Driver-based (`fs_progress`, `fs_t`, Simple-Expression safe) — editable in N-panel or **Drivers Editor** |
| **Modes** | `Orbit / Turntable`, `Static / Hero Shot`, `Dolly / Push-In`, `Pan / Fly-by`, `Spiral / Helix` |
| **Outliner Hygiene** | Rigs are organized into a dedicated `Frameshot Rigs` collection |

## Key Features

- **Auto-Framing from Bounding Box:** Computes the combined world-space AABB and bounding sphere of all geometry in the target collection (and nested sub-collections), then calculates camera distance from focal length (`lens`), sensor width, and a `Padding` multiplier.
- **5 Procedural Camera Modes:**
  - **Orbit / Turntable:** Rotates `FS_Pivot` around Z across `Orbit Angle` (default `360°`).
  - **Static / Hero Shot:** Positions the camera at a fixed `Azimuth`, `Elevation`, and `Distance`.
  - **Dolly / Push-In:** Interpolates distance between `Start Distance ×` and `End Distance ×` while tracking the pivot.
  - **Pan / Fly-by:** Sweeps laterally across `Pan Span ×` while keeping the camera aimed at the collection.
  - **Spiral / Helix:** Combines Z-axis orbit with vertical camera travel (`Spiral Height`).
- **Editable Drivers (No Keyframes):** Uses Blender's Simple Expression evaluator (`fs_progress` → `fs_t` with Linear or Smoothstep easing), so rigs work without "Auto Run Python Scripts" and every expression can be inspected or customized in Blender's **Drivers Editor**.
- **Live Rig Controls:** Selecting a rig's Pivot Empty or Camera reveals live sliders in the `Frameshot` N-panel, along with **Set Active**, **View**, **Re-frame Collection**, one-click mode switching (**Rebuild Drivers**), and **Delete Rig**.

## Installation

### From Source (Blender 4.2+ Extension CLI)

Clone the repository, build the extension package, and install + enable it in your `user_default` repository:

```bash
git clone https://github.com/loud-thunder/frameshot.git
cd frameshot
blender --command extension build --source-dir . --output-filepath /tmp/frameshot-1.0.0.zip
blender --command extension install-file -r user_default -e /tmp/frameshot-1.0.0.zip
```

> [!NOTE]
> On macOS, replace `blender` with `/Applications/Blender.app/Contents/MacOS/Blender` if `blender` is not on your `PATH`.

### Via Blender Preferences UI

1. Build the `.zip` using `blender --command extension build --source-dir . --output-filepath frameshot-1.0.0.zip`.
2. In Blender, open **Edit → Preferences → Get Extensions**.
3. Click the dropdown menu (**⌄**) → **Install from Disk...** and select the `.zip` file.

## Quick Start

1. Open the 3D Viewport Sidebar (**`N`**) and select the **Frameshot** tab.
2. Pick a **Collection**, choose a **Mode** (e.g. `Orbit / Turntable`), and adjust **Focal Length**, **Padding**, or **Elevation**.
3. Click **Create Camera Rig** (`frameshot.create_rig`) and press **Space** to play the procedural animation.

### Running Tests

```bash
/Applications/Blender.app/Contents/MacOS/Blender --background --python tests/test_frameshot.py
```

## License

GPL-3.0-or-later — see [blender_manifest.toml](blender_manifest.toml).
