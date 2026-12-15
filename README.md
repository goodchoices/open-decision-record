# open-decision-record

Portable open JSON Schema and zero-dependency streaming Python validator for **Open Decision Record v1** (`decision-record-v1`).

## Quickstart (3 Lines, Zero External Dependencies)

```bash
python -I odr_validate.py samples/valid_records.jsonl
python -I -m unittest discover -s tests -v
pip install . && odr-validate samples/valid_records.jsonl
```

Expected output on `samples/valid_records.jsonl`:

```text
OK: validated 2 Open Decision Record v1 entries with 0 errors.
```

## How It Fits

```mermaid
flowchart LR
    Log["Operational Decision Log (JSONL / Warehouse DDL)"] --> Val["odr-validate (Schema + Causality Check)"]
    Val --> Clean["Clean Point-in-Time Decision Frame"]
    Clean --> Audit["Causal Uplift & Policy Assurance"]
```

## Included Artifacts

- `v1/schema.json`: Canonical Draft 2020-12 JSON Schema for `OpenDecisionRecord`.
- `odr_validate.py`: Standard-library-only streaming Python 3.12+ validator enforcing field contracts and temporal causality (`context.available_at <= decided_at <= outcome_observed_at`).
- `sql/instrumentation_ddl.sql`: Instrumentation DDL templates (including `expected_cost_minor_units`, `currency_code`, and outcome columns) for DuckDB, PostgreSQL, Snowflake, BigQuery, Databricks/Spark, and SQL Server (T-SQL).
- `samples/`: Valid and invalid sample JSONL logs.

## Explore Interactive Tools

Validate sample JSONL records in your browser with zero upload at https://goodchoices.ai/tools or inspect end-to-end policy discovery at https://goodchoices.ai/playground.

License: MIT.
