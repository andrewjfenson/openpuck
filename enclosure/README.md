# OpenPuck enclosure

3D-printable two-part enclosure (base + snap-fit lid) holding a Pro Micro-style board and an ESP32-S3 DevKitC-style board side by side for the OpenPuck / Steam Controller project.

## Files
- `openpuck_base.stl`, `openpuck_lid.stl` - print-ready (lid is already flipped to print flat, no supports)
- `openpuck_enclosure_generator.py` - parametric generator (`pip install trimesh manifold3d shapely mapbox-earcut numpy`, then `python openpuck_enclosure_generator.py <outdir>`)
- `blender_import.py` - run from Blender's Python console to load both parts

## Measured board dimensions (caliper)
| Board | Length | Width | Header height |
|---|---|---|---|
| ESP32-S3 N16R8 (2x USB-C at one end) | 63.7 mm incl. antenna end (57.2 without) | 28.2 mm | ~11.2 mm below PCB |
| Pro Micro-style (USB-C at one end) | 33.8 mm | 17.7 mm | ~11.3 mm |

## Enclosure
- Outer size: 105.7 x 33 x 23 mm (base 21 mm + 2 mm lid)
- Boards lie component-side up on center ribs (11.7 mm) so header pins hang below; 0.4 mm side clearance; divider between boards
- Pro Micro on the left (USB-C out the left end), ESP32-S3 on the right (both USB-C out the right end)
- USB-C cutouts 10 x 4.4 mm (ESP32 ports estimated from photos at Y = +7.2 / -4.7 mm; verify)
- Lid has no holes: closed walls, only the USB-C openings; the RGB LED sits under a 0.6 mm skin; BOOT/RST via the open lid
- Parameters: `RIB_H` (set ~3 if pins are trimmed -> ~14 mm tall), `CLR`, `WIRE_WIN_W`, `MOUNT_EARS`

Status: not yet test-printed.

## Stacked version (recommended, pinless Pro Micro)
`openpuck_stacked_base.stl`, `openpuck_stacked_lid.stl`, `openpuck_stacked_generator.py`
- Outer 68.5 x 33 x 22.7 mm (vs 105.7 long side-by-side)
- Pro Micro (pins removed) lies on the floor at the left, USB-C out the left end; the ESP32-S3 (pins left on) rests on side ledges above it, so the Pro Micro tucks between the ESP32's pin rows; both ESP32 USB-C ports out the right end
- Pro Micro -> ESP32 wiring: short wires up to the ESP32 pins inside the case (walls are closed; set WIRE_WIN_W>0 for wire windows)
- Lid: friction push-fit (no screws). Pull up on the small thumb tab at the Pro Micro end to open; press back on to close.
- One-USB build: `openpuck_stacked_base_1usb.stl` (ESP32 end closed). `openpuck_stacked_base.stl` keeps both ESP32 USB-C ports open for flashing. The ESP32 is powered from the Pro Micro 5V.
- Wiring and USB plan: see `docs/WIRING.md`

## Pro Micro hold-down (rev 2)

The Pro Micro now snaps in and is held on all sides by printed parts only:

- 4 snap hooks (2 near the USB wall, 2 near the end stop). Each is a flat nose that overlaps the PCB edge by 0.45 mm, 0.15 mm above the board, on a 10.5 mm in-plane flex beam. Slits through the floor free each beam; it prints flat on the bed with no supports and flexes about 1% strain when the board snaps in.
- Thin 1 mm side guides (0.15 mm per-side clearance) replace the old thick blocks. The old blocks overlapped the ESP32 header pins, so the ESP32 could not seat. Fixed in this revision.
- X travel: USB wall and the end stop (0.3 mm total slop).

Install: tilt the Pro Micro so the USB-C plug goes into the wall opening, then press the far end down until all four hooks click. To remove, push each hook beam outward with a fingernail or small screwdriver and lift.
Tuning: `HOOK_OVER` (more grip), `HOOK_GAP` (rattle), `PM_CLR` (side play), all at the top of `openpuck_stacked_generator.py`.
Note: the floor has four pairs of 0.8 mm slits under the Pro Micro (invisible once the board is in).
