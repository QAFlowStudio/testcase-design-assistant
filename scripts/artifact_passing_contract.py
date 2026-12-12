#!/usr/bin/env python3
"""Structural validator for immutable cross-task artifact passing edges."""
from __future__ import annotations
import re

EDGE_RULES={
 ("requirement_quality_analysis","coverage_check","new_design","requirement_perception"):("requirement_quality_report","requirement_quality_context"),
 ("requirement_quality_analysis","coverage_check","revision","requirement_perception"):("requirement_quality_report","requirement_quality_context"),
 ("requirement_review","semantic_review","new_design","requirement_perception"):("requirement_review","open_questions"),
 ("requirement_review","semantic_review","revision","requirement_perception"):("requirement_review","open_questions"),
 ("review","semantic_review","revision","req_tmp_analysis"):("review_record","review_findings"),
 ("review","semantic_review","compression","coverage_check"):("review_record","review_findings"),
 ("new_design","semantic_review","compression","coverage_check"):("cases_new_design","case_baseline"),
 ("revision","semantic_review","compression","coverage_check"):("cases_revision","case_baseline"),
 ("compression","semantic_review","export_only","structural_validation"):("cases_compression","case_baseline"),
}
ARTIFACT_KEYS={"requirement_quality_report","requirement_review","review_record","cases_new_design","cases_revision","cases_compression"}
SOURCE_KEYS={"sources","cases_input","requirement_quality_report","requirement_review","review_record","cases_new_design","cases_revision","cases_compression"}
INVALIDATION=["on_source_change","on_rule_change","on_fingerprint_mismatch"]
CONSUME_CHECK=["verify_contract_version","resolve_ref_key","verify_artifact_version","verify_rule_fingerprint","verify_fingerprint","verify_source_version"]
SHA=re.compile(r"^sha256:[0-9a-f]{64}$")
UUID=re.compile(r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[1-8][0-9a-fA-F]{3}-[89abAB][0-9a-fA-F]{3}-[0-9a-fA-F]{12}$")

def validate_artifacts_passing(routing: dict) -> list[str]:
    errors=[]
    sequence=routing.get("task_sequence",[])
    edges=routing.get("artifacts_passing")
    needs_edges=any(x in {"requirement_quality_analysis","requirement_review"} for x in sequence) and len(sequence)>1
    if edges is None:
        if needs_edges: errors.append("analysis composite task requires routing.artifacts_passing")
        return errors
    if not isinstance(edges,list):
        return ["routing.artifacts_passing must be an array"]
    run_id=routing.get("run_id")
    if not isinstance(run_id,str) or not UUID.fullmatch(run_id):
        errors.append("routing.run_id must be a UUID when artifacts_passing is present")
    seen=set()
    for i,edge in enumerate(edges,1):
        loc=f"artifacts_passing[{i}]"
        if not isinstance(edge,dict):
            errors.append(f"{loc} must be an object"); continue
        required=("from_task","from_stage","to_task","to_stage","artifact_key","consume_as","artifact_version","producer_task_id","producer_run_id","content_fingerprint","source_version","source_manifest","rule_fingerprint","invalidation","consume_check")
        for key in required:
            if key not in edge: errors.append(f"{loc}.{key} is required")
        key=(edge.get("from_task"),edge.get("from_stage"),edge.get("to_task"),edge.get("to_stage"))
        expected=EDGE_RULES.get(key)
        if expected is None:
            errors.append(f"{loc} uses an unsupported task/stage edge")
        else:
            if edge.get("artifact_key")!=expected[0]: errors.append(f"{loc}.artifact_key must be {expected[0]}")
            if edge.get("consume_as")!=expected[1]: errors.append(f"{loc}.consume_as must be {expected[1]}")
        if key in seen: errors.append(f"{loc} duplicates an artifact edge")
        seen.add(key)
        if edge.get("artifact_key") not in ARTIFACT_KEYS: errors.append(f"{loc}.artifact_key is not registered")
        if not isinstance(edge.get("producer_task_id"),str) or not edge["producer_task_id"].strip(): errors.append(f"{loc}.producer_task_id is required")
        if edge.get("producer_run_id")!=run_id: errors.append(f"{loc}.producer_run_id must match routing.run_id")
        if not isinstance(edge.get("artifact_version"),int) or isinstance(edge.get("artifact_version"),bool) or edge["artifact_version"]<1: errors.append(f"{loc}.artifact_version must be a positive integer")
        if not isinstance(edge.get("content_fingerprint"),str) or not SHA.fullmatch(edge["content_fingerprint"]): errors.append(f"{loc}.content_fingerprint must be sha256 hex")
        if not isinstance(edge.get("rule_fingerprint"),str) or not SHA.fullmatch(edge["rule_fingerprint"]): errors.append(f"{loc}.rule_fingerprint must be sha256 hex")
        if not isinstance(edge.get("source_version"),str) or not edge["source_version"].strip(): errors.append(f"{loc}.source_version is required")
        if edge.get("invalidation")!=INVALIDATION: errors.append(f"{loc}.invalidation must equal the registered invalidation sequence")
        if edge.get("consume_check")!=CONSUME_CHECK: errors.append(f"{loc}.consume_check must equal the registered six-step verification sequence")
        if isinstance(edge.get("from_task"),str) and isinstance(edge.get("to_task"),str):
            try:
                if sequence.index(edge["from_task"])>=sequence.index(edge["to_task"]): errors.append(f"{loc} must point from an earlier task to a later task")
            except ValueError: errors.append(f"{loc} tasks must both appear in task_sequence")
        manifest=edge.get("source_manifest")
        if not isinstance(manifest,list) or not manifest: errors.append(f"{loc}.source_manifest must be a non-empty array"); continue
        source_keys=[]
        for j,item in enumerate(manifest,1):
            mloc=f"{loc}.source_manifest[{j}]"
            if not isinstance(item,dict): errors.append(f"{mloc} must be an object"); continue
            sk=item.get("source_key"); source_keys.append(sk)
            if sk not in SOURCE_KEYS: errors.append(f"{mloc}.source_key is not registered")
            kind=item.get("source_kind")
            if kind not in {"external_source","run_snapshot","produced_artifact"}: errors.append(f"{mloc}.source_kind is invalid")
            if not isinstance(item.get("source_version"),str) or not item["source_version"].strip(): errors.append(f"{mloc}.source_version is required")
            if not isinstance(item.get("source_fingerprint"),str) or not SHA.fullmatch(item["source_fingerprint"]): errors.append(f"{mloc}.source_fingerprint must be sha256 hex")
            if sk=="sources" and kind!="external_source": errors.append(f"{mloc} sources must use external_source")
            elif sk=="cases_input":
                if kind!="run_snapshot": errors.append(f"{mloc} cases_input must use run_snapshot")
                if item.get("producer_run_id")!=run_id: errors.append(f"{mloc}.producer_run_id must match routing.run_id")
            elif sk in ARTIFACT_KEYS:
                if kind!="produced_artifact": errors.append(f"{mloc} produced artifact must use produced_artifact")
                ref=item.get("source_edge_ref")
                if not isinstance(ref,dict): errors.append(f"{mloc}.source_edge_ref is required")
                elif ref.get("artifact_key")!=sk: errors.append(f"{mloc}.source_edge_ref.artifact_key must match source_key")
        if source_keys!=sorted(source_keys) or len(source_keys)!=len(set(source_keys)): errors.append(f"{loc}.source_manifest must be sorted by unique source_key")
    # Verify produced-artifact references resolve to a declared upstream edge.
    for i,edge in enumerate(edges,1):
        if not isinstance(edge,dict) or not isinstance(edge.get("source_manifest"),list): continue
        for j,item in enumerate(edge["source_manifest"],1):
            if not isinstance(item,dict) or item.get("source_kind")!="produced_artifact": continue
            ref=item.get("source_edge_ref")
            loc=f"artifacts_passing[{i}].source_manifest[{j}].source_edge_ref"
            if not isinstance(ref,dict):
                continue
            ref_fields=("artifact_key","producer_run_id","from_task","from_stage","to_task","to_stage")
            for field in ref_fields:
                if not isinstance(ref.get(field),str) or not ref[field].strip(): errors.append(f"{loc}.{field} is required")
            if ref.get("artifact_key")!=item.get("source_key"): errors.append(f"{loc}.artifact_key must match source_key")
            if ref.get("producer_run_id")!=run_id: errors.append(f"{loc}.producer_run_id must match routing.run_id")
            if ref.get("to_task")!=edge.get("from_task"): errors.append(f"{loc}.to_task must match the current producer task")
            upstream=next((candidate for candidate in edges if isinstance(candidate,dict) and
                all(candidate.get(k)==ref.get(k) for k in ("artifact_key","producer_run_id","from_task","from_stage","to_task","to_stage"))),None)
            if upstream is None: errors.append(f"{loc} does not resolve to a declared upstream edge")
            elif item.get("source_version")!=upstream.get("source_version"): errors.append(f"{loc} source_version does not match upstream edge")
    return errors

# rule_id: ARTIFACT_PASSING_IMPLEMENTATION
