# Cavera Web — Release History

Research beta · Scientific validation is ongoing.

## Web v0.8.8.4 — Analysis Mode Selection Fix

- Corrected analysis mode selection and persistence.
- Ensured full-recording visualization bypasses PSTH trial validation, baseline calculations and response detection.

## Web v0.8.8.3 — Full Recording Stimulus Visualization

- Added full-length combined, stacked and individual ROI traces with stimulus onset markers.
- Enabled visualization without baseline normalization, threshold detection or trial averaging.
- Supported visual inspection of rapid repeated stimulation recordings.
- Quantitative rapid-stimulation analysis remains pending.

## Web v0.8.8.2 — Experimental Data Compatibility

- Improved compatibility with millisecond-rounded experimental timestamps.
- Added nearest recorded sample alignment for stimulus onsets.
- Improved sampling frequency estimation and stimulus timing diagnostics.
- Retained complete PSTH trials and reported aligned onset times.

## Web v0.8.8.1 — Simplified Standard PSTH

- Introduced the reference PSTH protocol based on Fang-Yu Hsu's MATLAB methodology.
- Preserved original exported fluorescence values without additional normalization.
- Added a 50-frame threshold reference and automatic threshold calculation.
- Simplified stimulus configuration and moved advanced scientific settings out of the standard workflow.
- Introduced compact ROI panels with black mean traces, light-blue individual trials and red response markers.
- Exact numerical equivalence with MATLAB remains under investigation.

## Web v0.8.8 — Longitudinal Multi-Stimulus Analysis

- Added multi-day and multi-stimulus experimental designs.
- Introduced recording-level animal, FOV and imaging depth metadata.
- Added independent neuronal identity confirmations across stimuli and experimental days.
- Supported explicit ROI identity mapping and missing observations.
- Introduced descriptive longitudinal progression, response heatmaps and daily sensory classification.

## Web v0.8.7 — Calcium Activity Quantification

- Introduced activity quantification within Continuous recording.
- Added activity traces, AUC, time above threshold, active percentage, maximum amplitude and mean amplitude.
- Introduced optional low-pass smoothing and configurable activity thresholds.
- Added a synthetic activity dataset.
- Expanded the mathematical Methods library and documented scientific limitations.

## Web v0.8.6 — Advanced Figure Studio and Stacked ROI Traces

- Introduced vertically stacked ROI traces with adjustable spacing and display-only baseline correction.
- Added customizable response markers, stimulus lines and threshold lines.
- Introduced horizontal time and vertical amplitude scale bars.
- Added context-sensitive Figure Studio controls.
- Enabled optional graph titles, subtitles, axis titles and tick labels.
- Added enlarged graph viewing and linked figure tabs with PNG export.
- Simplified stimulus timing to seconds or recorded frame numbers.

## Web v0.8.5.1 — Scientific Corrections and Academic Presentation

- Corrected stimulus frame mapping and timing previews.
- Improved invalid-trial diagnostics and manual raw-fluorescence thresholds.
- Redesigned developer and scientific contributor profiles.
- Added interactive APA, Vancouver and BibTeX citation formats.
- Improved mathematical equation rendering in Methods.

## Web v0.8.5 — Automatic Threshold and PSTH

- Introduced automatic trial thresholds and PSTH response markers.
- Added configurable baseline center and SD multiplier.
- Introduced frame-based stimulus timing.
- Added full-length individual ROI response panels.
- Introduced the application initialization loading indicator.
- Expanded scientific contributor credits and academic citations.

## Web v0.8.4 — Scientific Guidance and Reliability

- Added contextual scientific information icons.
- Improved stimulus configuration and numerical input validation.
- Introduced understandable error dialogs with expandable technical details.
- Added calculation progress indicators and recovery after calculation errors.

## Web v0.8.3 — Workspace Management and User Experience

- Introduced three-dot workspace menus.
- Added keyboard deletion and multiple-workspace selection.
- Improved workspace renaming and bulk deletion.
- Added Save As dialogs for projects, figures, CSV files and reports.
- Introduced session recovery dialogs.
- Improved experimental metadata and suggested workspace names.
- Updated documentation and relocated Windows download options to About.

## Web v0.8.2 — Multi-Stimulus Visualization Refinements

- Improved subplot spacing and axis title positioning.
- Added shared Y-axis scaling and condition colors.
- Improved figure export dimensions.

## Web v0.8.1 — Sensory Response Classification

- Introduced descriptive sensory response classification.
- Added sensory overlap visualizations and classification review.
- Improved regular stimulus timing configuration.

## Web v0.8.0 — Multi-Stimulus Comparison

- Introduced matched-ROI comparisons across multiple sensory stimuli.
- Added recording-specific timing and response screening settings.
- Introduced condition heatmaps and mean response plots.
- Added direct Windows portable download and release history links.
- Expanded synthetic regression tests and neuronal identity safeguards.

## Web v0.7.4 — Windows Desktop Availability

- Added Windows desktop beta download links.
- Documented separate Windows packaging and testing requirements.

## Earlier Releases

| Version | Main changes |
|---|---|
| v0.7.3 | Interactive About center, compact theme switch and documentation deployment |
| v0.7.2 | Multi-line fluorescence branding and collapsible synthetic examples |
| v0.7.1 | IndexedDB session recovery and module typography |
| v0.7.0 | Synthetic examples, regression tests and deployment staging |
| v0.6.0 | Portable projects, experimental metadata, methods and HTML review reports |
| v0.5.1 | Control comparison, timing-dependent controls and graph proportions |
| v0.5.0 | Stimulus alignment, batch screening and response panels |
| v0.4.0 | Figure Studio and figure exports |
| v0.3.0 | Multiple workspaces, navigation and contextual help |
| v0.2.0 | Shared scientific engine packaging and automated build checks |
| v0.1.1 | Browser Excel dependency initialization fix |
| v0.1.0 | Initial browser prototype |

## Deployment Infrastructure

- GitHub Actions-based deployment to the public Cavera Web repository.
- Automated scientific regression tests and deployment package verification.
- Separation of development source code from public application files.

## Scientific Validation Notice

Cavera is a research beta. Software functionality has been tested using synthetic and experimental recordings, but independent numerical benchmarking, longitudinal experimental validation and biological replicate-level statistical validation remain ongoing.

The web and Windows desktop editions may have different version numbers and available features.

This release history summarizes development milestones and is not an independently audited Git history.