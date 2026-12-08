# Microsoft Fabric Finance Projects (ClearLedger)
## ClearLedger · Financial Intelligence Lab

**A financial analytics case study by Mohith Reddy**

> Payments are growing. Cash looks lower than expected. Where is the difference?

ClearLedger is a fictional payments operations business supporting 48 merchants. On Monday morning, finance wants a reliable cash position, operations wants to find settlement delays, and the payments team wants to understand a sudden decline spike. This project gives them a shared explanation—from the original files to an interactive finance desk.

This is a **synthetic learning project**, not a client implementation. The local browser experience works now. Fabric deployment and native Power BI runtime validation have not been performed. The public browser companion is hosted separately from the optional Fabric learning environment.

**[Open the live finance dashboard](https://aiandbitechie.github.io/Microsoft-Fabric-Finance-Projects-ClearLedger/)** · **[Project repository](https://github.com/AIandBITechie/Microsoft-Fabric-Finance-Projects-ClearLedger)**

![ClearLedger architecture](docs/architecture.svg)

### Try it in two minutes — no account or installation

1. Download and extract the complete ZIP; keep the folders together.
2. Open **[ClearLedger-Interactive-Demo.html](ClearLedger-Interactive-Demo.html)** (a self-contained file) or **[dashboard/dist/index.html](dashboard/dist/index.html)** in Chrome, Edge, Safari or Firefox.
3. Start on **Overview**. Change the payment month or region.
4. Open **Settlement & controls** and inspect a payment with a bank difference.
5. Try **Fees & scenarios**, then **Event replay → Next 30 events** or **Play replay**.
6. In **Payment explorer**, search `PAY000001`, open a payment and export a cohort.

The browser uses bundled data and has no login, paid API, tracker or server dependency. It is a custom companion dashboard, **not an embedded Power BI report**. The replay is historical synthetic traffic, not a live payment feed.

If your browser blocks sibling files, run `python3 scripts/serve.py` from the extracted folder and open `http://127.0.0.1:8772`. On Windows use `python` if `python3` is unavailable.

### Choose your learning path

| What you want to do | Start here |
|---|---|
| Understand the business and metrics | [Business brief](docs/business-brief.md), [metric contract](docs/metric-contract.md) |
| Play with the interactive finance desk | [Browser dashboard](dashboard/dist/index.html) |
| Reproduce the data and tests locally | [Beginner walkthrough: local path](docs/walkthrough.md#1-start-with-the-free-local-path) |
| Open the editable native report | [Power BI setup](docs/powerbi-guide.md), [ClearLedger.pbip](powerbi/ClearLedger.pbip) |
| Build the Fabric implementation yourself | [End-to-end Fabric walkthrough](docs/walkthrough.md#2-create-a-dedicated-fabric-learning-workspace) |
| Understand the forecast and its limitations | [Model card](docs/model-card.md) |
| Review the engineering evidence | [Validation record](docs/validation.md), [tests](tests/test_pipeline.py) |
| Understand the publication layout | [Publication plan](docs/publishing.md) |

### What is included

- **16,138 raw payment rows:** 16,120 accepted attempts, 12 identical duplicates and six invalid rows.
- **14,602 bank credits**, 48 fictional merchants, three channels, six months of activity (3 June–30 November 2026).
- An operational clearing journal with balanced capture and settlement entries.
- **372 event arrivals / 360 unique events**, with late arrivals, duplicates and a seeded partner incident.
- **Nine browser views:** overview, settlement, fees, merchants, forecast, replay, explorer, data quality and architecture.
- **Seven native Power BI report pages, 60 visuals, 23 DAX measures and nine model tables.** Source is editable PBIP/PBIR, not a compiled PBIX.
- Three Fabric notebooks, typed Delta publication, Warehouse setup/load/reconciliation SQL, Data Factory orchestration template and Eventhouse KQL.
- A chronological forecasting experiment with two baselines and optional MLflow tracking in Fabric.
- A repeatable local build and automated data/metric tests.

### The payment-to-cash contract

All calculations use integer USD cents. Whole-dollar dashboard cards are display formatting only.

```text
Captured payment value
− Processing fees
− Expected net receipts still outstanding
+ Bank difference on settled payments
= Actual cash received for the selected payment cohort
```

The full snapshot captures **$10,091,116.63**, incurs **$214,548.17** in fees, leaves **$298,295.29** outstanding and has **−$761.25** of bank differences. Cash received is **$9,577,511.92**. These are synthetic payment flows, not company revenue or investment results.

### Where each Fabric workload fits

| Workload | Job in this project |
|---|---|
| Data Factory | Ingest files and run Bronze → Validate/Publish → Forecast on success |
| OneLake | Keep immutable source snapshots, manifests and typed Delta tables |
| Data Engineering | Validate grain, quarantine bad rows and create reconciled gold facts |
| Data Warehouse | Serve a stable snapshot and run payment / journal control queries |
| Data Science | Compare cash baselines without training on future observations; track runs |
| Real-Time Intelligence | Replay events through Eventstream, deduplicate in Eventhouse, query incident windows |
| Power BI | Provide the semantic model, report, scenario parameter and example role |

### Free use, without a hidden cloud bill

The sample data, source, browser demo and local Python build are free under the [MIT license](LICENSE). Power BI Desktop is a free Windows authoring application. Executing the Fabric exercises needs eligible trial or paid capacity; Microsoft currently documents a **60-day trial**, subject to eligibility and tenant settings. A free user license is not unlimited free Fabric compute. Sharing a native Power BI service app has its own licensing rules. The public demo uses static GitHub Pages, not paid embedding. See [cost and access](docs/cost-and-access.md).

### Continue the series

The earlier [Northstar retail case study](https://github.com/AIandBITechie/Microsoft-Fabric-Projects) and [published retail demo](https://aiandbitechie.github.io/Microsoft-Fabric-Projects/) are useful first steps. ClearLedger introduces settlement reconciliation, a clearing journal, forecast validation and streaming event-time semantics. Visit [Mohith's portfolio](https://aiandbitechie.github.io/).

Designed for learning, inspection and honest portfolio discussion. Start with a business question, reproduce a result, and then change an assumption.
