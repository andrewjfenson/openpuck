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
- Divider notch (18 mm wide) between boards, plus 8 x 2.6 mm wire windows in both long walls just right of the divider
- Lid holes: RST, BOOT (2.4 mm) and RGB LED (4 mm)
- Parameters: `RIB_H` (set ~3 if pins are trimmed -> ~14 mm tall), `CLR`, `WIRE_WIN_W`, `MOUNT_EARS`

Status: not yet test-printed.

## Stacked version (recommended, pinless Pro Micro)
`openpuck_stacked_base.stl`, `openpuck_stacked_lid.stl`, `openpuck_stacked_generator.py`
- Outer 68.5 x 33 x 22.7 mm (vs 105.7 long side-by-side)
- Pro Micro (pins removed) lies on the floor at the left, USB-C out the left end; the ESP32-S3 (pins left on) rests on side ledges above it, so the Pro Micro tucks between the ESP32's pin rows; both ESP32 USB-C ports out the right end
- Pro Micro -> ESP32 wiring: short wires up to the ESP32 pins; lower wire window in the -Y wall, upper windows in both walls
- Lid: friction push-fit (no screws). Open by prying with a thumbnail or thin tool at the two small notches on the long sides, mid-length; press it back on to close.
- One-USB build: `openpuck_stacked_base_1usb.stl` (ESP32 end closed). `openpuck_stacked_base.stl` keeps both ESP32 USB-C ports open for flashing. The ESP32 is powered from the Pro Micro 5V.
- Wiring and USB plan: see `docs/WIRING.md`
