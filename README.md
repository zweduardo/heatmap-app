# Scientific Chart Generator — Heatmap, Sankey & Pairplot

![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python)
![Streamlit](https://img.shields.io/badge/Streamlit-1.x-red?logo=streamlit)
![License](https://img.shields.io/badge/License-MIT-green)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20Raspberry%20Pi-lightgrey)

A web-based tool built with Streamlit for generating publication-quality charts — **no coding required**. Designed for medical and scientific researchers who need to visualize correlations, patient flows, and multi-variable distributions from Excel spreadsheets.

---

## Features

- **Static Heatmap** — Correlation matrices with Pearson or Spearman methods, significance markers (★), and customizable color palettes. Export as PNG, SVG, or PDF.
- **Interactive Heatmap** — Zoomable, hoverable heatmaps powered by Plotly for data exploration.
- **Sankey Diagram** — Visualize patient or data flows between states (e.g., Before vs. After treatment).
- **Pairplot** — Scatter and density matrix for exploring relationships between multiple variables.
- **Group filtering** — Compare subgroups within your dataset using a `Group` column.

---

## Quick Start

### Windows

1. Download or clone this repository.
2. Double-click **`run_app.bat`**.
3. The app will open automatically in your browser.

### Linux / macOS / Raspberry Pi

```bash
git clone https://github.com/YOUR_USERNAME/heatmap-app.git
cd heatmap-app
chmod +x run_app.sh
./run_app.sh
```

Then open `http://localhost:8501` in your browser. On a Raspberry Pi accessible from your local network, use `http://<pi-ip>:8501`.

### Manual setup

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
streamlit run Streamlit3.py --server.address 0.0.0.0
```

---

## Spreadsheet Format

| Column | Description |
|---|---|
| Variable columns | One column per variable (e.g., "Age", "BMI", "TSH") |
| `Group` *(optional)* | Group label for each row (e.g., "Control", "Patient") |

**Rules:** first row = column headers, no merged cells, no empty leading rows.

A sample file (`sankey_example_data.xlsx`) is included for testing the Sankey diagram.

---

## Stack

- [Streamlit](https://streamlit.io/) — UI framework
- [Pandas](https://pandas.pydata.org/) — Data handling
- [Seaborn](https://seaborn.pydata.org/) / [Matplotlib](https://matplotlib.org/) — Static charts
- [Plotly](https://plotly.com/python/) — Interactive charts
- [SciPy](https://scipy.org/) — Statistical tests

---

## Use Case

Originally built to support medical research — generating heatmaps and Sankey diagrams for publications without requiring researchers to write code. Runs on a Raspberry Pi as a lightweight local server for a clinical team.
