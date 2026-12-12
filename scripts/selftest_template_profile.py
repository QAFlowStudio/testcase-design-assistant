#!/usr/bin/env python3
"""Focused regression tests for Template Profile schema and default row layout."""
from __future__ import annotations
import json
import tempfile
import zipfile
from pathlib import Path
from template_profile import default_profile, validate_profile, content_fingerprint, canonical_json, render_step_rows, validate_row_rules, create_snapshot, validate_snapshot, profile_from_headers
from build_testcase_workbook import (
    HORIZONTAL_HEADER, resolve_layout, build_horizontal_sheet, build_wide_sheet,
)
from xlsx_writer import write_xlsx

def main():
    profile=default_profile()
    saved=json.loads((Path(__file__).resolve().parents[1]/"templates"/"default-template-profile.json").read_text(encoding="utf-8"))
    assert saved==profile, "checked-in default profile must match the resolver default"
    # RU4 默认零回归三重对拍：模块常量种子 == default_profile 列序 == 默认渲染列序。
    default_headers=[c["header"] for c in profile["columns"]]
    assert HORIZONTAL_HEADER == default_headers, "常量和 profile 列序漂移"
    assert resolve_layout({}, None) == ("horizontal", HORIZONTAL_HEADER, "built-in horizontal layout")
    errors=validate_profile(profile)
    assert not errors, errors
    assert content_fingerprint(profile).startswith("sha256:")
    jcs_order=canonical_json({chr(0xE000):1,chr(0x10000):2}).decode("utf-8")
    assert jcs_order == '{"' + chr(0x10000) + '":2,"' + chr(0xE000) + '":1}'
    bad_surrogate=json.loads(json.dumps(profile)); bad_surrogate["name"]=chr(0xD800)
    assert any("surrogate" in error for error in validate_profile(bad_surrogate))
    try:
        canonical_json({"bad": 0.5})
    except ValueError as exc:
        assert "floating-point" in str(exc)
    else:
        raise AssertionError("canonical JSON must reject floating-point values")
    non_nfc=json.loads(json.dumps(profile)); non_nfc["name"]="e\u0301"
    assert any("Unicode NFC" in error for error in validate_profile(non_nfc))
    floating=json.loads(json.dumps(profile)); floating["extensions"]={"precision":0.5}
    errors=validate_profile(floating)
    assert any("undeclared fields" in error for error in errors) and any("floating-point" in error for error in errors)
    oversized=json.loads(json.dumps(profile)); oversized["frozen_header"]["row"]=2**70
    assert any("signed 64-bit" in error for error in validate_profile(oversized))
    snapshot=create_snapshot(profile)
    assert validate_snapshot(snapshot,profile)==[]
    assert snapshot["source"] == "builtin" and snapshot["layout"] == "step_rows"
    assert profile["id"] == "builtin.default" and profile["version"] == "1.0.1"
    assert all(column["key"] == column["semantic_key"] for column in profile["columns"])
    changed=json.loads(json.dumps(profile)); changed["profile_version"]="1.0.2"; changed["version"]="1.0.2"
    assert any("does not match active profile" in e for e in validate_snapshot(snapshot,changed))
    cases=[{"id":"TC-001","title":"正常提交","priority":"P1","case_type":"功能","preconditions":["用户已登录","具备提交权限"],"steps":[{"step":"填写并提交","expected":"提交成功","result":"NOT RUN"},{"step":"查看记录","expected":"状态为已提交","result":"NOT RUN"}]}]
    rows,ctx=render_step_rows(cases,lambda values:"\n".join(f"{i}. {v}" for i,v in enumerate(values,1)) if values else "无")
    assert rows==[
      ["TC-001","正常提交","P1","功能","前提条件","1. 用户已登录\n2. 具备提交权限","","",""],
      ["","","","","步骤","填写并提交","提交成功","NOT RUN",""],
      ["","","","","步骤","查看记录","状态为已提交","NOT RUN",""]
    ], rows
    assert [x["row_scope"] for x in ctx]==["precondition","step","step"]
    sheet=build_horizontal_sheet([dict(cases[0])])
    assert sheet["name"]=="测试用例"                                      # 1 sheet identity
    assert sheet["columns"]==["用例编号","用例标题","优先级","用例类型","标识","用例内容","预期结果","执行结果","备注"] # 2 columns
    assert len(sheet["rows"])==3                                         # 3 one precondition + two steps
    assert sheet["rows"][0][:4]==["TC-001","正常提交","P1","功能"]        # 4 case metadata on first row
    assert sheet["rows"][1][:4]==["","","",""]                           # 5 case metadata blank on step row
    assert [row[4] for row in sheet["rows"]]==["前提条件","步骤","步骤"]   # 6 row markers
    assert sheet["rows"][0][5]=="1. 用户已登录\n2. 具备提交权限"       # 7 preconditions
    assert [row[5] for row in sheet["rows"][1:]]==["填写并提交","查看记录"] # 8 one action per row
    assert [row[6] for row in sheet["rows"][1:]]==["提交成功","状态为已提交"] # 9 expected results aligned
    assert [row[7] for row in sheet["rows"][1:]]==["NOT RUN","NOT RUN"]   # 10 execution default
    assert sheet["validations"][-1]["values"]==["NOT RUN","PASS","FAIL","BLOCK"] # 11 execution enum
    assert sheet["boundary_rows"]==[4] and sheet["autofilter"] is True   # main baseline: filter all nine columns
    # Verify the actual XLSX package, not only the intermediate sheet model.
    with tempfile.TemporaryDirectory() as tmp:
        workbook_path=Path(tmp)/"default-template.xlsx"
        write_xlsx(str(workbook_path),[sheet])
        with zipfile.ZipFile(workbook_path) as archive:
            names=archive.namelist()
            assert "xl/worksheets/sheet1.xml" in names
            assert not any(name.startswith("xl/worksheets/sheet") and name != "xl/worksheets/sheet1.xml" for name in names)
            xml=archive.read("xl/worksheets/sheet1.xml").decode("utf-8")
            assert '<autoFilter ref="A1:I4"/>' in xml, xml
            assert 'sqref="H3 H4"' in xml, xml
            assert '<pane ySplit="1" topLeftCell="A2"' in xml, xml
            assert xml.count("<row ") == 4, xml
    bad=json.loads(json.dumps(profile)); bad["columns"][5]["semantic_key"]="step"
    assert any("semantic_key" in e for e in validate_profile(bad))
    bad=json.loads(json.dumps(profile)); bad["columns"][5]["ir_binding"]["sources"][0]["path"]="cases[].untrusted_expression"
    assert any("path is not supported" in e for e in validate_profile(bad))
    bad=json.loads(json.dumps(profile)); bad["columns"][5]["ir_binding"]["execute"]="__import__('os').system('false')"
    assert any("undeclared fields" in e for e in validate_profile(bad))
    bad=json.loads(json.dumps(profile)); bad["columns"][5]["ir_binding"]["value_by_row_scope"]={"case":""}
    assert any("scope incompatible" in e for e in validate_profile(bad))
    bad=json.loads(json.dumps(profile)); bad["columns"][5]["ir_binding"]["sources"][0]["pair_group"]="steps"
    assert any("pair_group requires alignment" in e for e in validate_profile(bad))
    bad=json.loads(json.dumps(profile)); bad["row_rules"]["schema_version"]=2
    assert any("row_rules" in e for e in validate_profile(bad))
    # The validator and executor must implement the complete SDD row_rules type set.
    assert not any(rule["type"]=="cell_equals" for rule in profile["row_rules"]["rules"])
    rule_profile=json.loads(json.dumps(profile))
    rule_profile["row_rules"]["rules"].append({"id":"test.step.marker.equals","type":"cell_equals","scope":"per_row","when":{"row_scope":"step"},"params":{"column_key":"row_marker","equals":"步骤"},"on_failure":"error"})
    assert not validate_profile(rule_profile),validate_profile(rule_profile)
    assert validate_row_rules(rule_profile,cases,rows,ctx)==[]
    bad_rule=json.loads(json.dumps(rule_profile))
    bad_rule["row_rules"]["rules"][0]["params"]={"min":1}
    assert any("equals or equals_ir_path" in error for error in validate_profile(bad_rule))
    bad_rule=json.loads(json.dumps(rule_profile))
    bad_rule["row_rules"]["rules"].append({"id":"test.unsupported","type":"unknown","scope":"sheet","params":{},"on_failure":"error"})
    assert any("type is unsupported" in error for error in validate_profile(bad_rule))
    step_count_profile=json.loads(json.dumps(profile))
    step_count_profile["row_rules"]["rules"]=[{"id":"test.step.count","type":"row_count","scope":"per_case","when":{"row_scope":"step"},"params":{"equals_ir_path":"cases[].步骤.length"},"on_failure":"error"}]
    assert validate_row_rules(step_count_profile,cases,rows,ctx)==[]
    step_count_profile["row_rules"]["rules"][0]["params"]={"equals":1}
    assert any("row count" in error for error in validate_row_rules(step_count_profile,cases,rows,ctx))
    warning_profile=json.loads(json.dumps(rule_profile))
    next(rule for rule in warning_profile["row_rules"]["rules"] if rule["type"]=="no_blank_rows")["on_failure"]="warning"
    warning_notes=[]
    blank_rows=rows+[[""]*len(rows[0])]
    assert validate_row_rules(warning_profile,cases,blank_rows,ctx,warning_notes)==[]
    assert any("blank rows" in note for note in warning_notes)
    customer=profile_from_headers(["用例编号","用例标题","优先级","用例类型","前提条件","测试步骤","预期结果","执行结果","备注","客户自定义字段"])
    assert not validate_profile(customer),validate_profile(customer)
    assert customer["layout"]=="wide" and customer["source"]=="customer"
    bad_scope=json.loads(json.dumps(customer))
    bad_scope["row_rules"]["rules"].append({"id":"test.invalid.row.scope","type":"cells_blank","scope":"per_row","when":{"row_scope":"step"},"params":{"column_keys":["content"]},"on_failure":"error"})
    assert any("incompatible with wide layout" in error for error in validate_profile(bad_scope))
    wide_sheet=build_wide_sheet(cases,[column["header"] for column in customer["columns"]],customer)
    assert len(wide_sheet["rows"])==1 and wide_sheet["degraded_notes"]==[]
    warning_customer=json.loads(json.dumps(customer))
    warning_customer["row_rules"]["rules"].append({"id":"test.wide.content.warning","type":"cells_blank","scope":"per_row","when":{"row_scope":"case"},"params":{"column_keys":["content"]},"on_failure":"warning"})
    warning_sheet=build_wide_sheet(cases,[column["header"] for column in warning_customer["columns"]],warning_customer)
    assert any("content must be blank" in note for note in warning_sheet["degraded_notes"])
    customer_snapshot=create_snapshot(customer)
    assert validate_snapshot(customer_snapshot,customer)==[]
    duplicate=profile_from_headers(["用例编号","用例标题","优先级","用例类型","测试步骤","用例内容","预期结果"])
    assert any("duplicate semantic_key" in e for e in validate_profile(duplicate))
    missing=profile_from_headers(["用例编号","用例标题","优先级","用例类型"])
    assert "content" not in {x["semantic_key"] for x in missing["columns"]}
    print("template profile selftest: PASS")

if __name__=="__main__": main()

# rule_id: TEMPLATE_PROFILE_TEST

# rule_id: TEMPLATE_ROW_RULES_TEST
# rule_id: TEMPLATE_SNAPSHOT_TEST
