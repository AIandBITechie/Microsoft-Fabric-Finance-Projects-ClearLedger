# Open the native Power BI project

The browser companion is ready to explore. The supplied **PBIP/PBIR source** is an editable report and semantic model; it is not a compiled PBIX or a published Power BI service app. JSON structure and references can be checked locally, but DAX/M execution and rendering require Power BI Desktop on Windows.

1. Install a current Power BI Desktop from Microsoft's official distribution. Enable the Power BI project/report format preview settings if your version requires them, then restart.
2. Extract the entire project to a short path such as `C:\ClearLedger`. Keep the `powerbi` report/model folders together.
3. Open `powerbi\ClearLedger.pbip`.
4. Choose **Transform data → Edit parameters**. Keep SourceMode=`Local`. Set DataFolder to your full `data\gold` path (for example `C:/ClearLedger/data/gold`); no filename is appended to this parameter.
5. Apply changes and refresh. Each CSV uses an explicit type contract. Blank settlement dates become nulls.
6. Optionally import [ClearLedger-theme.json](../powerbi/ClearLedger-theme.json) from **View → Themes → Browse for themes**. The source supplies page backgrounds; the theme file sets the intended chart palette.
7. Confirm the unfiltered totals: Captured Volume **10,091,116.63**; Processing Fees **214,548.17**; Outstanding Net **298,295.29**; Bank Difference **−761.25**; Cash Received **9,577,511.92**; Reconciliation Residual **0.00**.
8. Inspect all seven pages and try shared Month / Region / Channel / Sector slicers. The browser defaults to November; the native report initially has no month selection, so set **2026-11** in Desktop before comparing default browser totals.

## Pages and scope

1. Payment-to-cash overview: cohort trend, sector volume and reconciliation table.
2. Settlement and controls: outstanding, overdue, bank exceptions and payment detail.
3. Fees and scenarios: channel costs plus disconnected basis-point parameter. Select one parameter value; multiple/no selections use zero.
4. Merchant performance: weighted capture rates, exposure and scorecard.
5. Cash forecast: global bank-date calendar. Choose Validation or Forecast phase. Actuals are blank for future dates.
6. Data confidence: global source audit, quarantine and operational journal. Journal detail columns are labeled in cents.
7. Payment explorer: native table of IDs, merchant, channel, status and financial measures.

## Point at Fabric after the cloud acceptance pass

Set SourceMode=`Fabric`, FabricServer to the **Warehouse SQL endpoint hostname**, and FabricDatabase to your Warehouse name. Sign in with your organization identity in Desktop; do not embed a password in M. The model expects lowercase table names in `dbo`, as created by the provided SQL scripts. It uses **Import**, deliberately, for a portable baseline. A Direct Lake variation is a learner extension and is not claimed as delivered here.

Publish to a service workspace only when you have appropriate licensing and a verified model. Configure refresh credentials and test an actual audience account. The global forecast/audit tables are disconnected on purpose; never assume a regional filter secures them.

## Row-level security exercise

`SouthRegionExample` filters DimMerchant to South. Single-direction relationships propagate this to FactPayment. The role returns no rows from Forecast, Journal, Quarantine and DataQuality, because those global tables are not merchant-filtered. This demonstrates a conservative boundary; it is not a complete enterprise entitlement system. In Desktop **Modeling → View as**, verify South-only merchant data and blank global audit/forecast visuals. In the service, assign the role and test with a Viewer account; workspace edit roles are not a valid RLS-consumer test.

## Troubleshooting

- Missing file: verify DataFolder points at the extracted `data/gold` directory.
- Unsupported project/report format: update Desktop and review Microsoft's project-format guidance.
- SQL table not found: run the notebooks, wait for Lakehouse SQL endpoint synchronization, create/load the Warehouse tables, and check the database parameter.
- Browser/native totals differ: match **payment month**, region, channel and sector; do not compare cohort cash to the global settlement-date forecast.
- A visual fails in Desktop: retain the error message and treat native acceptance as incomplete. A successful schema check alone is not native runtime evidence.

[Microsoft: Power BI Desktop projects](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview)
