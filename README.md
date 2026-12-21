# CardputerZero battery pack

A 3D-printed, snap-on battery pack for the back of the M5Stack CardputerZero. It stays inside the CPZ outline and keeps the camera uncovered. It mounts on the CPZ's Technic holes: LEGO pins on the antenna side, printed pegs on the port side.

It prints as two pieces:
- **back shell:** cyberpunk styling with the Optic logo, spec text, hazard stripes and CAUTION/WARNING labels
- **plate:** screws on from the CPZ side and holds the battery in

| Back (what you see) | Inside (CPZ side) |
|---|---|
| ![back shell](images/shell-back.png) | ![inside](images/shell-inside.png) |
| **Plate** | **Two-port version** |
| ![plate](images/plate.png) | ![two-port](images/shell-2port.png) |

![port wall](images/port-wall.png)

## Files

GitHub shows `.stl` files as a 3D model you can spin. Click one to view it.

| File | What it is |
|---|---|
| [`print/one-port/style-cpz-back.stl`](print/one-port/style-cpz-back.stl) | Back shell, test-printed version |
| [`print/one-port/style-cpz-plate.stl`](print/one-port/style-cpz-plate.stl) | Plate for it |
| [`print/one-port/cpz-pack-style.3mf`](print/one-port/cpz-pack-style.3mf) | Both parts on one build plate |
| [`print/two-port/style-cpz-back-2port.stl`](print/two-port/style-cpz-back-2port.stl) | Back shell, two stacked ports (planned final) |
| [`print/two-port/style-cpz-plate-2port.stl`](print/two-port/style-cpz-plate-2port.stl) | Plate for it |
| [`print/gcode/`](print/gcode) | Old CR-10 test slice + its slicer config |
| [`src/make_styles.py`](src/make_styles.py) | Generator, one-port version |
| [`src/make_styles-20mm-board.py`](src/make_styles-20mm-board.py) | Generator, two-port version (25 x 20 board) |
| [`src/make_internals.py`](src/make_internals.py) | Checks the battery, board and ports for clashes |
| [`src/make_internals_view.py`](src/make_internals_view.py) | Builds `viewer/internals.html` |
| [`viewer/styles.html`](viewer/styles.html) | 3D viewer of the styled pack (download and open in a browser) |
| [`viewer/internals.html`](viewer/internals.html) | 3D viewer of the battery, board and ports inside the shell |
| [`images/`](images) | Renders and fit diagrams |

## Parts

| # | Part | Notes |
|---|------|-------|
| 1 | **Li-Po cell 104070, 3.7 V, 4200 mAh** (about 15.5 Wh) | 69 × 39 × 10 mm, with protection circuit. Slides to the charging-port side. |
| 1 | **5 V 2 A Type-C charge + boost board, 25 × 20 mm** | The "USB-A" version bought without the USB-A socket. Its Type-C is used for **charging in** only. |
| 1 | **USB-C female breakout (2-pin, power only)** | 5 V OUT. Wired to the board's 5 V output pads and stacked above the charge port on the left wall. Two-port version only. |
| 1 | **Short 90°-to-90° USB-C cable** | Right-angle plug at both ends (or DIY with a cable kit). Goes from pack OUT to the CPZ. |
| 2 | **LEGO Technic friction pin, black (2780)** | Antenna-side mount holes. They stay in the pack. |
| 2 | **M2 self-tapping screws, about 6 mm** | Hold the plate (1.7 mm pilot holes). |
| – | Thin wire (26–28 AWG), foam tape | Board OUT to breakout; foam pad under the stacked port. |

## Print files

| Folder | What |
|---|---|
| `print/one-port/` | The version that was **test-printed** (13.85 mm thick, board under the battery edge, board Type-C only). `cpz-pack-style.3mf` holds both parts. |
| `print/two-port/` | **Planned final** (15.45 mm): the 25 × 20 board on the left, the charge port and the "⚠ 5V OUT" port stacked directly on the left wall behind ONE double-height opening (9.7 x 6.8 mm), the battery slid 9 mm. Not final yet: the camera-notch chamfer and the USB-C cut-outs still need fitting to the real board. |
| `print/two-port/port-test-piece.stl` | Just the port corner of the two-port shell (about 20-25 min), to test the board's sockets in the opening before a full print. Back face down, supports on. |
| `print/gcode/` | Old CR-10 PLA 0.16 mm test slice and its config, from before the built-in supports. |

**Print settings**
- Print the back face down on the bed, with the slicer's supports **ON** (normal or tree). The files have no supports built in, so the slicer adds them under the two inner floors. If the slicer also puts supports in the engraved grooves on the back, block them there with a support blocker.
- PLA or PETG. On the Bambu X1C: textured PEI and 0.12 mm layers for the engraving.

## Source

Python with `manifold3d`, `trimesh` and `numpy`:

```
cd src
STYLE=cpz python3 make_styles.py                          # one-port shell + plate
STYLE=cpz OUT_PORT=1 python3 make_styles-20mm-board.py    # two-port shell + plate
python3 make_internals.py && python3 make_internals_view.py   # internals clash check + viewer
```

`BUILTIN_SUPPORTS=1` adds break-away supports under the inner floors to the model (off by default). The labels use Oxanium Bold (SIL OFL, in `src/fonts`), BPreplay Bold and the Terminus console font, which must be installed.

## Viewers
`viewer/styles.html` (the styled shell) and `viewer/internals.html` (battery, board and ports in place) open offline in a browser.

## Test print (CR-10, yellow PLA)
- The battery fits perfectly.
- The camera view is right.
- The printed pegs are tight, and the LEGO pins hold.
- The USB-C opening is slightly big; it gets re-fitted once the board arrives.
- Known issue: the bottom edge lifts when the pack slides on, because every mount is in the top band. A bottom hook is planned.

![board check](images/board-check.png)
