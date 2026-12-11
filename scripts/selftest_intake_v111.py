#!/usr/bin/env python3
"""v1.11 routing contract regression tests."""
from __future__ import annotations
from intake_contract import _sequence_errors, validate_routing, validate_intent

def plan(**overrides):
    value={"requirement_perception":"required","business_testability":"required","req_tmp_analysis":"required","functional_cases":"required","e2e_cases":"conditional","risk_analysis":"skipped","coverage_check":"required","semantic_review":"standard"}
    value.update(overrides); return value

def base(task,sequence,analysis=False):
    return {"contract_version":1,"task_type":task,"task_sequence":sequence,
      "assessment":({"input_quality":"medium","risk":"low","confidence":"high","signals":[]} if analysis else {"scope":"medium","complexity":"medium","input_quality":"high","risk":"low","confidence":"high","signals":[]}),
      "route":{"base_mode":"not_applicable" if analysis else "standard","risk_overlay":"none","risk_scopes":[],"rationale":["contract test"]},
      "execution_plan":plan(**({"req_tmp_analysis":"skipped","functional_cases":"skipped","e2e_cases":"skipped","risk_analysis":"skipped","semantic_review":"skipped"} if analysis else {})),
      "constraints":{"preserve_traceability":True,"allow_assumption":False,"partial_blocking":True},
      "escalation_triggers":["critical_rule_missing"],"history":[],
      "usage":{"input_tokens":None,"output_tokens":None,"tool_calls":None,"elapsed_seconds":None,"rework_rounds":None}}

def main():
    legal=[
      ["requirement_review"],["requirement_quality_analysis"],
      ["requirement_review","new_design"],["requirement_quality_analysis","new_design"],
      ["requirement_review","revision"],["requirement_quality_analysis","revision"],
      ["requirement_review","revision","compression"],["requirement_quality_analysis","revision","compression"],
      ["requirement_review","revision","compression","export_only"],["requirement_quality_analysis","revision","compression","export_only"],
      ["review","revision"],["review","revision","compression","export_only"],["review","compression"],
      ["new_design","compression"],["revision","compression"],["revision","compression","export_only"],["compression","export_only"]]
    for seq in legal:
        primary=next((x for x in ("revision","new_design","tmp_only","compression","review","export_only","requirement_review","requirement_quality_analysis") if x in seq),seq[0])
        assert not _sequence_errors(seq,primary),(seq,_sequence_errors(seq,primary))
    illegal=[
      ["requirement_review","requirement_quality_analysis","revision"],
      ["revision","requirement_review"],
      ["requirement_quality_analysis","compression"],
      ["requirement_review","export_only"],
      ["requirement_review","tmp_only"],
      ["requirement_review","new_design","compression"],
      ["requirement_review","revision","export_only"],
      ["review","revision","compression"],
      ["review","compression","export_only"],
      ["new_design","compression","export_only"],
      ["tmp_only","compression"]
    ]
    for seq in illegal:
        primary=next((x for x in ("revision","new_design","tmp_only","compression","review","export_only","requirement_review","requirement_quality_analysis") if x in seq),seq[0])
        assert _sequence_errors(seq,primary),(seq,"unexpectedly accepted")
    q=base("requirement_quality_analysis",["requirement_quality_analysis"],True)
    assert not validate_routing(q),validate_routing(q)
    r=base("revision",["requirement_review","revision"])
    run_id="550e8400-e29b-41d4-a716-446655440000"
    fingerprint="sha256:"+"a"*64
    r["run_id"]=run_id
    r["artifacts_passing"]=[{"from_task":"requirement_review","from_stage":"semantic_review","to_task":"revision","to_stage":"requirement_perception","artifact_key":"requirement_review","consume_as":"open_questions","artifact_version":1,"producer_task_id":"task-1","producer_run_id":run_id,"content_fingerprint":fingerprint,"source_version":"REQ-v1","source_manifest":[{"source_key":"sources","source_kind":"external_source","source_version":"REQ-v1","source_fingerprint":fingerprint}],"rule_fingerprint":fingerprint,"invalidation":["on_source_change","on_rule_change","on_fingerprint_mismatch"],"consume_check":["verify_contract_version","resolve_ref_key","verify_artifact_version","verify_rule_fingerprint","verify_fingerprint","verify_source_version"]}]
    r["stage_execution"]=[
      {"task":"requirement_review","required_stages":["requirement_perception","business_testability","coverage_check","semantic_review"],"skipped_stages":["req_tmp_analysis","functional_cases","e2e_cases","risk_analysis"]},
      {"task":"revision","required_stages":["requirement_perception","business_testability","req_tmp_analysis","functional_cases","coverage_check","semantic_review"],"skipped_stages":[]}
    ]
    assert not validate_routing(r),validate_routing(r)
    pending={"instruction_signals":["看看需求","顺便出用例"],"material_type":"unknown","disambiguation":{"required":True,"status":"pending","reason":"指令同时包含评审与设计且需求材料缺失","question":"请确认本次只评审需求，还是在补充需求材料后设计用例？"}}
    assert validate_intent(pending,None)==[]
    assert any("prohibited" in e for e in validate_intent(pending,{"task_type":"new_design"}))
    confirmed={"instruction_signals":["设计用例"],"material_type":"requirement_document","disambiguation":{"required":True,"status":"confirmed","reason":"用户已确认目标","question":"请确认是否设计用例？","user_confirmation":"用户确认：按需求设计用例"}}
    assert validate_intent(confirmed,{"task_type":"new_design"})==[]
    print("intake v1.11 routing selftest: PASS")

if __name__=="__main__": main()

# rule_id: ROUTING_TASK_CLASSIFICATION
