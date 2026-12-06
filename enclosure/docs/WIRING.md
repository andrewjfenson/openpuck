# OpenPuck wiring and USB plan

## What the project is
- **Pro Micro nRF52840** (pinless) = the OpenPuck itself: runs safijari/openpuck firmware, pairs with the Steam Controller over its 2.4 GHz link and shows up to the host as Xbox / Switch / PlayStation / DirectInput. Its USB-C goes to the PC or console.
- **ESP32-S3 N16R8 DevKitC-style board** (pins left on) = phone-control companion: Bluetooth link to your phone for changing binds, switching modes, macros. (The ESP32 cannot run OpenPuck itself; that firmware is nRF52840-only.)

## Wiring seen on the breadboard (from the first photo)
| Wire | ESP32-S3 end | Pro Micro end |
|---|---|---|
| Black | GND (right-hand GND pin) | a pin ~column 36 on the Pro Micro row (GND assumed) |
| Yellow | pin next to GPIO18 | ~column 40 on the Pro Micro row (exact pin not readable) |
| Green | pin next to GPIO17 | free/unconnected end |

Reading: common ground plus two signal lines on GPIO17/GPIO18 (the ESP32-S3 UART1 default TX/RX pair), i.e. a UART link between the boards. Only one signal wire reaches the Pro Micro so far. **Confirm the exact Pro Micro pins before soldering.**
Note: stock OpenPuck firmware has no UART command interface, so the Pro Micro firmware will need a small addition to accept commands from the ESP32 (cross-wire TX<->RX).

## Final wiring (stacked build, pinless Pro Micro soldered directly to the ESP32 pins)
1. GND  <-> GND
2. ESP32 TX (GPIO17) -> Pro Micro RX pin ; ESP32 RX (GPIO18) <- Pro Micro TX pin (3.3 V logic on both, no level shifter)
3. Pro Micro 5V (RAW/VBUS pad) -> ESP32 5Vin (powers the ESP32 from the single USB cable)  [verify with a multimeter that RAW is 5 V with USB plugged in]

## Can it use one USB port? Yes
- Day-to-day: only the Pro Micro USB-C is needed. It supplies 5 V to the ESP32 (step 3) and carries the gamepad data to the host. The ESP32 talks to your phone over Bluetooth.
- Never plug the ESP32's own USB in while it is also fed from the Pro Micro's 5 V (avoid back-feeding); power one way at a time.
- The ESP32 needs one USB connection to flash its first firmware (afterwards updates can go over-the-air). Two builds are provided: `openpuck_stacked_base.stl` (both ESP32 USB-C ports open, flash anytime) and `openpuck_stacked_base_1usb.stl` (ESP32 end closed, only the Pro Micro port open).
- The Pro Micro is flashed through its own USB-C (double-tap reset for DFU) - same single port.
