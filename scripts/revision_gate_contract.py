"""Stable case identity and unified quality-gate contract (stdlib only)."""
from __future__ import annotations

from design_validation import DesignValidationError, issue

IDENTITY_MARKER = 1
GATE_LEVELS = {"ERROR", "WARNING", "ADVISORY", "SCOPE_BLOCKED"}
WARNING_DISPOSITIONS = {"resolved", "accepted", "deferred"}


def validate_revision_identity(data):
    """Validate immutable case UIDs and the current visible-ID mapping when enabled."""
    meta = data.get("meta") or {}
    if not isinstance(meta, dict):
        raise DesignValidationError([issue("shape", "meta", "必须是对象")])
    marker = meta.get("revision_contract")
    errors = []
    if marker is None:
        return
    if type(marker) is not int or marker != IDENTITY_MARKER:
        raise DesignValidationError([issue("revision_contract", "meta.revision_contract",
                                           "只支持整数 1")])
    revision_mode = meta.get("revision_mode")
    if not isinstance(revision_mode, str) or revision_mode not in {"initial", "incremental"}:
        raise DesignValidationError([issue("revision_mode_required", "meta.revision_mode",
                                           "启用 revision_contract 时必须显式声明 initial 或 incremental")])
    cases = data.get("cases", [])
    seen_uid, seen_case_id = set(), set()
    expected = []
    for index, case in enumerate(cases, 1):
        uid = case.get("case_uid")
        case_id = case.get("用例编号", case.get("case_id", case.get("Case ID")))
        loc = f"cases[{index}]"
        if not isinstance(uid, str) or not uid.strip():
            errors.append(issue("case_uid_required", loc + ".case_uid",
                                "启用 revision_contract 后每条用例必须有稳定且不可变的 case_uid"))
            continue
        uid = uid.strip()
        case_id = case_id.strip() if isinstance(case_id, str) else ""
        if not case_id:
            errors.append(issue("case_identity_id", loc, "用例编号必须为非空文本"))
        if uid in seen_uid:
            errors.append(issue("case_uid_duplicate", loc + ".case_uid", f"重复 case_uid：{uid}"))
        if case_id and case_id in seen_case_id:
            errors.append(issue("case_identity_duplicate", loc, f"重复当前用例编号：{case_id}"))
        seen_uid.add(uid)
        if case_id:
            seen_case_id.add(case_id)
            expected.append((uid, case_id))
    mapping = meta.get("case_identity")
    if not isinstance(mapping, list):
        errors.append(issue("case_identity_required", "meta.case_identity",
                            "须提供 case_uid 到当前用例编号的映射数组"))
    else:
        actual, mapped_ids = set(), set()
        for index, item in enumerate(mapping, 1):
            loc = f"meta.case_identity[{index}]"
            if not isinstance(item, dict):
                errors.append(issue("case_identity_shape", loc, "映射项必须是对象"))
                continue
            uid, case_id = item.get("case_uid"), item.get("case_id")
            previous = item.get("previous_case_ids")
            if not isinstance(uid, str) or not uid.strip() or not isinstance(case_id, str) or not case_id.strip():
                errors.append(issue("case_identity_shape", loc, "case_uid 与 case_id 必须为非空文本"))
                continue
            if not isinstance(previous, list) or any(not isinstance(v, str) or not v.strip() for v in previous):
                errors.append(issue("case_identity_history", loc + ".previous_case_ids",
                                    "previous_case_ids 必须是字符串数组"))
            pair = (uid.strip(), case_id.strip())
            if pair in actual or case_id.strip() in mapped_ids:
                errors.append(issue("case_identity_duplicate", loc, "映射重复或多个 UID 指向同一当前编号"))
            actual.add(pair)
            mapped_ids.add(case_id.strip())
        if actual != set(expected):
            errors.append(issue("case_identity_mismatch", "meta.case_identity",
                                "映射必须与 cases 中每条用例的 case_uid/当前编号一一对应"))
    if errors:
        raise DesignValidationError(errors)


def validate_gate_contract(data):
    """ERROR blocks export; WARNING needs a disposition; ADVISORY never blocks.
    SCOPE_BLOCKED records a local hold and never blocks independent scopes.
    """
    meta = data.get("meta") or {}
    if not isinstance(meta, dict):
        raise DesignValidationError([issue("shape", "meta", "必须是对象")])
    if "task_gate" not in meta:
        raise DesignValidationError([issue("task_gate_required", "meta.task_gate", "每次新设计/修订必须明确声明 PASS / PARTIAL_PASS / BLOCKED；不得省略门禁结论")])
    if "gate_findings" not in meta:
        raise DesignValidationError([issue("gate_findings_required", "meta.gate_findings", "必须显式提供门禁记录数组；无问题时填写 []")])
    findings = meta.get("gate_findings")
    if not isinstance(findings, list):
        raise DesignValidationError([issue("gate_findings_shape", "meta.gate_findings",
                                           "必须是数组")])
    errors, seen = [], set()
    for index, item in enumerate(findings, 1):
        loc = f"meta.gate_findings[{index}]"
        if not isinstance(item, dict):
            errors.append(issue("gate_finding_shape", loc, "门禁记录必须是对象"))
            continue
        level, finding_id = item.get("level"), item.get("id")
        if not isinstance(level, str) or level not in GATE_LEVELS:
            errors.append(issue("gate_level", loc + ".level",
                                "仅支持 ERROR / WARNING / ADVISORY / SCOPE_BLOCKED"))
            continue
        if not isinstance(finding_id, str) or not finding_id.strip():
            errors.append(issue("gate_finding_id", loc + ".id", "门禁 ID 必须为非空文本"))
        elif finding_id in seen:
            errors.append(issue("gate_finding_id", loc + ".id", "门禁 ID 必须唯一"))
        else:
            seen.add(finding_id)
        if level == "ERROR":
            errors.append(issue("gate_error", loc, "ERROR 为导出阻断项，修复后再导出"))
        elif level == "WARNING":
            disposition = item.get("disposition")
            if (not isinstance(disposition, str) or disposition not in WARNING_DISPOSITIONS
                    or not isinstance(item.get("rationale"), str) or not item["rationale"].strip()):
                errors.append(issue("gate_warning_disposition", loc,
                                    "WARNING 必须给出 resolved/accepted/deferred 处置及理由"))
        elif level == "SCOPE_BLOCKED":
            scopes = item.get("scope_ids")
            if not isinstance(scopes, list) or not scopes or any(not isinstance(v, str) or not v.strip() for v in scopes):
                errors.append(issue("gate_scope_required", loc + ".scope_ids",
                                    "范围级阻断必须列出非空 scope_ids；不得升级为全局阻断"))
            if not isinstance(item.get("rationale"), str) or not item["rationale"].strip():
                errors.append(issue("gate_scope_rationale", loc + ".rationale",
                                    "范围级阻断必须说明原因"))
    task_gate = meta.get("task_gate")
    if task_gate is not None and (not isinstance(task_gate, str) or task_gate not in {"PASS", "PARTIAL_PASS", "BLOCKED"}):
        errors.append(issue("task_gate", "meta.task_gate", "仅支持 PASS / PARTIAL_PASS / BLOCKED"))
    independent = meta.get("independent_scope_ids", [])
    if not isinstance(independent, list) or any(not isinstance(v, str) or not v.strip() for v in independent):
        errors.append(issue("independent_scope_ids", "meta.independent_scope_ids", "必须是非空字符串数组"))
        independent = []
    local_blocks = [x for x in findings if isinstance(x, dict) and x.get("level") == "SCOPE_BLOCKED"]
    if task_gate == "BLOCKED" and (data.get("cases") or independent):
        errors.append(issue("task_gate_scope", "meta.task_gate",
                            "任务级 BLOCKED 时不得存在可交付用例或独立可推进范围"))
    if task_gate == "PARTIAL_PASS" and (not local_blocks or not independent):
        errors.append(issue("task_gate_partial", "meta.task_gate",
                            "PARTIAL_PASS 必须同时声明范围级阻断和 independent_scope_ids"))
    if task_gate == "PASS" and local_blocks:
        errors.append(issue("task_gate_pass", "meta.task_gate",
                            "存在 SCOPE_BLOCKED 时不能标记整体 PASS"))
    if local_blocks:
        blocked_ids = {scope for finding in local_blocks for scope in finding.get("scope_ids", []) if isinstance(scope, str)}
        independent_ids = set(independent)
        overlap = blocked_ids & independent_ids
        if overlap:
            errors.append(issue("scope_partition_overlap", "meta.independent_scope_ids",
                                "阻断范围与独立可交付范围不能重叠：" + ", ".join(sorted(overlap))))
        allowed_ids = blocked_ids | independent_ids
        for index, case in enumerate(data.get("cases", []), 1):
            scopes = case.get("_scope_ids") if isinstance(case, dict) else None
            loc = f"cases[{index}]._scope_ids"
            if not isinstance(scopes, list) or not scopes or any(not isinstance(v, str) or not v.strip() for v in scopes):
                errors.append(issue("case_scope_required", loc,
                                    "存在局部阻断时，每条内部用例必须显式声明 _scope_ids；无法归属的用例不得导出"))
                continue
            case_scopes = set(scopes)
            if not case_scopes <= allowed_ids:
                errors.append(issue("undeclared_case_scope", loc,
                                    "用例范围必须全部属于阻断范围或 independent_scope_ids；未知范围不得导出"))
    # Explicit dependency edges extend a local block through business flows.
    # A dependent case is held if any prerequisite case/scope is held.
    cases = [x for x in data.get("cases", []) if isinstance(x, dict)]
    uid_to_case = {x.get("case_uid"): x for x in cases if isinstance(x.get("case_uid"), str)}
    for index, case in enumerate(cases, 1):
        deps = case.get("_depends_on_case_uids", [])
        scope_deps = case.get("_depends_on_scope_ids", [])
        if not isinstance(deps, list) or any(not isinstance(v, str) or not v.strip() for v in deps):
            errors.append(issue("case_dependency_shape", f"cases[{index}]._depends_on_case_uids",
                                "必须是稳定 case_uid 字符串数组"))
            continue
        if not isinstance(scope_deps, list) or any(not isinstance(v, str) or not v.strip() for v in scope_deps):
            errors.append(issue("case_dependency_scope_shape", f"cases[{index}]._depends_on_scope_ids",
                                "必须是 scope ID 字符串数组"))
            continue
        if case.get("case_uid") in deps:
            errors.append(issue("case_dependency_self", f"cases[{index}]._depends_on_case_uids",
                                "用例不能依赖自身"))
        if local_blocks:
            declared_scopes = blocked_ids | independent_ids
            unknown_scope_deps = [v for v in scope_deps if v not in declared_scopes]
            if unknown_scope_deps:
                errors.append(issue("case_dependency_scope_unknown",
                                    f"cases[{index}]._depends_on_scope_ids",
                                    "依赖范围未在门禁分区中声明：" + ", ".join(unknown_scope_deps)))
        missing = [v for v in deps if v not in uid_to_case]
        if missing:
            errors.append(issue("case_dependency_unknown", f"cases[{index}]._depends_on_case_uids",
                                "依赖 UID 不存在：" + ", ".join(missing)))
    if errors:
        raise DesignValidationError(errors)


def blocked_case_uids(data):
    """Return the transitive closure of cases affected by blocked scopes."""
    meta = data.get("meta") or {}
    blocked_scopes = {
        scope for finding in meta.get("gate_findings", [])
        if isinstance(finding, dict) and finding.get("level") == "SCOPE_BLOCKED"
        for scope in finding.get("scope_ids", []) if isinstance(scope, str)
    }
    cases = [x for x in data.get("cases", []) if isinstance(x, dict)]
    blocked = set()
    for case in cases:
        scopes = case.get("_scope_ids", [])
        scope_deps = case.get("_depends_on_scope_ids", [])
        if (isinstance(scopes, list) and set(scopes) & blocked_scopes) or (
            isinstance(scope_deps, list) and set(scope_deps) & blocked_scopes
        ):
            uid = case.get("case_uid")
            if isinstance(uid, str):
                blocked.add(uid)
    changed = True
    while changed:
        changed = False
        for case in cases:
            uid = case.get("case_uid")
            deps = case.get("_depends_on_case_uids", [])
            if isinstance(uid, str) and uid not in blocked and isinstance(deps, list) and set(deps) & blocked:
                blocked.add(uid)
                changed = True
    return blocked


def is_exportable_case(data, case):
    """Exclude direct and transitive business dependencies of blocked scopes."""
    meta = data.get("meta") or {}
    has_blocks = any(isinstance(x, dict) and x.get("level") == "SCOPE_BLOCKED"
                     for x in meta.get("gate_findings", []))
    if not has_blocks:
        return True
    uid = case.get("case_uid") if isinstance(case, dict) else None
    if isinstance(uid, str) and uid in blocked_case_uids(data):
        return False
    # Preserve direct-scope compatibility for historical records without UIDs.
    # A case declaring dependency edges must have a stable UID to resolve closure.
    if isinstance(case, dict) and (
        case.get("_depends_on_case_uids") or case.get("_depends_on_scope_ids")
    ) and not isinstance(uid, str):
        return False
    scopes = case.get("_scope_ids") if isinstance(case, dict) else None
    blocked_scopes = {
        scope for finding in meta.get("gate_findings", [])
        if isinstance(finding, dict) and finding.get("level") == "SCOPE_BLOCKED"
        for scope in finding.get("scope_ids", []) if isinstance(scope, str)
    }
    return isinstance(scopes, list) and bool(scopes) and not (set(scopes) & blocked_scopes)

# rule_id: REVISION_GATE_IMPLEMENTATION
