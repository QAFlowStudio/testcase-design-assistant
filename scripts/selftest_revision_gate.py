#!/usr/bin/env python3
"""Regression tests for stable case identity and unified quality-gate semantics."""
import unittest
from revision_gate_contract import validate_revision_identity, validate_gate_contract, is_exportable_case
from design_validation import DesignValidationError
import build_testcase_workbook as B
import export_feishu_rows as F


def data():
    return {
        "schema_version": 1,
        "meta": {
            "revision_contract": 1,
            "case_identity": [
                {"case_uid": "case-a", "case_id": "TC-001", "previous_case_ids": ["TC-004"]},
                {"case_uid": "case-b", "case_id": "TC-002", "previous_case_ids": []},
            ],
            "task_gate": "PARTIAL_PASS",
            "independent_scope_ids": ["REQ-001", "REQ-002"],
            "gate_findings": [
                {"id": "G-1", "level": "SCOPE_BLOCKED", "scope_ids": ["REQ-003"],
                 "rationale": "仅退款规则未确认"},
                {"id": "G-2", "level": "WARNING", "disposition": "accepted",
                 "rationale": "非关键展示差异已接受"},
                {"id": "G-3", "level": "ADVISORY", "rationale": "用例数量仅供参考"},
            ],
        },
        "cases": [
            {"case_uid": "case-a", "用例编号": "TC-001", "_scope_ids": ["REQ-001"]},
            {"case_uid": "case-b", "用例编号": "TC-002", "_scope_ids": ["REQ-002"]},
        ],
    }


class RevisionGateContractTests(unittest.TestCase):
    def test_gate_fields_are_mandatory(self):
        d = data()
        d["meta"].pop("task_gate")
        with self.assertRaises(DesignValidationError):
            validate_gate_contract(d)
        d = data()
        d["meta"].pop("gate_findings")
        with self.assertRaises(DesignValidationError):
            validate_gate_contract(d)

    def test_valid_identity_and_partial_gate(self):
        d = data()
        validate_revision_identity(d)
        validate_gate_contract(d)

    def test_missing_or_duplicate_uid_is_blocked(self):
        d = data()
        d["cases"][1]["case_uid"] = "case-a"
        with self.assertRaises(DesignValidationError):
            validate_revision_identity(d)
        d = data()
        d["cases"][0].pop("case_uid")
        with self.assertRaises(DesignValidationError):
            validate_revision_identity(d)

    def test_mapping_must_match_cases(self):
        d = data()
        d["meta"]["case_identity"][0]["case_id"] = "TC-099"
        with self.assertRaises(DesignValidationError):
            validate_revision_identity(d)

    def test_error_blocks_export(self):
        d = data()
        d["meta"]["gate_findings"].append({"id": "G-4", "level": "ERROR"})
        with self.assertRaises(DesignValidationError):
            validate_gate_contract(d)

    def test_warning_requires_disposition_and_reason(self):
        d = data()
        d["meta"]["gate_findings"][1].pop("disposition")
        with self.assertRaises(DesignValidationError):
            validate_gate_contract(d)

    def test_scope_block_does_not_block_independent_cases(self):
        d = data()
        d["meta"]["gate_findings"] = [
            {"id": "G-1", "level": "SCOPE_BLOCKED", "scope_ids": ["REQ-003"], "rationale": "规则未确认"}
        ]
        validate_gate_contract(d)

    def test_incremental_revision_allows_gaps_without_renumbering(self):
        data = {"meta": {"source_order_revision": 1, "revision_contract": 1}}
        B.validate_source_order(data, [{"id": "TC-001"}, {"id": "TC-003"}], [])
        data["meta"].pop("revision_contract")
        with self.assertRaises(DesignValidationError):
            B.validate_source_order(data, [{"id": "TC-001"}, {"id": "TC-003"}], [])

    def test_blocked_scope_case_is_retained_in_baseline_but_excluded_from_export(self):
        d = data()
        d["cases"].append({"case_uid": "case-c", "用例编号": "TC-003", "_scope_ids": ["REQ-003"]})
        d["meta"]["case_identity"].append({"case_uid": "case-c", "case_id": "TC-003", "previous_case_ids": []})
        validate_gate_contract(d)
        self.assertFalse(is_exportable_case(d, d["cases"][2]))
        self.assertTrue(is_exportable_case(d, d["cases"][0]))
        self.assertEqual(len(d["cases"]), 3)

    def test_blocked_and_independent_scope_overlap_is_rejected(self):
        d = data()
        d["meta"]["independent_scope_ids"].append("REQ-003")
        with self.assertRaises(DesignValidationError):
            validate_gate_contract(d)

    def test_revision_export_requires_before_baseline(self):
        d = data()
        with self.assertRaises(DesignValidationError) as ctx:
            B.build(d, "unused.xlsx", None)
        self.assertIn("revision_before_required", str(ctx.exception))
        with self.assertRaises(ValueError) as online_ctx:
            F.build(d, None, "")
        self.assertIn("--before", str(online_ctx.exception))

    def test_missing_case_scope_is_fail_closed(self):
        d = data()
        d["cases"][0].pop("_scope_ids")
        with self.assertRaises(DesignValidationError):
            validate_gate_contract(d)

    def test_task_blocked_cannot_contain_cases(self):
        d = data()
        d["meta"]["task_gate"] = "BLOCKED"
        with self.assertRaises(DesignValidationError):
            validate_gate_contract(d)


if __name__ == "__main__":
    unittest.main(verbosity=2)
