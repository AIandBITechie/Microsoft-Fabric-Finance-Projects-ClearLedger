# The ClearLedger brief

## Monday, 8:45 a.m.

Nina, the fictional finance lead, is preparing a weekly cash discussion. She has a payment export, a bank-credit file and a spreadsheet that someone has been keeping alive by hand. The dashboard from the payments team shows strong volume. Her bank balance tells a different story.

Omar in operations has a reasonable explanation: some payments have not reached their settlement date, some have arrived late, and every captured payment has a processing cost. But “it is probably timing” is not enough for the meeting. Nina needs a bridge she can reconcile. Omar needs a short queue of specific payments to investigate.

Meanwhile, a partner API has a short period of elevated declines. Waiting for tomorrow's export would make the explanation arrive too late. A small streaming exercise shows how operations could detect that change while keeping duplicate and delayed events from distorting the alert.

## Questions to answer

1. What was attempted and what was captured? Do not label captured payment volume as business revenue.
2. How much cash should eventually arrive after fees?
3. How much remains unsettled at the fixed snapshot date? What is overdue?
4. Which settled bank credits differ from expectations?
5. How does channel mix affect fees? What would a small rate change do at fixed volume?
6. Can a simple, transparent baseline help plan the next seven days of bank cash?
7. Can operations detect a decline incident without counting duplicate events twice?

## Decisions the dashboard supports

- Open a named payment and check due date, bank date, fee, outstanding amount and variance.
- Distinguish a timing item from a settled-bank exception.
- Start a fee discussion with weighted rates and the actual channel mix.
- Explain forecast error before presenting a forecast number.
- Inspect an operational alert; do not automatically accuse a merchant or classify fraud.

## Scope and deliberate simplifications

The ledger represents a merchant-facing operational clearing view. A capture debits processor receivable and credits sales clearing. Settlement debits bank cash and processing expense, credits receivable, and uses settlement suspense for a difference. It is not a complete corporate general ledger, balance sheet or statutory P&L.

There are no real merchants, people, card numbers, bank-account numbers or payment credentials. All currency is USD. Refunds, chargebacks, reserves, taxes, foreign exchange and bank holidays are outside this version. Due dates advance by weekdays only. Attempts do not model multiple retries of the same purchase; therefore the capture rate is per attempt, not a customer conversion metric.

Batch data ends on 30 November 2026. The separate replay represents 1 December 2026 and is not added to the historical batch. Forecast dates are future relative to the fixed snapshot, not a promise about today's actual cash.

## Definition of done

The free browser edition opens without a Microsoft account; filtered totals reconcile; source row accounting closes; payment journals balance; the replay exposes duplicates and delayed events; the learner can find every step in the README. Cloud notebooks, SQL endpoints and the native Power BI report must receive a separate tenant/Windows acceptance pass before the project is described as a deployed Fabric implementation.
