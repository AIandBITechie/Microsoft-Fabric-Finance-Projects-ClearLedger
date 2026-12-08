# Cash forecast model card

**Purpose:** teach transparent, time-aware validation for daily bank receipts. Not a payment approval model, credit score or investment model.

- Target: total BankCreditCents by SettlementDate across the whole sample portfolio.
- Calendar: every date from 3 June through 30 November 2026, including zero-cash weekend days.
- Training: 3 June–16 November.
- Validation: 17–30 November, 14 contiguous days.
- Candidates: weekly seasonal baseline (last observed same weekday), recursive trailing seven-day mean.
- Selection: lowest validation mean absolute error. Validation is used for model selection; it is **not an untouched final test**.
- Refit: use all data through 30 November to produce 1–7 December estimates.

The weekly method selected for this deterministic sample has daily validation MAE **$5,262.20**. Exact WAPE, candidate predictions and dates are in [forecast.json](../data/forecast.json). MAE is a daily error amount, not a confidence interval. WAPE is total absolute error divided by total actual cash over the same window.

The code forecasts the entire 14-day validation window using only training values and recursively predicted values. It never uses the actual holdout day to predict a later holdout day. Tests recompute each candidate from the training slice to check this boundary.

## What it can miss

A repeated weekday pattern is a useful baseline for scheduled settlement. It cannot anticipate a new merchant, holiday calendar, processor failure, change in settlement terms or sudden behavioral shift. The generator uses weekdays, not a bank-holiday calendar. No calibrated prediction interval or production service-level claim is supplied.

## Reproduce and extend

Run `python3 scripts/forecast.py` after `python3 scripts/pipeline.py`. Notebook 02 uses the same function and logs candidate parameters, MAE, WAPE and the output artifact in a Fabric MLflow experiment. The local build needs no MLflow install. The notebook requires a configured Fabric environment and remains unexecuted in a tenant.

Useful next experiments: rolling-origin validation, separate merchant/channel forecasts, a real bank-holiday calendar, prediction intervals with measured coverage, and a final untouched test window. Keep benchmark errors visible when trying a more complex model.
