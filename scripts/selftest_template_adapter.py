#!/usr/bin/env python3
"""Regression tests for customer template header adaptation."""
from __future__ import annotations
import csv
import json
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

from template_adapter import adapt_headers, read_headers
from build_testcase_workbook import build, build_wide_sheet
from xlsx_writer import write_xlsx
from export_feishu_rows import build as build_online


def main():
    valid = ["用例编号", "用例标题", "优先级", "用例类型", "测试步骤", "预期结果", "执行结果", "备注", "客户字段"]
    result = adapt_headers(valid)
    assert result["ok"], result["errors"]
    assert result["profile"]["layout"] == "wide"
    assert result["unmapped_columns"][0]["header"] == "客户字段"
    assert result["fallback"] == "custom_columns_preserved"

    # Profile bindings, not header-name heuristics, drive actual wide-row values.
    sample_case = {
        "id": "TC-900", "title": "订单提交", "priority": "P1",
        "case_type": "功能", "module": "订单", "preconditions": ["用户已登录"],
        "steps": [
            {"step": "填写订单信息", "expected": "订单创建成功"},
            {"step": "查看订单详情", "expected": "订单状态为待支付"},
        ],
    }
    rendered = build_wide_sheet([sample_case], valid, profile=result["profile"])
    values = dict(zip(rendered["columns"], rendered["rows"][0]))
    assert values["用例编号"] == "TC-900"
    assert values["用例标题"] == "订单提交"
    assert values["测试步骤"] == "1. 填写订单信息\n2. 查看订单详情"
    assert values["预期结果"] == "1. 订单创建成功\n2. 订单状态为待支付"
    assert values["执行结果"] == "1. NOT RUN\n2. NOT RUN", repr(values)
    assert values["客户字段"] == ""

    # Reordered columns and omitted optional columns must be reflected exactly by Profile.
    reordered_headers = ["客户字段", "预期结果", "测试步骤", "用例编号", "用例标题"]
    reordered_profile = adapt_headers(reordered_headers)
    assert reordered_profile["ok"], reordered_profile["errors"]
    reordered_sheet = build_wide_sheet([sample_case], reordered_headers, profile=reordered_profile["profile"])
    assert reordered_sheet["columns"] == reordered_headers
    reordered_values = dict(zip(reordered_sheet["columns"], reordered_sheet["rows"][0]))
    assert reordered_values["用例编号"] == "TC-900"
    assert reordered_values["测试步骤"] == "1. 填写订单信息\n2. 查看订单详情"
    assert reordered_values["预期结果"] == "1. 订单创建成功\n2. 订单状态为待支付"
    assert reordered_values["客户字段"] == ""
    assert reordered_profile["profile"]["columns"][0]["semantic_key"] == "custom_003"

    misaligned = json.loads(json.dumps(result["profile"]))
    misaligned["columns"][4]["ir_binding"]["sources"][0]["path"] = "cases[].preconditions"
    try:
        build_wide_sheet([sample_case], valid, profile=misaligned)
    except ValueError as exc:
        assert "length mismatch" in str(exc)
    else:
        raise AssertionError("wide Profile pair_group mismatch must block rendering")

    alias = adapt_headers(["编号", "标题", "步骤", "结果"], {"编号": "用例编号", "标题": "用例标题", "步骤": "测试步骤", "结果": "预期结果"})
    assert alias["ok"], alias["errors"]

    duplicate = adapt_headers(["用例编号", "用例标题", "测试步骤", "用例内容", "预期结果"])
    assert not duplicate["ok"]
    assert any("duplicate semantic_key" in item for item in duplicate["errors"])

    missing = adapt_headers(["用例编号", "用例标题", "优先级"])
    assert not missing["ok"]
    assert set(missing["missing_required_keys"]) == {"content", "expected"}

    duplicate_unknown = adapt_headers(["用例编号", "用例标题", "测试步骤", "预期结果", "客户字段", "客户字段"])
    assert not duplicate_unknown["ok"]
    assert any("duplicate source header names" in item for item in duplicate_unknown["errors"])

    with tempfile.TemporaryDirectory() as tmp:
        source = Path(tmp) / "template.csv"
        output = Path(tmp) / "profile.json"
        with source.open("w", encoding="utf-8-sig", newline="") as stream:
            csv.writer(stream).writerow(valid)
        assert read_headers(source) == valid
        proc = subprocess.run(
            [sys.executable, str(Path(__file__).with_name("template_adapter.py")),
             "--input", str(source), "--output", str(output)],
            capture_output=True, text=True, check=False,
        )
        assert proc.returncode == 0, proc.stdout + proc.stderr
        payload = json.loads(output.read_text(encoding="utf-8"))
        assert payload["ok"] and payload["profile"]["profile_id"] == "customer.upload"

        root = Path(__file__).resolve().parents[1]
        cases = json.loads((root / "examples" / "minimal.json").read_text(encoding="utf-8"))
        workbook = Path(tmp) / "customer-output.xlsx"
        snapshot = Path(tmp) / "template-snapshot.json"
        result = build(cases, str(workbook), str(source), skip_proofread=True,
                       template_snapshot_output=str(snapshot))
        assert workbook.is_file(), result
        assert result["layout"] == "wide"
        assert result["template_snapshot"]["profile_payload"]["layout"] == "wide"
        assert result["template_snapshot"]["profile_id"] == "customer.upload"
        assert result["template"]["selection_mode"] == "customer_upload"
        assert result["template"]["unmapped_columns"][0]["header"] == "客户字段"
        for report_key in ("selection_mode", "columns_map", "unmapped_columns", "degraded_notes", "inherited_from"):
            assert report_key in result["template"], report_key
        online_customer = build_online(cases, str(source), "")
        assert online_customer["fields"] == result["fields"]
        assert online_customer["template_snapshot"]["content_fingerprint"] == result["template_snapshot"]["content_fingerprint"]
        assert online_customer["template"]["columns_map"] == result["template"]["columns_map"]
        assert online_customer["template"]["degraded_notes"] == result["template"]["degraded_notes"]
        assert online_customer["template"]["unmapped_columns"] == result["template"]["unmapped_columns"]

        # Missing or duplicate critical columns must block both export paths.
        invalid_templates = {
            "missing-critical.csv": ["用例编号", "用例标题", "优先级"],
            "duplicate-critical.csv": ["用例编号", "用例标题", "测试步骤", "用例内容", "预期结果"],
        }
        for filename, headers in invalid_templates.items():
            invalid_path = Path(tmp) / filename
            with invalid_path.open("w", encoding="utf-8-sig", newline="") as stream:
                csv.writer(stream).writerow(headers)
            for exporter, output_path in (
                (lambda: build(cases, str(Path(tmp) / (filename + ".xlsx")), str(invalid_path), skip_proofread=True), None),
                (lambda: build_online(cases, str(invalid_path), ""), None),
            ):
                try:
                    exporter()
                except Exception:
                    pass
                else:
                    raise AssertionError(f"{filename} must block local and online export")

        # A tampered canonical fingerprint must never be inherited.
        corrupt_data = json.loads(json.dumps(cases))
        corrupt_snapshot = json.loads(json.dumps(result["template_snapshot"]))
        corrupt_snapshot["content_fingerprint"] = "sha256:" + ("0" * 64)
        corrupt_data.setdefault("meta", {}).update({
            "template_profile_contract": 1,
            "template_snapshot": corrupt_snapshot,
            "task_type": "export_only",
        })
        for exporter in (
            lambda: build(corrupt_data, str(Path(tmp) / "corrupt-snapshot.xlsx"), None, skip_proofread=True),
            lambda: build_online(corrupt_data, None, ""),
        ):
            try:
                exporter()
            except Exception as exc:
                assert "template_snapshot_invalid" in str(exc)
            else:
                raise AssertionError("tampered template snapshot fingerprint must block export")

        # Follow-up task without a new template must inherit the exact snapshot.
        inherited_data = json.loads(json.dumps(cases))
        inherited_data.setdefault("meta", {}).update({
            "template_profile_contract": 1,
            "template_snapshot": result["template_snapshot"],
            "task_type": "compression",
        })
        inherited_workbook = Path(tmp) / "inherited-output.xlsx"
        inherited_result = build(inherited_data, str(inherited_workbook), None, skip_proofread=True)
        assert inherited_result["layout"] == "wide"
        assert inherited_result["template_snapshot"]["content_fingerprint"] == result["template_snapshot"]["content_fingerprint"]
        assert inherited_result["template"]["selection_mode"] == "inherited"
        assert inherited_result["template"]["inherited_from"]["content_fingerprint"] == result["template_snapshot"]["content_fingerprint"]
        online_inherited = build_online(inherited_data, None, "")
        assert online_inherited["template_snapshot"]["content_fingerprint"] == result["template_snapshot"]["content_fingerprint"]
        assert online_inherited["fields"] == result["fields"]
        assert online_inherited["template"]["selection_mode"] == "inherited"

        # Compression/export-only cannot change the inherited rendering contract, even with a confirmation flag.
        alternate = Path(tmp) / "alternate-template.csv"
        with alternate.open("w", encoding="utf-8-sig", newline="") as stream:
            csv.writer(stream).writerow(valid + ["新增客户字段"])
        blocked_data = json.loads(json.dumps(inherited_data))
        blocked_data["meta"]["template_change_confirmed"] = True
        try:
            build(blocked_data, str(Path(tmp) / "blocked.xlsx"), str(alternate), skip_proofread=True)
        except Exception as exc:
            assert "template_change_not_allowed" in str(exc) or "compression/export_only" in str(exc)
        else:
            raise AssertionError("compression must not replace inherited Template Profile")
        try:
            build_online(blocked_data, str(alternate), "")
        except Exception as exc:
            assert "template_change_not_allowed" in str(exc)
        else:
            raise AssertionError("online compression must not replace inherited Template Profile")

        # export_only is a continuation task and must preserve the exact Profile snapshot.
        export_only_data = json.loads(json.dumps(inherited_data))
        export_only_data["meta"]["task_type"] = "export_only"
        export_only = build(export_only_data, str(Path(tmp) / "export-only.xlsx"), None, skip_proofread=True)
        assert export_only["template_snapshot"]["content_fingerprint"] == result["template_snapshot"]["content_fingerprint"]
        assert export_only["template"]["selection_mode"] == "inherited"
        online_export_only = build_online(export_only_data, None, "")
        assert online_export_only["template_snapshot"]["content_fingerprint"] == result["template_snapshot"]["content_fingerprint"]
        assert online_export_only["template"]["selection_mode"] == "inherited"

        # Revision without an explicit template change must also inherit the exact snapshot.
        revision_inherit_data = json.loads(json.dumps(inherited_data))
        revision_inherit_data["meta"]["task_type"] = "revision"
        revision_inherit_local = build(revision_inherit_data, str(Path(tmp) / "revision-inherit.xlsx"), None, skip_proofread=True)
        revision_inherit_online = build_online(revision_inherit_data, None, "")
        assert revision_inherit_local["template_snapshot"]["content_fingerprint"] == result["template_snapshot"]["content_fingerprint"]
        assert revision_inherit_online["template_snapshot"]["content_fingerprint"] == result["template_snapshot"]["content_fingerprint"]
        assert revision_inherit_local["template"]["selection_mode"] == "inherited"
        assert revision_inherit_online["template"]["selection_mode"] == "inherited"

        # A legacy baseline without a snapshot must block until explicit builtin-equivalence confirmation.
        legacy_data = json.loads(json.dumps(cases))
        legacy_data.setdefault("meta", {}).update({
            "template_profile_contract": 1,
            "task_type": "compression",
        })
        try:
            build(legacy_data, str(Path(tmp) / "legacy-blocked.xlsx"), None, skip_proofread=True)
        except Exception as exc:
            assert "template_snapshot_migration_confirmation_required" in str(exc)
        else:
            raise AssertionError("legacy baseline without template_snapshot must block")
        legacy_data["meta"]["template_snapshot_migration"] = {
            "confirmed_builtin_equivalent": True,
            "reason": "用户已确认历史基线使用内置默认模板",
        }
        migrated = build(legacy_data, str(Path(tmp) / "legacy-migrated.xlsx"), None, skip_proofread=True)
        assert migrated["template_snapshot"]["profile_id"] == "builtin.default"
        assert migrated["template"]["selection_mode"] == "legacy_migration"
        online_legacy = build_online(legacy_data, None, "")
        assert online_legacy["template_snapshot"]["profile_id"] == "builtin.default"
        assert online_legacy["template"]["selection_mode"] == "legacy_migration"

        # Revision may change the Profile only after explicit confirmation.
        revision_data = json.loads(json.dumps(inherited_data))
        revision_data["meta"]["task_type"] = "revision"
        try:
            build(revision_data, str(Path(tmp) / "revision-unconfirmed.xlsx"), str(alternate), skip_proofread=True)
        except Exception as exc:
            assert "template_change_confirmation_required" in str(exc)
        else:
            raise AssertionError("revision template switch must require confirmation")
        revision_data["meta"]["template_change_confirmed"] = True
        revised = build(revision_data, str(Path(tmp) / "revision-confirmed.xlsx"), str(alternate), skip_proofread=True)
        assert revised["template_snapshot"]["content_fingerprint"] != result["template_snapshot"]["content_fingerprint"]
        assert revised["template"]["selection_mode"] == "confirmed_override"
        online_revision = build_online(revision_data, str(alternate), "")
        assert online_revision["template"]["selection_mode"] == "confirmed_override"
        assert online_revision["template_snapshot"]["content_fingerprint"] == revised["template_snapshot"]["content_fingerprint"]
        with zipfile.ZipFile(workbook) as archive:
            worksheet_xml = archive.read("xl/worksheets/sheet1.xml").decode("utf-8")
        assert '<pane ySplit="1"' in worksheet_xml
        assert "<autoFilter " in worksheet_xml

        # Writer must honor explicit Profile presentation policy, including disabled features.
        plain_workbook = Path(tmp) / "plain-output.xlsx"
        write_xlsx(str(plain_workbook), [{
            "name": "测试用例", "columns": ["编号"], "rows": [["TC-1"]],
            "freeze_header": False, "autofilter": False,
        }])
        with zipfile.ZipFile(plain_workbook) as archive:
            plain_xml = archive.read("xl/worksheets/sheet1.xml").decode("utf-8")
        assert "<pane " not in plain_xml
        assert "<autoFilter " not in plain_xml
    print("template adapter selftest: PASS")


if __name__ == "__main__":
    main()

# rule_id: TEMPLATE_ADAPTER_TEST

# rule_id: CUSTOMER_TEMPLATE_ADAPTER_TEST
# rule_id: LOCAL_EXPORT_PARITY_TEST
