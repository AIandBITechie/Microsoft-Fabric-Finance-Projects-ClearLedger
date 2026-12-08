# Build ClearLedger, one useful result at a time

You do not need to start with seven product menus. Start by explaining one payment. Once that makes sense, follow the same data through the optional Fabric path.

The earlier [Northstar repository](https://github.com/AIandBITechie/Microsoft-Fabric-Projects) and [retail demo](https://aiandbitechie.github.io/Microsoft-Fabric-Projects/) introduce the basic bronze/silver/gold idea. ClearLedger keeps that pattern and adds financial reconciliation, bank-date forecasting and an independent streaming exercise.

## 1. Start with the free local path

Extract the complete package. Open `dashboard/dist/index.html`. Its sibling scripts contain the sample data, so there is no service to register, API key to request or subscription to activate.

On Overview, read the payment-to-cash explanation. Change the month to **All six months**. Cash received should be **$9,577,511.92** (the card rounds to dollars). The settlement bridge shows cents. Go to Settlement & controls and open a bank-shortfall payment. Notice that it has already settled. An outstanding payment, by contrast, has no bank credit at the snapshot date. That distinction is the heart of the project.

Try a 25-basis-point rate increase in Fees & scenarios. The change is 0.25 percentage point, not 25%. This exercise holds payment volume and fixed fees constant. It is a conversation aid rather than a processor pricing offer.

To rebuild, install Python 3.10+ if needed and run from the extracted project root:

```sh
python3 scripts/build_all.py
python3 -m unittest discover -s tests -p 'test_*.py'
node --test tests/metrics.test.cjs
python3 scripts/validate_package.py
```

On Windows, substitute `python` for `python3` if appropriate. Node 18+ is needed only for the JavaScript tests. The sample pipeline and forecast use Python's standard library. To regenerate the **same** raw fixtures, run `python3 scripts/build_data.py` before `build_all.py`; this overwrites the synthetic raw files. Keep a copy before experimenting with your own changes.

The build reads raw files, validates/deduplicates payments, joins the bank credits, creates the clearing journal, writes gold CSVs, computes the forecast and regenerates the Power BI/Fabric assets and browser data bundle. It does not contact a cloud service.

## 2. Create a dedicated Fabric learning workspace

This part is optional and has **not** been executed for this review release. You need a work/school identity, permission to create items, and a workspace assigned to an eligible Fabric trial or capacity. A free user license alone is insufficient. Check [cost and access](cost-and-access.md) first. Skip this route if you are only offered a purchase and want to remain entirely free.

Create a dedicated workspace, for example `ClearLedger Learning`. Create a Lakehouse named `clearledger_lh` and a Warehouse named `clearledger_wh` in the same workspace. Use no customer data and no production tables. The supplied sample refresh intentionally replaces its own gold tables.

Keep a small acceptance log: date, notebook run IDs, pipeline run ID, counts, exact totals and any changes made for your tenant. A portfolio claim should point to that evidence rather than assume that source files mean a successful deployment.

## 3. Put the source in OneLake

In Lakehouse **Files**, create `clearledger_project` with these subfolders:

```text
clearledger_project/
  data/raw/                  all five bundled raw files
  scripts/                   all bundled .py scripts
  docs/table-contract.json
```

Upload the files from the extracted package, preserving that structure. The five raw files are `payments.csv`, `bank_credits.csv`, `merchants.csv`, `channels.csv` and `payment_events.jsonl`. The notebooks use `/lakehouse/default/Files/clearledger_project`; this path works only after attaching the intended default Lakehouse.

For a first learning run, manual upload removes connection complexity. To practice Data Factory ingestion, use a pipeline Copy activity to copy each source CSV from an approved location into those same Files paths. The separate JSONL replay does not need to enter the batch pipeline. If later using public GitHub raw URLs, pin a **commit SHA**, not the moving main branch. The ClearLedger repository is not public yet; do not invent a live URL during this review.

## 4. Import and run the three notebooks

Import the `.ipynb` files from `fabric/notebooks`. Attach **clearledger_lh as the default Lakehouse to every notebook**. Each notebook has a tagged parameter cell with `project_path` and `batch_id`. Use `review_001` for all three notebooks on the first run.

### Notebook 00 — bronze snapshot

Run `00_bronze_snapshot.ipynb`. It checks the batch ID, hashes raw sources, code and the table contract, and preserves a copy under `Files/clearledger_bronze/review_001`. A completed snapshot has `manifest.json`. An unchanged rerun verifies those hashes. A changed source with the same batch ID fails; choose a new ID after reviewing the change. A partial snapshot also fails closed rather than silently trusting half a copy.

Expected outcome: a manifest and preserved source evidence. Do not edit the bronze files by hand.

### Notebook 01 — validate and publish

Run `01_validate_publish.ipynb`. It verifies the frozen snapshot, creates a separate working folder under `Files/clearledger_runs/review_001`, calls the same reference transform used locally, and writes explicitly typed Delta tables.

Expected source accounting:

| Check | Expected |
|---|---:|
| Raw attempts | 16,138 |
| Identical duplicates removed | 12 |
| Quarantined rows | 6 |
| Accepted attempts | 16,120 |
| Captured attempts | 15,045 |
| Matched bank credits | 14,602 |

Inspect `quarantine` before opening a chart. The sample invalid rows include an impossible amount, unknown merchant, unsupported currency, invalid timestamp, impossible fee and unsupported status. Conflicting duplicate PaymentIDs are quarantined; unmatched bank keys and duplicate bank keys stop processing.

The teaching transform runs the small sample on the driver to keep local and cloud rules identical and readable. It does **not** claim production distributed throughput. A larger implementation should port the contract to Spark, stage versioned outputs and publish a consistent multi-table version for readers. Here, do not refresh consumers halfway through a notebook run.

### Notebook 02 — cash experiment

Run `02_cash_forecast.ipynb`. It trains on bank-date history through 16 November, validates on 17–30 November and compares two transparent baselines. It logs both candidates to the `ClearLedger cash baseline` MLflow experiment, then publishes `forecast` as a Delta table.

Open the experiment and compare MAE/WAPE. The synthetic fixture selects the weekly seasonal method. Read [the model card](model-card.md) before interpreting the forecast: this is validation used for selection, not an untouched final test or a guarantee of receipts.

## 5. Orchestrate with Data Factory

Create a pipeline named `ClearLedger_DailySnapshot`. Add a string parameter `batch_id` with value `review_001`.

1. Optional: Copy activities ingest the source files into the Files paths from step 3. Configure your actual source connections in the UI; do not put credentials in this project.
2. Add a Notebook activity for `00_bronze_snapshot`.
3. On **Succeeded**, run `01_validate_publish`.
4. On **Succeeded**, run `02_cash_forecast`.
5. In each activity, pass `batch_id` from `@pipeline().parameters.batch_id`; pass project_path or retain its notebook default.
6. Run on demand and inspect each activity output. Use one concurrent sample run; do not schedule overlapping overwrites.

`fabric/pipelines/notebook-chain.template.json` documents the notebook chain using placeholder workspace/notebook IDs. It is an **authoring template, not a one-click tenant export**; the UI-created pipeline is the supported beginner path. Any ingestion Copy activities and Warehouse Script activity must be configured with your real connections.

For the first run, wait for Lakehouse SQL endpoint synchronization and run the Warehouse step manually. Later, you can add a Script activity with an appropriate Warehouse connection and the load SQL, followed by a semantic-model refresh on success. Add a readiness gate rather than a guessed fixed sleep. Never trigger downstream reporting after a failed validation.

## 6. Build the Warehouse serving layer

Open a query in **clearledger_wh**, not the Lakehouse read-only SQL endpoint.

1. Run `fabric/warehouse/01_create_tables.sql` once. It creates dedicated sample tables; it intentionally does not drop existing ones.
2. In `02_load_snapshot.sql`, replace `[clearledger_lh]` with the exact Lakehouse SQL database name if different.
3. Confirm the gold Lakehouse tables are visible through its SQL endpoint, including forecast.
4. Run the load script. It deletes/reloads the sample target tables inside one transaction, so a failed insert can be rolled back. Do not repoint this sample at production table names.
5. Run `03_reconcile.sql`. All three residuals must equal zero. The per-journal and duplicate-payment queries must return zero rows.

The Warehouse uses exact bigint cents. Financial measures convert to dollars only for presentation. If you see zero residuals but an unfamiliar suspense balance, inspect the original bank-credit difference—the journal was designed to preserve that exception, not hide it.

## 7. Open and refresh the Power BI report

Follow [the Power BI guide](powerbi-guide.md). Use the Local mode first. Match the unfiltered totals, inspect every page and test the role. Then switch SourceMode to Fabric and enter the Warehouse SQL hostname and database name, signing in through Desktop's credential dialog.

The delivered semantic model uses Import mode. Direct Lake is a valid future exercise but is not claimed as this implementation. A native service app, scheduled refresh, workspace roles and viewer licensing all require separate configuration and testing. The public browser companion remains a separate free static artifact.

## 8. Explore Real-Time Intelligence

The streaming exercise is independent of the daily financial snapshot. It uses `payment_events.jsonl`: 372 arrival rows, 360 unique EventIDs, identical duplicates, delayed events and a brief partner incident.

1. Create an Eventhouse and KQL database in the learning workspace.
2. Run the table-creation command in `fabric/realtime/queries.kql`. Run management commands individually.
3. Create an Eventstream with a **custom endpoint/custom app** source and an Eventhouse destination. Use JSON format and select/map the supplied schema fields. The mapping command is supplied for direct JSON ingestion; configure the equivalent mapping in the Eventstream destination if using that route.
4. Publish the Eventstream configuration. Obtain your source endpoint's Event Hubs-compatible connection details from Fabric. Enter them only in a temporary environment variable—never a committed file or browser script.
5. Preview locally first:

```sh
python3 scripts/replay_events.py --limit 10
```

6. In a local virtual environment, install Microsoft's Event Hubs client: `python3 -m pip install azure-eventhub`. Set `FABRIC_EVENTHUB_CONNECTION_STRING`, plus `FABRIC_EVENTHUB_NAME` if your connection string does not contain EntityPath. Keep the secret out of terminal transcripts and screenshots. Then explicitly send the sample:

```sh
python3 scripts/replay_events.py --send --limit 372 --interval 0.5
```

7. Run the KQL queries while events arrive. They deduplicate by EventID and use the maximum historical EventTime as the end of the five-minute window. A `now()`-based query would miss this historical sample. The browser follows the same definition.
8. Build optional Real-Time Dashboard tiles for decline rate, attempts and latency. The supplied KQL returns a NeedsReview flag; any Activator rule and notification destination are a learner-configured extension, not provisioned by this package.

The sample reuses IDs on a repeat send. Raw arrival count rises, but exact unique-event count should remain 360 after a full replay. Exact repeated content is safe here. A production event contract needs update versions, retention, failure handling, late-event policy and a carefully chosen watermark. Do not mistake the browser replay for a deployed Eventstream.

## 9. Validate, document, clean up

Use [validation.md](validation.md) as a checklist. Retain evidence of successful cloud runs, Desktop refresh and audience RLS testing before changing the project's deployment status. For a cost-free learning session, stop any scheduled producer, leave no unnecessary pipeline schedule active, and follow your tenant's trial/capacity cleanup guidance. Keep exported project files and test evidence locally.

## Official references

- [Fabric notebook activity](https://learn.microsoft.com/en-us/fabric/data-factory/notebook-activity)
- [Warehouse ingestion with T-SQL](https://learn.microsoft.com/en-us/fabric/data-warehouse/ingest-data-tsql)
- [Eventstream custom app / endpoint](https://learn.microsoft.com/en-us/fabric/real-time-intelligence/event-streams/add-source-custom-app)
- [Fabric analysis and training](https://learn.microsoft.com/en-us/fabric/fundamentals/analyze-train-data)
- [Power BI Desktop projects](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview)

Product interfaces change. Use these official pages to resolve UI differences; keep the business grain and acceptance checks stable.
