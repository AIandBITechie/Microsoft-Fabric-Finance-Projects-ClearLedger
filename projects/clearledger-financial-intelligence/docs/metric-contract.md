# Metric contract

## Grain and date rules

`FactPayment` has one row per accepted PaymentID, including declined attempts. `DimMerchant`, `DimChannel` and `DimDate` filter it with single-direction relationships. DateKey is the **payment date**. BankCreditCents is cash received by 30 November for that payment cohort, even if the bank credit occurred later than the payment month. It is not a bank-date cash-flow chart.

`Forecast` uses **settlement date** across all merchants and is disconnected from the payment filters. `Journal`, `DataQuality` and `Quarantine` are global audit tables. The browser labels these scopes explicitly. The native report names the global pages and gives the example regional RLS role no access to those disconnected tables.

| Metric | Formula / denominator | Empty selection |
|---|---|---|
| Attempts | Accepted fact rows, including declines | 0 |
| Captured volume | Sum ProcessedCents / 100 | 0 |
| Capture rate | Captured attempts / all attempts | Blank |
| Processing fees | Sum FeeCents / 100; captured only | 0 |
| Effective fee rate | Total fees / captured value | Blank |
| Expected net receipts | Captured amount less fee | 0 |
| Cash received | Matched bank credit by snapshot, selected payment cohort | 0 |
| Outstanding net | Expected net for captured payments without a bank credit | 0 |
| Overdue net | Outstanding net where DueDate < 2026-11-30 | 0 |
| Bank difference | Actual credit minus expected net, **settled only** | 0 |
| Bank exceptions | Settled payments with a nonzero difference | 0 |
| On-time settlement | Settled on/before due date / settled count | Blank |
| Scenario change | Captured value × basis-point change / 10,000 | 0 |
| Journal imbalance | Sum debits minus credits | 0 |

Fees are rounded to the nearest cent when the synthetic source is generated. The rate scenario applies one aggregate basis-point change and rounds the browser result to a cent; it is not a per-transaction repricing engine. Power BI displays two decimal places. Fixed fees and volume do not change.

## Reconciliation identities

For every payment and every filter combination:

```text
ProcessedCents - FeeCents = ExpectedNetCents
ExpectedNetCents = ExpectedSettledCents + OutstandingCents
BankCreditCents = ExpectedSettledCents + VarianceCents
ProcessedCents - FeeCents - OutstandingCents + VarianceCents = BankCreditCents
```

A decline has zero financial posting. An unsettled payment cannot also have settled cash. A matched bank credit before the payment date, a duplicate bank key, or an unmatched bank key stops the build. Invalid payments are quarantined with reason and source row. If the same PaymentID has conflicting content, all its rows are quarantined; any associated bank credit then fails the unmatched-bank control. Identical copies are counted as removed duplicates.

## Event-time window

The stream is separate. Replay order uses ReceivedTime. EventID is the deduplication key. Window end is the maximum observed EventTime. Include timestamps **greater than** end minus five minutes and at or before end. “Late” means ReceivedTime − EventTime > two minutes. An illustrative alert requires at least 10 unique events in the window and a decline rate >= 20%. This is a review signal, not fraud detection.

Exact copies have identical content and timestamps. Production updates with conflicting payloads need a version/ordering contract; this sample does not imply that arbitrary duplicates can safely be resolved by first arrival.
