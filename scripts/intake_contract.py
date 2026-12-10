#!/usr/bin/env python3
"""Validate intake_report.json and its links to cases.json (stdlib only)."""
from __future__ import annotations
import argparse, json
from pathlib import Path

DECISIONS={"PASS","PARTIAL_PASS","BLOCKED"}
TESTABILITY={"TESTABLE","PARTIALLY_TESTABLE","NOT_TESTABLE"}
KNOWLEDGE={"KNOWN","UNKNOWN","CONFLICT","NOT_APPLICABLE"}
ROUTING_TASKS={"new_design","revision","review","compression","tmp_only","export_only"}
ROUTING_MODES={"fast","standard","deep","not_applicable"}
ROUTING_LEVELS={"required","compact","conditional","skipped"}

def _items(value,label,errors):
    if not isinstance(value,list):
        errors.append(f"{label} must be an array"); return []
    for i,item in enumerate(value,1):
        if not isinstance(item,dict): errors.append(f"{label}[{i}] must be an object")
    return [x for x in value if isinstance(x,dict)]

def validate_routing(routing):
    """Validate adaptive routing; legacy intake reports may omit this extension."""
    errors=[]
    if not isinstance(routing,dict): return ["routing must be an object"]
    if routing.get("contract_version")!=1 or isinstance(routing.get("contract_version"),bool): errors.append("routing.contract_version must be integer 1")
    if not isinstance(routing.get("task_type"),str) or routing.get("task_type") not in ROUTING_TASKS: errors.append("routing.task_type is invalid")
    sequence=routing.get("task_sequence",[routing.get("task_type")])
    if not isinstance(sequence,list) or not sequence or any(not isinstance(x,str) or x not in ROUTING_TASKS for x in sequence):
        errors.append("routing.task_sequence must be a non-empty array of valid task types")
        sequence=[routing.get("task_type")] if isinstance(routing.get("task_type"),str) else []
    if isinstance(routing.get("task_type"),str) and routing.get("task_type") in ROUTING_TASKS and routing.get("task_type") not in sequence:
        errors.append("routing.task_type must be included in task_sequence")
    design_tasks={"new_design","revision","tmp_only"}
    has_design=any(x in design_tasks for x in sequence)
    assessment=routing.get("assessment")
    if not isinstance(assessment,dict): errors.append("routing.assessment must be an object")
    else:
        enums={"scope":{"small","medium","large","unknown"},"complexity":{"low","medium","high","unknown"},"input_quality":{"high","medium","low","unknown"},"risk":{"low","medium","high","unknown"},"confidence":{"high","medium","low"}}
        for key,allowed in enums.items():
            if not isinstance(assessment.get(key),str) or assessment.get(key) not in allowed: errors.append(f"routing.assessment.{key} is invalid")
        if not isinstance(assessment.get("signals"),list) or any(not isinstance(x,str) for x in assessment.get("signals",[])): errors.append("routing.assessment.signals must be an array of strings")
    route=routing.get("route")
    if not isinstance(route,dict): errors.append("routing.route must be an object")
    else:
        if not isinstance(route.get("base_mode"),str) or route.get("base_mode") not in ROUTING_MODES: errors.append("routing.route.base_mode is invalid")
        if not isinstance(route.get("risk_overlay"),str) or route.get("risk_overlay") not in {"none","risk_enhanced"}: errors.append("routing.route.risk_overlay is invalid")
        if not isinstance(route.get("rationale"),list) or not route.get("rationale") or any(not isinstance(x,str) or not x.strip() for x in route.get("rationale",[])): errors.append("routing.route.rationale must be a non-empty array of strings")
        if isinstance(assessment,dict):
            safe={"scope":"small","complexity":"low","input_quality":"high","risk":"low","confidence":"high"}
            if route.get("base_mode")=="fast" and any(assessment.get(k)!=v for k,v in safe.items()): errors.append("fast route requires small scope, low complexity/risk, high input quality and confidence")
            signals={x for x in assessment.get("signals",[]) if isinstance(x,str)} if isinstance(assessment.get("signals"),list) else set()
            fast_blockers={"critical_rule_missing","source_conflict","unresolved_conflict","complex_cross_module_dependency","interacting_state_rules","complex_rule_branches","risk_unknown_requires_review"}
            if route.get("base_mode")=="fast" and signals & fast_blockers: errors.append("fast route is prohibited by unresolved critical, interacting-rule or cross-module signals")
            deep_triggers={"interacting_state_rules","complex_rule_branches","temporal_concurrency_dependency","complex_cross_module_dependency"}
            if (assessment.get("complexity")=="high" or signals & deep_triggers) and route.get("base_mode")!="deep": errors.append("high complexity or explicit deep trigger requires deep mode")
            if has_design and isinstance(assessment.get("risk"),str) and assessment.get("risk") in {"high","unknown"} and route.get("risk_overlay")!="risk_enhanced": errors.append("high or unknown risk requires risk_enhanced overlay")
            if "high_risk_behavior_found" in signals and route.get("risk_overlay")!="risk_enhanced": errors.append("high-risk behavior signal requires risk_enhanced overlay")
            if route.get("base_mode")=="fast" and route.get("risk_overlay")=="risk_enhanced": errors.append("fast mode cannot be combined with risk_enhanced overlay")
            scopes=route.get("risk_scopes",[])
            if route.get("risk_overlay")=="risk_enhanced":
                if not isinstance(scopes,list) or not scopes or any(not isinstance(x,str) or not x.strip() for x in scopes): errors.append("risk_enhanced requires non-empty route.risk_scopes")
            elif scopes not in ([],None):
                errors.append("route.risk_scopes must be empty when risk_overlay is none")
    plan=routing.get("execution_plan")
    keys={"requirement_perception","business_testability","req_tmp_analysis","functional_cases","e2e_cases","risk_analysis","coverage_check","semantic_review"}
    if not isinstance(plan,dict): errors.append("routing.execution_plan must be an object")
    else:
        if set(plan)!=keys: errors.append("routing.execution_plan must contain exactly the defined stages")
        for key in keys-{"semantic_review"}:
            if not isinstance(plan.get(key),str) or plan.get(key) not in ROUTING_LEVELS: errors.append(f"routing.execution_plan.{key} is invalid")
        if not isinstance(plan.get("semantic_review"),str) or plan.get("semantic_review") not in {"standard","deep"}: errors.append("routing.execution_plan.semantic_review must be standard or deep")
        if isinstance(route,dict) and route.get("base_mode")=="deep":
            if plan.get("semantic_review")!="deep": errors.append("deep mode requires deep semantic review")
            for key in ("requirement_perception","req_tmp_analysis"):
                if plan.get(key)!="required": errors.append(f"deep mode requires {key}=required")
        if isinstance(route,dict) and route.get("base_mode")=="standard":
            for key in ("requirement_perception","req_tmp_analysis"):
                if plan.get(key) not in {"required","compact"}: errors.append(f"standard mode cannot skip {key}")
        if isinstance(route,dict) and route.get("risk_overlay")=="risk_enhanced":
            if plan.get("risk_analysis")!="required": errors.append("risk_enhanced overlay requires risk_analysis")
            if plan.get("semantic_review")!="deep": errors.append("risk_enhanced overlay requires deep semantic review on the reinforced scope")
        if has_design and isinstance(assessment,dict) and isinstance(assessment.get("risk"),str) and assessment.get("risk") in {"high","unknown"} and plan.get("risk_analysis")!="required": errors.append("high or unknown risk requires risk_analysis")
        if not has_design:
            if isinstance(route,dict) and route.get("base_mode")!="not_applicable": errors.append("non-design task sequence requires base_mode=not_applicable")
        elif isinstance(route,dict) and route.get("base_mode")=="not_applicable":
            errors.append("design task sequence requires fast, standard or deep base_mode")
        task=routing.get("task_type") if isinstance(routing.get("task_type"),str) else None
        if task in {"new_design","revision"}:
            for key in ("business_testability","functional_cases","coverage_check"):
                if plan.get(key)!="required": errors.append(f"routing.execution_plan.{key} must remain required for {task}")
            if plan.get("requirement_perception")=="skipped" or plan.get("req_tmp_analysis")=="skipped": errors.append("requirement perception and REQ/TMP analysis cannot be skipped for design tasks")
        elif task=="tmp_only":
            for key in ("business_testability","coverage_check"):
                if plan.get(key)!="required": errors.append(f"routing.execution_plan.{key} must remain required for tmp_only")
            if plan.get("functional_cases")!="skipped": errors.append("tmp_only must skip functional case generation")
        elif task in {"review","compression"}:
            if plan.get("coverage_check")!="required": errors.append(f"routing.execution_plan.coverage_check must remain required for {task}")
            if task=="review" and plan.get("functional_cases")!="skipped": errors.append("review must not generate functional cases")
        elif task=="export_only":
            for key in ("business_testability","functional_cases"):
                if plan.get(key) not in {"skipped","conditional"}: errors.append(f"export_only must not rerun {key}")
    expected={"preserve_traceability":True,"allow_assumption":False,"partial_blocking":True}
    constraints=routing.get("constraints")
    if not isinstance(constraints,dict) or any(constraints.get(k)!=v for k,v in expected.items()): errors.append("routing.constraints must preserve traceability, prohibit assumptions and enable partial blocking")
    triggers=routing.get("escalation_triggers")
    if not isinstance(triggers,list) or not triggers or any(not isinstance(x,str) or not x.strip() for x in triggers): errors.append("routing.escalation_triggers must be a non-empty array of strings")
    if "history" not in routing: errors.append("routing.history is required for auditable escalation")
    history=routing.get("history")
    if not isinstance(history,list): errors.append("routing.history must be an array")
    else:
        for i,item in enumerate(history,1):
            if not isinstance(item,dict): errors.append(f"routing.history[{i}] must be an object"); continue
            for key in ("from_mode","to_mode","reason"):
                if not isinstance(item.get(key),str) or not item[key].strip(): errors.append(f"routing.history[{i}].{key} is required")
            for key in ("affected_scopes","recomputed_stages"):
                if not isinstance(item.get(key),list) or any(not isinstance(x,str) or not x.strip() for x in item.get(key,[])): errors.append(f"routing.history[{i}].{key} must be an array of strings")
            overlay_keys=("from_overlay","to_overlay","overlay_reason")
            if any(key in item for key in overlay_keys):
                if item.get("from_overlay") not in {"none","risk_enhanced"} or item.get("to_overlay") not in {"none","risk_enhanced"} or not isinstance(item.get("overlay_reason"),str) or not item["overlay_reason"].strip():
                    errors.append(f"routing.history[{i}] overlay transition requires valid from_overlay, to_overlay and overlay_reason")
    usage=routing.get("usage")
    if not isinstance(usage,dict): errors.append("routing.usage must be an object")
    else:
        for key in ("input_tokens","output_tokens","tool_calls","elapsed_seconds","rework_rounds"):
            value=usage.get(key)
            if value is not None and (not isinstance(value,(int,float)) or isinstance(value,bool) or value<0): errors.append(f"routing.usage.{key} must be a non-negative number or null")
    return errors

def validate_intake(report,cases=None,require_routing=False):
    errors=[]
    if require_routing and (not isinstance(report,dict) or "routing" not in report): errors.append("new design intake requires routing")
    if not isinstance(report,dict): return ["intake report must be a JSON object"]
    if report.get("contract_version")!=1 or isinstance(report.get("contract_version"),bool): errors.append("contract_version must be integer 1")
    if "routing" in report: errors.extend(validate_routing(report.get("routing")))
    decision=report.get("decision")
    if not isinstance(decision,str) or decision not in DECISIONS: errors.append("decision must be PASS, PARTIAL_PASS or BLOCKED")
    sources=_items(report.get("sources"),"sources",errors)
    for i,x in enumerate(sources,1):
        if not any(isinstance(x.get(k),str) and x[k].strip() for k in ("name","path","uri","source")): errors.append(f"sources[{i}] needs name/path/uri/source")
    check=report.get("source_check")
    if not isinstance(check,dict): errors.append("source_check must be an object")
    else:
        if not isinstance(check.get("status"),str) or check.get("status") not in {"PASS","PARTIAL","BLOCKED"}: errors.append("source_check.status must be PASS, PARTIAL or BLOCKED")
        if not isinstance(check.get("unreadable_sections",[]),list): errors.append("source_check.unreadable_sections must be an array")
    baseline=report.get("baseline")
    if not isinstance(baseline,dict): errors.append("baseline must be an object")
    else:
        for k in ("scope","excluded_scope"):
            if k in baseline and not isinstance(baseline[k],list): errors.append(f"baseline.{k} must be an array")
    perception=report.get("perception")
    if not isinstance(perception,dict): errors.append("perception must be an object")
    else:
        for k in ("business_objects","actors","flows","rules","states","dependencies","changes"):
            if k in perception and not isinstance(perception[k],list): errors.append(f"perception.{k} must be an array")
    testability=_items(report.get("testability"),"testability",errors); test_ids=set()
    for i,x in enumerate(testability,1):
        rid=x.get("requirement_id"); state=x.get("status")
        if not isinstance(rid,str) or not rid.strip(): errors.append(f"testability[{i}].requirement_id must be non-empty")
        elif rid in test_ids: errors.append(f"duplicate testability requirement_id: {rid}")
        else: test_ids.add(rid)
        if not isinstance(state,str) or state not in TESTABILITY: errors.append(f"testability[{i}].status is invalid")
        for k in ("preconditions","inputs_and_actions","expected_outcome","observable_evidence"):
            if not isinstance(x.get(k),str) or x.get(k) not in KNOWLEDGE: errors.append(f"testability[{i}].{k} must be a knowledge status")
        if state=="NOT_TESTABLE" and not (isinstance(x.get("blocked_reason"),str) and x["blocked_reason"].strip()):
            errors.append(f"testability[{i}] NOT_TESTABLE requires blocked_reason")
    blocked=_items(report.get("blocked_scopes"),"blocked_scopes",errors); blocked_ids=set()
    for i,x in enumerate(blocked,1):
        sid=x.get("scope_id")
        if not isinstance(sid,str) or not sid.strip(): errors.append(f"blocked_scopes[{i}].scope_id must be non-empty")
        elif sid in blocked_ids: errors.append(f"duplicate blocked scope: {sid}")
        else: blocked_ids.add(sid)
        for k in ("reason","status"):
            if not isinstance(x.get(k),str) or not x[k].strip(): errors.append(f"blocked_scopes[{i}].{k} must be non-empty")
        if x.get("status")!="BLOCKED": errors.append(f"blocked_scopes[{i}].status must be BLOCKED")
        for k in ("blocked_by","dependencies"):
            if k in x and not isinstance(x[k],list): errors.append(f"blocked_scopes[{i}].{k} must be an array")
    _items(report.get("open_questions"),"open_questions",errors)
    if decision=="PASS" and blocked: errors.append("PASS cannot contain blocked_scopes")
    if decision=="PARTIAL_PASS":
        if not blocked: errors.append("PARTIAL_PASS requires blocked_scopes")
        if not any(x.get("status") in {"TESTABLE","PARTIALLY_TESTABLE"} for x in testability): errors.append("PARTIAL_PASS requires an independently designable requirement")
    if decision=="BLOCKED" and any(x.get("status") in {"TESTABLE","PARTIALLY_TESTABLE"} for x in testability): errors.append("BLOCKED cannot contain an independently designable requirement")
    if cases is not None:
        if not isinstance(cases,dict): errors.append("cases data must be a JSON object")
        else:
            reqs=_items(cases.get("requirements"),"cases.requirements",errors)
            req_ids={x.get("需求编号") for x in reqs if isinstance(x.get("需求编号"),str)}
            for rid in test_ids-req_ids: errors.append(f"testability references unknown requirement: {rid}")
            blocked_reqs={x.get("scope_id") for x in blocked if isinstance(x.get("scope_id"),str) and x["scope_id"].startswith("REQ-")}
            for rid in blocked_reqs-req_ids: errors.append(f"blocked scope references unknown requirement: {rid}")
            tmps=_items(cases.get("tmps"),"cases.tmps",errors); tmp_ids={x.get("要点编号") for x in tmps if isinstance(x.get("要点编号"),str)}
            for i,tmp in enumerate(tmps,1):
                links=tmp.get("关联需求",[])
                if not isinstance(links,list): errors.append(f"cases.tmps[{i}].关联需求 must be an array"); continue
                for rid in links:
                    if rid not in req_ids: errors.append(f"TMP references unknown requirement: {rid}")
                    if rid in blocked_reqs: errors.append(f"TMP {tmp.get('要点编号')} references blocked requirement {rid}")
            for i,case in enumerate(_items(cases.get("cases"),"cases.cases",errors),1):
                links=case.get("_testpoints",[])
                if not isinstance(links,list): errors.append(f"cases.cases[{i}]._testpoints must be an array"); continue
                for tid in links:
                    if tid not in tmp_ids: errors.append(f"case {case.get('用例编号')} references unknown TMP: {tid}")
    return errors

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("--input",required=True); p.add_argument("--cases"); p.add_argument("--require-routing",action="store_true",help="require adaptive routing for new-design intake reports"); a=p.parse_args()
    try:
        report=json.loads(Path(a.input).read_text(encoding="utf-8")); cases=json.loads(Path(a.cases).read_text(encoding="utf-8")) if a.cases else None
    except (OSError,UnicodeDecodeError,json.JSONDecodeError) as exc:
        print(json.dumps({"ok":False,"errors":[f"cannot_read_input: {exc}"]},ensure_ascii=False,indent=2)); return 1
    errors=validate_intake(report,cases,require_routing=a.require_routing); print(json.dumps({"ok":not errors,"errors":errors},ensure_ascii=False,indent=2)); return 0 if not errors else 1
if __name__=="__main__": raise SystemExit(main())
