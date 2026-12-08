# Data dictionary

All monetary fields ending in Cents are signed integer USD cents. CSV headers are the authoritative column order. Files are UTF-8. See [metric contract](metric-contract.md) for filter semantics.

## DataQuality

| Column | Type | Meaning |
|---|---|---|
| Rule | string | Full-batch source accounting rule. |
| Rows | int64 | Audit count for the named rule. |

## DimChannel

| Column | Type | Meaning |
|---|---|---|
| ChannelKey | int64 | Payment channel foreign key. |
| Channel | string | In person, Online or Partner API. |
| FeeBps | int64 | Variable channel rate in basis points. |
| FixedFeeCents | int64 | Fixed charge per captured payment. |

## DimDate

| Column | Type | Meaning |
|---|---|---|
| DateKey | int64 | Payment calendar date as YYYYMMDD. |
| Date | dateTime | Calendar date. |
| Month | string | Sortable calendar month YYYY-MM. |
| Weekday | string | Calendar weekday label. |

## DimMerchant

| Column | Type | Meaning |
|---|---|---|
| MerchantKey | int64 | Fictional merchant foreign key. |
| Merchant | string | Anonymous fictional merchant label. |
| Sector | string | Merchant business segment. |
| Region | string | Fictional operating region. |

## FactPayment

| Column | Type | Meaning |
|---|---|---|
| PaymentID | string | Unique payment attempt identifier; no personal data. |
| DateKey | int64 | Payment calendar date as YYYYMMDD. |
| MerchantKey | int64 | Fictional merchant foreign key. |
| ChannelKey | int64 | Payment channel foreign key. |
| Status | string | Captured or Declined. |
| Captured | int64 | 1 captured, 0 declined. |
| AttemptCents | int64 | Requested payment amount, including declined attempts. |
| ProcessedCents | int64 | Captured amount; zero for declines. |
| FeeCents | int64 | Source processing fee; zero for declines. |
| ExpectedNetCents | int64 | Captured amount less fee. |
| Settled | int64 | 1 bank matched by snapshot, 0 otherwise. |
| ExpectedSettledCents | int64 | Expected net only for payments with a bank credit by snapshot. |
| BankCreditCents | int64 | Actual matched bank amount by snapshot. |
| VarianceCents | int64 | Actual minus expected for settled payments; zero when pending. |
| OutstandingCents | int64 | Expected net where no bank credit exists at snapshot. |
| OverdueCents | int64 | Outstanding where DueDate is before snapshot date. |
| DueDate | dateTime | Two weekdays after payment, no holiday calendar. |
| SettlementDate | dateTime | Bank date, blank for unsettled or declined. |
| LateSettlement | int64 | 1 when bank date is after due date. |
| Exception | int64 | 1 for a nonzero settled bank variance. |
| ReviewReason | string | Clear, Bank shortfall, Bank surplus or Overdue settlement. |

## Forecast

| Column | Type | Meaning |
|---|---|---|
| Date | dateTime | Calendar date. |
| ActualCents | int64 | Observed validation-period cash; future rows carry 0 and are masked by the DAX measure. |
| PredictedCents | int64 | Baseline predicted bank cash. |
| Phase | string | Validation or Forecast. |

## Journal

| Column | Type | Meaning |
|---|---|---|
| JournalID | string | PaymentID plus CAP/SET posting group. |
| PaymentID | string | Unique payment attempt identifier; no personal data. |
| JournalDate | dateTime | Capture date or settlement date according to posting group. |
| Account | string | Operational clearing account name. |
| DebitCents | int64 | Debit posting; nonnegative. |
| CreditCents | int64 | Credit posting; nonnegative. |

## Quarantine

| Column | Type | Meaning |
|---|---|---|
| SourceRow | int64 | One-based raw data row, excluding header. |
| PaymentID | string | Unique payment attempt identifier; no personal data. |
| Reason | string | Validation failure message. |

## Raw event payload

EventID is the deduplication key. EventTime and ReceivedTime are UTC ISO timestamps. Channel and Status describe the synthetic attempt. AmountCents is the attempted amount; LatencyMs is an illustrative observed response time. Events do not contain account numbers or authentication tokens.

## Source manifest

`data/source-manifest.json` records SHA-256 hashes of all five raw files. Bronze notebook snapshots additionally include transformation code and the explicit type contract.
