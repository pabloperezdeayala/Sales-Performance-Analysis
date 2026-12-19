# Sales Performance Analysis | 2025

Who generated the most revenue, and who contributed the most gross profit? This Python project turns 5,000 synthetic orders into a six-sheet Excel report in Spanish.

![Revenue by sales representative](facturacion_comercial.png)

## Findings

Luis led revenue (€956,333). Juan generated €188,845 in gross profit, €39,274 more than Luis on 115 fewer orders. Eva led gross margin at 22.08%. Territory and product mix may affect these comparisons. The data cannot establish whether discounts caused the gap.

July had the highest revenue (€585,314) and lowest gross margin (17.73%). Review its product mix before repeating the sales strategy. The 16 orders sold below cost lost €268 in total.

## Run locally

Tested with Python 3.15 on macOS. Open a terminal in the extracted project folder.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python analisis_ventas.py
```

On Windows use `py -3.15 -m venv .venv` and activate with `.venv\Scripts\Activate.ps1` in PowerShell.

Close the workbook first. Each run replaces Informe_Comercial_2025.xlsx and three PNG files next to the script. The workbook contains a summary, order details, sales rep and monthly results, orders above €3,000 and loss-making orders. Charts are snapshots. Edit the input CSV and rerun to refresh them.

## Data and checks

Keep ventas_5000.csv beside the script. Use semicolon-separated UTF-8 data with the supplied headers, one complete row per unique 2025 order, ISO dates, positive units and prices, and unit costs in euros. This is a fixed-year demonstration. The low-margin example in the terminal selects Luis.

Revenue = units × unit price. Gross profit deducts product cost only. Gross margin divides total gross profit by total revenue. Monthly growth compares consecutive months. Excel stores percentages as ratios.

Expected totals for the sample: 22,594 units, €5,824,370 revenue, €4,715,207 cost, €1,109,163 gross profit, 19.04% margin and €1,164.87 average order value.
