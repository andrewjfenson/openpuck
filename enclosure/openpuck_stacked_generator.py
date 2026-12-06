"""OpenPuck STACKED enclosure: pinless Pro Micro-style board on the floor, ESP32-S3 (with its
header pins) above it, resting on side ledges so the Pro Micro tucks between the pin rows.
Units mm. X: Pro Micro USB-C end at x=0 (left), ESP32 USB-C end at +X (right). Y up in top view. Z up."""
import sys, numpy as np, trimesh
from shapely.geometry import box as sbox
from trimesh.creation import extrude_polygon

# ---------------- PARAMETERS ----------------
PM_L, PM_W   = 33.8, 17.7      # Pro Micro-style board (pinless), caliper measured
ESP_L, ESP_W = 63.7, 28.2      # ESP32-S3 incl. antenna end, caliper measured
ESP_ROW_Y    = 11.43           # ESP32 pin rows at +/- this Y ('20 21 47..' row is +Y)
PIN_H        = 11.2            # ESP32 header height below its PCB
CLR, WALL, FLOOR, PCB_T = 0.4, 2.0, 2.0, 1.6
PM_TOP       = 7.0             # height of Pro Micro USB-C top above its PCB bottom (approx)
LEDGE_IN     = 1.5             # ledge overlap under ESP PCB edge (inside wall)
COMP_H       = 3.4             # tallest ESP32 top component (USB-C / module)
LID_T, LIP_T, LIP_D, LIP_GAP = 2.0, 1.0, 2.5, 0.2
USB_W        = 10.0
PM_USB_H     = 5.6             # Pro Micro USB-C cutout height (from floor top)
ESP_USB_H    = 4.4
ESP_USB_YS   = (7.2, -4.7)
WIRE_WIN_W, WIRE_WIN_H = 0.0, 2.6   # side-wall wire windows; 0 = none (closed walls)
RADIUS = 3.0
ESP_USB_CUTOUTS = True        # False = single-USB build (only the Pro Micro port is open)
OUT = sys.argv[1] if len(sys.argv) > 1 else "."
# --------------------------------------------

Wi   = ESP_W + 2*CLR
esp_len = ESP_L + 2*CLR
L    = WALL + esp_len + WALL
W    = Wi + 2*WALL
pcb_bot = FLOOR + PIN_H + 0.5          # ESP PCB underside (pin tips 0.5 mm above floor)
pcb_top = pcb_bot + PCB_T
H_BASE  = pcb_top + COMP_H + 2.0
x_esp1  = L - WALL
pm_len  = PM_L + 2*CLR

def B(x0,x1,y0,y1,z0,z1): return trimesh.creation.box(bounds=[[x0,y0,z0],[x1,y1,z1]])
def U(*m): return trimesh.boolean.union(list(m), engine="manifold")
def D(a,*m): return trimesh.boolean.difference([a]+list(m), engine="manifold")
def rounded(z0,z1):
    poly = sbox(RADIUS, -W/2+RADIUS, L-RADIUS, W/2-RADIUS).buffer(RADIUS, resolution=24)
    m = extrude_polygon(poly, z1-z0); m.apply_translation([0,0,z0]); return m

base = D(rounded(0, H_BASE), B(WALL, L-WALL, -Wi/2, Wi/2, FLOOR, H_BASE+1))
parts = [base]
for s in (+1,-1):                                                     # ESP32 support ledges (full length)
    ya, yb = sorted((s*(Wi/2-LEDGE_IN), s*(Wi/2+0.1)))
    parts.append(B(WALL-0.1, L-WALL+0.1, ya, yb, FLOOR-0.1, pcb_bot))
pmw = PM_W + 2*CLR
for s in (+1,-1):                                                     # Pro Micro side guides (low)
    ya, yb = sorted((s*pmw/2, s*(Wi/2)))
    parts.append(B(WALL-0.1, WALL+pm_len, ya, yb, FLOOR-0.1, FLOOR+PCB_T+2.0))
parts.append(B(WALL+pm_len, WALL+pm_len+2.0, -3, 3, FLOOR-0.1, FLOOR+PCB_T+2.0))   # Pro Micro end stop
base = U(*parts)

cuts = [B(-1, WALL+0.5, -USB_W/2, USB_W/2, FLOOR, FLOOR+PM_USB_H)]    # Pro Micro USB-C
zc0 = pcb_top-0.6
for yc in (ESP_USB_YS if ESP_USB_CUTOUTS else ()):                     # ESP32 USB-C x2
    cuts.append(B(L-WALL-0.5, L+1, yc-USB_W/2, yc+USB_W/2, zc0, zc0+ESP_USB_H))
wx = WALL + pm_len + 8.0
for sg in ((+1,-1) if WIRE_WIN_W > 0 else ()):                                                     # wire windows above ESP PCB
    ya, yb = sorted((sg*(Wi/2-0.5), sg*(W/2+1)))
    cuts.append(B(wx-WIRE_WIN_W/2, wx+WIRE_WIN_W/2, ya, yb, pcb_top+0.9, pcb_top+0.9+WIRE_WIN_H))
# lower wire window (-Y wall, under the ESP32, for Pro Micro -> ESP32 pin wires), cuts through the ledge too
wl = WALL + pm_len + 14.0
if WIRE_WIN_W > 0:
    cuts.append(B(wl-WIRE_WIN_W/2, wl+WIRE_WIN_W/2, -(W/2+1), -(Wi/2-LEDGE_IN-0.5), FLOOR+3, FLOOR+3+5))
base = D(base, *cuts)

# ---------------- LID ----------------
lid = rounded(H_BASE, H_BASE+LID_T)
yo = Wi/2-LIP_GAP; yi = yo-LIP_T; z0, z1 = H_BASE-LIP_D, H_BASE+0.1
x0, x1 = WALL+LIP_GAP, L-WALL-LIP_GAP
lips = [B(x0,x1,yi,yo,z0,z1), B(x0,x1,-yo,-yi,z0,z1)]
for xs in ((x0,x0+LIP_T),(x1-LIP_T,x1)):
    for s in (+1,-1):
        ya,yb = (yo-3.0,yo) if s>0 else (-yo,-yo+3.0)
        lips.append(B(xs[0],xs[1],ya,yb,z0,z1))
lid = U(lid,*lips)
btn_x = (x_esp1-CLR) - np.array([33.0, 28.0]); btn_y = ESP_ROW_Y-7.9; led_y = ESP_ROW_Y-16.6
holes = [((x_esp1-CLR)-17.6,led_y,2.0)]   # RGB LED recess only; 0.6 mm skin left so the lid has no hole (BOOT/RST via open lid)
SKIN = 0.6
lid = D(lid, *[trimesh.creation.cylinder(radius=r,height=LIP_D+LID_T-SKIN+1,sections=32,
        transform=trimesh.transformations.translation_matrix([x,y,H_BASE-LIP_D-1+(LIP_D+LID_T-SKIN+1)/2])) for x,y,r in holes])
lid = U(lid, B(-5.0, 1.0, -5, 5, H_BASE, H_BASE+LID_T))                 # thumb tab at the Pro Micro end
lid_print = lid.copy()
lid_print.apply_transform(trimesh.transformations.rotation_matrix(np.pi,[1,0,0]))
lid_print.apply_translation([0,0,-lid_print.bounds[0][2]])
tag = "" if ESP_USB_CUTOUTS else "_1usb"
for n,m in ((f"openpuck_stacked_base{tag}",base),("openpuck_stacked_lid",lid_print)):
    m.export(f"{OUT}/{n}.stl"); print(n,"watertight:",m.is_watertight,"size:",np.round(m.extents,1))
print(f"outer {L:.1f} x {W:.1f} x {H_BASE+LID_T:.1f}; ESP32 PCB bottom z={pcb_bot:.1f}; Pro Micro pocket {pm_len:.1f} x {pmw:.1f}")
