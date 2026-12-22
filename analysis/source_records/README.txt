SOURCE DATA AND TRACEABILITY
The scripts use the extracted CSV datasets in ../data/. Original records are preserved separately in the local research archive. The following source documents are not redistributed in this repository copy because the raw PDFs contain personal author metadata and provenance/redistribution permission for the reference XML has not been confirmed:

- analysis/source_records/LOWER UKNOWN CONCENTRATIONS.pdf
- analysis/source_records/SENSOR READINGS .pdf
- analysis/source_records/UNKNOWN SAMPLES SENSOR READING.pdf
- analysis/source_records/soka.xml
- analysis/data/ageing/aged_juice_readings_source.pdf

The extracted records retain their original source-page/sample labels, raw counts, printed absorbances, calibration and duplicate flags. The replacement blackcurrant measurement and water blanks are retained in the corresponding updated CSV datasets. Earlier lower-range CSVs in this directory are historical comparisons only.

The original storage-log audit can be repeated by an authorised reviewer by placing the unchanged aged_juice_readings_source.pdf at analysis/data/ageing/aged_juice_readings_source.pdf and running python analysis/verify_ageing_source.py with Poppler pdftotext available. The historical audit results are in analysis/results/ageing_source_audit.txt. The main numerical analysis and plotting do not require the PDF or XML. The reference-derived CSVs are included for controlled reproducibility; permission to share these values must be confirmed. Do not substitute synthetic data for missing records.
