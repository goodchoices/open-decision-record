# open-decision-record

Portable open JSON Schema and zero-dependency streaming Python validator for **Open Decision Record v1** (`decision-record-v1`).

## ELI5: The problem in plain English

Suppose your team gave 10,000 customers a 20% discount last quarter, and Finance asks whether those coupons grew profit or subsidized people who were going to buy anyway. Most operational databases save the final order total and overwrite customer fields later, so nobody can reconstruct three things after the fact:

1. What the business knew at the exact moment it made the offer.
2. Which alternative offers were allowed for that customer.
3. How likely that customer was to receive the offer in the first place.

`open-decision-record` gives your team one clean, vendor-neutral log format (plus copy-paste SQL tables for six warehouses) so every discount, retention credit, pricing quote, or exception gets recorded with its point-in-time context, allowed choices, and resulting outcome.

## Concrete gains for your team

- **Stop rebuilding messy point-in-time joins:** Enforce `context.available_at <= decided_at <= outcome_observed_at` when records are written, so downstream analysts never leak future cancellations or refunds into models.
- **Answer CFO incrementality questions cleanly:** Logging `eligible_actions`, `selected_action`, and `assignment_probability` unlocks off-policy evaluation and causal uplift analysis without a multi-month data cleanup project.
- **Zero vendor lock-in and zero dependencies:** Plain Draft 2020-12 JSON Schema, MIT license, and a standard-library Python validator you can drop into CI, Airflow, or GitHub Actions in five minutes.
- **Exact financial accounting across six warehouses:** Copy-paste DDL templates in `sql/instrumentation_ddl.sql` for DuckDB, PostgreSQL, Snowflake, BigQuery, Databricks/Spark, and SQL Server (T-SQL) store costs in integer minor units (`expected_cost_minor_units` + `currency_code`) so floating-point rounding never skews budget audits.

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

## Workflow

```mermaid
flowchart LR
    Log["Operational Decision Log (JSONL / Warehouse DDL)"] --> Val["odr-validate (Schema + Causality Check)"]
    Val --> Clean["Clean Point-in-Time Decision Frame"]
    Clean --> Audit["Causal Uplift & Policy Assurance"]
```

## Included Artifacts

- `v1/schema.json`: Canonical Draft 2020-12 JSON Schema for `OpenDecisionRecord`.
- `odr_validate.py`: Standard-library-only streaming Python 3.12+ validator enforcing field contracts, strict finite JSON numbers, and temporal causality (`context.available_at <= decided_at <= outcome_observed_at`).
- `sql/instrumentation_ddl.sql`: Warehouse table DDL templates (with `expected_cost_minor_units`, `currency_code`, propensity, and outcome columns) for DuckDB, PostgreSQL, Snowflake, BigQuery, Databricks/Spark, and SQL Server (T-SQL).
- `samples/`: Valid and invalid sample JSONL logs for testing your integration.

## Explore Interactive Tools

Validate sample JSONL records in your browser with zero upload at https://goodchoices.ai/tools or inspect end-to-end policy discovery at https://goodchoices.ai/playground.

License: MIT.
