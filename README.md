# Drive-Thru AI Performance Dashboard (synthetic data)
![Dashboard screenshot](screenshot.png)
Portfolio project analysing how a voice AI drive-thru system performs across 10 stores over 6 weeks.
**All data is simulated.** It is not from Presto or any other company.

## Run it (Python 3.10+, no extra packages)
```
python generate_data.py
```
```
python analyze.py
```
Then open `dashboard.html` in a browser.

## Files
- `generate_data.py`: creates `orders_synthetic.csv`
- `analyze.py`: KPIs, correlation, error ranking; builds the dashboard
- `dashboard_template.html`: dashboard layout and charts
- `FINDINGS.md`: one-page summary of what to fix first

## Metric definitions (my assumptions; companies may define these differently)
| Metric | Definition |
|---|---|
| Automation Rate | AI-handled orders / all orders |
| Non-Intervention Rate | AI orders with no staff step-in / AI orders |
| Menu Board Time | Seconds a customer spends at the menu board (averaged over AI orders) |
| Upsell acceptance | Accepted upsells / offered upsells |
| Extra interventions | Interventions on orders with an error, minus the number expected at the error-free rate |

## Built-in scenarios
Store 04 has more speech recognition errors, Store 07 gets menu mismatches from day 22, and day 31 has a POS outage.
Each order has at most one error. Errors add menu board time and raise the chance of intervention.
