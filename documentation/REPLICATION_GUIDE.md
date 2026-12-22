# Replication guide

This guide documents the final v1 firmware (0.05 AU guard), assembly, calibration and operating procedure. It distinguishes nominal design dimensions and proposed replication settings from measured or recorded values.

## Scope

The transmission spectrophotometer identifies five commercial fruit drinks and estimates a nominal dilution label. The frozen model is a teaching prototype, not a validated food-quality or freshness instrument. See the [optical system diagram](../hardware/optical_system.png) and the prototype photograph below.

## Bill of materials and tools

| Component (qty 1 unless stated) | Identifier / source | Final (£) | Project (£) |
| --- | --- | --- | --- |
| Arduino Nano 33 BLE Sense Rev2 | ABX00069; Sensor CDT | 0.00 | 0.00 |
| AS7343 breakout | PIM707; Pimoroni | 18.90 | 18.90 |
| AS7341 breakout (unused) | Pimoroni | 0.00 | 15.60 |
| Original OLED (failed) | Pimoroni; purchased | 0.00 | 18.60 |
| Replacement OLED, 128 × 64 | Previously owned; SSD1306-compatible | 0.00 | 0.00 |
| White LED + 220 Ω resistor | Sensor CDT; LED model unrecorded | 0.00 | 0.00 |
| Breadboard, jumpers and headers | Sensor CDT; 1 set | 0.00 | 0.00 |
| Opaque black PLA (incl. supports) | Makerspace; £0.02/g | 5.85 | 9.01 |
| Fixings and USB data cable | Sensor CDT; 1 set | 0.00 | 0.00 |
| 10 mm nominal path cuvettes; samples | Sensor CDT; as required | 0.00 | 0.00 |
| Delivery | Pimoroni | — | 3.90 |
| Total recorded expenditure (£) |  | 24.75 | 66.01 |

*Table A1. Final device and recorded development expenditure; purchased components include VAT. Supplied and reused items incurred no additional procurement expenditure; replacement values are not included.*

Final PLA estimate £5.85; all recorded prints £9.01, using sliced filament mass × £0.02/g. Recorded project expenditure leaves £8.99 of the £75 budget; one initial cover print is unrecorded. Final costs exclude delivery. Thus £66.01 is a recorded estimate, not the complete replacement-cost bill or an independently audited final total.

Tools: 3D printer, Bambu Studio or compatible slicer, OpenSCAD (editable model files), calipers, multimeter, screwdrivers, pipettes/tips, lint-free wipes, USB data cable and computer with Arduino IDE and Python/Jupyter. Soldering equipment if headers need fitting (trained users only).

Safety: Follow makerspace rules. Disconnect USB before rewiring; fill and wipe cuvettes away from electronics. The enclosure is not watertight.

## CAD files and mechanical assembly

Print the eight final-design meshes listed below. Files are relative to hardware/cad/; the complete CAD drawing set is linked below. All dimensions are nominal CAD dimensions in mm, not measured print dimensions. Use the matching SCAD source and imported mesh dependencies together.

| Sheet | Part | Mesh path | W × D × H |
| --- | --- | --- | --- |
| 01 | Outer body | outer/body.stl | 142 × 112 × 84.5 |
| 02 | Optical chamber V8 | optical/Box_body_V8.stl | 50 × 80 × 78.5 |
| 03 | Holder V5 | optical/Cuvette_Holder_V5.stl | 30 × 25.4 × 56 |
| 04 | Replacement OLED panel | outer/Display_panel_replacement_OLED.stl | 76.8 × 50 × 18.85 |
| 05 | Outer optical lid | outer/chamber_lid.stl | 64.8 × 112 × 3 |
| 06 | Electronics lid | outer/electronics_lid.stl | 76.8 × 61.8 × 3 |
| 07 | Access insert | outer/cuvette_insert.stl | 38 × 38 × 5.2 |
| 08 | Removable cuvette cap | outer/cuvette_cap.stl | 43.3 × 43.3 × 28 |

*Table A2. CAD inventory; printable and dimensioned sources correspond to the intended final revisions. Earlier designs are retained for provenance, not for assembly.*

![Prototype with lids removed](../evidence/assembly.jpg)

*Figure A1. Actual prototype with lids removed: optical chamber and cuvette at left; breadboard and wiring at right; replacement OLED panel at front; removable cap and access insert at upper right. The image documents the physical build, not an as-built dimensional survey.*

1. Print and inspect. Use opaque black PLA. Suggested starting settings (not recovered print settings): 0.20 mm layers, 3–4 perimeters, 15–20% infill, supports as needed. Check slicer preview, remove supports, and test mating pieces and OLED fit before full assembly.

2. Mount optics. Place the AS7343 facing the cuvette at the 7.10 × 4.56 mm slit. Use screws fitting the two Ø2.7 mm CAD holes (13.5 mm pitch). Fit the LED through its Ø5.3 mm entry, opposite the sensor; light must traverse the two clear faces of the cuvette. Keep apertures unobstructed.

3. Install holder and wiring. Secure V5 to V8 using the bottom slots. Route the sensor and LED leads through the 20 × 15 mm rear cable opening, leaving enough slack for lid fitting. Check the cuvette can be inserted without shifting LED or sensor.

4. Fit the housing. Seat the chamber and breadboard in the outer body; secure wiring clear of lids. Fit the replacement OLED on its 25° panel with compatible screws/spacers, avoiding force on the glass. Assemble the electronics lid, outer optical-compartment lid, access insert and removable cap. Inspect for light leaks, including at the cable exit. No separate inner lid has been identified in the supplied files; reproduce actual shielding and document any extra cover needed.

5. Inspect before powering. Check that the cuvette seats consistently, covers close, and there are no loose fasteners, trapped wires or liquid. Actual screw lengths, final fit tolerances and printer settings were not recorded; confirm fit rather than forcing components.

## Electrical connections

Connect with USB disconnected. Use the Nano 3V3 and GND breadboard rails. Both modules share SDA and SCL; the external LED is continuously powered through its series resistor. Use pin labels, not wire colours.

| Nano / rail | AS7343 breakout | OLED (I²C) | LED branch |
| --- | --- | --- | --- |
| 3V3 | 2V–5V / VIN | VIN | 220 Ω → LED anode |
| GND | GND | GND | LED cathode |
| A4 / SDA | SDA | DATA / SDA | — |
| A5 / SCL | SCL | CLK / SCL | — |

*Table A3. Shared 3.3 V wiring. AS7343 INT is unused. The replacement OLED’s printed labels must be checked; do not apply 5 V to the I²C pins.*

![Module-level wiring schematic](../hardware/wiring.png)

*Figure A2. KiCad module-level schematic. I²C addresses: AS7343 0x39, OLED 0x3C. Junction dots mark connected wires; other crossings are not connected. The archive includes the editable KiCad project and PDF.*

Check LED polarity (anode → resistor; cathode → GND) and rail continuity with a multimeter before power-up. Verify supply polarity and I²C addresses using the supplied scanner if necessary; electrical-rule checking does not prove physical wiring is correct.

## Firmware installation

1. Extract and install. Extract the entire archive. Install Arduino IDE, Arduino Mbed OS Nano Boards via Boards Manager, and SparkFun AS7343 Arduino Library, Adafruit GFX Library and Adafruit SSD1306 via Library Manager; accept required dependencies. Record installed versions; original versions were not logged.

2. Open the deployed sketch. Open firmware/JuiceSpectrophotometer/JuiceSpectrophotometer.ino. Keep JuicePrediction.h in the same sketch folder. Select the Nano 33 BLE/Sense Rev2-compatible board entry and correct USB port; verify and upload. Close any other serial applications. If upload fails, double-press reset to enter the bootloader and select the newly enumerated port.

3. Verify the model. Keep USE_EXPLORATORY_RIDGE = false. Accepted result messages identify v1 / guard 0.05. Do not upload the older analysis/Arduino/ firmware (historical 0.02 AU threshold).

| Setting | Deployed value |
| --- | --- |
| Sensor acquisition | 64× gain; 18-channel AutoSMUX; internal LED disabled; external white LED always on |
| Recorded channels (nm) | 405, 425, 450, 475, 515, 550, 555, 600, 640, 690, 745 |
| Block size / timing | 25 scans; 500 ms delay per scan (≥12.5 s plus acquisition); integration timing library default, unrecorded |
| Blank / absorbance | 25-count mean I₀ for each channel; A = −log₁₀(I/I₀). Dark offsets are zero in v1, not measured. |
| Inference | Nine interior channels (425–690 nm); L2 normalisation, training-set standardisation, 1-NN (20 condition means); class-specific ĉ = α + βA₄₅₀ |
| Invalid counts | Blank mean ≤0 or ≥999 on any of 11 channels; sample interior count ≤0 or ≥999, or nonfinite absorbance, rejects block. 999 is empirical, not ADC full scale. |
| Weak signal / estimate | Reject if max absolute mean interior absorbance ≤0.05 AU. Suppress OLED concentration if any interior count <10 or estimate outside 2.5–10%. Serial retains raw estimate for accepted identity. |

*Table A4. Settings checked against the final sketch and model header. A library change can affect sensor behaviour; preserve measured settings and rebuild records.*

## Calibration and user operation

1. Connect. Open Serial Monitor (115200 baud) after USB upload. Allow the LED to stabilise; the required warm-up duration was not quantified. Alternatively use the serial collector described in Logging and computational reproduction, never both simultaneously.

2. Calibrate the blank. Fill a clean cuvette with approximately 3 mL water. Wipe clear faces, seat fully and close the cap. Type b and send (Enter). Wait for “Blank calibration complete” in Serial Monitor and “Blank calibrated / Insert sample; m” on the OLED. Save the blank reference vector. Repeat after reset, movement or changes to illumination.

3. Check the blank. With water still in the chamber, send m without recalibration. Water should show “UNIDENTIFIED / Blank / weak signal”. For a proposed repeatability check, remove and reinsert three times and log all blocks. If correctly rejected on weak signal, proceed; if water is classified as juice or an invalid-count error occurs, investigate alignment, contamination, illumination and drift, recalibrate and repeat.

4. Measure the sample. Gently mix the juice, avoid bubbles, wipe the cuvette and use the same orientation. Close the sample cap. Send m and wait for 25 readings and the prediction. Record the identity, nominal estimate, warnings and raw serial readings. Repeat twice for three technical blocks per preparation. Use r only to reinitialise the OLED if necessary.

5. Read the result. A displayed value is an estimate, not a certified concentration. “Outside 2.5–10%”, “No reliable conc.”, “Blank / weak signal” or invalid-reading warnings must not be interpreted as valid concentrations. An Apple: use caution message indicates extra caution for that class. Keep failed predictions in evaluation records. Do not extrapolate or infer freshness.

![Water rejection and out-of-range display](../evidence/final_display_comparison.jpg)

*Figure A3. Physical OLED demonstration after guard update: (a) water rejected as blank/weak signal; (b) blackcurrant identified but concentration withheld as outside the calibrated range. These examples demonstrate warning behaviour, not independent validation.*

## Dilution preparation and validation

All historical dilution labels are nominal. The cuvette fill was approximately 3 mL; pipette records are incomplete. For a reproducible new preparation first choose and record the convention:

Carton-stock fraction: Vstock = 3000c/100 µL, where c is the percentage of the carton beverage in the mixture.

Nominal fruit content: Vstock = 3000c/f µL, where f is the labelled fruit percentage of the carton (same units as c). Vwater = 3000 − Vstock µL. This convention is only possible if c ≤ f. Do not mix conventions.

The following table shows calculated stock/water volumes if the desired percentage represents nominal fruit content. These recipes are provided for replication; they are not verified historical pipette logs. Carton declarations used for the calculation were apple/orange/pineapple 100%, cranberry 27%, and blackcurrant 12%. See [nominal dilution recipes](nominal_dilution_recipes.csv) for the calculated alternatives; empty actual-volume fields reflect unavailable historical preparation records.

| Carton fruit content | 2.5% | 5% | 7.5% | 10% |
| --- | --- | --- | --- | --- |
| 100% (apple, orange, pineapple) | 75 / 2925 | 150 / 2850 | 225 / 2775 | 300 / 2700 |
| 27% (cranberry) | 278 / 2722 | 556 / 2444 | 833 / 2167 | 1111 / 1889 |
| 12% (blackcurrant) | 625 / 2375 | 1250 / 1750 | 1875 / 1125 | 2500 / 500 |

*Table A5. Calculated stock/water volumes (µL) per 3000 µL preparation, rounded to nearest µL. The 100% row also applies to the carton-stock fraction convention for all five drinks.*

Calibrate with water. Record the stock/brand/batch, target convention, actual pipetted volumes, temperature if available, sample ID, blank ID, cuvette orientation, timestamp and operator observations. Use identical preparations for DIY and reference comparisons; record the reference instrument settings/path length. Record three 25-scan technical blocks for each of five drinks × four calibration levels (20 conditions); separate preparations are required for truly independent validation. Historical test sets used five preparations each at higher and lower ranges; lower targets: apple 4%, cranberry 8%, orange 6%, pineapple 3%, blackcurrant 9%. The duplicated blackcurrant block was replaced. Historical 50% and 100% labels may denote carton-stock fractions; do not convert them into absolute fruit concentrations without records.

## Logging and computational reproduction

Manual logging. Copy the Serial Monitor output to a labelled text file, including blank reference, 25 spectra, prediction and warnings for every block. Save unsuccessful blocks and document any replacement rather than discarding them silently.

Optional collector. From the extracted repository root, create a Python virtual environment and install dependencies with python -m pip install -r requirements.txt. Close Serial Monitor; run python firmware/collect_serial.py. Choose the detected port, enter b to calibrate, m plus a sample label to log, q to quit. The logger creates spectra_YYYYMMDD_HHMMSS.txt. It was syntax-checked, not physically tested.

Analysis. From the repository root run the individual scripts or open the corresponding executed notebooks in analysis/: analysis.py / Final_analysis.ipynb, dye_analysis.py / Food_dye_analysis.ipynb, extended_analysis.py / Extended_analysis.ipynb, and ageing_analysis.py / Ageing_analysis.ipynb. The individual analyses were rerun successfully in the earlier verification; the all-in-one notebook timed out.

Figures and uncertainty. Open analysis/ST1_Report_figures.ipynb in Jupyter from analysis/, or run ST1_Report_figures.py there. It uses saved CSVs in results/; exports PNG/SVG and illustrative coefficient-covariance calculations. The included plotting notebook generates the six companion plots and uncertainty table; its figure numbering is independent of the submitted report. Source uncertainty and storage limitations are discussed in [the results guide](RESULTS_GUIDE.md) and [the storage study](AGEING_ANALYSIS.md); do not treat repeat scans as independent samples.

Reproduction record: Python 3.13.5, NumPy 2.3.5, pandas 2.2.3, scikit-learn 1.8.0, Matplotlib 3.10.8. See documentation/REPRODUCIBILITY_CHECK.txt. Source audit: analysis/verify_ageing_source.py (requires Poppler pdftotext and the authorised original PDF; see the [source inventory](../analysis/source_records/README.txt)). Historical evidence is distinct from retrospective reconstruction.

## Troubleshooting and quality control

| Symptom | Action |
| --- | --- |
| JuicePrediction.h missing | Extract the complete archive; keep .ino and .h in the same named sketch folder. |
| No serial port / upload failure | Close other serial clients; reconnect data-capable USB, select the correct port. Double-reset for bootloader upload. |
| AS7343 not found / no scan | Disconnect power; check 3V3, common GND, SDA/SCL and pin labels. Run firmware/I2CScanner/I2CScanner.ino; expect 0x39. Re-upload final sketch afterward. |
| OLED blank | Verify power, wiring and 0x3C address. If scan confirms a different address, change display.begin address consistently, rebuild and document. Use r to refresh. |
| Invalid blank / count error | Clean cuvette and check orientation, LED, aperture and light leakage. Recalibrate with b. Do not use invalid readings. Dark samples may need dilution; investigate gain/timing in a new calibration. |
| Water classified as juice | Inspect cap, enclosure, alignment and drift. Recalibrate; repeat independent water QC. Record failures; do not raise threshold without revalidation. |
| Weak sample / incorrect identity | Weak absorption and overlapping spectra can cause rejection/misclassification. Confirm nominal recipe and inspect dilution/handling. Record result without relabelling or training on test data. |
| Outside 2.5–10% or low counts | Do not report extrapolated/suppressed numbers. Prepare a new dilution within range (record factor and convention); recalibrate and remeasure. |
| Unstable repeats / spill | Check bubbles, settling, fingerprints, cuvette orientation and cable movement. Disconnect USB immediately if liquid reaches electronics; clean/dry and inspect before re-use. |
| Python cannot find results | Start in the correct folder; install requirements in the selected environment. Keep data/results relative paths intact. |

## Licensing and attribution

See [licensing and provenance](../LICENSE_NOTES.md) for the scope of proposed licences and third-party dependencies. Permission checks must be completed before repository sharing.

## Component and design references

Arduino Nano 33 BLE Sense Rev2: https://docs.arduino.cc/hardware/nano-33-ble-sense-rev2/

SparkFun AS7343 Arduino Library: https://github.com/sparkfun/SparkFun_AS7343_Arduino_Library

Pimoroni AS7343 breakout (PIM707): purchase record and manufacturer product identifier; part fitted to the prototype.

Adafruit SSD1306 library: https://github.com/adafruit/Adafruit_SSD1306

DFRobot AS7341 optical chamber design inspiration: https://community.dfrobot.com/makelog-308416.html

CERN Open Hardware Licence: https://ohwr.org/cernohl/

MIT licence: https://opensource.org/license/mit

Creative Commons Attribution 4.0: https://creativecommons.org/licenses/by/4.0/

## Engineering drawing set

The eight following sheets provide orthographic and isometric views, nominal dimensions and critical apertures/mounting features. Refer to the numerical dimensions rather than scaling exported illustrations. For dimensioned native-size sheets, use the [combined drawing set](../hardware/drawings/ST1_dimensioned_CAD_drawings.pdf). Editable/printable part files are listed in Table A2. No physical tolerances or as-built measurements are asserted.

- [outer enclosure](../hardware/drawings/01_outer_enclosure.pdf)
- [optical chamber V8](../hardware/drawings/02_optical_chamber_V8.pdf)
- [cuvette sensor holder V5](../hardware/drawings/03_cuvette_sensor_holder_V5.pdf)
- [replacement OLED panel](../hardware/drawings/04_replacement_OLED_panel.pdf)
- [optical compartment lid](../hardware/drawings/05_optical_compartment_lid.pdf)
- [electronics compartment lid](../hardware/drawings/06_electronics_compartment_lid.pdf)
- [cuvette access insert](../hardware/drawings/07_cuvette_access_insert.pdf)
- [cuvette cap](../hardware/drawings/08_cuvette_cap.pdf)
