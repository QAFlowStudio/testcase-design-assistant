#!/usr/bin/env python3
"""Template Profile contract and deterministic row resolver (stdlib only)."""
from __future__ import annotations
import hashlib
import json
import re
import unicodedata
from typing import Any, Callable

TEMPLATE_SCHEMA_VERSION = 1
ROW_SCOPES = {"precondition", "step", "case"}
JOIN_MODES = {"none", "nonewline", "numbered_newline"}
EMPTY_POLICIES = {"blank", "literal", "error"}
STEP_ROW_PATHS = {
    "cases[].用例编号", "cases[].用例标题", "cases[].优先级", "cases[].用例类型",
    "cases[].前置条件", "cases[].步骤[].动作", "cases[].步骤[].预期",
}
WIDE_PATHS = {
    "cases[].id", "cases[].title", "cases[].priority", "cases[].case_type",
    "cases[].module", "cases[].remarks", "cases[].execution_result",
    "cases[].preconditions", "cases[].steps[].step", "cases[].steps[].expected",
    "cases[].steps[].result",
}
BINDING_FIELDS = {"sources", "value_by_row_scope", "constant"}
SOURCE_FIELDS = {"row_scope", "path", "join", "on_empty", "empty_value", "alignment", "pair_group"}
SEMANTIC_KEYS = {"case_id", "title", "priority", "case_type", "row_marker", "content", "expected", "execution_result", "remarks"}
CUSTOM_KEY = re.compile(r"^custom_[0-9]{3,4}$")
PROFILE_FIELDS = {
    "template_schema_version", "profile_id", "profile_version", "layout", "sheet_name",
    "columns", "row_rules", "id", "name", "version", "source", "execution_result_key",
    "validations", "frozen_header", "autofilter", "style_policy", "conflict_priority", "fallback",
}
COLUMN_FIELDS = {"semantic_key", "header", "ir_binding", "key", "required", "aliases", "enum"}


def _fingerprint_value_errors(value: Any, path: str="$") -> list[str]:
    errors = []
    if isinstance(value, str):
        if unicodedata.normalize("NFC", value) != value:
            errors.append(f"{path} must be Unicode NFC")
        if any(0xD800 <= ord(char) <= 0xDFFF for char in value):
            errors.append(f"{path} must not contain unpaired surrogate code points")
    elif value is None or isinstance(value, bool):
        return errors
    elif isinstance(value, int):
        if not -(2**63) <= value <= (2**63 - 1):
            errors.append(f"{path} integer must fit signed 64-bit range")
    elif isinstance(value, float):
        errors.append(f"{path} must not contain floating-point values")
    elif isinstance(value, list):
        for index, item in enumerate(value):
            errors.extend(_fingerprint_value_errors(item, f"{path}[{index}]"))
    elif isinstance(value, dict):
        for key, item in value.items():
            if not isinstance(key, str):
                errors.append(f"{path} object keys must be strings")
                continue
            if unicodedata.normalize("NFC", key) != key:
                errors.append(f"{path} object keys must be Unicode NFC")
            if any(0xD800 <= ord(char) <= 0xDFFF for char in key):
                errors.append(f"{path} object keys must not contain unpaired surrogate code points")
            errors.extend(_fingerprint_value_errors(item, f"{path}.{key}"))
    else:
        errors.append(f"{path} contains a non-JSON value")
    return errors

def _with_schema_fields(profile: dict) -> dict:
    """Attach the v1.11 canonical Profile fields while retaining legacy aliases."""
    profile["id"] = profile.get("profile_id", "builtin.default")
    profile["name"] = "默认测试用例模板" if profile["id"] == "builtin.default" else "客户上传模板"
    profile["version"] = profile.get("profile_version", "1.0.0")
    profile["source"] = "builtin" if profile["id"] == "builtin.default" else ("customer" if profile["id"].startswith("customer.") else "user")
    for column in profile.get("columns", []):
        key = column.get("semantic_key")
        column["key"] = key
        column.setdefault("required", key in {"content", "expected"})
        column.setdefault("aliases", [])
        if key == "priority":
            column["enum"] = ["P0", "P1", "P2", "P3"]
        if key == "case_type":
            column["enum"] = ["功能用例", "端到端用例"]
        if key == "execution_result":
            column["enum"] = ["NOT RUN", "PASS", "FAIL", "BLOCK"]
    profile.setdefault("execution_result_key", "execution_result" if any(x.get("semantic_key") == "execution_result" for x in profile.get("columns", [])) else None)
    profile.setdefault("validations", [
        {"key": "priority", "values": ["P0", "P1", "P2", "P3"], "row_scope": "precondition"},
        {"key": "case_type", "values": ["功能用例", "端到端用例"], "row_scope": "precondition"},
        {"key": "execution_result", "values": ["NOT RUN", "PASS", "FAIL", "BLOCK"], "row_scope": "step"},
    ] if profile["execution_result_key"] else [])
    profile.setdefault("frozen_header", {"enabled": True, "row": 1})
    profile.setdefault("autofilter", {"enabled": True, "scope": "execution_result"} if profile["layout"] == "step_rows" else {"enabled": True, "scope": "all_columns"})
    profile.setdefault("style_policy", {"mode": "plain", "conditional_coloring": False})
    profile.setdefault("conflict_priority", ["header_structure", "exact_match", "alias_match", "required_key_check", "custom_column_disclosure"])
    profile.setdefault("fallback", {
        "new_design_unreadable": "builtin_preview_with_degraded_note",
        "new_design_missing_required": "block_until_user_selects_builtin_or_repairs",
        "inherited_missing_or_incompatible": "block",
        "revision_confirmed_override_only": True
    })
    return profile


def _canonical_json_text(value: Any) -> str:
    if isinstance(value, dict):
        keys = sorted(value, key=lambda key: key.encode("utf-16-be"))
        return "{" + ",".join(
            json.dumps(key, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
            + ":" + _canonical_json_text(value[key])
            for key in keys
        ) + "}"
    if isinstance(value, list):
        return "[" + ",".join(_canonical_json_text(item) for item in value) + "]"
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), allow_nan=False)


def canonical_json(value: Any) -> bytes:
    errors = _fingerprint_value_errors(value)
    if errors:
        raise ValueError("canonical JSON input is invalid: " + "; ".join(errors))
    return _canonical_json_text(value).encode("utf-8")

def content_fingerprint(profile: dict) -> str:
    payload = dict(profile)
    payload.pop("content_fingerprint", None)
    return "sha256:" + hashlib.sha256(canonical_json(payload)).hexdigest()

def default_profile() -> dict:
    profile = {
        "template_schema_version": 1,
        "profile_id": "builtin.default",
        "profile_version": "1.0.1",
        "layout": "step_rows",
        "sheet_name": "测试用例",
        "columns": [
            {"semantic_key":"case_id","header":"用例编号","ir_binding":{"sources":[{"row_scope":"precondition","path":"cases[].用例编号","join":"none","on_empty":"error"}],"value_by_row_scope":{"step":""}}},
            {"semantic_key":"title","header":"用例标题","ir_binding":{"sources":[{"row_scope":"precondition","path":"cases[].用例标题","join":"none","on_empty":"error"}],"value_by_row_scope":{"step":""}}},
            {"semantic_key":"priority","header":"优先级","ir_binding":{"sources":[{"row_scope":"precondition","path":"cases[].优先级","join":"none","on_empty":"error"}],"value_by_row_scope":{"step":""}}},
            {"semantic_key":"case_type","header":"用例类型","ir_binding":{"sources":[{"row_scope":"precondition","path":"cases[].用例类型","join":"none","on_empty":"error"}],"value_by_row_scope":{"step":""}}},
            {"semantic_key":"row_marker","header":"标识","ir_binding":{"value_by_row_scope":{"precondition":"前提条件","step":"步骤"}}},
            {"semantic_key":"content","header":"用例内容","ir_binding":{"sources":[{"row_scope":"precondition","path":"cases[].前置条件","join":"numbered_newline","on_empty":"literal","empty_value":"无"},{"row_scope":"step","path":"cases[].步骤[].动作","join":"none","on_empty":"error"}]}},
            {"semantic_key":"expected","header":"预期结果","ir_binding":{"sources":[{"row_scope":"step","path":"cases[].步骤[].预期","join":"none","on_empty":"error"}],"value_by_row_scope":{"precondition":""}}},
            {"semantic_key":"execution_result","header":"执行结果","ir_binding":{"value_by_row_scope":{"precondition":"","step":"NOT RUN"}}},
            {"semantic_key":"remarks","header":"备注","ir_binding":{"value_by_row_scope":{"precondition":"","step":""}}}
        ],
        "row_rules": {
            "schema_version": 1,
            "rules": [
                {"id":"default.precondition.count","type":"row_count","scope":"per_case","when":{"row_scope":"precondition"},"params":{"equals":1},"on_failure":"error"},
                {"id":"default.step.count","type":"row_count","scope":"per_case","when":{"row_scope":"step"},"params":{"equals_ir_path":"cases[].步骤.length"},"on_failure":"error"},
                {"id":"default.step.metadata.blank","type":"cells_blank","scope":"per_row","when":{"row_scope":"step"},"params":{"column_keys":["case_id","title","priority","case_type"]},"on_failure":"error"},
                {"id":"default.precondition.expected.blank","type":"cells_blank","scope":"per_row","when":{"row_scope":"precondition"},"params":{"column_keys":["expected","execution_result"]},"on_failure":"error"},
                {"id":"default.step.expected.pair","type":"paired_values","scope":"per_case","params":{"left_column_key":"content","left_ir_path":"cases[].步骤[].动作","right_column_key":"expected","right_ir_path":"cases[].步骤[].预期","pair_group":"steps","alignment":"by_index","require_equal_length":True},"on_failure":"error"},
                {"id":"default.workbook.sheet.count","type":"sheet_count","scope":"workbook","params":{"equals":1},"on_failure":"error"},
                {"id":"default.sheet.name","type":"sheet_name","scope":"sheet","params":{"equals":"测试用例"},"on_failure":"error"},
                {"id":"default.sheet.no_blank_rows","type":"no_blank_rows","scope":"sheet","params":{"enabled":True},"on_failure":"error"}
            ]
        }
    }
    return _with_schema_fields(profile)

def validate_profile(profile: Any) -> list[str]:
    errors=[]
    if not isinstance(profile,dict):
        return ["profile must be an object"]
    unknown_fields = sorted(set(profile) - PROFILE_FIELDS)
    if unknown_fields:
        errors.append("profile contains undeclared fields: " + ", ".join(unknown_fields))
    errors.extend(_fingerprint_value_errors(profile))
    if profile.get("template_schema_version") != TEMPLATE_SCHEMA_VERSION:
        errors.append("template_schema_version must be integer 1")
    canonical = {"id": profile.get("profile_id"), "version": profile.get("profile_version")}
    if profile.get("id") != canonical["id"] or profile.get("version") != canonical["version"]:
        errors.append("id/version must match legacy profile_id/profile_version aliases")
    if profile.get("source") not in {"builtin", "user", "customer"}:
        errors.append("source must be builtin, user, or customer")
    if not isinstance(profile.get("name"), str) or not profile["name"].strip():
        errors.append("name is required")
    if profile.get("style_policy") != {"mode": "plain", "conditional_coloring": False}:
        errors.append("style_policy must enforce plain style without conditional coloring")
    if not isinstance(profile.get("conflict_priority"), list) or profile["conflict_priority"] != ["header_structure", "exact_match", "alias_match", "required_key_check", "custom_column_disclosure"]:
        errors.append("conflict_priority does not match the v1.11 precedence")
    if not isinstance(profile.get("fallback"), dict) or profile["fallback"].get("inherited_missing_or_incompatible") != "block":
        errors.append("fallback must block inherited missing or incompatible snapshots")
    if not isinstance(profile.get("validations"), list):
        errors.append("validations must be an array")
    if not isinstance(profile.get("frozen_header"), dict) or not isinstance(profile["frozen_header"].get("enabled"), bool):
        errors.append("frozen_header must declare enabled")
    if not isinstance(profile.get("autofilter"), dict) or not isinstance(profile["autofilter"].get("enabled"), bool):
        errors.append("autofilter must declare enabled")
    if profile.get("execution_result_key") not in {None, "execution_result"}:
        errors.append("execution_result_key must identify execution_result or be null")
    if not isinstance(profile.get("profile_id"),str) or not profile["profile_id"].strip():
        errors.append("profile_id is required")
    if not isinstance(profile.get("profile_version"),str) or not profile["profile_version"].strip():
        errors.append("profile_version is required")
    if profile.get("layout") not in {"step_rows","wide"}:
        errors.append("layout must be step_rows or wide")
    if not isinstance(profile.get("sheet_name"),str) or not profile["sheet_name"].strip():
        errors.append("sheet_name is required")
    columns=profile.get("columns")
    if not isinstance(columns,list) or not columns:
        errors.append("columns must be a non-empty array")
        columns=[]
    seen=set()
    for i,col in enumerate(columns,1):
        if not isinstance(col,dict):
            errors.append(f"columns[{i}] must be an object"); continue
        unknown_column_fields = sorted(set(col) - COLUMN_FIELDS)
        if unknown_column_fields: errors.append(f"columns[{i}] contains undeclared fields: " + ", ".join(unknown_column_fields))
        key=col.get("semantic_key")
        if key not in SEMANTIC_KEYS and not (isinstance(key,str) and CUSTOM_KEY.fullmatch(key)): errors.append(f"columns[{i}].semantic_key is invalid")
        if key in seen: errors.append(f"duplicate semantic_key: {key}")
        seen.add(key)
        if not isinstance(col.get("header"),str) or not col["header"].strip(): errors.append(f"columns[{i}].header is required")
        if col.get("key") != key: errors.append(f"columns[{i}].key must match semantic_key")
        if not isinstance(col.get("required"), bool): errors.append(f"columns[{i}].required must be boolean")
        if not isinstance(col.get("aliases"), list) or any(not isinstance(alias, str) for alias in col.get("aliases", [])): errors.append(f"columns[{i}].aliases must be a string array")
        binding=col.get("ir_binding")
        if not isinstance(binding,dict): errors.append(f"columns[{i}].ir_binding must be an object"); continue
        unknown_binding_fields=sorted(set(binding)-BINDING_FIELDS)
        if unknown_binding_fields: errors.append(f"columns[{i}].ir_binding contains undeclared fields: "+", ".join(unknown_binding_fields))
        sources=binding.get("sources",[])
        values=binding.get("value_by_row_scope")
        constant="constant" in binding
        if not sources and not values and not constant: errors.append(f"columns[{i}].ir_binding must declare a source, row-scope value, or constant")
        allowed_paths=STEP_ROW_PATHS if profile.get("layout")=="step_rows" else WIDE_PATHS
        if sum(bool(x) for x in (sources,values,constant)) > 1 and not (sources and values):
            errors.append(f"columns[{i}] binding modes are mutually exclusive")
        if sources and not isinstance(sources,list): errors.append(f"columns[{i}].sources must be an array")
        source_scopes=set()
        for j,src in enumerate(sources if isinstance(sources,list) else [],1):
            if not isinstance(src,dict): errors.append(f"columns[{i}].sources[{j}] must be an object"); continue
            prefix=f"columns[{i}].sources[{j}]"
            unknown_source_fields=sorted(set(src)-SOURCE_FIELDS)
            if unknown_source_fields: errors.append(f"{prefix} contains undeclared fields: "+", ".join(unknown_source_fields))
            scope=src.get("row_scope")
            allowed_scopes={"precondition","step"} if profile.get("layout")=="step_rows" else {"case"}
            if scope not in allowed_scopes: errors.append(f"{prefix}.row_scope is incompatible with {profile.get('layout')} layout")
            if scope in source_scopes: errors.append(f"columns[{i}] has duplicate source row_scope {scope}")
            source_scopes.add(scope)
            path=src.get("path")
            if not isinstance(path,str) or path not in allowed_paths: errors.append(f"{prefix}.path is not supported for {profile.get('layout')} layout")
            if profile.get("layout")=="step_rows" and scope=="precondition" and path in {"cases[].步骤[].动作","cases[].步骤[].预期"}: errors.append(f"{prefix}.path is incompatible with precondition row_scope")
            if profile.get("layout")=="step_rows" and scope=="step" and path in {"cases[].用例编号","cases[].用例标题","cases[].优先级","cases[].用例类型","cases[].前置条件"}: errors.append(f"{prefix}.path is incompatible with step row_scope")
            if src.get("join","none") not in JOIN_MODES: errors.append(f"{prefix}.join is invalid")
            if src.get("alignment") is not None and src.get("alignment") != "by_index": errors.append(f"{prefix}.alignment is invalid")
            if src.get("alignment") == "by_index" and (profile.get("layout") != "wide" or not isinstance(src.get("pair_group"), str) or not src["pair_group"].strip()): errors.append(f"{prefix} by_index alignment requires wide layout and pair_group")
            if src.get("pair_group") is not None and src.get("alignment")!="by_index": errors.append(f"{prefix}.pair_group requires alignment=by_index")
            policy=src.get("on_empty","error")
            if policy not in EMPTY_POLICIES: errors.append(f"{prefix}.on_empty is invalid")
            if policy=="literal" and "empty_value" not in src: errors.append(f"{prefix} literal on_empty requires empty_value")
            if policy!="literal" and "empty_value" in src: errors.append(f"{prefix}.empty_value is only allowed with on_empty=literal")
        if values is not None:
            if not isinstance(values,dict) or not values: errors.append(f"columns[{i}].value_by_row_scope must be a non-empty object")
            else:
                allowed_scopes={"precondition","step"} if profile.get("layout")=="step_rows" else {"case"}
                for scope in values:
                    if scope not in allowed_scopes: errors.append(f"columns[{i}].value_by_row_scope has scope incompatible with {profile.get('layout')} layout: {scope}")
                    if scope in source_scopes: errors.append(f"columns[{i}] source and value both define {scope}")
        if constant and (sources or values): errors.append(f"columns[{i}].constant conflicts with other bindings")
    row_rules=profile.get("row_rules")
    if not isinstance(row_rules,dict) or row_rules.get("schema_version")!=1 or not isinstance(row_rules.get("rules"),list):
        errors.append("row_rules must use schema_version 1 and a rules array")
    else:
        unknown_rule_fields=sorted(set(row_rules)-{"schema_version","rules"})
        if unknown_rule_fields: errors.append("row_rules contains undeclared fields: "+", ".join(unknown_rule_fields))
        ids=set()
        allowed={"row_count","cells_blank","cell_equals","paired_values","sheet_count","sheet_name","no_blank_rows"}
        for i,rule in enumerate(row_rules["rules"],1):
            prefix=f"row_rules.rules[{i}]"
            if not isinstance(rule,dict):
                errors.append(f"{prefix} must be an object"); continue
            rid=rule.get("id")
            if not isinstance(rid,str) or not re.fullmatch(r"[a-z0-9][a-z0-9._-]{0,63}",rid or ""):
                errors.append(f"{prefix}.id must match the rule ID pattern")
            elif rid in ids:
                errors.append(f"{prefix}.id must be unique")
            else:
                ids.add(rid)
            kind=rule.get("type")
            if kind not in allowed:
                errors.append(f"{prefix}.type is unsupported"); continue
            scope=rule.get("scope")
            expected_scope={"row_count":"per_case","cells_blank":"per_row","cell_equals":"per_row","paired_values":"per_case","sheet_count":"workbook","sheet_name":"sheet","no_blank_rows":"sheet"}[kind]
            if scope!=expected_scope: errors.append(f"{prefix}.scope must be {expected_scope}")
            if set(rule)-{"id","type","scope","when","params","on_failure"}: errors.append(f"{prefix} contains undeclared fields")
            if rule.get("on_failure","error") not in {"error","warning"}: errors.append(f"{prefix}.on_failure must be error or warning")
            params=rule.get("params")
            if not isinstance(params,dict): errors.append(f"{prefix}.params must be an object"); continue
            when=rule.get("when")
            if when is not None and (not isinstance(when,dict) or set(when)-{"layout","row_scope"}):
                errors.append(f"{prefix}.when contains invalid fields")
            elif isinstance(when,dict):
                if not when: errors.append(f"{prefix}.when must not be empty")
                if when.get("layout") not in (None,profile.get("layout")): errors.append(f"{prefix}.when.layout conflicts with profile layout")
                if when.get("row_scope") not in (None,*ROW_SCOPES): errors.append(f"{prefix}.when.row_scope is invalid")
            if kind in {"row_count","cells_blank","cell_equals"} and (not isinstance(when,dict) or when.get("row_scope") not in ROW_SCOPES):
                errors.append(f"{prefix}.when.row_scope is required")
            elif kind in {"row_count","cells_blank","cell_equals"}:
                row_scope=when.get("row_scope")
                if profile.get("layout")=="step_rows" and row_scope not in {"precondition","step"}:
                    errors.append(f"{prefix}.when.row_scope is incompatible with step_rows layout")
                if profile.get("layout")=="wide" and row_scope!="case":
                    errors.append(f"{prefix}.when.row_scope is incompatible with wide layout")
                if row_scope=="case" and when.get("layout")!="wide":
                    errors.append(f"{prefix}.when.row_scope=case requires layout=wide")
            if kind=="row_count":
                if isinstance(when,dict) and when.get("row_scope")!="step" and set(params)=={"equals_ir_path"}:
                    errors.append(f"{prefix}.params.equals_ir_path requires row_scope=step")
                if set(params)=={"equals"}:
                    if isinstance(params["equals"],bool) or not isinstance(params["equals"],int) or params["equals"]<0: errors.append(f"{prefix}.params.equals must be a non-negative integer")
                elif set(params)=={"equals_ir_path"}:
                    if params["equals_ir_path"]!="cases[].步骤.length": errors.append(f"{prefix}.params.equals_ir_path is unsupported")
                else: errors.append(f"{prefix}.params must contain exactly equals or equals_ir_path")
            elif kind=="cells_blank":
                keys=params.get("column_keys")
                if (set(params)!={"column_keys"} or not isinstance(keys,list) or not keys
                    or any(not isinstance(key,str) or key not in SEMANTIC_KEYS for key in keys)
                    or len(keys)!=len(set(keys))):
                    errors.append(f"{prefix}.params.column_keys must be a non-empty unique semantic-key array")
            elif kind=="cell_equals":
                key=params.get("column_key"); value=params.get("equals")
                if set(params)!={"column_key","equals"} or not isinstance(key,str) or key not in SEMANTIC_KEYS or not isinstance(value,(str,int,float,bool)) or value is None:
                    errors.append(f"{prefix}.params requires a semantic column_key and scalar equals value")
            elif kind=="paired_values":
                required={"left_column_key","left_ir_path","right_column_key","right_ir_path","pair_group","alignment","require_equal_length"}
                if set(params)!=required or params.get("left_column_key")!="content" or params.get("left_ir_path")!="cases[].步骤[].动作" or params.get("right_column_key")!="expected" or params.get("right_ir_path")!="cases[].步骤[].预期" or not isinstance(params.get("pair_group"),str) or not params["pair_group"].strip() or params.get("alignment")!="by_index" or params.get("require_equal_length") is not True:
                    errors.append(f"{prefix}.params does not match the supported paired_values contract")
            elif kind=="sheet_count":
                value=params.get("equals")
                if set(params)!={"equals"} or isinstance(value,bool) or not isinstance(value,int) or value<1: errors.append(f"{prefix}.params.equals must be a positive integer")
            elif kind=="sheet_name":
                if set(params)!={"equals"} or not isinstance(params.get("equals"),str) or not params["equals"].strip(): errors.append(f"{prefix}.params.equals must be a non-empty string")
            elif kind=="no_blank_rows":
                if set(params)!={"enabled"} or not isinstance(params.get("enabled"),bool): errors.append(f"{prefix}.params.enabled must be boolean")
    return errors

def _lookup_path(case: dict, path: str, step_index: int | None):
    parts=path.removeprefix("cases[].").split(".")
    current: Any=case
    for part in parts:
        if part=="步骤[]":
            if step_index is None: return current
            steps=current if isinstance(current,list) else []
            current=steps[step_index] if step_index < len(steps) else None
        else:
            if isinstance(current,dict): current=current.get(part)
            else: return None
    return current

def _serialize(value: Any, join: str, on_empty: str, empty_value: Any=None):
    empty=value is None or value=="" or value==[]
    if empty:
        if on_empty=="blank": return ""
        if on_empty=="literal": return str(empty_value)
        raise ValueError("required template source is empty")
    values=value if isinstance(value,list) else [value]
    if any(v is None or v=="" for v in values): raise ValueError("array contains empty element")
    if join=="none":
        if len(values)!=1: raise ValueError("join=none requires exactly one value")
        return str(values[0])
    if join=="nonewline": return "".join(str(v) for v in values)
    if len(values)==1: return str(values[0])
    return "\n".join(f"{i}. {v}" for i,v in enumerate(values,1))

def _step_row_source_values(case: dict, path: str, context: dict) -> list:
    if path == "cases[].用例编号": return [case.get("id", "")]
    if path == "cases[].用例标题": return [case.get("title", "")]
    if path == "cases[].优先级": return [case.get("priority", "")]
    if path == "cases[].用例类型": return [case.get("case_type", "")]
    if path == "cases[].前置条件": return list(case.get("preconditions") or [])
    if path == "cases[].步骤[].动作":
        index = context.get("step_index")
        steps = case.get("steps") or []
        return [steps[index].get("step", "")] if index is not None and index < len(steps) else []
    if path == "cases[].步骤[].预期":
        index = context.get("step_index")
        steps = case.get("steps") or []
        return [steps[index].get("expected", "")] if index is not None and index < len(steps) else []
    raise ValueError(f"unsupported step_rows Profile IR path: {path!r}")


def _step_row_profile_value(case: dict, column: dict, context: dict, precondition_cell: Callable[[Any], str]):
    binding = column.get("ir_binding") or {}
    if "constant" in binding:
        return binding["constant"]
    scope = context["row_scope"]
    source = next((item for item in binding.get("sources", []) if item.get("row_scope") == scope), None)
    if source is None:
        values = binding.get("value_by_row_scope") or {}
        if scope in values:
            return values[scope]
        raise ValueError(f"Profile column {column.get('semantic_key')} has no binding for {scope}")
    values = _step_row_source_values(case, source.get("path"), context)
    if any(value in (None, "") for value in values):
        raise ValueError(f"Profile source contains an empty array item: {column.get('semantic_key')}")
    if not values:
        policy = source.get("on_empty", "error")
        if policy == "error":
            raise ValueError(f"Profile required value is empty: {column.get('semantic_key')}")
        if policy == "literal":
            return str(source.get("empty_value", ""))
        return ""
    if source.get("path") == "cases[].前置条件":
        return precondition_cell(values)
    join = source.get("join", "none")
    if join == "none":
        if len(values) != 1:
            raise ValueError(f"Profile join=none requires exactly one value: {column.get('semantic_key')}")
        return str(values[0])
    if join == "nonewline":
        return "".join(str(value) for value in values)
    if join == "numbered_newline":
        values = [str(value) for value in values]
        return values[0] if len(values) == 1 else "\n".join(f"{i}. {value}" for i, value in enumerate(values, 1))
    raise ValueError(f"unsupported Profile join: {join}")


def render_step_rows(cases: list[dict], precondition_cell: Callable[[Any],str], profile: dict | None=None) -> tuple[list[list[str]],list[dict]]:
    """Render each step_rows cell from its Profile IR binding and row context."""
    profile = profile or default_profile()
    if profile.get("layout") != "step_rows":
        raise ValueError("render_step_rows requires a step_rows Profile")
    rows=[]; contexts=[]
    for case_index,case in enumerate(cases):
        row_context = {"case_index": case_index, "row_scope": "precondition", "row_index": len(rows)}
        contexts.append(row_context)
        rows.append([_step_row_profile_value(case, column, row_context, precondition_cell) for column in profile["columns"]])
        steps=case.get("steps") or [{"step":"","expected":"","result":"NOT RUN"}]
        for step_index,_item in enumerate(steps):
            row_context = {"case_index": case_index, "step_index": step_index, "row_scope": "step", "row_index": len(rows)}
            contexts.append(row_context)
            rows.append([_step_row_profile_value(case, column, row_context, precondition_cell) for column in profile["columns"]])
    return rows,contexts

def validate_row_rules(profile: dict, cases: list[dict], rows: list[list[str]], contexts: list[dict], degraded_notes: list[str] | None=None) -> list[str]:
    """Execute Profile row assertions in stable rule-ID order; warnings are disclosed."""
    errors=[]
    columns={col["semantic_key"]:i for i,col in enumerate(profile.get("columns",[]))}
    rules=sorted((profile.get("row_rules") or {}).get("rules",[]),key=lambda item:item.get("id",""))
    warnings=degraded_notes if degraded_notes is not None else []
    for rule in rules:
        kind=rule.get("type"); params=rule.get("params") or {}; when=rule.get("when") or {}
        scope=when.get("row_scope")
        failures=[]
        if kind=="row_count":
            for case_index,case in enumerate(cases):
                actual=sum(1 for ctx in contexts if ctx["case_index"]==case_index and (scope is None or ctx["row_scope"]==scope))
                expected=len(case.get("steps") or []) if params.get("equals_ir_path")=="cases[].步骤.length" else params.get("equals")
                if expected is not None and actual!=expected:
                    failures.append(f"case {case_index+1}: row count {actual} != {expected}")
        elif kind=="cells_blank":
            for ctx in contexts:
                if scope is not None and ctx["row_scope"]!=scope: continue
                row=rows[ctx["row_index"]]
                for key in params.get("column_keys",[]):
                    if key not in columns: failures.append(f"unknown column key {key}")
                    elif row[columns[key]] not in (None,""): failures.append(f"{key} must be blank for {ctx['row_scope']} row")
        elif kind=="cell_equals":
            key=params.get("column_key")
            if key not in columns:
                failures.append(f"unknown column key {key}")
            else:
                for ctx in contexts:
                    if scope is not None and ctx["row_scope"]!=scope: continue
                    actual=rows[ctx["row_index"]][columns[key]]
                    if actual!=str(params.get("equals")):
                        failures.append(f"{key} must equal {params.get('equals')!r} for {ctx['row_scope']} row")
        elif kind=="paired_values":
            for index,case in enumerate(cases):
                steps=case.get("steps") or []
                left=[item.get("step") for item in steps]
                right=[item.get("expected") for item in steps]
                if params.get("require_equal_length") and len(left)!=len(right):
                    failures.append(f"paired arrays have different lengths for case {index+1}")
                if params.get("require_equal_length") and any(value in (None,"") for value in left+right):
                    failures.append(f"paired arrays contain empty values for case {index+1}")
        elif kind=="sheet_count":
            if params.get("equals")!=1: failures.append("workbook must contain exactly one sheet")
        elif kind=="sheet_name":
            if params.get("equals")!=profile.get("sheet_name"): failures.append("sheet name assertion conflicts with profile")
        elif kind=="no_blank_rows" and params.get("enabled") is True:
            if any(not any(value not in (None,"") for value in row) for row in rows):
                failures.append("blank rows are not allowed")
        if failures:
            message=f"{rule.get('id','<unknown>')}: "+"; ".join(failures)
            if rule.get("on_failure","error")=="warning": warnings.append(message)
            else: errors.append(message)
    return errors

def profile_from_headers(fields: list[str], aliases: dict | None=None, *, profile_id: str="customer.upload") -> dict:
    """Create a deterministic wide Profile from a supported one-row customer header."""
    aliases=aliases or {}
    normalized={
        "用例编号":"case_id","用例标题":"title","优先级":"priority","用例类型":"case_type",
        "测试步骤":"content","用例内容":"content","操作步骤":"content","步骤":"content",
        "预期结果":"expected","期望结果":"expected","执行结果":"execution_result","备注":"remarks",
        "前提条件":"custom_001","所属模块":"custom_002",
    }
    columns=[]; seen={}
    path_by_key={
        "case_id":"cases[].id","title":"cases[].title","priority":"cases[].priority",
        "case_type":"cases[].case_type","content":"cases[].steps[].step",
        "expected":"cases[].steps[].expected","execution_result":"cases[].steps[].result",
        "remarks":"cases[].remarks","custom_001":"cases[].preconditions","custom_002":"cases[].module",
    }
    for index,raw in enumerate(fields,1):
        header=str(raw).strip().lstrip("\ufeff")
        canonical=aliases.get(header,header)
        key=normalized.get(canonical)
        if key is None:
            custom_index = index
            key = f"custom_{custom_index:03d}"
            while key in path_by_key or key in seen:
                custom_index += 1
                key = f"custom_{custom_index:03d}"
        if key in seen: 
            # Preserve the duplicate in the profile so validation can reject ambiguity.
            pass
        seen[key]=index
        if key == "remarks":
            binding={"value_by_row_scope":{"case":""}}
        elif key.startswith("custom_") and key not in path_by_key:
            binding={"value_by_row_scope":{"case":""}}
        else:
            path=path_by_key.get(key)
            join="numbered_newline" if key in {"content","expected","execution_result","custom_001"} else "none"
            policy="literal" if key=="custom_001" else ("blank" if key=="remarks" else "error")
            src={"row_scope":"case","path":path,"join":join,"on_empty":policy}
            if key in {"content","expected","execution_result"}:
                src["alignment"]="by_index"; src["pair_group"]="steps"
            if key=="custom_001": src["empty_value"]="无"
            binding={"sources":[src]}
        columns.append({"semantic_key":key,"header":header,"ir_binding":binding})
    profile={
        "template_schema_version":1,"profile_id":profile_id,"profile_version":"1.0.0",
        "layout":"wide","sheet_name":"测试用例","columns":columns,
        "row_rules":{"schema_version":1,"rules":[
            {"id":"customer.case.count","type":"row_count","scope":"per_case","when":{"layout":"wide","row_scope":"case"},"params":{"equals":1},"on_failure":"error"},
            {"id":"customer.steps.expected.pair","type":"paired_values","scope":"per_case","params":{"left_column_key":"content","left_ir_path":"cases[].步骤[].动作","right_column_key":"expected","right_ir_path":"cases[].步骤[].预期","pair_group":"steps","alignment":"by_index","require_equal_length":True},"on_failure":"error"},
            {"id":"customer.workbook.sheet.count","type":"sheet_count","scope":"workbook","params":{"equals":1},"on_failure":"error"},
            {"id":"customer.sheet.name","type":"sheet_name","scope":"sheet","params":{"equals":"测试用例"},"on_failure":"error"}
        ]}
    }
    return _with_schema_fields(profile)

def validate_default_profile() -> list[str]:
    return validate_profile(default_profile())

def create_snapshot(profile: dict) -> dict:
    errors=validate_profile(profile)
    if errors: raise ValueError("; ".join(errors))
    payload=json.loads(json.dumps(profile,ensure_ascii=False))
    return {
        "snapshot_schema_version": 1,
        "template_schema_version": profile["template_schema_version"],
        "profile_id": profile["profile_id"],
        "profile_version": profile["profile_version"],
        "profile_payload": payload,
        "source": profile["source"],
        "layout": profile["layout"],
        "content_fingerprint": content_fingerprint(payload),
    }

def validate_snapshot(snapshot: Any, profile: dict | None=None) -> list[str]:
    errors=[]
    if not isinstance(snapshot,dict): return ["template_snapshot must be an object"]
    if snapshot.get("snapshot_schema_version")!=1: errors.append("template_snapshot.snapshot_schema_version must be integer 1")
    if snapshot.get("template_schema_version")!=TEMPLATE_SCHEMA_VERSION: errors.append("template_snapshot.template_schema_version is incompatible")
    for key in ("profile_id","profile_version","source","layout"):
        if not isinstance(snapshot.get(key),str) or not snapshot[key].strip(): errors.append(f"template_snapshot.{key} is required")
    payload=snapshot.get("profile_payload")
    if not isinstance(payload,dict): errors.append("template_snapshot.profile_payload must be an object")
    else:
        errors.extend(validate_profile(payload))
        if snapshot.get("profile_id")!=payload.get("profile_id"): errors.append("template_snapshot.profile_id does not match profile_payload")
        if snapshot.get("profile_version")!=payload.get("profile_version"): errors.append("template_snapshot.profile_version does not match profile_payload")
        if snapshot.get("template_schema_version")!=payload.get("template_schema_version"): errors.append("template_snapshot schema version does not match profile_payload")
        if snapshot.get("source")!=payload.get("source"): errors.append("template_snapshot.source does not match profile_payload")
        if snapshot.get("layout")!=payload.get("layout"): errors.append("template_snapshot.layout does not match profile_payload")
    fp=snapshot.get("content_fingerprint")
    if not isinstance(fp,str) or not re.fullmatch(r"sha256:[0-9a-f]{64}",fp): errors.append("template_snapshot.content_fingerprint must be sha256 hex")
    elif isinstance(payload,dict) and fp!=content_fingerprint(payload): errors.append("template_snapshot.content_fingerprint is stale")
    if profile is not None:
        errors.extend(validate_profile(profile))
        if not errors and canonical_json(payload)!=canonical_json(profile): errors.append("template_snapshot profile payload does not match active profile")
    return errors

def template_intake_report(profile: dict, snapshot: dict, selection_mode: str, *, inherited_snapshot: dict | None=None, degraded_notes: list | None=None) -> dict:
    """Build the auditable template selection/mapping record for each delivery."""
    columns = profile.get("columns", [])
    columns_map = []
    unmapped = []
    for column in columns:
        key = column.get("semantic_key")
        binding = column.get("ir_binding") or {}
        binding_mode = "sources" if binding.get("sources") else ("constant" if "constant" in binding else ("custom_unmapped" if isinstance(key, str) and key.startswith("custom_") else ("value_by_row_scope" if binding.get("value_by_row_scope") else "unmapped")))
        columns_map.append({
            "header": column.get("header"),
            "key": key,
            "required": bool(column.get("required")),
            "binding_mode": binding_mode,
        })
        if binding_mode == "custom_unmapped":
            unmapped.append({"header": column.get("header"), "key": key})
    inherited_from = None
    if isinstance(inherited_snapshot, dict):
        inherited_from = {
            "profile_id": inherited_snapshot.get("profile_id"),
            "profile_version": inherited_snapshot.get("profile_version"),
            "content_fingerprint": inherited_snapshot.get("content_fingerprint"),
        }
    return {
        "profile_id": profile.get("id"),
        "profile_version": profile.get("version"),
        "template_schema_version": profile.get("template_schema_version"),
        "source": profile.get("source"),
        "layout": profile.get("layout"),
        "selection_mode": selection_mode,
        "content_fingerprint": snapshot.get("content_fingerprint"),
        "columns_map": columns_map,
        "unmapped_columns": unmapped,
        "degraded_notes": list(degraded_notes or []),
        "inherited_from": inherited_from,
    }


# rule_id: TEMPLATE_PROFILE_IMPLEMENTATION

# rule_id: TEMPLATE_ROW_RULES_IMPLEMENTATION
# rule_id: TEMPLATE_SNAPSHOT_IMPLEMENTATION
