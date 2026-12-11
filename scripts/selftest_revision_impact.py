#!/usr/bin/env python3
"""Regression tests for incremental requirement impact and safe reference sync."""
import copy
import unittest

from revision_impact import impact, synchronize


def fixture():
    base = {
        "meta": {"revision_contract": 1, "case_identity": [
            {"case_uid": "uid-a", "case_id": "TC-001", "previous_case_ids": []},
            {"case_uid": "uid-b", "case_id": "TC-002", "previous_case_ids": []},
        ]},
        "requirements": [
            {"需求编号": "REQ-A", "需求条目": "允许管理员导出"},
            {"需求编号": "REQ-B", "需求条目": "可查看资料"},
        ],
        "tmps": [
            {"要点编号": "TMP-A", "关联需求": ["REQ-A"], "关联用例": ["TC-001"],
             "组合模型": {"用例组合": [{"用例编号": "TC-001", "取值": {"会员": "普通"}}]}},
            {"要点编号": "TMP-B", "关联需求": ["REQ-B"], "关联用例": ["TC-002"]},
        ],
        "cases": [
            {"case_uid": "uid-a", "用例编号": "TC-001", "_order_requirement_id": "REQ-A", "_testpoints": ["TMP-A"]},
            {"case_uid": "uid-b", "用例编号": "TC-002", "_order_requirement_id": "REQ-B", "_testpoints": ["TMP-B"]},
        ],
        "coverage_cells": [
            {"scope_id": "S-A", "status": "covered", "evidence": [{"case_id": "TC-001", "steps": [1]}]}
        ],
    }
    return base


class RevisionImpactTests(unittest.TestCase):
    def test_only_related_requirement_tmp_and_case_are_affected(self):
        before = fixture()
        after = copy.deepcopy(before)
        after["requirements"][0]["需求条目"] = "仅管理员可以导出"
        report = impact(before, after)
        self.assertEqual(report["affected_requirement_ids"], ["REQ-A"])
        self.assertEqual(report["affected_tmp_ids"], ["TMP-A"])
        self.assertEqual(report["affected_case_ids"], ["TC-001"])
        self.assertEqual(report["unaffected_case_uids"], ["uid-b"])
        self.assertEqual(report["affected_coverage_cell_indexes"], [1])

    def test_case_change_expands_regression_to_transitive_dependents(self):
        before = fixture()
        before["cases"][1]["_depends_on_case_uids"] = ["uid-a"]
        before["cases"].append({
            "case_uid": "uid-c", "用例编号": "TC-003",
            "_order_requirement_id": "REQ-B", "_testpoints": ["TMP-B"],
            "_depends_on_case_uids": ["uid-b"],
        })
        before["meta"]["case_identity"].append(
            {"case_uid": "uid-c", "case_id": "TC-003", "previous_case_ids": []}
        )
        after = copy.deepcopy(before)
        after["cases"][0]["测试步骤"] = [{"step": "修改前置", "expected": "前置状态已更新"}]
        report = impact(before, after)
        self.assertEqual(report["changed_case_uids"], ["uid-a"])
        self.assertEqual(report["dependency_affected_case_uids"], ["uid-b", "uid-c"])
        self.assertEqual(report["affected_case_ids"], ["TC-001", "TC-002", "TC-003"])
        self.assertEqual(report["unaffected_case_uids"], [])

    def test_sync_rebuilds_tmp_case_links_identity_and_coverage_evidence(self):
        before = fixture()
        data = copy.deepcopy(before)
        data["cases"][0]["用例编号"] = "TC-009"
        synced, errors = synchronize(data, before=before)
        self.assertEqual(errors, [])
        self.assertEqual(synced["tmps"][0]["关联用例"], ["TC-009"])
        identity = {x["case_uid"]: x for x in synced["meta"]["case_identity"]}
        self.assertEqual(identity["uid-a"]["case_id"], "TC-009")
        self.assertEqual(identity["uid-a"]["previous_case_ids"], ["TC-001"])
        evidence = synced["coverage_cells"][0]["evidence"][0]
        self.assertEqual(evidence["case_id"], "TC-009")
        self.assertEqual(evidence["case_uid"], "uid-a")
        combo = synced["tmps"][0]["组合模型"]["用例组合"][0]
        self.assertEqual(combo["用例编号"], "TC-009")
        self.assertEqual(combo["case_uid"], "uid-a")

    def test_sync_fails_when_previous_case_id_was_reused(self):
        before = fixture()
        data = copy.deepcopy(before)
        data["cases"][0]["用例编号"] = "TC-009"
        data["cases"][1]["用例编号"] = "TC-001"
        synced, errors = synchronize(data, before=before)
        self.assertTrue(any("ambiguous reused case ID" in error for error in errors))

    def test_stale_coverage_evidence_is_reported_not_fabricated(self):
        before = fixture()
        after = copy.deepcopy(before)
        after["cases"] = after["cases"][1:]
        report = impact(before, after)
        self.assertEqual(report["stale_coverage_evidence"], [
            {"coverage_cell_index": 1, "case_id": "TC-001"}
        ])


if __name__ == "__main__":
    unittest.main(verbosity=2)

# rule_id: REVISION_IMPACT_TEST
