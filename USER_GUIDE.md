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

## Multi-stimulus comparison

Import one recording per stimulus condition (for example Brush, Heat, Cold and Pressure). Rename each condition and enter its actual stimulus onset times in seconds, pre/post windows, baseline window, threshold, minimum valid trials and excluded trial numbers. Select recordings and ROIs, choose a common signal and normalization, and confirm that ROI labels identify the same cells across recordings. Calculate, then choose a heatmap metric or a single-ROI response plot. Export the trial table and condition summary separately. Missing ROIs remain NA, not zero. Compare equivalent windows and screening criteria; latency averages include detected crossings only. AUC uses the selected normalized signal, so F/F0 includes its baseline offset. SD/SEM on traces describe trials, not animals. This module is descriptive and does not establish sensory selectivity or statistical significance. Save a portable project to preserve settings and recordings.

## Sensory selectivity

Calculate multi-stimulus results, then choose a minimum mean peak increase (relative fluorescence units). Each condition must satisfy its own trial threshold, probability and minimum valid trial count. Missing or insufficient conditions prevent definitive selectivity classification. Review automatic candidates manually; reviews do not change automatic plots. Export classifications separately. UpSet counts exclude incomplete ROIs; population percentages include them. Regular timing generates onsets; manual timing accepts numeric TXT/CSV without headers.

### Multi-stimulus panel layout
Shared Y-axis scale is enabled by default for amplitude comparison. Disable it to inspect small responses independently. Panel height expands to avoid overlapping labels, including during static export.

## Workspace management and saving
Use the three-dot workspace menu to rename or delete. Select workspaces for bulk deletion, or press Delete while focused on the workspace list. Save before discarding work. Chrome and Edge can offer a native Save As dialog; other browsers use their download settings. Experimental information is optional and can suggest a workspace name. Recovery opens in a modal dialog. Windows downloads are in About. Desktop updates currently require downloading a new release.

## Automatic threshold and PSTH

In Stimulus-evoked analysis choose Automatic, Manual or None. Automatic uses a separate preceding baseline and mean or median plus k sample SD. Choose Raw for already normalized exported traces; do not normalize twice. Automatic markers on ROI mean panels and trial overlay compare mean trace to mean trial threshold. Trial probability uses individual thresholds. Frame input assumes consecutive frames starting at zero or one and recording time zero. Threshold and marker visibility can be changed in Figure Studio.

## Timing and automatic threshold corrections

Frame timing uses the actual Time column. With a Frame column starting at zero or one, Cavera maps labels to timestamps; otherwise frame numbers refer to sample positions. Switching units does not convert existing entries. For the 10 Hz repeated-touch demo, enter 5, 10, 15, 20 seconds, or 50, 100, 150, 200 zero-based frames, or 51, 101, 151, 201 one-based frames. Use pre=2 s, post=3 s, baseline=-2 to 0 s, automatic duration=5 s, median and 2 SD. Review the timing preview and trial exclusion reasons. Manual mode uses a fixed percentage; automatic mode uses baseline variability; visualization-only mode does not classify responses.

## Stacked traces and Figure Studio

Stacked ROI traces display imported signals (first included recording in interval analysis), with display-only centering and shared amplitude spacing. Stimulus analysis adds trial-specific threshold markers. Scale bars use seconds and imported signal units. Recording frame numbers require an explicit Frame column; seconds remain the default. Figure Studio has contextual controls and optional titles. Enlarge within the page or open a linked figure tab; keep the original workspace open. The separate tab supports PNG download.

## Calcium activity quantification

Open Continuous recording, select Activity quantification, import recordings and choose ROIs and signal. Alternatively load the synthetic Calcium activity quantification example. Choose filtering, threshold and analysis period, then Calculate. Imported signal units are preserved; select Exported trace for already normalized traces. The optional forward/backward exponential smoother uses a 0.1 Hz default cutoff parameter and is not numerically equivalent to MATLAB lowpass. Mean/median thresholds use the selected analysis interval; baseline + SD uses a separate baseline interval. Time above threshold uses left-endpoint interval weighting; AUC uses trapezoidal integration of clipped excess. Maximum and mean use original samples. Median-based time above threshold is descriptive, not evidence of neuronal activation. Population summaries describe ROIs within each recording, not independent animals. Figure Studio supports shading, threshold visibility and scale bars in signal units. Method inspired by Fang-Yu Hsu's MATLAB analysis.

## Longitudinal multi-stimulus analysis
In Multi-stimulus comparison select Multiple days. Assign each included recording an animal ID, FOV, numeric day and stimulus name. Optionally enter depth and verified ROI mapping (1=A,2=B). Select independent identity confirmations only if verified. Choose manual or automatic detection per recording. Calculate, then select a longitudinal graph and metric. Population summaries are separate by animal and FOV; missing observations are not zero. Matched progression requires across-day identity; daily classification requires within-day identity. Use comparable measurement windows and detection criteria. No registration or inferential statistics are performed.

## Standard PSTH
Use exported Trace_ROI recordings and stimulus timestamps or recording frame labels. Standard PSTH preserves imported values, extracts 2 s before and 7 s after onset, and uses 50 preceding samples for median + 2 sample SD thresholds. No classification criteria are required. Advanced analysis retains previous modes. The reference protocol accepts millisecond rounding, aligns to nearest samples, and excludes incomplete trials. Check trial counts and actual onsets before comparing results. Synthetic tests do not establish experimental MATLAB equivalence.

## Full recording with stimulus markers

In Stimulus-evoked analysis choose Full recording with stimulus markers. Select Exported trace to preserve imported Trace_ROI values, enter actual stimulus times or recorded frame labels, select ROIs and calculate. Choose stacked, combined, full-length ROI panels or ROI heatmap. No baseline, threshold or trial extraction is performed. Onsets outside the recording are rejected. This is visualization only, not quantitative rapid-stimulation analysis.

## Methods library
Search or filter by category, then open a method card. Close the side panel to return to the same position.

### Full recording axis units

Choose stimulus input units according to the experimental log. In Figure Studio choose X-axis display units independently. Frames require a valid Frame column. Time-based events between samples are displayed at fractional frame coordinates. Heatmap cells are centered on recorded samples; stimulus markers indicate events, not response peaks. Horizontal stacked scale bars retain seconds as their physical unit.

## Phasor Handler metadata
In Stimulus-evoked analysis, select Full recording, import TXT, select the recording, open Phasor Handler metadata, and attach its JSON. Confirm folder identity, select timing reference and optional shading/labels, click Apply metadata timing, then Calculate. Repeat for each recording. Both uses programmed times for the primary markers. Metadata matching checks timestamps but cannot establish identity alone. No pickle import or rapid-stimulation quantification.

## Native fluorescence in full recording mode
Choose a formula or Original exported trace. For normalized formulas select initial baseline length, Frames (sample count) or Seconds (elapsed time), and Mean or Median. Default: two samples, mean, matching one supplied Phasor example; not independently validated for all exports. Baseline must precede the first programmed stimulus when metadata is applied. At least two finite samples and positive F0 required. Original exported trace bypasses normalization. Other modes are unchanged. Recalculate older projects to apply new settings.
