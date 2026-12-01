# Cavera

**Calcium Imaging & Neural Dynamics**  
Explore · Quantify · Visualize

[Launch Cavera Web](https://muzair20.github.io/Cavera-Web/) | [User guide](USER_GUIDE.md) | [Citation](CITATION.cff) | [Release history](CHANGELOG.md)

**Version:** Web 0.8.8.2 — research beta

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

Fang-Yu Hsu — Methods and Data analysis contributions. Kuo-Sheng Lee — Principal Investigator. Mohammad Uzair — Creator and Developer.

Institute of Biomedical Sciences, Academia Sinica, Taipei, Taiwan.

Provisional software citation author order; confirm with all contributors before public release.

Software development was assisted by OpenAI ChatGPT. Cavera builds on Python, NumPy, pandas, openpyxl, Plotly and Pyodide; the desktop prototype also uses PySide6. These projects retain their respective licenses and attribution requirements.

## Citation

Uzair, M., Hsu, F.-Y., & Lee, K.-S. (2026). *Cavera: Calcium Imaging & Neural Dynamics* (Web version 0.8.8.2) [Computer software, research beta]. https://muzair20.github.io/Cavera-Web/

See `CITATION.cff` for machine-readable citation metadata. Cite the version actually used in your analysis. No DOI or peer-reviewed software publication is claimed.

## License

A software license has not yet been selected. Public availability does not itself grant permission to redistribute or modify the software. Third-party components remain subject to their own licenses.

