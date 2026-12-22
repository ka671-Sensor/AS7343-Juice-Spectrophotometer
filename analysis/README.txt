ANALYSIS AND MODEL REPRODUCTION

Run from the repository root:
  python -m pip install -r requirements.txt
  python analysis/analysis.py
  python analysis/dye_analysis.py
  python analysis/extended_analysis.py
  python analysis/ageing_analysis.py

Alternatively launch Jupyter in analysis/ and run Final_analysis.ipynb, Food_dye_analysis.ipynb, Extended_analysis.ipynb, and Ageing_analysis.ipynb. Saved CSVs and PNG/SVG plots are in results/ and figures/. ST1_Report_figures.ipynb and ST1_Report_figures.py generate the six supplementary plots and uncertainty table from the saved analysis. See REPORT_FIGURES_README.md.

DATA: All concentration labels are nominal. Actual preparation volumes and fruit-content versus carton-stock conventions were not independently verified. The duplicate original block and replaced lower blackcurrant result are recorded; the malformed lower blank745 metadata is not used in the absorbance/count analyses. Rejections are retained. Technical scans and repeated blocks are not independent preparations. Original source PDFs/XML are retained separately, and the extracted measurements and reference inputs are provided here for computational reproducibility (subject to sharing permission).

MODEL: The original v1 is frozen L2-normalised, training-set-standardised 1-NN with class-specific A450 concentration regression. The original 0.02 AU threshold reflects historical validation. The deployed firmware uses v1 with the revised 0.05 AU guard. The ridge, hierarchy, contrast and margin alternatives are retrospective and not deployed. A fresh independent test is needed to assess their prospective performance.

FIRMWARE: Use firmware/JuiceSpectrophotometer/ from the repository root. The analysis/Arduino/ directory contains historical code for the original validation, not the deployed sketch.

REFERENCE: Nominal-channel comparison is descriptive, without response-function convolution or independently verified concentration/path-length equivalence. Green dye has missing and low-count observations; yellow is reference-only. No equivalence to a calibrated laboratory spectrophotometer is established.

STORAGE: See documentation/AGEING_ANALYSIS.md for recorded and reconstructed outcomes, distinct-vector counts, source audit limitations and sensitivity analyses. This is not a validated freshness classifier.
