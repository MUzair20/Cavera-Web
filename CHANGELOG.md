# Cavera Web release history

## Web v0.8.9.4 — Explicit normalization baseline

- Select initial baseline length in frames or seconds and mean or median reference. Preserve original exported trace as an alternative. Phasor equivalence remains unverified.


Research beta; scientific validation is ongoing.

## Web v0.8.9.3 — Native fluorescence visualization

- Full recording mode calculates four explicit measurements from green/red columns, with a pre-first-stimulus median reference for normalized signals.
- Heatmaps and trace plots use the same values; other analysis modes retain existing protocols.

## Web v0.8.9.2 - Phasor metadata import

- Attach validated JSON to each recording; select programmed or associated-frame timing, or compare both in full recording mode.
- Optional duration shading and stimulus labels.

## Web v0.8.9.1 - Timing and axis accuracy

- Separate full-recording display units from stimulus input units; convert traces and stimulus markers together using recorded coordinates.
- Disable heatmap smoothing and show sample time and frame in hover details.
- Report nearest recorded frames in the full-recording timing preview.

## Web v0.8.9 — Scientific interface and documentation

- Add full-recording ROI heatmap with stimulus markers.
- Categorize Methods cards and open details in a fixed panel.
- Consolidate release history and scientific documentation.

## Web v0.8.8.4

- Fix analysis mode selection so full recording bypasses PSTH trial validation.

## Web v0.8.8.3 — Full recording stimulus visualization

- Display full-length combined, stacked and individual ROI traces with stimulus onset lines, without baseline normalization, threshold detection or trial averaging.
- Support rapid stimulation recordings for visual inspection; quantitative rapid-stimulation analysis remains pending.

## Web v0.8.8.2 — Experimental data compatibility

- Accept millisecond-rounded timestamps and align Standard PSTH onsets to the nearest recorded samples.
- Retain complete trials only and report aligned onset times.

## Web v0.8.8.1 — Simplified Standard PSTH

- Add a reference protocol using original exported traces, a 50-frame threshold reference and compact ROI panels.

## Web v0.8.8 — Longitudinal multi-stimulus analysis

- Add recording metadata, independent ROI identity confirmations, explicit cell mapping and descriptive longitudinal plots.

## Web v0.8.7 — Calcium activity quantification

- Add six activity graph choices, a synthetic example, optional smoothing and consistent activity thresholds for duration and AUC.
- Document calculations and limitations in Methods.

## Web v0.8.6 — Advanced Figure Studio

- Add stacked ROI traces, contextual controls, scale bars, enlarged viewing and linked figure tabs.

## Web v0.8.5.1 — Scientific corrections and academic presentation

- Correct frame mapping, timing previews, no-valid-trial diagnostics and manual raw-fluorescence thresholds.
- Improve contributor cards, APA/Vancouver/BibTeX citations and mathematical Methods rendering.

## Web v0.8.5

- Automatic trial thresholds and PSTH markers in stimulus-evoked analysis.
- Frame timing conversion, startup indicator and contributor credits.

## Web v0.8.4 — Scientific guidance

- Contextual stimulus help, screening input validation, calculation progress and readable error dialogs.

## Web v0.8.3
Workspace management and documentation refinements.

## Web v0.8.2

- Improve multi-stimulus subplot spacing, shared Y scales, condition colors and figure export height.

## Web v0.8.1

- Added descriptive sensory classification, overlap plots, review and regular timing.

## Web v0.8.0

- Added matched-ROI multi-stimulus comparison with per-recording timing and screening settings, condition heatmaps and mean response plots.
- Added direct Windows portable download and separate release history link.
- Added synthetic regression tests for missing ROIs, response metrics and identity safeguards.

## Web v0.7.4

- Added Windows desktop beta release link. Desktop package requires separate Windows build and testing.

## Earlier releases

Research beta. This history summarizes the reported development milestones; it is not an independently audited Git history.

| Version | Main changes |
|---|---|
| 0.7.3 | Interactive About center, compact theme switch and documentation deployment |
| 0.7.2 | Multi-line fluorescence branding; collapsible synthetic examples |
| 0.7.1 | IndexedDB session recovery; module typography |
| 0.7.0 | Synthetic examples, regression tests and deployment staging |
| 0.6.0 | Portable projects, metadata, methods and HTML review reports |
| 0.5.1 | Control comparison, timing-dependent controls and graph proportions |
| 0.5.0 | Stimulus alignment, batch screening and response panels |
| 0.4.0 | Figure Studio and figure exports |
| 0.3.0 | Multiple workspaces, navigation and contextual help |
| 0.2.0 | Shared engine packaging and automated build checks |
| 0.1.1 | Browser Excel dependency initialization fix |
| 0.1.0 | Initial browser prototype |


## Deployment maintenance

A manually triggered GitHub Actions publishing workflow has been configured and successfully executed. It is a deployment infrastructure change, not a new application version. End-to-end publication of a changed version remains to be verified.

