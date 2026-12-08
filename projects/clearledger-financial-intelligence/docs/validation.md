# Validation record · release candidate · 7 December 2026

## Local evidence

| Check | Result | Boundary |
|---|---|---|
| Python controls | 18 tests passed | Raw accounting, per-payment identities, bank-key failures, journal balance, forecast split and manifest, duplicate dimensions and immutable bronze reruns |
| Browser metric logic | 8 tests passed | Filter composition, parity with Python, zero denominators, replay dedup/windows/alert and scenario arithmetic |
| Report definitions | 60 visual references checked | Fields exist, relationships resolve, visuals fit page bounds |
| Notebook source | Code cells compile | Does not execute Spark, MLflow or a tenant connection |
| Warehouse arithmetic | Reconciliation query exercised locally | SQLite checks the cents identity; Fabric-specific DDL/cross-database behavior still pending |
| Data reproduction | Deterministic seed and rebuild scripts supplied | No real customer information or external data feed |
| Browser UI | Passed on desktop and narrow layouts | Nine views have no document-wide overflow; filters, reset, scenario slider, payment detail, search and event alert inspected |
| CSV browser download | Not confirmed | Browser download permission was declined; no bypass attempted |
| Standalone HTML | Bundled | Same code/data in one file; direct file-URL inspection is not supported by the browser tool |
| Official report schemas | Passed | 73 schema-based files against 12 Microsoft schemas; not DAX/M/native validation |

## Native acceptance still required

- Import all three notebooks, attach the intended default Lakehouse, run the chain and repeat an unchanged batch.
- Modify a copied input fixture under a new batch ID; prove invalid data is quarantined and a control failure stops downstream work.
- Confirm SQL endpoint synchronization, Warehouse load and all reconciliation queries.
- Run the Eventstream producer against your own endpoint, compare raw/unique counts and observe the incident window.
- Open/refresh every native report page in Windows Power BI Desktop; compare the exact same payment filter scope.
- Test SouthRegionExample and ensure disconnected global tables are hidden to that role.
- If publishing a native service app, test credentials, refresh, licenses and an actual audience Viewer account.

No cloud runtime, capacity throughput, native Power BI render, production availability or financial outcome is claimed by the local tests. Screenshots show the custom browser companion.

## Repeat checks

```sh
python3 scripts/build_all.py
python3 -m unittest discover -s tests -p 'test_*.py'
node --test tests/metrics.test.cjs
python3 scripts/validate_package.py
```

Optional schema validation (requires jsonschema and public schema downloads the first time):

```sh
python3 -m venv .venv
.venv/bin/python -m pip install 'jsonschema>=4.22,<5'
.venv/bin/python scripts/validate_powerbi_schema.py
```

On Windows, use `.venv\Scripts\python.exe`. Schemas come from [Microsoft's public schema repository](https://github.com/microsoft/json-schemas). A schema pass is structural validation, not proof that Desktop will evaluate every measure or render every visual.
