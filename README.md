# Obesity and Income in the U.S., 2011–2025

A scrolling data article with interactive charts, from the national obesity rate down to the states, habits, and the shrinking gap between income groups.

**Read it here:** https://enxibbh.github.io/obesity-income-story/

## Files

- `docs/index.html`: the article and all of its charts (plain HTML, CSS and JavaScript, no chart library).
- `docs/data.js`: every number the charts draw, generated from the raw data.
- `viz/report_data.py`: builds `docs/data.js` from the raw data.

## Data

CDC, *Nutrition, Physical Activity, and Obesity — Behavioral Risk Factor Surveillance System* (data.cdc.gov), 2011–2025.
The raw file (`export.csv`, about 50 MB) is not in this repository. To rebuild the data, download the dataset as CSV, save it as `export.csv` in the repository's top folder, and run:

```bash
python viz/report_data.py
```
