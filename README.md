# AS7343 juice spectrophotometer

A low-cost transmission spectrophotometer for identifying five fruit drinks and estimating nominal dilution labels using a white LED, AS7343 multispectral sensor, Arduino Nano 33 BLE Sense Rev2 and OLED display. The enclosure and optical chamber are 3D printed.

![Prototype, with optical chamber and electronics exposed](evidence/assembly.jpg)

## Quick start

1. Follow the [replication guide](documentation/REPLICATION_GUIDE.md), [CAD drawings](hardware/drawings/ST1_dimensioned_CAD_drawings.pdf) and [wiring diagram](hardware/wiring.pdf) to assemble the instrument.
2. In Arduino IDE, install the Nano board package and the sensor/display libraries listed in the guide. Open [JuiceSpectrophotometer.ino](firmware/JuiceSpectrophotometer/JuiceSpectrophotometer.ino) with **JuicePrediction.h** in the same directory. Select the correct board and serial port, then compile and upload.
3. Open Serial Monitor at **115200 baud**. Insert a clean water blank, close the cap and send **b**. Wait for calibration; use **m** with water to check rejection before inserting juice.
4. Insert a sample, close the cap and send **m**. The instrument collects a block of 25 spectra and reports identity, dilution estimate and quality warnings. **r** refreshes the OLED. Record raw data and warnings; never interpret rejected or out-of-range estimates as reliable concentrations.

The deployed sketch uses frozen v1 with the **0.05 AU** guard and USE_EXPLORATORY_RIDGE=false. The archived 0.02 AU firmware under analysis/Arduino is retained for historical validation only.

## Hardware

| Component or file | Description |
|---|---|
| [Bill of materials](hardware/BOM.csv) | Purchased components, supplied equipment, fabrication and development costs |
| [CAD models](hardware/cad/) | STL / editable SCAD files and earlier iterations; V8 chamber and V5 holder |
| [Engineering drawings](hardware/drawings/) | Eight dimensioned sheets (nominal dimensions, not as-built measurements) |
| [KiCad files](hardware/kicad/) | Editable module-level schematic, symbol library, wiring export and ERC record |
| [Optical system diagram](hardware/optical_system.png) | Transmission geometry and component arrangement |

Recorded direct expenditure for the final device was £24.75; recorded development expenditure was £66.01 including delivery and estimated print costs. An initial prototype cover was not recorded. Supplied and reused components incurred no additional procurement expense; replacement prices are excluded.

## Reproduce the analysis

Install Python 3 and the project dependencies in a virtual environment. From the repository root:

    python -m pip install -r requirements.txt
    python analysis/analysis.py
    python analysis/dye_analysis.py
    python analysis/extended_analysis.py
    python analysis/ageing_analysis.py

Alternatively open the four corresponding notebooks from the analysis directory in Jupyter. For the companion figure set and illustrative uncertainty table:

    cd analysis
    python ST1_Report_figures.py

See [analysis overview](analysis/README.txt), [results guide](documentation/RESULTS_GUIDE.md), [storage study](documentation/AGEING_ANALYSIS.md), and [reproduction record](documentation/REPRODUCIBILITY_CHECK.txt). Saved measurements, frozen coefficients, results, plots and verification records are included. The original PDF/XML source records are retained separately; the [source inventory](analysis/source_records/README.txt) explains audit access. The all-in-one notebook is a convenience driver; the individual analyses were previously verified separately.

## Scope and limitations

Calibration uses five drinks at four nominal dilution labels (2.5%, 5%, 7.5% and 10%). The 25 scans and repeated blocks are technical repeats, not independent sample preparations. The historical original model and later rejection threshold comparisons are distinguished. Optical geometry, baseline instability, preparation uncertainty and overlapping spectral features limit quantitative accuracy. The storage experiment has only two time points and no independent storage replicates, and does not validate a freshness classifier. The prototype is not a certified food-quality instrument.

## Licensing and provenance

See [LICENSE_NOTES.md](LICENSE_NOTES.md). Original contributions, imported designs, source records and reference data have distinct rights considerations; the proposed licences are not yet applied. The repository copy must not be published or redistributed until the relevant permissions are confirmed.
