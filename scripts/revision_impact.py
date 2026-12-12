#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Compute requirement-change impact and synchronize safe reference indexes.

The tool never invents coverage evidence or edits case content. It rebuilds
TMP-to-case links and the UID/current-ID map, then reports stale coverage
evidence for an Agent/human to re-evaluate against the source.
"""
from __future__ import annotations

import argparse
import copy
import json
import os
import sys
from pathlib import Path


def values(value):
    if isinstance(value, list):
        return [str(v).strip() for v in value if isinstance(v, str) and v.strip()]
    if isinstance(value, str):
        import re
        return [v for v in re.split(r"[、,，;；/\s]+", value.strip()) if v]
    return []


def pick(record, *keys):
    for key in keys:
        if key in record:
            return record[key]
    return None


def rid(row):
    return pick(row, "需求编号", "id", "requirement_id", "REQ")


def tid(row):
    return pick(row, "要点编号", "id", "tmp_id", "编号")


def cid(row):
    return pick(row, "用例编号", "case_id", "Case ID")


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def req_tmp_links(data):
    links = {}
    for tmp in data.get("tmps", []):
        if not isinstance(tmp, dict):
            continue
        key = tid(tmp)
        if isinstance(key, str):
            links.setdefault(key, set()).update(values(pick(tmp, "关联需求", "requirement_id", "关联需求ID")))
    for req in data.get("requirements", []):
        if not isinstance(req, dict):
            continue
        key = rid(req)
        if isinstance(key, str):
            for tmp_id in values(pick(req, "关联TMP", "tmp_ids")):
                links.setdefault(tmp_id, set()).add(key)
    return links


def case_tmp_links(case):
    return set(values(pick(case, "_testpoints", "_testpoint", "关联测试点")))


def impact(before, after):
    old_req = {rid(x): x for x in before.get("requirements", []) if isinstance(x, dict) and isinstance(rid(x), str)}
    new_req = {rid(x): x for x in after.get("requirements", []) if isinstance(x, dict) and isinstance(rid(x), str)}
    added = sorted(set(new_req) - set(old_req))
    removed = sorted(set(old_req) - set(new_req))
    changed = sorted(k for k in set(old_req) & set(new_req) if canonical(old_req[k]) != canonical(new_req[k]))
    changed_req = set(added + removed + changed)

    old_tmp = {tid(x): x for x in before.get("tmps", []) if isinstance(x, dict) and isinstance(tid(x), str)}
    new_tmp = {tid(x): x for x in after.get("tmps", []) if isinstance(x, dict) and isinstance(tid(x), str)}
    tmp_added = sorted(set(new_tmp) - set(old_tmp))
    tmp_removed = sorted(set(old_tmp) - set(new_tmp))
    tmp_changed = sorted(k for k in set(old_tmp) & set(new_tmp) if canonical(old_tmp[k]) != canonical(new_tmp[k]))
    changed_tmp_ids = set(tmp_added + tmp_removed + tmp_changed)
    old_links, new_links = req_tmp_links(before), req_tmp_links(after)
    all_links = {t: old_links.get(t, set()) | new_links.get(t, set()) for t in set(old_links) | set(new_links)}
    affected_tmps = {t for t, reqs in all_links.items() if reqs & changed_req} | changed_tmp_ids
    old_tmp_cases = {t: set() for t in old_links}
    new_tmp_cases = {t: set() for t in new_links}
    for case in before.get("cases", []):
        if isinstance(case, dict):
            for t in case_tmp_links(case):
                old_tmp_cases.setdefault(t, set()).add(cid(case))
    for case in after.get("cases", []):
        if isinstance(case, dict):
            for t in case_tmp_links(case):
                new_tmp_cases.setdefault(t, set()).add(cid(case))
    affected_cases = set()
    for t in affected_tmps:
        affected_cases.update(old_tmp_cases.get(t, set()))
        affected_cases.update(new_tmp_cases.get(t, set()))
    for case in before.get("cases", []) + after.get("cases", []):
        if isinstance(case, dict) and pick(case, "_order_requirement_id", "_requirement_id", "requirement_id") in changed_req:
            affected_cases.add(cid(case))

    old_by_uid = {c.get("case_uid"): c for c in before.get("cases", []) if isinstance(c, dict) and c.get("case_uid")}
    new_by_uid = {c.get("case_uid"): c for c in after.get("cases", []) if isinstance(c, dict) and c.get("case_uid")}
    affected_uids = {case.get("case_uid") for case in before.get("cases", []) + after.get("cases", [])
                     if isinstance(case, dict) and case.get("case_uid") and cid(case) in affected_cases}
    changed_uids = set()
    for uid in set(old_by_uid) | set(new_by_uid):
        if uid not in old_by_uid or uid not in new_by_uid or canonical(old_by_uid[uid]) != canonical(new_by_uid[uid]):
            changed_uids.add(uid)
    changed_case_ids = {cid(row) for uid in changed_uids for row in (old_by_uid.get(uid), new_by_uid.get(uid)) if isinstance(row, dict)}
    affected_cases.update(changed_case_ids)

    # Regression impact follows downstream business dependencies, not only
    # direct TMP/REQ links. A changed prerequisite invalidates dependent cases.
    dependency_seeds = set(affected_uids) | set(changed_uids)
    dependency_affected_uids = set()
    changed = True
    while changed:
        changed = False
        for case in after.get("cases", []):
            if not isinstance(case, dict):
                continue
            uid = case.get("case_uid")
            deps = case.get("_depends_on_case_uids", [])
            if (isinstance(uid, str) and uid not in dependency_seeds
                    and uid not in dependency_affected_uids
                    and isinstance(deps, list)
                    and set(deps) & (dependency_seeds | dependency_affected_uids)):
                dependency_affected_uids.add(uid)
                changed = True
    for uid in dependency_affected_uids:
        current_case = new_by_uid.get(uid)
        if isinstance(current_case, dict) and isinstance(cid(current_case), str):
            affected_cases.add(cid(current_case))
    stale_evidence = []
    scope_to_req = {}
    for source in (before, after):
        for req in source.get("requirements", []):
            if isinstance(req, dict) and isinstance(rid(req), str):
                for scope in req.get("coverage_scopes", []) if isinstance(req.get("coverage_scopes"), list) else []:
                    if isinstance(scope, dict) and isinstance(scope.get("id"), str):
                        scope_to_req[scope["id"]] = rid(req)
    affected_coverage_cells = []
    valid_case_ids = {cid(c) for c in after.get("cases", []) if isinstance(c, dict)}
    for n, cell in enumerate(after.get("coverage_cells", []), 1):
        if not isinstance(cell, dict):
            continue
        evidence_rows = cell.get("evidence", []) if isinstance(cell.get("evidence"), list) else []
        if scope_to_req.get(cell.get("scope_id")) in changed_req or any(
                isinstance(row, dict) and row.get("case_id") in affected_cases for row in evidence_rows):
            affected_coverage_cells.append(n)
        for evidence in cell.get("evidence", []) if isinstance(cell.get("evidence"), list) else []:
            if isinstance(evidence, dict) and evidence.get("case_id") not in valid_case_ids:
                stale_evidence.append({"coverage_cell_index": n, "case_id": evidence.get("case_id")})
    return {
        "requirement_changes": {"added": added, "changed": changed, "removed": removed},
        "affected_requirement_ids": sorted(changed_req),
        "tmp_changes": {"added": tmp_added, "changed": tmp_changed, "removed": tmp_removed},
        "affected_tmp_ids": sorted(affected_tmps),
        "affected_case_ids": sorted(v for v in affected_cases if isinstance(v, str)),
        "changed_case_uids": sorted(changed_uids),
        "dependency_affected_case_uids": sorted(dependency_affected_uids),
        "affected_coverage_cell_indexes": affected_coverage_cells,
        "stale_coverage_evidence": stale_evidence,
        "unaffected_case_uids": sorted(uid for uid in set(old_by_uid) & set(new_by_uid)
                                       if uid not in changed_uids and uid not in affected_uids
                                       and uid not in dependency_affected_uids),
    }


def synchronize(data, before=None):
    result = copy.deepcopy(data)
    cases = result.get("cases", [])
    case_ids_by_tmp = {}
    identity = []
    previous_by_uid = {}
    meta = result.setdefault("meta", {})
    for item in meta.get("case_identity", []) if isinstance(meta.get("case_identity"), list) else []:
        if isinstance(item, dict) and isinstance(item.get("case_uid"), str):
            previous_by_uid[item["case_uid"]] = item
    errors = []
    for index, case in enumerate(cases, 1):
        if not isinstance(case, dict):
            errors.append(f"cases[{index}] must be an object")
            continue
        uid, case_id = case.get("case_uid"), cid(case)
        if not isinstance(uid, str) or not uid.strip() or not isinstance(case_id, str) or not case_id.strip():
            errors.append(f"cases[{index}] requires case_uid and current case ID")
            continue
        old = previous_by_uid.get(uid, {})
        history = list(old.get("previous_case_ids", []))
        old_id = old.get("case_id")
        if isinstance(old_id, str) and old_id and old_id != case_id and old_id not in history:
            history.append(old_id)
        identity.append({"case_uid": uid, "case_id": case_id, "previous_case_ids": history})
        for tmp_id in case_tmp_links(case):
            case_ids_by_tmp.setdefault(tmp_id, []).append(case_id)
    tmp_ids = set()
    for tmp in result.get("tmps", []):
        if not isinstance(tmp, dict):
            continue
        key = tid(tmp)
        if isinstance(key, str):
            if key in tmp_ids:
                errors.append(f"duplicate TMP ID: {key}")
            tmp_ids.add(key)
            tmp["关联用例"] = sorted(set(case_ids_by_tmp.get(key, [])))
    if meta.get("revision_contract") == 1:
        meta["case_identity"] = identity
    if before is not None:
        meta["revision_mode"] = "incremental"

    # Resolve coverage evidence by immutable UID before changing visible case IDs.
    # If an old ID has been reused by another UID, fail closed rather than guessing.
    if before is not None:
        old_id_to_uid = {}
        for old_case in before.get("cases", []):
            if not isinstance(old_case, dict):
                continue
            old_uid, old_id = old_case.get("case_uid"), cid(old_case)
            if isinstance(old_uid, str) and isinstance(old_id, str):
                if old_id in old_id_to_uid and old_id_to_uid[old_id] != old_uid:
                    errors.append(f"duplicate previous case ID: {old_id}")
                old_id_to_uid[old_id] = old_uid
        new_by_uid = {
            case.get("case_uid"): case for case in cases
            if isinstance(case, dict) and isinstance(case.get("case_uid"), str)
        }
        new_id_to_uid = {
            cid(case): case.get("case_uid") for case in cases
            if isinstance(case, dict) and isinstance(cid(case), str)
        }

        # Combination-model rows are also case-ID references and must follow UID identity.
        for tmp_index, tmp in enumerate(result.get("tmps", []), 1):
            if not isinstance(tmp, dict):
                continue
            model = pick(tmp, "组合模型", "combination_model")
            if not isinstance(model, dict) or not isinstance(model.get("用例组合"), list):
                continue
            for row_index, row in enumerate(model["用例组合"], 1):
                if not isinstance(row, dict):
                    continue
                reference_id = row.get("用例编号")
                uid = row.get("case_uid") if isinstance(row.get("case_uid"), str) else old_id_to_uid.get(reference_id)
                if uid is None:
                    if reference_id in new_id_to_uid:
                        row["case_uid"] = new_id_to_uid[reference_id]
                    continue
                current_case = new_by_uid.get(uid)
                if current_case is None:
                    errors.append(f"tmps[{tmp_index}].组合模型.用例组合[{row_index}] references removed UID {uid}")
                    continue
                current_id = cid(current_case)
                reused_uid = new_id_to_uid.get(reference_id)
                if reused_uid is not None and reused_uid != uid and reference_id != current_id:
                    errors.append(f"ambiguous reused case ID in combination model: {reference_id}")
                    continue
                row["用例编号"] = current_id
                row["case_uid"] = uid

        for cell_index, cell in enumerate(result.get("coverage_cells", []), 1):
            if not isinstance(cell, dict):
                continue
            evidence_rows = cell.get("evidence", [])
            if not isinstance(evidence_rows, list):
                continue
            for evidence_index, evidence in enumerate(evidence_rows, 1):
                if not isinstance(evidence, dict):
                    continue
                evidence_id = evidence.get("case_id")
                evidence_uid = evidence.get("case_uid")
                uid = evidence_uid if isinstance(evidence_uid, str) else old_id_to_uid.get(evidence_id)
                if uid is None:
                    if evidence_id in new_id_to_uid:
                        evidence["case_uid"] = new_id_to_uid[evidence_id]
                    continue
                current_case = new_by_uid.get(uid)
                if current_case is None:
                    continue
                current_id = cid(current_case)
                if not isinstance(current_id, str) or not current_id.strip():
                    errors.append(f"coverage_cells[{cell_index}].evidence[{evidence_index}] has no current case ID for UID {uid}")
                    continue
                reused_uid = new_id_to_uid.get(evidence_id)
                if reused_uid is not None and reused_uid != uid and evidence_id != current_id:
                    errors.append(f"ambiguous reused case ID in coverage evidence: {evidence_id}")
                    continue
                evidence["case_id"] = current_id
                evidence["case_uid"] = uid

    dangling = sorted(set(case_ids_by_tmp) - tmp_ids)
    if dangling:
        errors.append("cases reference unknown TMP IDs: " + ", ".join(dangling))
    return result, errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--before", required=True)
    parser.add_argument("--after", required=True)
    parser.add_argument("--output", required=True, help="new synchronized JSON path; must not exist")
    parser.add_argument("--report", required=True, help="new impact report path; must not exist")
    args = parser.parse_args()
    paths = [Path(v).resolve() for v in (args.before, args.after, args.output, args.report)]
    try:
        if len({os.path.normcase(str(p)) for p in paths}) != len(paths):
            raise ValueError("before/after/output/report paths must all differ")
        if paths[2].exists() or paths[3].exists():
            raise ValueError("output and report must not exist; refusing to overwrite")
        before = json.loads(paths[0].read_text(encoding="utf-8"))
        after = json.loads(paths[1].read_text(encoding="utf-8"))
        report = impact(before, after)
        synchronized, errors = synchronize(after, before=before)
        report["synchronization_errors"] = errors
        post_sync = impact(before, synchronized)
        report["stale_coverage_evidence"] = post_sync["stale_coverage_evidence"]
        report["affected_coverage_cell_indexes"] = sorted(set(
            report["affected_coverage_cell_indexes"] + post_sync["affected_coverage_cell_indexes"]
        ))
        report["note"] = "TMP links, UID/current-ID mapping, and coverage evidence case IDs were synchronized by immutable UID. Affected step evidence still requires semantic recheck against the revised case content."
        for path, value in ((paths[2], synchronized), (paths[3], report)):
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("x", encoding="utf-8", newline="\n") as handle:
                handle.write(json.dumps(value, ensure_ascii=False, indent=2) + "\n")
        print(json.dumps({"output": str(paths[2]), "report": str(paths[3]),
                          "affected_requirements": len(report["affected_requirement_ids"]),
                          "affected_tmps": len(report["affected_tmp_ids"]),
                          "affected_cases": len(report["affected_case_ids"]),
                          "synchronization_errors": errors}, ensure_ascii=False))
        return 2 if errors else 0
    except Exception as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

# rule_id: REVISION_IMPACT_IMPLEMENTATION
