Firmware v1: 0.05 AU guard and OLED warning behaviour, 16 December 2026.
Extract the entire ZIP. Open JuiceSpectrophotometer/JuiceSpectrophotometer.ino.
Both .ino and .h must remain together. Backup your original working sketch first.
Classifier weights, regression coefficients, sensor settings, and acquisition remain unchanged.
Guard: maximum absolute channel mean <=0.05 AU (previously 0.02 AU).
This rejects 3/3 new water blocks, 8/9 all recorded water blocks, and 8/60 original low-concentration juice blocks. All three 4% apple validation blocks are rejected. This is a retrospective guard selection, not new validation. Prior model evaluation should be retained.
OLED hides the concentration when out of range or low raw intensity. Serial preserves raw estimate for research. Name font size is smaller for Blackcurrant. The guard update was demonstrated on the physical instrument. The archived sketch has not been independently recompiled against recorded Arduino library versions or physically retested during the computational audit.
After uploading, recalibrate with b and test fresh water with m, then a known dilute juice. Historical evaluation results are retained under the original threshold.
