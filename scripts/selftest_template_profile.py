#!/usr/bin/env python3
"""Focused regression tests for Template Profile schema and default row layout."""
from __future__ import annotations
import json
from pathlib import Path
from template_profile import default_profile, validate_profile, content_fingerprint, render_step_rows, create_snapshot, validate_snapshot

def main():
    profile=default_profile()
    saved=json.loads((Path(__file__).resolve().parents[1]/"templates"/"default-template-profile.json").read_text(encoding="utf-8"))
    assert saved==profile, "checked-in default profile must match the resolver default"
    errors=validate_profile(profile)
    assert not errors, errors
    assert content_fingerprint(profile).startswith("sha256:")
    snapshot=create_snapshot(profile)
    assert validate_snapshot(snapshot,profile)==[]
    changed=json.loads(json.dumps(profile)); changed["profile_version"]="1.0.1"
    assert any("stale" in e or "profile_version" in e for e in validate_snapshot(snapshot,changed))
    cases=[{"id":"TC-001","title":"正常提交","priority":"P1","case_type":"功能","preconditions":["用户已登录","具备提交权限"],"steps":[{"step":"填写并提交","expected":"提交成功","result":"NOT RUN"},{"step":"查看记录","expected":"状态为已提交","result":"NOT RUN"}]}]
    rows,ctx=render_step_rows(cases,lambda values:"\n".join(f"{i}. {v}" for i,v in enumerate(values,1)) if values else "无")
    assert rows==[
      ["TC-001","正常提交","P1","功能","前提条件","1. 用户已登录\n2. 具备提交权限","","","","".strip()],
      ["","","","","步骤","填写并提交","提交成功","NOT RUN",""],
      ["","","","","步骤","查看记录","状态为已提交","NOT RUN",""]
    ], rows
    assert [x["row_scope"] for x in ctx]==["precondition","step","step"]
    bad=json.loads(json.dumps(profile)); bad["columns"][5]["semantic_key"]="step"
    assert any("semantic_key" in e for e in validate_profile(bad))
    bad=json.loads(json.dumps(profile)); bad["row_rules"]["schema_version"]=2
    assert any("row_rules" in e for e in validate_profile(bad))
    print("template profile selftest: PASS")

if __name__=="__main__": main()
