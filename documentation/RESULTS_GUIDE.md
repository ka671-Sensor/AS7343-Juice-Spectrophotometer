# Evaluation results and figure guide
Historical analysis — 16 December 2026. Original frozen v1 validation is retained; all later model and threshold comparisons are retrospective. Nominal labels are used pending confirmation of preparation volumes.

## Headline metrics
| Measure | Value | Scope |
|---|---:|---|
| v1 cross-validation classification | 45/60 (75.0%) | Before rejection; entire concentration held out |
| v1 cross-validation classification | 43/60 (71.7%) | Original 0.02 AU guard, rejects count as failures |
| v1 higher unknowns | 4/5 samples (80%); 12/15 blocks | Original 0.02 guard, 3 invalid orange blocks |
| v1 lower unknowns | 2/5 samples (40%); 7/15 blocks | Original 0.02 guard, replacement blackcurrant included |
| v1 lower unknown concentration MAE / RMSE | 2.677 / 3.212 pp | 14 accepted blocks, includes misclassification and extrapolation |
| Known-identity regression CV MAE | 2.240 pp (A450); 1.856 pp (ridge) | 60 held-out blocks; exploratory comparison |
| v1 with guard 0.05 | 39/60 CV; 7/15 lower; 12/15 higher | Retrospective replay |
| Water rejection | 5/9 → 8/9 | 0.02 → 0.05 AU, existing full blocks |
| Training juice rejection | 3/60 → 8/60 | All additional rejected blocks apple |
| Lower unknown juice rejection | 1/15 → 3/15 | All three 4% apple blocks rejected at 0.05 |

Sample-level Wilson 95% intervals are wide: higher 37.6–96.4%, lower 11.8–76.9%; only five preparations per experiment. These intervals are descriptive, assuming independent sample preparations, not population-generalisation guarantees. The 25 scans and three technical repeats must not be counted as independent preparations. High concentration outputs are outside the validated range; do not report their MAE as meaningful calibrated concentration performance.

## Additional classifiers
Six configurations evaluated with leave-one-concentration-out folds; train 15 condition means and test 15 held-out measurement blocks per fold. Standardisation is fitted only on each fold's training means. Features for the new logistic models are six normalised spectral contrasts (515–640, 515–450, 425–640, 450–640, 555–640, 690–640 nm) and mean absorbance plus A450. Normalisation has an L2 norm floor of 0.06 AU. The hierarchy separates berry vs pale, then fits separate within-group logistic classifiers. All models fitted on the original data only; no test-set fitting. The uncertainty rule rejects when (d2−d1)/d2 < 0.15, using nearest distances to different classes in the standardised normalised feature space. This is a fixed exploratory margin, not a probability or validated confidence level.

At 0.05 AU guard, both centred SVM and hierarchy recover all three lower-range cranberry blocks (v1: one of three); all three apple blocks remain below the guard. Hierarchy recognises one of three pineapple blocks, whereas v1 recognises none; it loses one orange block. Centred SVM recognises no pineapple blocks. Neither alternative matches v1's training CV or higher-range performance. The margin rule removes two additional lower blocks (including one correct orange), so do not deploy it. Retain the tested v1 firmware.

## Baseline and physical testing
The three newly collected pre-update blank means across nine channels were 0.00359, 0.01865 and 0.03325 AU; maximum absolute mean channel values were 0.00986, 0.02416, 0.04384 AU. Drift/positioning/illumination are plausible contributors, not isolated causal findings. A prior initial blank reached 0.07038 AU; 0.05 guard cannot guarantee rejection. After update, water was rejected once on-device; orange (~6%, unconfirmed) classified correctly with 9.1% rounded OLED output, and 9% blackcurrant correctly identified with 11.706% serial estimate suppressed on screen. Original water false positive (Apple 5.227%) and cranberry false positive (Blackcurrant 0.590%) remain documented. The hardware snippets contain only partial spectra; serial predictions and photographs are evidence of functionality, not a new complete quantitative validation set.

## Analytical figures
| Figure | Caption / purpose |
|---|---|
| 01 | Juice spectral fingerprints; original condition averages. |
| 02 | DIY and reference absorbance at 450 nm versus nominal concentration; low-range linear fits. |
| 03 | Initial and earlier final water blanks; mean and SD across three blocks. |
| 04 | PCA of 20 training-condition means using nine standardised channels; PC1 96.97%, PC2 2.97%. |
| 05 | Original classifier cross-validation comparison, including original guard. |
| 06 | Original v1 independent confusion matrices, technical measurement blocks; rejection retained. |
| 07 | Lower-range original v1 concentration predictions; identity errors and extrapolations retained. |
| 08 | Spectral fingerprints of the lower-range independent samples. |
| 09 | Known-identity concentration regression CV MAE. |
| 10 | DIY–reference nominal-channel agreement; historical concentration labels include differing dilution conventions. |
| 11 | Dye and water spectra; DIY mean ± between-block SD; green low-count/missing channels flagged. |
| 12 | New classifier comparison across CV and both retrospective unknown sets, rejections counted as failures. |
| 13 | Sensitivity of water and juice rejection to threshold. |
| 14 | Water maximum absolute channel means across three calibration sessions; each point one 25-scan block. |
| 15 | Hardware demonstrations; approximate sample concentrations identified, not a fresh independent test. |

Figure 10 compares all labelled concentrations (321 matched nominal channels, r=0.939, RMSE=0.437 AU); high-level stock versus fruit-content labels require verification, so do not claim traceable agreement. Red and blue dyes peak near the reference bands (515 vs 520 nm; 600 vs 616 nm); green has 75 missing DIY 405 nm readings and 24 missing reference points. Red/blue RMSE 0.448/0.393 AU; green RMSE 0.945 AU across available matched channels; all descriptive and concentration/path equivalence unverified. No spectral response convolution.

## Files and reproducibility
`analysis/results/` contains the underlying CSVs; `analysis/figures/` PNG and SVG; `analysis/Extended_analysis.ipynb` is executed; scripts regenerate all figures. For exact historical results see `test_summary.csv` and `independent_and_diagnostic_predictions.csv`. For new work see `extended_classifier_summary.csv`, `extended_per_class.csv`, `extended_classifier_predictions.csv`, `guard_threshold_sweep.csv`, `all_water_block_means.csv`, `hardware_demonstrations.csv` and `sample_level_intervals.csv`. `analysis/data/` preserves input datasets and frozen parameters. Do not silently overwrite historical validation. Original preparation recipes and some component identifiers were not independently verified.

## Ageing extension (18 December 2026)
See `AGEING_ANALYSIS.md` for source audit, inclusion rules, descriptive comparisons, frozen model sensitivity and all new figures/tables. Figures 16–20 are included. The observed two-time-point changes are not evidence of a validated freshness classifier.
