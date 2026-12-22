# Supplementary plotting and uncertainty

Open ST1_Report_figures.ipynb in Jupyter from analysis/, or run ST1_Report_figures.py from this directory. The scripts use saved analysis CSVs in results/ and data/frozen_model.json, and export PNG/SVG to report_figures/. Install the repository's requirements.txt first.

The six companion plots (Figures 3–8 in the plotting notebook) and uncertainty_examples.csv are provided. Notebook numbering is local to this figure set; the final report may use different numbering or edited captions/layouts. The calculations are derived from measured data and archived fitted coefficients, not new experimental validation. The supplied figure notebook is the original companion version, not a later report-specific edit.

The coefficient-covariance calculation assumes independent absorbance and ordinary least squares coefficient estimates. It does not quantify classification, preparation, unmodelled drift or additional prediction residuals.
