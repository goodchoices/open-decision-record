-- Open Decision Record v1 Instrumentation DDL (6 Warehouse Dialects)

-- 1. DuckDB
CREATE TABLE open_decision_records (
  schema_version VARCHAR DEFAULT 'decision-record-v1',
  decision_id VARCHAR NOT NULL,
  decision_type VARCHAR NOT NULL,
  decided_at TIMESTAMPTZ NOT NULL,
  subject VARCHAR NOT NULL,
  context_snapshot_ref VARCHAR NOT NULL,
  context_available_at TIMESTAMPTZ NOT NULL,
  context_features_json JSON,
  eligible_actions VARCHAR[] NOT NULL,
  selected_action VARCHAR NOT NULL,
  assignment_probability DOUBLE,
  policy_version VARCHAR NOT NULL,
  decision_maker_json JSON NOT NULL,
  expected_cost_minor_units BIGINT,
  currency_code VARCHAR(3),
  outcome_definition VARCHAR,
  outcome_value DOUBLE,
  outcome_observed_at TIMESTAMPTZ
);

-- 2. PostgreSQL
CREATE TABLE open_decision_records_pg (
  schema_version TEXT DEFAULT 'decision-record-v1',
  decision_id TEXT NOT NULL,
  decision_type TEXT NOT NULL,
  decided_at TIMESTAMPTZ NOT NULL,
  subject TEXT NOT NULL,
  context_snapshot_ref TEXT NOT NULL,
  context_available_at TIMESTAMPTZ NOT NULL,
  context_features_json JSONB,
  eligible_actions TEXT[] NOT NULL,
  selected_action TEXT NOT NULL,
  assignment_probability DOUBLE PRECISION,
  policy_version TEXT NOT NULL,
  decision_maker_json JSONB NOT NULL,
  expected_cost_minor_units BIGINT,
  currency_code CHAR(3),
  outcome_definition TEXT,
  outcome_value DOUBLE PRECISION,
  outcome_observed_at TIMESTAMPTZ
);

-- 3. Snowflake
CREATE TABLE OPEN_DECISION_RECORDS_SF (
  SCHEMA_VERSION VARCHAR DEFAULT 'decision-record-v1',
  DECISION_ID VARCHAR NOT NULL,
  DECISION_TYPE VARCHAR NOT NULL,
  DECIDED_AT TIMESTAMP_TZ NOT NULL,
  SUBJECT VARCHAR NOT NULL,
  CONTEXT_SNAPSHOT_REF VARCHAR NOT NULL,
  CONTEXT_AVAILABLE_AT TIMESTAMP_TZ NOT NULL,
  CONTEXT_FEATURES_JSON VARIANT,
  ELIGIBLE_ACTIONS ARRAY NOT NULL,
  SELECTED_ACTION VARCHAR NOT NULL,
  ASSIGNMENT_PROBABILITY FLOAT,
  POLICY_VERSION VARCHAR NOT NULL,
  DECISION_MAKER_JSON VARIANT NOT NULL,
  EXPECTED_COST_MINOR_UNITS NUMBER(18, 0),
  CURRENCY_CODE VARCHAR(3),
  OUTCOME_DEFINITION VARCHAR,
  OUTCOME_VALUE FLOAT,
  OUTCOME_OBSERVED_AT TIMESTAMP_TZ
);

-- 4. Google BigQuery
CREATE TABLE open_decision_records_bq (
  schema_version STRING,
  decision_id STRING NOT NULL,
  decision_type STRING NOT NULL,
  decided_at TIMESTAMP NOT NULL,
  subject STRING NOT NULL,
  context_snapshot_ref STRING NOT NULL,
  context_available_at TIMESTAMP NOT NULL,
  context_features_json JSON,
  eligible_actions ARRAY<STRING>,
  selected_action STRING NOT NULL,
  assignment_probability FLOAT64,
  policy_version STRING NOT NULL,
  decision_maker_json JSON NOT NULL,
  expected_cost_minor_units INT64,
  currency_code STRING,
  outcome_definition STRING,
  outcome_value FLOAT64,
  outcome_observed_at TIMESTAMP
);

-- 5. Databricks / Spark SQL
CREATE TABLE open_decision_records_dbx (
  schema_version STRING,
  decision_id STRING NOT NULL,
  decision_type STRING NOT NULL,
  decided_at TIMESTAMP NOT NULL,
  subject STRING NOT NULL,
  context_snapshot_ref STRING NOT NULL,
  context_available_at TIMESTAMP NOT NULL,
  context_features_json STRING,
  eligible_actions ARRAY<STRING> NOT NULL,
  selected_action STRING NOT NULL,
  assignment_probability DOUBLE,
  policy_version STRING NOT NULL,
  decision_maker_json STRING NOT NULL,
  expected_cost_minor_units BIGINT,
  currency_code STRING,
  outcome_definition STRING,
  outcome_value DOUBLE,
  outcome_observed_at TIMESTAMP
) USING DELTA;

-- 6. SQL Server (T-SQL)
CREATE TABLE open_decision_records_tsql (
  schema_version NVARCHAR(64) DEFAULT 'decision-record-v1',
  decision_id NVARCHAR(128) NOT NULL,
  decision_type NVARCHAR(128) NOT NULL,
  decided_at DATETIMEOFFSET NOT NULL,
  subject NVARCHAR(128) NOT NULL,
  context_snapshot_ref NVARCHAR(256) NOT NULL,
  context_available_at DATETIMEOFFSET NOT NULL,
  context_features_json NVARCHAR(MAX),
  eligible_actions_json NVARCHAR(MAX) NOT NULL,
  selected_action NVARCHAR(128) NOT NULL,
  assignment_probability FLOAT,
  policy_version NVARCHAR(128) NOT NULL,
  decision_maker_json NVARCHAR(MAX) NOT NULL,
  expected_cost_minor_units BIGINT,
  currency_code NCHAR(3),
  outcome_definition NVARCHAR(256),
  outcome_value FLOAT,
  outcome_observed_at DATETIMEOFFSET
);
