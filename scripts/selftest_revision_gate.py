#!/usr/bin/env python3
"""Regression tests for stable case identity and unified quality-gate semantics."""
import unittest
import copy
import tempfile
import zipfile
from pathlib import Path
from revision_gate_contract import validate_revision_identity, validate_gate_contract, is_exportable_case
from design_validation import DesignValidationError
import build_testcase_workbook as B
import export_feishu_rows as F


def data():
    return {
        "schema_version": 1,
        "meta": {
            "revision_contract": 1,
            "revision_mode": "incremental",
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

    def test_revision_mode_must_be_a_supported_string(self):
        d = data()
        d["meta"]["revision_mode"] = []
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

    def test_local_block_propagates_through_transitive_case_dependencies(self):
        d = data()
        d["cases"].extend([
            {"case_uid": "case-c", "用例编号": "TC-003", "_scope_ids": ["REQ-002"],
             "_depends_on_case_uids": ["case-a"]},
            {"case_uid": "case-d", "用例编号": "TC-004", "_scope_ids": ["REQ-002"],
             "_depends_on_case_uids": ["case-c"]},
            {"case_uid": "case-e", "用例编号": "TC-005", "_scope_ids": ["REQ-002"]},
        ])
        d["meta"]["case_identity"].extend([
            {"case_uid": "case-c", "case_id": "TC-003", "previous_case_ids": []},
            {"case_uid": "case-d", "case_id": "TC-004", "previous_case_ids": []},
            {"case_uid": "case-e", "case_id": "TC-005", "previous_case_ids": []},
        ])
        d["meta"]["gate_findings"] = [
            {"id": "G-1", "level": "SCOPE_BLOCKED", "scope_ids": ["REQ-001"],
             "rationale": "核心规则未确认"}
        ]
        d["meta"]["independent_scope_ids"] = ["REQ-002"]
        validate_gate_contract(d)
        self.assertFalse(is_exportable_case(d, d["cases"][0]))
        self.assertFalse(is_exportable_case(d, d["cases"][2]))
        self.assertFalse(is_exportable_case(d, d["cases"][3]))
        self.assertTrue(is_exportable_case(d, d["cases"][4]))

    def test_blocked_scope_dependency_also_holds_case(self):
        d = data()
        d["cases"][0]["_depends_on_scope_ids"] = ["REQ-003"]
        validate_gate_contract(d)
        self.assertFalse(is_exportable_case(d, d["cases"][0]))

    def test_unknown_case_dependency_fails_closed(self):
        d = data()
        d["cases"][0]["_depends_on_case_uids"] = ["missing-uid"]
        with self.assertRaises(DesignValidationError):
            validate_gate_contract(d)

    def test_undeclared_scope_dependency_fails_closed(self):
        d = data()
        d["cases"][0]["_depends_on_scope_ids"] = ["REQ-999"]
        with self.assertRaises(DesignValidationError):
            validate_gate_contract(d)

    def test_blocked_and_independent_scope_overlap_is_rejected(self):
        d = data()
        d["meta"]["independent_scope_ids"].append("REQ-003")
        with self.assertRaises(DesignValidationError):
            validate_gate_contract(d)

    def test_revision_export_runs_impact_and_sync_before_workbook(self):
        example = Path(__file__).resolve().parents[1] / "examples" / "minimal.json"
        before = B.load_json(str(example))
        before["meta"]["revision_contract"] = 1
        before["meta"]["revision_mode"] = "incremental"
        before["meta"]["source_order_revision"] = 1
        before["cases"][0]["case_uid"] = "stable-uid-001"
        before["meta"]["case_identity"] = [
            {"case_uid": "stable-uid-001", "case_id": "TC-001", "previous_case_ids": []}
        ]
        after = copy.deepcopy(before)
        after["cases"][0]["用例编号"] = "TC-009"
        with tempfile.TemporaryDirectory() as folder:
            output = str(Path(folder) / "revision.xlsx")
            result = B.build(after, output, None, before_data=before)
            self.assertEqual(result["cases"], 1)
            self.assertEqual(result["revision_impact"]["changed_case_uids"], ["stable-uid-001"])
            self.assertEqual(result["revision_impact"]["stale_coverage_evidence"], [])

    def test_workbook_contains_only_independent_scope_cases(self):
        example = Path(__file__).resolve().parents[1] / "examples" / "minimal.json"
        d = B.load_json(str(example))
        d["meta"]["task_gate"] = "PARTIAL_PASS"
        d["meta"]["independent_scope_ids"] = ["REQ-001"]
        d["meta"]["gate_findings"] = [
            {"id": "G-BLOCK", "level": "SCOPE_BLOCKED", "scope_ids": ["REQ-002"],
             "rationale": "第二需求规则待确认"}
        ]
        d["meta"].pop("coverage_contract", None)
        d.pop("coverage_cells", None)
        for req in d["requirements"]:
            req.pop("coverage_scopes", None)
        d["cases"][0]["_scope_ids"] = ["REQ-001"]

        req2 = copy.deepcopy(d["requirements"][0])
        req2.update({"需求编号": "REQ-002", "需求条目": "第二需求示例", "章节顺序": 2})
        d["requirements"].append(req2)
        tmp2 = copy.deepcopy(d["tmps"][0])
        tmp2.update({"要点编号": "TMP-002", "测试要点": "第二测试要点", "关联需求": ["REQ-002"],
                     "关联用例": ["TC-002"]})
        d["tmps"].append(tmp2)
        case2 = copy.deepcopy(d["cases"][0])
        case2.update({"用例编号": "TC-002", "用例标题": "提交按钮_第二需求示例",
                      "_order_requirement_id": "REQ-002", "_testpoints": ["TMP-002"],
                      "_scope_ids": ["REQ-002"]})
        case2["_title_path"] = dict(case2["_title_path"], testpoint="第二需求示例")
        d["cases"].append(case2)

        with tempfile.TemporaryDirectory() as folder:
            output = str(Path(folder) / "partial.xlsx")
            result = B.build(d, output, None)
            self.assertEqual(result["cases"], 1)
            self.assertEqual(result["internal_cases"], 2)
            self.assertEqual(result["scope_blocked_cases"], 1)
            with zipfile.ZipFile(output) as workbook:
                sheet_xml = workbook.read("xl/worksheets/sheet1.xml").decode("utf-8")
                self.assertIn("TC-001", sheet_xml)
                self.assertNotIn("TC-002", sheet_xml)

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

# rule_id: REVISION_GATE_TEST
