SPECTROPHOTOMETER OUTER ENCLOSURE — DESIGN AND FIT NOTES
The original OLED fit-test panel and coupon are historical; the final intended panel is Display_panel_replacement_OLED.stl, with editable Display_panel_replacement_OLED.scad. Use the engineering drawing for the replacement panel.
All dimensions in millimetres. STLs are oriented for printing.

Parts:
body.stl — 142 x 112 x 84.5 base shell with locating corners, low divider, cable tie anchors, rear USB opening and screw posts.
chamber_lid.stl — removable left lid; 32 x 32 access opening.
electronics_lid.stl — removable right rear electronics cover.
display_panel.stl — original 25-degree display wedge, superseded by Display_panel_replacement_OLED.stl.
cuvette_insert.stl — flip after printing, wide flange on top of lid; 15 x 15 opening.
cuvette_cap.stl — flip after printing, open end faces down. Opaque sample cover.
oled_test.stl — original OLED fit-test coupon, not a final assembly component.
Spectrophotometer_outer.scad — all parts in one independent editable source. Change part="body" to the required name and F6/F7.

Design assumptions and fit checks:
Optical chamber CAD V8 is 50 x 80 x 78.5; locating tray sized around 50 x 80.53. Breadboard footprint 56.37 x 82.58. Corner rails allow 0.65 clearance each side. The bottom of the chamber must sit flat; check screw heads are flush. Do not drill into existing optical chamber fixings. A small removable compressible foam pad on each side of the chamber lid can hold chamber down (nominal 3 mm gap). Secure breadboard with removable double-sided tape or hook-and-loop, not on exposed electrical contacts; allow for tape thickness. The low divider is not watertight and is open at both ends. Route wires around it and use cable ties loosely.
Cuvette access centre is estimated from V5 holder and V8 base geometry, assuming original mounting orientation; check alignment before printing lids. 15 mm reducer opening is provisional. Remove insert for larger access if cuvette sits recessed. Verify you can actually grip and remove the cuvette without dismantling the chamber. The cap has about 26 mm internal depth; reduce/extend as needed. Keep inner chamber light-tight; fill liquid outside instrument, clean spills before powering.
Original OLED fit-test panel assumed Adafruit 326 current revision; 23.5 x 14 visible aperture, provisional 24 x 21 hole spacing, four 2.4 x 4.4 slots. Physical display screen offset and hole locations not measured. Print coupon first, modify source if needed. Do not clamp glass; use small spacers/washers on PCB and suitably sized screws/nuts. Do not overtighten.
Rear USB opening 20 x 21, provisional alignment. Check plug size, orientation and wire bend clearance. Power via laptop USB; power bank optional. No internal battery mount.
Main lids use 3.4 clearance holes into 2.6 pilot holes (for short M3 plastic self-tapping screws, test first; do not force machine screws). 12 screw locations; fewer screws may suffice for trial fit. The display is independently screwed down and may be unscrewed when needed; wiring stays in place during ordinary access.

Print starting point: black opaque PLA or PETG, 0.2 layer height, 3-4 perimeters, 15-20% infill. Body flat base down; test bridge over rear opening (supports if needed). Display wedge open underside down, use removable supports under sloped roof as needed. Other parts flat as supplied. Check 142 x 112 footprint fits build plate. Check all actual clearances before final printing. Each STL verified as one watertight connected solid; physical fit not verified.
