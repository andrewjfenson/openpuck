"""OpenPuck two-board enclosure (Pro Micro-style board + ESP32-S3 DevKitC-style board).
All dimensions in mm. X runs left->right as in the photo, Y is up in the top view, Z up.
Edit the PARAMETERS block, rerun, and new STLs are written."""
import sys, numpy as np, trimesh
from shapely.geometry import box as sbox
from trimesh.creation import extrude_polygon

# ---------------- PARAMETERS (measure your boards and tweak) ----------------
PM_L, PM_W   = 33.8, 17.7      # Pro Micro-style board (USB-C on the left end) - caliper measured
ESP_L, ESP_W = 63.7, 28.2      # ESP32-S3 board incl. antenna end (USB-C on right end) - caliper measured
ESP_ROW_Y    = 11.43           # pin rows sit at +/- this Y (0.9in apart); '20 21 47..' row is +Y
CLR      = 0.4                 # extra clearance around each board
WALL     = 2.0
FLOOR    = 2.0
RIB_H    = 11.7                # raises boards so the ~11.2 mm header pins hang below (set ~3 if you trim/desolder pins)
PCB_T    = 1.6
H_BASE   = 21.0                # base wall height (internal depth = H_BASE - FLOOR)
LID_T    = 2.0
LIP_T, LIP_D, LIP_GAP = 1.0, 2.5, 0.2
DIV_T    = 2.0
USB_W, USB_H = 10.0, 4.4       # USB-C cutout size
ESP_USB_YS    = (7.2, -4.7)     # Y centers of the two ESP32 USB-C ports (measured from photos)
RADIUS   = 3.0
EAR_T, EAR_OUT, EAR_HOLE_R = 3.0, 8.0, 1.75   # mounting ears (M3 screws) on the long sides
WIRE_WIN_W, WIRE_WIN_H = 8.0, 2.6   # side-wall windows for jumper wires / cables (set W=0 to disable)
MOUNT_EARS = False             # True adds M3 screw ears on the long sides
EAR_X = (12.0, None)           # ear X centers; None -> mirrored from the far end
OUT = sys.argv[1] if len(sys.argv) > 1 else "."
# ---------------------------------------------------------------------------

pm_len  = PM_L + 2*CLR + 0.6    # a little extra for the connector overhang
esp_len = ESP_L + 2*CLR
Wi = ESP_W + 2*CLR              # inner width (shared)
L  = WALL + pm_len + DIV_T + esp_len + WALL
W  = Wi + 2*WALL
x_div0 = WALL + pm_len
x_esp0 = x_div0 + DIV_T
x_esp1 = L - WALL
pcb_top = FLOOR + RIB_H + PCB_T

def B(x0,x1,y0,y1,z0,z1):
    return trimesh.creation.box(bounds=[[x0,y0,z0],[x1,y1,z1]])
def U(*m): return trimesh.boolean.union(list(m), engine="manifold")
def D(a,*m): return trimesh.boolean.difference([a]+list(m), engine="manifold")
def rounded(z0,z1,inset=0.0):
    poly = sbox(inset, -W/2+inset, L-inset, W/2-inset).buffer(0, join_style=1)
    poly = sbox(RADIUS+inset, -W/2+RADIUS+inset, L-RADIUS-inset, W/2-RADIUS-inset).buffer(RADIUS, resolution=24)
    m = extrude_polygon(poly, z1-z0); m.apply_translation([0,0,z0]); return m

# ---------------- BASE ----------------
base = rounded(0, H_BASE)
cav  = B(WALL, L-WALL, -Wi/2, Wi/2, FLOOR, H_BASE+1)
base = D(base, cav)
parts = [base]
parts.append(B(x_div0, x_div0+DIV_T, -Wi/2-0.1, Wi/2+0.1, FLOOR-0.1, H_BASE))        # divider
parts.append(B(WALL-0.1, x_div0+0.1, -4, 4, FLOOR-0.1, FLOOR+RIB_H))                  # PM rib
parts.append(B(x_esp0-0.1, x_esp1+0.1, -4, 4, FLOOR-0.1, FLOOR+RIB_H))                # ESP rib
side = (Wi - (PM_W+2*CLR))/2                                                         # fillers beside Pro Micro
for s in (+1,-1):
    y0,y1 = (Wi/2-side, Wi/2+0.1) if s>0 else (-Wi/2-0.1, -Wi/2+side)
    parts.append(B(WALL-0.1, x_div0+0.1, y0, y1, FLOOR-0.1, H_BASE-LIP_D-0.5))
for xc in ((EAR_X[0], L-EAR_X[0]) if MOUNT_EARS else ()):                            # mounting ears
    for sg in (+1,-1):
        ya, yb = sorted((sg*(W/2-1.0), sg*(W/2+EAR_OUT)))
        parts.append(B(xc-6, xc+6, ya, yb, 0, EAR_T))
base = U(*parts)
# wire notch in divider, USB cutouts
zc0, zc1 = pcb_top-0.6, pcb_top-0.6+USB_H
cuts = [B(x_div0-0.5, x_div0+DIV_T+0.5, -9, 9, pcb_top+0.5, H_BASE+1),
        B(-1, WALL+0.5, -USB_W/2, USB_W/2, zc0, zc1)]
for yc in ESP_USB_YS:
    cuts.append(B(L-WALL-0.5, L+1, yc-USB_W/2, yc+USB_W/2, zc0, zc1))
for xc in ((EAR_X[0], L-EAR_X[0]) if MOUNT_EARS else ()):
    for sg in (+1,-1):
        yh = sg*(W/2+EAR_OUT-4.5)
        cuts.append(trimesh.creation.cylinder(radius=EAR_HOLE_R, height=EAR_T+2, sections=32,
                    transform=trimesh.transformations.translation_matrix([xc, yh, EAR_T/2])))
        cuts.append(trimesh.creation.cone(radius=3.3, height=1.8, sections=32,
                    transform=trimesh.transformations.translation_matrix([xc, yh, EAR_T-1.8])))
if WIRE_WIN_W > 0:                                                                  # wire windows, both long walls
    wx = x_esp0 + 9.0
    for sg in (+1,-1):
        ya, yb = sorted((sg*(Wi/2-0.5), sg*(W/2+1)))
        cuts.append(B(wx-WIRE_WIN_W/2, wx+WIRE_WIN_W/2, ya, yb, pcb_top+0.9, pcb_top+0.9+WIRE_WIN_H))
base = D(base, *cuts)

# ---------------- LID (built in assembled position, then flipped for printing) ----------------
lid = rounded(H_BASE, H_BASE+LID_T)
yo = Wi/2 - LIP_GAP; yi = yo - LIP_T
z0, z1 = H_BASE-LIP_D, H_BASE+0.1
x0, x1 = WALL+LIP_GAP, L-WALL-LIP_GAP
lips = [B(x0,x1, yi, yo, z0, z1), B(x0,x1, -yo, -yi, z0, z1)]
for xs in ((x0, x0+LIP_T), (x1-LIP_T, x1)):                                          # corner returns
    for s in (+1,-1):
        ya, yb = (yo-3.0, yo) if s>0 else (-yo, -yo+3.0)
        lips.append(B(xs[0], xs[1], ya, yb, z0, z1))
lid = U(lid, *lips)
btn_x = (x_esp1 - CLR) - np.array([33.0, 28.0])          # RST, BOOT measured from USB end of board
btn_y = ESP_ROW_Y - 7.9; led_y = ESP_ROW_Y - 16.6
holes = [(btn_x[0], btn_y, 1.2), (btn_x[1], btn_y, 1.2), ((x_esp1-CLR)-17.6, led_y, 2.0)]   # (x, y, radius)
cyl = [trimesh.creation.cylinder(radius=r, height=LID_T+LIP_D+2, sections=32,
        transform=trimesh.transformations.translation_matrix([x,y,H_BASE])) for x,y,r in holes]
lid = D(lid, *cyl)

assembled = trimesh.util.concatenate([base, lid])
lid_print = lid.copy()
lid_print.apply_transform(trimesh.transformations.rotation_matrix(np.pi, [1,0,0]))
lid_print.apply_translation([0, 0, -lid_print.bounds[0][2]])

for name, m in (("openpuck_base", base), ("openpuck_lid", lid_print), ("openpuck_assembled_preview", assembled)):
    m.export(f"{OUT}/{name}.stl")
    print(name, "watertight:", m.is_watertight, "size:", np.round(m.extents,1))
print(f"Inner pockets: Pro Micro {pm_len:.1f} x {PM_W+2*CLR:.1f}, ESP32 {esp_len:.1f} x {Wi:.1f}; outer {L:.1f} x {W:.1f} x {H_BASE+LID_T:.1f}")
