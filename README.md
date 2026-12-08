# Microsoft Fabric Finance Projects (ClearLedger)

**Financial analytics learning project by Mohith Reddy**

Payments are growing. Cash looks lower than expected. ClearLedger follows the difference from synthetic source files through reconciliation, cash forecasting, event-time analysis and reporting.

**[Explore the live interactive dashboard](https://aiandbitechie.github.io/Microsoft-Fabric-Finance-Projects-ClearLedger/)** · **[Download the complete project](clearledger-finance-v1.0.zip)** · **[Follow the beginner walkthrough](projects/clearledger-financial-intelligence/docs/walkthrough.md)**

![ClearLedger financial dashboard](projects/clearledger-financial-intelligence/docs/screenshots/desktop-overview.jpg)

## What you can explore

| Area | Included |
|---|---|
| Financial sample | 16,120 accepted payment attempts, 14,602 bank credits, 48 fictional merchants and a balanced clearing journal |
| Browser finance desk | Nine views: overview, settlement controls, fee scenarios, merchants, forecast, event replay, payment explorer, data quality and architecture |
| Native Power BI source | Seven editable report pages, 60 visuals, 23 DAX measures and a sample regional RLS role |
| Fabric engineering | OneLake snapshots, data validation, typed Delta tables, Data Factory notebook-chain template and Warehouse SQL |
| Data Science | Chronological cash-forecast validation, two transparent baselines and a Fabric MLflow notebook |
| Real-Time Intelligence | Synthetic producer, Eventstream setup instructions and Eventhouse KQL for deduplication and incident windows |
| Beginner guidance | Business brief, architecture, metric contract, data dictionary, step-by-step build and validation record |

**[Browse all project files](projects/clearledger-financial-intelligence)** · **[Read the full README](projects/clearledger-financial-intelligence/README.md)** · **[See validation boundaries](projects/clearledger-financial-intelligence/docs/validation.md)**

The browser demo is a custom companion using synthetic data. It is not an embedded Power BI report or a live payment feed. Fabric cloud execution and native Power BI Desktop/service validation remain pending. No real client outcomes, card data or credentials are included.

## Free to explore

The browser dashboard, sample data and local build do not need a Microsoft account or paid API. Running the optional Fabric lab needs an eligible trial or capacity; native Power BI service sharing has separate licensing. The public browser demo uses free static GitHub Pages hosting.

The source and synthetic data are [MIT licensed](projects/clearledger-financial-intelligence/LICENSE). To run offline, extract the complete ZIP and open `ClearLedger-Interactive-Demo.html`.

## Continue the series

- [Northstar retail project](https://github.com/AIandBITechie/Microsoft-Fabric-Projects)
- [Mohith Reddy's portfolio](https://aiandbitechie.github.io/#projects)

The deployment workflow validates the code and initializes browsable project files from the checksum-verified release package. Subsequent edits to the project folder are retained.
