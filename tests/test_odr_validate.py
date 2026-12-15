"""Standalone unittest smoke tests for open-decision-record."""

from __future__ import annotations

import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_SPEC = importlib.util.spec_from_file_location("odr_validate", ROOT / "odr_validate.py")
assert _SPEC is not None and _SPEC.loader is not None
_MOD = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_MOD)


class TestOpenDecisionRecord(unittest.TestCase):
    def test_schema_keys_match_validator(self) -> None:
        schema = json.loads((ROOT / "v1" / "schema.json").read_text(encoding="utf-8"))
        self.assertEqual(schema["title"], "OpenDecisionRecord")
        self.assertEqual(set(schema["properties"].keys()), set(_MOD.ALLOWED_KEYS))

    def test_valid_samples_pass(self) -> None:
        count, errs = _MOD.validate_jsonl_file(ROOT / "samples" / "valid_records.jsonl")
        self.assertEqual(count, 2)
        self.assertEqual(errs, [])
        self.assertEqual(_MOD.main([str(ROOT / "samples" / "valid_records.jsonl")]), 0)

    def test_invalid_samples_and_edge_cases_fail_closed(self) -> None:
        count, errs = _MOD.validate_jsonl_file(ROOT / "samples" / "invalid_records.jsonl")
        self.assertEqual(count, 2)
        self.assertTrue(any("Temporal leakage" in e for e in errs))
        self.assertTrue(any("selected_action" in e for e in errs))
        self.assertEqual(_MOD.main([str(ROOT / "samples" / "invalid_records.jsonl")]), 1)

        base = json.loads((ROOT / "samples" / "valid_records.jsonl").read_text(encoding="utf-8").splitlines()[0])
        for mut in (
            {**base, "expected_cost": True},
            {**base, "expected_cost": -1.0},
            {**base, "expected_cost_minor_units": True},
            {**base, "expected_cost_minor_units": 5000, "currency_code": None},
            {**base, "decided_at": "2026-06-01"},
            {**base, "outcome_observed_at": "2026-05-01T00:00:00Z"},
        ):
            self.assertTrue(_MOD.validate_record(mut), f"Expected failure on {mut!r}")


if __name__ == "__main__":
    unittest.main()
