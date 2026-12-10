#!/usr/bin/env python3
"""Regression tests for deterministic, loss-preserving legacy migration."""
import copy
import unittest

from migrate_legacy_json import migrate


def legacy():
    return {
        "meta": {"requirement": "legacy fixture"},
        "requirements": [{"需求编号": "REQ-1", "需求条目": "可查看资料", "所属模块": "资料", "优先级": "P2"}],
        "tmps": [{"要点编号": "TMP-1", "测试要点": "查看资料", "所属模块": "资料",
                  "校验方向": "正向", "设计方法": "场景法", "优先级": "P2",
                  "关联需求": ["REQ-1"], "关联用例": ["TC-009"]}],
        "cases": [{"用例编号": "TC-009", "用例标题": "查看资料", "所属模块": "资料",
                   "优先级": "P2", "用例类型": "功能用例", "_testpoints": ["TMP-1"],
                   "preconditions": [], "steps": [{"step": "打开资料页", "expected": "显示资料"}]}],
        "open_questions": []
    }


class LegacyMigrationTests(unittest.TestCase):
    def test_assigns_stable_uid_and_preserves_visible_id(self):
        source = legacy()
        migrated_a, report_a = migrate(copy.deepcopy(source))
        migrated_b, report_b = migrate(copy.deepcopy(source))
        case_a = migrated_a["cases"][0]
        case_b = migrated_b["cases"][0]
        self.assertEqual(case_a["case_uid"], case_b["case_uid"])
        self.assertEqual(case_a["用例编号"], "TC-009")
        self.assertEqual(migrated_a["meta"]["revision_contract"], 1)
        self.assertEqual(migrated_a["meta"]["validation_contract"], 1)
        self.assertEqual(migrated_a["meta"]["case_identity"][0]["case_id"], "TC-009")
        self.assertEqual(report_a["fabricated_ids"], 0)

    def test_original_payload_is_archived_without_mutating_input(self):
        source = legacy()
        original = copy.deepcopy(source)
        migrated, _ = migrate(source)
        self.assertEqual(source, original)
        self.assertEqual(migrated["_migration_original"], original)

    def test_missing_visible_id_is_not_invented(self):
        source = legacy()
        source["cases"][0].pop("用例编号")
        migrated, report = migrate(source)
        self.assertNotIn("case_identity", migrated.get("meta", {}))
        self.assertTrue(any(item.get("code") == "migration_case_id" for item in report["errors"]))

    def test_migration_does_not_fabricate_gate_decision(self):
        migrated, report = migrate(legacy())
        self.assertNotIn("task_gate", migrated["meta"])
        self.assertTrue(any(item.get("code") == "task_gate_required" for item in report["errors"]))


if __name__ == "__main__":
    unittest.main(verbosity=2)
