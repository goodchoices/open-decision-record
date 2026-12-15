#!/usr/bin/env python3
"""Zero-dependency streaming Open Decision Record v1 (decision-record-v1) JSONL validator.

Aligned field-for-field with `v1/schema.json` (Draft 2020-12 OpenDecisionRecord).
"""

from __future__ import annotations

import argparse
import datetime
import json
import math
import re
import sys
from pathlib import Path
from typing import Any

ALLOWED_KEYS = frozenset(
    {
        "schema_version",
        "decision_id",
        "decision_type",
        "decided_at",
        "subject",
        "context",
        "eligible_actions",
        "selected_action",
        "assignment_probability",
        "policy_version",
        "decision_maker",
        "reason",
        "experiment_id",
        "constraints_version",
        "expected_cost",
        "expected_cost_minor_units",
        "currency_code",
        "outcome_definition",
        "outcome_value",
        "outcome_observed_at",
    }
)

REQUIRED_KEYS = (
    "decision_id",
    "decision_type",
    "decided_at",
    "subject",
    "context",
    "eligible_actions",
    "selected_action",
    "policy_version",
    "decision_maker",
)

CURRENCY_CODE_RE = re.compile(r"\A\s*[A-Za-z]{3}\s*\Z")
ISO_DATETIME_TIME_RE = re.compile(r"[T ]\d{2}:\d{2}")


def _reject_non_finite(token: str) -> Any:
    raise ValueError(f"Non-standard JSON constant {token!r} is not allowed.")


def _is_finite_number(value: Any) -> bool:
    return type(value) in (int, float) and math.isfinite(float(value))


def _parse_iso_dt(value: Any, label: str) -> datetime.datetime:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} must be a non-empty ISO-8601 date-time string.")
    if not ISO_DATETIME_TIME_RE.search(value):
        raise ValueError(
            f"{label} must include a time component (ISO-8601 date-time, not date-only): {value!r}"
        )
    normalized = value[:-1] + "+00:00" if value.endswith("Z") else value
    try:
        dt = datetime.datetime.fromisoformat(normalized)
    except ValueError as exc:
        raise ValueError(f"{label} is not a valid ISO-8601 date-time: {value!r}") from exc
    if dt.tzinfo is None or dt.utcoffset() is None:
        raise ValueError(f"{label} must include an explicit timezone offset or 'Z': {value!r}")
    return dt


def validate_record(record: Any) -> list[str]:
    """Validate one Open Decision Record v1 dict fail-closed against v1/schema.json."""
    errors: list[str] = []
    if not isinstance(record, dict):
        return ["Record must be a JSON object."]

    unknown = sorted(set(record.keys()) - ALLOWED_KEYS)
    if unknown:
        errors.append(f"Unknown top-level keys: {', '.join(unknown)}")

    if "schema_version" in record and record["schema_version"] != "decision-record-v1":
        errors.append(
            f"schema_version must equal 'decision-record-v1', got {record['schema_version']!r}"
        )

    for req in REQUIRED_KEYS:
        if req not in record:
            errors.append(f"Missing required field '{req}'.")

    for str_field in ("decision_id", "decision_type", "subject", "selected_action", "policy_version"):
        if str_field in record and (
            not isinstance(record[str_field], str) or not record[str_field].strip()
        ):
            errors.append(f"Field '{str_field}' must be a non-empty string.")

    decided_dt: datetime.datetime | None = None
    if "decided_at" in record:
        try:
            decided_dt = _parse_iso_dt(record["decided_at"], "decided_at")
        except ValueError as exc:
            errors.append(str(exc))

    ctx = record.get("context")
    if not isinstance(ctx, dict):
        errors.append("Field 'context' must be a JSON object.")
    else:
        bad_ctx_keys = sorted(set(ctx.keys()) - {"snapshot_ref", "available_at", "features"})
        if bad_ctx_keys:
            errors.append(f"Unknown context keys: {', '.join(bad_ctx_keys)}")
        if not isinstance(ctx.get("snapshot_ref"), str) or not str(ctx.get("snapshot_ref", "")).strip():
            errors.append("context.snapshot_ref must be a non-empty string.")
        if "available_at" not in ctx:
            errors.append("Missing required field 'context.available_at'.")
        else:
            try:
                avail_dt = _parse_iso_dt(ctx["available_at"], "context.available_at")
                if decided_dt is not None and avail_dt > decided_dt:
                    errors.append("Temporal leakage: context.available_at exceeds decided_at.")
            except ValueError as exc:
                errors.append(str(exc))
        if "features" in ctx and not isinstance(ctx["features"], dict):
            errors.append("context.features must be a JSON object.")

    elig = record.get("eligible_actions")
    if (
        not isinstance(elig, list)
        or len(elig) < 2
        or not all(isinstance(a, str) and a.strip() for a in elig)
    ):
        errors.append("eligible_actions must be a list of >= 2 non-empty strings.")
    else:
        if len(set(elig)) != len(elig):
            errors.append("eligible_actions must contain unique action names.")
        if isinstance(record.get("selected_action"), str) and record["selected_action"] not in elig:
            errors.append("selected_action must be present in eligible_actions.")

    if "assignment_probability" in record and record["assignment_probability"] is not None:
        prob = record["assignment_probability"]
        if not _is_finite_number(prob) or not (0.0 < float(prob) <= 1.0):
            errors.append("assignment_probability must be a finite number in (0.0, 1.0] or null.")

    dm = record.get("decision_maker")
    if isinstance(dm, str):
        if not dm.strip():
            errors.append("decision_maker string must be non-empty.")
    elif isinstance(dm, dict):
        bad_dm = sorted(set(dm.keys()) - {"type", "role"})
        if bad_dm:
            errors.append(f"Unknown decision_maker keys: {', '.join(bad_dm)}")
        if dm.get("type") not in ("human", "system", "agent"):
            errors.append("decision_maker.type must be 'human', 'system', or 'agent'.")
        if not isinstance(dm.get("role"), str) or not dm["role"].strip():
            errors.append("decision_maker.role must be a non-empty string.")
    else:
        errors.append("decision_maker must be a non-empty string or {type, role} object.")

    for opt_str in ("reason", "experiment_id", "constraints_version", "outcome_definition"):
        if opt_str in record and record[opt_str] is not None and not isinstance(record[opt_str], str):
            errors.append(f"Field '{opt_str}' must be a string or null.")

    if "expected_cost" in record and record["expected_cost"] is not None:
        ec = record["expected_cost"]
        if not _is_finite_number(ec) or float(ec) < 0.0:
            errors.append("expected_cost must be a finite number >= 0.0 or null.")

    minor_units = record.get("expected_cost_minor_units")
    if "expected_cost_minor_units" in record and minor_units is not None:
        if type(minor_units) is not int or minor_units < 0:
            errors.append("expected_cost_minor_units must be a strict integer >= 0 or null.")

    currency = record.get("currency_code")
    if "currency_code" in record and currency is not None:
        if not isinstance(currency, str) or not CURRENCY_CODE_RE.match(currency):
            errors.append("currency_code must be a 3-letter ISO currency code or null.")

    if type(minor_units) is int:
        if not isinstance(currency, str) or not CURRENCY_CODE_RE.match(currency):
            errors.append(
                "currency_code (3-letter ISO code) is required when expected_cost_minor_units is set."
            )

    if "outcome_value" in record and record["outcome_value"] is not None:
        if not _is_finite_number(record["outcome_value"]):
            errors.append("outcome_value must be a finite number or null.")

    if "outcome_observed_at" in record and record["outcome_observed_at"] is not None:
        try:
            obs_dt = _parse_iso_dt(record["outcome_observed_at"], "outcome_observed_at")
            if decided_dt is not None and obs_dt < decided_dt:
                errors.append("Temporal order violation: outcome_observed_at precedes decided_at.")
        except ValueError as exc:
            errors.append(str(exc))

    return errors


def validate_jsonl_file(path: Path) -> tuple[int, list[str]]:
    """Stream and validate every non-blank line in a JSONL file in O(1) memory."""
    errors: list[str] = []
    count = 0
    with path.open("r", encoding="utf-8") as fh:
        for line_no, raw_line in enumerate(fh, start=1):
            stripped = raw_line.strip()
            if not stripped:
                continue
            count += 1
            try:
                obj = json.loads(stripped, parse_constant=_reject_non_finite)
            except (json.JSONDecodeError, ValueError) as exc:
                errors.append(f"Line {line_no}: {exc}")
                continue
            for err in validate_record(obj):
                errors.append(f"Line {line_no}: {err}")
    if count == 0:
        errors.append("JSONL input contains zero records.")
    return count, errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate Open Decision Record v1 JSONL files.")
    parser.add_argument("jsonl_file", type=Path, help="Path to .jsonl file to validate.")
    args = parser.parse_args(argv)
    count, errors = validate_jsonl_file(args.jsonl_file)
    if errors:
        sys.stderr.write("ODR v1 validation FAILED:\n- " + "\n- ".join(errors) + "\n")
        return 1
    sys.stdout.write(f"ODR v1 validation PASSED: {count} record(s)\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
