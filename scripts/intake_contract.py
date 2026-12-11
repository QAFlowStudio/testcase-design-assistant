#!/usr/bin/env python3
"""Validate intake, routing, scope execution and cross-artifact consistency (stdlib only)."""
from __future__ import annotations
import argparse, json
from pathlib import Path

DECISIONS={"PASS","PARTIAL_PASS","BLOCKED"}
TESTABILITY={"TESTABLE","PARTIALLY_TESTABLE","NOT_TESTABLE"}
KNOWLEDGE={"KNOWN","UNKNOWN","CONFLICT","NOT_APPLICABLE"}
# A dimension recorded as NOT_APPLICABLE is a resolved judgement ("this dimension does not
# apply to the behaviour"), not a knowledge gap; only UNKNOWN/CONFLICT are unresolved.
RESOLVED_KNOWLEDGE=("KNOWN","NOT_APPLICABLE")
UNRESOLVED_KNOWLEDGE=("UNKNOWN","CONFLICT")
ROUTING_TASKS={"new_design","revision","review","compression","tmp_only","export_only","requirement_quality_analysis","requirement_review"}
ANALYSIS_TASKS={"requirement_quality_analysis","requirement_review"}
ROUTING_MODES={"fast","standard","deep","not_applicable"}
ROUTING_LEVELS={"required","compact","conditional","skipped"}
DESIGN_TASKS={"new_design","revision","tmp_only"}
DEEP_TRIGGERS={"interacting_state_rules","complex_rule_branches","temporal_concurrency_dependency","complex_cross_module_dependency"}
RISK_TRIGGERS={"high_risk_behavior_found","high_consequence_behavior","irreversible_operation","difficult_recovery","critical_money_permission_data"}
FAST_BLOCKERS={"critical_rule_missing","source_conflict","unresolved_conflict","complex_cross_module_dependency","interacting_state_rules","complex_rule_branches","risk_unknown_requires_review"}|RISK_TRIGGERS
STAGE_KEYS={"requirement_perception","business_testability","req_tmp_analysis","functional_cases","e2e_cases","risk_analysis","coverage_check","semantic_review"}
MODE_RANK={"fast":1,"standard":2,"deep":3}

def _items(value,label,errors):
    if not isinstance(value,list):
        errors.append(f"{label} must be an array"); return []
    for i,item in enumerate(value,1):
        if not isinstance(item,dict): errors.append(f"{label}[{i}] must be an object")
    return [x for x in value if isinstance(x,dict)]

def _valid_nonempty_strings(value):
    return isinstance(value,list) and bool(value) and all(isinstance(x,str) and x.strip() for x in value)

def _sequence_errors(sequence,task):
    errors=[]
    if len(sequence)!=len(set(sequence)): errors.append("routing.task_sequence cannot contain duplicate stages")
    analysis=[x for x in sequence if x in ANALYSIS_TASKS]
    design=[x for x in sequence if x in {"new_design","revision","tmp_only"}]
    if len(analysis)>1: errors.append("task_sequence can contain at most one analysis stage")
    if analysis and sequence[0] not in ANALYSIS_TASKS: errors.append("analysis task must be the first stage")
    if analysis and len(sequence)>1 and sequence[1] not in {"new_design","revision"}: errors.append("analysis task must be followed by exactly one new_design or revision stage")
    if analysis and sequence[1:2]==["new_design"] and len(sequence)!=2: errors.append("analysis followed by new_design cannot have a suffix")
    if analysis and sequence[1:2]==["revision"] and sequence[2:] not in ([],["compression"],["compression","export_only"]): errors.append("analysis followed by revision allows only compression and optional export_only suffix")
    if len(design)>1: errors.append("task_sequence can contain at most one design-producing stage")
    if "review" in sequence and sequence[0]!="review": errors.append("review must be the first stage")
    if "review" in sequence and (analysis or "new_design" in sequence or "tmp_only" in sequence): errors.append("review cannot be combined with analysis, new_design or tmp_only")
    if "tmp_only" in sequence and len(sequence)>1: errors.append("tmp_only cannot be combined with other task stages")
    if "review" in sequence:
        if sequence not in (["review"],["review","revision"],["review","revision","compression","export_only"],["review","compression"]):
            errors.append("review composite sequence is not in the allowed grammar")
    if "new_design" in sequence and len(sequence)>1 and sequence not in (["new_design","compression"],):
        if not analysis: errors.append("new_design may only be followed by compression in a composite task")
    if "revision" in sequence and len(sequence)>1 and sequence not in (["revision","compression"],["revision","compression","export_only"],["review","revision"],["review","revision","compression","export_only"],["requirement_review","revision"],["requirement_review","revision","compression"],["requirement_review","revision","compression","export_only"],["requirement_quality_analysis","revision"],["requirement_quality_analysis","revision","compression"],["requirement_quality_analysis","revision","compression","export_only"]):
        errors.append("revision composite sequence is not in the allowed grammar")
    if "compression" in sequence and sequence[-1] not in {"compression","export_only"}: errors.append("compression must be followed only by optional export_only")
    if "export_only" in sequence and sequence[-1]!="export_only": errors.append("export_only must be the last stage")
    if sequence and sequence[0]=="export_only" and len(sequence)>1: errors.append("export_only cannot be a leading stage")
    order={"review":0,"requirement_quality_analysis":0,"requirement_review":0,"new_design":1,"revision":1,"tmp_only":1,"compression":2,"export_only":3}
    if sequence!=sorted(sequence,key=lambda x:order[x]): errors.append("task_sequence stages are out of order")
    primary=next((x for x in ("revision","new_design","tmp_only","compression","review","export_only","requirement_review","requirement_quality_analysis") if x in sequence),None)
    if primary!=task: errors.append("routing.task_type does not match the primary task for task_sequence")
    return errors

def validate_routing(routing,cases=None):
    """Validate routing as an executable contract, not merely a set of labels."""
    errors=[]
    if not isinstance(routing,dict): return ["routing must be an object"]
    if routing.get("contract_version")!=1 or isinstance(routing.get("contract_version"),bool): errors.append("routing.contract_version must be integer 1")
    task=routing.get("task_type")
    if not isinstance(task,str) or task not in ROUTING_TASKS: errors.append("routing.task_type is invalid")
    sequence=routing.get("task_sequence",[task])
    if not isinstance(sequence,list) or not sequence or any(not isinstance(x,str) or x not in ROUTING_TASKS for x in sequence):
        errors.append("routing.task_sequence must be a non-empty array of valid task types"); sequence=[task] if isinstance(task,str) else []
    if isinstance(task,str) and task in ROUTING_TASKS:
        if task not in sequence: errors.append("routing.task_type must be included in task_sequence")
        errors.extend(_sequence_errors(sequence,task))
    if len(sequence)>1:
        stage_execution=routing.get("stage_execution")
        if not isinstance(stage_execution,list) or len(stage_execution)!=len(sequence):
            errors.append("composite task_sequence requires one stage_execution entry per task in the same order")
        else:
            required_by_task={
                "new_design":{"requirement_perception","business_testability","req_tmp_analysis","functional_cases","coverage_check","semantic_review"},
                "requirement_quality_analysis":{"requirement_perception","business_testability","coverage_check"},
                "requirement_review":{"requirement_perception","business_testability","coverage_check","semantic_review"},
                "revision":{"requirement_perception","business_testability","req_tmp_analysis","functional_cases","coverage_check","semantic_review"},
                "tmp_only":{"requirement_perception","business_testability","req_tmp_analysis","coverage_check","semantic_review"},
                "review":{"coverage_check","semantic_review"},
                "compression":{"coverage_check","semantic_review"},
                "export_only":{"structural_validation","export_validation"}
            }
            skipped_by_task={
                "new_design":set(), "revision":set(),
                "tmp_only":{"functional_cases","e2e_cases"},
                "review":{"requirement_perception","business_testability","req_tmp_analysis","functional_cases","e2e_cases","risk_analysis"},
                "compression":{"requirement_perception","business_testability","req_tmp_analysis","functional_cases","e2e_cases","risk_analysis"},
                "export_only":{"requirement_perception","business_testability","req_tmp_analysis","functional_cases","e2e_cases","risk_analysis","semantic_review"},
                "requirement_quality_analysis":{"req_tmp_analysis","functional_cases","e2e_cases","risk_analysis","semantic_review"},
                "requirement_review":{"req_tmp_analysis","functional_cases","e2e_cases","risk_analysis"}
            }
            allowed_stage_names=set().union(*required_by_task.values(),*skipped_by_task.values())
            for i,(expected_task,item) in enumerate(zip(sequence,stage_execution),1):
                if not isinstance(item,dict):
                    errors.append(f"stage_execution[{i}] must be an object"); continue
                if item.get("task")!=expected_task: errors.append(f"stage_execution[{i}].task must match task_sequence order")
                required=item.get("required_stages"); skipped=item.get("skipped_stages")
                if not _valid_nonempty_strings(required) or not isinstance(skipped,list) or any(not isinstance(x,str) or not x.strip() for x in skipped):
                    errors.append(f"stage_execution[{i}] requires non-empty required_stages and an array skipped_stages"); continue
                if set(required)&set(skipped): errors.append(f"stage_execution[{i}] required_stages and skipped_stages overlap")
                if set(required)!=required_by_task[expected_task]: errors.append(f"stage_execution[{i}] required_stages do not satisfy {expected_task} contract")
                if set(skipped)!=skipped_by_task[expected_task]: errors.append(f"stage_execution[{i}] skipped_stages do not satisfy {expected_task} contract")
                if not (set(required)|set(skipped))<=allowed_stage_names: errors.append(f"stage_execution[{i}] contains unknown stage names")
                if len(required)!=len(set(required)) or len(skipped)!=len(set(skipped)): errors.append(f"stage_execution[{i}] contains duplicate stages")
    elif "stage_execution" in routing:
        errors.append("stage_execution is only allowed for composite task_sequence")
    design_steps=[x for x in sequence if x in DESIGN_TASKS]
    has_design=bool(design_steps)
    analysis_steps=[x for x in sequence if x in ANALYSIS_TASKS]
    has_analysis=bool(analysis_steps)
    assessment=routing.get("assessment")
    if has_design:
        if not isinstance(assessment,dict): errors.append("design task sequence requires routing.assessment")
        else:
            enums={"scope":{"small","medium","large","unknown"},"complexity":{"low","medium","high","unknown"},"input_quality":{"high","medium","low","unknown"},"risk":{"low","medium","high","unknown"},"confidence":{"high","medium","low"}}
            for key,allowed in enums.items():
                if not isinstance(assessment.get(key),str) or assessment.get(key) not in allowed: errors.append(f"routing.assessment.{key} is invalid")
            if not _valid_nonempty_strings(assessment.get("signals")) and assessment.get("signals")!=[]: errors.append("routing.assessment.signals must be an array of non-empty strings")
    elif has_analysis:
        if not isinstance(assessment,dict): errors.append("analysis task sequence requires routing.assessment")
        else:
            enums={"input_quality":{"high","medium","low","unknown"},"risk":{"low","medium","high","unknown"},"confidence":{"high","medium","low"}}
            for key,allowed in enums.items():
                if assessment.get(key) not in allowed: errors.append(f"routing.assessment.{key} is invalid for analysis task")
            if not isinstance(assessment.get("signals"),list) or any(not isinstance(x,str) or not x.strip() for x in assessment.get("signals",[])): errors.append("routing.assessment.signals must be an array of strings")
    elif assessment is not None and not isinstance(assessment,dict):
        errors.append("routing.assessment must be an object when supplied")
    signals=set(assessment.get("signals",[])) if isinstance(assessment,dict) and _valid_nonempty_strings(assessment.get("signals",[])) else set()
    route=routing.get("route")
    if not isinstance(route,dict): errors.append("routing.route must be an object"); route={}
    mode=route.get("base_mode")
    overlay=route.get("risk_overlay")
    if not isinstance(mode,str) or mode not in ROUTING_MODES: errors.append("routing.route.base_mode is invalid")
    if not isinstance(overlay,str) or overlay not in {"none","risk_enhanced"}: errors.append("routing.route.risk_overlay is invalid")
    if not _valid_nonempty_strings(route.get("rationale")): errors.append("routing.route.rationale must be a non-empty array of strings")
    risk_scopes=route.get("risk_scopes",[])
    if risk_scopes is None: risk_scopes=[]
    if not isinstance(risk_scopes,list):
        errors.append("routing.route.risk_scopes must be an array"); risk_scopes=[]
    elif any(not isinstance(x,str) or not x.strip() for x in risk_scopes):
        errors.append("routing.route.risk_scopes entries must be non-empty strings")
    valid_risk_scopes=[x for x in risk_scopes if isinstance(x,str) and x.strip()]
    if not has_design:
        if mode!="not_applicable": errors.append("non-design task sequence requires base_mode=not_applicable")
        if overlay!="none" or risk_scopes: errors.append("non-design task sequence cannot apply a design risk overlay")
    else:
        if mode=="not_applicable": errors.append("design task sequence requires fast, standard or deep base_mode")
        if isinstance(assessment,dict):
            safe={"scope":"small","complexity":"low","input_quality":"high","risk":"low","confidence":"high"}
            if mode=="fast" and any(assessment.get(k)!=v for k,v in safe.items()): errors.append("fast route requires small scope, low complexity/risk, high input quality and confidence")
            if mode=="fast" and signals & FAST_BLOCKERS: errors.append("fast route is prohibited by unresolved critical, interacting-rule, high-consequence or cross-module signals")
            if (assessment.get("complexity")=="high" or signals & DEEP_TRIGGERS) and mode!="deep": errors.append("high complexity or explicit deep trigger requires deep mode")
            risk=assessment.get("risk")
            if isinstance(risk,str) and risk in {"high","unknown"} and overlay!="risk_enhanced": errors.append("high or unknown risk requires risk_enhanced overlay")
            if risk=="medium" and signals & RISK_TRIGGERS and overlay!="risk_enhanced": errors.append("medium risk with high-consequence, irreversible or difficult-recovery signal requires risk_enhanced overlay")
        if signals & RISK_TRIGGERS and overlay!="risk_enhanced": errors.append("high-consequence behavior signal requires risk_enhanced overlay")
        if mode=="fast" and overlay=="risk_enhanced": errors.append("fast mode cannot be combined with risk_enhanced overlay")
        if overlay=="risk_enhanced":
            if not valid_risk_scopes: errors.append("risk_enhanced requires non-empty route.risk_scopes")
        elif risk_scopes: errors.append("route.risk_scopes must be empty when risk_overlay is none")
    plan=routing.get("execution_plan")
    if not isinstance(plan,dict): errors.append("routing.execution_plan must be an object"); plan={}
    if set(plan)!=STAGE_KEYS: errors.append("routing.execution_plan must contain exactly the defined stages")
    for key in STAGE_KEYS-{"semantic_review"}:
        if not isinstance(plan.get(key),str) or plan.get(key) not in ROUTING_LEVELS: errors.append(f"routing.execution_plan.{key} is invalid")
    if has_design:
        if not isinstance(plan.get("semantic_review"),str) or plan.get("semantic_review") not in {"standard","deep"}: errors.append("routing.execution_plan.semantic_review must be standard or deep")
    elif has_analysis:
        expected_review="standard" if task=="requirement_review" else "skipped"
        if plan.get("semantic_review")!=expected_review: errors.append(f"{task} requires semantic_review={expected_review}")
    elif task=="export_only":
        if plan.get("semantic_review")!="skipped": errors.append("pure export_only requires semantic_review=skipped")
    elif plan.get("semantic_review") not in {"standard","deep"}:
        errors.append("non-design review/compression tasks require semantic_review=standard or deep")
    if has_design:
        if mode=="deep":
            if plan.get("semantic_review")!="deep": errors.append("deep mode requires deep semantic review")
            for key in ("requirement_perception","req_tmp_analysis"):
                if plan.get(key)!="required": errors.append(f"deep mode requires {key}=required")
        if mode=="standard":
            for key in ("requirement_perception","req_tmp_analysis"):
                if not isinstance(plan.get(key),str) or plan.get(key) not in {"required","compact"}: errors.append(f"standard mode cannot skip {key}")
        if mode=="fast":
            for key in ("requirement_perception","req_tmp_analysis"):
                if not isinstance(plan.get(key),str) or plan.get(key) not in {"required","compact"}: errors.append(f"fast mode may only use required or compact for {key}")
        if plan.get("business_testability")!="required" or plan.get("coverage_check")!="required": errors.append("design stages require business_testability and coverage_check")
        if overlay=="risk_enhanced":
            if plan.get("risk_analysis")!="required": errors.append("risk_enhanced overlay requires risk_analysis")
            if plan.get("semantic_review")!="deep": errors.append("risk_enhanced overlay requires deep semantic review on reinforced scopes")
        if isinstance(assessment,dict) and isinstance(assessment.get("risk"),str) and assessment.get("risk") in {"high","unknown"} and plan.get("risk_analysis")!="required": errors.append("high or unknown risk requires risk_analysis")
    else:
        if has_analysis:
            if plan.get("requirement_perception")!="required" or plan.get("business_testability")!="required" or plan.get("coverage_check")!="required": errors.append("analysis tasks require requirement_perception, business_testability and coverage_check")
            if any(plan.get(k)!="skipped" for k in ("req_tmp_analysis","functional_cases","e2e_cases","risk_analysis")): errors.append("analysis tasks must skip REQ/TMP design, cases and risk-analysis stages")
        else:
            if any(plan.get(k)!="skipped" for k in ("requirement_perception","business_testability","req_tmp_analysis","functional_cases","e2e_cases","risk_analysis")): errors.append("non-design task sequence must skip design-only stages")
        if task=="export_only" and plan.get("semantic_review")!="skipped": errors.append("pure export_only requires semantic_review=skipped")
        if task in {"review","compression"} and plan.get("semantic_review") not in {"standard","deep"}: errors.append("review/compression requires semantic_review=standard or deep")
    # Every stage in a composite sequence contributes its own contract; no stage may be hidden by task_type.
    for stage in ([task] if isinstance(task,str) else []):
        if stage in {"new_design","revision"}:
            for key in ("business_testability","functional_cases","coverage_check"):
                if plan.get(key)!="required": errors.append(f"{stage} stage requires execution_plan.{key}=required")
            if plan.get("requirement_perception")=="skipped" or plan.get("req_tmp_analysis")=="skipped": errors.append(f"{stage} stage cannot skip requirement perception or REQ/TMP analysis")
        elif stage=="tmp_only":
            if plan.get("business_testability")!="required" or plan.get("coverage_check")!="required": errors.append("tmp_only stage requires business_testability and coverage_check")
            if plan.get("functional_cases")!="skipped" or plan.get("e2e_cases")!="skipped": errors.append("tmp_only stage must skip functional and E2E case generation")
        elif stage=="review":
            if plan.get("functional_cases")!="skipped": errors.append("review stage must not generate functional cases")
            if plan.get("coverage_check")!="required": errors.append("review stage requires coverage_check")
        elif stage=="compression" and plan.get("coverage_check")!="required": errors.append("compression stage requires coverage_check")
        elif stage=="export_only":
            if plan.get("business_testability")!="skipped" or plan.get("functional_cases")!="skipped": errors.append("export_only stage must not rerun testability or case design")
            if plan.get("coverage_check")!="required": errors.append("export_only stage requires coverage_check for structural and traceability validation")
    # Scope-level execution plan is mandatory for scoped reinforcement and must exactly match the overlay scope set.
    scope_plan=routing.get("scope_execution")
    if overlay=="risk_enhanced":
        if not isinstance(scope_plan,list) or not scope_plan: errors.append("risk_enhanced requires non-empty routing.scope_execution")
        else:
            scope_ids=[]
            for i,item in enumerate(scope_plan,1):
                if not isinstance(item,dict): errors.append(f"scope_execution[{i}] must be an object"); continue
                sid=item.get("scope_id"); scope_ids.append(sid)
                if not isinstance(sid,str) or not sid.strip(): errors.append(f"scope_execution[{i}].scope_id is required")
                if item.get("analysis_depth")!="deep" or item.get("risk_analysis")!="required" or item.get("semantic_review")!="deep":
                    errors.append(f"scope_execution[{i}] must enforce deep analysis, risk analysis and semantic review")
            if all(isinstance(s,str) for s in scope_ids) and (len(scope_ids)!=len(set(scope_ids)) or set(scope_ids)!=set(valid_risk_scopes)): errors.append("scope_execution scope_ids must exactly match route.risk_scopes without duplicates")
    elif scope_plan not in (None,[]):
        errors.append("routing.scope_execution must be absent or empty without risk_enhanced")
    expected={"preserve_traceability":True,"allow_assumption":False,"partial_blocking":True}
    constraints=routing.get("constraints")
    if not isinstance(constraints,dict) or any(constraints.get(k)!=v for k,v in expected.items()): errors.append("routing.constraints must preserve traceability, prohibit assumptions and enable partial blocking")
    if not _valid_nonempty_strings(routing.get("escalation_triggers")): errors.append("routing.escalation_triggers must be a non-empty array of strings")
    history=routing.get("history")
    if not isinstance(history,list): errors.append("routing.history must be an array")
    else:
        previous_mode=None; previous_overlay=None
        for i,item in enumerate(history,1):
            if not isinstance(item,dict): errors.append(f"routing.history[{i}] must be an object"); continue
            fm,tm=item.get("from_mode"),item.get("to_mode")
            if not isinstance(fm,str) or fm not in ROUTING_MODES-{"not_applicable"} or not isinstance(tm,str) or tm not in ROUTING_MODES-{"not_applicable"}: errors.append(f"routing.history[{i}] has invalid mode transition")
            if not isinstance(item.get("reason"),str) or not item["reason"].strip(): errors.append(f"routing.history[{i}].reason is required")
            if not _valid_nonempty_strings(item.get("affected_scopes")) or not _valid_nonempty_strings(item.get("recomputed_stages")): errors.append(f"routing.history[{i}] requires non-empty affected_scopes and recomputed_stages")
            if previous_mode is not None and fm!=previous_mode: errors.append(f"routing.history[{i}] does not continue the previous mode")
            previous_mode=tm
            if isinstance(fm,str) and isinstance(tm,str) and fm in MODE_RANK and tm in MODE_RANK and MODE_RANK[tm]<MODE_RANK[fm]:
                if not isinstance(item.get("evidence"),str) or not item["evidence"].strip(): errors.append(f"routing.history[{i}] mode downgrade requires evidence")
            fo,to=item.get("from_overlay"),item.get("to_overlay")
            if not isinstance(fo,str) or fo not in {"none","risk_enhanced"} or not isinstance(to,str) or to not in {"none","risk_enhanced"} or not isinstance(item.get("overlay_reason"),str) or not item["overlay_reason"].strip():
                errors.append(f"routing.history[{i}] must explicitly record valid from_overlay, to_overlay and overlay_reason, including unchanged overlays")
            if previous_overlay is not None and fo!=previous_overlay: errors.append(f"routing.history[{i}] does not continue the previous overlay")
            if isinstance(to,str) and to in {"none","risk_enhanced"}: previous_overlay=to
            if fo=="risk_enhanced" and to=="none" and not (isinstance(item.get("evidence"),str) and item["evidence"].strip()): errors.append(f"routing.history[{i}] disabling risk reinforcement requires evidence")
        if history and isinstance(route,dict) and isinstance(history[-1],dict):
            if history[-1].get("to_mode")!=mode: errors.append("current base_mode must match the last routing.history to_mode")
            if history[-1].get("to_overlay")!=overlay: errors.append("current risk_overlay must match the last routing.history to_overlay")
    usage=routing.get("usage")
    if not isinstance(usage,dict): errors.append("routing.usage must be an object")
    else:
        for key in ("input_tokens","output_tokens","tool_calls","elapsed_seconds","rework_rounds"):
            value=usage.get(key)
            if value is not None and (not isinstance(value,(int,float)) or isinstance(value,bool) or value<0): errors.append(f"routing.usage.{key} must be a non-negative number or null")
    if cases is not None and isinstance(cases,dict):
        reqs=_items(cases.get("requirements",[]),"cases.requirements",errors)
        tmps=_items(cases.get("tmps",[]),"cases.tmps",errors)
        req_ids={x.get("需求编号") for x in reqs if isinstance(x.get("需求编号"),str)}
        tmp_ids={x.get("要点编号") for x in tmps if isinstance(x.get("要点编号"),str)}
        known=req_ids|tmp_ids
        for scope in valid_risk_scopes:
            if scope not in known: errors.append(f"risk_scopes references unknown REQ/TMP scope: {scope}")
        if overlay=="risk_enhanced" and not req_ids and not tmp_ids: errors.append("risk reinforcement cannot be scoped without a real REQ/TMP baseline")
    from artifact_passing_contract import validate_artifacts_passing
    errors.extend(validate_artifacts_passing(routing))
    return errors

def _blocked_matches_requirement(requirement_id, blocked_scopes):
    """True when a blocked scope blocks this requirement (whole or a sub-scope).

    A requirement-level block of a *different* requirement never applies, even when
    that requirement is listed in its dependencies: dependencies are dependency edges,
    not evidence that this requirement is blocked.
    """
    for item in blocked_scopes:
        scope_id=item.get("scope_id")
        if not isinstance(scope_id,str): continue
        root=scope_id.split(":",1)[0]
        if root==requirement_id: return True
        if root.startswith("REQ-"): continue
        dependencies=item.get("dependencies", [])
        if isinstance(dependencies,list) and requirement_id in dependencies: return True
    return False
def validate_intent(intent,routing=None):
    """Validate optional dual-signal intent evidence while preserving legacy reports."""
    errors=[]
    if not isinstance(intent,dict): return ["intent must be an object"]
    signals=intent.get("instruction_signals")
    if not _valid_nonempty_strings(signals): errors.append("intent.instruction_signals must be a non-empty array of strings")
    material=intent.get("material_type")
    if not isinstance(material,str) or not material.strip(): errors.append("intent.material_type must be a non-empty string")
    dis=intent.get("disambiguation")
    if dis is not None:
        if not isinstance(dis,dict): errors.append("intent.disambiguation must be an object")
        else:
            required=dis.get("required")
            status=dis.get("status")
            if not isinstance(required,bool): errors.append("intent.disambiguation.required must be boolean")
            if status not in {"not_required","pending","confirmed"}: errors.append("intent.disambiguation.status is invalid")
            if required is True:
                if status=="not_required": errors.append("required disambiguation cannot have status=not_required")
                if not isinstance(dis.get("reason"),str) or not dis["reason"].strip(): errors.append("required disambiguation needs a reason")
                if not isinstance(dis.get("question"),str) or not dis["question"].strip(): errors.append("required disambiguation needs one focused question")
                if status=="confirmed" and (not isinstance(dis.get("user_confirmation"),str) or not dis["user_confirmation"].strip()): errors.append("confirmed disambiguation needs user_confirmation evidence")
            elif required is False and status!="not_required":
                errors.append("disambiguation.status must be not_required when required is false")
            if required is True and status in {"pending","not_required"} and isinstance(routing,dict):
                errors.append("routing is prohibited until required intent disambiguation is confirmed")
    return errors

def validate_intake(report,cases=None,require_routing=False):
    errors=[]
    if not isinstance(report,dict): return ["intake report must be a JSON object"]
    decision=report.get("decision")
    routing=report.get("routing")
    if "intent" in report: errors.extend(validate_intent(report.get("intent"),routing))
    # A task-level BLOCKED report has no design route to describe; it may omit routing.
    if require_routing and "routing" not in report and decision!="BLOCKED": errors.append("new design intake requires routing")
    if report.get("contract_version")!=1 or isinstance(report.get("contract_version"),bool): errors.append("contract_version must be integer 1")
    if "routing" in report: errors.extend(validate_routing(routing,cases))
    if not isinstance(decision,str) or decision not in DECISIONS: errors.append("decision must be PASS, PARTIAL_PASS or BLOCKED")
    sources=_items(report.get("sources"),"sources",errors)
    for i,x in enumerate(sources,1):
        if not any(isinstance(x.get(k),str) and x[k].strip() for k in ("name","path","uri","source")): errors.append(f"sources[{i}] needs name/path/uri/source")
    check=report.get("source_check")
    if not isinstance(check,dict): errors.append("source_check must be an object")
    else:
        if not isinstance(check.get("status"),str) or check.get("status") not in {"PASS","PARTIAL","BLOCKED"}: errors.append("source_check.status must be PASS, PARTIAL or BLOCKED")
        if not isinstance(check.get("unreadable_sections",[]),list): errors.append("source_check.unreadable_sections must be an array")
        if check.get("status")=="BLOCKED" and decision!="BLOCKED": errors.append("source_check BLOCKED requires task decision BLOCKED")
        if check.get("status")=="PARTIAL" and decision!="PARTIAL_PASS": errors.append("source_check PARTIAL requires task decision PARTIAL_PASS")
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
    testability=_items(report.get("testability"),"testability",errors); test_map={}
    for i,x in enumerate(testability,1):
        rid=x.get("requirement_id"); state=x.get("status")
        if not isinstance(rid,str) or not rid.strip(): errors.append(f"testability[{i}].requirement_id must be non-empty")
        elif rid in test_map: errors.append(f"duplicate testability requirement_id: {rid}")
        else: test_map[rid]=x
        fields=[x.get(k) for k in ("preconditions","inputs_and_actions","expected_outcome","observable_evidence")]
        dimension_keys=("preconditions","inputs_and_actions","expected_outcome","observable_evidence")
        for k,value in zip(dimension_keys,fields):
            if not isinstance(value,str) or value not in KNOWLEDGE: errors.append(f"testability[{i}].{k} must be a knowledge status")
        na_reasons=x.get("not_applicable_reasons",{})
        if not isinstance(na_reasons,dict): errors.append(f"testability[{i}].not_applicable_reasons must be an object")
        else:
            for key in dimension_keys:
                if x.get(key)=="NOT_APPLICABLE" and (not isinstance(na_reasons.get(key),str) or not na_reasons[key].strip()):
                    errors.append(f"testability[{i}].not_applicable_reasons.{key} is required when dimension is NOT_APPLICABLE")
                if x.get(key)!="NOT_APPLICABLE" and key in na_reasons:
                    errors.append(f"testability[{i}].not_applicable_reasons.{key} is only allowed for NOT_APPLICABLE dimensions")
            if any(not isinstance(k,str) or k not in dimension_keys for k in na_reasons):
                errors.append(f"testability[{i}].not_applicable_reasons contains an unknown dimension")
        if not isinstance(state,str) or state not in TESTABILITY: errors.append(f"testability[{i}].status is invalid")
        if state=="TESTABLE" and any(not isinstance(v,str) or v not in RESOLVED_KNOWLEDGE for v in fields): errors.append(f"testability[{i}] TESTABLE requires all four dimensions KNOWN or NOT_APPLICABLE")
        if state=="PARTIALLY_TESTABLE":
            has_known=any(v=="KNOWN" for v in fields)
            has_unresolved=any(isinstance(v,str) and v in UNRESOLVED_KNOWLEDGE for v in fields)
            if not has_unresolved: errors.append(f"testability[{i}] PARTIALLY_TESTABLE requires at least one UNKNOWN or CONFLICT dimension")
            elif not has_known: errors.append(f"testability[{i}] PARTIALLY_TESTABLE requires at least one KNOWN dimension to remain designable")
        if state=="NOT_TESTABLE":
            if not (isinstance(x.get("blocked_reason"),str) and x["blocked_reason"].strip()): errors.append(f"testability[{i}] NOT_TESTABLE requires blocked_reason")
            if not any(isinstance(v,str) and v in UNRESOLVED_KNOWLEDGE for v in fields): errors.append(f"testability[{i}] NOT_TESTABLE requires at least one UNKNOWN or CONFLICT dimension")
    blocked=_items(report.get("blocked_scopes"),"blocked_scopes",errors); blocked_ids=set()
    for i,x in enumerate(blocked,1):
        sid=x.get("scope_id")
        if not isinstance(sid,str) or not sid.strip(): errors.append(f"blocked_scopes[{i}].scope_id must be non-empty")
        elif sid in blocked_ids: errors.append(f"duplicate blocked scope: {sid}")
        else: blocked_ids.add(sid)
        for k in ("reason","status"):
            if not isinstance(x.get(k),str) or not x[k].strip(): errors.append(f"blocked_scopes[{i}].{k} must be non-empty")
        if x.get("status")!="BLOCKED": errors.append(f"blocked_scopes[{i}].status must be BLOCKED")
        if "scope_type" in x and (not isinstance(x["scope_type"],str) or not x["scope_type"].strip()): errors.append(f"blocked_scopes[{i}].scope_type must be a non-empty string")
        for k in ("blocked_by","dependencies"):
            if k in x:
                value=x[k]
                if not isinstance(value,list): errors.append(f"blocked_scopes[{i}].{k} must be an array")
                elif any(not isinstance(v,str) or not v.strip() for v in value): errors.append(f"blocked_scopes[{i}].{k} entries must be non-empty strings")
    open_questions=_items(report.get("open_questions"),"open_questions",errors)
    if decision=="PASS" and blocked: errors.append("PASS cannot contain blocked_scopes")
    if decision=="PARTIAL_PASS":
        if not blocked: errors.append("PARTIAL_PASS requires blocked_scopes")
        if not any(isinstance(x.get("status"),str) and x.get("status") in {"TESTABLE","PARTIALLY_TESTABLE"} for x in testability): errors.append("PARTIAL_PASS requires an independently designable requirement")
    if decision=="BLOCKED" and any(isinstance(x.get("status"),str) and x.get("status") in {"TESTABLE","PARTIALLY_TESTABLE"} for x in testability): errors.append("BLOCKED cannot contain an independently designable requirement")
    if decision=="PASS" and any(isinstance(x.get("status"),str) and x.get("status") in {"PARTIALLY_TESTABLE","NOT_TESTABLE"} for x in testability): errors.append("PASS cannot include partially or non-testable requirements")
    task_sequence=(routing.get("task_sequence",[routing.get("task_type")]) if isinstance(routing,dict) else [])
    if isinstance(task_sequence,list) and any(isinstance(x,str) and x in DESIGN_TASKS for x in task_sequence):
        if not testability: errors.append("design task requires at least one testability record")
        if cases is not None and isinstance(cases,dict):
            reqs=_items(cases.get("requirements",[]),"cases.requirements",errors)
            req_ids={x.get("需求编号") for x in reqs if isinstance(x.get("需求编号"),str)}
            missing=req_ids-set(test_map)
            if missing: errors.append("missing testability for requirements: "+", ".join(sorted(missing)))
    for rid,item in test_map.items():
        if item.get("status")=="NOT_TESTABLE" and not _blocked_matches_requirement(rid,blocked): errors.append(f"NOT_TESTABLE requirement {rid} must have a matching blocked scope")
        if item.get("status")=="PARTIALLY_TESTABLE" and not _blocked_matches_requirement(rid,blocked): errors.append(f"PARTIALLY_TESTABLE requirement {rid} must identify its blocked sub-scope")
    if cases is not None:
        if not isinstance(cases,dict): errors.append("cases data must be a JSON object")
        else:
            reqs=_items(cases.get("requirements"),"cases.requirements",errors)
            req_ids={x.get("需求编号") for x in reqs if isinstance(x.get("需求编号"),str)}
            for rid in set(test_map)-req_ids: errors.append(f"testability references unknown requirement: {rid}")
            tmps=_items(cases.get("tmps"),"cases.tmps",errors); tmp_ids={x.get("要点编号") for x in tmps if isinstance(x.get("要点编号"),str)}
            blocked_full_reqs=set(); blocked_full_tmps=set()
            for item in blocked:
                sid=item.get("scope_id")
                if isinstance(sid,str):
                    root=sid.split(":",1)[0]
                    if root.startswith("REQ-"):
                        if root not in req_ids: errors.append(f"blocked scope references unknown requirement: {root}")
                        if sid==root: blocked_full_reqs.add(root)
                    elif root.startswith("TMP-"):
                        if root not in tmp_ids: errors.append(f"blocked scope references unknown TMP: {root}")
                        if sid==root: blocked_full_tmps.add(root)
            for i,tmp in enumerate(tmps,1):
                links=tmp.get("关联需求",[])
                if not isinstance(links,list): errors.append(f"cases.tmps[{i}].关联需求 must be an array"); continue
                for rid in links:
                    if not isinstance(rid,str): errors.append(f"cases.tmps[{i}].关联需求 entries must be strings"); continue
                    if rid not in req_ids: errors.append(f"TMP references unknown requirement: {rid}")
                    if rid in blocked_full_reqs: errors.append(f"TMP {tmp.get('要点编号')} references fully blocked requirement {rid}")
            for i,case in enumerate(_items(cases.get("cases"),"cases.cases",errors),1):
                links=case.get("_testpoints",[])
                if not isinstance(links,list): errors.append(f"cases.cases[{i}]._testpoints must be an array"); continue
                for tid in links:
                    if not isinstance(tid,str): errors.append(f"cases.cases[{i}]._testpoints entries must be strings"); continue
                    if tid not in tmp_ids: errors.append(f"case {case.get('用例编号')} references unknown TMP: {tid}")
                    if tid in blocked_full_tmps: errors.append(f"case {case.get('用例编号')} references fully blocked TMP {tid}")
    return errors

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("--input",required=True); p.add_argument("--cases"); p.add_argument("--require-routing",action="store_true",help="require adaptive routing for new-design intake reports"); a=p.parse_args()
    try:
        report=json.loads(Path(a.input).read_text(encoding="utf-8")); cases=json.loads(Path(a.cases).read_text(encoding="utf-8")) if a.cases else None
    except (OSError,UnicodeDecodeError,json.JSONDecodeError) as exc:
        print(json.dumps({"ok":False,"errors":[f"cannot_read_input: {exc}"]},ensure_ascii=False,indent=2)); return 1
    errors=validate_intake(report,cases,require_routing=a.require_routing); print(json.dumps({"ok":not errors,"errors":errors},ensure_ascii=False,indent=2)); return 0 if not errors else 1
if __name__=="__main__": raise SystemExit(main())

# rule_id: ROUTING_TASK_CLASSIFICATION
