#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Seal and verify that a design has not changed since its last full validation."""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import sys
from pathlib import Path

CONTRACT = 1
# Include every design-bearing collection and gate/identity metadata. Exclude only
# the seal fields themselves so the digest is stable after it is written.
def validation_payload(data):
    meta = copy.deepcopy(data.get("meta") or {})
    for key in ("validation_snapshot", "validation_status", "validation_contract"):
        meta.pop(key, None)
    return {
        "schema_version": data.get("schema_version"),
        "meta": meta,
        "requirements": data.get("requirements"),
        "tmps": data.get("tmps"),
        "cases": data.get("cases"),
        "open_questions": data.get("open_questions"),
        "coverage_cells": data.get("coverage_cells"),
        "red_team": data.get("red_team"),
    }


def fingerprint(data):
    raw = json.dumps(validation_payload(data), ensure_ascii=False,
                     sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def seal(data):
    review = (data.get("meta") or {}).get("semantic_review")
    if (not isinstance(review, dict) or review.get("status") != "passed"
            or not isinstance(review.get("evidence"), list) or not review["evidence"]):
        raise ValueError("封存前必须记录 meta.semantic_review.status=passed 和非空 evidence 数组")
    result = copy.deepcopy(data)
    meta = result.setdefault("meta", {})
    meta["validation_contract"] = CONTRACT
    meta["validation_status"] = "validated"
    meta["validation_snapshot"] = fingerprint(result)
    return result


def validate(data):
    meta = data.get("meta") or {}
    if meta.get("validation_contract") != CONTRACT:
        return ["validation_contract_required: 新流程必须启用 meta.validation_contract=1"]
    if meta.get("validation_status") != "validated":
        return ["validation_status_stale: 当前设计未处于 validated 状态"]
    review = meta.get("semantic_review")
    if (not isinstance(review, dict) or review.get("status") != "passed"
            or not isinstance(review.get("evidence"), list) or not review["evidence"]):
        return ["semantic_review_missing: 缺少通过的语义复核记录及证据"]
    expected = meta.get("validation_snapshot")
    if not isinstance(expected, str) or len(expected) != 64:
        return ["validation_snapshot_missing: 缺少完整校验指纹"]
    if expected != fingerprint(data):
        return ["validation_snapshot_stale: 设计内容在最近一次完整校验后发生变化，必须重新验证并重新封存"]
    return []


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--before", help="增量修订时的修订前 cases.json 基线")
    parser.add_argument("--seal", action="store_true",
                        help="在严格结构预检通过后写入校验指纹")
    args = parser.parse_args()
    source, target = Path(args.input), Path(args.output)
    try:
        if source.resolve() == target.resolve() and not args.seal:
            raise ValueError("验证模式不允许覆盖输入")
        data = json.loads(source.read_text(encoding="utf-8"))
        if target.exists() and target.resolve() != source.resolve():
            raise ValueError("封存输出路径已存在；拒绝覆盖")
        if args.seal:
            from build_testcase_workbook import prepare_design
            meta = data.get("meta") or {}
            if meta.get("revision_mode") == "incremental":
                if not args.before:
                    raise ValueError("增量修订封存必须提供 --before 基线")
                from revision_impact import synchronize
                before = json.loads(Path(args.before).read_text(encoding="utf-8"))
                data, sync_errors = synchronize(data, before=before)
                if sync_errors:
                    raise ValueError("引用同步失败，不能封存：" + "；".join(sync_errors))
            elif args.before:
                raise ValueError("仅 incremental 模式允许提供 --before")
            prepare_design(data)
            result = seal(data)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n",
                              encoding="utf-8")
            print(json.dumps({"ok": True, "status": "validated",
                              "snapshot": result["meta"]["validation_snapshot"]},
                             ensure_ascii=False))
            return 0
        errors = validate(data)
        print(json.dumps({"ok": not errors, "errors": errors}, ensure_ascii=False))
        return 0 if not errors else 1
    except Exception as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
