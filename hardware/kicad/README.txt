ST1 SPECTROPHOTOMETER — EDITABLE KICAD WIRING SCHEMATIC

OPEN IN KICAD
1. Extract the entire ZIP into a folder on your computer.
2. Open ST1_wiring.kicad_pro in KiCad. Double-click the schematic entry, or open ST1_wiring.kicad_sch directly in the Schematic Editor.
3. Keep ST1.kicad_sym and sym-lib-table in the same folder as the project; they contain the custom logical module symbols. Use KiCad 8 or newer. The file was successfully processed and checked with KiCad 10.0.8.
4. ST1_wiring.pdf is the vector A4 export. ST1_wiring.png is the cropped 300 dpi image for the report/appendix.

DOCUMENTED CONNECTIONS
- Nano 3V3 -> AS7343 2V-5V, OLED VIN, resistor R1.
- Nano GND -> sensor GND, OLED GND, white LED cathode.
- Nano A4/SDA -> AS7343 SDA and OLED DATA/SDA.
- Nano A5/SCL -> AS7343 SCL and OLED CLK/SCL.
- R1 (220 ohms) -> LED anode; cathode -> GND. LED remains on while supplied.
- AS7343 INT not connected. Unused module header pins omitted.
- I2C addresses AS7343 0x39; final OLED 0x3C.

VERIFICATION
Based on the ST1 project wiring documentation (Appendix A.4 and the prior hardware diagram). KiCad ERC: 0 errors, 0 warnings. The exported netlist was checked against each of the intended nets. This is a logical module-level schematic, not a PCB footprint-level design or a new physical wiring inspection. The replacement OLED's exact pin markings and breadboard placement were not independently inspected; verify them against the actual unit before connecting power. Do not route 5 V to the I2C pins. Common ground is required.
