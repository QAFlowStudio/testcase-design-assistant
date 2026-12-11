#!/usr/bin/env python3
"""Tests for validation snapshot invalidation."""
import copy
import unittest
from validation_contract import seal, validate


class ValidationSnapshotTests(unittest.TestCase):
    def fixture(self):
        return {
            "schema_version": 1,
            "meta": {"task_gate": "PASS", "gate_findings": [],
                     "semantic_review": {"status": "passed", "evidence": ["REQ-001 -> TC-001"]},
                     "case_identity": [{"case_uid": "u1", "case_id": "TC-001",
                                        "previous_case_ids": []}]},
            "requirements": [{"需求编号": "REQ-001", "需求条目": "提交"}],
            "tmps": [{"要点编号": "TMP-001", "关联需求": ["REQ-001"]}],
            "cases": [{"case_uid": "u1", "用例编号": "TC-001",
                       "测试步骤": [{"step": "提交", "expected": "记录创建"}]}],
            "open_questions": [], "coverage_cells": [], "red_team": []
        }

    def test_sealed_snapshot_passes(self):
        data = seal(self.fixture())
        self.assertEqual(validate(data), [])

    def test_case_edit_invalidates_snapshot(self):
        data = seal(self.fixture())
        data["cases"][0]["测试步骤"][0]["expected"] = "状态为成功"
        self.assertTrue(any("snapshot_stale" in x for x in validate(data)))

    def test_requirement_and_coverage_edits_invalidate_snapshot(self):
        for key in ("requirements", "coverage_cells", "open_questions", "tmps"):
            data = seal(self.fixture())
            data[key].append({"changed": True})
            self.assertTrue(any("snapshot_stale" in x for x in validate(data)), key)

    def test_missing_seal_fails_closed(self):
        self.assertTrue(validate(self.fixture()))


if __name__ == "__main__":
    unittest.main(verbosity=2)

# rule_id: VALIDATION_TEST
