# Cavera Web — User guide

Version 0.7.3 · Research beta

## 1. Start an analysis

Open https://muzair20.github.io/Cavera-Web/ in Chrome and wait for the scientific engine to initialize. Internet access is currently needed for external runtime libraries. Try a synthetic example before using experimental data. Synthetic examples are not experimental evidence.

## 2. Prepare recordings

Cavera accepts exported trace tables in TXT, CSV and XLSX formats. Each Excel worksheet can represent a separate recording. Use headers such as:

```text
Frame Time Green_Mean_ROI1 Red_Mean_ROI1 Trace_ROI1 Green_Mean_ROI2 Red_Mean_ROI2 Trace_ROI2
```

Time is in seconds and may restart at zero for each recording. Keep numeric values and meaningful worksheet/file labels (e.g., Baseline, 0-5, 10-15). Confirm ROI identity across recordings independently; matching ROI numbers alone do not prove that cells are identical. The exported Trace column may already be normalized: verify its definition before applying additional normalization.

## 3. Choose a module

### Multi-interval analysis

Import recordings from one experimental session, check their labels and order, identify the baseline/reference, select the signal and measurement, select ROIs and calculate. Inspect combined traces, interval progression, ROI heatmap and population summary. Compressed timelines omit unrecorded gaps; they do not measure or interpolate missing activity. Use separate workspaces for different days unless cell identity and comparison design are established.

### Continuous recording

Import a recording and inspect raw or normalized traces. Use a genuine reference window if normalization is needed. Raw fluorescence can be analyzed without a baseline. Inspect artifacts and recording stability before interpretation.

### Stimulus-evoked analysis

Import a recording and select ROIs. Choose Regular timing for equally spaced stimuli (first onset, interval, count) or Manual timing for actual onset timestamps. Numeric TXT/CSV timestamp files are supported. Specify pre- and post-stimulus windows and a pre-stimulus baseline window. Review the planner for overlapping or incomplete windows. Calculate, inspect trial overlays, individual ROI mean panels, combined ROI means, trial/population heatmaps and response probability. Review exclusions and candidate classifications manually. For stimuli every 5 seconds, a 2-second pre-window and 3-second post-window is an illustrative starting point, not a universal protocol. Residual calcium from previous stimuli may contaminate the baseline.

### Control comparison

Assign condition names and unique sample IDs. Independent comparisons average ROI measurements within each sample before summarizing across samples. Use one recording per independent sample in the current implementation. Paired ROI comparison requires exactly two recordings with verified matching cells. Multiple condition labels are supported. Normalized comparisons use within-recording baseline windows. Do not treat multiple ROIs from one animal as independent animals. Formal hypothesis tests are not included.

## 4. Scientific measurements

Let F(t) be the selected fluorescence signal and F0 the arithmetic mean of valid baseline samples.

| Measurement | Formula / meaning |
|---|---|
| Raw | F(t), in original signal units |
| F/F0 | F(t) / F0 |
| Delta F/F0 | (F(t) - F0) / F0 |
| Percent change | 100 × (F(t) - F0) / F0 |
| Z-score | (F(t) - F0) / baseline sample SD |
| Sample SD | sqrt(sum((x - mean)^2)/(N-1)) |
| SEM | SD / sqrt(N) |

Example: F0 = 150 and F = 240 gives F/F0 = 1.6, delta F/F0 = 0.6 and 60% change. Ratios require positive F0; Z-score requires positive baseline SD. Missing or invalid values must not be interpreted as zero. Select the full authentic baseline recording or a scientifically justified custom window; there is no universal 10–20 second baseline.

Population summaries average individual ROI means rather than pooling frames. SD/SEM describe the selected observational unit (ROIs, trials or independent samples depending on analysis). Sample SD/SEM are not estimable from a single observation.

## 5. Stimulus response metrics

Trial alignment sets stimulus onset to zero and normalizes each trial to its own pre-stimulus baseline. Peak is the maximum post-stimulus signal; time to peak is its relative time. Threshold latency is the first qualifying crossing, not validated biological onset. AUC uses trapezoidal integration. Response probability is the number of threshold-hit trials divided by valid trials (multiply by 100 for percent).

A 10% increase corresponds to F/F0 = 1.10 or delta F/F0 = 0.10. Set thresholds and minimum valid trials based on the experiment. Automatic candidate suggestions require manual review. Aligned calcium averages are PSTH-style fluorescence plots, not spike-count histograms.

## 6. Figure Studio and exports

Select a graph and open Figure Studio. Edit titles, fonts, colors, line and marker styles, axis ranges, variability, legends and figure proportions. Use shared Y-axis limits when comparing amplitudes across ROI panels. Use scatter summaries with individual points when a focused Y range is useful; bars should normally start at zero. Export PNG, SVG or interactive HTML as needed. PNG scaling increases pixel dimensions but does not guarantee embedded DPI metadata. SVG may contain rasterized WebGL elements. HTML graphs and reports may require internet access. Save reusable styles as JSON. Export numerical tables as CSV.

## 7. Projects and recovery

Use Save project / Save as to download a `.cavera` file containing imported traces and workspace settings. Open project from the homepage to restore it; results are regenerated from saved settings. Export methods and review reports after calculation. Reports contain the displayed graph and analysis information, not necessarily every graph.

Automatic recovery stores snapshots in IndexedDB on the current browser profile and website origin. Wait for the saving indicator before refreshing. Restore the previous session when prompted. Changes since the last completed snapshot can be lost. Browser storage may be cleared or unavailable; always keep portable project backups. Localhost recovery does not transfer automatically to the hosted website. Disable recovery or clear recovery data on shared computers. Full offline startup is not guaranteed.

## 8. Troubleshooting

- Import disabled: wait for engine initialization; check the status message and internet connection.
- Missing baseline: select an authentic reference or use Raw measurement.
- Missing ROI results: inspect invalid samples, baseline validity and selected ROI cohort.
- No stimulus response: verify onset timestamps, units, windows, thresholds and valid trial counts.
- Old website appearance: save your project, then hard-refresh Chrome (Ctrl+F5).
- Lost session: check the same browser profile and URL, then use recovery or a saved project.

## 9. Responsible use

This research beta is not comprehensively validated. Compare important results with independent calculations and inspect original traces. Fluorescence brightness depends on expression, imaging conditions and other technical factors. Avoid interpreting raw intensity as firing rate. Review motion, bleaching and other artifacts. Use synthetic/nonconfidential data until privacy verification and laboratory approval are complete.

Developer: Mohammad Uzair. Report reproducible issues with software version, browser version, analysis settings and synthetic examples; do not attach confidential recordings to public issue trackers.

## Multi-stimulus comparison (Web 0.8.1)

Import one recording per stimulus condition (for example Brush, Heat, Cold and Pressure). Rename each condition and enter its actual stimulus onset times in seconds, pre/post windows, baseline window, threshold, minimum valid trials and excluded trial numbers. Select recordings and ROIs, choose a common signal and normalization, and confirm that ROI labels identify the same cells across recordings. Calculate, then choose a heatmap metric or a single-ROI response plot. Export the trial table and condition summary separately. Missing ROIs remain NA, not zero. Compare equivalent windows and screening criteria; latency averages include detected crossings only. AUC uses the selected normalized signal, so F/F0 includes its baseline offset. SD/SEM on traces describe trials, not animals. This module is descriptive and does not establish sensory selectivity or statistical significance. Save a portable project to preserve settings and recordings.

## Sensory selectivity

Calculate multi-stimulus results, then choose a minimum mean peak increase (relative fluorescence units). Each condition must satisfy its own trial threshold, probability and minimum valid trial count. Missing or insufficient conditions prevent definitive selectivity classification. Review automatic candidates manually; reviews do not change automatic plots. Export classifications separately. UpSet counts exclude incomplete ROIs; population percentages include them. Regular timing generates onsets; manual timing accepts numeric TXT/CSV without headers.

### Multi-stimulus panel layout (0.8.2)
Shared Y-axis scale is enabled by default for amplitude comparison. Disable it to inspect small responses independently. Panel height expands to avoid overlapping labels, including during static export.
