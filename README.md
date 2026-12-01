# Cavera

**Calcium Imaging & Neural Dynamics**  
Explore · Quantify · Visualize

[Launch Cavera Web](https://muzair20.github.io/Cavera-Web/) | [User guide](USER_GUIDE.md) | [Citation](CITATION.cff) | [Release history](CHANGELOG.md)

**Version:** Web 0.8.8.4 — research beta

Cavera is a browser-based platform for exploring, quantifying and visualizing ROI fluorescence traces from calcium imaging experiments. It is designed for biologists studying neural and cellular dynamics, including sensory stimulation and treatment comparisons.

## Analysis modules

| Module | Purpose |
|---|---|
| Multi-interval analysis | Compare fluorescence across recording intervals |
| Continuous recording | Explore activity within a recording |
| Stimulus-evoked analysis | Align repeated trials to stimulus onset and review ROI responses |
| Control comparison | Compare independent sample means or verified paired ROIs |
| Multi-stimulus comparison | Compare sensory responses across verified matched neurons; review selective and polymodal candidates |

## Features

- TXT, CSV and multi-sheet XLSX trace import.
- Raw fluorescence, F/F0, delta F/F0, percentage change and Z-score.
- ROI selection, population summaries, heatmaps and stimulus-aligned response panels.
- Interactive stimulus planning and descriptive candidate screening with manual review.
- Figure Studio with configurable colors, typography, axes and PNG, SVG and HTML exports.
- Independent workspaces, portable projects, local session recovery and scientific review reports.
- Synthetic example datasets and a scientific methods library.

## Getting started

Open the [web application](https://muzair20.github.io/Cavera-Web/) in Chrome. Wait for the scientific engine to initialize, then expand **Try synthetic example datasets** or select an analysis module and import recordings. Configure the measurement and baseline, select ROIs, calculate and inspect the results. Save a portable `.cavera` project before closing the browser.

## Scientific scope and privacy

Cavera analyzes exported fluorescence traces, not raw microscopy movies. Fluorescence is an indirect measure of calcium dynamics and is not a direct measure of neuronal firing. ROI-level variability does not establish animal-level uncertainty. Candidate screening is descriptive, not proof of stimulus responsiveness. Formal inferential statistics and comprehensive independent scientific validation remain pending.

The application is designed to process recordings locally in the browser. External libraries require network access; comprehensive network privacy verification is pending. Local recovery stores experimental traces in the browser profile. Disable it on shared computers where appropriate. Do not publish experimental files or saved projects in GitHub repositories.

## Developer and credits

**Mohammad Uzair** — project developer, scientific requirements, experimental workflow design and laboratory testing. [GitHub profile](https://github.com/MUzair20).

Software development was assisted by OpenAI ChatGPT. Cavera builds on Python, NumPy, pandas, openpyxl, Plotly and Pyodide; the desktop prototype also uses PySide6. These projects retain their respective licenses and attribution requirements.

## Citation

Uzair, M., Hsu, F.-Y., & Lee, K.-S. (2026). *Cavera: Calcium Imaging & Neural Dynamics* (Web version 0.8.8.4) [Computer software, research beta]. https://muzair20.github.io/Cavera-Web/

See `CITATION.cff` for machine-readable citation metadata. Cite the version actually used in your analysis. No DOI or peer-reviewed software publication is claimed.

## License

A software license has not yet been selected. Public availability does not itself grant permission to redistribute or modify the software. Third-party components remain subject to their own licenses.

### Multi-stimulus comparison (Web 0.8.8.4)

Compare matched neuronal ROI responses across separate stimulus recordings using condition-specific onset times, baseline windows and descriptive response criteria. Missing ROIs remain missing. See the user guide for limitations. The Windows portable edition remains a separate release.

## Scientific contributors

Fang-Yu Hsu — MATLAB methods and visualization contributions. Kuo-Sheng Lee — principal investigator. Mohammad Uzair — creator and developer.

Institute of Biomedical Sciences, Academia Sinica, Taipei, Taiwan.

Provisional software citation author order; confirm with all contributors before public release.

## Web 0.8.6 — Stacked traces and Figure Studio

Stacked ROI traces display imported signals (first included recording in interval analysis), with display-only centering and shared amplitude spacing. Stimulus analysis adds trial-specific threshold markers. Scale bars use seconds and imported signal units. Recording frame numbers require an explicit Frame column; seconds remain the default. Figure Studio has contextual controls and optional titles. Enlarge within the page or open a linked figure tab; keep the original workspace open. The separate tab supports PNG download.

## Web 0.8.8.4 — Calcium activity quantification

Open Continuous recording, select Activity quantification, import recordings and choose ROIs and signal. Alternatively load the synthetic Calcium activity quantification example. Choose filtering, threshold and analysis period, then Calculate. Imported signal units are preserved; select Exported trace for already normalized traces. The optional forward/backward exponential smoother uses a 0.1 Hz default cutoff parameter and is not numerically equivalent to MATLAB lowpass. Mean/median thresholds use the selected analysis interval; baseline + SD uses a separate baseline interval. Time above threshold uses left-endpoint interval weighting; AUC uses trapezoidal integration of clipped excess. Maximum and mean use original samples. Median-based time above threshold is descriptive, not evidence of neuronal activation. Population summaries describe ROIs within each recording, not independent animals. Figure Studio supports shading, threshold visibility and scale bars in signal units. Method inspired by Fang-Yu Hsu's MATLAB analysis.

## Full recording with stimulus markers (Web v0.8.8.4)

In Stimulus-evoked analysis choose Full recording with stimulus markers. Select Exported trace to preserve imported Trace_ROI values, enter actual stimulus times or recorded frame labels, select ROIs and calculate. Choose stacked, combined or full-length ROI panels. No baseline, threshold or trial extraction is performed. Onsets outside the recording are rejected. This is visualization only, not quantitative rapid-stimulation analysis.
